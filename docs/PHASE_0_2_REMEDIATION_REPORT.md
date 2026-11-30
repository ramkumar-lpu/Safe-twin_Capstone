# SAFE-TWIN — Phase 0–2 Remediation and Security Hardening Report

> **Status**: Remediation Complete — **Pending Independent Codex Re-Audit**  
> **Date**: 2026-11-30  
> **Audit Baseline**: [CODEX_AUDIT_REPORT.md](./audits/CODEX_AUDIT_REPORT.md) (preserved unmodified)  
> **Disclaimer**: All verification results below are self-reported local runs and remain subject to independent Codex re-audit. Structural schema validation does not prove semantic absence of information leakage or process-level production security.

---

## 1. Executive Summary

Following the independent Codex audit (`Phase 0: PASS WITH CONDITIONS`, `Phase 1: FAIL`, `Phase 2: FAIL`, `Phase 3: NO-GO`), all four HIGH-severity blockers (`F01`–`F04`), six MEDIUM findings (`F05`–`F10`), and LOW documentation drift (`F11`) were remediated without beginning Phase 3, modifying `CODEX_AUDIT_REPORT.md`, or adding unapproved dependencies.

---

## 2. Baseline Verification Results

Before remediation edits, the pre-remediation baseline was executed (`exit 0`):
- `uv lock --check` (`41 packages`), `ruff format --check .` (`74 files`), `ruff check .`, `mypy` (`33 source files`), `PYTHONPATH=research/src lint-imports` (`4 kept, 0 broken`), and `pytest --cov-branch` (`89 passed in 79.44s`; Production branch `80.60%`, Research branch `80.95%`, Combined `80.68%`).

---

## 3. Complete Audit Finding Inventory

- **F01 (HIGH)**: Public schema accepts research-derived data through generic fields.
- **F02 (HIGH)**: YAML resource bounds and key handling are incomplete.
- **F03 (HIGH)**: Amendment acceptance and effective-version provenance are not bound.
- **F04 (HIGH)**: Checked-in CI omits the research path for pytest.
- **F05 (MEDIUM)**: Unchecked Pydantic APIs bypass normal guarantees.
- **F06 (MEDIUM)**: Hashes and wire representations have incomplete binding tests.
- **F07 (MEDIUM)**: Cross-contract identities and budget constraints lack a binding layer.
- **F08 (MEDIUM)**: Completion, failure, decision, and execution semantics need tighter modeling.
- **F09 (MEDIUM)**: Packaging test covers exclusion and a minimal installed import.
- **F10 (MEDIUM)**: Unbounded graph input and nested scanning create prospective scale limits.
- **F11 (LOW)**: Documentation and checkpoint claims need reconciliation.
- **F12 (INFORMATIONAL)**: Scope of verified isolation controls (process/network/DB isolation deferred).

---

## 4. Finding-by-Finding Remediation Matrix

| ID | Severity | Status | Primary Target(s) |
|---|---|---|---|
| **F01** | HIGH | `RESOLVED_PENDING_INDEPENDENT_VERIFICATION` | `_common.py`, `environment.py`, `scenarios.py`, `projection.py` |
| **F02** | HIGH | `RESOLVED_PENDING_INDEPENDENT_VERIFICATION` | `core/configuration/loader.py` |
| **F03** | HIGH | `RESOLVED_PENDING_INDEPENDENT_VERIFICATION` | `amendment_resolver.py`, `schemas.py` |
| **F04** | HIGH | `RESOLVED_PENDING_INDEPENDENT_VERIFICATION` | `.github/workflows/ci.yml` |
| **F05** | MEDIUM | `RESOLVED_PENDING_INDEPENDENT_VERIFICATION` | `_common.py`, `configuration.py` |
| **F06** | MEDIUM | `RESOLVED_PENDING_INDEPENDENT_VERIFICATION` | `actions.py`, `configuration.py`, `test_reproducibility_hashing.py` |
| **F07** | MEDIUM | `RESOLVED_PENDING_INDEPENDENT_VERIFICATION` | `environment.py`, `scenarios.py`, `requests.py`, `traces.py` |
| **F08** | MEDIUM | `RESOLVED_PENDING_INDEPENDENT_VERIFICATION` | `simulation.py`, `uncertainty.py`, `decisions.py`, `traces.py` |
| **F09** | MEDIUM | `RESOLVED_PENDING_INDEPENDENT_VERIFICATION` | `research/pyproject.toml`, `test_packaging_isolation.py` |
| **F10** | MEDIUM | `RESOLVED_PENDING_INDEPENDENT_VERIFICATION` | `_common.py`, `environment.py`, `scenarios.py` |
| **F11** | LOW | `RESOLVED_PENDING_INDEPENDENT_VERIFICATION` | `ground_truth.yaml`, `PROGRESS.md`, `PHASE_0_2_REMEDIATION_REPORT.md` |
| **F12** | INFO | `DEFERRED_WITH_JUSTIFICATION` | Process/network/DB runtime isolation deferred to Phases 3, 10, 15 |

