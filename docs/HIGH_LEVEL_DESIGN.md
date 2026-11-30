# SAFE-TWIN High-Level Design (HLD)

> **Status**: Architecture Blueprint — Pre-Implementation  
> **Last Updated**: 2026-11-30  
> **Related Documents**: [LOW_LEVEL_DESIGN.md](./LOW_LEVEL_DESIGN.md), [THREAT_MODEL.md](./THREAT_MODEL.md), [SANDBOX_ARCHITECTURE.md](./SANDBOX_ARCHITECTURE.md), [DATA_CONTRACTS.md](./DATA_CONTRACTS.md)

---

## 1. Architectural Overview

SAFE-TWIN is structured as a **modular monolith** with four logically separated architectural planes. This separation enforces strict security trust boundaries, prevents research ground-truth leakage, and allows independent horizontal scaling of compute-intensive simulation pools in later phases.

```mermaid
flowchart TB
    subgraph Clients["Client Interfaces (Decoupled)"]
        Web["React/TS Console"]
        SDK["Python SDK"]
        CLI["CLI"]
        Agents["AI Agents / Integrations"]
    end

    subgraph CP["1. Control Plane"]
        GW["API Gateway & Rate Limiter"]
        IAM["IAM / RBAC / Tenant Mgmt"]
        Pol["Policy Management"]
        Orch["Evaluation Orchestrator & Job Scheduler"]
        Human["Human Approval Workflow"]
    end

    subgraph EDP["2. Evaluation Data Plane"]
        Intake["Action Intake & Normalizer"]
        Adapters["Language Adapters & Static Analysis"]
        Graph["Dependency Graph Engine (NetworkX)"]
        Twin["Digital Twin & Snapshot Engine"]
        Sim["Multi-Fidelity Simulators (F0 / F1 / F2)\n(Dependency-Free Core)"]
        Sandbox["SandboxEngine Abstraction (Phase 10+)\n(Optional Runtime Evidence)"]
        Unc["Uncertainty & Blast Radius Estimator"]
        Refine["Adaptive Refinement Controller"]
        Dec["Decision Engine & Counterfactuals"]
    end

    subgraph EP["3. Execution Plane (DISABLED IN RESEARCH)"]
        FW["Action Firewall"]
        Reval["State Revalidator & Short-Lived Creds"]
        ExecGW["Controlled Execution Gateway"]
        Mon["Runtime Monitor & Recovery"]
    end

    subgraph RP["4. Independent Research Plane (SEPARATELY PACKAGED)"]
        Scen["Synthetic Scenario Generator"]
        Oracle["Ground-Truth Oracle (NO ONLINE ACCESS)"]
        Bench["Frozen Benchmarks & Baselines"]
        EvalOff["Independent Offline Evaluator"]
    end

    Clients --> GW
    GW --> IAM --> Orch
    Orch --> Intake
    Intake --> Adapters --> Graph --> Twin
    Twin --> Sim
    Sandbox -.->|"Optional typed evidence (Phase 10+)"| Dec
    Sim --> Unc --> Refine
    Refine -->|"Escalate F0->F1->F2"| Sim
    Refine -->|"Budget/Confidence Met"| Dec
    Pol --> Dec
    Dec -->|"REVIEW (No Auto-Exec)"| Human
    Dec -->|"Bound AUTHORIZE Token"| FW
    FW --> Reval --> ExecGW --> Mon

    Scen -->|"Submits EffectiveConfig + actions via public Intake"| GW
    Oracle -.->|"FORBIDDEN: Separate package, creds & storage"| EDP
    Oracle --> EvalOff
    Bench --> EvalOff
```

---

## 2. System Context Diagram

```mermaid
flowchart LR
    Agent["External AI Agent"] -->|"Proposed Action"| ST["SAFE-TWIN Platform"]
    SecOps["Security / Human Reviewer"] -->|"Approve / Reject / Policy Config"| ST
    Researcher["AI Safety Researcher"] -->|"Benchmarks & Experiments"| ST
    ST -->|"AUTHORIZE / REVIEW / BLOCK + Evidence"| Agent
    ST -->|"Future: Validated Execution"| TargetEnv["Target Infrastructure"]
    ST -->|"Tamper-Evident Logs"| SIEM["Enterprise SIEM / Audit Store"]
```

---

## 3. Plane-by-Plane High-Level Design

