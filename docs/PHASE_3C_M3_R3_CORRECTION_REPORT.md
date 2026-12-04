# SAFE-TWIN — Phase 3C-M3-R3 Final Identity Attribution Correction Report

> **Date**: 2026-12-01  
> **Verdict**: `PHASE_3C_M3_R3_READY_FOR_INDEPENDENT_REVIEW`  
> **Controlling Independent Audit**: `docs/audits/CODEX_PHASE_3C_M3_R2_CLOSURE_AUDIT.md` (`8ade6de6596d6a039a3e20ee9bd1f402a4edd5cb20c9b1384de0f754512c587a`)  
> **Preserved Pre-R3 Snapshot**: `/home/ram/safetwin-verify/m3-pre-r3-snapshot` (`153`-path `ce2c9dfebcf08005056635fb333f1d6e9c76ba0c7fe951c1a1e34c4b111cf1f2`; `150`-path `1bddee843e903f02c1333cf428dcd489bc8fc5362732c9f4aef29857763c85c1`)  
> **Verification Workspace**: `/home/ram/safetwin-verify/m3-r2-verify` (CPython `3.11.18`)  
> **Status**: Ready for independent review; **not** independently accepted. `M4`–`M6` remain **BLOCKED**; production execution remains **DISABLED**.

---

## 1. Pre-R3 Residual Reproduction & Targeted Fix (`M3-03`)

- **Pre-R3 Reproduction** (`/home/ram/safetwin-verify/m3-pre-r3-snapshot`):  
  With a valid `RestrictedRootProvider`, substituting `verified_scenario.scenario_id = "f" * 64` and `expected_realization_index = 7` on an admitted `AdmittedReleaseIntake` caused `construct_unlabeled_oracle_input(admitted)` to raise `OracleReplayError("INVALID_AUXILIARY_LATENT")` with `scenario_id="f"*64` and `realization_index=7` instead of the retained trusted identity (`orig_scen_id = 8404857c...`, `realization_index = 0`).
- **Root Cause**:  
  `verify_trusted_replay_input` in `research/src/safe_twin_research/oracle/realization.py` captured `(auth_scenario_id, auth_real_idx)` from `resolve_trusted_admission_identity(admitted)` at Stage 1/4 entry, but let `construct_unlabeled_oracle_input(admitted)` and deterministic replay regeneration exceptions propagate unmodified without re-attributing `(auth_scenario_id, auth_real_idx)` or suppressing raw exception chains.
- **Fix (`research/src/safe_twin_research/oracle/realization.py` only; `intake.py` and `replay.py` unchanged)**:
  - Wrapped `construct_unlabeled_oracle_input(admitted)` in `try ... except OracleReplayError` / `except Exception` capturing `(code, reason)` and raising `OracleReplayError(code, reason, scenario_id=auth_scenario_id, realization_index=auth_real_idx)` **outside** the `except` block (normalizing unexpected `Exception` to `INVALID_AUXILIARY_LATENT` and keeping `__cause__ is None` and `__context__ is None`).
  - Wrapped deterministic replay regeneration (`RestrictedReplayStream`, `generate_latent_realization`, `generate_shock_tensor`, canonical preimage serialization) in `try ... except OracleReplayError` / `except Exception` capturing `(code, reason)` and raising `OracleReplayError(code, reason, scenario_id=auth_scenario_id, realization_index=auth_real_idx)` **outside** the `except` block (normalizing unexpected `Exception` to `REPLAY_MISMATCH` and keeping `__cause__ is None` and `__context__ is None`).
  - Used `auth_scenario_id` and `oracle_input.engine_scenario` for stream construction and latent regeneration.

---

## 2. Complete Stage 4 Error-Path Inventory (`verify_trusted_replay_input`)

| Line Range (`realization.py`) | Stage / Condition | Raised Exception & Code | Attributed Identity |
|---|---|---|---|
| `220` | `resolve_trusted_admission_identity(admitted)` fails (missing/invalid/expired `admission_token`) | `OracleIngressError("INDEX_MISMATCH", ..., stage=1)` | Fail-closed before provider/latent access (`0` calls) |
| `243–249` | `validated_root_ctx is None` (provider error, wrong type, non-32-byte key, or `root_id` mismatch) | `OracleReplayError("UNTRUSTED_ROOT", ...)` | `(auth_scenario_id, auth_real_idx)` |
| `253–270` | `construct_unlabeled_oracle_input(admitted)` fails (`OracleReplayError` or normalized `Exception` -> `INVALID_AUXILIARY_LATENT`) | `OracleReplayError(code, reason, ...)` (`__cause__=None`, `__context__=None`) | `(auth_scenario_id, auth_real_idx)` |
| `277–332` | Deterministic replay regeneration / canonical serialization fails (`OracleReplayError`, e.g. `REPLAY_EXHAUSTED`, or normalized `Exception` -> `REPLAY_MISMATCH`) | `OracleReplayError(code, reason, ...)` (`__cause__=None`, `__context__=None`) | `(auth_scenario_id, auth_real_idx)` |
| `334–346` | Root ID, canonical latent bytes, canonical latent SHA-256, or shock digest mismatch | `OracleReplayError("REPLAY_MISMATCH", ...)` | `(auth_scenario_id, auth_real_idx)` |

---

## 3. Isolated Test Preservation & Compatibility Record

- **Preserved original isolated test** (untouched):  
  `/home/ram/safetwin-verify/m3-adversarial/tests/research/test_phase_3c_m3_internal_adversarial.py`  
  SHA-256: `d1cc1753a6ce99c676efc56d36649fc9ccb1302ee68b99242f2d40b3030e970c`
- **Versioned replacement isolated test** (in `/home/ram/safetwin-verify/m3-r2-verify`):  
  `/home/ram/safetwin-verify/m3-r2-verify/tests/research/test_phase_3c_m3_internal_adversarial_r3_compat.py`  
  SHA-256: `25dfd099c857ef8d5a7fbf01b8cc3e470660eaa8a5633bc5ede86ef5c9372bf0`
- **Minimal compatibility diff** (3 assertion sites updated from pre-R2 `OracleReplayError("INVALID_AUXILIARY_LATENT")` to fail-closed `OracleIngressError("INDEX_MISMATCH")` for expired/tampered `admission_token`):
  - Line `579`: comment updated for M3-R2/R3 expired-receipt behavior.
  - Lines `589–591`: `OracleReplayError` / `"INVALID_AUXILIARY_LATENT"` -> `OracleIngressError` / `"INDEX_MISMATCH"`.
  - Line `602`: `with pytest.raises(OracleReplayError):` -> `with pytest.raises(OracleIngressError):`.

---

## 4. Verification Results (`/home/ram/safetwin-verify/m3-r2-verify`, CPython `3.11.18`)

- **Static Gates (all exit `0`)**:
  - `uv lock --check --offline` -> `Resolved 41 packages in 1ms`
  - `uv run --offline ruff check .` -> `All checks passed!`
  - `uv run --offline ruff format --check .` -> `206 files already formatted`
  - `uv run --offline mypy` -> `Success: no issues found in 53 source files`
  - `PYTHONPATH=src:research/src uv run --offline lint-imports --no-cache` -> `Analyzed 74 files, 326 dependencies. Contracts: 4 kept, 0 broken.`
- **Focused M3-R3 identity attribution test** (`tests/research/test_phase_3c_m3_r3_identity_attribution.py`): **1 passed in 0.45s** (exit `0`).
- **Combined verification suite** in `/home/ram/safetwin-verify/m3-r2-verify` (`177` repository tests + `12` isolated verification tests = `189` total): **189 passed in 33.39s** (exit `0`).