---

## 5. Root Cause of Each Issue

- **F01**: Generic `AttributeEntry(key: str, value: ...)` allowed arbitrary keys/values in `ObservableResource` and `EngineScenario`, and `project_to_engine_scenario()` forwarded nested objects.
- **F02**: `loader.py` relied on `stat()` + `read_text()`, performed post-parse depth checking without node/alias limits, and coerced non-string YAML keys via `str(k)` after duplicate detection.
- **F03**: `resolve_amendments()` accepted YAML `status="accepted"` and bare `satisfied_gates` strings without digest-bound `ApprovalEvidence`, overwrote `effective_version` and `active_amendment_ids`, and allowed implicit multi-amendment composition.
- **F04**: `.github/workflows/ci.yml` omitted `PYTHONPATH=research/src` and `--cov=safe_twin_research --cov-branch` on the `pytest` step.
- **F05–F10**: Missing `revalidate_instances="always"`, missing `schema_version`/signed-zero normalization in `compute_action_digest`, missing `EffectiveConfig` hash verification, missing cross-contract graph/request/trace bindings, missing `AUTHORIZE` evidence/completed-stage checks, missing `safe-twin` dependency in `research/pyproject.toml`, and unbounded collections.

---

## 6. Files Modified

- Production Contracts & Core: `src/safe_twin/contracts/{__init__.py, _common.py, actions.py, configuration.py, decisions.py, environment.py, evidence.py, requests.py, scenarios.py, simulation.py, traces.py, uncertainty.py}`, `src/safe_twin/core/configuration/loader.py`.
- Research: `research/pyproject.toml`, `research/config/ground_truth.yaml`, `research/src/safe_twin_research/configuration/{__init__.py, amendment_resolver.py, schemas.py}`, `research/src/safe_twin_research/contracts/{__init__.py, oracle_scenario.py, projection.py}`.
- CI, Tests & Docs: `.github/workflows/ci.yml`, `tests/integration/test_repo_invariants.py`, `tests/isolation/{test_packaging_isolation.py, test_schema_isolation.py}`, `tests/property/test_reproducibility_hashing.py`, `tests/unit/{test_amendment_resolver.py, test_configuration_validation.py, test_core_contracts.py}`, `docs/PROGRESS.md`, `docs/PHASE_0_2_REMEDIATION_REPORT.md`.

---

## 7. Technical Correction Details

