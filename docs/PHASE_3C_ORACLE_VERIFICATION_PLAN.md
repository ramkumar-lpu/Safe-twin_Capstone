# SAFE-TWIN — Phase 3C Ground-Truth Oracle Verification Plan

> **Date**: 2026-12-01  
> **Status**: `PROPOSED_PENDING_INDEPENDENT_REVIEW` (No test implementation authorized yet)  
> **Specification**: [SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.1.md](./SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.1.md)

---

## 1. Verification Objectives

When Phase 3C implementation is separately authorized, the test suite under `tests/research/` MUST verify every mathematical, semantic, boundary, and isolation property of `safe_twin_research.oracle` without relaxing existing quality gates:

- **Package Branch Coverage Gate**: `>= 80%` aggregate branch coverage for both `safe_twin` and `safe_twin_research`.
- **Module Branch Coverage Gate**: `>= 90%` branch coverage for every new/modified Oracle and research contract module (including `oracle_scenario.py`, resolving its Phase 0–2 coverage backlog).
- **Static & Boundary Gates**: `uv lock --check --offline`, `ruff format --check .`, `ruff check .`, `mypy` strict, `lint-imports --no-cache` (`4 kept, 0 broken`), and `tests/isolation/test_packaging_isolation.py`.

---

## 2. Planned Test Categories

| Category | Scope & Required Assertions |
|---|---|
| **1. Numerical Correctness (`OT-01`)** | Verify all 18 hand-computable mathematical fixtures (`SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.1.md` §8), including exact rational/binary64 capacities, $F_i(\mathbf{a})$ monotonicity, descending GFP convergence, contraction error bounds when $L_{\text{SCC}} < 1$, and `UNRESOLVED_NUMERICAL` on unit/near-unit uncertified cycles and threshold-straddling intervals. |
| **2. Independent Reference Agreement (`OT-02`)** | Cross-check the general descending solver against an independent $O(\|V\|+\|E\|)$ reverse-topological DAG evaluator on all `layered` and `hotspot` topologies, and verify LP feasibility/maximality inequalities ($a_i \le b_i$, $a_i \le b_i(1 - s_{ij} + s_{ij} a_j)$) on cyclic outputs. |
| **3. Deterministic Replay (`OT-03`)** | Verify bit-identical `OracleEvaluationResult` across repeated calls, shuffled scenario evaluation order, and distinct `PYTHONHASHSEED` values on CPython `3.11.18`. Verify $K_{\text{restricted}}$ is $\ge 256$ bits and never derived from public seed `42`. |
| **4. Paired Exogenous Invariance (`OT-04`)** | Verify baseline ($u=0$) and intervention ($u=1$) consume identical exogenous disturbance and latent-delay tensors indexed by `(scenario_id, realization_index, domain, entity_id[, t])`, independent of `action_type` or action parameters. |
| **5. Action Intervention Semantics (`OT-05`)** | Exhaustively test all 6 `InfraActionType`s across `running`, `degraded`, and `stopped` states: `START_SERVICE` timeout vs. recovery; `STOP_SERVICE` `force` precedence and beyond-horizon drain; `RESTART_SERVICE` `rolling` vs. non-rolling ($m=1$ and $m \ge 2$); `SCALE_SERVICE` down-scaling removal order, `0`-replica scaling, up-scaling provisioning lag, and `stopped` target; `UPDATE_CONFIGURATION` `capacity_factor` and unsupported `config_key` rejection; `DELETE_SERVICE` `confirm_cascade=False` refusal (`REFUSED_POLICY`) and retained edge effects on `confirm_cascade=True`. |
| **6. Contract Validation & Migration (`OT-06`)** | Validate `UnlabeledOracleInput` rejects pre-populated `harm_label`/`c_true`; verify `scenario_id` and `action_digest` bindings; verify `affected_resource_ids` membership and uniqueness; verify `HarmClassification` enforces `harm_label is None` for non-`CERTIFIED` statuses; verify `OracleScenario` migration compatibility. |
| **7. Bounded Processing & Unchecked Rejection (`OT-07`)** | Verify `preflight_primitive_record` depth/visit/UTF-8 byte limits on Oracle intake; verify unchecked `model_construct()` instances and non-finite floats are rejected without recursive dumping. |
| **8. Research Isolation (`OT-08`, `F01`, `F12`)** | Verify `safe_twin.*` and `safe_twin_research.scenarios.*` never import `safe_twin_research.oracle.*`; verify `safe_twin_research.oracle.*` never imports future online `safe_twin.evaluation.*` simulators; verify holding public inputs + seed `42` fixed while perturbing $K_{\text{restricted}}$, latent state, or `harm_label` leaves `EngineScenario` bytes bit-identical (`F01` record-level invariance). |
| **9. Sensitivity Diagnostics (`OT-09`)** | Offline diagnostic checks evaluating harm-rate sensitivity across $\tau_{\text{harm}} \in \{0.01, 0.025, 0.05, 0.10\}$ and alternative criticality weight vectors without tuning thresholds to hit target prevalence. |
