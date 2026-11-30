# SAFE-TWIN Software Requirements Specification (SRS)

> **Status**: Architecture Blueprint — Pre-Implementation  
> **Last Updated**: 2026-11-30  
> **Classification**: Enterprise Architecture & Engineering Specification  
> **Related Documents**: [PRODUCT_REQUIREMENTS.md](./PRODUCT_REQUIREMENTS.md), [HIGH_LEVEL_DESIGN.md](./HIGH_LEVEL_DESIGN.md), [DATA_CONTRACTS.md](./DATA_CONTRACTS.md), [THREAT_MODEL.md](./THREAT_MODEL.md)

---

## 1. Introduction & Epistemic Classification

This Software Requirements Specification (SRS) translates the product vision in [PRODUCT_REQUIREMENTS.md](./PRODUCT_REQUIREMENTS.md) into verifiable software requirements organized by architectural plane.

Every requirement is tagged with its epistemic status:
- **CONFIRMED**: Explicitly mandated by the SAFE-TWIN architecture specification.
- **PROPOSED**: Engineering specification proposed to satisfy confirmed objectives; subject to phase-gate review.
- **PENDING_VERIFICATION**: Dependent on empirical research or mathematical formulation (Phases 3–9).
- **FUTURE**: Deferred to later phases (Phases 12–16) and disabled during initial research.

> [!IMPORTANT]
> SAFE-TWIN produces evidence-based authorization decisions (`AUTHORIZE`, `REVIEW`, `BLOCK`). **Authorization never guarantees absolute safety.**

---

## 2. Functional Requirements by Architectural Plane

### 2.1 Control Plane (`safe_twin.control`)

| ID | Requirement | Status | Target Phase |
|----|-------------|--------|--------------|
| **FR-CP-001** | The API Gateway MUST route all external requests through authentication, schema validation, and tenant-context extraction before reaching internal services. | CONFIRMED | Phase 12 |
| **FR-CP-002** | Identity and Access Management (IAM) MUST enforce Role-Based Access Control (RBAC) with strict tenant isolation and default-deny semantics. | CONFIRMED | Phase 2 / Phase 13 |
| **FR-CP-003** | Tenant Management MUST isolate tenant configurations, quotas, policies, digital twins, and audit records logically (and optionally physically in future deployments). | CONFIRMED | Phase 13 |
| **FR-CP-004** | Policy Management MUST support versioned, declarative enterprise safety policies evaluated deterministically prior to final `AUTHORIZE` issuance. | CONFIRMED | Phase 11 |
| **FR-CP-005** | Evaluation Orchestration MUST manage the `EvaluationJob` lifecycle state machine (`PENDING`, `NORMALIZING`, `SIMULATING`, `REFINING`, `DECIDING`, `AWAITING_REVIEW`, `COMPLETED`, `FAILED`, `CANCELLED`). | PROPOSED | Phase 6 |
| **FR-CP-006** | Human Approval Workflows MUST route `REVIEW` decisions to authorized reviewers with full evidence, uncertainty bounds, blast-radius summary, and counterfactual alternatives. | CONFIRMED | Phase 12 |
| **FR-CP-007** | Job Scheduling MUST support priority queuing, idempotency keys, backpressure, and cancellation of stale jobs. | PROPOSED | Phase 6 / Phase 14 |
| **FR-CP-008** | Resource Quotas MUST enforce per-tenant limits on concurrent evaluations, F2 sandbox minutes, and API request rates. | CONFIRMED | Phase 13 |

### 2.2 Evaluation Data Plane (`safe_twin.evaluation`)

