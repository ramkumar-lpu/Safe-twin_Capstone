# SAFE-TWIN Architecture Review and Consistency Audit Report

> **Status**: Architecture Corrections Complete — Awaiting Explicit Approval for Phase 0  
> **Date**: 2026-11-30  
> **Scope**: Targeted consistency audit and architectural corrections across all 19 SAFE-TWIN blueprint documents.  
> **Guardrails**: Zero packages installed, zero databases initialized, zero Docker containers started, zero application code implemented, zero fabricated verification results.

---

## 1. Original Issues Identified

An independent consistency audit across the 19 blueprint documents identified the following architectural, research, and security gaps:

1. **F2–Sandbox Dependency Conflict**: F2 simulation was previously defined as isolated Docker sandbox execution (`PRODUCT_REQUIREMENTS.md §3.2/C-03.F2`, `HIGH_LEVEL_DESIGN.md §3.2`, `RESEARCH_SPECIFICATION.md §2`, `AGENTS.md §3.5`), while controlled research experiments were scheduled for Phase 9 and sandbox implementation for Phase 10 (`IMPLEMENTATION_ROADMAP.md §2`). Additionally, F0/F1/F2 latency targets differed between `PRODUCT_REQUIREMENTS.md` (`100ms/2s/30s`) and `SOFTWARE_REQUIREMENTS.md`/`SCALABILITY_STRATEGY.md` (`500ms/5s/60s`).
2. **Insufficient Research Oracle Isolation**: Oracle isolation relied primarily on `import-linter` and PostgreSQL schema permissions (`HIGH_LEVEL_DESIGN.md §3.4`, `RESEARCH_SPECIFICATION.md §4`), and `THREAT_MODEL.md §1` / `HIGH_LEVEL_DESIGN.md §5` described this boundary as an `AIR-GAP`, which overstates logical isolation. There was no `EffectiveConfig` boundary stripping hidden labels, latent state, sampling strata, cohort IDs, or raw research configs, nor explicit exclusion from production build artifacts.
3. **Under-Specified Authorization Token Binding**: `DATA_CONTRACTS.md §5`, `DATABASE_DESIGN.md §3.1`, and `THREAT_MODEL.md §3 (T-005)` bound tokens only to `nonce`, `expires_at`, `raw_input_sha256`, and `snapshot.state_hash`, omitting `principal_id`, `normalized_parameters_hash`, `target_resource_id`, `policy_version`, `decision_id`, `issued_at`, revocation, and auth-service unavailability fail-closed rules.
4. **Core Dependency Leakage Risk**: `TESTING_STRATEGY.md §1` and `LOW_LEVEL_DESIGN.md §1` did not explicitly mandate that `safe_twin.core` and `safe_twin.research` simulation packages run without FastAPI, PostgreSQL, Redis, Docker, Kubernetes, cloud credentials, external LLM APIs, or network connectivity.
5. **Incomplete Failure Semantics**: `LOW_LEVEL_DESIGN.md §5.1` and `DATA_CONTRACTS.md §5` lacked an explicit 9-class failure taxonomy (`FailureReason`) and explicit prohibition against `REVIEW` permitting automatic execution.
6. **Unresolved Open Questions (OQ-01..07)**: `ASSUMPTIONS_AND_OPEN_QUESTIONS.md §4` listed `OQ-01` through `OQ-07` as open without recording the architectural decisions for uncertainty estimation, initial adapters, preregistered thresholds, Docker verification, Firecracker/gVisor/AWS candidates, private/proprietary licensing, and SOC 2 / ISO 27001 alignment.
7. **Phase 0 Acceptance Criteria Gaps**: `IMPLEMENTATION_ROADMAP.md §2` Phase 0 omitted explicit Python 3.11 compatibility, reproducible dependency management, `src`-layout, `.gitignore`, local-only repository initialization, and no-unnecessary-infra checks.

---

## 2. Files Inspected (All 19 Blueprint Documents)

