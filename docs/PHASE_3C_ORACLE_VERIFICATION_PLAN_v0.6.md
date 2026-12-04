# SAFE-TWIN — Phase 3C Ground-Truth Oracle Verification Plan v0.6

> **Date**: 2026-12-01  
> **Status**: `PROPOSED_PENDING_INDEPENDENT_REVIEW` (No test implementation or execution authorized)  
> **Specification**: [SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.6.md](./SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.6.md)  
> **Supersedes (for review)**: `docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.5.md` (`v0.1`–`v0.5` preserved unmodified)

---

## 1. Preserved Quality & Acceptance Policies

- **Package Branch Coverage**: `>= 80%` aggregate separately for `safe_twin` and `safe_twin_research`.
- **Module Branch Coverage**: `>= 90%` for every new or modified Oracle and research contract module (including `oracle_scenario.py` hardening).
- **Static & Native Acceptance Gates**: `uv lock --check --offline`, `ruff format --check .`, `ruff check .`, `mypy` strict, `lint-imports --no-cache`, `test_packaging_isolation.py`, and independent fingerprinted native WSL acceptance.

---

## 2. Normative Verification Requirements (`OT-01`–`OT-09`)

| ID | Category | Required Verification Criteria (When Separately Authorized) |
|---|---|---|
| **OT-01** | **Directed Kernel, Flags, Quotients & Budget** | Independent exact `Fraction` references for every primitive (`add`, crossed `sub`, mixed-sign `mul`, `div`, `abs` across zero, `min`, `max`, `sum`, `intersect`) and compound expression in `Spec v0.6` §5.1; test `NumericalInterval` flag invariants rejecting `[0, 0.8]` with `o=True` and `z and o`; test shared display exactness (`N=E=[1,1] -> [1,1] o=T`, `N=[0,0],E=[1,1] -> [0,0] z=T`, `N=[0,1],E=[2^-1074,1] -> [0,1] z=F,o=F, WIDTH_AND_THRESHOLD_FAILED` without overflow); verify `Fixture 16` unresolved vs `Fixture 19` exact unit test, `Fixture 17` (`E=[1,1]`), and budget `49,999`, `50,000`, `50,001` (`Fixture 22` 10-row trace). |
| **OT-02** | **DAG & Cyclic SCC Solver** | Single-pass DAG evaluation (`1` row/node); deterministic Tarjan + smallest-ID ready-queue SCC ordering; restored `L_SCC` (`F(x)=0.05+0.9x, x=1` counterexample against `L=0`), explicit `F_lower`/`F_upper` maps, immediate shortcut return (`[0.8, 1.0]` fails), explicit `u_old <- u_new` / `x_old <- x_new` handoff, `l_cert <= u_new` check, `Fixture 20` full 200-iteration propagation, rounded stagnation (`x=1-2^-53, s=1-2^-20`), and `Fixture 9` via `FixtureEdgeRecord`. |
| **OT-03** | **Full Replay, Detached Sidecar & Bindings** | Independent nonsecret fixed vectors for `randbelow` (`word % m`), `weighted` (`draw=15` on `15/25/30/30 -> 0.50`), `bernoulli`, `choose`, cursor `4095`/`4096` (`REPLAY_EXHAUSTED`), `restricted_root_id`, canonical `ShockTensor` & `RestrictedLatentRecord` digests (excluding nested `exogenous_shocks_digest` while checking both equalities), detached `raw_public_sidecar` byte equality, all 16 identity equalities, and self-rehashed latent tampering rejection (`REPLAY_MISMATCH`). |
| **OT-04** | **Conditional Masks & Paired Invariance** | Verify `degraded, m>=2` conditional law (`m=2`: `1/4, 3/8, 3/8, 0`), all-zero acceptance, full rejected-mask draw consumption via `DegradedMaskTrialStep` (`Fixture 23`), independence from $\delta_i$ given `state`, and identical shared `exogenous_shocks` / delays across divergent schedules. |
| **OT-05** | **Complete Action Matrix & Sterile Fixtures** | Complete 6-action $\times$ 3-state $\times$ grid matrix + positive `start_delay_s`/`provision_delay_s` and `stopped` `INACTIVE` slot fixture tests; grouped `TransitionEventSummary` (`<= 200` items incl. `1->1000` scale); `include_intervention_trace_on_zero_exposure=True` in `Fixtures 11, 18a`; `STOP`, `RESTART`, `SCALE`, `UPDATE` (`C=D=100, g=1, factor=0.5 -> 50`), `DELETE` (`18f`), and `Fixture 24` split variants. |
| **OT-06** | **Status Payloads, Cross-Validation & Legacy** | Verify 8-stage evaluation path (Stage 1 bounds auxiliary bytes opaquely; Stage 3 `REFUSED_POLICY` skips replay/worlds; Stage 4 `INVALID_AUXILIARY_LATENT` vs `REPLAY_MISMATCH`/`REPLAY_EXHAUSTED`/`UNTRUSTED_ROOT`); verify all 11 status/error field tables and whole-variant `canonical_result_sha256` on all post-replay normal results; verify parent certificate & unresolved `certificate_endpoints` cross-validation rejecting `partition=[0,0], E=[100,100], N=[100,100], E=[100,100]`; verify lossless legacy adapter rejects `N=[1,1], E=[10, 10.001]`. |
| **OT-07** | **Bounded Intake & Maximum Coherent Records** | Construct and test maximum coherent normal JSON input (`<= 7,242` visits) + detached `raw_public_sidecar` (`<= 65,536` bytes, combined `<= 1 MiB`), certified result (`<= 3,627` visits, `< 483,000` bytes), and all six fixture maxima (`replay_cursor` `<= 35,000` visits; `action_trajectory` `<= 4,500`/`<= 8,000` visits); verify `schema_version` required presence, strict tuple/enum revalidation, and tamper checks on `canonical_result_sha256` and `fixture_record_id`. |
| **OT-08** | **Research Isolation (`F01`, `F12`)** | AST/import contracts (`safe_twin.*` and `scenarios.*` never import `oracle.*`; `oracle.*` never imports `safe_twin.evaluation.*`); `F01` record-level invariance; Phase 3D/3E tests for `F01` membership/order/publication invariance and `F12` process/storage/credential/offline-join isolation. |
| **OT-09** | **Diagnostic Reduction & Rate Ledger** | Verify canonical `(resource_id, t)` reduction, `total_offered_work` interval, `signed_net_loss`/`unweighted_signed_net_loss`, disjoint sorted $V$ partition (`definitely`/`possibly`/`confirmed_unaffected`), 9-leaf/4-aggregate tree (`invalid` vs `replay_failed`, fixture exclusion), zero-denominator `undefined` rates, and shared-latent sensitivity comparisons across all 4 threshold and 3 weight variants. |
