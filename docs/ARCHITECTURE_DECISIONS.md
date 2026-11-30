# SAFE-TWIN Architecture Decision Records (ADRs)

> **Status**: Architecture Blueprint — Pre-Implementation  
> **Last Updated**: 2026-11-30  
> **Governance**: Per `RULE-POS-03`, accepted ADRs are immutable; superseding decisions create a new ADR referencing the prior record.

---

## ADR-001: Modular Monolith First
- **Status**: PROPOSED
- **Context**: SAFE-TWIN spans four logical planes and 16 phases, starting on a single local workstation (16 GB RAM).
- **Decision**: Implement initially as a modular monolith with strict package boundaries, deferring distributed workers/services until Phase 14.
- **Consequences**: (+) Low local overhead, simple debugging, atomic transactions. (-) Requires disciplined `import-linter` enforcement to preserve future extraction seams.
- **Alternatives Considered**: Microservices from Phase 0 (rejected: premature operational complexity).

## ADR-002: Four-Plane Architecture
- **Status**: ACCEPTED (Confirmed Requirement)
- **Context**: Mixing API governance, simulation, live execution, and research ground-truth creates security and scientific-validity risks.
- **Decision**: Separate Control, Evaluation Data, Execution, and Independent Research planes.
- **Consequences**: (+) Clear trust boundaries and Oracle isolation. (-) Explicit interface mapping required between planes.

## ADR-003: Python 3.11+ Primary Backend & TypeScript/React Console
- **Status**: PROPOSED
- **Context**: Core simulation, AST analysis, NetworkX graphs, and SciPy/Scikit-learn research tooling are Python-native; enterprise web consoles favor TypeScript/React.
- **Decision**: Python 3.11+ (`mypy --strict`, Ruff, Pydantic v2) for backend/engine; TypeScript + React for Phase 12 web console; no Electron/Tauri unless explicitly required later.
- **Consequences**: (+) Unified research-to-production language. (-) CPU-bound isolation requires subprocess/container boundaries.

## ADR-004: FastAPI for API Layer
- **Status**: PROPOSED
- **Context**: Requires async I/O, native Pydantic v2 integration, and automatic OpenAPI generation.
- **Decision**: Use FastAPI over Flask or Django.
- **Consequences**: (+) Strong typing and async performance. (-) Requires explicit middleware for RBAC/rate-limiting.

## ADR-005: PostgreSQL Primary Store & Redis Ephemeral Store
- **Status**: PROPOSED
- **Context**: Requires ACID transactions, Row-Level Security for multi-tenancy, JSONB for flexible twin/simulation payloads, plus fast nonces/rate-limits.
- **Decision**: PostgreSQL 15+ (with Alembic) as primary store and Redis 7+ for caching, nonces, and rate limiting.
- **Consequences**: (+) Mature RLS and schema isolation (`research.*`). (-) Requires connection pooling (`asyncpg`).

## ADR-006: Pydantic v2 Strict Validation at All Boundaries
- **Status**: ACCEPTED
- **Context**: Untyped dicts in safety-critical paths risk silent misinterpretation (`RULE-POS-01`).
- **Decision**: Enforce `ConfigDict(strict=True, extra="forbid")` on all public contracts.
- **Consequences**: (+) Fail-fast validation. (-) Slight serialization overhead.

## ADR-007: NetworkX for Dependency Graphs (Evaluate Neo4j Later)
- **Status**: PROPOSED
- **Context**: Initial twin graphs fit comfortably in memory; adding Neo4j early adds unnecessary infrastructure (`RULE-DIS-02`).
- **Decision**: Use NetworkX with PostgreSQL JSONB snapshot persistence; evaluate Neo4j only if scale benchmarks justify it.

## ADR-008: Multi-Fidelity Simulation (`F0 / F1 / F2`) Decoupled from `SandboxEngine`
- **Status**: PROPOSED (Provisional Architectural Proposal)
- **Context**: Coupling F2 to Docker sandbox execution (Phase 10) creates a dependency conflict with Phase 9 research experiments and violates the dependency-free core requirement.
- **Decision**: Define provisional simulation tiers independently of Docker/arbitrary execution: **F0** (fast structural/dependency estimation), **F1** (state-aware capacity/redundancy/load/propagation), and **F2** (higher-fidelity probabilistic consequence simulation with configurable budgets). Create a separate `SandboxEngine` abstraction (Phase 10+) whose typed evidence may supplement decisions without being equated to ground truth or assuming higher fidelity guarantees higher accuracy.

