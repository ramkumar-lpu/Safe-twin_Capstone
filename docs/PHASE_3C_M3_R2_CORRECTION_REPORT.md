# SAFE-TWIN — Phase 3C-M3-R2 Targeted Trust-Boundary Closure Report

> **Date**: 2026-12-01  
> **Verdict**: `PHASE_3C_M3_R2_READY_FOR_INDEPENDENT_REVIEW`  
> **Controlling Independent Audit**: `docs/audits/CODEX_PHASE_3C_M3_R1_CLOSURE_AUDIT.md` (`0ebea6d2db66b37c0cf28c4b019a0f4845b2b38a9667b59f2971ba0420d55b95`)  
> **Preserved Pre-R2 Snapshot**: `/home/ram/safetwin-verify/m3-pre-r2-snapshot` (`152`-path `78b4f1d8b7f56b8bf37778127a56223c833fd5d4cfb5c2fe7561fc1fafa59d98`; `149`-path `04a5d7a57a3bbe67dbd7887108ea8f7e08093fd5eb3bed696a9599d1560b3aea`)  
> **Verification Workspace**: `/home/ram/safetwin-verify/m3-r2-verify` (CPython `3.11.18`)  
> **M1 Amendment Notice**: `research/src/safe_twin_research/oracle/intake.py` includes a narrowly scoped identity-only lookup amendment (`RetainedAdmissionIdentity`, `resolve_trusted_admission_identity`). Accepted historical M1 snapshots (`/home/ram/safetwin-verify/m1-accepted-snapshot`) remain unchanged; the amended M3-R2 candidate requires independent affected-interface review of `intake.py`.  
> **Status**: Ready for independent review; **not** independently accepted. `M4`–`M6` remain **BLOCKED**; production execution remains **DISABLED**.

---

## 1. Pre-R2 Counterexamples & Targeted Corrections

| Finding | Pre-R2 Reproduction (`/home/ram/safetwin-verify/m3-pre-r2-snapshot`) | R2 Fix & Verification |
|---|---|---|
| **M3-02** (`realization.py`) | Uninitialized `RestrictedRootContext.__new__(RestrictedRootContext)` raised `AttributeError: 'RestrictedRootContext' object has no attribute 'restricted_root_key'` (`provider_calls=1`). | Captures `restricted_root_key` and `restricted_root_id` **once** inside `try ... except Exception:`, validates exact `RestrictedRootContext`, `bytes` (32), `str`, and `compute_restricted_root_id(key) == id`, and constructs an internally owned immutable `RestrictedRootContext` snapshot used exclusively for regeneration and final comparison. Preserves `BaseException` (`KeyboardInterrupt`). |
| **M3-03** (`intake.py` + `realization.py`) | Replaced `verified_scenario.scenario_id="f"*64` and `expected_realization_index=7` + provider failure returned `UNTRUSTED_ROOT` with `scenario_id="f"*64, realization_index=7`. | Added `resolve_trusted_admission_identity(admitted) -> RetainedAdmissionIdentity` in `intake.py` using `admission_token` under `_TRUSTED_ADMISSIONS_LOCK` without latent semantic construction or provider access. Missing/invalid/expired tokens fail closed with `OracleIngressError("INDEX_MISMATCH", ..., stage=1)` (zero provider calls, no unverified receipt identity). For genuine retained admissions, outward `UNTRUSTED_ROOT` and `REPLAY_MISMATCH` always carry the **retained** `scenario_id` and `expected_realization_index`. |

### Distinction Between Admission Checks

1. **Identity-only authentication** (`resolve_trusted_admission_identity`): resolves `(candidate_index, scenario_id, expected_realization_index)` from retained Stage 1 state via `admission_token`; does **not** validate public/auxiliary receipt fields.
2. **Full receipt binding verification** (`_verify_trusted_admission_binding`): validates every field on `AdmittedReleaseIntake` against the retained Stage 1 record.
3. **Auxiliary latent semantic construction** (`construct_unlabeled_oracle_input`): parses and validates `UnlabeledOracleInput` after Stage 3 refusal and provider acquisition.

