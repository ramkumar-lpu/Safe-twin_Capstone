# SAFE-TWIN — Phase 3C M1-R2 Final Internal Verification Report

> **Date**: 2026-12-01  
> **Verdict**: `M1_R2_FINAL_INTERNAL_VERIFICATION_PASSED`  
> **Frozen R2 Candidate**: `138`-path `da251c6c8d000a0cb88353352898ffcde3be9bc2c47b606d03ed1d23d0e73965`; `137`-path code/test `c66e207a1adbf0cf989e42638c495287787ed8a474de501bcd8849e190160f83` (preserved untouched)  
> **R2 Correction Report**: `docs/PHASE_3C_M1_R2_CORRECTION_REPORT.md` (`d14c4b299ab07ba3aff2683bc1feef3eef5bb65695504d7f670741b79dc23919`, preserved untouched)  
> **Preserved R2 Snapshot**: `/home/ram/safetwin-verify/m1-r2-snapshot`  
> **Verification Workspace**: `/home/ram/safetwin-verify/m1-r2-verify` (CPython `3.11.18`)  
> **Status**: Internal verification only; does **not** constitute independent Codex acceptance. `M2` integration and `M3+` remain **BLOCKED**; production execution remains **DISABLED**.

---

## 1. Historical Internal Test Failure Analysis

- **Failed Historical Test**: `test_adversarial_m1_03_and_m1_04_all_six_fixture_families` in `/home/ram/safetwin-verify/m1-r1-internal/tests/research/test_phase_3c_m1_r1_adversarial.py` (line 528).
- **Root Cause**: Exclusively an obsolete R1 test fixture (`charged_f_rows=6`, `last_charged_row=None`) that previously bypassed R1 validation and reached `test_w_max`. Under M1-R2 (`M1-04` Case 3), `BudgetCounterFixtureResult._validate_budget_result` rejects `charged_f_rows > 0` with `last_charged_row=None` during Pydantic model validation before `test_w_max` is checked. No implementation defect exists.
- **Resolution**: Preserved the historical R1 file untouched (and do **not** report it as passed). Created an R2-compatible copy in `/home/ram/safetwin-verify/m1-r2-verify/tests/research/test_phase_3c_m1_r2_internal_compat.py` supplying a valid `ChargedRowIdentity` for the `test_w_max` assertion while retaining a separate negative regression asserting that `charged_f_rows=6, last_charged_row=None` is rejected.

---

## 2. Trusted Admission Registry Lifecycle (`oracle/intake.py`)

Source-level inspection of `_TRUSTED_ADMISSIONS`, `_TrustedAdmissionRecord`, `_verify_trusted_admission_binding`, `admit_release_candidate_intake`, and `construct_unlabeled_oracle_input`:

1. **Creation**: Created at the end of `admit_release_candidate_intake` after all Stage 1/2 bounds, profile, and sidecar checks pass, keyed by a fresh 256-bit `secrets.token_hex(32)` `admission_token`.
2. **Release / Eviction**: `OrderedDict` FIFO eviction (`popitem(last=False)`) when `len(_TRUSTED_ADMISSIONS) >= _MAX_RETAINED_ADMISSIONS` (`4096`); otherwise retained in-process.
3. **Public Refusal**: `check_public_delete_cascade_refusal` is a pure predicate on `EngineScenario`; it does not read or remove `_TRUSTED_ADMISSIONS` and never triggers Stage 4 latent construction.
4. **Successful Deferred Construction**: `construct_unlabeled_oracle_input` reads `_TRUSTED_ADMISSIONS.get(admitted.admission_token)` without deleting it; repeated use of the same unchanged receipt is permitted (consistent with the v0.8 specification, which defines no single-use policy).
5. **Failed Deferred Construction**: `_TRUSTED_ADMISSIONS` is never mutated on failure; genuine Stage-1 records remain intact.
6. **Unused Receipts**: Remain in `_TRUSTED_ADMISSIONS` until displaced FIFO after `4096` newer admissions.
7. **Bounded State**: Strictly bounded at `4096` `_TrustedAdmissionRecord` entries.
8. **Immutability / Shared References**: `_TrustedAdmissionRecord` is `@dataclass(frozen=True, slots=True)` storing only immutable `bytes`, `int`, and `str` (canonical JSON bytes of `public_meta`, `release_binding`, and `verified_scenario`). No mutable `BaseModel` references are shared with caller receipts.
9. **Mutation / Substitution Resistance**: Copied, unchecked, or `object.__setattr__`-mutated receipts cannot mutate `_TRUSTED_ADMISSIONS` and are rejected by `_verify_trusted_admission_binding`. Cross-admission token substitution is rejected because every public and auxiliary field is checked against the token's retained record.
10. **Concurrency**: Verified under `ThreadPoolExecutor(max_workers=4)` across 8 independent concurrent admissions and deferred reads (`results == list(range(8))`).
11. **Remaining Trust-Boundary Limitation**: In-process Python encapsulation is **not** a security boundary against arbitrary Python code execution in the same process (`RULE-SEC-04`).

