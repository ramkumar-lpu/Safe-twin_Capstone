# SAFE-TWIN — Phase 3B-R2 Final Targeted Boundary Remediation Report

> **Status**: `PHASE_3B_R2_REMEDIATED_PENDING_INDEPENDENT_AUDIT`  
> **Date**: 2026-12-01  
> **Accepted Foundation Checkpoint**: `64460759b952a00ac271fddcec1f9de928ae38e6`  
> **Previous Audited 116-Path Fingerprint**: `684d8a91b10b5a8fe02b02e321ac698919c6a4a07417b4e07763268eb726ecea`  
> **Audit Reference**: [CODEX_PHASE_3B_R1_ACCEPTANCE_REPORT.md](./audits/CODEX_PHASE_3B_R1_ACCEPTANCE_REPORT.md) (preserved unmodified)

---

## 1. Exact Root Causes & Changed Source Locations

- **B01 (HIGH — Context Verification vs. Consumption Split)**:
  - *Root Cause*: `TrustedReleaseContext` previously stored mutable references (`_release_record`, `_profile`, `_effective_config`) and verified cached scalar copies while `generate_public` and `generate_pool` consumed nested object fields.
  - *Changed Locations*:
    - `research/src/safe_twin_research/scenarios/config.py`: Introduced `VerifiedReleaseSnapshot(NamedTuple)` (`L80-95`) containing only immutable `str`/`int` release facts; `TrustedReleaseContext` (`L142-167`) now stores only `_token` and `_snapshot`; `verify_checked_release_context()` (`L515-544`) verifies every field of `_snapshot` against authoritative release constants and runtime, returning the exact `VerifiedReleaseSnapshot` consumed by `generate_public()` (`generator.py:194-203`) and `generate_pool()` (`serialization.py:486-515`).
- **B02 (HIGH — Unchecked Typed-Model Serialization & Profile Gaps)**:
  - *Root Cause*: `serialize_scenario_record()` and `_validate_effective_config_before_dump()` relied on `type(...) is ...` and `tuple` checks before calling `model_dump()`, allowing same-class `model_construct()` objects with invalid scalars, oversized collections, or non-finite floats to reach `model_dump()`. External profile validation also missed `^env-[0-9a-f]{32}$` and `2*n - 2` graph-size edge bounds.
  - *Changed Locations*:
    - `research/src/safe_twin_research/scenarios/serialization.py`: Replaced `_validate_trusted_scenario_instance` with `_scenario_to_bounded_primitives()` (`L157-263`) and `_project_action_params()` (`L115-154`), projecting field-by-field with exact scalar/cardinality/finiteness checks **without calling `model_dump()`**; updated `serialize_scenario_record()` (`L364-376`) to encode and validate via `EngineScenario.model_validate_json` and `scenario_id` verification; updated `validate_v03_profile_conformance()` (`L299-361`) to enforce `_ENV_ID_V03_PATTERN` (`^env-[0-9a-f]{32}$`) and `len(dependencies) <= min(98, 2 * n - 2)`.
    - `research/src/safe_twin_research/scenarios/config.py`: Replaced `_validate_effective_config_before_dump` with `_project_and_validate_effective_config()` (`L248-347`), projecting `EffectiveConfig` field-by-field with bounded cardinalities/scalars **without calling `model_dump()`**.
- **B03 (MEDIUM — Pre-Normalization Bounds)**:
  - *Root Cause*: `canonical_encode_json()` called `normalize_json_value()` before bounding the primitive tree.
  - *Changed Locations*:
    - `research/src/safe_twin_research/scenarios/intake.py`: Exported `preflight_primitive_value()` (`L199-205`).
    - `research/src/safe_twin_research/scenarios/generator.py`: `canonical_encode_json()` (`L59-88`) calls `preflight_primitive_value(value)` (types, depth `<= 32`, visits `<= 100,000`, string `<= 1,024 B`, aggregate strings `<= 1 MiB`, cycles, finite floats) **before** `normalize_json_value()` and streaming UTF-8 byte-capped `iterencode()`.
    - `research/src/safe_twin_research/scenarios/__init__.py`: Exported `VerifiedReleaseSnapshot` and `preflight_primitive_value`.

---

## 2. Verified-State Architecture, Consumption Equivalence & Threat Model