### Narrowly Scoped `intake.py` Amendment Diff

- Added `RetainedAdmissionIdentity` dataclass and `scenario_id: str` field on `_TrustedAdmissionRecord` (populated from `verified_scenario.scenario_id` at `admit_release_candidate_intake`).
- Added `resolve_trusted_admission_identity(admitted: AdmittedReleaseIntake) -> RetainedAdmissionIdentity` using `_TRUSTED_ADMISSIONS_LOCK` and `_TRUSTED_ADMISSIONS.get(token)`.
- Preserved `_MAX_RETAINED_ADMISSIONS = 4096`, FIFO eviction, lock scope, and `_verify_trusted_admission_binding`; `replay.py` was **not** modified.

---

## 2. Verification Outcomes & Pure Branch Coverage

Executed in `/home/ram/safetwin-verify/m3-r2-verify` (CPython `3.11.18`):
- **Static Gates (all exit `0`)**: `uv lock --check --offline` (`Resolved 41 packages in 1ms`), `ruff check .` (`All checks passed!`), `ruff format --check .` (`205 files already formatted`), `mypy` (`Success: no issues found in 53 source files`), `lint-imports --no-cache` (`Analyzed 74 files, 326 dependencies. Contracts: 4 kept, 0 broken.`).
- **Focused M3-R2 closure tests** (`test_phase_3c_m3_r2_trust_boundary_closure.py`): **2 passed in 1.20s** (exit `0`).
- **Affected M1 admission/concurrency tests** (incl. M1-R3 concurrency): **26 passed in 2.65s** (exit `0`).
- **Repository-manifest 94-test suite** (all 15 repository test files incl. packaging isolation): **94 passed in 8.44s** (exit `0`).
- **Combined 106-test selection (with 3 historical isolated tests)**: **105 passed, 1 failed in 25.30s** (exit `1`, `/tmp/m3_r2_combined_cov.json`). The sole failure is `test_phase_3c_m3_internal_adversarial.py:590` (`d1cc1753...`, preserved outside repo manifest), which asserted pre-R2 `OracleReplayError("INVALID_AUXILIARY_LATENT")` for an expired token instead of M3-R2's fail-closed `OracleIngressError("INDEX_MISMATCH")`.

| Scope | Statement | Pure Branch | Missing Branches |
|---|---:|---:|---:|
| `src/safe_twin/` | 831/934 (88.97%) | 180/238 (75.63%) | 58 |
| `research/src/safe_twin_research/` | 3224/3697 (87.21%) | 1184/1562 (75.80%) | 378 |
| `oracle/intake.py` | 221/247 (89.47%) | 82/102 (80.39%) | 20 |
| `oracle/realization.py` | 108/108 (100.00%) | 34/34 (100.00%) | 0 |
| `oracle/replay.py` | 185/187 (98.93%) | 77/78 (98.72%) | 1 (`[400, 404]`) |
| `oracle/arithmetic.py` | 177/180 (98.33%) | 87/90 (96.67%) | 3 |
| `oracle/equilibrium.py` | 239/240 (99.58%) | 119/122 (97.54%) | 3 |
| `oracle/fixtures.py` | 643/760 (84.61%) | 272/398 (68.34%) | 126 |
| `oracle/contracts.py` | 381/413 (92.25%) | 113/146 (77.40%) | 33 |
| `oracle/errors.py` | 38/42 (90.48%) | 14/18 (77.78%) | 4 |
| `oracle/serialization.py` | 52/54 (96.30%) | 24/26 (92.31%) | 2 |
| `contracts/oracle_scenario.py` | 62/62 (100.00%) | 11/12 (91.67%) | 1 |

*Note: M5 externally authoritative Stage 3 refusal authentication remains tracked for M5 integration. Final M6 coverage gates remain open.*