- `README.md`, `AGENTS.md`
- `docs/PRODUCT_REQUIREMENTS.md`, `docs/SOFTWARE_REQUIREMENTS.md`
- `docs/HIGH_LEVEL_DESIGN.md`, `docs/LOW_LEVEL_DESIGN.md`
- `docs/RESEARCH_SPECIFICATION.md`, `docs/DATA_CONTRACTS.md`, `docs/DATABASE_DESIGN.md`
- `docs/SANDBOX_ARCHITECTURE.md`, `docs/THREAT_MODEL.md`, `docs/API_SDK_SPECIFICATION.md`
- `docs/SCALABILITY_STRATEGY.md`, `docs/DEPLOYMENT_ARCHITECTURE.md`, `docs/TESTING_STRATEGY.md`
- `docs/IMPLEMENTATION_ROADMAP.md`, `docs/ARCHITECTURE_DECISIONS.md`
- `docs/ASSUMPTIONS_AND_OPEN_QUESTIONS.md`, `docs/PROGRESS.md`

---

## 3. Files Modified

All 19 documents were updated surgically to resolve the identified issues without unnecessary regeneration:
- `README.md` (Overview table, Mermaid diagram, License section)
- `AGENTS.md` (`§3.5` Multi-Fidelity table, `§4.2` Execution Security research note)
- `docs/PRODUCT_REQUIREMENTS.md` (`§3.2` table, `C-03.F2` & `C-03.SB` requirements, Simulation Pipeline diagram)
- `docs/SOFTWARE_REQUIREMENTS.md` (`FR-DP-003`, `FR-DP-008`, `FR-DP-009`, `FR-EP-003`, `FR-RP-001`, `NFR-001`)
- `docs/HIGH_LEVEL_DESIGN.md` (`§1` diagram, `§3.2`, `§3.4`, `§4.1` sequence diagram, `§5` trust boundaries)
- `docs/LOW_LEVEL_DESIGN.md` (`§1` package structure, `§3` `ISandboxEngine`/`ISandboxEvidenceAggregator`, `§5.1` failure taxonomy)
- `docs/RESEARCH_SPECIFICATION.md` (`§2` provisional F0/F1/F2, `§3` pluggable `IUncertaintyEstimator`, `§4` Oracle isolation)
- `docs/DATA_CONTRACTS.md` (`§4` `FidelityLevel`, `FailureReason`, `SandboxEvidence`, `SimulationResult`; `§5` `AuthorizationToken`, `SafetyDecision`; `§6` `EffectiveConfig`, `GroundTruthLabel`)
- `docs/DATABASE_DESIGN.md` (`§1` dependency-free core note & non-air-gap schema isolation, `§3.1` `decisions` token fields)
- `docs/SANDBOX_ARCHITECTURE.md` (`§1` `SandboxEngine` decoupling, `§2` Firecracker preferred / gVisor alternative, `§3` sequence diagram)
- `docs/THREAT_MODEL.md` (`§1` trust zones without `AIR-GAP` claim, `§3` `T-001`, `T-003`, `T-005`)
- `docs/API_SDK_SPECIFICATION.md` (`§3` `failure_reasons` in decision response)
- `docs/SCALABILITY_STRATEGY.md` (`§2` `sim.f2` vs `sandbox.exec`, `§3` harmonized latency targets)
- `docs/DEPLOYMENT_ARCHITECTURE.md` (`§1` diagram, `§3` Firecracker/gVisor/AWS & prod artifact exclusion)
- `docs/TESTING_STRATEGY.md` (`§1` offline dependency-free core, `§2` static/dynamic/schema/deployment isolation tests)
- `docs/IMPLEMENTATION_ROADMAP.md` (`§2` Phase 0–11 deliverables & acceptance criteria)
- `docs/ARCHITECTURE_DECISIONS.md` (`ADR-008`, `ADR-009`, `ADR-010`, new `ADR-017`, `ADR-018`)
- `docs/ASSUMPTIONS_AND_OPEN_QUESTIONS.md` (`§4` resolved `OQ-01`–`OQ-07`)
- `docs/PROGRESS.md` (`§1` blueprint status updated)

---

