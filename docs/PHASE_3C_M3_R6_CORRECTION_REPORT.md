# M3-R6 Internal Correction Report

**Status**: `PHASE_3C_M3_R6_READY_FOR_INDEPENDENT_REVIEW`  
**Controlling Audit**: `docs/audits/CODEX_PHASE_3C_M3_R5_CLOSURE_AUDIT.md`  
**Controlling Audit SHA-256**: `e05beb57552ce8ea0d318849bd200da6314bf2bdd80dbc45106ec994bd73bdbc`  
**R5 Baseline Checkpoint**: `/home/ram/safetwin-verify/m3-r5-checkpoint` (158/158 R5 manifest members verified prior to edits)

---

## 1. Root Cause & Minimal Correction

1. **Defect in `research/src/safe_twin_research/oracle/intake.py`**:
   - `_retained_error_identity(admitted)` previously performed a second registry lookup *after* `_verify_trusted_admission_binding(admitted)` succeeded and returned `("0" * 64, 0)` on a registry miss. That fallback index `0` participated in `replay_provenance.realization_index` comparison, causing valid nonzero realizations (`realization_index = 7`) to fail under post-verification eviction while realization `0` succeeded.
2. **Correction Applied**:
   - **Single-lookup retained identity (`intake.py`)**: Deleted `_retained_error_identity` completely. `_verify_trusted_admission_binding(admitted)` now records the verified `RetainedAdmissionIdentity(candidate_index=trusted.expected_index, scenario_id=trusted.scenario_id, expected_realization_index=trusted.expected_realization_index)` in thread-local `_VERIFIED_ADMISSION_STATE.identity` upon successful verification (preserving the 1-argument signature for existing concurrency tests). `construct_unlabeled_oracle_input(admitted)` reads and clears `_VERIFIED_ADMISSION_STATE.identity` in `try/finally` and uses that already-verified immutable identity for all subsequent auxiliary validation, provenance comparison, and error metadata—eliminating the second lookup and any `"0" * 64` / `0` fallback in scientific computation.
   - **Explicit unavailable-identity representation (`errors.py`)**: Updated `OracleReplayError.__init__` so `scenario_id` and `realization_index` may be `None` (both `None`, setting `identity_authenticated = False`, rejecting mixed `None`/non-`None`) when authenticated identity is genuinely unavailable (e.g., unbound/pre-verification-evicted calls to `_verify_trusted_admission_binding` / `construct_unlabeled_oracle_input`), never fabricating `"0" * 64` or `0` as an authenticated identity.
   - **Approved lifetime semantics preserved**:
     - Initially expired / pre-capture evicted admission -> Stage 1 `OracleIngressError("INDEX_MISMATCH")`, `0` provider calls.
     - Eviction during provider access / before full binding verification -> `OracleReplayError("INVALID_AUXILIARY_LATENT")` with captured `auth_identity` (`realization.py`).
     - Eviction after successful full binding verification -> continues using the retained immutable verified identity consistently across realization indices `0`, `1`, `7`, and `999`.

---

## 2. Verification Evidence (Native Offline CPython `3.11.18`)

Executed using `/home/ram/safetwin-verify/m3-r2-verify/.venv/bin` with `PYTHONPATH=/mnt/e/Capstone_SAfe_Twin/src:/mnt/e/Capstone_SAfe_Twin/research/src`:
- `ruff check research/src/safe_twin_research/oracle/errors.py research/src/safe_twin_research/oracle/intake.py research/src/safe_twin_research/oracle/realization.py tests/research/test_phase_3c_m3_r6_admission_lifetime.py`: **All checks passed!** (exit `0`)
- `mypy --strict research/src/safe_twin_research/oracle/errors.py research/src/safe_twin_research/oracle/intake.py research/src/safe_twin_research/oracle/realization.py tests/research/test_phase_3c_m3_r6_admission_lifetime.py`: **Success: no issues found in 4 source files** (exit `0`)
- `pytest -q tests/research/test_phase_3c_m3*.py tests/research/*m1*r3*`: **`26 passed in 9.85s`** (exit `0`), including `tests/research/test_phase_3c_m3_r6_admission_lifetime.py` (7 parametrized/targeted tests across indices `0`, `1`, `7`, `999` and every eviction boundary).

---

## 3. Focused Independent Closure Instructions

1. Verify `docs/PHASE_3C_M3_R6_CANDIDATE_MANIFEST.txt` (160 members) against `/mnt/e/Capstone_SAfe_Twin`.
2. In an isolated offline CPython 3.11.18 environment, run:
   - `ruff check research/src/safe_twin_research/oracle/errors.py research/src/safe_twin_research/oracle/intake.py research/src/safe_twin_research/oracle/realization.py tests/research/test_phase_3c_m3_r6_admission_lifetime.py`
   - `mypy --strict research/src/safe_twin_research/oracle/errors.py research/src/safe_twin_research/oracle/intake.py research/src/safe_twin_research/oracle/realization.py tests/research/test_phase_3c_m3_r6_admission_lifetime.py`
   - `pytest -q tests/research/test_phase_3c_m3*.py tests/research/*m1*r3*`
3. Independently verify deterministic eviction immediately after `_verify_trusted_admission_binding` at indices `0`, `1`, `7`, and `999` succeeds consistently, while eviction before `_verify_trusted_admission_binding` rejects with `INVALID_AUXILIARY_LATENT` and retained identity, and `construct_unlabeled_oracle_input(unbound)` sets `scenario_id=None`, `realization_index=None`, `identity_authenticated=False`.
4. Confirm scientific specifications remain unchanged and `M4`–`M6` remain gated and unauthorized.
