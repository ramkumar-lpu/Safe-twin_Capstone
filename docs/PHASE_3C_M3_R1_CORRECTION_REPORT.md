# SAFE-TWIN — Phase 3C-M3-R1 Targeted Security and Replay Correction Report

> **Date**: 2026-12-01  
> **Verdict**: `PHASE_3C_M3_R1_READY_FOR_INDEPENDENT_REVIEW`  
> **Controlling Independent Audit**: `docs/audits/CODEX_PHASE_3C_M3_IMPLEMENTATION_AUDIT.md` (`d831fa6c63ab6607a681c7ee4c95fbbf190ed9799547d4b3546e6a264c22b500`)  
> **Preserved Pre-R1 Snapshot**: `/home/ram/safetwin-verify/m3-pre-r1-snapshot` (`151`-path `1b209c716204e7140ffd3e0c3e26b2d6de9eb7299e9d96acc6881051402e7751`; `148`-path code/test `93d900dfd358f0d8fb1a825555f20b61ac7105a78c2b7c66d2c6cdd4acddca60`)  
> **Verification Workspace**: `/home/ram/safetwin-verify/m3-r1-verify` (CPython `3.11.18`)  
> **Isolated Retained Tests (outside repo manifest)**: `test_phase_3c_m1_r2_internal_compat.py` (`0c765d623a098ac09ca9ee3bfcecd853ebd5d82c1ca20494701969c9aab71caf`), `test_phase_3c_m1_r2_lifecycle_and_boundaries.py` (`2bbe67aba20664e90242215fd39c259039be728856340fa83f4df4e246f4a671`), `test_phase_3c_m3_internal_adversarial.py` (`d1cc1753a6ce99c676efc56d36649fc9ccb1302ee68b99242f2d40b3030e970c`)  
> **Status**: Ready for independent review; **not** independently accepted. `M4`–`M6` remain **BLOCKED**; production execution remains **DISABLED**.

---

## 1. Pre-R1 Counterexamples, Source Changes & Precedence

| Finding | Pre-R1 Reproduction (`/home/ram/safetwin-verify/m3-pre-r1-snapshot`) | Specification Justification & R1 Fix |
|---|---|---|
| **M3-01** (`realization.py`) | Wrong root ID + injected exhaustion returned `REPLAY_MISMATCH` with `regen_calls=0`. | v0.8 §7 B2 Stage 4 precedence: moved `restricted_root_id != root_ctx.restricted_root_id` check into the final `REPLAY_MISMATCH` decision **after** regeneration. Simultaneous-failure matrix verified (`UNTRUSTED_ROOT` -> `INVALID_AUXILIARY_LATENT` -> `REPLAY_EXHAUSTED` -> `REPLAY_MISMATCH`, with `regen_calls == 1` on exhaustion/mismatch and `0` on refusal/provider/auxiliary errors). |
| **M3-02** (`realization.py`) | `None` provider returned `AttributeError` (valid receipt) or `INVALID_AUXILIARY_LATENT` (altered receipt). | v0.8 §3 & §7 B1/B2: immediately validates `isinstance(root_ctx, RestrictedRootContext)`, `type(key) is bytes`, `len(key) == 32`, `type(id) is str`, and `id == compute_restricted_root_id(key)` before `construct_unlabeled_oracle_input`, mapping invalid/absent returns to `UNTRUSTED_ROOT` with authenticated `scenario_id` and `realization_index`. |
| **M3-03** (`realization.py`) | `RuntimeError("STERILE_DIAG_MARKER_XYZ")` leaked marker in `str(exc)` with `__cause__ is not None`. | v0.8 §3, §7 & `RULE-SEC-05`: catches `Exception` (never `BaseException`), records `provider_failed = True`, and raises a fixed nonsecret `OracleReplayError("UNTRUSTED_ROOT", ...)` **outside** the `except` block using authenticated `scenario_id` and `err_real_idx`. Verified zero marker/ID/cause/context leakage in `str`, `repr`, and `traceback.format_exception`. |
| **M3-04** (`replay.py`) | Warm `cursor("mask", "a", sub_id=0)` followed by `cursor("mask", "a", sub_id=False)` returned the same cursor. | v0.8 §3 strict prefix identity: moved `build_replay_message(..., counter=0)` **before** `self._cursors.get(key)` on every `cursor()` call. Cold and warm `bool`/`float` aliases reject with `ValueError` without altering existing cursor counters. |

---

## 2. Outstanding Integration Obligation (Tracked for M5)

As noted in `CODEX_PHASE_3C_M3_IMPLEMENTATION_AUDIT.md`, `verify_trusted_replay_input` reads `scenario = admitted.verified_scenario` for Stage 3 public refusal before accessing `root_provider` or calling `construct_unlabeled_oracle_input`. Before exposing any externally authoritative Stage 3 refusal in M5 integration, the caller must authenticate the public scenario against retained admission state without constructing latent semantics or accessing restricted roots.

---

## 3. Static Gates, 104-Test Combined Suite & Pure Branch Coverage

Executed in `/home/ram/safetwin-verify/m3-r1-verify` (CPython `3.11.18`):
- `uv lock --check --offline`: `Resolved 41 packages in 1ms` (exit `0`)
- `uv run --offline ruff check .`: `All checks passed!` (exit `0`)
- `uv run --offline ruff format --check .`: `202 files already formatted` (exit `0`)
- `uv run --offline mypy`: `Success: no issues found in 53 source files` (exit `0`)
- `PYTHONPATH=src:research/src uv run --offline lint-imports --no-cache`: `Analyzed 74 files, 326 dependencies. Contracts: 4 kept, 0 broken.` (exit `0`)
- **Focused M3-R1 closure tests** (`test_phase_3c_m3_r1_replay_closure.py`): **3 passed in 0.55s** (exit `0`)
- **Combined 104-test suite** (`101` M3 tests incl. packaging isolation & retained isolated tests + `3` new M3-R1 tests): **104 passed in 22.28s** (exit `0`, `/tmp/m3_r1_combined_cov.json`):

| Scope | Statement | Pure Branch | Missing Branches |
|---|---:|---:|---:|
| `src/safe_twin/` | 831/934 (88.97%) | 180/238 (75.63%) | 58 |
| `research/src/safe_twin_research/` | 3208/3683 (87.10%) | 1178/1556 (75.71%) | 378 |
| `oracle/replay.py` | 185/187 (98.93%) | 77/78 (98.72%) | 1 (`[400, 404]`) |
| `oracle/realization.py` | 107/109 (98.17%) | 32/32 (100.00%) | 0 |
| `oracle/arithmetic.py` | 177/180 (98.33%) | 87/90 (96.67%) | 3 |
| `oracle/equilibrium.py` | 239/240 (99.58%) | 119/122 (97.54%) | 3 |
| `oracle/fixtures.py` | 643/760 (84.61%) | 272/398 (68.34%) | 126 |
| `oracle/intake.py` | 206/232 (88.79%) | 78/98 (79.59%) | 20 |
| `oracle/contracts.py` | 381/413 (92.25%) | 113/146 (77.40%) | 33 |
| `oracle/errors.py` | 38/42 (90.48%) | 14/18 (77.78%) | 4 |
| `oracle/serialization.py` | 52/54 (96.30%) | 24/26 (92.31%) | 2 |
| `contracts/oracle_scenario.py` | 62/62 (100.00%) | 11/12 (91.67%) | 1 |

*Note: Remaining `[400, 404]` in `replay.py` is the preserved defensive non-exhaustion re-raise in `run_replay_fixture_script`. Final M6 coverage gates remain open.*
