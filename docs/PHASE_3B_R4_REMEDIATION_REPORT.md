# Phase 3B-R4 Configuration Preflight & Coverage Remediation Report

> **Date**: 2026-12-01  
> **Foundation Checkpoint**: `64460759b952a00ac271fddcec1f9de928ae38e6`  
> **Status**: `PHASE_3B_R4_REMEDIATED_PENDING_INDEPENDENT_AUDIT` (Phase 3C–3E & Phase 4 remain BLOCKED; Production UNAUTHORIZED)

---

## 1. Scope & Objective

Following the independent Phase 3B-R3 audit verdict (`PHASE_3B_FAIL` in [CODEX_PHASE_3B_R3_ACCEPTANCE_REPORT.md](./audits/CODEX_PHASE_3B_R3_ACCEPTANCE_REPORT.md)), Phase 3B-R4 addressed:

1. **Residual `config.py` preflight gaps (B02/B03)**:
   - Validating `UnresolvedRequirementNotice.status` against `{"provisional", "pending_validation", "unavailable"}` prior to `EffectiveConfig.model_validate()`.
   - Validating `ReproducibilityConfig.random_seed` within `0 <= random_seed <= (1 << 31) - 1`.
   - Enforcing UTF-8 encoded byte-length limits (and rejecting lone surrogates) via `_check_utf8_str(...)`.
   - Running `preflight_primitive_record(preflight_tree)` over the bounded primitive projection and reconstructing strict `tuple` containers before `EffectiveConfig.model_validate()`.
2. **Branch coverage closure**:
   - Raising `safe_twin_research` aggregate branch coverage to `>= 80%` and every `research/src/safe_twin_research/scenarios/` module to `>= 90%` branch coverage via meaningful regression and boundary tests.

No changes were made to `src/safe_twin/`, `pyproject.toml`, `uv.lock`, `.github/`, `research/config/*`, or the scientific generator / RNG / release authority methodology.

---

## 2. Modified & Added Files

### Modified
- `research/src/safe_twin_research/scenarios/config.py`:
  - Added `_ALLOWED_REQ_STATUSES = frozenset({"provisional", "pending_validation", "unavailable"})`, `_MAX_EFFECTIVE_SEED = (1 << 31) - 1`, and `_check_utf8_str(...)`.
  - Updated `_project_and_validate_effective_config(...)` to build `preflight_tree`, execute `preflight_primitive_record(preflight_tree)`, and reconstruct strict tuples prior to `EffectiveConfig.model_validate()`.
- `docs/PROGRESS.md`: Updated Phase 3B status to R4 remediated, pending independent re-audit.

### Added
- `tests/research/test_phase_3b_r4_config.py`
- `tests/research/test_phase_3b_r4_helpers.py`
- `tests/research/test_phase_3b_r4_intake.py`
- `tests/research/test_phase_3b_r4_serialization.py`
- `docs/PHASE_3B_R4_REMEDIATION_REPORT.md`

---

## 3. Native WSL Verification Results

Verification was executed in a clean native WSL staging directory (`/home/ram/safetwin-audit/phase3b-r4.PQa9cRE7`) using CPython `3.11.18`, `uv sync --locked --offline --python /home/ram/.local/bin/python3.11 --group dev`, and a 126-file `source.sha256` manifest (`sha256sum --strict -c source.sha256` passed).

| Check | Result |
|---|---|
| `uv lock --check --offline` | Passed (exit `0`) |
| `uv run --offline ruff format --check .` | Passed (`114 files already formatted`) |
| `uv run --offline ruff check .` | Passed (`All checks passed!`) |
| `PYTHONPATH=research/src uv run --offline mypy` | Passed (`Success: no issues found in 43 source files`) |
| `PYTHONPATH=research/src uv run --offline lint-imports --no-cache` | Passed (`4 kept, 0 broken`; 59 files, 234 dependencies) |
| Full `pytest` (`UV_OFFLINE=1` for `test_packaging_isolation.py`) | **132 passed in 90.57s (0:01:30)**, 0 failed, 0 skipped |

---

## 4. Branch & Statement Coverage (`coverage.json`)

| Scope / Module | Statements | Branch Coverage | Gate |
|---|---|---|---|
| `safe_twin` (package aggregate) | `897/934` (`96.04%`) | `211/238` (`88.66%`) | `>= 80%` ✅ |
| `safe_twin_research` (package aggregate) | `1395/1438` (`97.01%`) | `511/540` (`94.63%`) | `>= 80%` ✅ |
| Combined (`safe_twin` + `safe_twin_research`) | `2292/2372` (`96.63%`) | `722/778` (`92.80%`) | — |
| `scenarios/actions.py` | `40/40` (`100.00%`) | `12/12` (`100.00%`) | `>= 90%` ✅ |
| `scenarios/config.py` | `315/337` (`93.47%`) | `125/138` (`90.58%`) | `>= 90%` ✅ |
| `scenarios/generator.py` | `63/67` (`94.03%`) | `8/8` (`100.00%`) | `>= 90%` ✅ |
| `scenarios/intake.py` | `153/157` (`97.45%`) | `76/80` (`95.00%`) | `>= 90%` ✅ |
| `scenarios/observable.py` | `55/55` (`100.00%`) | `4/4` (`100.00%`) | `>= 90%` ✅ |
| `scenarios/rng.py` | `97/97` (`100.00%`) | `40/40` (`100.00%`) | `>= 90%` ✅ |
| `scenarios/serialization.py` | `281/286` (`98.25%`) | `159/166` (`95.78%`) | `>= 90%` ✅ |
| `scenarios/topology.py` | `61/61` (`100.00%`) | `28/28` (`100.00%`) | `>= 90%` ✅ |

---

## 5. Deterministic Output Preservation

Verified via `authorize_phase_3b_release(workspace_root=Path.cwd())` and `generate_pool(ctx)` in `/home/ram/safetwin-audit/phase3b-r4.PQa9cRE7`:

- `candidate_count`: `1000`
- `jsonl_bytes`: `9038665`
- `public_dataset_sha256`: `3ac1cd9ffc6459566d5a73cf9aadcfa1f243c24037e448147bc4eb8a6d5875dc`
- `manifest_bytes`: `541`
- `manifest_sha256`: `ac99262c5fe3a5e8c9a7b3bec838eaa3d8533fbf18a712dd1a6411c2880d5751`

---

## 6. Next Step

Await independent Codex re-audit of **Phase 3B-R4**. Phase 3C–3E and Phase 4 remain blocked pending explicit Phase 3B acceptance and separate authorization.
