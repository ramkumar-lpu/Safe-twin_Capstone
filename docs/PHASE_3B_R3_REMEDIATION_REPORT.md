# SAFE-TWIN — Phase 3B-R3 Regression-First Boundary Closure Report

> **Status**: `PHASE_3B_R3_REMEDIATED_PENDING_INDEPENDENT_AUDIT`  
> **Date**: 2026-12-01  
> **Accepted Foundation Checkpoint**: `64460759b952a00ac271fddcec1f9de928ae38e6`  
> **Previous Audited 118-Path Fingerprint**: `07403d4de13962880c3ba8d90580ddeeef39f1bc16b112d697b1239f3be754a8`  
> **Audit Reference**: [CODEX_PHASE_3B_R2_ACCEPTANCE_REPORT.md](./audits/CODEX_PHASE_3B_R2_ACCEPTANCE_REPORT.md) (preserved unmodified)

---

## 1. Root Causes & Exact Changed Lines

- **B01 (HIGH — Snapshot Member Exact-Type Integrity)**:
  - *Root Cause*: `verify_checked_release_context()` (`config.py:552-584`) checked `type(snap) is VerifiedReleaseSnapshot` and compared members with `!=`, allowing `float` (`42.0`, `1000.0`), `int`/`str` subclasses, or custom `__eq__` objects to pass equality before consumption.
  - *Fix*: Added `_validate_snapshot_exact_types_and_values()` (`config.py:613-647`) enforcing `type(val) is str` / `type(val) is int` **before** equality against authoritative constants on every one of the 11 snapshot fields.
- **B02 (HIGH — Typed Serializer Profile Conformance & Complete `EffectiveConfig` Bounds)**:
  - *Root Cause*: `serialize_scenario_record()` (`serialization.py:432-448`) did not invoke `validate_v03_profile_conformance()`. `_project_and_validate_effective_config()` (`config.py:250-367`) forwarded `fs.enabled_tiers` and several scalar/nested fields into `EffectiveConfig.model_validate()` without pre-checking container types, cardinalities, and scalar lengths.
  - *Fix*: Consolidated typed and external scenario paths into `_validate_and_encode_scenario_primitives()` (`serialization.py:432-466`) and `_validated_scenario_to_envelope()` (`serialization.py:109-123`). Hardened `_project_and_validate_effective_config()` (`config.py:265-375`) to check every top-level and nested container/cardinality/scalar/hash field before `EffectiveConfig.model_validate()`.
- **B03 (MEDIUM — Complete Bounded Public Encoding & Canonical Defaults)**:
  - *Root Cause*: `canonical_encode_json()` (`generator.py:60-92`) accepted `max_bytes=None` or `max_bytes > MAX_RECORD_BYTES`. `verify_external_scenario_record()` hashed caller raw `primitive` dicts via `_scenario_to_envelope(primitive)`, raising raw `KeyError` when defaultable fields were omitted.
  - *Fix*: `canonical_encode_json()` (`generator.py:60-85`) now enforces `type(max_bytes) is int and 1 <= max_bytes <= MAX_RECORD_BYTES` (rejecting `None`, `bool`, `<= 0`, and `> 1 MiB` with `PoolBudgetError`). External verification now hashes `_validated_scenario_to_envelope(scenario)` after `EngineScenario.model_validate_json()`.

---

## 2. Regression-First Reproduction Evidence (`task-1255` -> `task-1298`)

Executed `tests/research/test_phase_3b_r3_regressions.py` **against the untouched R2 implementation first** (`task-1255`, `exit 1`, `4 failed, 3 passed in 20.77s`):

