# SAFE-TWIN — Phase 3C Ground-Truth Oracle Verification Plan v0.2

> **Date**: 2026-12-01  
> **Status**: `PROPOSED_PENDING_INDEPENDENT_REVIEW` (No test implementation authorized yet)  
> **Specification**: [SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.2.md](./SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.2.md)  
> **Supersedes (for review)**: `docs/PHASE_3C_ORACLE_VERIFICATION_PLAN.md` (v0.1 preserved unmodified)

---

## 1. Quality & Coverage Policies (Unchanged)

- **Package Branch Coverage**: `>= 80%` aggregate for both `safe_twin` and `safe_twin_research`.
- **Module Branch Coverage**: `>= 90%` for every new/modified Oracle and research contract module (including `oracle_scenario.py` hardening).
- **Static & Acceptance Gates**: `uv lock --check --offline`, `ruff format --check .`, `ruff check .`, `mypy` strict, `lint-imports --no-cache`, `test_packaging_isolation.py`, and independent fingerprinted native WSL acceptance.

---

## 2. Revised Verification Requirements (`OT-01`–`OT-09`)

| ID | Category | Required Verification Criteria (When Authorized) |
|---|---|---|
| **OT-01** | **Numerical Correctness & Enclosures** | Verify all 25 fixtures in `v0.2` §8 against hand-derived exact results; verify outward-rounded interval containment (`nextafter`); test rational `1/20` vs binary64 `0.05` boundary; test `E_upper=0` (`ZERO_BASELINE_EXPOSURE`), `E_lower=0 < E_upper` (`UNRESOLVED_DENOMINATOR`), $\overline{L}_{\text{SCC}} \ge 1$ without exact $\mathbf{b}$ equality (`UNRESOLVED_NUMERICAL`), width $> 10^{-4}$, and `W_max = 50,000` budget exhaustion. |
| **OT-02** | **Independent Reference Agreement** | Cross-check general SCC solver against an independent $O(\|V\|+\|E\|)$ reverse-topological DAG reference on `layered`/`hotspot` graphs, and against independently derived exact small-case cyclic optima (not LP feasibility alone). |
| **OT-03** | **Deterministic Keyed Replay** | Verify bit-identical `OracleEvaluationResult` across repeated runs, shuffled order, and distinct `PYTHONHASHSEED`s on CPython `3.11.18`. Establish nonsecret fixed test vectors during authorized implementation by running an independent reference `hmac.new` + `int.from_bytes` script over fixed test keys (never fabricating vectors in specs and never deriving from seed `42`). Test counter exhaustion at `4096`. |
| **OT-04** | **Conditional Masks & Paired Invariance** | Verify `degraded, m>=2` conditional i.i.d. `Bernoulli(60, 100)` rejection-sampled distribution ($\sum q < m$, independent of $\delta_i$ given `state`); verify baseline ($u=0$) and intervention ($u=1$) consume identical `exogenous_shocks` and latent delays for the same `scenario_id` regardless of schedule changes. |
| **OT-05** | **Complete Action/State/Parameter Matrix** | Test every generated parameter choice across `running`, `degraded`, `stopped` for all 6 actions: `START` repair vs timeout; `STOP` `force` vs drain; `RESTART` non-rolling vs rolling (including previously `FAILED` replicas and tie-breaking); `SCALE` zero/down/up/stopped and `c_nominal` preservation; `UPDATE_CONFIGURATION` `capacity_factor` and unsupported keys; `DELETE_SERVICE` refusal (`REFUSED_POLICY`, no intervention trajectory) vs tombstone with retained edges. |
| **OT-06** | **Status-Discriminated Contracts & Migration** | Test all 8 `OracleOutcomeStatus` variants and precedence; verify `harm_label is None` and omitted `intervention`/`c_true` where unavailable; verify `UnlabeledOracleInput` rejects pre-populated `harm_label`/`c_true`; test `OracleScenario` legacy adapter and reject silent reinterpretation of unversioned records. |
| **OT-07** | **Bounded Intake & Digest Tamper Checks** | Test worst-case legitimate joint input ($\approx 4,500$ visits) and rejection above `1 MiB` / `100,000` visits / `32` depth; reject unchecked `model_construct()`; verify tamper rejection on `scenario_id`, `action_digest`, `exogenous_shocks_digest`, `canonical_latent_sha256`, and `canonical_result_sha256`. |
| **OT-08** | **Research Isolation (`F01`, `F12`)** | Verify `safe_twin.*` and `safe_twin_research.scenarios.*` never import `safe_twin_research.oracle.*`, and `oracle.*` never imports future `safe_twin.evaluation.*`; verify `F01` record-level invariance (perturbing $K_{\text{restricted}}$, latent draws, or `harm_label` leaves `EngineScenario` bytes bit-identical); retain `F12` process/storage/credential isolation tests for Oracle artifact consumption. |
| **OT-09** | **Sensitivity & Denominator Reporting** | Verify preregistered sensitivity diagnostics across $\tau_{\text{harm}} \in \{1/100, 1/40, 1/20, 1/10\}$, weights `(1,1,1,1)` vs `(1,2,4,8)` vs `(1,3,9,27)`, and alternative attenuation forms; verify conditional outcome-rate reporting with explicit `CERTIFIED`, `REFUSED_POLICY`, `UNSUPPORTED_INPUT`, `ZERO_BASELINE_EXPOSURE`, and `UNRESOLVED_*` denominators without prevalence tuning. |
