# SAFE-TWIN — Phase 3C Ground-Truth Oracle Verification Plan v0.5

> **Date**: 2026-12-01  
> **Status**: `PROPOSED_PENDING_INDEPENDENT_REVIEW` (No test implementation or execution authorized)  
> **Specification**: [SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.5.md](./SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.5.md)  
> **Supersedes (for review)**: `docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.4.md` (`v0.1`–`v0.4` preserved unmodified)

---

## 1. Preserved Quality & Acceptance Policies

- **Package Branch Coverage**: `>= 80%` aggregate separately for `safe_twin` and `safe_twin_research`.
- **Module Branch Coverage**: `>= 90%` for every new or modified Oracle and research contract module (including `oracle_scenario.py` hardening).
- **Static & Native Acceptance Gates**: `uv lock --check --offline`, `ruff format --check .`, `ruff check .`, `mypy` strict, `lint-imports --no-cache`, `test_packaging_isolation.py`, and independent fingerprinted native WSL acceptance.

---

## 2. Normative Verification Requirements (`OT-01`–`OT-09`)

| ID | Category | Required Verification Criteria (When Separately Authorized) |
|---|---|---|
| **OT-01** | **Directed Kernel, Quotients & Budget** | Independent exact `Fraction` references for every primitive (`add`, crossed `sub`, mixed-sign `mul`, `div`, `abs` across zero, `min`, `max`, `sum`, `intersect`) and compound expression in `Spec v0.5` §5.1; verify exact-zero weighted accumulation, underflow NOT proving exactness, safe quotient capping before division (`N=[0,1], E=[2^-1074,1] -> [0,1], WIDTH_AND_THRESHOLD_FAILED` without overflow), `Fixture 16` unresolved vs `Fixture 19` exact unit test, `Fixture 17` (`E=[1,1]`), and exact budget boundaries `49,999`, `50,000`, and attempted `50,001` (`Fixture 22` 10-row trace). |
| **OT-02** | **DAG & Cyclic SCC Solver** | Single-pass DAG evaluation (`1` row/node); deterministic Tarjan + smallest-ID ready-queue SCC ordering; explicit lower (`b_lo, s_hi, ext_a_lo, x`) and upper (`b_hi, s_lo, ext_a_hi, u`) SCC maps; internal vs external (`[0.8, 1.0]` fails) shortcut proofs; `Fixture 20` full 200-iteration propagation; rounded stagnation (`prev(1)` at `s=1-2^-20`). |
| **OT-03** | **Full Replay & Tamper Rejection** | Independent nonsecret fixed vectors for `randbelow` (`word % m`), `weighted` cumulative boundary (`draw=15` on `15/25/30/30` selects `0.50`), `bernoulli`, `choose`, cursor `4095`/`4096` (`REPLAY_EXHAUSTED`), `restricted_root_id`, canonical `ShockTensor` & `RestrictedLatentRecord` digests, and full deterministic replay comparison rejecting self-rehashed altered latent data (`REPLAY_MISMATCH`). |
| **OT-04** | **Conditional Masks & Paired Invariance** | Verify `degraded, m>=2` conditional law (`m=2`: `1/4, 3/8, 3/8, 0`), all-zero acceptance, full rejected-mask draw consumption, independence from $\delta_i$ given `state`, and identical shared `exogenous_shocks` / delays across divergent schedules. |
| **OT-05** | **Complete Action Matrix & Fixtures** | Complete 6-action $\times$ 3-state $\times$ grid matrix + positive `start_delay_s`/`provision_delay_s` and `stopped` `INACTIVE` slot fixture tests; `STOP` `t=0` shutdown; `RESTART` rolling `delta=1` at final recovery & no post-final boot; `SCALE` zero-fleet marker & stopped positive scaling; `UPDATE` saturation (`factor>=1` vs `factor<1`: `C=D=100, g=1, factor=0.5 -> 50`); `DELETE` all 4 `18f` branches; `Fixture 24` split variants. |
| **OT-06** | **Status Payloads, Refusal & Legacy Adapter** | Verify 8-stage evaluation path (`REFUSED_POLICY` skips replay/worlds; `ZERO_BASELINE_EXPOSURE`/`UNRESOLVED_DENOMINATOR` stop before intervention and carry `canonical_result_sha256`); verify all status-specific required/forbidden fields; verify certificate-to-result cross-validation rejecting `partition=[0,0], E=[100,100], N=[100,100], E=[100,100]`; verify complete 6 bounded fixture unions; verify lossless legacy `OracleScenario` adapter rejects narrow-but-inexact `N=[1,1], E=[10, 10.001]`. |
| **OT-07** | **Bounded Intake & Maximum Coherent Records** | Construct and test maximum coherent normal input (`<= 7,241` visits, `RawPublicRecordEnvelope` raw JSONL+LF equality, `< 1 MiB`), certified result (`<= 3,627` visits, `< 483,000` bytes), and `action_trajectory` fixture (`<= 4,500` input / `<= 5,800` result visits); verify duplicate-key rejection, `schema_version` required presence, and all digest tamper checks. |
| **OT-08** | **Research Isolation (`F01`, `F12`)** | AST/import contracts (`safe_twin.*` and `scenarios.*` never import `oracle.*`; `oracle.*` never imports `safe_twin.evaluation.*`); `F01` record-level invariance; Phase 3D/3E tests for `F01` membership/order/publication invariance and `F12` process/storage/credential/offline-join isolation. |
| **OT-09** | **Diagnostic Reduction & Rate Ledger** | Verify canonical `(resource_id, t)` reduction, `total_offered_work` interval, `signed_net_loss`/`unweighted_signed_net_loss`, disjoint sorted $V$ partition, 9-leaf/4-aggregate tree (`invalid` vs `replay_failed` separation, fixture exclusion), zero-denominator `undefined` rates, and shared-latent sensitivity comparisons. |
