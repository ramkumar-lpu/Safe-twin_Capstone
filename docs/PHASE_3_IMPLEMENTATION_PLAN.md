# SAFE-TWIN — Phase 3 Implementation Plan

> **Phase**: Phase 3A — Specification and Implementation Readiness  
> **Date**: 2026-12-01  
> **Accepted Foundation Checkpoint**: `64460759b952a00ac271fddcec1f9de928ae38e6`  
> **Readiness Verdict**: **`BLOCKED_BY_SCIENTIFIC_SPECIFICATION`** (pending Project-Lead resolution of `OD-01`–`OD-09` in [PHASE_3_OPEN_DECISIONS.md](./PHASE_3_OPEN_DECISIONS.md))

---

## 1. Milestone Breakdown (Phase 3A – Phase 3E)

### Phase 3A — Specification and Readiness (COMPLETE — Current Milestone)
- **Scope**: Scientific requirements traceability, generator & Oracle architectural specification, mandatory `F01` provenance gate definition, foundation conditions review, and ambiguity/open-decision registration.
- **Dependencies**: Phase 0–2 Conditional Acceptance (`64460759b952a00ac271fddcec1f9de928ae38e6`).
- **Required Deliverables**: `PHASE_3_SCIENTIFIC_SPECIFICATION.md`, `PHASE_3_REQUIREMENTS_TRACEABILITY.md`, `PHASE_3_IMPLEMENTATION_PLAN.md`, `PHASE_3_OPEN_DECISIONS.md`, `PROGRESS.md` update.
- **Exit Criteria**: All authoritative documents audited; zero invented scientific formulas; explicit Project-Lead sign-off on `OD-01`–`OD-10` requested before Phase 3B authorization.

### Phase 3B — Synthetic Environment Generator (`research/src/safe_twin_research/scenarios/`)
- **Implementation Scope**:
  - `scenarios/config.py`: `GeneratorConfig` validated against `EffectiveConfig` (`0.2.2`).
  - `scenarios/rng.py`: Isolated deterministic `rng_public` stream derivation.
  - `scenarios/observable.py`: `ObservableResource` & `PublicResourceFeature` generation.
  - `scenarios/topology.py`: `PublicDependencyEdge` graph generation within `MAX_RESOURCES_PER_ENV` / `MAX_DEPENDENCIES_PER_ENV`.
  - `scenarios/actions.py`: `CanonicalAction` (with `compute_action_digest`) & `PublicSimulationInput` generation.
  - `scenarios/generator.py`: Public `EngineScenario` assembly & public-only `scenario_id` hashing.
  - Hardening: Add aggregate node/work budget to `validate_finite_numbers()` (`F10`), enforce `model_validate()` (`F05`), and raise `actions.py` branch coverage to `>= 90%`.
- **Dependencies**: Phase 3A + Project-Lead decisions on `OD-01`, `OD-02`, `OD-03`, `OD-05`, `CD-01`, `CD-03` + explicit Phase 3B authorization.
- **Required Tests**: Unit tests per generator module, Hypothesis property tests for finite bounds & graph integrity, deterministic seed-reproducibility tests, and `import-linter` boundary check confirming `scenarios/*` has zero `oracle/*` imports.
- **Exit Criteria**: Same `(master_seed, index)` yields bit-identical `EngineScenario`s; zero `FORBIDDEN_RESEARCH_KEYS` in outputs; Ruff, Mypy strict, `import-linter`, and `>= 90%` branch coverage on modified modules pass in native WSL.

### Phase 3C — Ground-Truth Oracle (`research/src/safe_twin_research/oracle/`)
- **Implementation Scope**:
  - `oracle/latent.py`: Separated `rng_latent` sampling of `latent_state` (`ResearchAttribute` tuples).
  - `oracle/consequence.py`: Scientifically approved `c_true` calculation (direct, cascading, dependency, and latent effects) and `affected_resource_ids`.
  - `oracle/provider.py`: `GroundTruthOracle` (`IOracleProvider` adaptation) producing `OracleConsequence` and `harm_label` wrapped in `OracleScenario`.
  - Contract Hardening (`OD-10`): Add `schema_version` / `affected_resource_ids` membership checks to `oracle_scenario.py` and raise branch coverage from `75.00%` to `>= 90%`.
- **Dependencies**: Phase 3B + Project-Lead decisions on `OD-04`, `OD-07`, `OD-08`, `OD-09`, `OD-10` + explicit Phase 3C authorization.
- **Required Tests**: Unit tests for direct/cascading/boundary Oracle cases, finite/non-negative `c_true` checks, static AST/`import-linter` tests proving online planes cannot import `safe_twin_research.oracle`, and `>= 90%` branch coverage on `oracle_scenario.py` and `oracle/*`.
- **Exit Criteria**: Deterministic Oracle outputs for fixed `(EngineScenario, latent_state)`; zero leakage into production package; all boundary cases covered.

### Phase 3D — Dataset Generation, Provenance & Serialization
- **Implementation Scope**:
  - `scenarios/sampling.py`: Stratified cohort & `sampling_stratum` / `rho` generation honoring `ground_truth.yaml` (`0.2.2`, `A001` unapplied unless separately approved).
  - `scenarios/provenance.py`: `F01` provenance verifier & `project_to_engine_scenario()` pipeline.
  - `scenarios/serialization.py`: Deterministic JSONL writer (separate `public_scenarios.jsonl` vs. `oracle_scenarios.jsonl`) + SHA-256 `DatasetManifest` using `load_yaml_file`-grade path safety.
  - Hardening: Raise `research/configuration/loader.py` branch coverage from `66.67%` to `>= 90%`.
- **Dependencies**: Phase 3B + Phase 3C + `OD-06` + explicit Phase 3D authorization.
- **Required Tests**: Paired generator-level invariance tests (varying `latent_state`, `c_true`, `harm_label`, `sampling_stratum`, `cohort`, `rho` at fixed public inputs -> bit-identical `EngineScenario` across generation, projection, and persisted JSONL), persisted artifact `FORBIDDEN_RESEARCH_KEYS` scan, and deterministic manifest digest verification.
- **Exit Criteria**: All `F01` Mandatory Phase 3 Provenance Exit Gate checks pass; zero Oracle leakage in persisted public artifacts.

### Phase 3E — Independent Acceptance & Audit
- **Implementation Scope**: Full native WSL verification of the complete Phase 3 codebase (`uv lock --check`, Ruff, Mypy, `lint-imports`, packaging wheel/sdist exclusion, full `pytest --cov-branch`, and `F01` provenance evidence bundle).
- **Dependencies**: Phase 3B–3D complete.
- **Required Tests**: Complete regression suite, `safe_twin` wheel/sdist exclusion verification, independent Codex source & native WSL verification audit.
- **Exit Criteria**:
  1. Independent Codex verification confirms `F01` Generator Provenance Gate closed.
  2. Aggregate branch coverage `>= 80%` for both packages AND `>= 90%` on all Phase 3 security-sensitive modules (`research/configuration/loader.py`, `oracle_scenario.py`, `actions.py`, `scenarios/provenance.py`, `oracle/*`).
  3. Phase 4 (`Digital Twin & Dependency Graph`) unblocked only upon explicit Project-Lead acceptance of Phase 3E.
