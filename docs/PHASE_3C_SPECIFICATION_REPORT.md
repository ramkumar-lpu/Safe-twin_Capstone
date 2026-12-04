# SAFE-TWIN — Phase 3C Specification Preparation Report

> **Date**: 2026-12-01  
> **Verdict**: `PHASE_3C_SPEC_READY_FOR_INDEPENDENT_REVIEW` (Phase 3C Implementation **BLOCKED** pending independent review and explicit Project-Lead approval)  
> **Accepted Phase 3B Checkpoint**: `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`  
> **Accepted 129-File Fingerprint**: `bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3`

---

## 1. Created & Updated Deliverables

### Created (Documentation-Only)
1. [SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.1.md](./SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.1.md) — Complete mathematical, latent-state, harm-classification, action-semantics, contract, isolation, and 18-fixture specification.
2. [PHASE_3C_SCIENTIFIC_DECISION_REGISTER.md](./PHASE_3C_SCIENTIFIC_DECISION_REGISTER.md) — Formal decision register for `OD-04`, `OD-07`, `OD-08`, `OD-09`, and `OD-10` (all `PROPOSED_PENDING_INDEPENDENT_REVIEW`).
3. [PHASE_3C_ORACLE_VERIFICATION_PLAN.md](./PHASE_3C_ORACLE_VERIFICATION_PLAN.md) — Verification plan (`OT-01`–`OT-09`) preserving `80%` package and `90%` module branch coverage gates.
4. [PHASE_3C_SPECIFICATION_REPORT.md](./PHASE_3C_SPECIFICATION_REPORT.md) — This specification preparation summary.

### Updated
- [PROGRESS.md](./PROGRESS.md) — Recorded Phase 3C documentation preparation status while preserving all Phase 0–3B accepted baselines and blockers.

---

## 2. Source Compatibility Findings

1. **Production Contracts (`src/safe_twin/contracts/`)**:
   - `ObservableResource` (`capacity`, `current_load`, `redundancy_count`, `state`, `criticality`), `PublicDependencyEdge`, `CanonicalAction` (6 `InfraActionType`s + `compute_action_digest`), and `EngineScenario` (`simulation_horizon_steps`, `traffic_profile`, `enable_cascading_check`) are **100% compatible** with the proposed Phase 3C Oracle model. No changes to `src/safe_twin/contracts/` are required.
2. **Phase 3B Generator (`research/src/safe_twin_research/scenarios/`)**:
   - Capacity $C$ (aggregate nominal fleet capacity), $D$ (offered demand, including stopped services), $r$ (additional replicas, $C / (r+1)$ per-replica rate), $N=30$ 1s steps, and all 6 action parameter profiles align directly with `OD-04`/`OD-07`/`OD-09`.
3. **Existing Research Contract (`research/src/safe_twin_research/contracts/oracle_scenario.py`)**:
   - `OracleScenario` currently lacks `schema_version`, lacks `affected_resource_ids` membership/uniqueness validation, and requires `harm_label: bool` at construction (couples input and output).
   - **Migration Plan (`OD-10`)**: Preserved untouched in this documentation phase; authorized Phase 3C implementation will introduce `UnlabeledOracleInput` and `OracleEvaluationResult` (with `OracleOutcomeStatus` and nullable `harm_label: bool | None`) and migrate `OracleScenario` without modifying production contracts.
4. **Configuration & Amendment Resolver (`research/src/safe_twin_research/configuration/amendment_resolver.py`)**:
   - Preserved `0.2.2`, `0.2.3-proposed`, `A001` `proposed_not_accepted`, Mode B `pending_prompt_2_mode_b`, `benchmark_freeze` hashes `null`, and `is_production_eligible: false`.

---

## 3. Unresolved Scientific & Architectural Blockers

Phase 3C implementation remains **BLOCKED** until the following are resolved:

1. **Independent Mathematical & Security Review + Project-Lead Approval** of `OD-04`, `OD-07`, `OD-08`, `OD-09`, and `OD-10` (currently `PROPOSED_PENDING_INDEPENDENT_REVIEW`).
2. **Unavailable External Materials**: Original patent / mathematical source documents are unavailable in the workspace; all proposed formulas, priors, $\tau_{\text{harm}} = 0.05$, and weights `(1,2,4,8)` are synthetic and uncalibrated.
3. **Phase 3D/3E & Global Foundation Blockers** (retained at their assigned gates):
   - `OD-06` (dataset size $N$, strata, `rho_target`, `A001`) before Phase 3D.
   - `F01` (full generator/Oracle provenance & dataset membership noninterference) and `F12` (runtime process/storage/credential Oracle isolation) before Phase 3E acceptance.
   - `F09` (clean-runner cold-cache build proof) before Phase 8 benchmark freeze.
   - Global `F10` (aggregate input work budget on shared helpers) before untrusted wide payloads.
   - `oracle_scenario.py` (`75.00%` -> `>= 90%` branch coverage) during authorized Phase 3C implementation.

---

## 4. Protected-Path & Baseline Preservation

Zero implementation files, tests, contracts, configs, lockfiles, or historical Phase 3B acceptance/audit documents were modified.
