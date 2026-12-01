# SAFE-TWIN — Phase 3B-R1 Targeted Security & Compliance Remediation Report

> **Status**: `PHASE_3B_R1_REMEDIATED_PENDING_INDEPENDENT_AUDIT`  
> **Date**: 2026-12-01  
> **Accepted Foundation Checkpoint**: `64460759b952a00ac271fddcec1f9de928ae38e6`  
> **Previous Audited 114-Path Fingerprint**: `a7beff9528b32a36e1b34ffb55d6ff92667c0bf0a99a22a4bff8767cbe86f859`  
> **Audit Reference**: [CODEX_PHASE_3B_ACCEPTANCE_REPORT.md](./audits/CODEX_PHASE_3B_ACCEPTANCE_REPORT.md) (preserved unmodified)

---

## 1. B01–B05 Root Causes

- **B01 (HIGH — Release Verification Bypass)**: `generate_public()` and `verify_external_scenario_record(..., expected_index=...)` did not enforce trusted release verification; `verify_release_bindings()` only compared caller-supplied values against each other (allowing counterfeit release records with matching hashes, changed checkpoints/paths, or `< 1000` candidate counts), and `EffectiveConfig.model_dump()` ran before nested type checks.
- **B02 (HIGH — External Profile & Serialization Boundaries)**: `serialize_scenario_record()` accepted unchecked `model_construct` nested models before dumping and allocated before byte checks; `verify_external_scenario_record()` accepted any source-valid `EngineScenario` with self-consistent digests without enforcing complete v0.3 profile support (`n ∈ [5, 50]`, `res-0000..`, discrete `C`/`D` grid, non-`UNKNOWN` states, action parameter allowlists, and exact `public_simulation_inputs`).
- **B03 (MEDIUM — Hard Bounds & Typed Failures)**: `generate_pool()` allowed `max_pool_bytes`/`max_manifest_bytes` overrides above `64 MiB`/`64 KiB`; `canonical_encode_json()` allocated the full encoded buffer before checking byte limits (allowing escaped string expansion); lone Unicode surrogates raised raw `UnicodeEncodeError`.
- **B04 (MEDIUM — Manifest Reproducibility Discrepancy)**: The previous report and `task-1102` both produced the exact 9-key canonical manifest (`541` bytes, `ac99262c5fe3a5e8c9a7b3bec838eaa3d8533fbf18a712dd1a6411c2880d5751`), while Codex's standalone reference produced `230accc133fa5b5fd79f96d70d6954b45df78c75e023c1fcfd81623a2e412dcc`. Exact verbatim bytes are captured in §7 for direct byte-level comparison.
- **B05 (LOW — Exact Helper Validation)**: `rng.py` `_require_exact_int()` accepted `int` subclasses; `topology.py` `generate_topology_edges()` only checked `n < 2` without enforcing the `n <= 50` upper bound before allocating `in_degree`.

---

## 2. Exact Changed Files & Line References

- `research/src/safe_twin_research/scenarios/config.py`: Trusted release authority constants (`L59-74`), unforgeable `TrustedReleaseContext` (`L121-174`), descriptor-relative `_read_contained_raw_bytes` (`L177-255`), `_validate_effective_config_before_dump` (`L258-281`), `verify_release_bindings` against trusted authority (`L292-406`), `authorize_phase_3b_release` (`L409-444`), `verify_checked_release_context` (`L447-468`).
- `research/src/safe_twin_research/scenarios/generator.py`: Streaming bounded `canonical_encode_json(..., max_bytes=...)` (`L51-81`), internal `_generate_public_internal` (`L108-183`), context-enforcing `generate_public(release_context, index)` (`L186-195`).
- `research/src/safe_twin_research/scenarios/serialization.py`: `_validate_trusted_scenario_instance` pre-dump check (`L96-119`), `validate_v03_profile_conformance` (`L157-254`), bounded `serialize_scenario_record` (`L257-269`), hardened `verify_external_scenario_record` (`L272-312`), non-overridable `generate_pool` (`L372-398`).
- `research/src/safe_twin_research/scenarios/intake.py`: Lone-surrogate `UnicodeEncodeError` -> `IntakeValidationError` (`L55-58`).
- `research/src/safe_twin_research/scenarios/rng.py`: Exact `type(value) is not int` check (`L29-32`).
- `research/src/safe_twin_research/scenarios/topology.py`: `MIN_TOPOLOGY_NODES=2`, `MAX_TOPOLOGY_NODES=50` pre-allocation check (`L24-54`), separate `build_structural_topology_fixture` (`L27-39`).
- `research/src/safe_twin_research/scenarios/__init__.py`: Updated public exports (`L1-130`).
- `tests/research/test_phase_3b_generator.py` & `tests/research/test_phase_3b_intake_and_pool.py`: Complete T01–T11 & B01–B05 regression suite.