| ID | Requirement | Status | Target Phase |
|----|-------------|--------|--------------|
| **FR-DP-001** | Action Intake MUST accept heterogeneous actions (code snippets, shell commands, API calls, database queries, infrastructure changes, file operations, composite actions) and reject malformed payloads at the boundary. | CONFIRMED | Phase 1 |
| **FR-DP-002** | Action Normalization MUST transform raw inputs into a typed `CanonicalAction` schema without executing any part of the input. | CONFIRMED | Phase 1 |
| **FR-DP-003** | Language Adapters MUST begin with structured synthetic infrastructure actions, with Python as the first planned code adapter and Bash/SQL as future adapters—parsing structurally without invoking host interpreters. | CONFIRMED | Phase 1 / Phase 10 |
| **FR-DP-004** | Static Code Analysis MUST detect syntactic hazards, dangerous imports/syscalls, credential patterns, and prompt-injection markers prior to simulation. | CONFIRMED | Phase 10 |
| **FR-DP-005** | The Dependency Graph Engine MUST construct, update, and query environment dependency graphs using NetworkX (with optional future Neo4j backend). | CONFIRMED | Phase 4 |
| **FR-DP-006** | The Digital Twin Engine MUST maintain isolated environment models and support copy-on-write state transitions during simulation. | CONFIRMED | Phase 4 |
| **FR-DP-007** | Snapshot Management MUST version, hash, and restore `TwinSnapshot` instances deterministically. | PROPOSED | Phase 4 |
| **FR-DP-008** | Multi-Fidelity Simulation MUST support three provisional tiers independent of Docker/code execution: **F0** (structural/dependency estimation), **F1** (state-aware capacity/redundancy/load/propagation), and **F2** (probabilistic consequence simulation with configurable budgets). | PROPOSED | Phase 5 |
| **FR-DP-009** | `SandboxEngine` (separate from F0/F1/F2) MUST execute isolated code exclusively inside ephemeral, network-isolated, resource-bounded sandboxes—never on the host OS—and supplement decisions via a typed evidence aggregation interface without being equated to ground truth. | CONFIRMED | Phase 10 |
| **FR-DP-010** | Runtime Monitoring (within sandbox) MUST capture filesystem diffs, process spawns, attempted network egress, and resource consumption during F2 runs. | PROPOSED | Phase 10 |
| **FR-DP-011** | Consequence Estimation MUST quantify direct and cascading effects across Confidentiality, Integrity, Availability, and Compliance dimensions. | PROPOSED | Phase 5 |
| **FR-DP-012** | Blast Radius Analysis MUST compute reachable downstream nodes and impact severity from the dependency graph. | PROPOSED | Phase 4 / Phase 5 |
| **FR-DP-013** | Uncertainty Estimation MUST produce calibrated `UncertaintyEstimate` outputs quantifying epistemic and aleatoric uncertainty and explicit prediction limitations. | PENDING_VERIFICATION | Phase 5 |
| **FR-DP-014** | Adaptive Refinement MUST dynamically decide whether to terminate or escalate fidelity (`F0 -> F1 -> F2`) based on risk, uncertainty, and remaining computational budget. | PENDING_VERIFICATION | Phase 6 |
| **FR-DP-015** | Counterfactual Evaluation MUST evaluate safer alternative actions when an action triggers `REVIEW` or `BLOCK`, where alternatives are available. | PROPOSED | Phase 6 |
| **FR-DP-016** | The Decision Engine MUST aggregate simulation evidence, uncertainty bounds, and policy verdicts into `AUTHORIZE`, `REVIEW`, or `BLOCK`—never returning hardcoded safety verdicts. | CONFIRMED | Phase 6 |

### 2.3 Execution Plane (`safe_twin.execution`) — Disabled During Research