- **Single Immutable Source of Truth**: `authorize_phase_3b_release(workspace_root)` loads `phase_3b_release_record.yaml`, `ground_truth.yaml`, `SAFE_TWIN_PHASE_3A_R1_GENERATOR_SPEC_v0.3.md`, and `uv.lock` via descriptor-relative `O_DIRECTORY | O_NOFOLLOW | O_NONBLOCK` traversal, verifies all hashes and runtime against authoritative constants, and produces a `VerifiedReleaseSnapshot(NamedTuple)`. `verify_checked_release_context()` returns that exact `VerifiedReleaseSnapshot`, and `generate_public()`, `generate_pool()`, and indexed `verify_external_scenario_record()` consume **only** the fields of that returned snapshot—eliminating any split between verified and consumed state.
- **Pre-Dump Rejection**: Neither `serialize_scenario_record()` nor `_project_and_validate_effective_config()` calls `model_dump()` on caller-supplied `BaseModel` objects. Every nested type, collection cardinality (`<= 500` resources, `<= 2000` edges, `<= 4` features, `<= 3` sim inputs), string length, exact int/bool, and finite float is validated field-by-field before canonical JSON encoding and Pydantic JSON validation.
- **Explicit Distinction (B02)**:
  1. *Source-contract validity*: `EngineScenario.model_validate_json()`.
  2. *Necessary profile-conformance constraints*: `validate_v03_profile_conformance()` (`n ∈ [5, 50]`, `res-0000..`, `env-[0-9a-f]{32}`, `<= min(98, 2*n-2)` edges, discrete `C`/`D`, action parameter allowlists, exact simulation inputs). Unindexed conformance does **not** prove deterministic reachability.
  3. *Exact indexed membership*: Requires replay from an intact `TrustedReleaseContext` (`expected_index is not None`).
- **Threat Model**: Protects against untrusted caller/request payloads, counterfeit release records, post-authorization context tampering, unchecked `model_construct` inputs, and out-of-profile external scenarios. Python-level controls are **not** a sandbox against arbitrary hostile code executing inside the same trusted Python process.

---

## 3. Adversarial Regression Results (B01–B03)

- **B01 (`test_b01_trusted_release_boundary_and_adversarial_bypasses`)**: Verified rejection (`ReleaseBindingError`) of counterfeit release records with matching hashes, changed checkpoint/path/seed/`candidate_count != 1000`, wrong profile/lock/config/runtime, unchecked `model_construct` release/config objects, `TrustedReleaseContext.__new__` with invalid token, and post-authorization `_snapshot` replacement across `generate_public()`, `generate_pool()`, and indexed `verify_external_scenario_record()`.
- **B02 (`test_b02_external_profile_validation_and_unchecked_rejection`)**: Instrumented `BaseModel.model_dump` to fail if called; verified `serialize_scenario_record()` and `verify_external_scenario_record()` reject same-class `EngineScenario.model_construct()`, unchecked nested `ObservableResource` (`nan`), unchecked `ScaleServiceParams.model_construct(target_replicas=5000)`, excessive cardinalities (`501` resources, `5` features, `2001` edges), oversized scalars (`resource_id` 200 chars), tampered `action_digest`, out-of-profile `environment_id` (`env-custom-1`), and small graph exceeding `2*n - 2` (`n=5, 9 edges`) **without ever calling `model_dump()`**.
- **B03 (`test_b03_hard_bounds_escaped_trees_unicode_and_limits`)**: Verified 6x escaped string expansion (`PoolBudgetError`), lone surrogates (`IntakeValidationError`), duplicate keys/NaN/bad UTF-8/depth/numeric token/int range/cycles/visit cap, non-overridable pool/manifest caps, and a **jointly maximum valid profile fixture** (`50` resources and `98` edges).

---

## 4. Updated T01–T11 Matrix & Preserved B04/B05 Evidence

- **T01**: All 1,000 JSONL records parsed, validated, and checked for `action_digest` & `scenario_id` (`PASS`).
- **T02**: Seed/word vectors, rejection (`m=2^63+1`, `m=2^64`), weight/shuffle, 4097 pre-hash exhaustion, `_SubInt`/`bool` rejection (`PASS`).
- **T03**: Extrema (`100.0/0.0`, `9990.0/11988.0`) + forced `STOPPED` service retaining offered demand (`750.0`) & replica count (`3`) (`PASS`).
- **T04**: Layered & hotspot degree-update parity, `n=50` max (`<= 98`), empty cyclic fallback, `n` bounds, structural fixtures (`PASS`).
- **T05**: Explicit forced parameter matrix covering **every allowed parameter choice for all 6 actions across all 3 target states** (`test_t05_forced_parameter_matrix_all_six_actions_and_all_three_states`) (`PASS`).
- **T06**: Independent canonical bytes (`0, 1, 999`), `-0.0 -> 0.0`, float spelling, digest/ID tampering, cross-process & `PYTHONHASHSEED` replay (`PASS`).
- **T07**: Exact 1,000-candidate pool, independent 9-key manifest, duplicate `scenario_id` & `environment_id` atomic failures, post-auth identity preservation (`PASS`).
- **T08**: AST zero-Oracle import check + `import-linter` 4/4 kept (`PASS`).
- **T09**: B01/B02/B03 regressions + jointly maximum `50`-resource / `98`-edge fixture (`PASS`).
- **T10**: Realized action counts without labels/quotas (`PASS`).
- **T11**: Public-only API & bytes verified; paired hidden perturbations & persisted artifacts deferred to 3D/3E (`DEFERRED`).
- **Preserved B04 & B05**: Closed and unmodified; dataset and manifest hashes match verbatim:
  - `candidate_count`: `1000`, `jsonl_bytes`: `9038665`
  - `public_dataset_sha256`: `3ac1cd9ffc6459566d5a73cf9aadcfa1f243c24037e448147bc4eb8a6d5875dc`
  - `manifest_bytes`: `541`, `manifest_sha256`: `ac99262c5fe3a5e8c9a7b3bec838eaa3d8533fbf18a712dd1a6411c2880d5751`
  - `scenario_id` (`0`, `1`, `999`): `8404857ccc2ced832f03315a3932c4889bd9af5c3aba6dd22a82d5387d75b437`, `b5fb8604ab009c93fd031cf481624d1c93ba9b14966893e6fb912e10859537d2`, `8ff11d6cc602f386c5c732bc14cfacf13afc04abc570d0c028042229f3048e91`.