---

## 3. Trust-Boundary Architecture & Threat Model

- **Trusted Boundary**: `authorize_phase_3b_release(workspace_root)` reads `phase_3b_release_record.yaml`, `ground_truth.yaml`, `SAFE_TWIN_PHASE_3A_R1_GENERATOR_SPEC_v0.3.md`, and `uv.lock` via descriptor-relative `O_DIRECTORY | O_NOFOLLOW | O_NONBLOCK` traversal, verifies runtime (`CPython 3.11.18`), `EffectiveConfig` (`0.2.2`, `is_production_eligible=False`, `random_seed=42`), and all three SHA-256 digests against authoritative release constants, and issues a capability-token-protected `TrustedReleaseContext`.
- **Threat Model Scope**: Protects against untrusted caller/request payloads, counterfeit release records with self-consistent hashes, unchecked `model_construct` instances, out-of-profile external scenarios, and oversized/malformed JSON/primitive inputs. Does **not** claim protection against arbitrary malicious code executing inside the same trusted Python process.

---

## 4. Before / After Security Behavior

- **Before**: `generate_public(profile, cfg, idx)` and `generate_pool(...)` accepted caller-supplied hashes and `< 1000` candidate counts; `verify_external_scenario_record` accepted out-of-profile scenarios if digests matched; `serialize_scenario_record` dumped before bounding bytes; `max_pool_bytes` could be raised.
- **After**: All public generation and indexed verification require `TrustedReleaseContext` (`1000` candidates, seed `42`, exact checkpoint/profile/lock/config digests); external intake rejects unchecked `BaseModel`s before `model_dump`, bounds canonical encoding before Pydantic allocation, and enforces full v0.3 profile support; hard caps cannot be raised.

---

## 5. Finding-to-Regression-Test Traceability

| Finding | Regression Test(s) |
|---|---|
| **B01** | `test_b01_trusted_release_boundary_and_adversarial_bypasses` (counterfeit record, changed checkpoint/path/seed/count, wrong profile/lock/config/runtime, unchecked models, context & indexed bypasses) |
| **B02** | `test_b02_external_profile_validation_and_unchecked_rejection` (pre-dump unchecked rejection, self-consistent out-of-profile rejection, action-digest tampering) |
| **B03** | `test_b03_hard_bounds_escaped_trees_unicode_and_limits` (6x escaped expansion, lone surrogates, non-overridable caps, depth/visit/cycle/UTF-8 limits, `n=50` max legitimate record) |
| **B04** | `test_t01_t07_t10_b04_full_pool_independent_manifest_and_collisions` (9-key independent manifest construction & exact byte/SHA-256 assertion) |
| **B05** | `test_t02_independent_rng_vectors_exact_ints_and_exhaustion` (`_SubInt` & `bool` rejection); `test_t04_topology_hotspot_max_graph_and_structural_fixtures` (`n=1, 51, _SubInt`, structural fixtures) |

---

## 6. T01–T11 Updated Acceptance Matrix