1. **F01**: Replaced `AttributeEntry` in public contracts with `PublicResourceFeature` (`PublicResourceFeatureKey` enum + per-key value validation) and `PublicSimulationInput` (`PublicSimulationInputKey` enum + per-key validation). Rebuilt `EngineScenario` field-by-field from primitives in `project_to_engine_scenario()`. Added `SAFE_IDENTIFIER_PATTERN` on IDs and `evidence_refs`.
2. **F02**: Added `_preflight_stream_events()` using `yaml.parse()` before graph construction to ban aliases/anchors (`AliasEvent`/non-None `anchor`), enforce `DEFAULT_MAX_DEPTH=32`, and enforce `DEFAULT_MAX_NODES=4096`. Rejected non-string YAML keys before duplicate checking. Replaced `stat()` + `read_text()` with `os.open(..., O_RDONLY | O_NOFOLLOW)` + bounded `handle.read(max_bytes + 1)` and strict UTF-8 decoding.
3. **F03**: Added `ApprovalEvidence` bound to `amendment_digest`, `base_version`, `base_config_digest`, and `satisfied_gate`. Rejected ambiguous multi-amendment composition by default (`allow_multi_amendment=False`), preserved historical `active_amendment_ids`, and recorded `base_config_digest` + `effective_config_digest` in `AmendmentResolutionAudit`.
4. **F04 & F09**: Updated `.github/workflows/ci.yml` to run `PYTHONPATH=research/src uv run pytest --cov=safe_twin --cov=safe_twin_research --cov-branch --cov-report=term-missing -v`. Added `"safe-twin>=0.1.0a0"` to `research/pyproject.toml`. Updated `test_packaging_isolation.py` with positive wheel manifest checks, clean-venv functional imports, and `safe-twin-research` metadata verification.
5. **F05–F10**: Enabled `revalidate_instances="always"` in `StrictContractModel`; added `schema_version` + `normalize_json_value` to `compute_action_digest`; verified `hashes.core_config_sha256` inside `EffectiveConfig`; enforced unique `resource_id`, valid `PublicDependencyEdge` endpoints, action-environment/target binding, `DecisionRequest` budget/category bounds, `SimulationResult` `COMPLETED`-without-failure, `UncertaintyEstimate` `ESTIMATION_FAILED`-requires-failure, `SafetyDecision` `AUTHORIZE`-requires-`evidence_refs`, `allows_automatic_execution: Literal[False]`, `EngineTrace` `AUTHORIZE`-requires-`COMPLETED` stage, and collection bounds (`MAX_RESOURCES_PER_ENV=500`, `MAX_DEPENDENCIES_PER_ENV=2000`, `MAX_SCAN_DEPTH=32`).

---

## 8. Before-and-After Behavior

- **Public Feature Channel**: Before: arbitrary `key: str` accepted -> After: only allowlisted `PublicResourceFeatureKey` / `PublicSimulationInputKey` enums with validated values accepted.
- **YAML Loader**: Before: `stat()` + `read_text()`, post-parse depth only, aliases allowed, `str(k)` conflation -> After: bounded `os.open` + `read(max_bytes+1)`, pre-parse streaming alias/depth/node limits, non-string keys rejected.
- **Amendment Resolver**: Before: YAML `status="accepted"` + bare gate string applied -> After: requires digest-bound `ApprovalEvidence`, rejects ambiguous multi-amendment composition, preserves `active_amendment_ids`.
- **CI**: Before: `uv run pytest --cov=safe_twin` (missing `PYTHONPATH=research/src` & `--cov-branch`) -> After: matches local two-package branch-coverage command.

---

## 9. Regression Tests Added

Added tests across `tests/unit/test_core_contracts.py`, `tests/unit/test_configuration_validation.py`, `tests/unit/test_amendment_resolver.py`, `tests/isolation/test_schema_isolation.py`, `tests/isolation/test_packaging_isolation.py`, and `tests/property/test_reproducibility_hashing.py` (total suite increased from `89` to **`95` tests**).

---

## 10. Security Boundary Validation

- `EngineScenario` and `EngineTrace` reject restricted fields at any depth (`MAX_SCAN_DEPTH=32`) and enforce typed vocabularies.
- `project_to_engine_scenario()` invariance test proves identical `EngineScenario` JSON output when hidden `c_true`, `harm_label`, `latent_state`, `cohort`, `sampling_stratum`, and `rho` change.
- AST boundary test confirms zero `safe_twin_research` imports or prohibited fields in `src/safe_twin/contracts/`.
- `allows_automatic_execution` is `Literal[False] = False` and `is_executable_token` is `Literal[False] = False`.

---

## 11. Research Integrity Verification

Preserved unchanged: `effective_version: "0.2.2"`, `proposed_version: "0.2.3-proposed"`, `A001` (`proposed_not_accepted`, unapplied), `design_frozen_pending_validation`, `pending_prompt_2_mode_b`, `is_production_eligible: False`, and `test_set_sha256` / `final_config_sha256` unavailable (`None` / `NotImplementedError`).