---

## 5. Verification Results & Unverified Coverage (`task-1235`)

- `uv lock --check`: **`exit 0`** (`Resolved 41 packages in 5ms`)
- `uv run ruff format --check research/src/safe_twin_research/scenarios/ tests/research/`: **`exit 0`** (`12 files already formatted`)
- `uv run ruff check research/src/safe_twin_research/scenarios/ tests/research/`: **`exit 0`** (`All checks passed!`)
- `uv run mypy research/src/safe_twin_research/scenarios/ tests/research/`: **`exit 0`** (`Success: no issues found in 12 source files`)
- `PYTHONPATH=research/src uv run lint-imports`: **`exit 0`** (`Analyzed 59 files, 233 dependencies`, `Contracts: 4 kept, 0 broken`)
- `timeout 180s env PYTHONPATH=research/src uv run pytest -p no:cacheprovider tests/research/ -v`: **`exit 0`** (**`11 passed in 41.71s`**)
- **Branch Coverage**: Full-package `--cov-branch` was not run on `/mnt/e/` and remains **UNVERIFIED** pending independent native WSL verification by Codex.

---

## 6. Workspace Inventory & Source Fingerprints

Scoped `git diff --exit-code 64460759b952a00ac271fddcec1f9de928ae38e6 -- src/safe_twin/ pyproject.toml uv.lock .github/ research/config/ground_truth.yaml research/config/amendments/A001.yaml research/config/phase_3b_release_record.yaml tests/unit/ tests/isolation/ tests/property/ tests/integration/` exited **`0`**.

SHA-256 fingerprints:
- `caaa6e5413b87a165fcbd85a4eda488e5d84eb6b9d3dcfea19190498a679ca48  research/config/phase_3b_release_record.yaml`
- `3799966dec19bba2d1de3226c3902439c25c90c6fcb352c51aa384b793eadba0  research/src/safe_twin_research/scenarios/actions.py`
- `ffbb28abc29534e016e1f3cc1c84c270ea38bbf3dd8b0b6e6d64527e79be5774  research/src/safe_twin_research/scenarios/config.py`
- `9938cde21e8127e5c64822397094362538d70184c213b1369c4e34716a239ee6  research/src/safe_twin_research/scenarios/errors.py`
- `e5d07f142ac9d5d2b5ae7c2e6b1909f34ca6a10f2f6fe3146953138202d469e3  research/src/safe_twin_research/scenarios/generator.py`
- `1f594e8ec6ca1baa2c741c852ef09fc3c51b61e978c217fa1cda728867933eed  research/src/safe_twin_research/scenarios/__init__.py`
- `47aa7b6564d71979cd2b6057bb0b27d7cde2248e6c7343ce710889c857964c21  research/src/safe_twin_research/scenarios/intake.py`
- `76be8cf6192a9d07eaefaf4f5bbb76e24db64d6f71c2727c4a57847c1a02fc4e  research/src/safe_twin_research/scenarios/observable.py`
- `1b729011bc9948fd08d9aeee5fcc6d9d3ec43d6e95effc3117fd37899d7fffaa  research/src/safe_twin_research/scenarios/rng.py`
- `95d6015185d6ef0d0b75d5a749f09800db843e3b31346fc0f9315d13227e4c15  research/src/safe_twin_research/scenarios/serialization.py`
- `f427d5b71b158a561f00f48ea4ca52c3c209daf57a9a2b54fe47865d42a2e275  research/src/safe_twin_research/scenarios/topology.py`
- `fa152b6e18910fedb2b95e0e9ad7b6875676c42d4324fbecc7f1d4786d5c8458  tests/research/test_phase_3b_generator.py`
- `4667bf94a655a1558f4aaba49ce2ca88e33e005045cafa653c868c0c2d9c584e  tests/research/test_phase_3b_intake_and_pool.py`

---

## 7. Remaining Limitations

- Effective config remains `0.2.2`, `A001` unapplied, Mode B pending, benchmark hashes `null`, and execution disabled.
- `F09`, global `F10`, `F01` (3D/3E), and `F12` remain open at their respective gates.
- Phase 3C–3E and Phase 4 remain **BLOCKED** pending independent Codex verification and Project-Lead acceptance.
