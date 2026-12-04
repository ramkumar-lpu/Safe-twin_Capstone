# SAFE-TWIN — Phase 3C v0.8 Three-Edit Closure Report

> **Date**: 2026-12-01  
> **Verdict**: `PHASE_3C_V08_READY_FOR_INDEPENDENT_REVIEW` (Phase 3C Implementation **BLOCKED**)  
> **Accepted Phase 3B Checkpoint**: `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`  
> **Accepted 129-File Fingerprint**: `bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3`  
> **Controlling Review**: [CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.7.md](./audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.7.md) (raw SHA-256 `65667f8439aad9a917596c8f9d2f233500dcc629ecc839c5ead9727cb8ef11b5`, preserved unmodified)

---

## 1. Deliverables (`v0.8`)

All `v0.1`–`v0.7` and historical audit documents remain preserved unmodified:
1. [SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.8.md](./SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.8.md)
2. [PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.8.md](./PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.8.md)
3. [PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.8.md](./PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.8.md)
4. [PHASE_3C_V08_CORRECTION_REPORT.md](./PHASE_3C_V08_CORRECTION_REPORT.md) (this report)
5. [PROGRESS.md](./PROGRESS.md) (updated status entries only)

---

## 2. Three-Edit Application Matrix & Exact Excerpts

| Edit | Findings | Location | Exact Auditor Text & Applied Normative Excerpt |
|---|---|---|---|
| **Edit 1** (Consequence failure field availability) | `C05`, `N03` | `Spec v0.8` §7.15 (L162); `Plan v0.8` `OT-06` (L27) | Replaced both contradictory `(present iff failure_stage == "consequence"...)` annotations on `partial_diagnostics` and `certificate_endpoints` with verbatim auditor text: *"Serialize both keys on every variant. Both are non-null iff `failure_stage` is `consequence` and `reason_code` is `WIDTH_AND_THRESHOLD_FAILED`, `WIDTH_EXCEEDED` or `THRESHOLD_STRADDLE`. In that case validate the complete partition, endpoints and recomputed reason. For a consequence arithmetic failure retain both completed worlds and serialize both keys `null`. At `baseline`/`intervention` both keys are `null`."* Aligns §7.15 field table with §7.15 B2 parent validator across all 6 required cases (baseline null, intervention null, early consequence arithmetic failure with both worlds + both keys null, consequence width/threshold failure with full evidence, `harm_label=None`, self-rehashed contradictions rejected). |
| **Edit 2** (Pin Fixture 23 reference witness) | `N02` | `Spec v0.8` §2.2 (L41), §10 Fixture `23` (L229); `Plan v0.8` `OT-04` (L25) | Replaced *"Pin a nonsecret vector with rejected and accepted masks and a singleton `choose` repeated to reach the boundary."* with verbatim auditor text: *"The fixture-23 reference for the cursor transformation uses the sterile word sequence `0,0,60,0` followed by `4,092` zeros at word indices `4..4095`. This is a primitive reference witness only. For two consecutive `degraded_mask_trial(2)` operations the returned bits and accepted flags are `([1,1],false)` at `[0,2)` and `([0,1],true)` at `[2,4)`. Then `4,092` `choose(1)` operations return index `0` and consume one word each. The next `choose(1)`, `op_index` `4094`, fails before requesting another word, with `4,094` completed outputs and `final_counter=4096`. Compare this known-word transformation at the sterile primitive boundary. The public fixture API retains the existing §3 keyed stream; `OT-03` independently verifies that stream using nonsecret fixed vectors."* Reconciled §10 Fixture `23` and `OT-04` without any counter override, production API, or replay execution. |
| **Edit 3** (Deterministic replay output reservation) | `N02` | `Spec v0.8` §8 (L180–182); `Plan v0.8` `OT-07` (L28) | Replaced *"Count visits and reserve worst-case output before evaluation, returning an ingress bound error on excess."* with verbatim auditor text: *"Before any draw, count the actual validated versioned input. Use a streaming bound for the complete versioned output envelope with both 64-character digest fields, discriminator, `fixture_only`, `step_outputs` array, `status`, `failing_op_index` and `final_counter`. For each scripted op reserve one versioned `ReplayStepOutput` including its actual zero-based `op_index`, `cursor_before=cursor_after=4096` for digit width, and the maximum serialized value for its type: `m−1` for `randbelow`, `false` for `bernoulli`, `item_count−1` for `choose`, `len(weights)−1` for `weighted`, or a versioned `MaskTrialOutput` with `m_orig` single-digit bits and `accepted=false`. Charge every object, array, key and scalar and its depth, every UTF-8 key/value string, each numeric token and the exact §7 canonical JSON byte length including punctuation. Use all `n` output records for a conservative upper bound on every prefix. Take the componentwise maxima for envelope alternatives `(OK,null)` and `(REPLAY_EXHAUSTED,n−1)` with `final_counter=4096`. Digest placeholders are 64 lowercase hex characters. Reservation templates are size witnesses only and need not be semantically executable. Reject before evaluation as soon as any actual-input or reserved-output bound exceeds §8. Actual outputs must also pass validation. Use this same rule for `OT-07`."* |

---

