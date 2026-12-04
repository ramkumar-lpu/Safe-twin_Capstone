# M3-R5 Internal Correction Report

**Status**: `PHASE_3C_M3_R5_READY_FOR_INDEPENDENT_REVIEW`  
**Controlling Audit**: `docs/audits/CODEX_PHASE_3C_M3_R4_CLOSURE_AUDIT.md`  
**Controlling Audit SHA-256**: `4446ebb309b80929afffbd1c1fbd1b532ad9425eea0ec28191106d418901fe48`  
**R4 Baseline Checkpoint**: `/home/ram/safetwin-verify/m3-r4-checkpoint` (156/156 R4 manifest members verified prior to edits)

---

## 1. Root Cause & Minimal Correction

1. **Defect in `research/src/safe_twin_research/oracle/intake.py`**:
   - `_verify_trusted_admission_binding(admitted)` previously initialized `scenario_id` and `real_idx` from the caller-supplied `admitted.verified_scenario.scenario_id` and `admitted.expected_realization_index`, and `construct_unlabeled_oracle_input(admitted)` did the same on lines 604 and 614. When `admitted.verified_scenario.scenario_id` was malformed (e.g., `"invalid"`), `OracleReplayError.__init__` (`errors.py:93`) rejected the malformed ID with an untyped `ValueError`, which `realization.py` surfaced as `OracleInternalError` instead of `INVALID_AUXILIARY_LATENT`.
2. **Correction Applied**:
   - `_verify_trusted_admission_binding` now looks up `trusted = _TRUSTED_ADMISSIONS.get(token)` under `_TRUSTED_ADMISSIONS_LOCK` first and constructs all `OracleReplayError` instances exclusively from `trusted.scenario_id` and `trusted.expected_realization_index` (or safe `"0" * 64` / `0` if `trusted is None`).
   - Added `_retained_error_identity(admitted)` so `construct_unlabeled_oracle_input` also uses immutable retained identity for all `OracleReplayError` raises while preserving the exact 1-argument function signatures of both `_verify_trusted_admission_binding` and `construct_unlabeled_oracle_input`.
   - `verify_trusted_replay_input` (`realization.py`) continues to capture `auth_identity = resolve_trusted_admission_identity(admitted)` before calling `root_provider.get_restricted_root()` and re-raises `OracleReplayError("INVALID_AUXILIARY_LATENT", ..., scenario_id=auth_scenario_id, realization_index=auth_real_idx)`, preserving the already captured identity if eviction occurs between lookups.
   - `OracleInternalError` remains strictly reserved for genuine unexpected implementation faults; `ValueError` is never broadly caught and relabeled.

---

## 2. Regression & Verification Evidence

Executed in native offline CPython `3.11.18` (`/home/ram/safetwin-verify/m3-r2-verify/.venv/bin`) with `PYTHONPATH=/mnt/e/Capstone_SAfe_Twin/src:/mnt/e/Capstone_SAfe_Twin/research/src`:
- `ruff check research/src/safe_twin_research/oracle/intake.py research/src/safe_twin_research/oracle/realization.py tests/research/test_phase_3c_m3_r5_retained_identity_binding.py`: **All checks passed!** (exit `0`)
- `mypy --strict research/src/safe_twin_research/oracle/intake.py research/src/safe_twin_research/oracle/realization.py tests/research/test_phase_3c_m3_r5_retained_identity_binding.py`: **Success: no issues found in 3 source files** (exit `0`)
- `pytest -q tests/research/test_phase_3c_m3*.py tests/research/*m1*r3*`: **`19 passed in 26.13s`** (exit `0`)
  - Includes `tests/research/test_phase_3c_m3_r5_retained_identity_binding.py` (3 new tests covering malformed/empty/wrong-type `scenario_id` and `realization_index`, valid-format substitutions, post-capture eviction, provider-check precedence, initial expiry, and genuine internal construction/serialization/regeneration faults).

---

## 3. Focused Independent Closure Instructions

1. Verify `docs/PHASE_3C_M3_R5_CANDIDATE_MANIFEST.txt` (158 members) against `/mnt/e/Capstone_SAfe_Twin`.
2. In an isolated offline CPython 3.11.18 environment, run:
   - `ruff check research/src/safe_twin_research/oracle/intake.py research/src/safe_twin_research/oracle/realization.py tests/research/test_phase_3c_m3_r5_retained_identity_binding.py`
   - `mypy --strict research/src/safe_twin_research/oracle/intake.py research/src/safe_twin_research/oracle/realization.py tests/research/test_phase_3c_m3_r5_retained_identity_binding.py`
   - `pytest -q tests/research/test_phase_3c_m3*.py tests/research/*m1*r3*`
3. Independently probe a genuine non-refused admission with `verified_scenario.scenario_id = "invalid"` (preserving valid admission token, auxiliary payload, and sterile provider) and confirm `OracleReplayError` with `code == "INVALID_AUXILIARY_LATENT"` and retained `scenario_id` / `realization_index`.
4. Confirm `M4`–`M6` remain gated and unauthorized.