---

## 12. Configuration Provenance Verification

`AmendmentResolutionAudit` now records `base_version`, `base_config_digest`, `effective_version`, `effective_config_digest`, `applied_amendment_ids`, `unapplied_amendment_ids`, and `reasons`. `EffectiveConfig` verifies `hashes.core_config_sha256` against canonical UTF-8 JSON bytes on validation.

---

## 13. Packaging Verification

`test_production_build_excludes_research_and_installs_cleanly` and `test_research_package_builds_and_declares_engine_dependency` passed: production wheel & sdist exclude `safe_twin_research`, functional imports (`EffectiveConfig`, `EngineScenario`, `parse_yaml_safely`) succeed in isolated `clean_venv`, `safe_twin_research` raises `ModuleNotFoundError`, and `safe-twin-research` wheel declares `Requires-Dist: safe-twin>=0.1.0a0`.

---

## 14. CI Reproducibility Assessment

`.github/workflows/ci.yml` now matches the local `uv sync --frozen --group dev`, `ruff`, `mypy`, `PYTHONPATH=research/src lint-imports`, `PYTHONPATH=research/src pytest --cov=safe_twin --cov=safe_twin_research --cov-branch`, and wheel/sdist isolation checks. **Limitation**: Remote GitHub Actions has not been executed because pushing is prohibited without explicit approval.

---

## 15. Statement and Branch Coverage

| Scope | Statements Covered | Statement % | Branches Covered | Branch % |
|---|---|---|---|---|
| **Production (`src/safe_twin/`)** | `813 / 844` | `96.33%` | `169 / 200` | `84.50%` |
| **Research (`research/src/safe_twin_research/`)** | `281 / 294` | `95.58%` | `47 / 58` | `81.03%` |
| **Combined** | `1094 / 1138` | `96.13%` | `216 / 258` | `83.72%` |

*Coverage Limitation*: Measures executed statements/branches in unit, isolation, integration, and property tests only; does not establish runtime production security or scientific validity.

---

## 16. Actual Verification Outputs and Exit Codes

All commands executed sequentially after final code edits on `Python 3.11.18`:
1. `uv lock --check` -> `exit 0` (`Resolved 41 packages in 3ms`)
2. `uv run ruff format --check .` -> `exit 0` (`74 files already formatted`)
3. `uv run ruff check .` -> `exit 0` (`All checks passed!`)
4. `uv run mypy` -> `exit 0` (`Success: no issues found in 33 source files`)
5. `PYTHONPATH=research/src uv run lint-imports` -> `exit 0` (`Analyzed 45 files, 148 dependencies.` / `Contracts: 4 kept, 0 broken.`)
6. `PYTHONPATH=research/src uv run pytest --cov=safe_twin --cov=safe_twin_research --cov-branch --cov-report=term-missing -v` -> `exit 0` (**`95 passed in 51.17s`**, 0 failed, 0 skipped)
7. `git status --short` -> `exit 0` (untracked local workspace; no commits/pushes)

---

## 17. Remaining Limitations and Deferred Risks

- Structural schema validation cannot independently detect semantic steganography if a future generator encodes labels into valid IDs or resource topologies (must be enforced in Phase 3 generator/Oracle design).
- Python `frozen=True` and `tuple` immutability are in-process contracts, not OS/process security boundaries (`F12`).
- Remote GitHub Actions CI and Git commit checkpointing await explicit human approval.

---

## 18. Independent Re-Audit Instructions

Run sequentially in `/mnt/e/Capstone_SAfe_Twin`:
```bash
uv lock --check
uv run ruff format --check .
uv run ruff check .
uv run mypy
PYTHONPATH=research/src uv run lint-imports
PYTHONPATH=research/src uv run pytest --cov=safe_twin --cov=safe_twin_research --cov-branch --cov-report=term-missing -v
git status --short
```

---

## 19. Recommended Acceptance Status

- **Phase 0–2 Remediation**: Complete locally (`95 passed`, Production branch `84.50%`, Research branch `81.03%`).
- **Recommended Next Step**: **Independent Codex Re-Audit** of this remediated workspace before any Phase 3 authorization.