## 3. Unified-Diff Assessment (`v0.7` -> `v0.8`)

Copied `v0.7` to `v0.8` via `cp`, producing minimal localized hunks:
- **`Spec v0.8`** (`5` hunks): `@@ -1,17` (version metadata & §1), `@@ -38,7` (Edit 2 in §2.2), `@@ -159,7` (Edit 1 in §7.15), `@@ -177,9` (Edit 3 in §8), `@@ -226,6` (Edit 2 in §10 Fixture `23`).
- **`Register v0.8`** (`2` hunks): `@@ -1,17` (version metadata), `@@ -19,15` (`OD-09`/`OD-10` & traceability).
- **`Plan v0.8`** (`2` hunks): `@@ -1,9` (version metadata), `@@ -22,9` (`OT-04`, `OT-06`, `OT-07`).
- **Byte-Identical Preserved Content**: `§3`, `§4`, `§5.1`, `§5.2`, `§5.3`, `§6`, `§2.1`, `§7` external intake / certified parent validation / whole-variant hashing / lossless legacy adapter, `§2.2` grouped 200-record transition witness, `§9`, all fixture rows except Fixture `23`, and `OT-01`, `OT-02`, `OT-03`, `OT-05`, `OT-08`, `OT-09` remain byte-identical to `v0.7`.

---

## 4. Analytical Resource Calculations (Verified Against Unchanged Schemas)

- **Normal Research Input**: `7,244` JSON visits (`9,334` joint visits including separate public sidecar parse; `1,028,988` bytes joint conservative transport bound `< 1 MiB`), depth `7`.
- **Normal Certified Result**: `3,629` visits (`482,657` bytes conservative bound `< 1 MiB`), depth `4`.
- **Oversized Weighted Script**: `5,000` instructions $\times$ `16` weights each = `23` visits per versioned instruction = `115,000` visits before envelope (`> 100,000`) -> rejected at ingress before the first draw.
- **Compact Exhaustion Script**: `4,097` `choose(1)` instructions -> `4,096` completed operations, failure at `op_index 4096`; input `28,679` visits and `<= 229,432` bytes before fixed envelope; reserved output `45,067` visits and `<= 385,118` bytes before fixed envelope; additional fixed envelope bound `<= 1,024` bytes and `<= 64` visits each.
- **Fixture 23 Two-Mask Witness**: Literal `0,0,60,0` + `4,092` zeros witness adds two nested `MaskTrialOutput` objects and four bits to a comparable compact script and fits within the same `100,000`-visit / `1 MiB` limits without executing replay.

---

## 5. `C01`–`C07` & `N01`–`N05` Dispositions & Preserved Fixtures

- **Preserved `CLOSED_AT_SPEC_LEVEL` (zero regressions)**: `C01`, `C02`, `C03`, `C04`, `C06`, `C07`, `N01`, `N04`, `N05`.
- **`CORRECTED_PENDING_INDEPENDENT_REVIEW`**: `C05` (Edit 1), `N02` (Edits 2–3), `N03` (Edit 1).
- **30 Fixture Dispositions**: All 29 unchanged fixtures (`1`–`22`, `18a`–`18f`, `24`, `25`) retain their `v0.7` dispositions; Fixture `23` is reconciled to the pinned sterile word-sequence reference witness and §8 structural reservation rule.

---

## 6. `OT-04`, `OT-06`, `OT-07` Updates, Approval Register & Remaining Limitations

- **`OT-04`**: Bound cursor evidence to the literal Fixture `23` primitive reference witness (`0,0,60,0` + `4,092` zeros) while preserving `OT-03`'s independent nonsecret keyed-stream verification.
- **`OT-06`**: Explicitly tests `OracleUnresolvedNumericalResult` baseline/intervention null keys, early consequence arithmetic failure with both completed worlds preserved and `null` unfinished `partial_diagnostics`/`certificate_endpoints`, and consequence width/threshold failure with complete evidence.
- **`OT-07`**: Enforces the exact §8 structural reservation algorithm (componentwise envelope maxima `(OK,null)` / `(REPLAY_EXHAUSTED,n-1)` with `final_counter=4096`, 64-char hex digest placeholders, rejection before first draw, actual output validation, and identical admission across independent implementations) across oversized weighted scripts, compact exhaustion scripts, and all hard limits independently.
- **Approval Register & Future Gates**: `OD-04`, `OD-07`, `Budget Tradeoff`, `OD-08`, `OD-09`, and `OD-10` remain `PROPOSED_PENDING_INDEPENDENT_REVIEW`. Future implementation gates (`>= 80%` aggregate branch coverage per package, `>= 90%` module branch coverage, `oracle_scenario.py` hardening, offline lock, Ruff, strict mypy, `lint-imports`, packaging isolation, fingerprinted native WSL acceptance) and protected research/foundation obligations (`0.2.2`, `0.2.3-proposed`, `A001` `proposed_not_accepted`, Mode B `pending_prompt_2_mode_b`, `null` benchmark hashes, `is_production_eligible: false`, execution `DISABLED`, `F09`, global `F10`, `OD-06`, `F01`, `F12`) remain preserved. Original patent and external mathematical materials remain unavailable.
