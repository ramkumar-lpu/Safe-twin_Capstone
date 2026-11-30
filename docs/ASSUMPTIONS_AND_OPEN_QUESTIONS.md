# SAFE-TWIN Assumptions and Open Questions

> **Status**: Architecture Blueprint — Pre-Implementation  
> **Last Updated**: 2026-11-30  
> **Purpose**: Strictly separate confirmed requirements from proposed architectural choices, unverified research assumptions, future capabilities, and open questions requiring human approval.

---

## 1. Confirmed Requirements (Non-Negotiable)

- Four-plane architecture (Control, Evaluation Data, Execution, Independent Research).
- Supported decisions: `AUTHORIZE`, `REVIEW`, `BLOCK`; system must **never** claim authorization guarantees absolute safety.
- Multi-fidelity simulation (`F0 / F1 / F2`) with uncertainty-aware adaptive refinement.
- Synthetic environments first; Execution Plane disabled for real infrastructure during initial research.
- Strict Research Oracle isolation (never accessible to online engine).
- Zero-trust, defense-in-depth, default-deny, tenant isolation, RBAC, tamper-evident audit logs.
- Never execute untrusted code on the host OS; Docker alone is insufficient for hostile code.
- Modular monolith first; no unnecessary dependencies or premature distribution.

---

## 2. Proposed Architectural Decisions (Subject to Phase-Gate Review)

- **Stack**: Python 3.11+, FastAPI, Pydantic v2, NetworkX, NumPy, SciPy, Scikit-learn, PostgreSQL 15+, Redis 7+, React + TypeScript.
- **Async/Scale Path**: `asyncio` in-process orchestration initially -> Celery + RabbitMQ in Phase 14 -> Kubernetes in Phase 14+/16.
- **Production Sandbox**: gVisor or Firecracker microVMs (pending Phase 10/16 validation).
- **Graph Scale**: NetworkX in-memory initially; Neo4j only if measured graph scale requires it.

---

## 3. Unverified Research Assumptions (Pending Phases 3–9)

| ID | Assumption / Pending Specification | Impacted Phase(s) |
|----|------------------------------------|-------------------|
| **A-R01** | Exact mathematical formulation for epistemic vs. aleatoric uncertainty estimation. | Phase 5, 7 |
| **A-R02** | Uncertainty propagation rules across `F0 -> F1 -> F2` transitions. | Phase 5, 6 |
| **A-R03** | Adaptive refinement escalation thresholds and budget-allocation function. | Phase 6, 9 |
| **A-R04** | Calibration metric definitions (ECE bin count, Brier score weighting) and acceptability targets. | Phase 7, 8 |
| **A-R05** | Statistical power analysis parameters (effect size, alpha, power, required scenario count). | Phase 8 |
| **A-R06** | Synthetic-to-real transferability of F0/F1/F2 behavior and uncertainty calibration. | Phase 9, 15 |
| **A-R07** | Computational cost model weights comparing F0, F1, and F2 wall-clock/CPU costs. | Phase 6, 8 |

---

## 4. Resolved & Open Architectural Questions

| ID | Question | Resolution / Status | Blocking Phase |
|----|----------|---------------------|----------------|
| **OQ-01** | Uncertainty quantification method | **RESOLVED**: Use a pluggable `IUncertaintyEstimator` interface. Ensemble-based uncertainty estimation is the initial candidate requiring scientific validation. | Phase 5 |
| **OQ-02** | Minimum viable language/action adapters | **RESOLVED**: Begin with structured synthetic infrastructure actions. Python is the first planned code adapter. Bash and SQL are future adapters. | Phase 1 / 10 |
| **OQ-03** | FAR / FBR / Review Rate acceptability criteria | **RESOLVED (Process)**: FAR, FBR, review-rate thresholds, non-inferiority margins, and statistical acceptance criteria must be preregistered and validated before benchmark freeze. Do not invent final numerical thresholds. | Phase 8 |
| **OQ-04** | Local Docker Desktop / WSL2 verification | **RESOLVED (Gate)**: Docker runtime, virtualization, resource enforcement, and network isolation verification are mandatory before sandbox implementation. | Phase 10 |
| **OQ-05** | Production sandbox runtime & cloud target | **RESOLVED (Candidates)**: **Firecracker** is the preferred production isolation candidate; **gVisor** is an alternative. **AWS** is the proposed deployment target. Final selection requires compatibility, security, and cost evaluation. | Phase 14 / 16 |
| **OQ-06** | Repository license | **RESOLVED**: Keep the repository **private and proprietary** pending explicit licensing approval. Do not introduce an open-source license. | Phase 0 |
| **OQ-07** | Compliance frameworks | **RESOLVED (Principle)**: Design toward **SOC 2** and **ISO 27001** security principles. Assess regulatory applicability separately. Do not claim certification or legal compliance. | Phase 11 / 16 |

---

## 5. Out-of-Scope / Future Capabilities

- **Out of Scope**: Real-time video/audio analysis, unstructured natural-language actions without canonical normalization, general AI alignment research, Electron/Chromium/Tauri desktop wrappers unless explicitly requested later.
- **Future Capabilities (Phases 12–16+)**: Live infrastructure digital twin synchronization, controlled execution with scoped short-lived credentials, autonomous recovery/rollback, multi-region Kubernetes deployment.
