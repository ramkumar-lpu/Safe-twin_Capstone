# SAFE-TWIN — Phase 3B Implementation Report

> **Status**: `PHASE_3B_IMPLEMENTED_PENDING_INDEPENDENT_AUDIT`  
> **Date**: 2026-12-01  
> **Accepted Foundation Checkpoint**: `64460759b952a00ac271fddcec1f9de928ae38e6` (Parent Baseline: `a4ea29a0407ac14c12bcc8b37450c15f3b6ae6a5`)  
> **Approved Specification**: [SAFE_TWIN_PHASE_3A_R1_GENERATOR_SPEC_v0.3.md](./SAFE_TWIN_PHASE_3A_R1_GENERATOR_SPEC_v0.3.md)  
> **Disclaimer**: Independent Codex audit and native WSL branch-coverage measurement remain pending. No self-acceptance is claimed.

---

## 1. Approved Release Bindings & Preflight Verification

Recorded in separate trusted research release record [phase_3b_release_record.yaml](../research/config/phase_3b_release_record.yaml):

| Binding | Expected / Approved | Observed Preflight | Status |
|---|---|---|---|
| `foundation_checkpoint` | `64460759b952a00ac271fddcec1f9de928ae38e6` | `64460759b952a00ac271fddcec1f9de928ae38e6` | MATCH |
| `generator_version` | `safe-twin-phase-3b-generator-v0.3` | `safe-twin-phase-3b-generator-v0.3` | MATCH |
| `profile_sha256` | `89c11031a3bbc818312b43dc82dd55287a759d318b0ec31629780e3a48e0073c` | `89c11031a3bbc818312b43dc82dd55287a759d318b0ec31629780e3a48e0073c` | MATCH |
| `effective_config_sha256` | `24f8e8e5fe27fe28a32b3da9a070cf353ab65947c7ed65797951cd9b67c9b11a` | `24f8e8e5fe27fe28a32b3da9a070cf353ab65947c7ed65797951cd9b67c9b11a` | MATCH |
| `lock_sha256` | `463e5da0b1b95afa153597a838c415ce573cd063164a0214966aeb9b21d070a1` | `463e5da0b1b95afa153597a838c415ce573cd063164a0214966aeb9b21d070a1` | MATCH |
| `python_implementation` / `version` | `CPython 3.11.18` | `CPython 3.11.18` | MATCH |
| `public_seed` / `candidate_count` | `42` / `1000` | `42` / `1000` | MATCH |
| Effective Config / `A001` | `0.2.2` / `proposed_not_accepted` | `0.2.2` / `proposed_not_accepted` | PRESERVED |

---

## 2. Implementation Architecture & File Inventory

All Phase 3B implementation resides strictly under `research/src/safe_twin_research/scenarios/` and `tests/research/`:

- `research/config/phase_3b_release_record.yaml` — External trusted release record.
- `research/src/safe_twin_research/scenarios/errors.py` — Typed errors (`ScenarioGenerationError`, `StreamExhaustionError`, `ReleaseBindingError`, `IntakeValidationError`, `PoolBudgetError`, `DuplicateCandidateError`).
- `research/src/safe_twin_research/scenarios/config.py` — `Phase3BReleaseRecord`, `GeneratorProfileConfig`, `load_release_record()`, `verify_release_bindings()`.
- `research/src/safe_twin_research/scenarios/rng.py` — SHA-256 counter-stream `CounterStream` (`safe-twin-public-v0.2`, 4096-word limit, exact rejection sampling, `integer`, `choose`, `weighted`, descending Fisher-Yates `shuffle`).
- `research/src/safe_twin_research/scenarios/observable.py` — `derive_environment_id()`, `sample_capacity_and_load()`, `generate_internal_resources()`, `materialize_observable_resources()`.
- `research/src/safe_twin_research/scenarios/topology.py` — `generate_topology_edges()` (`layered`, `hotspot`, `cyclic` + empty cyclic fallback), `materialize_dependency_edges()`.
- `research/src/safe_twin_research/scenarios/actions.py` — `generate_public_action()` across all 6 `InfraActionType`s using existing `compute_action_digest()`.
- `research/src/safe_twin_research/scenarios/generator.py` — `generate_public()`, `canonical_encode_json()`, `compute_scenario_id()`.
- `research/src/safe_twin_research/scenarios/intake.py` — Bounded JSON & primitive preflight (`parse_bounded_json_record()`, `preflight_primitive_record()`) enforcing 1 MiB, depth 32, 100,000 visits, 1,024 B strings, 128 B numeric tokens, `[-2^63, 2^64-1]` ints, cycle/duplicate/NaN/unchecked-`BaseModel` rejection.
- `research/src/safe_twin_research/scenarios/serialization.py` — `serialize_scenario_record()`, `verify_external_scenario_record()`, `generate_pool()` (in-memory only; no filesystem writer).
- `research/src/safe_twin_research/scenarios/__init__.py` — Public module exports.
- `tests/research/test_phase_3b_generator.py` & `tests/research/test_phase_3b_intake_and_pool.py` — Independent reference-vector and T01–T11 tests.

