# SAFE-TWIN Scalability Strategy

> **Status**: Architecture Blueprint — Pre-Implementation  
> **Last Updated**: 2026-11-30  
> **Related Documents**: [HIGH_LEVEL_DESIGN.md](./HIGH_LEVEL_DESIGN.md), [DEPLOYMENT_ARCHITECTURE.md](./DEPLOYMENT_ARCHITECTURE.md), [DATABASE_DESIGN.md](./DATABASE_DESIGN.md)

---

## 1. Scalability Philosophy

**Modular Monolith First, Distribute Only on Measured Need.**  
SAFE-TWIN begins as a single deployable Python/FastAPI modular monolith with strict internal plane boundaries (`control`, `evaluation`, `execution`, `research`). Premature microservices, Kubernetes, or message brokers are avoided in Phases 0–13 to minimize operational complexity while preserving clean extraction seams for Phase 14+.

---

## 2. Three-Stage Evolution Path

```mermaid
flowchart LR
    S1["Stage 1: Modular Monolith (Phases 0-13)\nFastAPI + asyncio + PG + Redis + Local Docker"]
    S2["Stage 2: Worker Extraction (Phase 14)\nStateless API + Celery/RabbitMQ + F0/F1/F2 Worker Pools"]
    S3["Stage 3: Enterprise Scale (Phase 14+/16)\nKubernetes + HPA + PG Read Replicas + Redis Cluster"]
    S1 -->|"Measured queue/CPU bottleneck"| S2 -->|"Multi-region / high-throughput SLA"| S3
```

- **Stage 1 (Modular Monolith)**: Single FastAPI process with `asyncio` job orchestration, PostgreSQL, Redis, and dependency-free F0/F1/F2 simulation core (plus bounded local `SandboxEngine` in Phase 10+, calibrated for 16 GB RAM / 8c/12t dev host).
- **Stage 2 (Worker Extraction)**: Extract Evaluation Data Plane workers behind **RabbitMQ + Celery** with separate queues per tier (`sim.f0`, `sim.f1`, `sim.f2`, and `sandbox.exec` in Phase 10+) so heavy probabilistic F2 or sandbox jobs never starve fast F0/F1 evaluations.
- **Stage 3 (Enterprise Distribution)**: Stateless API replicas behind a load balancer, Kubernetes Horizontal Pod Autoscaler (HPA) driven by queue depth, PostgreSQL read replicas, and Redis Cluster.

---

## 3. Proposed Performance Targets (NOT YET ACHIEVED)

> [!NOTE]
> The following targets are **design goals** for capacity planning, **not measured results**.

| Metric | Proposed Target | Scope |
|--------|-----------------|-------|
| **Non-evaluation API P95** | `< 200 ms` | Auth, policy CRUD, job status polling |
| **F0 Structural P95** | `< 500 ms` | Structural & dependency estimation |
| **F1 State-Aware P95** | `< 5 s` | State-aware capacity & propagation |
| **F2 Probabilistic P95** | `< 30 s` | Configurable-budget probabilistic simulation |
| **SandboxEngine P95 (Phase 10+)** | `< 60 s` | Ephemeral container/microVM lifecycle |
| **Single-Node Throughput** | `100 evals/min` | Mixed F0/F1 workload (Stage 1) |

---

## 4. Backpressure, Reliability & Resource Controls

- **Backpressure & Rate Limiting**: Redis sliding-window rate limits per `tenant_id`; HTTP `429` with `Retry-After` when tenant quotas or global queue depth thresholds are exceeded.
- **Idempotency & Retries**: `Idempotency-Key` deduplication in Redis; transient infrastructure errors retried with exponential backoff + jitter; poison messages routed to Dead-Letter Queues (DLQ).
- **Tenant-Aware Scheduling**: Fair-queuing / per-tenant concurrency caps so one noisy tenant cannot exhaust F2 sandbox slots.
- **Caching**: Hot `TwinSnapshot` and compiled policy rules cached in Redis with version-hash invalidation.
- **Cost Optimization (Future Cloud)**: Spot/preemptible compute pools for stateless F2 sandbox workers with automatic fallback on interruption.