---

## 3. Suite-by-Suite Verification & Pure Branch Coverage

Executed in `/home/ram/safetwin-verify/m1-r2-verify` (CPython `3.11.18`):

- **Static Gates (all exit `0`)**: `uv lock --check --offline` (`Resolved 41 packages in 1ms`), `ruff check .` (`All checks passed!`), `ruff format --check .` (`175 files already formatted`), `mypy` (`Success: no issues found in 49 source files`), `lint-imports --no-cache` (`Analyzed 66 files, 289 dependencies. Contracts: 4 kept, 0 broken.`).
- **Suite 1 — Original 63 selected regression tests** (incl. packaging isolation): **63 passed in 5.98s** (exit `0`).
- **Suite 2 — 6 existing R2 tests** (`test_phase_3c_m1_r2_closure.py`): **6 passed in 0.93s** (exit `0`).
- **Suite 3 — 4 R2-compatible internal tests** (`test_phase_3c_m1_r2_internal_compat.py`): **4 passed in 0.83s** (exit `0`). *(Original historical `test_phase_3c_m1_r1_adversarial.py` failed 1/4 at line 528 as documented in §1.)*
- **Suite 4 — 4 lifecycle & fixture boundary tests** (`test_phase_3c_m1_r2_lifecycle_and_boundaries.py`): **4 passed in 0.84s** (exit `0`).
- **Adapted Codex counterexamples**: `ALL_ADAPTED_CODEX_COUNTEREXAMPLES_REJECTED_ON_R2` (exit `0`).
- **Combined 77-test suite**: **77 passed in 16.32s** (exit `0`, `/tmp/m1_r2_final_combined_cov.json`):

| Scope | Statement | Pure Branch | Missing Branches |
|---|---:|---:|---:|
| `src/safe_twin/` | 831/934 (88.97%) | 180/238 (75.63%) | 58 |
| `research/src/safe_twin_research/` | 2493/2962 (84.17%) | 861/1234 (69.77%) | 373 |
| `oracle/fixtures.py` | 643/760 (84.61%) | 272/398 (68.34%) | 126 |
| `oracle/intake.py` | 200/227 (88.11%) | 77/98 (78.57%) | 21 |
| `oracle/contracts.py` | 381/413 (92.25%) | 113/146 (77.40%) | 33 |
| `oracle/errors.py` | 38/42 (90.48%) | 14/18 (77.78%) | 4 |
| `oracle/serialization.py` | 51/54 (94.44%) | 23/26 (88.46%) | 3 |
| `contracts/oracle_scenario.py` | 62/62 (100.00%) | 11/12 (91.67%) | 1 |

*Note: Final M6 gates (>=80% pure branch per package and >=90% per applicable new/modified module) remain future M6 requirements and are **not** claimed as passed.*
