# SAFE-TWIN — Phase 3C v0.6 Surgical Closure & Anti-Regression Report

> **Date**: 2026-12-01  
> **Verdict**: `PHASE_3C_V06_READY_FOR_INDEPENDENT_REVIEW` (Phase 3C Implementation **BLOCKED**)  
> **Accepted Phase 3B Checkpoint**: `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`  
> **Accepted 129-File Fingerprint**: `bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3`  
> **Controlling Review**: [CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.5.md](./audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.5.md) (preserved unmodified)

---

## 1. Deliverables (`v0.6`)

All `v0.1`–`v0.5` and historical audit documents remain preserved unmodified:
1. [SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.6.md](./SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.6.md)
2. [PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.6.md](./PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.6.md)
3. [PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.6.md](./PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.6.md)
4. [PHASE_3C_V06_CORRECTION_REPORT.md](./PHASE_3C_V06_CORRECTION_REPORT.md) (this report)
5. [PROGRESS.md](./PROGRESS.md) (updated status entries only)

---

## 2. Three Correction-Group Closure Matrix & Exact Line References

*(All newly addressed items use `CORRECTED_PENDING_INDEPENDENT_REVIEW`; `C04`, `C07`, `N04`, and `N05` remain `CLOSED_AT_SPEC_LEVEL`.)*

| Group | Status | `Spec v0.6` Section & Lines | Restored / Added Normative Excerpt & Justification |
|---|---|---|---|
| **Group A** (`C01`, `C02`, `N01`) | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | §5.1 (L91), §5.2 (L93–102), §5.3 (L104–108), §7.10 (L145) | Restored `L_SCC = max_i(row_L[i])`, `one_minus_L_lo = down(1.0 - L_SCC)` (`F(x)=0.05+0.9x, x=1` counterexample); explicit `u_old <- u_new` / `x_old <- x_new`, `l_cert <= u_new`, immediate shortcut return, rounded stagnation; `NumericalInterval` `z`/`o` invariants on input/construction/read (`[0,0.8]` `o=T` rejected); shared display (`[0,0]` `z=T`, `[1,1]` `o=T`, else widened `z=F,o=F`); literal `low=1,med=2,high=4,critical=8`, canonical `(resource_id, t)` reducers, structural gate in work identity. |
| **Group B** (`C03`, `C05`, `N03`) | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | §2.1 (L24–29), §7 (L131–168) | Replaced in-JSON `raw_jsonl_bytes` with detached `raw_public_sidecar: bytes` (`1..65,536` bytes, combined `<= 1 MiB`) + `PublicReleaseMetadata`; explicit tuple/enum primitive revalidation; 16-item identity equality list; nested `shock_tensor` projection excludes `exogenous_shocks_digest` while validating both stored digests; whole-variant `canonical_result_sha256` excluding only self-hash; parent cross-validation on certified & unresolved `certificate_endpoints`; complete 11-outcome/error status table & Stage 1/3/4 rules (`INVALID_AUXILIARY_LATENT`). |
| **Group C** (`C05`, `C06`, `N02`) | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | §2.2 (L31–40), §7.7b (L142), §8 (L172–176), §9 (L180–187), §10 (L191–225) | Added `FixtureEdgeRecord` (`[0,1]` admitting `0.9999`, normal `LatentEdgeRecord` untouched); complete 6 concrete fixture unions (`PrimitiveOpSpec`, `TransitionEventSummary` `<= 200` grouped, `ReplayDrawStep` incl. `DegradedMaskTrialStep`, `ChargedRowIdentity`, `fixture_record_id` bindings); restored disjoint sorted $V$ partition, exact rate formulas, sensitivity variants, preregistration gate; recalculated `7,242` JSON visits + sidecar (`< 1 MiB`), `3,627` result visits, and 6 fixture maxima. |

---

## 3. `C01`–`C07` & `N01`–`N05` Traceability & Preserved Closures

- **Preserved `CLOSED_AT_SPEC_LEVEL`**: `C04` (six-action semantics & event precedence, `Spec v0.6` §6), `C07` (two-branch public/restricted dataflow, §1 & §9), `N04` (`K_max=200`, `W_max=50,000`, no-cache, `Fixture 22` 10-row trace, §5.2 & §10), `N05` (`UPDATE_CONFIGURATION` saturation, §6).
- **`CORRECTED_PENDING_INDEPENDENT_REVIEW`**: `C01` (§5.1–5.2), `C02` (§5.3, §10), `C03` (§2.1, §3, §7), `C05` (§2.2, §7), `C06` (§9), `N01` (§5.1, §5.3, §7.10, §10), `N02` (§2.1–2.2, §7.7b, §8), `N03` (§7.15, §7 Stage 1–8).

