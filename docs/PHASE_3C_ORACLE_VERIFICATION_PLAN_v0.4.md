# SAFE-TWIN — Phase 3C Ground-Truth Oracle Verification Plan v0.4

> **Date**: 2026-12-01  
> **Status**: `PROPOSED_PENDING_INDEPENDENT_REVIEW` (No test implementation or execution authorized)  
> **Specification**: [SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.4.md](./SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.4.md)  
> **Supersedes (for review)**: `docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.3.md` (`v0.1`–`v0.3` preserved unmodified)

---

## 1. Preserved Quality & Acceptance Policies

- **Package Branch Coverage**: `>= 80%` aggregate separately for `safe_twin` and `safe_twin_research`.
- **Module Branch Coverage**: `>= 90%` for every new or modified Oracle and research contract module (including `oracle_scenario.py` hardening).
- **Static & Native Acceptance Gates**: `uv lock --check --offline`, `ruff format --check .`, `ruff check .`, `mypy` strict, `lint-imports --no-cache`, `test_packaging_isolation.py`, and independent fingerprinted native WSL acceptance.

---

## 2. Normative Verification Requirements (`OT-01`–`OT-09`)

| ID | Category | Required Verification Criteria (When Separately Authorized) |
|---|---|---|
| **OT-01** | **Directed Kernel, Certificates & Budget** | Independent exact `Fraction` references for every primitive and compound expression in `Spec v0.4` §5.1; test domain clamps preventing negative subnormals, `is_exact_zero`/`is_exact_one`/work-identity proofs, rounded stagnation (`prev(1)` at `s=1-2^-20`), nonfinite/overflow/empty-intersection failures, exact vs. widened threshold equality (Fixtures 16 vs. 19), width boundary `1/10,000`, all 30 fixtures, deterministic row trace (`Fixture 22`), and exact budget boundaries `49,999`, `50,000`, and attempted `50,001` (preserving baseline on intervention exhaustion). |
| **OT-02** | **DAG & Cyclic SCC Solver** | Single-pass DAG evaluation (`1` row/node, no shortcut/contraction/residual); deterministic Tarjan + smallest-ID ready-queue SCC ordering; independent exact small-cycle optima (not LP feasibility alone); multi-SCC external endpoint propagation (`Fixture 20`); positive exact-GFP-at-$\mathbf{b}$ shortcut (`Fixtures 9, 10`) and negative shortcut when external `a_j.lo < 1`; residual containment $e \le R/\text{down}(1-L)$ with `u_new = min(u_old, u_img)` and `x_new` scalar projection. |
| **OT-03** | **Full Replay & Tamper Rejection** | Independent nonsecret fixed vectors for `safe-twin-oracle-replay-v0.1`, `restricted_root_id`, 8-field JSON bytes, cursor increments on rejected draws, `4095`/`4096` (`REPLAY_EXHAUSTED`), and full deterministic canonical latent replay comparison rejecting self-rehashed altered latent data (`REPLAY_MISMATCH`). |
| **OT-04** | **Conditional Masks & Paired Invariance** | Verify `degraded, m>=2` conditional law (`m=2`: `1/4, 3/8, 3/8, 0`), all-zero acceptance, complete trial consumption, independence from $\delta_i$ given `state`, and identical shared `exogenous_shocks` / delays across divergent schedules. |
| **OT-05** | **Complete Action Matrix & Transitions** | Complete 6-action $\times$ 3-state $\times$ grid matrix + sterile `action_trajectory` fixtures; `START` `FAILED->USABLE`, `m=1` repair, timeout equality; `STOP` `t=0` shutdown class; `RESTART` rolling `delta=1` at final recovery, no next-boot after final slot, `FAILED` slot retention; `SCALE` zero-fleet marker, stopped positive scaling, $c_{\text{nom}}$ preservation; `UPDATE` saturation `factor>=1` vs `factor<1` (`C=D=100, g=1, factor=0.5 -> 50`) and downstream gain separation; `DELETE` all 4 refusal/tombstone branches (`18f`). |
| **OT-06** | **Status Payloads, Sterile Fixtures & Legacy Adapter** | Verify `OracleIngressError` (`INVALID_INPUT` without fabricated IDs), `OracleReplayError`, and all status-specific `OracleEvaluationResult` payloads (including `UNRESOLVED_NUMERICAL` baseline/intervention/consequence partial discriminators and reason precedence); verify sterile `fixture_only=True` isolation; verify lossless-only legacy `OracleScenario` adapter rejecting narrow non-exact intervals or missing metadata. |
| **OT-07** | **Bounded Intake, Raw Canonical Release & Bindings** | Construct and test maximum coherent serialized input (`<= 6,430` visits) and result (`<= 2,500` visits); enforce exact raw canonical JSONL equality (including final `\n`), `candidate_index`, `scenario_id`, `action_digest`, `exogenous_shocks_digest`, `canonical_latent_sha256`, `canonical_result_sha256`, `DecisionCertificate` endpoint recomputation, and unchecked `model_construct()` rejection. |
| **OT-08** | **Research Isolation (`F01`, `F12`)** | AST/import contracts (`safe_twin.*` and `scenarios.*` never import `oracle.*`; `oracle.*` never imports `safe_twin.evaluation.*`); `F01` record-level invariance; Phase 3D/3E tests for `F01` membership/order/publication invariance and `F12` process/storage/credential/offline-join isolation. |
| **OT-09** | **Exhaustive Rate Ledger & Sensitivity** | Verify 9-leaf / 4-aggregate count tree (`total = invalid + valid`, etc.), zero-denominator `undefined` rates, fixture exclusion from experimental denominators, canonical `target`+`non_target` partition reconciliation, disjoint sorted $V$ partition, and shared-latent sensitivity comparisons across $\tau_{\text{harm}}$ and weight vectors. |