| Test | Pre-Fix (R2) Result & Observed Failure | Post-Fix (R3, `task-1298`) |
|---|---|---|
| `test_r3_b01_snapshot_exact_member_types_and_values` | **FAILED** — `public_seed=42.0` passed `verify_checked_release_context()` (`42.0 == 42`), failing later in `CounterStream` instead of `ReleaseBindingError` | **PASSED** |
| `test_r3_b02_typed_serializer_enforces_profile_conformance` | **FAILED** — `serialize_scenario_record()` did not raise `IntakeValidationError` on `environment_id="env-custom-1"` | **PASSED** |
| `test_r3_b02_b03_effective_config_projection_bounds_before_recursive_validate` | **PASSED** (sentinel confirmed pre-validate rejection; R3 adds explicit `enabled_tiers` & full field checks) | **PASSED** |
| `test_r3_b03_canonical_encode_json_rejects_none_and_oversized_limits` | **FAILED** — `canonical_encode_json({"a": 1}, max_bytes=None)` did not raise `PoolBudgetError` | **PASSED** |
| `test_r3_b03_t06_omitted_defaultable_fields_canonical_policy` | **FAILED** — omitting `schema_version` raised raw `KeyError: 'schema_version'` at `serialization.py:111` | **PASSED** |
| `test_r3_t04_t09_generator_family_maximum_topology_98_edges` | **PASSED** (`50` resources, `97` forward + `1` reverse = `98` edges, reciprocal pair verified) | **PASSED** |
| `test_r3_t05_exhaustive_scale_parameter_matrix_all_r_and_states` | **PASSED** (all `r ∈ {0, 1, 2, 3, 4}` × 3 states) | **PASSED** |

---

## 3. Exact Snapshot-Field Validation Matrix (`B01`)

Verified in `_validate_snapshot_exact_types_and_values()` (`config.py:613-647`) before equality comparison:

| Field | Required Exact Type | Approved Value | Negative Coverage |
|---|---|---|---|
| `foundation_checkpoint` | `type(v) is str` | `64460759b952a00ac271fddcec1f9de928ae38e6` | `_SubStr`, `_EqualAny`, wrong str |
| `generator_version` | `type(v) is str` | `safe-twin-phase-3b-generator-v0.3` | `_SubStr`, wrong str |
| `profile_path` | `type(v) is str` | `docs/SAFE_TWIN_PHASE_3A_R1_GENERATOR_SPEC_v0.3.md` | `_SubStr`, wrong str |
| `profile_sha256` | `type(v) is str` | `89c11031a3bbc818312b43dc82dd55287a759d318b0ec31629780e3a48e0073c` | `_SubStr`, `"0"*64` |
| `effective_config_sha256` | `type(v) is str` | `24f8e8e5fe27fe28a32b3da9a070cf353ab65947c7ed65797951cd9b67c9b11a` | `_SubStr`, `"0"*64` |
| `lock_sha256` | `type(v) is str` | `463e5da0b1b95afa153597a838c415ce573cd063164a0214966aeb9b21d070a1` | `_SubStr`, `"0"*64` |
| `python_implementation` | `type(v) is str` | `CPython` | `_SubStr`, `"PyPy"` |
| `python_version` | `type(v) is str` | `3.11.18` | `_SubStr`, `"3.11.17"` |
| `approval_status` | `type(v) is str` | `APPROVED_FOR_PHASE_3B_ONLY` | `_SubStr`, `"REVOKED"` |
| `public_seed` | `type(v) is int` | `42` | `42.0`, `_SubInt(42)`, `_EqualAny(42)`, `99` |
| `candidate_count` | `type(v) is int` | `1000` | `1000.0`, `_SubInt(1000)`, `2` |

---

## 4. Shared Scenario Validation Architecture & Canonical-Default Policy

Both `serialize_scenario_record(scenario)` and `verify_external_scenario_record(raw, ...)` execute `_validate_and_encode_scenario_primitives(primitive)`:
1. Bounded input inspection (`parse_bounded_json_record` / `preflight_primitive_record`) or bounded typed projection (`_scenario_to_bounded_primitives`, zero `model_dump()` calls).
2. Exact primitive preflight (`depth <= 32`, `visits <= 100,000`, `string <= 1,024 B`, `aggregate <= 1 MiB`, no cycles, finite floats).
3. Bounded canonical JSON encoding (`<= MAX_RECORD_BYTES - 1`).
4. Source-contract validation (`EngineScenario.model_validate_json()`, including `CanonicalAction.action_digest`).
5. Approved v0.3 profile conformance (`validate_v03_profile_conformance()`).
6. Canonical validated envelope (`_validated_scenario_to_envelope()`, including all required defaults) and `scenario_id` verification.
7. Bounded canonical serialization with single LF (`<= 1 MiB`).
8. Optional indexed replay (`expected_index is not None` via `TrustedReleaseContext`).

