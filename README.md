# SAFE-TWIN

**Uncertainty-Aware Pre-Execution Safety Evaluation Platform**

<!-- Badges (activate once CI/CD, packaging, and coverage are configured) -->
![Build Status](https://img.shields.io/badge/build-not%20yet%20configured-lightgrey)
![Tests](https://img.shields.io/badge/tests-not%20yet%20configured-lightgrey)
![Coverage](https://img.shields.io/badge/coverage-not%20yet%20configured-lightgrey)
![Python](https://img.shields.io/badge/python-3.11-blue)
![License](https://img.shields.io/badge/license-TBD-lightgrey)
![Phase](https://img.shields.io/badge/phase-0%20%7C%20Architecture-orange)

---

> [!CAUTION]
> **Safety Disclaimer:** An AUTHORIZE decision from SAFE-TWIN indicates that the platform's evaluation did not identify unacceptable risk *within the scope of its analysis*. **Authorization does not guarantee absolute safety.** The platform reduces risk through evidence-based evaluation but cannot eliminate all possible failure modes. Operators must maintain independent safety controls, human oversight, and defense-in-depth protections regardless of SAFE-TWIN's decisions.

---

## Table of Contents

- [Product Overview](#product-overview)
- [Architecture Overview](#architecture-overview)
- [Key Capabilities](#key-capabilities)
- [Technology Stack](#technology-stack)
- [Project Status](#project-status)
- [Documentation Index](#documentation-index)
- [Development Environment](#development-environment)
- [Getting Started](#getting-started)
- [Contributing](#contributing)
- [License](#license)
- [Disclaimer](#disclaimer)

---

## Product Overview

SAFE-TWIN is an enterprise-grade, uncertainty-aware pre-execution safety evaluation platform designed to intercept proposed AI agent actions *before* they execute, analyze their potential consequences through isolated environments and digital twin simulations, and produce evidence-based authorization decisions.

### The Problem

Autonomous AI agents operating in production environments can cause significant harm through unintended actions — deleting critical data, misconfiguring infrastructure, triggering cascading failures, or violating compliance policies. Current guardrail approaches are either too permissive (allowlisting patterns) or too restrictive (blocking everything novel), and none provide rigorous uncertainty quantification about their own assessments.

### The Solution

SAFE-TWIN sits between an AI agent's *intent* and its *execution*. When an agent proposes an action:

1. **Intercept** — The proposed action is captured before execution.
2. **Normalize** — The action is parsed into a canonical representation regardless of source language or framework.
3. **Analyze** — Static analysis, dependency graphs, and multi-fidelity simulations evaluate potential consequences.
4. **Quantify Uncertainty** — The platform explicitly estimates its own confidence in the safety assessment.
5. **Decide** — A three-outcome decision is produced:
   - **`AUTHORIZE`** — Evidence suggests acceptable risk within evaluation scope.
   - **`REVIEW`** — Insufficient confidence; human review required before execution.
   - **`BLOCK`** — Unacceptable risk identified; action must not proceed.

### Core Research Hypothesis

> Whether uncertainty-aware adaptive digital twin simulation can reduce harmful action authorizations while maintaining acceptable computational cost and safe-action acceptance rate.

The platform employs **multi-fidelity simulation** to balance thoroughness against latency:

| Fidelity | Method | Speed | Depth |
|----------|--------|-------|-------|
| **F0** | Structural & dependency estimation | Milliseconds | Fast structural and dependency-based consequence estimation |
| **F1** | State-aware simulation | Sub-second–seconds | Service state, capacity, redundancy, load, and propagation |
| **F2** | Probabilistic simulation | Seconds | Higher-fidelity probabilistic consequence simulation with compute budgets |

*Note*: F0/F1/F2 are provisional architectural proposals independent of Docker or code execution. `SandboxEngine` (Phase 10+) is a separate abstraction for isolated execution and runtime evidence collection.

An **adaptive refinement** engine escalates from F0 → F1 → F2 based on estimated risk, uncertainty, and remaining computational budget.

---

## Architecture Overview

SAFE-TWIN is organized into **four architectural planes**, each with distinct responsibilities, trust boundaries, and failure domains.

```mermaid
graph TB
    subgraph EXT["External Integrations"]
        AGENT["AI Agent / SDK"]
        HUMAN["Human Reviewer"]
        OPS["Operations / Admin"]
    end

    subgraph CP["Control Plane"]
        direction TB
        GW["API Gateway"]
        IAM["IAM & RBAC"]
        TM["Tenant Management"]
        PM["Policy Management"]
        EO["Evaluation Orchestration"]
        HAW["Human Approval Workflows"]
        JS["Job Scheduling"]
        RQ["Resource Quotas"]
    end

    subgraph EDP["Evaluation Data Plane"]
        direction TB
        AI["Action Intake"]
        AN["Action Normalization"]
        LA["Language Adapters"]
        SCA["Static Code Analysis"]
        DGE["Dependency Graph Engine"]

        subgraph DT["Digital Twin Engine"]
            SM["Snapshot Management"]
            MFS["Multi-Fidelity Simulation"]
            F0["F0: Structural"]
            F1["F1: State-Aware"]
            F2["F2: Probabilistic"]
        end

        SW["SandboxEngine (Phase 10+)"]
        RM["Runtime Monitoring"]
        CE["Consequence Estimation"]
        BRA["Blast Radius Analysis"]
        UE["Uncertainty Estimation"]
        AR["Adaptive Refinement"]
        CFE["Counterfactual Evaluation"]
        DE["Decision Engine"]
    end

    subgraph EP["Execution Plane (Disabled During Research)"]
        direction TB
        AF["Action Firewall"]
        AV["Authorization Verification"]
        CEG["Controlled Execution Gateway"]
        SC["Scoped Credentials"]
        ESR["Environment State Revalidation"]
        RPE["Runtime Policy Enforcement"]
        ET["Emergency Termination"]
        PEV["Post-Execution Verification"]
        RO["Recovery Operations"]
    end

    subgraph IRP["Independent Research Plane"]
        direction TB
        SSG["Synthetic Scenario Generator"]
        GTO["Ground-Truth Oracle"]
        BA["Baseline Algorithms"]
        BM["Benchmark Management"]
        SA["Statistical Analysis"]
        UC["Uncertainty Calibration"]
        EM["Experiment Management"]
        RV["Reproducibility Verification"]
    end

    AGENT -->|"Proposed Action"| GW
    HUMAN -->|"Review Decision"| HAW
    OPS -->|"Configuration"| PM

    GW --> IAM
    IAM --> EO
    EO --> AI
    AI --> AN
    AN --> LA
    LA --> SCA
    SCA --> DGE
    DGE --> DT
    MFS --> F0
    MFS --> F1
    MFS --> F2
    F2 --> SW
    SW --> RM
    DT --> CE
    CE --> BRA
    BRA --> UE
    UE --> AR
    AR -->|"Escalate Fidelity"| MFS
    AR --> CFE
    CFE --> DE
    DE -->|"AUTHORIZE / REVIEW / BLOCK"| GW

    EP -.->|"Disabled During Research"| GW

    IRP -.->|"Strict Isolation"| EDP

    style EP fill:#f9f9f9,stroke:#ccc,stroke-dasharray: 5 5
    style GTO fill:#ff6b6b,stroke:#c0392b,color:#fff
```

> [!IMPORTANT]
> **Trust Boundary:** The Ground-Truth Oracle in the Research Plane must **never** be accessible to the online safety decision engine (Evaluation Data Plane). This is a fundamental architectural constraint — the Oracle provides perfect-knowledge labels for research evaluation only. If the online engine could access Oracle answers, all experimental results would be invalidated.

### Plane Responsibilities

| Plane | Purpose | Status |
|-------|---------|--------|
| **Control Plane** | Authentication, authorization, orchestration, policy management, tenant isolation, human workflows | Planned (Phase 0+) |
| **Evaluation Data Plane** | Action analysis, simulation, consequence estimation, uncertainty quantification, decision generation | Planned (Phases 3–6) |
| **Execution Plane** | Controlled execution, runtime enforcement, emergency termination, post-execution verification | Disabled during research; planned (Phases 10–11) |
| **Research Plane** | Synthetic environments, ground-truth oracle, benchmarks, statistical analysis, experiment management | Phase 3B public generator (`safe_twin_research.scenarios`) ACCEPTED; Oracle & experiment planes planned (Phases 3C–3E, 7–9) |

---

## Key Capabilities

### Safety Evaluation

- **Multi-fidelity simulation** — Adaptive escalation across rule-based (F0), graph-based (F1), and sandbox (F2) evaluation tiers
- **Uncertainty quantification** — Explicit confidence intervals and calibrated probability estimates for every decision
- **Blast radius analysis** — Identification of all systems, services, and data potentially affected by a proposed action
- **Counterfactual evaluation** — Comparison of projected outcomes between executing and not executing the proposed action
- **Consequence estimation** — Structured prediction of action outcomes across severity dimensions

### Enterprise Architecture

- **Multi-tenancy** — Tenant-isolated evaluation pipelines with independent policy configurations
- **Zero-trust security** — Default-deny, least-privilege, defense-in-depth across all trust boundaries
- **RBAC** — Role-based access control for all API endpoints and administrative functions
- **Resource quotas** — Per-tenant computational budgets for simulation and sandbox execution
- **Human approval workflows** — Structured escalation for REVIEW decisions with audit trails

### Research Infrastructure

- **Synthetic environment generation** — Reproducible test scenarios with known ground-truth outcomes
- **Ground-truth Oracle** — Perfect-knowledge reference (strictly isolated from online evaluation)
- **Baseline algorithms** — Reference implementations for controlled experimental comparison
- **Statistical analysis** — Power analysis, significance testing, and calibration verification
- **Reproducibility verification** — Deterministic experiment replay and result validation

### Operational

- **Action normalization** — Language-agnostic action representation with pluggable adapters
- **Dependency graph engine** — System relationship modeling for impact propagation analysis
- **Snapshot management** — Point-in-time environment state capture and restoration
- **Runtime monitoring** — Sandbox execution observation with anomaly detection
- **Adaptive refinement** — Dynamic fidelity selection based on risk, uncertainty, and budget constraints

---

## Technology Stack

### Current (Phase 0 — Architecture)

| Category | Technologies |
|----------|-------------|
| **Core Language** | Python 3.11 |
| **Data Validation** | Pydantic |
| **Graph Analysis** | NetworkX |
| **Numerical / Scientific** | NumPy, SciPy, Scikit-learn |
| **API Framework** | FastAPI |
| **Frontend** | React, TypeScript |
| **Database** | PostgreSQL |
| **Caching / Queuing** | Redis |
| **Containerization** | Docker |
| **Testing** | Pytest, Hypothesis (property-based) |
| **Code Quality** | Ruff (linting/formatting), Mypy (static typing) |
| **CI/CD** | GitHub Actions |

### Planned (Future Phases)

| Category | Technologies | Phase |
|----------|-------------|-------|
| **Message Queuing** | RabbitMQ, Celery | Phase 14 |
| **Policy Engine** | Open Policy Agent (OPA) | Phase 11 |
| **Sandbox Isolation** | gVisor, Firecracker | Phase 10 |
| **Orchestration** | Kubernetes | Phase 14 |
| **Infrastructure as Code** | Terraform | Phase 14 |
| **Cloud Provider** | AWS | Phase 14 |
| **Observability** | OpenTelemetry, Prometheus, Grafana | Phase 14–15 |
| **Graph Database** | Neo4j | Future |
| **Performance-Critical Modules** | Rust | Future |

> [!NOTE]
> The technology stack is intentionally conservative for the research phases. High-complexity infrastructure (Kubernetes, Firecracker, distributed queuing) is deferred until the core evaluation algorithms are validated. The system begins as a **modular monolith** with clear service boundaries to enable future decomposition.

---

## Project Status

> **Current Stage: Phase 3B ACCEPTED** (see [PHASE_3B_ACCEPTANCE_DECISION.md](docs/PHASE_3B_ACCEPTANCE_DECISION.md) and [FOUNDATION_ACCEPTANCE_DECISION.md](docs/FOUNDATION_ACCEPTANCE_DECISION.md))

Phases 0–2 (Foundation) are **ACCEPTED WITH CONDITIONS**; Phase 3A (`v0.3` Generator Spec) is **APPROVED**; and Phase 3B (Synthetic Public Environment Generator under `safe_twin_research.scenarios`) is **ACCEPTED** following independent native WSL verification (`PHASE_3B_PASS`, `132 passed in 93.69s`, `88.66%` production / `94.63%` research / `92.80%` combined branch coverage, `4/4` import contracts kept). Phase 3C scientific decision preparation is **ELIGIBLE FOR SEPARATE REVIEW**; Phase 3C implementation, Phases 3D–3E, and Phase 4+ remain **BLOCKED**; Production execution remains **DISABLED**.

### Development Phases Overview

| Phase | Name | Status |
|-------|------|--------|
| **0** | Enterprise Architecture Foundation | ⚠️ Accepted with Conditions |
| **1** | Configuration and Data Contracts | ⚠️ Accepted with Conditions |
| **2** | Core Schemas and Trust Boundaries | ⚠️ Accepted with Conditions |
| **3A** | Scientific Specification (`v0.3` Generator) | ✅ Approved |
| **3B** | Synthetic Public Environment Generator | ✅ Accepted |
| **3C** | Ground-Truth Oracle | 🟡 Decision Prep Eligible / ⛔ Impl Blocked |
| **3D–3E** | Dataset/Provenance & Independent Phase 3 Acceptance | ⛔ Blocked |
| **4** | Digital Twin and Dependency Graph | ⛔ Blocked (Pending Phase 3E Acceptance) |
| **5** | Multi-Fidelity Simulation and Uncertainty | ⬜ Not Started |
| **6** | Adaptive Refinement and Decision Engine | ⬜ Not Started |
| **7** | Research Diagnostics | ⬜ Not Started |
| **8** | Statistical Power Analysis and Benchmark Freeze | ⬜ Not Started |
| **9** | Controlled Experiments | ⬜ Not Started |
| **10** | Static Analysis and Sandbox | ⬜ Not Started |
| **11** | Action Firewall and Policy | ⬜ Not Started |
| **12** | Backend APIs and Dashboard | ⬜ Not Started |
| **13** | Multi-Tenancy, SDK, Integrations | ⬜ Not Started |
| **14** | Distributed Infrastructure | ⬜ Not Started |
| **15** | Live Digital Twin and Monitoring | ⬜ Not Started |
| **16** | Security Audits and Conditional Production | ⬜ Not Started |

> [!WARNING]
> **Production deployment is UNAUTHORIZED.** Research configuration remains at `0.2.2` (`is_production_eligible: false`), `A001` remains `proposed_not_accepted`, and automatic execution remains disabled. See [FOUNDATION_ACCEPTANCE_DECISION.md](docs/FOUNDATION_ACCEPTANCE_DECISION.md) for open conditions (`F09`, coverage backlog, and Phase 3 provenance gate).

---

## Documentation Index

All technical documents are located in the [`docs/`](docs/) directory.

### Requirements & Design

| Document | Description |
|----------|-------------|
| [Product Requirements](docs/PRODUCT_REQUIREMENTS.md) | Business objectives, user personas, functional and non-functional requirements |
| [Software Requirements](docs/SOFTWARE_REQUIREMENTS.md) | Detailed software requirements specification with acceptance criteria |
| [High-Level Design](docs/HIGH_LEVEL_DESIGN.md) | System architecture, component interactions, data flow, and trust boundaries |
| [Low-Level Design](docs/LOW_LEVEL_DESIGN.md) | Module-level design, class hierarchies, algorithms, and interface contracts |

### Research & Data

| Document | Description |
|----------|-------------|
| [Research Specification](docs/RESEARCH_SPECIFICATION.md) | Hypothesis formulation, experimental methodology, metrics, and evaluation protocol |
| [Data Contracts](docs/DATA_CONTRACTS.md) | Pydantic schema definitions, serialization formats, and versioning strategy |
| [Database Design](docs/DATABASE_DESIGN.md) | PostgreSQL schema, indexing strategy, migration plan, and tenant isolation model |

### Infrastructure & Security

| Document | Description |
|----------|-------------|
| [Sandbox Architecture](docs/SANDBOX_ARCHITECTURE.md) | Isolation layers, container security, resource limits, and escape prevention |
| [Threat Model](docs/THREAT_MODEL.md) | STRIDE analysis, attack surfaces, trust boundaries, and mitigation strategies |
| [Deployment Architecture](docs/DEPLOYMENT_ARCHITECTURE.md) | Infrastructure topology, container orchestration, and environment configurations |
| [Scalability Strategy](docs/SCALABILITY_STRATEGY.md) | Horizontal scaling, resource management, performance targets, and capacity planning |

### API & Integration

| Document | Description |
|----------|-------------|
| [API & SDK Specification](docs/API_SDK_SPECIFICATION.md) | REST API design, SDK interfaces, authentication flows, and rate limiting |

### Process & Governance

| Document | Description |
|----------|-------------|
| [Testing Strategy](docs/TESTING_STRATEGY.md) | Test pyramid, property-based testing, integration tests, and coverage targets |
| [Implementation Roadmap](docs/IMPLEMENTATION_ROADMAP.md) | Phase-by-phase implementation plan with milestones, dependencies, and deliverables |
| [Architecture Decisions](docs/ARCHITECTURE_DECISIONS.md) | ADR log documenting key decisions, alternatives considered, and rationale |
| [Assumptions & Open Questions](docs/ASSUMPTIONS_AND_OPEN_QUESTIONS.md) | Tracked assumptions, unresolved questions, and dependency risks |
| [Progress](docs/PROGRESS.md) | Phase completion status, milestone tracking, and blockers |
| [Phase 3B Acceptance Decision](docs/PHASE_3B_ACCEPTANCE_DECISION.md) | Formal Phase 3B acceptance, release bindings, verification & deferred obligations |

---

## Development Environment

### Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| **CPU** | 4 cores | 8+ cores (12th gen Intel or equivalent) |
| **RAM** | 8 GB | 16 GB+ |
| **Storage** | 20 GB free | 50 GB+ SSD |
| **OS** | Windows 10/11 with WSL2, or native Linux | Windows 11 + WSL2 (Kali/Ubuntu) |

### Software Prerequisites

| Software | Version | Purpose |
|----------|---------|---------|
| **Python** | 3.11.x | Core runtime |
| **Git** | 2.45+ | Version control |
| **Node.js** | 22.x LTS | Frontend toolchain |
| **Docker Desktop** | Latest stable | Container runtime (WSL2 backend) |
| **PostgreSQL** | 15+ | Primary database (via Docker or native) |
| **Redis** | 7+ | Caching and queuing (via Docker or native) |

### Setup (Phase 0 Engineering Foundation)

> [!NOTE]
> Phase 0 engineering foundation is initialized with `uv` and Python 3.11. Application logic begins in Phase 1 upon explicit approval.

```bash
# Sync reproducible dev environment (Python 3.11 + uv.lock)
uv sync --group dev

# Run foundation tests
uv run pytest --cov=safe_twin

# Run linting, formatting, strict typing, and import boundaries
uv run ruff check .
uv run ruff format --check .
uv run mypy
PYTHONPATH=research/src uv run lint-imports
```

*Note*: The independent research plane is separately packaged under `research/src/safe_twin_research/` and is excluded from production wheel and source distributions.

---

## Contributing

> [!NOTE]
> Contribution guidelines will be formalized before Phase 1. The following principles apply now.

- All architecture decisions must be documented in [Architecture Decisions](docs/ARCHITECTURE_DECISIONS.md)
- Assumptions must be explicitly tracked in [Assumptions & Open Questions](docs/ASSUMPTIONS_AND_OPEN_QUESTIONS.md)
- Documentation must clearly distinguish between confirmed requirements, proposed decisions, unverified assumptions, and future capabilities
- Do **not** silently convert assumptions into established requirements
- Do **not** fabricate research results or benchmark data

---

## License

> **Private & Proprietary** — This repository is private and proprietary pending explicit licensing approval. No open-source license is granted.

---

## Disclaimer

> [!CAUTION]
> **SAFE-TWIN does not guarantee absolute safety.**
>
> An `AUTHORIZE` decision indicates that the platform's multi-fidelity evaluation pipeline did not identify unacceptable risk *within the scope of its analysis, the fidelity levels employed, and the policies configured*. It is **not** a certificate of safety.
>
> Limitations include but are not limited to:
> - **Simulation fidelity gaps** — No simulation perfectly replicates production behavior.
> - **Unknown unknowns** — The platform cannot evaluate risks it is not designed to detect.
> - **Temporal validity** — Environment state may change between evaluation and execution.
> - **Oracle isolation** — The online engine intentionally has no access to ground-truth answers; its decisions are based on estimation, not certainty.
> - **Uncertainty bounds** — Confidence intervals are estimates, not guarantees.
>
> Operators **must** maintain independent safety controls, human oversight, incident response procedures, and defense-in-depth protections at all times, regardless of SAFE-TWIN decisions.

---

<p align="center">
  <strong>SAFE-TWIN</strong> · Uncertainty-Aware Pre-Execution Safety Evaluation<br>
  <em>Reducing risk through evidence — never promising its elimination.</em>
</p>
# Safe-twin_Capstone
# Safe-twin_Capstone
