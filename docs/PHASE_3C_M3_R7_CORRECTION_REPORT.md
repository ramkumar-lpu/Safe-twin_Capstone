# M3-R7 Final Admission Dataflow Correction Report

**Status**: `PHASE_3C_M3_R7_READY_FOR_INDEPENDENT_REVIEW`  
**Controlling Audit**: `docs/audits/CODEX_PHASE_3C_M3_R6_CLOSURE_AUDIT.md`  
**Controlling Audit SHA-256**: `b382f88982db19e72a4e185fa25929d9ed1903481d85cf2af126e43ef36e202e`  
**R6 Baseline**: `docs/PHASE_3C_M3_R6_CANDIDATE_MANIFEST.txt` (160/160 members verified, SHA-256 `4a0d27933c024748e1981e932264ff8c09fa116f6cc14b3ba54d5d3cc25a6f83`)

---

## 1. Root Cause & Architectural Correction

1. **Removed Thread-Local Admission State (`research/src/safe_twin_research/oracle/intake.py`)**:
   - Removed `_VERIFIED_ADMISSION_STATE = threading.local()` completely (verified `NO_THREAD_LOCAL_OR_CONTEXTVARS_FOUND` across `research/src/safe_twin_research/`).
   - Updated `_verify_trusted_admission_binding(admitted: AdmittedReleaseIntake) -> RetainedAdmissionIdentity` to return the authenticated immutable `RetainedAdmissionIdentity` directly.
   - `construct_unlabeled_oracle_input(admitted)` retains that returned `RetainedAdmissionIdentity` in its local call frame (`verified_identity`) for auxiliary latent validation, `replay_provenance.realization_index` comparison, and authenticated diagnostic attribution, eliminating same-thread reentrant frame interference.
   - Updated monkeypatch instrumentation in `tests/research/test_phase_3c_m1_r3_concurrency.py` and `tests/research/test_phase_3c_m3_r6_admission_lifetime.py` to return the `RetainedAdmissionIdentity` from `_verify_trusted_admission_binding`.

2. **Identity Provenance & Absent-Identity Representation (`errors.py`, `replay.py`, `realization.py`, `intake.py`)**:
   - **`research/src/safe_twin_research/oracle/errors.py`**: Added `identity_authenticated: bool = False` (keyword-only, validated `type(identity_authenticated) is bool`, and rejecting `identity_authenticated=True` when `scenario_id is None`). `OracleReplayError.identity_authenticated` now derives from verified provenance rather than merely non-null `scenario_id`.
   - **`research/src/safe_twin_research/oracle/replay.py`**: Removed all fabricated `"0" * 64` and `0` identifiers where no authenticated admission exists:
     - `RestrictedRootContext.__post_init__` -> `scenario_id=None, realization_index=None`
     - `compute_restricted_root_id` -> `scenario_id=None, realization_index=None`
     - `RestrictedReplayStream.__init__` -> `scenario_id=None, realization_index=None` on invalid `root_context`; `self._scenario_id = scenario_id` (never `"0" * 64` or unauthenticated `pairing_key`)
     - `PrefixCursor.next_word` -> passes `scenario_id=scenario_id` and `realization_index=self.realization_index if scenario_id is not None else None`
     - `run_replay_fixture_script` -> passes `scenario_id=None`
   - **`research/src/safe_twin_research/oracle/intake.py` & `realization.py`**: Explicitly pass `identity_authenticated=True` when constructing `OracleReplayError` from genuinely captured `RetainedAdmissionIdentity` / `_TrustedAdmissionRecord`.

---

## 2. Verification Evidence (Native Offline CPython `3.11.18`)

- **Ruff** (`uv run ruff check research/src/safe_twin_research/oracle/errors.py research/src/safe_twin_research/oracle/intake.py research/src/safe_twin_research/oracle/realization.py research/src/safe_twin_research/oracle/replay.py tests/research/test_phase_3c_m1_r3_concurrency.py tests/research/test_phase_3c_m3_r6_admission_lifetime.py tests/research/test_phase_3c_m3_r7_admission_dataflow.py`): **`All checks passed!`** (exit `0`)
- **Strict Mypy** (`MYPYPATH=research/src:src uv run mypy --strict research/src/safe_twin_research/oracle/errors.py research/src/safe_twin_research/oracle/intake.py research/src/safe_twin_research/oracle/realization.py research/src/safe_twin_research/oracle/replay.py tests/research/test_phase_3c_m3_r7_admission_dataflow.py`): **`Success: no issues found in 5 source files`** (exit `0`)
- **Pytest** (`PYTHONPATH=research/src:src uv run pytest tests/research/test_phase_3c_m1_r3_concurrency.py tests/research/test_phase_3c_m3_replay_and_realization.py tests/research/test_phase_3c_m3_r1_replay_closure.py tests/research/test_phase_3c_m3_r2_trust_boundary_closure.py tests/research/test_phase_3c_m3_r3_identity_attribution.py tests/research/test_phase_3c_m3_r5_retained_identity_binding.py tests/research/test_phase_3c_m3_r6_admission_lifetime.py tests/research/test_phase_3c_m3_r7_admission_dataflow.py -q`): **`35 passed in 25.05s`** (exit `0`, `0` failed, `0` skipped)

### Covered R7 Scenarios (`tests/research/test_phase_3c_m3_r7_admission_dataflow.py`)
- Exact R6 same-thread nested-construction witness (`1 -> 7`) succeeding for both inner and outer frames.
- 3-level nested construction (`0 -> 7 -> 999`), inner failure isolation, and outer failure attribution to outer identity.
- Separate concurrent threads across indices `0`, `1`, `7`, and `999`.
- Eviction at all audited boundaries (before capture, during provider access, after `_verify_trusted_admission_binding`) across `0`, `1`, `7`, and `999`.
- Lower-level replay utilities (`compute_restricted_root_id`, `RestrictedRootContext`, `RestrictedReplayStream`, `PrefixCursor.next_word`, unbound `construct_unlabeled_oracle_input`, direct `OracleReplayError` without provenance) reporting `identity_authenticated=False`.
