# SAFE-TWIN Database Design

> **Status**: Architecture Blueprint — Pre-Implementation  
> **Last Updated**: 2026-11-30  
> **Primary Store**: PostgreSQL 15+ (Relational + JSONB + Row-Level Security)  
> **Cache / Queue Store**: Redis 7+  
> **Related Documents**: [DATA_CONTRACTS.md](./DATA_CONTRACTS.md), [THREAT_MODEL.md](./THREAT_MODEL.md), [SCALABILITY_STRATEGY.md](./SCALABILITY_STRATEGY.md)

---

## 1. Database Strategy

- **PostgreSQL (Primary Store)**: Enterprise persistence for tenants, IAM entities, policies, actions, evaluation jobs, simulation results, decisions, twin snapshots, and hash-chained audit logs. *Note*: The dependency-free `safe_twin.core` and `safe_twin_research` simulation packages do **not** require PostgreSQL or Redis for local tests or CLI execution.
- **Schema & Credential Isolation (Not a Physical Air Gap)**: The Research Plane uses a dedicated PostgreSQL schema (`research.*`) with separate database roles/credentials and storage access boundaries. Online application DB roles have **zero** `SELECT`/`USAGE` privileges on `research.*`.
- **Redis (Ephemeral Store)**: Stores per-tenant rate-limit counters, short-lived authorization nonces (replay protection), twin snapshot caches, and task queues.
- **Future Graph Store**: NetworkX in-memory graphs backed by PostgreSQL JSONB snapshots initially; Neo4j will only be evaluated if graph traversal latency or size exceeds in-memory bounds.

---

## 2. Entity-Relationship Diagram

```mermaid
erDiagram
    TENANTS ||--o{ USERS : employs
    TENANTS ||--o{ POLICIES : defines
    TENANTS ||--o{ ACTIONS : submits
    TENANTS ||--o{ TWIN_SNAPSHOTS : owns
    TENANTS ||--o{ AUDIT_LOG : records
    USERS ||--o{ API_KEYS : holds
    ACTIONS ||--|| EVALUATION_JOBS : triggers
    TWIN_SNAPSHOTS ||--o{ DEPENDENCY_GRAPHS : contains
    TWIN_SNAPSHOTS ||--o{ EVALUATION_JOBS : evaluates_against
    EVALUATION_JOBS ||--o{ SIMULATION_RESULTS : produces
    EVALUATION_JOBS ||--o| DECISIONS : yields
    DECISIONS ||--o{ POLICY_EVALUATIONS : references
    POLICIES ||--o{ POLICY_EVALUATIONS : evaluated_in

    RESEARCH_SCENARIOS ||--o{ RESEARCH_EXPERIMENTS : tested_in
    RESEARCH_BENCHMARKS ||--o{ RESEARCH_EXPERIMENTS : freezes
    RESEARCH_EXPERIMENTS ||--o{ RESEARCH_RESULTS : outputs
```

---

## 3. Core Schema Definitions (Proposed)

### 3.1 Online Public/App Schema (`public` / `safe_twin`)