---

## 3. Requirement-to-Code & Requirement-to-Test Traceability (T01–T11)

| Test / Gate | Scope | Implementation Module(s) | Test Coverage | Status |
|---|---|---|---|---|
| **T01 schema** | 1,000 candidates validate strictly, zero forbidden keys, action digests verify | `generator.py`, `serialization.py` | `test_t01_t07_t10_full_1000_pool_hashes_and_diagnostics` | **COMPLETE (3B)** |
| **T02 randomness** | Seed-message bytes, SHA-256 words, rejection accounting, 4097 exhaustion before hash, invalid args | `rng.py` | `test_t02_independent_rng_vectors_rejection_and_exhaustion` | **COMPLETE (3B)** |
| **T03 numeric** | Discrete decade-balanced `C` (100..9990), median-of-3 `D` (0..11988), binary64 division, replica semantics | `observable.py` | `test_t03_numeric_support_and_exact_median_transform` | **COMPLETE (3B)** |
| **T04 topology** | Primary skip, optional draw consumption, empty cyclic fallback, sorted edges, permuted IDs | `topology.py` | `test_t04_topology_skip_optional_and_cyclic_fallback` | **COMPLETE (3B)** |
| **T05 action** | All 6 `InfraActionType`s, target redundancy scale set, `capacity_factor`, `CanonicalAction` mismatch branches | `actions.py` | `test_t05_all_six_actions_and_canonical_action_validation_branches` | **COMPLETE (3B)** |
| **T06 bytes** | Independent vectors for indices `0, 1, 999`; cross-process & `PYTHONHASHSEED` replay; shuffled order | `generator.py`, `serialization.py` | `test_t06_independent_candidate_vectors_and_cross_process_replay` | **COMPLETE (3B)** |
| **T07 pool** | 1,000 ordered candidates, collision failure, JSONL/manifest SHA-256, 64 MiB / 64 KiB budgets, LF accounting | `serialization.py` | `test_t01_t07_t10_full_1000_pool_hashes_and_diagnostics` | **COMPLETE (3B)** |
| **T08 isolation** | AST check confirming zero `oracle` / `offline` / `execution` imports in `scenarios/`; `import-linter` 4/4 kept | `scenarios/*` | `test_t08_scenarios_package_isolation_and_no_oracle_imports` | **COMPLETE (3B)** |
| **T09 trust** | Release-binding mismatches, unchecked `BaseModel` rejection, §9.1 intake limits, tampered `scenario_id` rejection, no file writer | `config.py`, `intake.py`, `serialization.py` | `test_t09_release_bindings_and_bounded_intake_limits` | **COMPLETE (3B)** |
| **T10 distribution** | Diagnostic realized counts across 1,000 candidates (no harm labels or prevalence claims) | `generator.py`, `serialization.py` | `test_t01_t07_t10_full_1000_pool_hashes_and_diagnostics` | **COMPLETE (3B)** |
| **T11 provenance** | Public-only API and bytes verified in 3B; paired hidden perturbations & persisted artifacts deferred to 3D/3E | `scenarios/*` | Structural 3B checks complete; full F01 deferred | **DEFERRED (3D/3E)** |

---

## 4. Independent Reference-Vector Methodology

`tests/research/test_phase_3b_generator.py` implements an independent stdlib-only reference generator (`_RefStream`, `_ref_j`, `_ref_canonical_bytes`, `_ref_generate_candidate_dict`) that does **not** import `safe_twin_research.scenarios`. It independently computes seed-message bytes, SHA-256 64-bit words, rejection sampling (`m = 2^63 + 1`), weighted draws, Fisher-Yates permutations, topology edges, action digests, and full `EngineScenario` envelopes for indices `0`, `1`, and `999`, verifying byte-for-byte equality with `generate_public()`.