---

## 4. Section-Level Change Inventory & Unified-Diff Deletion Justification

Copied `v0.5` to `v0.6` via `cp`, then applied localized edits:
- **§1**: Updated version header (`v0.5` -> `v0.6`, supersedes `v0.5`).
- **§2.1–2.2**: Replaced `RawPublicRecordEnvelope` reference with detached `raw_public_sidecar: bytes` (`1..65,536` bytes) + `PublicReleaseMetadata`; replaced `LatentEdgeRecord` in equilibrium/action fixtures with `FixtureEdgeRecord`; replaced untyped `ReplayDrawStep` args and `tuple` `last_charged_row` with concrete typed unions (`RandBelowStep | BernoulliStep | ChooseStep | WeightedStep | DegradedMaskTrialStep`, `ChargedRowIdentity`) and `<= 200` grouped `TransitionEventSummary`.
- **§5.1–5.3**: Added `lift(0.0)`/`lift(1.0)` & symbolic `+inf` distinction; restored `L_SCC`, immediate shortcut return, `u_old <- u_new` / `x_old <- x_new`, `l_cert <= u_new`, `F(x)=0.05+0.9x` & rounded-stagnation cases; replaced buggy exactness-flag branch in `display_consequence` with singleton-only `[0,0]` (`z=T`) / `[1,1]` (`o=T`) / widened (`z=F, o=F`); restored literal `1/2/4/8` weights and structural gate in work identity.
- **§7–§9**: Replaced `RawPublicRecordEnvelope` with `PublicReleaseMetadata` + `FixtureEdgeRecord`; added `NumericalInterval` flag invariants; replaced summary item 15 with full 11-outcome/error field definitions; replaced allowlist result preimage with whole-variant preimage; updated §8 counts (`7,242` JSON visits + sidecar, `3,627` result visits, 6 fixture maxima); restored §9 disjoint partition & sensitivity definitions.
- **§10**: Updated Fixtures `9–10` (`FixtureEdgeRecord`), `11` & `18a` (`include_intervention_trace_on_zero_exposure=True`), `15` (`low(1)` explicit), `16` (`THRESHOLD_STRADDLE`), `20` (`FixtureEdgeRecord`), `22` (`last_charged_row`), `23` (`DegradedMaskTrialStep`), `24` (`OK`).
- **Unchanged Sections**: `§3` (Replay), `§4` (Mathematical model), `§5.1` primitive table, `§6` (Action semantics), and all unchanged fixture rows remain byte-identical to `v0.5`.

---

## 5. Mandatory Anti-Regression Gate & Hand-Derived Checks

- **Symbol & Field Consistency**: Verified `L_SCC`, `one_minus_L_lo`, `u_old`, `u_new`, `x_old`, `x_new`, `is_exact_zero`, `is_exact_one`, `weighted_exposure`, `DiagnosticPartition`, `failure_stage`, `partial_diagnostics`, `certificate_endpoints`, `canonical_result_sha256`, `FixtureEdgeRecord`, `TransitionEventSummary`, `ReplayDrawStep`, `fixture_record_id`, `PublicReleaseMetadata`, and `raw_public_sidecar` are all defined and cross-referenced in `Spec v0.6`.
- **Counterexamples Hand-Verified**: `F(x)=0.05+0.9x, x=1` (`L=0` unsound); `N=[0,1], E=[2^-1074, 1]` (`[0,1]`, `WIDTH_AND_THRESHOLD_FAILED`, no overflow); `[0, 0.8]` `o=T` rejected; `partition=[0,0], E=[100,100], N=[100,100], E=[100,100]` rejected; `N=[1,1], E=[10, 10.001]` rejected by legacy adapter.
- **Fixture Representability**: All 30 fixtures (`1`–`25`, `18a`–`18f`) map cleanly to the 6 concrete §2.2 fixture unions.

---

## 6. Proposed Project-Lead Approval Register & Remaining Limitations

See [PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.6.md](./PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.6.md) (`OD-04`, `OD-07`, `Budget Tradeoff`, `OD-08`, `OD-09`, `OD-10` — all `PROPOSED_PENDING_INDEPENDENT_REVIEW`) and [PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.6.md](./PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.6.md) (`OT-01`–`OT-09`). Original patent/external mathematical materials remain unavailable; `F09`, global `F10`, `OD-06`, `F01`, and `F12` remain at their assigned gates.