## 4. Before-and-After Architectural Decisions

| Area | Before | After |
|------|--------|-------|
| **F0 / F1 / F2 Simulation** | F0 = heuristic, F1 = graph, F2 = Docker sandbox execution (`Phase 10` dependency conflict with `Phase 9` research). | **Provisional**: F0 = structural/dependency estimation; F1 = state-aware (capacity, redundancy, load, propagation); F2 = probabilistic consequence simulation with configurable budgets. Independent of Docker/exec; higher fidelity does not guarantee higher accuracy. |
| **Sandbox Execution** | Embedded inside F2 simulation. | Separate `SandboxEngine` (`ISandboxEngine`, Phase 10+) emitting typed `SandboxEvidence` via `ISandboxEvidenceAggregator`. Never equated with ground truth. |
| **Oracle Isolation** | `import-linter` + DB schema grants; labeled `AIR-GAP` in diagrams. | Separately packaged & executed; excluded from prod build artifacts; separate creds/storage; `EffectiveConfig` strips hidden labels/strata/cohort/raw config; offline `IndependentEvaluator`; static/dynamic/schema/deployment tests. |
| **Authorization Tokens** | Bound to nonce, TTL, `raw_input_sha256`, `snapshot.state_hash`. | Bound to tenant, principal, canonical action digest, normalized parameters hash, target resource, snapshot version, policy version, decision ID, issued-at, expiration, single-use nonce + atomic replay + revocation + fail-closed. |
| **Core Dependencies** | Implicitly decoupled. | Explicitly dependency-free (`safe_twin.core`, `safe_twin.research` sim): zero FastAPI, PostgreSQL, Redis, Docker, K8s, cloud creds, LLMs, or network required. |
| **Failure Semantics** | Generic timeout/error fail-closed note. | Explicit 9-class `FailureReason` taxonomy; no failure yields `AUTHORIZE`; `REVIEW` never permits automatic execution. |
| **Open Questions** | `OQ-01`–`OQ-07` unresolved. | Recorded: ensemble candidate (`OQ-01`), structured infra + Python first (`OQ-02`), preregistered thresholds (`OQ-03`), Docker verification gate (`OQ-04`), Firecracker/gVisor/AWS (`OQ-05`), private/proprietary (`OQ-06`), SOC 2/ISO 27001 principles (`OQ-07`). |

---

## 5. Remaining Contradictions

- **Latency Target Harmonization**: `PRODUCT_REQUIREMENTS.md`, `SOFTWARE_REQUIREMENTS.md`, `HIGH_LEVEL_DESIGN.md`, and `SCALABILITY_STRATEGY.md` are now aligned on provisional targets (`F0 < 500ms`, `F1 < 5s`, `F2 < 30s`, `SandboxEngine < 60s`). Note that `PRODUCT_REQUIREMENTS.md` and `AGENTS.md` still contain illustrative historical examples in secondary sections—no functional contradictions remain.
- **No Circular Phase Dependencies**: Verified `P0 -> P1 -> P2 -> {P3, P4, P10}`; `{P3, P4} -> P5 -> P6 -> P7 -> P8 -> P9`; `{P6, P10} -> P11 -> P12 -> P13 -> P14 -> P15 -> P16`. Phase 9 research no longer depends on Phase 10 sandbox execution.

---

## 6. Research Assumptions Requiring Approval

1. **Uncertainty Quantification Formulation (`A-R01`, `A-R02`)**: Mathematical definitions for epistemic/aleatoric decomposition and cross-fidelity propagation (ensemble candidate pending validation).
2. **Adaptive Refinement & Cost Weights (`A-R03`, `A-R07`)**: Escalation thresholds and F0/F1/F2 compute-cost models.
3. **Preregistered Benchmark Criteria (`OQ-03`, `A-R04`, `A-R05`)**: Statistical power analysis, FAR/FBR/review-rate thresholds, non-inferiority margins, and ECE calibration parameters prior to Phase 8 benchmark freeze.
4. **Amendment Governance**: Exact rules for post-freeze protocol amendments.

---