## ADR-009: Docker Hardened for Dev Sandbox; Firecracker Preferred / gVisor Alternative for Production
- **Status**: ACCEPTED (Confirmed Constraint)
- **Context**: Docker alone is insufficient against hostile code (`RULE-SEC-04`), while Firecracker is unavailable natively on Windows/WSL2 dev hosts.
- **Decision**: Verify Docker runtime, virtualization, resource enforcement, and network isolation before Phase 10 dev sandbox implementation; evaluate **Firecracker** (preferred candidate) and **gVisor** (alternative) on **AWS** (proposed deployment target) for production isolation, subject to compatibility, security, and cost evaluation.

## ADR-010: Separately Packaged & Executed Research Oracle Isolation
- **Status**: ACCEPTED (Confirmed Requirement / `RULE-SEC-03`)
- **Context**: Import-linter and DB schema permissions alone are insufficient to prevent subtle ground-truth leakage or accidental inclusion in production builds.
- **Decision**: Isolate `safe_twin_research.oracle` (separately packaged under `research/src/safe_twin_research`) via `import-linter` CI checks, separate PostgreSQL `research.*` schema permissions, and production build exclusion.

## ADR-011: Synthetic Environments First
- **Status**: ACCEPTED (Confirmed Requirement)
- **Context**: Early research requires reproducible ground truth without endangering live infrastructure.
- **Decision**: Build and validate Phases 3–9 exclusively on synthetic environments.

## ADR-012: Execution Plane Disabled During Research
- **Status**: ACCEPTED (Confirmed Requirement)
- **Context**: Unvalidated safety decisions must never trigger real infrastructure mutations.
- **Decision**: Keep `safe_twin.execution` disabled via configuration and architecture gates through Phase 14.

## ADR-013: Uncertainty-Aware Decisions & Explicit Non-Guarantee
- **Status**: ACCEPTED (Confirmed Requirement)
- **Context**: Point estimates hide model limitations; authorization cannot prove absolute safety.
- **Decision**: Every `SafetyDecision` must carry an `UncertaintyEstimate` and mandatory safety disclaimer.

## ADR-014: Adaptive Fidelity Selection
- **Status**: PROPOSED (Thresholds Pending Verification)
- **Context**: Computational budgets require selective escalation from F0 -> F1 -> F2.
- **Decision**: Implement `AdaptiveRefinementController` driven by risk, uncertainty, and budget.

## ADR-015: Tamper-Evident Hash-Chained Audit Logging
- **Status**: PROPOSED
- **Context**: Enterprise governance and incident forensics require verifiable audit trails.
- **Decision**: Chain audit entries with SHA-256 (`prev_entry_hash -> entry_hash`) and append-only DB controls.

## ADR-016: Zero-Trust & Fail-Closed Security Model
- **Status**: ACCEPTED (Confirmed Requirement)
- **Context**: Default-deny posture is mandatory for safety-critical systems.
- **Decision**: Any auth failure, timeout, or unhandled evaluation error fails closed (`BLOCK` or `REVIEW`), never `AUTHORIZE`.

## ADR-017: Dependency-Free Core & Research Simulation Packages
- **Status**: ACCEPTED
- **Context**: Core domain and research simulation logic must be testable and executable via local tests and CLI without provisioning enterprise infrastructure.
- **Decision**: `safe_twin.core` and `safe_twin_research` simulation packages must not require FastAPI, PostgreSQL, Redis, Docker, Kubernetes, cloud credentials, external LLM APIs, or network connectivity, using dependency inversion and typed interfaces.

## ADR-018: Cryptographically Bound Authorization Tokens & Explicit Failure Taxonomy
- **Status**: ACCEPTED
- **Context**: Loose authorization tokens risk replay and parameter-tampering attacks; ambiguous failures risk silent fail-open bugs.
- **Decision**: Bind `AuthorizationToken` to tenant, principal, canonical action digest, normalized parameters hash, target resource, snapshot version, policy version, decision ID, timestamps, and single-use nonce (atomic replay protection + revocation + fail-closed auth service handling). Explicitly categorize all 9 failure classes; `REVIEW` never permits automatic execution.