| Gate | Evidence in Phase 3B-R1 | Status |
|---|---|---|
| **T01** | All 1,000 JSONL records independently parsed, validated via `EngineScenario.model_validate_json`, and verified for `action_digest` & `scenario_id` | **PASS (3B)** |
| **T02** | Seed-message bytes, SHA-256 words, rejection (`m=2^63+1`, `m=2^64`), weighted/shuffle, 4097 exhaustion pre-hash, `bool`/`_SubInt` rejection | **PASS (3B)** |
| **T03** | Discrete `C`/`D` vectors, forced extrema (`100.0/0.0`, `9990.0/11988.0`), stopped-service demand, `r in 0..4` | **PASS (3B)** |
| **T04** | Layered & hotspot degree-update draw parity, `n=50` max (`<= 98` edges), empty cyclic fallback, `n` bounds, separate structural fixtures | **PASS (3B)** |
| **T05** | All 6 `InfraActionType`s, `SCALE_SERVICE` deduplication across `r=0,1` and all 3 states, mismatch & empty-resource rejections | **PASS (3B)** |
| **T06** | Independent canonical bytes (indices `0, 1, 999`), `-0.0 -> 0.0`, float spelling, digest/ID tampering, cross-process & `PYTHONHASHSEED` replay | **PASS (3B)** |
| **T07** | Mandatory 1,000-candidate pool, independent manifest bytes/hash, duplicate `scenario_id` & `environment_id` atomic failures, lower-cap atomic failures | **PASS (3B)** |
| **T08** | AST zero-Oracle import check + `import-linter` 4/4 kept + zero file writer in `scenarios.__all__` | **PASS (3B)** |
| **T09** | Counterfeit approval, unchecked `BaseModel`, `n=50` max record, wrong runtime/config, §9.1 limits, lone surrogates | **PASS (3B)** |
| **T10** | Realized action/state counts checked across 1,000 candidates without labels or forced quotas | **PASS (3B)** |
| **T11** | Public-only API & bytes verified; paired hidden perturbations & persisted artifacts deferred to 3D/3E | **DEFERRED (3D/3E)** |

---

## 7. Actual Manifest Bytes & Discrepancy Explanation (B04)

Captured verbatim from `generate_pool(authorize_phase_3b_release(repo_root))` (`task-1102`):

```text
{"candidate_count":1000,"effective_config_sha256":"24f8e8e5fe27fe28a32b3da9a070cf353ab65947c7ed65797951cd9b67c9b11a","foundation_checkpoint":"64460759b952a00ac271fddcec1f9de928ae38e6","generator_version":"safe-twin-phase-3b-generator-v0.3","lock_sha256":"463e5da0b1b95afa153597a838c415ce573cd063164a0214966aeb9b21d070a1","profile_sha256":"89c11031a3bbc818312b43dc82dd55287a759d318b0ec31629780e3a48e0073c","public_dataset_sha256":"3ac1cd9ffc6459566d5a73cf9aadcfa1f243c24037e448147bc4eb8a6d5875dc","public_seed":42,"python_version":"3.11.18"}\n
```

- **Length**: `541` bytes (exact UTF-8 JSON with sorted keys, `(",", ":")` separators, single trailing LF).
- **SHA-256 (with LF)**: `ac99262c5fe3a5e8c9a7b3bec838eaa3d8533fbf18a712dd1a6411c2880d5751`.
- **SHA-256 (without LF)**: `cd2d648138d8e4770ede7aded666634380f081db8e35e8ac7fdff24b090be8a8`.
- **Dataset Bytes & SHA-256**: `9,038,665` bytes, `3ac1cd9ffc6459566d5a73cf9aadcfa1f243c24037e448147bc4eb8a6d5875dc` (exact match with Codex independent reference).
- **Explanation**: Every key, value, type, and trailing LF in the implementation's `manifest_bytes` matches v0.3 §7.2 and the approved release bindings (`public_dataset_sha256` also matches Codex's reference). The previous report accurately recorded `ac99262c5fe3a5e8c9a7b3bec838eaa3d8533fbf18a712dd1a6411c2880d5751`; the cause of Codex's differing `230accc...` hash is outside the local workspace and can now be compared directly against the verbatim 541-byte manifest above.

---

## 8. Independent Reference-Vector Results

- `scenario_id` index `0`: `8404857ccc2ced832f03315a3932c4889bd9af5c3aba6dd22a82d5387d75b437`
- `scenario_id` index `1`: `b5fb8604ab009c93fd031cf481624d1c93ba9b14966893e6fb912e10859537d2`
- `scenario_id` index `999`: `8ff11d6cc602f386c5c732bc14cfacf13afc04abc570d0c028042229f3048e91`
- Complete 1,000-record JSONL: `9,038,665` bytes, `3ac1cd9ffc6459566d5a73cf9aadcfa1f243c24037e448147bc4eb8a6d5875dc`

---

## 9. Actual Test Commands, Exit Codes & Durations (`task-1170`)