- **Canonical-Default Policy**: Consistent with v0.3 §7 (`exclude_defaults=False`), `EngineScenario.model_validate_json()` materializes schema defaults (`schema_version="1.0.0"`, `dependencies=()`, etc.) and `_validated_scenario_to_envelope()` hashes the complete canonical envelope including defaults. Omitting a defaultable field whose omission alters the envelope (e.g., non-empty `dependencies`) fails with `IntakeValidationError("scenario_id mismatch")`; omitting a required field fails with `IntakeValidationError`; no raw `KeyError` can escape.

---

## 5. Public Entry-Point Validation Matrix

| Public Entry Point | Input Types | Trusted Release Req | Exact Type / Bounds | Preflight / Source / Profile / Digest | Encoding Cap / Typed Failures |
|---|---|---|---|---|---|
| `authorize_phase_3b_release(workspace_root)` | `Path` (abs), optional `EffectiveConfig` | Establishes `TrustedReleaseContext` | Descriptor-safe root, bounded `EffectiveConfig` projection | YAML + `EffectiveConfig` + SHA-256 against authority | `4 MiB` artifact cap; `ReleaseBindingError` |
| `generate_public(ctx, index)` | `TrustedReleaseContext`, exact `int` | Yes (`verify_checked_release_context`) | `type(index) is int`, `0 <= index < 1000` | Internal deterministic build + `EngineScenario` | N/A (returns `EngineScenario`); `ReleaseBindingError`, `ScenarioGenerationError` |
| `generate_pool(ctx, ...)` | `TrustedReleaseContext`, lower caps | Yes (`1000` candidates) | `type(cap) is int`, `<= 64 MiB` / `64 KiB` | Uses `serialize_scenario_record` + collision checks | `64 MiB` JSONL / `64 KiB` manifest; `PoolBudgetError`, `DuplicateCandidateError` |
| `serialize_scenario_record(scenario)` | Exact `EngineScenario` | No (record serializer) | `_scenario_to_bounded_primitives` (no `model_dump`) | Unified pipeline (preflight + source + v0.3 profile + ID) | `1 MiB` incl. LF; `IntakeValidationError`, `PoolBudgetError` |
| `verify_external_scenario_record(raw, ...)` | `bytes` or `dict` (rejects `BaseModel`) | Required when `expected_index is not None` | `parse_bounded_json_record` / `preflight_primitive_record` | Unified pipeline + optional indexed replay | `1 MiB` incl. LF; `IntakeValidationError`, `ReleaseBindingError` |
| `canonical_encode_json(value, max_bytes=...)` | Exact primitives, `int` `max_bytes` | No (bounded utility) | `1 <= max_bytes <= 1 MiB` (no `None`) | `preflight_primitive_value` before `normalize_json_value` | `<= 1 MiB`; `IntakeValidationError`, `PoolBudgetError` |
| `preflight_primitive_record` / `parse_bounded_json_record` | `dict` / `bytes` | No (intake guard) | Exact primitives, `1 MiB`, depth `32`, `100k` visits, `1024 B` str | Rejects `BaseModel`, dup keys, `NaN`, cycles, lone surrogates | N/A (returns `dict`); `IntakeValidationError` |

*(Low-level deterministic helpers `CounterStream`, `generate_topology_edges`, `sample_capacity_and_load`, `generate_public_action` validate exact `int`/bounds and carry no release-approval semantics.)*

---

## 6. Verification, Preserved Outputs & Fingerprints

- **Preserved Deterministic Outputs**:
  - `candidate_count`: `1000`, `jsonl_bytes`: `9038665`, `public_dataset_sha256`: `3ac1cd9ffc6459566d5a73cf9aadcfa1f243c24037e448147bc4eb8a6d5875dc`
  - `manifest_bytes`: `541`, `manifest_sha256`: `ac99262c5fe3a5e8c9a7b3bec838eaa3d8533fbf18a712dd1a6411c2880d5751`
  - `scenario_id` (`0, 1, 999`): `8404857ccc2ced832f03315a3932c4889bd9af5c3aba6dd22a82d5387d75b437`, `b5fb8604ab009c93fd031cf481624d1c93ba9b14966893e6fb912e10859537d2`, `8ff11d6cc602f386c5c732bc14cfacf13afc04abc570d0c028042229f3048e91`
