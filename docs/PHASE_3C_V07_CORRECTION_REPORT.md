# SAFE-TWIN — Phase 3C v0.7 Direct Auditor-Patch Closure Report

> **Date**: 2026-12-01  
> **Verdict**: `PHASE_3C_V07_READY_FOR_INDEPENDENT_REVIEW` (Phase 3C Implementation **BLOCKED**)  
> **Accepted Phase 3B Checkpoint**: `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`  
> **Accepted 129-File Fingerprint**: `bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3`  
> **Controlling Review**: [CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.6.md](./audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.6.md) (preserved unmodified)

---

## 1. Deliverables (`v0.7`)

All `v0.1`–`v0.6` and historical audit documents remain preserved unmodified:
1. [SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.7.md](./SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.7.md)
2. [PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.7.md](./PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.7.md)
3. [PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.7.md](./PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.7.md)
4. [PHASE_3C_V07_CORRECTION_REPORT.md](./PHASE_3C_V07_CORRECTION_REPORT.md) (this report)
5. [PROGRESS.md](./PROGRESS.md) (updated status entries only)

---

## 2. Direct Auditor-Patch Closure Matrix (`A`, `B1`, `B2`, `C1`, `C2`, `C3` & `OT-01`–`OT-09`)

*(All newly corrected findings use `CORRECTED_PENDING_INDEPENDENT_REVIEW`; `C01`, `C04`, `C07`, `N01`, `N04`, and `N05` remain `CLOSED_AT_SPEC_LEVEL`.)*

| Patch / Gate | Status | Target Document & Lines | Direct Auditor Text Applied & Justification |
|---|---|---|---|
| **Group A** (`C02`, `N01`) | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | `Spec v0.7` §5.3 (L111–113) | Inserted verbatim auditor Group A directed-summand & partition reduction rules (`O`, `W`, `intersect(sub(O, W), nonnegative)`, `weighted_exposure`, `G`, `S`, per-resource `gross_loss`/`baseline_completed_work`, proved-zero initialization, single `add` for `N`, `E_hi == 0` / `E_lo == 0` / `E_lo > 0` classification); clarified Work Identity Proof is a sufficient proof rule (`if`, not `iff`). |
| **Group B1** (`C03`, `N02`, `N03`) | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | `Spec v0.7` §2.1 (L26–30), §7 (L171–172) | Replaced §2.1 signature with external raw-byte boundary (`raw_public_sidecar`, `research_json_bytes`, `trusted_release_ctx`, `expected_index`, `expected_realization_index`, Stage 4-only `restricted_context_provider`) and inserted verbatim auditor Group B1 binding rule in §7 (shared `100,000`-visit/`1 MiB` preflight, depth `32`, string `1,024`, numeric `128`, byte-for-byte sidecar+LF check without double-LF). |
| **Group B2** (`C05`, `C06`, `N03`) | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | `Spec v0.7` §7.15 (L159, L165) | Inserted verbatim auditor Group B2 parent validator & status/evidence invariants after §7 item 15 (single validator on create/read, explicit `null` serialization, `[0, 50000]` counters, `certificate.certified_label == harm_label == recomputed decision`, stage-specific failure reasons, Stage 1–8 evidence & count rules, post-replay whole-variant digest verification); removed `fixture_id` on `OracleUnsupportedFixtureResult` in favor of `input_variant` and `input_record_id`. |
| **Group C1** (`C05`, `N02`) | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | `Spec v0.7` §2.2 (L40–46) | Inserted verbatim auditor Group C1 common sterile fixture clauses after §2.2 variant definitions (`schema_version="1.0.0"`, `fixture_only=true`, `fixture_record_id`, `input_record_id`, removed `fixture_id`, strict bounded counters, `ChargedRowIdentity` with `world=fixture, step=0`, sterile zero-exposure opt-in, null serialization of unavailable fields, sorted unique `SAFE_ID`s/edges). |
| **Group C2** (`C05`, `N02`) | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | `Spec v0.7` §2.2 (L38–42), §10 (L229) | Inserted verbatim auditor Group C2 grouped event summary and replay fixture clauses (first three §6 event classes only, `truncated=false`, `slot_count=0` service markers, zero-based `choose`/`weighted` indices, `ReplayStepOutput` with `op_index`, `value`, `cursor_before`, `cursor_after`, `failing_op_index`, `final_counter=4096`). |
| **Group C3 / C4** (`N02`) | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | `Spec v0.7` §8 (L178–182) | Updated normal input/result structural upper bounds to `7,244` (plus separate sidecar parse charge) and `3,629` (`<= 482,657` bytes); inserted verbatim auditor C3/C4 bounded worst-case visit/output reservation rule (`<= 5,000` instructions, each input and reserved worst-case output `<= 100,000` visits and `<= 1 MiB`, rejecting `5,000`-step `16`-weight `105,000+`-visit/`> 1.5 MB` scripts at ingress). |
| **OT-01..OT-09 & Register** | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | `Register v0.7`, `Plan v0.7` | Reconciled `OD-08`/`OD-09`/`OD-10` and `OT-01`, `OT-03`, `OT-04`, `OT-05`, `OT-06`, `OT-07`, `OT-09` with Groups A–C and `7,244`/`3,629` bounds. |