| ID | Requirement | Status | Target Phase |
|----|-------------|--------|--------------|
| **FR-EP-001** | The Execution Plane MUST remain **disabled by default** for real infrastructure during Phases 0–14. | CONFIRMED | Phase 0–14 |
| **FR-EP-002** | The Action Firewall MUST intercept execution requests and block any action lacking a valid, unexpired, cryptographically verifiable `AUTHORIZE` token. | FUTURE | Phase 11 / Phase 15 |
| **FR-EP-003** | Authorization Verification MUST enforce bound tokens (tenant, principal, canonical action digest, normalized parameters hash, target resource, snapshot version, policy version, decision ID, issued-at, expiration, single-use nonce), atomic replay protection, revocation, and fail-closed handling when auth services are unavailable. | CONFIRMED | Phase 11 |
| **FR-EP-004** | Environment State Revalidation MUST verify that the live target environment state matches the simulated `TwinSnapshot` hash (TOCTOU mitigation) before execution. | CONFIRMED | Phase 15 |
| **FR-EP-005** | Scoped and Short-Lived Credentials MUST be minted just-in-time with least-privilege scope and revoked immediately post-execution. | FUTURE | Phase 15 |
| **FR-EP-006** | Controlled Execution Gateway MUST proxy approved actions through audited connectors. | FUTURE | Phase 15 |
| **FR-EP-007** | Runtime Policy Enforcement MUST monitor live execution and trigger Emergency Termination if runtime behavior diverges from simulated bounds. | FUTURE | Phase 15 |
| **FR-EP-008** | Post-Execution Verification MUST validate expected post-conditions and update the live Digital Twin. | FUTURE | Phase 15 |
| **FR-EP-009** | Supported Recovery Operations MUST execute pre-registered rollback procedures when post-execution verification fails. | FUTURE | Phase 15 |

### 2.4 Independent Research Plane (`safe_twin_research`)

| ID | Requirement | Status | Target Phase |
|----|-------------|--------|--------------|
| **FR-RP-001** | The Research Plane MUST be separately packaged and executed, excluded from production build artifacts, use separate credentials/storage boundaries, and pass only an `EffectiveConfig` to the online engine (never hidden labels, latent state, sampling strata, cohort IDs, or raw research config). | CONFIRMED | Phase 2 / Phase 3 |
| **FR-RP-002** | Synthetic Scenario Generator MUST generate reproducible scenarios across benign, ambiguous, and adversarial/harmful categories using deterministic seeds. | CONFIRMED | Phase 3 |
| **FR-RP-003** | Ground-Truth Oracle MUST compute true scenario outcomes and harm labels strictly offline for benchmark scoring. | CONFIRMED | Phase 3 |
| **FR-RP-004** | Baseline Algorithms MUST implement non-adaptive and non-uncertainty baselines (e.g., F0-only, F1-only, F2-only, static rule-based) for comparative evaluation. | CONFIRMED | Phase 8 |
| **FR-RP-005** | Benchmark Management MUST support frozen, hash-verified benchmark datasets with strict separation between development and held-out test splits. | CONFIRMED | Phase 8 |
| **FR-RP-006** | Statistical Analysis MUST compute False Authorization Rate (FAR), False Block Rate (FBR), Review Rate, computational cost, latency, and confidence intervals. | CONFIRMED | Phase 7 / Phase 9 |
| **FR-RP-007** | Uncertainty Calibration MUST evaluate reliability diagrams, Expected Calibration Error (ECE), and Brier scores (exact formulas pending verification). | PENDING_VERIFICATION | Phase 7 |
| **FR-RP-008** | Experiment Management and Reproducibility Verification MUST record versioned configs, git commit hashes, and seeds, and verify bit-identical / statistically equivalent reruns. | CONFIRMED | Phase 7 |

---

## 3. Non-Functional Requirements