### 3.1 Control Plane
- **API Gateway**: FastAPI application terminating TLS, enforcing request size limits, validating JWT/API keys, applying Redis-backed per-tenant rate limits, and attaching correlation IDs.
- **IAM & Tenant Management**: Default-deny RBAC (`admin`, `reviewer`, `operator`, `agent_client`, `researcher`). Every data access carries `tenant_id`.
- **Policy Management**: Versioned declarative rules (Python/YAML initially; Open Policy Agent evaluated in Phase 11+) defining hard blocks, mandatory review triggers, and fidelity overrides.
- **Evaluation Orchestration**: Manages asynchronous `EvaluationJob` lifecycles, idempotency keys, dead-letter queues, and computational budgets.
- **Human Approval Workflows**: Surfaces `REVIEW` decisions with full evidence chains, uncertainty intervals, and counterfactual alternatives; enforces approval TTLs.

### 3.2 Evaluation Data Plane
- **Action Intake & Normalization**: Converts heterogeneous inputs (`code_snippet`, `shell_command`, `api_call`, `database_query`, `infrastructure_change`, `file_operation`, `composite`) into a `CanonicalAction`.
- **Language Adapters & Static Analysis**: AST-based parsing (Python `ast`, `sqlglot`/regex/parsers, shell tokenization) to extract targets, side-effect primitives, and prompt-injection/obfuscation flags without executing code.
- **Dependency Graph Engine**: Models resources, permissions, data stores, and network edges in NetworkX; computes transitive reachability and blast radius.
- **Digital Twin & Snapshot Engine**: Maintains an isolated, versioned representation of environment state (`TwinSnapshot`). Supports copy-on-write branching so F1/F2 simulations never mutate baseline twin state.
- **Multi-Fidelity Simulation (F0 / F1 / F2) — Provisional Architecture (Dependency-Free Core)**:
  - **F0 (Structural & Dependency Estimation)**: Fast structural and dependency-based consequence estimation (< 500 ms target).
  - **F1 (State-Aware Simulation)**: State-aware simulation incorporating service state, capacity, redundancy, load, and dependency propagation (< 5 s target).
  - **F2 (Probabilistic Consequence Simulation)**: Higher-fidelity probabilistic consequence simulation with configurable computational budgets (< 60 s target).
  - *Note*: These definitions are provisional architectural proposals, not verified mathematical specifications. Higher simulation fidelity does **not** guarantee higher accuracy. All three tiers operate independently of Docker, external services, and arbitrary code execution.
- **SandboxEngine Abstraction (Phase 10+)**: Separate from F0/F1/F2 simulation, `SandboxEngine` handles isolated code execution and runtime evidence collection. Future sandbox evidence may supplement the simulation pipeline through a typed evidence aggregation interface, but sandbox execution is **not** equated with ground truth.
- **Uncertainty Estimation**: Quantifies model, environment, and action-ambiguity uncertainty at each fidelity tier.
- **Adaptive Refinement**: Evaluates `(risk, uncertainty, remaining_budget)` after each fidelity step to decide whether to escalate (`F0 -> F1 -> F2`) or pass evidence to the Decision Engine.
- **Decision Engine & Counterfactuals**: Combines simulation consequences, uncertainty bounds, and enterprise policy rules into `AUTHORIZE`, `REVIEW`, or `BLOCK`. When blocking or flagging for review, evaluates safer counterfactual alternatives if available.

### 3.3 Execution Plane (Disabled During Research)
- Remains **physically/configurationally disabled** for real infrastructure in Phases 0–14.
- When enabled in Phase 15+:
  - **Action Firewall** verifies cryptographic signature, nonce (replay protection), and TTL on the `AUTHORIZE` token.
  - **Environment State Revalidator** compares live target state hash against the evaluated `TwinSnapshot` hash to prevent TOCTOU races.
  - **Controlled Execution Gateway** mints short-lived, least-privilege credentials, executes under runtime monitoring, supports emergency termination, and runs post-execution verification/rollback.

### 3.4 Independent Research Plane (Separately Packaged & Executed)
- Packaged and executed as a **separate research component** (`safe_twin_research`), excluded from production build artifacts.
- Enforces static (`import-linter`), dynamic (runtime import/payload guards), schema-level (separate PostgreSQL `research.*` schema and credentials), and deployment-level isolation.
- Online engine receives only an explicitly validated `EffectiveConfig`—never hidden labels, latent state, sampling strata, cohort identifiers, hidden benchmark metadata, or raw research configuration.
- **Independent Offline Evaluator** compares online engine predictions against `GroundTruthOracle` labels strictly outside the online evaluation process.

---

## 4. Core Sequence Diagrams