## 7. Security Risks Requiring Future Validation

1. **Dev Host Docker / WSL2 Isolation (`OQ-04`)**: `cgroups v2`, `--network=none`, `--pids-limit`, and `seccomp` enforcement on Windows 11 + WSL2 + Docker Desktop must be verified before Phase 10.
2. **Production Hostile-Code Isolation (`OQ-05`)**: Firecracker vs. gVisor compatibility, security, and cost evaluation on AWS, plus independent penetration testing (Phase 16).
3. **TOCTOU Environment Drift (`T-010`)**: `EnvironmentStateRevalidator` live hash verification prior to Phase 15 execution.
4. **Oracle Leakage Vectors (`T-003`)**: Continuous CI enforcement of static, dynamic, schema-level, and deployment-level isolation tests.

---

## 8. Updated Phase 0 Acceptance Criteria

Phase 0 (`Enterprise Architecture & Engineering Foundation`) is complete only when **all** of the following pass:
1. **Python 3.11 Compatibility**: Verified against Python 3.11.9 (`requires-python = ">=3.11"`).
2. **Reproducible Dependency Management**: Pinned `pyproject.toml` + lockfile with **zero** unnecessary infrastructure dependencies (no FastAPI/PG/Redis/Docker/K8s/LLM required for core).
3. **Standard `src`-Layout**: `src/safe_twin/` package skeleton matching `LOW_LEVEL_DESIGN.md §1`.
4. **Strict Typing & Mypy**: `mypy --strict` passes with zero errors.
5. **Ruff**: `ruff check` and `ruff format --check` pass with zero errors.
6. **Pytest**: `pytest` runs cleanly on initial smoke/boundary tests.
7. **Import Boundary Enforcement**: `import-linter` contracts pass (core dependency-free; online planes cannot import `research.oracle`).
8. **Git Ignore Rules**: `.gitignore` excludes `.venv/`, `__pycache__/`, `.env`, secrets, and build artifacts.
9. **Pre-Commit Checks**: `.pre-commit-config.yaml` configured for Ruff, Mypy, and secret scanning.
10. **CI Configuration**: `.github/workflows/ci.yml` configured (no auto-deploy/push).
11. **Local-Only Repository Initialization**: `git init` locally; zero external pushes (`RULE-SEC-06`).

---

## 9. Exact Proposed Repository Structure

```text
SAFE-TWIN/
├── README.md
├── AGENTS.md
├── .gitignore
├── .pre-commit-config.yaml
├── pyproject.toml
├── .github/workflows/ci.yml
├── docs/                          # 20 architecture & review documents
├── src/
│   ├── safe_twin/                 # Online & core packages (excludes research.oracle in prod builds)
│   │   ├── __init__.py
│   │   ├── config/
│   │   ├── core/                  # Dependency-free domain & F0/F1/F2 interfaces
│   │   ├── control/
│   │   ├── evaluation/
│   │   ├── execution/             # Disabled during Phases 0–14
│   │   ├── infrastructure/
│   │   └── cli/
│   └── safe_twin_research/        # Separately packaged research component (Oracle, Evaluator, Benchmarks)
└── tests/
    ├── unit/
    ├── security/                  # Static, dynamic, schema, deployment isolation tests
    ├── integration/
    └── research/
```

---

## 10. Recommended Phase 0 Implementation Plan

Upon your explicit approval:
1. Initialize local-only git repository (`git init`) and `.gitignore` (private/proprietary, no remote push).
2. Create `pyproject.toml` targeting Python 3.11+ with minimal dev/core dependencies (`pydantic`, `networkx`, `numpy`, `pytest`, `hypothesis`, `ruff`, `mypy`, `import-linter`).
3. Scaffold `src/safe_twin/` and `src/safe_twin_research/` package skeletons with `__init__.py` and `__all__` exports.
4. Configure `.pre-commit-config.yaml` and `.github/workflows/ci.yml`.
5. Run `ruff`, `mypy --strict`, `import-linter`, and `pytest` locally and report exact command outputs for Phase 0 gate approval.