---

## 3. `C01`–`C07` & `N01`–`N05` Dispositions

- **Preserved `CLOSED_AT_SPEC_LEVEL` (zero regressions)**: `C01` (§5.1–5.2), `C04` (§6), `C07` (§1, §9), `N01` (§5.1, §7.10), `N04` (§5.2, §10), `N05` (§6).
- **`CORRECTED_PENDING_INDEPENDENT_REVIEW`**: `C02` (§5.3 Group A), `C03` (§2.1, §7 Group B1), `C05` (§2.2, §7 Groups B2/C1/C2), `C06` (§7 Group B2), `N02` (§2.1, §2.2, §8 Groups B1/C1/C2/C3), `N03` (§7 Groups B1/B2).

---

## 4. Unified-Diff Deletion & Replacement Justification (`v0.6` -> `v0.7`)

Copied `v0.6` to `v0.7` via `cp`, producing exactly 7 localized diff hunks (`diff -u docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.6.md docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.7.md`):
1. **Header & §1 (L1–17)**: Version bump `v0.6` -> `v0.7` and `Supersedes` update.
2. **§2.1 (L23–33)**: Replaced typed `UnlabeledOracleInput` + `trusted_root` signature with auditor Group B1 raw-byte signature (`raw_public_sidecar`, `research_json_bytes`, `expected_index`, `expected_realization_index`, Stage 4-only `restricted_context_provider`) and unified `OracleIngressError` reference.
3. **§2.2 (L38–46)**: Replaced bare `draws`/`tuple` replay output and `truncated: bool = False` with `ReplayStepOutput`, `truncated: Literal[False] = False`, `ChargedRowIdentity` `world="fixture", step=0`, and inserted auditor Group C1 & C2 clauses.
4. **§5.3 (L110–113)**: Inserted auditor Group A directed-summand clause and softened `iff` -> `if` (sufficient proof rule) on Work Identity Proof.
5. **§7.15 & Identity Binding (L158–172)**: Removed unspecified `fixture_id` from `OracleUnsupportedFixtureResult` (replaced with `input_variant` and `input_record_id`), inserted auditor Group B2 validator paragraph, and replaced old 16-item equality bullet with auditor Group B1 external boundary binding rule.
6. **§8 (L178–182)**: Updated `7,242`/`3,627` -> `7,244`/`3,629` (plus separate sidecar parse charge) and replaced fixture estimate bullet with auditor Group C3/C4 bounded reservation text.
7. **§10 (L229, L231)**: Updated conditional Fixtures `23` and `25` to align with C2/C3 and B1/C1.
- **Byte-Identical Preserved Sections**: `§3`, `§4`, `§5.1`, `§5.2`, `§6`, `§7.1–§7.14`, `§7.16–§7.17`, `§9`, and `§10` fixtures `1–22` and `24` remain byte-identical to `v0.6`.

---

## 5. Counterexample & 30-Fixture Verification

- **12 Counterexamples Verified**: `F(x)=0.05+0.9x, x=1` (`L=0` unsound); `x=1-2^-53, s=1-2^-20` (rounded stagnation); `N=E=[1,1]`, `N=[0,0], E=[1,1]`, `N=[0,1], E=[2^-1074, 1]`; `[0, 0.8]` `o=T` rejected; `partition=[0,0], E=[100,100], N=[100,100], E=[100,100]` rejected; `N=[1,1], E=[10, 10.001]` rejected by legacy adapter; `5,000`-step `16`-weight replay (`105,000+` visits, `> 1.5 MB`) rejected at ingress; `1->1000` scale bounded under `200` grouped events (`truncated=false`); `raw_public_sidecar` byte+LF without double-LF; self-rehashed contradictory `certified_label`/`harm_label` rejected by B2 validator.
- **30-Fixture Disposition**: All 30 fixtures (`1`–`25`, `18a`–`18f`, including reconciled `23` and `25`) are fully supported by `Spec v0.7` §§2.2, 5–8, 10.

---

## 6. Proposed Approval Register

See [PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.7.md](./PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.7.md) (`OD-04`, `OD-07`, `Budget Tradeoff`, `OD-08`, `OD-09`, `OD-10` — all `PROPOSED_PENDING_INDEPENDENT_REVIEW`) and [PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.7.md](./PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.7.md) (`OT-01`–`OT-09`).