### 4.1 End-to-End Evaluation & Adaptive Refinement Flow

```mermaid
sequenceDiagram
    autonumber
    actor Agent as AI Agent
    participant GW as API Gateway
    participant Orch as Orchestrator
    participant Norm as Normalizer & Static Analysis
    participant Twin as Digital Twin / Graph
    participant F0 as F0 Structural
    participant F1 as F1 State-Aware
    participant F2 as F2 Probabilistic
    participant Ref as Adaptive Refinement
    participant Dec as Decision Engine

    Agent->>GW: POST /api/v1/evaluations (Action + EnvID)
    GW->>Orch: Enqueue EvaluationJob (tenant_id, budget)
    Orch->>Norm: Normalize & Static Analyze (no execution)
    Norm-->>Orch: CanonicalAction + StaticFlags
    Orch->>Twin: Load TwinSnapshot & DependencyGraph
    Orch->>F0: Run F0 Simulation
    F0-->>Ref: Result_F0 + Uncertainty_F0
    alt Uncertainty & Risk within F0 threshold
        Ref->>Dec: Pass F0 Evidence
    else Escalate to F1
        Ref->>F1: Run F1 State-Aware Propagation (CoW Twin)
        F1-->>Ref: Result_F1 + Uncertainty_F1
        alt Escalate to F2
            Ref->>F2: Run F2 Probabilistic Sim (Compute Budget)
            F2-->>Ref: Result_F2 + Uncertainty_F2
        end
        Ref->>Dec: Pass Aggregated Evidence (+ optional SandboxEvidence in Phase 10+)
    end
    Dec->>Dec: Evaluate Policies + Counterfactuals
    Dec-->>Orch: SafetyDecision (AUTHORIZE | REVIEW | BLOCK)
    Orch-->>Agent: Decision + Explanation + Uncertainty + Limitations
```

### 4.2 Human Review Workflow (`REVIEW` Decision)

```mermaid
sequenceDiagram
    autonumber
    participant Dec as Decision Engine
    participant WF as Approval Workflow
    actor Reviewer as Security Reviewer
    participant Audit as Tamper-Evident Audit Log

    Dec->>WF: Emit REVIEW Decision + Evidence + Counterfactuals
    WF->>Audit: Append hash-chained REVIEW_REQUESTED event
    WF-->>Reviewer: Notify pending review (with TTL)
    Reviewer->>WF: Inspect Blast Radius, Uncertainty, Alternatives
    alt Approved
        Reviewer->>WF: POST /approve (reason)
        WF->>Audit: Append HUMAN_APPROVED event
        WF-->>Dec: Issue time-bounded AUTHORIZE token
    else Rejected
        Reviewer->>WF: POST /reject (reason)
        WF->>Audit: Append HUMAN_REJECTED event
        WF-->>Dec: Finalize BLOCK decision
    end
```

---

## 5. Trust Boundaries & Technology Mapping

```mermaid
flowchart LR
    Z1["Zone 1: Untrusted External Input"] -->|"TB-1: TLS + Auth + Schema Validation"| Z2["Zone 2: Control Plane"]
    Z2 -->|"TB-2: Tenant Context + Job Queue"| Z3["Zone 3: Evaluation Data Plane"]
    Z3 -->|"TB-4 (Highest Risk, Phase 10+)"| Z4["Zone 4: SandboxEngine (Optional Runtime Evidence)"]
    Z2 -.->|"TB-5: SEPARATE PACKAGE / CREDS / STORAGE"| Z5["Zone 5: Research Oracle (Excluded from Prod Build)"]
    Z3 -->|"TB-5: Signed Nonce Token + Revalidation"| Z6["Zone 6: Execution Plane (Future)"]
```

| Architectural Component | Primary Technology | Future / Evaluated Technology |
|-------------------------|-------------------|-------------------------------|
| API Gateway & Control Plane | Python 3.11, FastAPI, Pydantic v2 | Open Policy Agent (OPA) |
| Dependency Graph & Twin | NetworkX, NumPy | Neo4j (if graph scale requires) |
| Uncertainty & Statistics | SciPy, Scikit-learn, NumPy | — |
| Persistence & Queues | PostgreSQL 15+, Redis | Celery, RabbitMQ |
| F2 Sandbox | Docker (hardened, dev only) | gVisor, Firecracker microVMs |
| Observability & CI/CD | Structured JSON logs, GitHub Actions, Ruff, Mypy, Pytest, Hypothesis | OpenTelemetry, Prometheus, Grafana |