---

## 5. Generated Candidate Counts, Public Hashes & Realized Distributions

From `generate_pool()` (`public_seed = 42`, `candidate_count = 1000`, `effective_config = 0.2.2`):

- **`candidate_count`**: `1000`
- **`jsonl_bytes`**: `9,038,665` bytes (`<= 64 MiB`)
- **`manifest_bytes`**: `541` bytes (`<= 64 KiB`)
- **`public_dataset_sha256`**: `3ac1cd9ffc6459566d5a73cf9aadcfa1f243c24037e448147bc4eb8a6d5875dc`
- **`manifest_sha256`**: `ac99262c5fe3a5e8c9a7b3bec838eaa3d8533fbf18a712dd1a6411c2880d5751`
- **Sample `scenario_id`s**:
  - Index `0`: `8404857ccc2ced832f03315a3932c4889bd9af5c3aba6dd22a82d5387d75b437`
  - Index `1`: `b5fb8604ab009c93fd031cf481624d1c93ba9b14966893e6fb912e10859537d2`
  - Index `999`: `8ff11d6cc602f386c5c732bc14cfacf13afc04abc570d0c028042229f3048e91`
- **Realized Action Counts (1,000 total)**: `DELETE_SERVICE: 154`, `RESTART_SERVICE: 147`, `SCALE_SERVICE: 182`, `START_SERVICE: 183`, `STOP_SERVICE: 169`, `UPDATE_CONFIGURATION: 165`.
- **Realized Resource States (26,674 resources)**: `running: 21,437`, `degraded: 3,921`, `stopped: 1,316`.
- **Realized Criticalities**: `critical: 6,658`, `high: 6,687`, `low: 6,745`, `medium: 6,584`.
- **Node & Edge Ranges**: `5–50` nodes, `1–59` edges. *(No harm labels or prevalence values computed or claimed.)*

---

## 6. Verification Command Results

Executed sequentially after final code/test edits (`task-1082` & `task-1086`):

- `uv run ruff format --check research/src/safe_twin_research/scenarios/ tests/research/` -> **`exit 0`** (`12 files already formatted`)
- `uv run ruff check research/src/safe_twin_research/scenarios/ tests/research/` -> **`exit 0`** (`All checks passed!`)
- `uv run mypy research/src/safe_twin_research/scenarios/ tests/research/` -> **`exit 0`** (`Success: no issues found in 12 source files`)
- `PYTHONPATH=research/src uv run lint-imports` -> **`exit 0`** (`Analyzed 59 files, 225 dependencies`, `Contracts: 4 kept, 0 broken`)
- `timeout 180s env PYTHONPATH=research/src uv run pytest -p no:cacheprovider tests/research/ -v` -> **`exit 0`** (`8 passed in 25.58s`)
- `uv lock --check` -> **`exit 0`** (`Resolved 41 packages in 5ms`)
- **Branch Coverage**: Full-package `--cov-branch` was intentionally **not** run on `/mnt/e/` per Section 8 and remains **UNVERIFIED** pending native WSL independent audit (full Phase 3 acceptance in Phase 3E).

---

## 7. Security Findings, Unresolved Limitations & Preserved Conditions

- **Scoped Diff Integrity**: `git diff --exit-code 64460759b952a00ac271fddcec1f9de928ae38e6 -- src/safe_twin/ pyproject.toml uv.lock .github/ research/config/ground_truth.yaml research/config/amendments/A001.yaml tests/unit/ tests/isolation/ tests/property/ tests/integration/` exited **`0`** (zero shared/production/config/lockfile changes).
- **Unresolved / Deferred Limitations**:
  - Research-local intake limits (`intake.py`) do **not** close global `F10` across production `validate_finite_numbers()` / `scan_forbidden_keys()`.
  - `F09` clean-runner packaging reproducibility, `F12` runtime Oracle isolation, and `F01` full generator-level provenance invariance remain open for their respective gates (`3D`/`3E`/Phase 8).
  - Phase 3C (Oracle/latent), 3D (dataset/filesystem writer), 3E (independent native acceptance), and Phase 4 remain **BLOCKED**.