- `uv lock --check` -> **`exit 0`** (`Resolved 41 packages in 6ms`)
- `uv run ruff format --check research/src/safe_twin_research/scenarios/ tests/research/` -> **`exit 0`** (`12 files already formatted`)
- `uv run ruff check research/src/safe_twin_research/scenarios/ tests/research/` -> **`exit 0`** (`All checks passed!`)
- `uv run mypy research/src/safe_twin_research/scenarios/ tests/research/` -> **`exit 0`** (`Success: no issues found in 12 source files`)
- `PYTHONPATH=research/src uv run lint-imports` -> **`exit 0`** (`Analyzed 59 files, 229 dependencies`, `Contracts: 4 kept, 0 broken`)
- `timeout 180s env PYTHONPATH=research/src uv run pytest -p no:cacheprovider tests/research/ -v` -> **`exit 0`** (**`10 passed in 36.64s`**)

---

## 10. Measured & Unverified Coverage

- Full-package `--cov-branch` was intentionally **not** run on `/mnt/e/` per Section 10 and remains **UNVERIFIED** pending independent native WSL verification by Codex (including >=80% aggregate branch coverage per package and >=90% per-module targets on `scenarios/*` and `actions.py`).

---

## 11. Scoped Git Inventory & Source Fingerprints

`git diff --exit-code 64460759b952a00ac271fddcec1f9de928ae38e6 -- src/safe_twin/ pyproject.toml uv.lock .github/ research/config/ground_truth.yaml research/config/amendments/A001.yaml tests/unit/ tests/isolation/ tests/property/ tests/integration/` exited **`0`** (zero changes).

SHA-256 fingerprints of Phase 3B-R1 artifacts:
- `caaa6e5413b87a165fcbd85a4eda488e5d84eb6b9d3dcfea19190498a679ca48  research/config/phase_3b_release_record.yaml`
- `3799966dec19bba2d1de3226c3902439c25c90c6fcb352c51aa384b793eadba0  research/src/safe_twin_research/scenarios/actions.py`
- `eb483e69b72fc416a6089b239d100a256705fba6acef7f09e6152836c80bfe71  research/src/safe_twin_research/scenarios/config.py`
- `9938cde21e8127e5c64822397094362538d70184c213b1369c4e34716a239ee6  research/src/safe_twin_research/scenarios/errors.py`
- `578e6bc06c21b2a073a21644c31fb9eb2647dee7f6b0b34545e5fb1367144a6a  research/src/safe_twin_research/scenarios/generator.py`
- `794479623e83d57f427ea20054d4ae818de412be421eb1911c0a0a0d6bcb09b7  research/src/safe_twin_research/scenarios/__init__.py`
- `a1ae175e91ec5e85153985ca709a913846d27854aaa40fdf75e3ba610f4e1d07  research/src/safe_twin_research/scenarios/intake.py`
- `76be8cf6192a9d07eaefaf4f5bbb76e24db64d6f71c2727c4a57847c1a02fc4e  research/src/safe_twin_research/scenarios/observable.py`
- `1b729011bc9948fd08d9aeee5fcc6d9d3ec43d6e95effc3117fd37899d7fffaa  research/src/safe_twin_research/scenarios/rng.py`
- `374f0f9539e0a0b3325bd887d6952173af2e0a36c3ecbab6b63a1a03ceacaacf  research/src/safe_twin_research/scenarios/serialization.py`
- `f427d5b71b158a561f00f48ea4ca52c3c209daf57a9a2b54fe47865d42a2e275  research/src/safe_twin_research/scenarios/topology.py`
- `0fadcb784488b0efd7efa4ab56e5c26f764cf19300500d4cd4589ffa624ca842  tests/research/test_phase_3b_generator.py`
- `bfacb4658202ef98f56041678635914350a82447cb46e47a380c34265ddb7cc3  tests/research/test_phase_3b_intake_and_pool.py`

---

## 12. Remaining Limitations & Deferred Conditions

- Effective config remains `0.2.2`, `A001` unapplied, Mode B pending, benchmark hashes `null`, and execution disabled.
- Research-local intake limits do not close global `F10`. `F09`, `F01`, and `F12` remain open at their respective gates (`3D`/`3E`/Phase 8).
- Phase 3C–3E and Phase 4 remain **BLOCKED** pending independent Codex re-audit of Phase 3B-R1.