- **T01–T11 Status**: `T01`–`T10` **PASS** (`T04`/`T09` updated with 97+1=98 generator-family topology; `T05` exhaustive across `r ∈ 0..4` × 3 states); `T11` full provenance deferred to 3D/3E. `B04` and `B05` remain **CLOSED**.
- **Actual Verification Results (`task-1298`)**:
  - `uv lock --check` -> `exit 0` (`Resolved 41 packages in 6ms`)
  - `uv run ruff format --check research/src/safe_twin_research/scenarios/ tests/research/` -> `exit 0` (`13 files already formatted`)
  - `uv run ruff check research/src/safe_twin_research/scenarios/ tests/research/` -> `exit 0` (`All checks passed!`)
  - `uv run mypy research/src/safe_twin_research/scenarios/ tests/research/` -> `exit 0` (`Success: no issues found in 13 source files`)
  - `PYTHONPATH=research/src uv run lint-imports` -> `exit 0` (`Analyzed 59 files, 233 dependencies`, `Contracts: 4 kept, 0 broken`)
  - `timeout 180s env PYTHONPATH=research/src uv run pytest -p no:cacheprovider tests/research/ -v` -> `exit 0` (**`18 passed in 41.64s`**)
- **Coverage Obligation**: Full-package `--cov-branch` was not run on `/mnt/e/` and remains **UNVERIFIED** pending independent native WSL verification by Codex.
- **Scoped Diff & Fingerprints**: `git diff --exit-code 64460759b952a00ac271fddcec1f9de928ae38e6` on all protected paths exited `0`. SHA-256 fingerprints:
  - `caaa6e5413b87a165fcbd85a4eda488e5d84eb6b9d3dcfea19190498a679ca48  research/config/phase_3b_release_record.yaml`
  - `3799966dec19bba2d1de3226c3902439c25c90c6fcb352c51aa384b793eadba0  research/src/safe_twin_research/scenarios/actions.py`
  - `e34ad56576444ad4856683c49c63db3e42b057cbc9a1754198242bb7cf01a0c5  research/src/safe_twin_research/scenarios/config.py`
  - `9938cde21e8127e5c64822397094362538d70184c213b1369c4e34716a239ee6  research/src/safe_twin_research/scenarios/errors.py`
  - `f257f1066ed36e847491c4de47207b8d0dd9618912fb885cb6e23f2481966c71  research/src/safe_twin_research/scenarios/generator.py`
  - `1f594e8ec6ca1baa2c741c852ef09fc3c51b61e978c217fa1cda728867933eed  research/src/safe_twin_research/scenarios/__init__.py`
  - `47aa7b6564d71979cd2b6057bb0b27d7cde2248e6c7343ce710889c857964c21  research/src/safe_twin_research/scenarios/intake.py`
  - `76be8cf6192a9d07eaefaf4f5bbb76e24db64d6f71c2727c4a57847c1a02fc4e  research/src/safe_twin_research/scenarios/observable.py`
  - `1b729011bc9948fd08d9aeee5fcc6d9d3ec43d6e95effc3117fd37899d7fffaa  research/src/safe_twin_research/scenarios/rng.py`
  - `2da136c122cc30629d31802820253fcd362ff2fd84eeee9763ddc581e2a9d52d  research/src/safe_twin_research/scenarios/serialization.py`
  - `f427d5b71b158a561f00f48ea4ca52c3c209daf57a9a2b54fe47865d42a2e275  research/src/safe_twin_research/scenarios/topology.py`
  - `fa152b6e18910fedb2b95e0e9ad7b6875676c42d4324fbecc7f1d4786d5c8458  tests/research/test_phase_3b_generator.py`
  - `9ff3217e90b7accf4a3dbf2d4957479a9581bfbdc589ac68c211e3778491b8dd  tests/research/test_phase_3b_intake_and_pool.py`
  - `64bd7db91a845db0b8585146c2a06444809f465eb8f952ed8bc7dd385cc41e79  tests/research/test_phase_3b_r3_regressions.py`

---

## 7. Remaining Limitations

- Effective config remains `0.2.2`, `A001` unapplied, Mode B pending, benchmark hashes `null`, and execution disabled.
- `F09`, global `F10`, `F01` (3D/3E), and `F12` remain open at their respective gates. Phase 3C–3E and Phase 4 remain **BLOCKED**.
