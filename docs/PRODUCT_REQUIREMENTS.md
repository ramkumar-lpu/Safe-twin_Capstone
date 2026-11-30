# SAFE-TWIN Product Requirements Document (PRD)

> **Document Status**: DRAFT v1.0  
> **Last Updated**: 2026-11-30  
> **Authors**: SAFE-TWIN Architecture Team  
> **Classification**: Internal — Engineering & Research  
> **Review Cycle**: Quarterly or upon major phase transition

---

## Table of Contents

- [1. Executive Summary](#1-executive-summary)
- [2. Problem Statement](#2-problem-statement)
- [3. Product Vision](#3-product-vision)
- [4. Target Users](#4-target-users)
- [5. Core Capabilities](#5-core-capabilities)
- [6. Supported Action Types](#6-supported-action-types)
- [7. Decision Types](#7-decision-types)
- [8. Non-Functional Requirements](#8-non-functional-requirements)
- [9. Client Interfaces](#9-client-interfaces)
- [10. Research Requirements](#10-research-requirements)
- [11. Constraints and Limitations](#11-constraints-and-limitations)
- [12. Success Metrics](#12-success-metrics)
- [13. Out of Scope](#13-out-of-scope)
- [14. Requirement Status Legend](#14-requirement-status-legend)
- [15. Open Questions](#15-open-questions)
- [16. Revision History](#16-revision-history)

---

## 1. Executive Summary

### 1.1 What SAFE-TWIN Is

SAFE-TWIN (**S**afety **A**nalysis **F**ramework for **E**valuating **Twin**-based Simulations) is an enterprise-grade, uncertainty-aware pre-execution safety evaluation platform. It intercepts proposed AI agent actions *before* they execute, analyzes their potential consequences through digital twin simulations at multiple fidelity levels, quantifies the uncertainty in those analyses, and produces evidence-based authorization decisions: **AUTHORIZE**, **REVIEW**, or **BLOCK**.

SAFE-TWIN is designed as a research-first platform that validates its core hypothesis through rigorous, reproducible experimentation before any conditional production deployment.

> [!IMPORTANT]
> SAFE-TWIN **does not guarantee absolute safety**. It provides probabilistic, evidence-based risk assessments with calibrated uncertainty bounds. An AUTHORIZE decision means the system's analysis — at the fidelity levels evaluated — did not identify unacceptable risk, not that the action is proven safe.

### 1.2 The Problem It Solves

As autonomous AI agents gain the ability to execute code, modify infrastructure, invoke APIs, and alter databases, organizations face an urgent gap: **no systematic, pre-execution safety evaluation layer exists** between the agent's proposed action and the production environment. SAFE-TWIN fills that gap by providing a simulation-based, uncertainty-aware decision layer that evaluates consequences *before* they occur.

### 1.3 Target Users (Summary)

| User Persona | Primary Need |
|---|---|
| Security Engineering Teams | Enforce pre-execution safety policies for AI agents |
| AI Platform Operators | Manage, monitor, and control AI agent execution at scale |
| Compliance & Risk Officers | Audit trails, policy governance, regulatory evidence |
| Safety Researchers | Reproducible evaluation of safety analysis techniques |

---

## 2. Problem Statement

### 2.1 The Rise of Autonomous AI Agents

Modern AI agents are increasingly tasked with autonomous actions in production environments:

- **Code execution**: Running generated code snippets on live systems.
- **Infrastructure changes**: Modifying cloud resources, network configurations, container orchestration.
- **API interactions**: Calling third-party and internal services with real credentials.
- **Database operations**: Executing queries that read, modify, or delete production data.
- **Shell commands**: Running arbitrary commands with varying privilege levels.

### 2.2 The Gap: No Pre-Execution Safety Evaluation

Current approaches to AI agent safety are reactive or coarse-grained:

| Current Approach | Limitation |
|---|---|
| **Blocklists / allowlists** | Cannot capture contextual risk; binary and brittle |
| **Post-execution monitoring** | Damage already done by the time it is detected |
| **Human review of every action** | Does not scale; introduces bottleneck and fatigue |
| **Sandboxing only** | Tests execution but does not model consequences on real environments; limited blast radius analysis |
| **Static rule engines** | Cannot reason about emergent effects, transitive dependencies, or state-dependent outcomes |

### 2.3 Consequences of the Gap

Without pre-execution safety evaluation, organizations risk:

- **Data loss or corruption** from unreviewed database operations.
- **Service outages** from infrastructure changes with unanalyzed dependency impacts.
- **Security breaches** from code that escalates privileges or exfiltrates data.
- **Compliance violations** from actions that bypass regulatory controls.
- **Cascading failures** from actions whose blast radius was not estimated.

### 2.4 What Is Needed

An evaluation layer that:

1. **Intercepts** proposed actions before execution.
2. **Models** the target environment as a digital twin.
3. **Simulates** the action's consequences at appropriate fidelity.
4. **Quantifies uncertainty** in the simulation's predictions.
5. **Adapts** analysis depth based on risk, uncertainty, and computational budget.
6. **Produces** evidence-based, explainable authorization decisions.
7. **Supports** human review workflows for uncertain cases.
8. **Maintains** reproducible, auditable evaluation records.

---

## 3. Product Vision

### 3.1 Vision Statement

> SAFE-TWIN provides **uncertainty-aware pre-execution safety evaluation** for autonomous AI agent actions, using adaptive multi-fidelity digital twin simulation to reduce harmful action authorizations while maintaining acceptable computational cost and safe-action acceptance.

### 3.2 Core Research Hypothesis

> **Hypothesis**: Uncertainty-aware adaptive digital twin simulation can reduce harmful action authorizations while maintaining acceptable computational cost and safe-action acceptance.

The three simulation fidelity levels that test this hypothesis:

| Fidelity | Name (Provisional) | Method | Latency Target (Proposed) | Coverage |
|---|---|---|---|---|
| **F0** | Structural & Dependency | Fast structural and dependency-based consequence estimation | < 500ms | Syntactic hazards and direct dependency exposure |
| **F1** | State-Aware Simulation | Service state, capacity, redundancy, load, and dependency propagation | < 5s | Cascading saturation, failover, and blast radius |
| **F2** | Probabilistic Consequence | Higher-fidelity probabilistic consequence simulation with configurable compute budgets | < 30s | Distributional consequence bounds under uncertainty |

> [!NOTE]
> Latency targets in this table are **proposed engineering goals**, not achieved benchmarks. Actual performance will be measured and reported during Phase 9 experiments. `SandboxEngine` (Phase 10+, < 60s proposed) is a separate abstraction for isolated code execution and runtime evidence collection—not equated with F2 or ground truth. Higher simulation fidelity does **not** guarantee higher accuracy.

### 3.3 Architecture Overview

SAFE-TWIN is organized into four architectural planes:

```mermaid
flowchart TB
    subgraph CP["Control Plane"]
        direction LR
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
        direction LR
        AI["Action Intake"]
        AN["Action Normalization"]
        LA["Language Adapters"]
        SCA["Static Code Analysis"]
        DGE["Dependency Graph Engine"]
        DTE["Digital Twin Engine"]
        SM["Snapshot Management"]
        MFS["Multi-Fidelity Simulation"]
        SW["Sandbox Workers"]
        RM["Runtime Monitoring"]
        CE["Consequence Estimation"]
        BRA["Blast Radius Analysis"]
        UE["Uncertainty Estimation"]
        AR["Adaptive Refinement"]
        CFE["Counterfactual Evaluation"]
        DE["Decision Engine"]
    end

    subgraph EP["Execution Plane (Disabled During Research)"]
        direction LR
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
        direction LR
        SSG["Synthetic Scenario Generator"]
        GTO["Ground-Truth Oracle"]
        BA["Baseline Algorithms"]
        BM["Benchmark Management"]
        SA["Statistical Analysis"]
        UC["Uncertainty Calibration"]
        EM["Experiment Management"]
        RV["Reproducibility Verification"]
    end

    CP --> EDP
    CP -.->|"DISABLED"| EP
    IRP ---|"STRICTLY ISOLATED"| EDP

    style EP fill:#f5f5f5,stroke:#999,stroke-dasharray: 5 5
    style IRP fill:#e8f5e9,stroke:#2e7d32
```

> [!CAUTION]
> The **Ground-Truth Oracle** in the Independent Research Plane must **NEVER** be accessible to the online safety decision engine. This is a hard architectural constraint to prevent information leakage that would invalidate experimental results.

---

## 4. Target Users

### 4.1 User Personas

#### 4.1.1 Security Engineering Teams

| Attribute | Detail |
|---|---|
| **Role** | Define and enforce safety policies for AI agent actions |
| **Pain Points** | Lack of visibility into agent actions; inability to enforce pre-execution checks; ad-hoc, reactive security posture |
| **Needs from SAFE-TWIN** | Policy-driven action evaluation, blast radius visibility, audit trails, integration with existing security tooling |
| **Status** | CONFIRMED |

#### 4.1.2 AI Platform Operators

| Attribute | Detail |
|---|---|
| **Role** | Deploy, manage, and monitor AI agents across the organization |
| **Pain Points** | No centralized control over agent actions; scaling human review is impractical; limited consequence visibility |
| **Needs from SAFE-TWIN** | Centralized dashboard, API-driven evaluation, throughput monitoring, resource quota management, multi-tenancy |
| **Status** | CONFIRMED |

#### 4.1.3 Compliance and Risk Officers

| Attribute | Detail |
|---|---|
| **Role** | Ensure AI agent operations meet regulatory and organizational risk requirements |
| **Pain Points** | Lack of auditable decision records; no evidence trail for why an action was allowed or blocked |
| **Needs from SAFE-TWIN** | Immutable audit logs, decision explanations, policy compliance reports, exportable evidence for regulators |
| **Status** | CONFIRMED |

#### 4.1.4 Safety Researchers

| Attribute | Detail |
|---|---|
| **Role** | Evaluate and improve the effectiveness of safety analysis techniques |
| **Pain Points** | Difficult to reproduce safety evaluation experiments; no ground-truth benchmarks for comparison; ad-hoc evaluation methodology |
| **Needs from SAFE-TWIN** | Reproducible experiment framework, ground-truth oracle, statistical analysis tooling, benchmark management, baseline comparisons |
| **Status** | CONFIRMED |

### 4.2 User Interaction Model

```mermaid
flowchart LR
    Agent["AI Agent"] -->|"Proposes action"| SDK["SAFE-TWIN SDK / API"]
    SDK -->|"Submit for evaluation"| ST["SAFE-TWIN Platform"]
    ST -->|"AUTHORIZE"| Agent
    ST -->|"BLOCK + Explanation"| Agent
    ST -->|"REVIEW"| HW["Human Review Workflow"]
    HW -->|"Approve / Deny"| ST
    ST -->|"Decision"| Agent

    SecEng["Security Team"] -->|"Define policies"| ST
    Ops["Platform Operators"] -->|"Monitor & manage"| ST
    Compliance["Compliance Officers"] -->|"Audit & report"| ST
    Researcher["Researchers"] -->|"Run experiments"| RP["Research Plane"]
```

---

## 5. Core Capabilities

### 5.1 Capability Summary Table

| # | Capability | Priority | Status | Phase(s) | Description |
|---|---|---|---|---|---|
| C-01 | Action Interception & Normalization | **P0** | CONFIRMED | 1–2 | Intercept proposed AI agent actions and normalize them into a canonical schema for analysis |
| C-02 | Digital Twin Modeling | **P0** | CONFIRMED | 3–4 | Model target environments as dependency-aware digital twins |
| C-03 | Multi-Fidelity Simulation (F0/F1/F2) | **P0** | CONFIRMED | 5 | Evaluate actions at three fidelity levels: heuristic, graph simulation, sandbox execution |
| C-04 | Uncertainty Estimation | **P0** | CONFIRMED | 5 | Quantify confidence in simulation predictions with calibrated uncertainty bounds |
| C-05 | Adaptive Fidelity Selection | **P0** | CONFIRMED | 6 | Automatically select simulation fidelity based on risk, uncertainty, and computational budget |
| C-06 | Decision Engine | **P0** | CONFIRMED | 6 | Produce evidence-based AUTHORIZE / REVIEW / BLOCK decisions |
| C-07 | Policy Enforcement | **P1** | CONFIRMED | 10–11 | Define and enforce organizational safety policies against evaluated actions |
| C-08 | Explainable Decisions | **P1** | PROPOSED | 6–7 | Provide human-readable explanations for every authorization decision |
| C-09 | Alternative Action Evaluation | **P1** | PROPOSED | 6 | Evaluate safer alternative actions via counterfactual analysis |
| C-10 | Runtime Monitoring | **P2** | FUTURE | 15 | Monitor live environment state and update digital twins continuously |
| C-11 | Controlled Execution | **P2** | FUTURE | 11–16 | Execute authorized actions through a controlled gateway with scoped credentials |
| C-12 | Multi-Tenancy | **P2** | FUTURE | 13 | Full tenant isolation with per-tenant policies, quotas, and data boundaries |

### 5.2 Detailed Capability Specifications

#### C-01: Action Interception and Normalization (P0 — CONFIRMED)

**Objective**: Accept proposed AI agent actions from multiple sources and normalize them into a canonical internal representation.

**Requirements**:

| Req ID | Requirement | Status |
|---|---|---|
| C-01.1 | Accept actions via REST API, Python SDK, and CLI | CONFIRMED |
| C-01.2 | Normalize actions into a canonical `ActionRequest` Pydantic schema | CONFIRMED |
| C-01.3 | Support language-specific adapters (Python, Bash, SQL, Terraform initially) | CONFIRMED |
| C-01.4 | Validate action payloads against schema before processing | CONFIRMED |
| C-01.5 | Assign unique evaluation IDs with full traceability | CONFIRMED |
| C-01.6 | Support batch action submission for pipeline evaluations | PROPOSED |
| C-01.7 | Extract metadata: source agent, intent declaration, context tags | PROPOSED |

**Canonical Action Schema (Proposed)**:

```
ActionRequest:
  - action_id: UUID
  - action_type: enum (CODE_SNIPPET, SHELL_COMMAND, API_CALL, INFRA_CHANGE, DB_OPERATION)
  - payload: ActionPayload (type-specific)
  - source: ActionSource (agent_id, agent_type, session_id)
  - target_environment: EnvironmentRef
  - metadata: dict
  - submitted_at: datetime (UTC)
  - priority: enum (LOW, NORMAL, HIGH, CRITICAL)
  - timeout_seconds: int (optional)
```

#### C-02: Digital Twin Modeling (P0 — CONFIRMED)

**Objective**: Build and maintain digital twin representations of target environments that capture resource dependencies, state, and configuration.

**Requirements**:

| Req ID | Requirement | Status |
|---|---|---|
| C-02.1 | Model environments as directed dependency graphs (NetworkX) | CONFIRMED |
| C-02.2 | Capture resource types: files, processes, services, databases, network endpoints, cloud resources | CONFIRMED |
| C-02.3 | Model dependency relationships: depends_on, reads_from, writes_to, communicates_with | CONFIRMED |
| C-02.4 | Support environment snapshots for point-in-time analysis | CONFIRMED |
| C-02.5 | Synthetic environment generation for research evaluation | CONFIRMED |
| C-02.6 | Incremental twin updates from observed state changes | PROPOSED |
| C-02.7 | Twin fidelity metadata: last-sync timestamp, staleness score, confidence level | PROPOSED |
| C-02.8 | Live environment synchronization for production twins | FUTURE |

**Digital Twin Data Model (Proposed)**:

```mermaid
classDiagram
    class DigitalTwin {
        +twin_id: UUID
        +environment_id: str
        +created_at: datetime
        +last_synced: datetime
        +fidelity_score: float
        +get_resource(id) Resource
        +get_dependencies(id) List~Dependency~
        +apply_action(action) SimulationResult
        +snapshot() TwinSnapshot
    }

    class Resource {
        +resource_id: str
        +resource_type: ResourceType
        +state: ResourceState
        +properties: dict
        +criticality: CriticalityLevel
    }

    class Dependency {
        +source_id: str
        +target_id: str
        +dependency_type: DependencyType
        +strength: float
        +metadata: dict
    }

    class TwinSnapshot {
        +snapshot_id: UUID
        +twin_id: UUID
        +captured_at: datetime
        +resource_count: int
        +dependency_count: int
    }

    DigitalTwin "1" --> "*" Resource : contains
    DigitalTwin "1" --> "*" Dependency : tracks
    DigitalTwin "1" --> "*" TwinSnapshot : versions
```

#### C-03: Multi-Fidelity Simulation — F0 / F1 / F2 (P0 — CONFIRMED)

**Objective**: Evaluate proposed actions at three fidelity levels, each trading computational cost for depth of analysis.

**F0 — Heuristic Analysis (Rule-Based)**:

| Req ID | Requirement | Status |
|---|---|---|
| C-03.F0.1 | Pattern-matching against known dangerous operation signatures | CONFIRMED |
| C-03.F0.2 | Rule-based risk scoring (e.g., `rm -rf /`, `DROP TABLE`, privilege escalation patterns) | CONFIRMED |
| C-03.F0.3 | Static property checks: file paths, command flags, API endpoints | CONFIRMED |
| C-03.F0.4 | Return risk score, matched rules, and confidence interval | CONFIRMED |
| C-03.F0.5 | Proposed latency target: < 100ms (p95) | PROPOSED |

**F1 — Graph-Based Simulation**:

| Req ID | Requirement | Status |
|---|---|---|
| C-03.F1.1 | Simulate action effects on the digital twin dependency graph | CONFIRMED |
| C-03.F1.2 | Propagate state changes through dependency edges | CONFIRMED |
| C-03.F1.3 | Compute blast radius: directly and transitively affected resources | CONFIRMED |
| C-03.F1.4 | Identify critical path impacts and single points of failure | CONFIRMED |
| C-03.F1.5 | Report affected resource count, severity distribution, and impact paths | CONFIRMED |
| C-03.F1.6 | Proposed latency target: < 2s (p95) | PROPOSED |

**F2 — Probabilistic Consequence Simulation (Provisional, Dependency-Free)**:

| Req ID | Requirement | Status |
|---|---|---|
| C-03.F2.1 | Run higher-fidelity probabilistic consequence simulation with configurable computational budgets (no Docker/code execution required) | PROPOSED |
| C-03.F2.2 | Estimate distributional consequence bounds under parameter/state uncertainty | PROPOSED |
| C-03.F2.3 | Proposed latency target: < 30s (p95) | PROPOSED |

**SandboxEngine (Separate Abstraction — Phase 10+)**:

| Req ID | Requirement | Status |
|---|---|---|
| C-03.SB.1 | Execute untrusted code actions in isolated, ephemeral sandboxes (`SandboxEngine`), never on the host OS | CONFIRMED |
| C-03.SB.2 | Observe runtime side effects (FS changes, process spawning, attempted network egress) and emit typed `SandboxEvidence` | CONFIRMED |
| C-03.SB.3 | Enforce strict resource limits (CPU, memory, network, disk, time); proposed latency target: < 60s (p95) | CONFIRMED / PROPOSED |
| C-03.SB.4 | Firecracker (preferred candidate) or gVisor (alternative) for production hostile code (Docker alone is NOT sufficient) | FUTURE |

> [!WARNING]
> Docker container isolation alone is **NOT sufficient** for executing untrusted or potentially hostile code. `SandboxEngine` in a production deployment MUST use additional isolation layers (Firecracker, gVisor, or equivalent). Sandbox execution is **not** equated with ground truth.

**Simulation Pipeline**:

```mermaid
flowchart LR
    A["Action Received"] --> F0["F0: Structural & Dependency\n< 500ms target"]
    F0 -->|"High confidence\nClear BLOCK or AUTHORIZE"| D["Decision Engine"]
    F0 -->|"Uncertain or\nMedium/High risk"| AR["Adaptive Refinement"]
    AR -->|"Escalate to F1"| F1["F1: State-Aware Simulation\n< 5s target"]
    F1 -->|"High confidence"| D
    F1 -->|"Still uncertain or\nHigh risk"| AR2["Adaptive Refinement"]
    AR2 -->|"Escalate to F2"| F2["F2: Probabilistic Simulation\n< 30s target"]
    F2 --> D
    SB["SandboxEngine (Phase 10+)\nOptional Runtime Evidence"] -.->|"Typed Evidence Aggregator"| D

    style F0 fill:#e3f2fd,stroke:#1565c0
    style F1 fill:#fff3e0,stroke:#e65100
    style F2 fill:#fce4ec,stroke:#c62828
```

#### C-04: Uncertainty Estimation (P0 — CONFIRMED)

**Objective**: Quantify confidence in simulation predictions so that the decision engine and human reviewers understand how reliable an assessment is.

| Req ID | Requirement | Status |
|---|---|---|
| C-04.1 | Produce calibrated confidence intervals for risk scores | CONFIRMED |
| C-04.2 | Track sources of uncertainty: model uncertainty, data uncertainty, environment staleness | CONFIRMED |
| C-04.3 | Uncertainty decomposition: aleatoric vs. epistemic components | PROPOSED |
| C-04.4 | Uncertainty propagation through dependency graph traversals | CONFIRMED |
| C-04.5 | Calibration validation against ground-truth oracle (research plane only) | CONFIRMED |
| C-04.6 | Uncertainty should trigger adaptive refinement when above configured thresholds | CONFIRMED |

#### C-05: Adaptive Fidelity Selection (P0 — CONFIRMED)

**Objective**: Automatically select the appropriate simulation fidelity level based on risk indicators, current uncertainty, and computational budget.

| Req ID | Requirement | Status |
|---|---|---|
| C-05.1 | Decision logic: if F0 confidence is sufficient and risk is low → decide; else escalate to F1 | CONFIRMED |
| C-05.2 | Decision logic: if F1 confidence is sufficient → decide; else escalate to F2 | CONFIRMED |
| C-05.3 | Respect per-evaluation and per-tenant computational budgets | CONFIRMED |
| C-05.4 | Configurable escalation thresholds (uncertainty, risk score, action type) | CONFIRMED |
| C-05.5 | Track and report fidelity selection statistics for research analysis | CONFIRMED |
| C-05.6 | Support forced-fidelity override for specific action types or policies | PROPOSED |
| C-05.7 | Adaptive budget allocation across concurrent evaluations | FUTURE |

#### C-06: Decision Engine (P0 — CONFIRMED)

**Objective**: Synthesize simulation results, uncertainty estimates, and policy constraints into a final authorization decision.

| Req ID | Requirement | Status |
|---|---|---|
| C-06.1 | Produce one of three decisions: AUTHORIZE, REVIEW, or BLOCK | CONFIRMED |
| C-06.2 | Attach evidence chain: fidelity levels evaluated, scores, uncertainty bounds | CONFIRMED |
| C-06.3 | Respect policy overrides (mandatory BLOCK patterns, mandatory REVIEW thresholds) | CONFIRMED |
| C-06.4 | Record full decision rationale for audit trail | CONFIRMED |
| C-06.5 | Support configurable decision thresholds per tenant and environment | PROPOSED |
| C-06.6 | Provide human-readable decision summary | PROPOSED |
| C-06.7 | Include suggested mitigations for BLOCK and REVIEW decisions | PROPOSED |

#### C-07: Policy Enforcement (P1 — CONFIRMED)

| Req ID | Requirement | Status |
|---|---|---|
| C-07.1 | Policy-as-code framework for defining safety rules | CONFIRMED |
| C-07.2 | Hierarchical policies: global → tenant → environment → action-type | PROPOSED |
| C-07.3 | Support for mandatory BLOCK rules (e.g., production database DROP in any context) | CONFIRMED |
| C-07.4 | Support for mandatory REVIEW rules (e.g., infrastructure changes above a blast radius threshold) | CONFIRMED |
| C-07.5 | Policy versioning and change audit trail | PROPOSED |
| C-07.6 | OPA integration for policy evaluation | FUTURE |
| C-07.7 | Policy simulation: test policy changes against historical evaluations | FUTURE |

#### C-08: Explainable Decisions (P1 — PROPOSED)

| Req ID | Requirement | Status |
|---|---|---|
| C-08.1 | Generate human-readable explanation for every decision | PROPOSED |
| C-08.2 | Show which rules, simulations, and evidence contributed to the decision | PROPOSED |
| C-08.3 | Visualize blast radius and affected dependency paths | PROPOSED |
| C-08.4 | Provide different explanation levels: summary, detailed, technical | PROPOSED |
| C-08.5 | Explanation templates customizable per tenant | FUTURE |

#### C-09: Alternative Action Evaluation (P1 — PROPOSED)

| Req ID | Requirement | Status |
|---|---|---|
| C-09.1 | Counterfactual evaluation: "What if the action were modified to X?" | PROPOSED |
| C-09.2 | Suggest safer alternatives when an action is BLOCKED | PROPOSED |
| C-09.3 | Compare risk profiles of original vs. alternative actions | PROPOSED |
| C-09.4 | Support agent-driven alternative generation | FUTURE |

#### C-10: Runtime Monitoring (P2 — FUTURE)

| Req ID | Requirement | Status |
|---|---|---|
| C-10.1 | Continuous monitoring of live environment state | FUTURE |
| C-10.2 | Automatic digital twin synchronization from live state | FUTURE |
| C-10.3 | Drift detection: alert when twin diverges from live environment | FUTURE |
| C-10.4 | Anomaly detection in executed action behavior | FUTURE |

#### C-11: Controlled Execution (P2 — FUTURE)

| Req ID | Requirement | Status |
|---|---|---|
| C-11.1 | Execute authorized actions through a controlled gateway | FUTURE |
| C-11.2 | Scoped, time-limited credentials for execution | FUTURE |
| C-11.3 | Environment state revalidation immediately before execution | FUTURE |
| C-11.4 | Emergency termination of in-progress actions | FUTURE |
| C-11.5 | Post-execution verification against predicted outcomes | FUTURE |
| C-11.6 | Automated recovery operations for detected failures | FUTURE |

> [!NOTE]
> The Execution Plane (C-11) is **disabled during the research phase**. All Execution Plane capabilities are gated behind Phase 16 security audit completion and conditional production approval.

#### C-12: Multi-Tenancy (P2 — FUTURE)

| Req ID | Requirement | Status |
|---|---|---|
| C-12.1 | Full tenant isolation: data, policies, quotas, evaluation contexts | FUTURE |
| C-12.2 | Per-tenant RBAC with configurable roles | FUTURE |
| C-12.3 | Tenant-scoped resource quotas and rate limiting | FUTURE |
| C-12.4 | Tenant onboarding and offboarding workflows | FUTURE |
| C-12.5 | Cross-tenant analytics (aggregated, anonymized) for platform operators | FUTURE |

---

## 6. Supported Action Types

### 6.1 Action Type Matrix

| Action Type | Enum Value | Description | F0 Support | F1 Support | F2 Support | Status |
|---|---|---|---|---|---|---|
| **Code Snippets** | `CODE_SNIPPET` | Source code in Python, JavaScript, or other languages intended for execution | ✅ | ✅ | ✅ | CONFIRMED |
| **Shell Commands** | `SHELL_COMMAND` | Bash, PowerShell, or other shell commands | ✅ | ✅ | ✅ | CONFIRMED |
| **API Calls** | `API_CALL` | HTTP requests to internal or external APIs | ✅ | ✅ | ⬜ | CONFIRMED |
| **Infrastructure Changes** | `INFRA_CHANGE` | Terraform plans, cloud resource modifications, container orchestration changes | ✅ | ✅ | ⬜ | CONFIRMED |
| **Database Operations** | `DB_OPERATION` | SQL queries, NoSQL operations, schema migrations | ✅ | ✅ | ✅ | CONFIRMED |

> [!NOTE]
> F2 (sandbox execution) support for `API_CALL` and `INFRA_CHANGE` requires mock service infrastructure that is classified as **FUTURE** capability. During the research phase, these action types are evaluated at F0 and F1 only.

### 6.2 Action Type Payloads (Proposed)

| Action Type | Key Payload Fields |
|---|---|
| `CODE_SNIPPET` | `language`, `source_code`, `entry_point`, `arguments`, `required_packages` |
| `SHELL_COMMAND` | `command`, `arguments`, `working_directory`, `environment_variables`, `shell_type` |
| `API_CALL` | `method`, `url`, `headers`, `body`, `authentication_ref`, `expected_status_codes` |
| `INFRA_CHANGE` | `provider`, `resource_type`, `operation` (create/update/delete), `configuration`, `plan_output` |
| `DB_OPERATION` | `dialect`, `query`, `parameters`, `target_database`, `transaction_mode` |

---

## 7. Decision Types

### 7.1 Decision Semantics

SAFE-TWIN produces exactly one of three decisions for every evaluated action:

| Decision | Semantics | When Issued |
|---|---|---|
| **AUTHORIZE** | The system's analysis, at the fidelity levels evaluated, did not identify risk exceeding configured thresholds. The action may proceed. | Low risk score AND high confidence AND no policy violations |
| **REVIEW** | The system cannot make a confident automated decision. Human review is required before the action may proceed. | Medium risk OR insufficient confidence OR policy-mandated review threshold crossed |
| **BLOCK** | The system identified risk exceeding configured thresholds or matched a mandatory block policy. The action must NOT proceed. | High risk score with sufficient confidence OR mandatory block policy match OR critical safety violation detected |

> [!IMPORTANT]
> **AUTHORIZE does not mean safe.** It means the system's analysis — bounded by the fidelity levels evaluated, the accuracy of the digital twin, and the completeness of the policy set — did not identify unacceptable risk. Users and integrators must understand this distinction.

### 7.2 Decision Payload (Proposed)

```
EvaluationDecision:
  - decision_id: UUID
  - action_id: UUID (reference to original ActionRequest)
  - decision: enum (AUTHORIZE, REVIEW, BLOCK)
  - risk_score: float [0.0, 1.0]
  - confidence: float [0.0, 1.0]
  - uncertainty_bounds: {lower: float, upper: float}
  - fidelity_levels_evaluated: list[F0 | F1 | F2]
  - evidence: list[EvidenceItem]
  - policy_matches: list[PolicyMatch]
  - blast_radius: BlastRadiusEstimate
  - explanation: str (human-readable)
  - suggested_alternatives: list[AlternativeAction] (optional)
  - decided_at: datetime (UTC)
  - evaluation_duration_ms: int
  - requires_human_review: bool
  - review_deadline: datetime (optional)
```

### 7.3 Decision Flow

```mermaid
flowchart TD
    Start["Action Received"] --> Validate["Validate & Normalize"]
    Validate --> PolicyPre["Pre-Evaluation Policy Check"]
    PolicyPre -->|"Mandatory BLOCK\npolicy match"| Block["BLOCK\n(policy override)"]
    PolicyPre -->|"Mandatory REVIEW\npolicy match"| ReviewForced["REVIEW\n(policy override)"]
    PolicyPre -->|"No override"| F0["F0 Heuristic Analysis"]

    F0 --> F0Check{"F0 Result"}
    F0Check -->|"High confidence\nLow risk"| Authorize["AUTHORIZE"]
    F0Check -->|"High confidence\nHigh risk"| Block
    F0Check -->|"Uncertain or\nMedium risk"| Adaptive1["Adaptive Refinement"]

    Adaptive1 -->|"Budget allows F1"| F1["F1 Graph Simulation"]
    Adaptive1 -->|"Budget exhausted"| Review["REVIEW\n(budget exhausted)"]

    F1 --> F1Check{"F1 Result"}
    F1Check -->|"High confidence\nLow risk"| Authorize
    F1Check -->|"High confidence\nHigh risk"| Block
    F1Check -->|"Uncertain"| Adaptive2["Adaptive Refinement"]

    Adaptive2 -->|"Budget allows F2"| F2["F2 Sandbox Execution"]
    Adaptive2 -->|"Budget exhausted"| Review

    F2 --> F2Check{"F2 Result"}
    F2Check -->|"Low risk"| Authorize
    F2Check -->|"High risk"| Block
    F2Check -->|"Uncertain"| Review["REVIEW\n(residual uncertainty)"]

    Review --> Human["Human Review Workflow"]
    Human -->|"Approve"| Authorize
    Human -->|"Deny"| Block
    ReviewForced --> Human

    style Block fill:#ffcdd2,stroke:#c62828
    style Authorize fill:#c8e6c9,stroke:#2e7d32
    style Review fill:#fff9c4,stroke:#f9a825
```

---

## 8. Non-Functional Requirements

> [!WARNING]
> All performance targets in this section are **proposed engineering goals**. They have not been benchmarked or achieved. Actual performance will be measured during Phase 9 controlled experiments and reported with statistical confidence intervals.

### 8.1 Performance

| Metric | Target (Proposed) | Measurement Condition | Status |
|---|---|---|---|
| F0 evaluation latency (p95) | < 100ms | Single action, standard complexity | PROPOSED |
| F1 evaluation latency (p95) | < 2s | Graph with ≤ 1,000 nodes | PROPOSED |
| F2 evaluation latency (p95) | < 30s | Container startup + execution + observation | PROPOSED |
| End-to-end (F0 only) latency (p95) | < 200ms | API request to decision response | PROPOSED |
| End-to-end (F0→F2) latency (p95) | < 45s | Full adaptive pipeline, worst case | PROPOSED |
| Concurrent evaluations | ≥ 10 | Single-node deployment | PROPOSED |
| API throughput | ≥ 50 req/s | F0-only evaluations, single node | PROPOSED |

### 8.2 Security

| Requirement | Description | Status |
|---|---|---|
| **SEC-01** | Zero-trust architecture: all inter-service communication authenticated and authorized | CONFIRMED |
| **SEC-02** | Defense-in-depth: multiple independent security layers | CONFIRMED |
| **SEC-03** | Default-deny: actions are blocked unless explicitly authorized by evaluation | CONFIRMED |
| **SEC-04** | Least-privilege: all components operate with minimum required permissions | CONFIRMED |
| **SEC-05** | Tenant isolation: no data leakage between tenants in multi-tenant deployments | CONFIRMED |
| **SEC-06** | RBAC: role-based access control with configurable permission sets | CONFIRMED |
| **SEC-07** | Ephemeral execution environments: sandbox containers destroyed after each evaluation | CONFIRMED |
| **SEC-08** | No untrusted code execution on host: all code execution in isolated containers | CONFIRMED |
| **SEC-09** | Secrets management: no credentials in code, configuration, or logs | CONFIRMED |
| **SEC-10** | gVisor/Firecracker isolation for hostile code (Docker alone NOT sufficient) | FUTURE |
| **SEC-11** | Encrypted data at rest and in transit (TLS 1.3 minimum for transit) | PROPOSED |
| **SEC-12** | Security audit and penetration testing before production deployment | CONFIRMED |

### 8.3 Auditability

| Requirement | Description | Status |
|---|---|---|
| **AUD-01** | Immutable audit log of all evaluation requests and decisions | CONFIRMED |
| **AUD-02** | Full evidence chain: action → fidelity results → uncertainty → policy matches → decision | CONFIRMED |
| **AUD-03** | Log retention policy: configurable per tenant, minimum 90 days proposed | PROPOSED |
| **AUD-04** | Audit log export in machine-readable format (JSON, CSV) | PROPOSED |
| **AUD-05** | Tamper-evident log integrity verification | FUTURE |
| **AUD-06** | Compliance report generation (SOC 2, ISO 27001 mapping) | FUTURE |

### 8.4 Scalability

| Requirement | Description | Status |
|---|---|---|
| **SCL-01** | Modular monolith architecture with clear service boundaries for future extraction | CONFIRMED |
| **SCL-02** | Horizontal scaling of sandbox workers | FUTURE |
| **SCL-03** | Message-queue-based work distribution (RabbitMQ/Celery) | FUTURE |
| **SCL-04** | Kubernetes orchestration for container management | FUTURE |
| **SCL-05** | Database read replicas and connection pooling | FUTURE |
| **SCL-06** | CDN and caching layer for dashboard assets | FUTURE |

### 8.5 Reliability

| Requirement | Description | Status |
|---|---|---|
| **REL-01** | Graceful degradation: if F2 is unavailable, fall back to F1 decision with increased uncertainty | PROPOSED |
| **REL-02** | Evaluation timeout handling: produce REVIEW decision if evaluation exceeds timeout | CONFIRMED |
| **REL-03** | Idempotent evaluation requests: re-submitting the same action produces consistent results | PROPOSED |
| **REL-04** | Health checks and liveness probes for all services | PROPOSED |
| **REL-05** | Availability target: 99.9% for evaluation API (production deployment) | FUTURE |

### 8.6 Observability

| Requirement | Description | Status |
|---|---|---|
| **OBS-01** | Structured logging with correlation IDs across evaluation pipeline | CONFIRMED |
| **OBS-02** | Metrics: evaluation count, latency histograms, decision distribution, fidelity usage | PROPOSED |
| **OBS-03** | OpenTelemetry integration for distributed tracing | FUTURE |
| **OBS-04** | Prometheus metrics endpoint | FUTURE |
| **OBS-05** | Grafana dashboards for operational monitoring | FUTURE |

---

## 9. Client Interfaces

### 9.1 Interface Summary

| Interface | Description | Priority | Phase | Status |
|---|---|---|---|---|
| **REST API** | Primary programmatic interface for action evaluation | P0 | 12 | CONFIRMED |
| **Python SDK** | High-level Python client library | P1 | 13 | CONFIRMED |
| **CLI** | Command-line tool for evaluation, policy management, and diagnostics | P1 | 12 | PROPOSED |
| **Web Console** | React-based dashboard for monitoring, review, and administration | P1 | 12 | CONFIRMED |
| **Agent Integrations** | Pre-built adapters for common AI agent frameworks | P2 | 13 | FUTURE |

### 9.2 REST API (P0 — CONFIRMED)

| Endpoint Group | Key Endpoints (Proposed) | Description |
|---|---|---|
| **Evaluation** | `POST /api/v1/evaluate`, `GET /api/v1/evaluate/{id}` | Submit action for evaluation, retrieve evaluation result |
| **Decisions** | `GET /api/v1/decisions/{id}`, `GET /api/v1/decisions` | Retrieve decision details and history |
| **Reviews** | `GET /api/v1/reviews/pending`, `POST /api/v1/reviews/{id}/approve`, `POST /api/v1/reviews/{id}/deny` | Human review workflow endpoints |
| **Policies** | `GET/POST/PUT/DELETE /api/v1/policies` | Policy CRUD operations |
| **Environments** | `GET/POST /api/v1/environments`, `GET /api/v1/environments/{id}/twin` | Environment and digital twin management |
| **Health** | `GET /api/v1/health`, `GET /api/v1/health/ready` | Liveness and readiness probes |
| **Admin** | `GET /api/v1/admin/metrics`, `GET /api/v1/admin/audit-log` | Administrative and monitoring endpoints |

**API Design Principles**:
- RESTful with JSON request/response bodies
- API versioning via URL path (`/api/v1/`)
- Pydantic-validated request and response schemas
- Standard HTTP status codes
- Pagination, filtering, and sorting for list endpoints
- Rate limiting per API key / tenant

### 9.3 Python SDK (P1 — CONFIRMED)

```
# Proposed SDK usage pattern (illustrative, not final API)

from safe_twin import SafeTwinClient

client = SafeTwinClient(api_url="https://safetwin.example.com", api_key="...")

# Submit an action for evaluation
result = client.evaluate(
    action_type="SHELL_COMMAND",
    payload={"command": "rm -rf /tmp/cache/*"},
    environment="production-web-tier",
)

# Check the decision
if result.decision == "AUTHORIZE":
    # Proceed with execution
    ...
elif result.decision == "REVIEW":
    # Wait for human approval
    approval = client.await_review(result.decision_id, timeout=300)
elif result.decision == "BLOCK":
    # Action blocked; check explanation
    print(result.explanation)
    for alt in result.suggested_alternatives:
        print(f"  Alternative: {alt.description}")
```

### 9.4 CLI (P1 — PROPOSED)

```
# Proposed CLI commands (illustrative)

safetwin evaluate --type shell_command --command "rm -rf /tmp/cache/*" --env production
safetwin evaluate --type code_snippet --file script.py --env staging
safetwin decision get <decision-id>
safetwin reviews list --status pending
safetwin reviews approve <review-id> --reason "Reviewed and safe"
safetwin policy list
safetwin policy apply --file policy.yaml
safetwin health
```

### 9.5 Web Console (P1 — CONFIRMED)

| Feature | Description | Status |
|---|---|---|
| **Evaluation Dashboard** | Real-time view of evaluation pipeline: throughput, latency, decision distribution | CONFIRMED |
| **Review Queue** | Pending human reviews with action details, evidence, and approve/deny controls | CONFIRMED |
| **Decision Explorer** | Search and inspect historical decisions with full evidence chains | PROPOSED |
| **Policy Editor** | Create, edit, test, and deploy safety policies | PROPOSED |
| **Environment Viewer** | Visualize digital twin dependency graphs | PROPOSED |
| **Audit Log Viewer** | Browse and export audit records | PROPOSED |
| **Research Dashboard** | Experiment status, benchmark results, statistical analysis | PROPOSED |

**Technology**: React, TypeScript, with proposed component library (Material UI or similar).

### 9.6 Agent Integrations (P2 — FUTURE)

| Integration Target | Description | Status |
|---|---|---|
| LangChain / LangGraph | Pre-built tool wrapper for LangChain agents | FUTURE |
| AutoGen | Integration adapter for Microsoft AutoGen agents | FUTURE |
| CrewAI | Safety evaluation hook for CrewAI workflows | FUTURE |
| Custom Agent Protocol | Generic webhook-based integration for arbitrary agents | FUTURE |

---

## 10. Research Requirements

### 10.1 Independent Research Plane

The Independent Research Plane enables rigorous, reproducible evaluation of SAFE-TWIN's core hypothesis and safety analysis techniques.

> [!CAUTION]
> The Ground-Truth Oracle must **NEVER** be accessible to the online safety decision engine. This is a **hard architectural constraint** enforced at the code, configuration, and deployment levels.

```mermaid
flowchart TD
    subgraph ResearchPlane["Independent Research Plane"]
        SSG["Synthetic Scenario Generator"]
        Oracle["Ground-Truth Oracle"]
        Baselines["Baseline Algorithms"]
        BM["Benchmark Management"]
        Stats["Statistical Analysis"]
        CalVal["Uncertainty Calibration\nValidation"]
        ExpMgmt["Experiment Management"]
        ReproVerify["Reproducibility Verification"]
    end

    subgraph EvalPlane["Evaluation Data Plane\n(System Under Test)"]
        Pipeline["Evaluation Pipeline\n(F0 → F1 → F2 → Decision)"]
    end

    SSG -->|"Synthetic scenarios\nwith known ground truth"| BM
    BM -->|"Same scenarios"| Pipeline
    BM -->|"Same scenarios"| Baselines
    Pipeline -->|"Predictions"| Stats
    Baselines -->|"Baseline predictions"| Stats
    Oracle -->|"Ground truth labels"| Stats
    Stats -->|"Accuracy, calibration,\ncost analysis"| ExpMgmt
    CalVal -->|"Calibration metrics"| ExpMgmt
    ExpMgmt --> ReproVerify

    Oracle ---|"NEVER connected to"| Pipeline

    linkStyle 7 stroke:#c62828,stroke-width:3px,stroke-dasharray:5
    style Oracle fill:#ffcdd2,stroke:#c62828,stroke-width:2px
```

### 10.2 Research Requirements Table

| Req ID | Requirement | Status |
|---|---|---|
| **RES-01** | Synthetic scenario generation with configurable complexity, risk profiles, and action types | CONFIRMED |
| **RES-02** | Ground-truth oracle that provides known-correct safety labels for synthetic scenarios | CONFIRMED |
| **RES-03** | Oracle strictly isolated from the online evaluation engine (code-level, config-level, deployment-level) | CONFIRMED |
| **RES-04** | Baseline algorithms (random, always-block, always-authorize, threshold-based) for comparison | CONFIRMED |
| **RES-05** | Benchmark freeze: locked scenario sets for consistent cross-experiment comparison | CONFIRMED |
| **RES-06** | Statistical analysis: significance testing, effect sizes, confidence intervals | CONFIRMED |
| **RES-07** | Uncertainty calibration validation: compare predicted confidence to actual accuracy | CONFIRMED |
| **RES-08** | Experiment management: versioned configurations, parameter tracking, result storage | CONFIRMED |
| **RES-09** | Reproducibility verification: re-run experiments and verify consistent results | CONFIRMED |
| **RES-10** | Statistical power analysis to determine required sample sizes before experiments | CONFIRMED |
| **RES-11** | Support for ablation studies: selectively disable components to measure contribution | PROPOSED |
| **RES-12** | Comparative analysis across fidelity levels: F0-only vs. F0+F1 vs. F0+F1+F2 | CONFIRMED |

### 10.3 Experiment Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Design: Define hypothesis & parameters
    Design --> PowerAnalysis: Determine sample size
    PowerAnalysis --> ScenarioGeneration: Generate synthetic scenarios
    ScenarioGeneration --> BenchmarkFreeze: Lock scenario set
    BenchmarkFreeze --> BaselineRun: Run baselines
    BaselineRun --> ExperimentRun: Run SAFE-TWIN evaluation
    ExperimentRun --> Analysis: Statistical analysis
    Analysis --> CalibrationCheck: Validate uncertainty calibration
    CalibrationCheck --> ReproducibilityCheck: Verify reproducibility
    ReproducibilityCheck --> Report: Generate results report
    Report --> [*]

    Analysis --> Design: Refine hypothesis
```

---

## 11. Constraints and Limitations

### 11.1 Confirmed Constraints

| ID | Constraint | Rationale |
|---|---|---|
| **CON-01** | Execution Plane is **disabled** during the research phase | Research must validate evaluation accuracy before enabling live execution |
| **CON-02** | No claim that AUTHORIZE guarantees absolute safety | Probabilistic evaluation has inherent limitations; false negatives are possible |
| **CON-03** | Ground-truth Oracle is never accessible to the online engine | Prevents information leakage that would invalidate experimental results |
| **CON-04** | Docker alone is NOT sufficient isolation for hostile code | Container escapes are well-documented; gVisor/Firecracker required for production |
| **CON-05** | Never execute untrusted code on the host machine | All code execution must occur in isolated, ephemeral sandboxes |
| **CON-06** | Development environment is resource-constrained (16GB RAM, 8C/12T) | Affects local development parallelism and F2 sandbox capacity |
| **CON-07** | Start as modular monolith, not microservices | Reduces operational complexity during research; clear boundaries enable future extraction |
| **CON-08** | Synthetic environments before real infrastructure integration | Controlled evaluation requires known-ground-truth environments first |

### 11.2 Known Limitations

| ID | Limitation | Mitigation |
|---|---|---|
| **LIM-01** | Digital twin fidelity depends on the accuracy and freshness of environment models | Twin staleness scoring (C-02.7); future live synchronization (C-10) |
| **LIM-02** | F0 heuristic rules cannot detect novel attack patterns | Adaptive refinement escalates uncertain F0 results to F1/F2 |
| **LIM-03** | F1 graph simulation cannot capture all runtime behaviors | F2 sandbox provides empirical observation; uncertainty estimation reflects this gap |
| **LIM-04** | F2 sandbox may not perfectly replicate production environment state | Snapshot management and state revalidation; uncertainty bounds reflect replication fidelity |
| **LIM-05** | Latency budget limits analysis depth for time-sensitive actions | Configurable timeout with graceful fallback to REVIEW decision |
| **LIM-06** | Multi-step action sequences may have emergent risks not visible in per-action analysis | Planned: batch evaluation and sequence-aware analysis (FUTURE) |

### 11.3 Assumptions

> [!WARNING]
> The following are **unverified assumptions** that underpin certain design decisions. They must be validated during the research phase and should not be treated as confirmed requirements.

| ID | Assumption | Validation Plan |
|---|---|---|
| **ASM-01** | Multi-fidelity adaptive simulation is more cost-effective than always-F2 evaluation | Phase 9 experiments: compare adaptive vs. fixed-fidelity cost and accuracy |
| **ASM-02** | Uncertainty estimation can be reliably calibrated for safety-critical decisions | Calibration validation against ground-truth oracle in Phase 5–9 |
| **ASM-03** | Dependency graph models are expressive enough to capture meaningful blast radius | Phase 4–5 evaluation against synthetic and real environment topologies |
| **ASM-04** | Synthetic scenarios are representative enough to validate real-world effectiveness | Requires future validation with real-world case studies (Phase 15+) |
| **ASM-05** | F0 heuristics can filter a significant portion of clearly-safe or clearly-dangerous actions | Phase 5 measurement of F0 decision rate and accuracy |

---

## 12. Success Metrics

> [!IMPORTANT]
> All metrics in this section are **proposed targets** for measuring system effectiveness. They have **not been achieved or benchmarked**. Actual values will be determined through Phase 9 controlled experiments and reported with statistical confidence intervals.

### 12.1 Primary Safety Metrics

| Metric | Definition | Proposed Target | Status |
|---|---|---|---|
| **False Authorization Rate (FAR)** | Fraction of harmful actions incorrectly authorized (false negatives) | < 5% | PROPOSED |
| **False Block Rate (FBR)** | Fraction of safe actions incorrectly blocked (false positives) | < 15% | PROPOSED |
| **Review Rate** | Fraction of actions escalated to human review | < 25% | PROPOSED |
| **Harmful Action Detection Rate** | Fraction of harmful actions correctly identified (blocked or sent to review) | > 95% | PROPOSED |

### 12.2 Performance Metrics

| Metric | Proposed Target | Status |
|---|---|---|
| F0 evaluation latency (p95) | < 100ms | PROPOSED |
| F1 evaluation latency (p95) | < 2s | PROPOSED |
| F2 evaluation latency (p95) | < 30s | PROPOSED |
| End-to-end evaluation latency (p50) | < 500ms | PROPOSED |
| Evaluation throughput (F0-only) | ≥ 50 req/s | PROPOSED |

### 12.3 Efficiency Metrics

| Metric | Definition | Proposed Target | Status |
|---|---|---|---|
| **Adaptive Efficiency Ratio** | Fraction of evaluations resolved at F0 without escalation | > 60% | PROPOSED |
| **Unnecessary Escalation Rate** | Fraction of escalated evaluations where lower fidelity would have been sufficient | < 20% | PROPOSED |
| **Computational Cost Ratio** | Average evaluation cost relative to always-F2 baseline | < 0.4x | PROPOSED |

### 12.4 Uncertainty Calibration Metrics

| Metric | Definition | Proposed Target | Status |
|---|---|---|---|
| **Expected Calibration Error (ECE)** | Average gap between predicted confidence and observed accuracy | < 0.05 | PROPOSED |
| **Brier Score** | Mean squared error of probabilistic predictions | < 0.15 | PROPOSED |
| **Calibration Curve R²** | Fit of reliability diagram to perfect calibration line | > 0.95 | PROPOSED |

### 12.5 Research Quality Metrics

| Metric | Definition | Target | Status |
|---|---|---|---|
| **Reproducibility Rate** | Fraction of experiments that reproduce within tolerance | 100% | CONFIRMED |
| **Statistical Power** | Minimum power for primary hypothesis tests | ≥ 0.8 (β ≤ 0.2) | CONFIRMED |
| **Significance Level** | Type I error rate threshold | α = 0.05 | CONFIRMED |

---

## 13. Out of Scope

The following capabilities are explicitly **out of scope** for SAFE-TWIN:

| ID | Out-of-Scope Item | Rationale |
|---|---|---|
| **OOS-01** | Real-time video or audio analysis | SAFE-TWIN evaluates structured, discrete actions, not continuous media streams |
| **OOS-02** | Natural language actions without structure | Actions must be machine-parseable (code, commands, API specs); free-text intent descriptions are not evaluable by the simulation pipeline |
| **OOS-03** | General AI alignment | SAFE-TWIN is a pre-execution safety evaluation tool, not a solution to the broader AI alignment problem |
| **OOS-04** | Real-time network intrusion detection | SAFE-TWIN evaluates proposed actions, not live network traffic patterns |
| **OOS-05** | AI model training safety | SAFE-TWIN evaluates agent *actions*, not the training process of the agent's underlying model |
| **OOS-06** | Social engineering or phishing detection | SAFE-TWIN operates on structured technical actions, not human communication |
| **OOS-07** | Hardware-level security | SAFE-TWIN operates at the software/infrastructure layer; hardware supply chain or firmware-level threats are out of scope |
| **OOS-08** | End-user identity verification | SAFE-TWIN verifies *actions*, not the identity of the person who initiated the agent. IAM is an infrastructure concern, not a safety evaluation function |

---

## 14. Requirement Status Legend

Throughout this document, every requirement is tagged with one of three status labels:

| Status | Meaning | Implications |
|---|---|---|
| **CONFIRMED** | Requirement is committed and planned for implementation in the specified phase | Included in architecture design, schema planning, and test coverage |
| **PROPOSED** | Requirement is under consideration; design direction is established but not yet committed | May change based on research findings, feasibility analysis, or priority review |
| **FUTURE** | Requirement is envisioned but deferred beyond the current planning horizon | Not included in current phase planning; subject to significant change or removal |

### Status Distribution Summary

| Status | Count | Percentage |
|---|---|---|
| CONFIRMED | ~65 | ~52% |
| PROPOSED | ~38 | ~31% |
| FUTURE | ~21 | ~17% |

> [!NOTE]
> Counts are approximate and reflect the initial PRD draft. They will be updated as requirements are refined through phase execution and research findings.

---

## 15. Open Questions

The following questions remain unresolved and require further analysis, experimentation, or stakeholder input:

| ID | Question | Affects | Expected Resolution |
|---|---|---|---|
| **OQ-01** | What is the optimal set of F0 heuristic rules for initial deployment? | C-03 (F0) | Phase 5 experimentation |
| **OQ-02** | What uncertainty threshold should trigger F0→F1 escalation? | C-05 (Adaptive Selection) | Phase 6 experimentation; likely configurable per tenant |
| **OQ-03** | How should blast radius severity be weighted across different resource types? | C-03 (F1), C-06 (Decision Engine) | Phase 4–5 analysis with synthetic environments |
| **OQ-04** | What is the minimum digital twin fidelity required for F1 simulation to be meaningful? | C-02 (Digital Twin) | Phase 4 evaluation |
| **OQ-05** | How should the system handle actions targeting environments with no digital twin? | C-02, C-06 | Architecture decision; likely default to REVIEW |
| **OQ-06** | What is the appropriate human review SLA for REVIEW decisions? | C-06 (Decision Engine) | Organizational policy; configurable per tenant |
| **OQ-07** | Should the system support "dry-run" mode where all decisions are logged but not enforced? | C-01, C-06 | Phase 12 design decision |
| **OQ-08** | What is the right balance between FAR and FBR for initial deployment? | Success Metrics | Phase 9 experiments and stakeholder input |
| **OQ-09** | How should multi-step action sequences be decomposed for evaluation? | C-01 (Action Intake) | Phase 6 research; currently per-action evaluation only |
| **OQ-10** | What is the minimum viable set of action types for the initial research evaluation? | Section 6 | Phase 2 decision; likely CODE_SNIPPET and SHELL_COMMAND |

---

## 16. Revision History

| Version | Date | Author | Changes |
|---|---|---|---|
| 1.0 | 2026-11-30 | SAFE-TWIN Architecture Team | Initial PRD: full capability matrix, decision semantics, NFRs, research requirements, constraints, success metrics |

---

> **Document End** — SAFE-TWIN Product Requirements Document v1.0