| Table | Key Columns | Purpose |
|-------|-------------|---------|
| `tenants` | `id (UUID PK)`, `name`, `tier`, `quotas (JSONB)`, `status`, `created_at` | Multi-tenant isolation root |
| `users` | `id (UUID PK)`, `tenant_id (FK)`, `email`, `role`, `is_active`, `created_at` | RBAC principals |
| `api_keys` | `id (UUID PK)`, `user_id (FK)`, `tenant_id (FK)`, `key_hash`, `scopes (TEXT[])`, `expires_at` | Programmatic authentication |
| `actions` | `id (UUID PK)`, `tenant_id (FK)`, `action_type`, `raw_input_sha256`, `canonical_form (JSONB)`, `submitted_at` | Normalized action records |
| `twin_snapshots` | `id (UUID PK)`, `tenant_id (FK)`, `environment_id`, `version`, `state_hash`, `state_payload (JSONB)`, `created_at` | Versioned environment models |
| `dependency_graphs` | `id (UUID PK)`, `snapshot_id (FK)`, `tenant_id (FK)`, `graph_payload (JSONB)`, `node_count`, `edge_count` | Serialized NetworkX graphs |
| `evaluation_jobs` | `id (UUID PK)`, `tenant_id (FK)`, `action_id (FK)`, `snapshot_id (FK)`, `status`, `priority`, `idempotency_key`, `created_at`, `completed_at` | Async evaluation state |
| `simulation_results` | `id (UUID PK)`, `tenant_id (FK)`, `job_id (FK)`, `fidelity_level`, `consequence (JSONB)`, `uncertainty (JSONB)`, `duration_ms`, `created_at` | F0/F1/F2 outputs |
| `decisions` | `id (UUID PK)`, `tenant_id (FK)`, `job_id (FK)`, `principal_id`, `verdict`, `failure_reasons (TEXT[])`, `severity`, `uncertainty (JSONB)`, `canonical_action_digest`, `normalized_parameters_hash`, `target_resource_id`, `snapshot_version`, `policy_version`, `nonce (UUID)`, `issued_at`, `expires_at`, `revoked_at`, `decided_at` | Final safety verdicts & bound tokens |
| `policies` | `id (UUID PK)`, `tenant_id (FK)`, `name`, `version`, `rules (JSONB)`, `is_active`, `created_at` | Enterprise safety rules |
| `policy_evaluations` | `id (UUID PK)`, `decision_id (FK)`, `policy_id (FK)`, `matched_rules (JSONB)`, `verdict` | Policy trace per decision |
| `audit_log` | `id (UUID PK)`, `tenant_id (FK)`, `actor_id`, `event_type`, `resource_id`, `payload_sha256`, `prev_entry_hash`, `entry_hash`, `recorded_at` | Append-only hash-chained audit |

### 3.2 Isolated Research Schema (`research.*`)

| Table | Key Columns | Purpose |
|-------|-------------|---------|
| `research.scenarios` | `id (UUID PK)`, `scenario_type`, `seed`, `config (JSONB)`, `ground_truth (JSONB)`, `created_at` | Synthetic scenarios + Oracle labels |
| `research.benchmark_configs` | `id (UUID PK)`, `version`, `config_hash`, `split_manifest (JSONB)`, `frozen_at` | Immutable benchmark definitions |
| `research.experiments` | `id (UUID PK)`, `name`, `benchmark_id (FK)`, `seed`, `git_commit`, `config (JSONB)`, `status`, `created_at` | Reproducible experiment runs |
| `research.results` | `id (UUID PK)`, `experiment_id (FK)`, `metrics (JSONB)`, `confidence_intervals (JSONB)`, `created_at` | Offline statistical outputs |

---

## 4. Multi-Tenancy, Indexing, Partitioning & Migrations

- **Row-Level Security (RLS)**: Every online table includes `tenant_id` with PostgreSQL RLS policies (`tenant_id = current_setting('app.current_tenant_id')::uuid`) as defense-in-depth alongside application-level filtering.
- **Indexing**: Composite B-tree indexes on `(tenant_id, created_at DESC)` and `(tenant_id, status)` for job polling; unique index on `(tenant_id, idempotency_key)` where `idempotency_key IS NOT NULL`; GIN indexes on JSONB columns only where queried.
- **Partitioning**: Range partitioning by month (`recorded_at` / `created_at`) for `audit_log` and `simulation_results` to bound index size and enable cold archival.
- **Migrations**: Managed exclusively via **Alembic** with reversible `upgrade()` / `downgrade()` scripts and CI migration checks.

---

## 5. Redis Key Architecture & Backup Strategy

| Key Pattern | Data Structure | TTL | Purpose |
|-------------|----------------|-----|---------|
| `rl:{tenant_id}:{window}` | Sorted Set / Counter | 60 s | Sliding-window rate limiting |
| `nonce:{nonce_uuid}` | String (`"1"`) | Decision TTL | Replay protection for `AUTHORIZE` tokens |
| `twin:snap:{snapshot_id}` | Compressed JSON | 15 min | Hot `TwinSnapshot` read cache |
| `idem:{tenant_id}:{key}` | String (`job_id`) | 24 h | Request idempotency deduplication |

- **Backup & Recovery (Proposed Production)**: Automated daily PostgreSQL snapshots + continuous WAL archiving (target RPO < 5 min, RTO < 30 min in production). Audit logs replicated to immutable object storage (WORM).