| ID | Category | Requirement | Status |
|----|----------|-------------|--------|
| **NFR-001** | Latency (Proposed) | Proposed P95 evaluation latency targets: F0 < 500 ms, F1 < 5 s, F2 < 30 s, SandboxEngine < 60 s, non-evaluation API < 200 ms. **Not yet achieved or benchmarked.** | PROPOSED |
| **NFR-002** | Availability (Proposed) | Target 99.9% uptime for Control & Evaluation APIs in future production deployments. | PROPOSED |
| **NFR-003** | Throughput (Proposed) | Target 100 evaluations/minute on a single modular-monolith node (F0/F1 mix), scaling horizontally via worker pools. | PROPOSED |
| **NFR-004** | Security | Zero-trust, default-deny, least-privilege, strict tenant isolation, no host execution of untrusted code, Docker-alone insufficient for hostile code. | CONFIRMED |
| **NFR-005** | Auditability | All evaluation requests, simulation steps, policy checks, and decisions MUST be recorded in a hash-chained, tamper-evident audit log. | CONFIRMED |
| **NFR-006** | Type Safety | Python 3.11+ with `mypy --strict` and Pydantic v2 strict validation on all public interfaces and data boundaries. | CONFIRMED |
| **NFR-007** | Maintainability | Modular monolith first with enforced import boundaries (`import-linter`), >= 80% test coverage (100% target on safety-critical paths). | CONFIRMED |
| **NFR-008** | Portability | Must run locally on Windows 11 + WSL2 (16 GB RAM, 8c/12t) for development/research and deploy to Linux containers/Kubernetes in cloud. | CONFIRMED |

---

## 4. Interface & Data Requirements Summary

- **REST API**: Versioned JSON over HTTPS (`/api/v1/...`) documented in [API_SDK_SPECIFICATION.md](./API_SDK_SPECIFICATION.md).
- **Python SDK & CLI**: Typed client library and `safe-twin` CLI decoupled from internal engine implementation.
- **Canonical Data Contracts**: Defined via Pydantic v2 models in [DATA_CONTRACTS.md](./DATA_CONTRACTS.md).
- **Persistence**: PostgreSQL (relational + JSONB + isolated `research` schema) and Redis (cache, rate limiting, queues) per [DATABASE_DESIGN.md](./DATABASE_DESIGN.md).

---

## 5. Requirements Traceability Matrix

```mermaid
flowchart LR
    PRD["PRODUCT_REQUIREMENTS.md"] --> SRS["SOFTWARE_REQUIREMENTS.md"]
    SRS --> HLD["HIGH_LEVEL_DESIGN.md"]
    HLD --> LLD["LOW_LEVEL_DESIGN.md"]
    SRS --> DC["DATA_CONTRACTS.md"]
    SRS --> TM["THREAT_MODEL.md"]
    SRS --> RM["IMPLEMENTATION_ROADMAP.md"]
```

| Requirement Group | Primary Module(s) | Verification Method | Phase Gate |
|-------------------|-------------------|---------------------|------------|
| FR-CP-001, 002, 003, 008 | `safe_twin.control.api`, `auth`, `tenants` | Integration & RBAC isolation tests | Phases 2, 12, 13 |
| FR-CP-004, FR-EP-002, 003 | `safe_twin.control.policies`, `execution.firewall` | Policy unit tests & bypass tests | Phase 11 |
| FR-DP-001, 002, 003 | `safe_twin.core.actions`, `evaluation.intake`, `adapters` | Pydantic validation & Hypothesis fuzzing | Phase 1 |
| FR-DP-005, 006, 007, 012 | `safe_twin.core.twins`, `core.graphs` | Graph invariant & snapshot determinism tests | Phase 4 |
| FR-DP-008, 011, 013 | `safe_twin.core.simulation`, `core.uncertainty` | Multi-fidelity & calibration unit tests | Phase 5 |
| FR-DP-014, 015, 016 | `safe_twin.evaluation.refinement`, `core.decisions` | Decision FSM & budget escalation tests | Phase 6 |
| FR-DP-004, 009, 010 | `safe_twin.evaluation.analysis`, `sandbox` | Sandbox escape & resource limit tests | Phase 10 |
| FR-RP-001 .. 008 | `safe_twin_research.*` | Import-linter isolation & seed reproducibility tests | Phases 3, 7, 8, 9 |
