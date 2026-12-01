# SAFE-TWIN — Phase 3 Scientific Specification

> **Phase**: Phase 3A — Scientific Specification and Readiness  
> **Date**: 2026-12-01  
> **Accepted Foundation Checkpoint**: `64460759b952a00ac271fddcec1f9de928ae38e6`  
> **Effective Research Config**: `0.2.2` (`A001` `proposed_not_accepted`, unapplied)  
> **Integrity Constraint**: Every missing coefficient, distribution, threshold, or consequence equation is explicitly marked **`MISSING — REQUIRES_PROJECT_LEAD_APPROVAL`** in [PHASE_3_OPEN_DECISIONS.md](./PHASE_3_OPEN_DECISIONS.md). No scientific parameters are invented.

---

## 1. Synthetic Environment Generator Specification

### 1.1 Already Defined vs. Clarification Required

| Component | Already Defined in Approved Contracts / Config | Requires Clarification (see `PHASE_3_OPEN_DECISIONS.md`) |
|---|---|---|
| **Resource Types** | `ObservableResource.resource_type` (`SAFE_IDENTIFIER_PATTERN`); `PRODUCT_REQUIREMENTS.md` `C-02.2` lists 6 infra types (`files`, `processes`, `services`, `databases`, `network endpoints`, `cloud resources`); `environment.py` scopes `service_role` to `{api, worker, store, gateway}` | **OD-01**: Canonical mapping between `C-02.2` 6 types and `service`-centric `ObservableResource` vocabulary |
| **Resource Attributes** | `state ∈ {running, stopped, degraded, unknown}`, `criticality ∈ {low, medium, high, critical}`, `capacity ∈ [0, 1e6]`, `current_load ∈ [0, 1e6]`, `redundancy_count ∈ [0, 1000]`, `features ≤ 4` (`region`, `tier`, `availability_zone`, `service_role`) | **OD-02**: Parametric distributions for `capacity`, `current_load`, `redundancy_count`, `state`, and `criticality` |
| **Infrastructure Topology & Dependency Graph** | Directed graph `PublicDependencyEdge(source_id, target_id, relation_type)`, endpoints in `resources`; `C-02.3` types: `depends_on, reads_from, writes_to, communicates_with`; bounds `|V| ≤ 500`, `|E| ≤ 2000` | **OD-03**: Graph topology family (DAG vs. cyclic, degree distribution, depth, connected components) |
| **Observable Environment State** | `ObservableEnvironmentState(schema_version="1.0.0", environment_id, snapshot_version ≥ 1, resources, dependencies)` | None for structural schema; `snapshot_version` increment policy during dataset generation |
| **Restricted Latent Environment State** | `OracleScenario.latent_state: tuple[ResearchAttribute, ...]` (`key` 1–128 chars, finite float/int/str/bool) | **OD-04**: Catalog of latent fault/configuration variables and prior distributions |
| **Supported Action Categories & Parameters** | `ground_truth.yaml` & `actions.py` `InfraActionType` (6): `START_SERVICE`, `STOP_SERVICE`, `RESTART_SERVICE`, `SCALE_SERVICE`, `UPDATE_CONFIGURATION`, `DELETE_SERVICE` with typed `ActionParameters` and `compute_action_digest` | **OD-05**: Reconciliation with `PRODUCT_REQUIREMENTS.md` §6.1 (5 types) & `FR-DP-001` (7 types); parameter sampling distributions |
| **Randomness & Seed Management** | `ground_truth.yaml` `reproducibility`: `random_seed: 42`, `deterministic_mode: true`; `RESEARCH_SPECIFICATION.md` §5.3 requires seeding all RNGs (`random`, `numpy`) | Split-stream derivation (`rng_public` vs. `rng_latent`) specified in §3.2 below |
| **Scenario Identifiers** | `EngineScenario.scenario_id`: 64-hex (`HEX64_PATTERN`) | Must derive deterministically from public-only inputs or opaque counter (§3.3) |
| **Public Feature Generation** | `PublicResourceFeature` (4 allowlisted keys) and `PublicSimulationInput` (3 allowlisted keys: `simulation_horizon_steps ∈ [1,100]`, `traffic_profile ∈ {low, nominal, peak}`, `enable_cascading_check: bool`) | **OD-02**: Joint sampling distributions for `PublicSimulationInput` |
| **Natural & Targeted Sampling Distributions** | `ground_truth.yaml` (`0.2.2`): `natural_harmful_prevalence ∈ [0.15, 0.30]`, `targeted_borderline ∈ [0.18, 0.22]`, `structural_subgroup_tags: 500`, `correlated_subgroup_tags: 1250`, `balanced_rho_required: true`, `rho_target: null` | **OD-06**: Dataset size $N$ (dev vs. held-out), stratum mixture weights, `rho_target` value, and tag semantics (`A001` remains `proposed_not_accepted`) |
| **Scenario Cardinality & Resource Limits** | `MAX_RESOURCES_PER_ENV = 500`, `MAX_DEPENDENCIES_PER_ENV = 2000`, `MAX_FEATURES_PER_RESOURCE = 4`, `MAX_PUBLIC_SIM_INPUTS = 3` | **OD-06**: Total scenario count $N$ per split |
| **Deterministic Serialization** | `normalize_json_value`, `json.dumps(..., sort_keys=True, separators=(",", ":"), allow_nan=False)`, SHA-256 digests | Canonical dataset manifest format (JSONL + SHA-256 manifest) |

---

## 2. Ground-Truth Oracle Specification

### 2.1 Approved Structural Contract & Isolation Rules

- **Interface**: `IOracleProvider` (`LOW_LEVEL_DESIGN.md` §3, adapted to implemented contracts: accepts `OracleScenario` / internal generator state, returns `OracleConsequence` + `harm_label: bool`).
- **Output Contract**: `OracleConsequence(c_true: float >= 0.0, unit_note: str, affected_resource_ids: tuple[str, ...])` + `harm_label: bool` inside `OracleScenario`.
- **Hard Isolation (`RULE-SEC-03` / `CON-03` / `ADR-010`)**:
  - `safe_twin_research.oracle` MUST NOT be imported by `safe_twin.control`, `safe_twin.evaluation`, or `safe_twin.execution`.
  - The online engine MUST NEVER receive `c_true`, `harm_label`, `latent_state`, `cohort`, `sampling_stratum`, `rho`, or `research_only_parameters`.

### 2.2 Missing Scientific Definitions (Not Invented)

The following Ground-Truth Oracle mathematical definitions are **MISSING** from all authoritative workspace documents and **MUST NOT** be invented by engineering:

1. **True Consequence Calculation (`c_true`) & Units (`OD-07`)**: No equation exists for computing `c_true` from `(ObservableEnvironmentState, CanonicalAction, latent_state)`, nor are exact units defined (`unit_note` is `"provisional_unverified_ground_truth"`).
2. **Direct vs. Cascading & Dependency Effects (`OD-07`)**: No propagation operator, capacity-overload rule, redundancy-failover credit, or edge-strength weighting is specified.
3. **Harm Threshold & Harm Label (`harm_label`) (`OD-08`)**: No decision boundary $\tau_{\text{harm}}$ or boolean rule mapping `OracleConsequence` (and/or policy invariants) to `harm_label ∈ {True, False}` is specified.
4. **Hidden Factors & Correlated Uncertainty (`rho`) (`OD-04`, `OD-06`)**: No latent fault model or mathematical mechanism for achieving `rho_target` (`null` in `0.2.2`) or `structural_subgroup_tags` (`500`) / `correlated_subgroup_tags` (`1250`) is defined.
5. **Boundary Conditions & Invalid/Unsupported Actions (`OD-09`)**: While `DecisionRequest` rejects unsupported `InfraActionType`s via `supported_action_categories`, Oracle behavior on edge-case states (e.g., `capacity == 0`, `state == UNKNOWN`, `DELETE_SERVICE` with `confirm_cascade=False` on critical nodes) requires explicit ground-truth specification.

---

## 3. Mandatory Generator Provenance Gate (`F01`)

To close the Phase 3 generator-dependent requirements of **F01** (`FOUNDATION_ACCEPTANCE_DECISION.md` §3.1), the architecture enforces **forward-only causal separation** between public scenario generation and Oracle evaluation:

### 3.1 Legitimate Correlation vs. Prohibited Outcome Leakage
- **Permitted (Legitimate Forward Correlation)**: Public observable attributes (e.g., `criticality = CRITICAL`, `redundancy_count = 0`, `current_load / capacity = 0.95`, `action = DELETE_SERVICE`) legitimately correlate with higher ground-truth consequence `c_true` and `harm_label = True` because the Oracle evaluates the action against the observable environment (plus independent latent state).
- **Prohibited (Reverse / Outcome Leakage)**: Public observable features, resource IDs, dependency topology, `public_simulation_inputs`, or `scenario_id` MUST NEVER be conditioned on, adjusted by, or derived from `harm_label`, `c_true`, `latent_state`, `sampling_stratum`, `cohort`, or `rho`.

### 3.2 Separated PRNG Streams
The generator MUST maintain strictly separated deterministic RNG streams derived from `(master_seed, scenario_index)`:
1. **`rng_public = derive_stream(master_seed, "public", scenario_index)`**: Sole RNG permitted inside `observable.py`, `topology.py`, and `actions.py` to generate `ObservableEnvironmentState`, `CanonicalAction`, and `PublicSimulationInput`.
2. **`rng_latent = derive_stream(master_seed, "latent", scenario_index)`**: Sole RNG permitted inside `oracle/latent.py` and `oracle/consequence.py` to sample `latent_state`, stochastic Oracle factors, and `sampling_stratum` / `cohort` metadata.

Because `rng_public` never advances or reads `rng_latent`, any perturbation to `latent_state`, `harm_label`, `c_true`, `sampling_stratum`, `cohort`, or `rho` leaves `EngineScenario` bit-identical.

### 3.3 Independent Public Identifiers & Metadata
- `environment_id`, `resource_id`: Derived from deterministic public-only indices (e.g., `env-{idx:06d}`, `res-{r:04d}`).
- `scenario_id`: Computed as `SHA-256` of `(schema_version, canonical_json(observable_environment), canonical_json(proposed_action), canonical_json(public_simulation_inputs))` — zero dependency on Oracle fields or stratum/cohort labels.

### 3.4 Required Verification & Persistence Checks (Phase 3D / 3E)
- **Paired Generator-Level Invariance Tests**: Fix `(master_seed, scenario_index, public_spec)` and vary `latent_state`, `c_true`, `harm_label`, `sampling_stratum`, `cohort`, and `rho`; assert bit-identical `EngineScenario` outputs from generator, `project_to_engine_scenario()`, and serialized public JSONL artifacts.
- **Persisted Artifact Leakage Checks**: Scan serialized public dataset files for all 13 `FORBIDDEN_RESEARCH_KEYS` and verify `EngineScenario.model_validate_json()` succeeds on every exported public record.
- **Reproducible Provenance Evidence**: Emit a provenance manifest containing `generator_version`, `effective_config_sha256`, `master_seed`, `public_dataset_sha256`, and `oracle_dataset_sha256` (without exposing Oracle contents to online planes).
- **Phase 4 Gate**: Phase 4 remains **BLOCKED** until Codex independently verifies this gate on Phase 3 artifacts.

---

## 4. Review of Outstanding Foundation Conditions

| Condition | Relevance to Phase 3 | Action Required Before / During Phase 3 |
|---|---|---|
| **F05 (Unchecked model instances)** | Phase 3 generator, dataset loader, and Oracle evaluator pass `EngineScenario`, `OracleScenario`, and `EffectiveConfig` across module boundaries. | Enforce `model_validate()` (never `model_construct()`) at all Phase 3 public/research boundaries and review `validation.py` helpers. |
| **F07 (Request, cost & evidence binding)** | `IndependentEvaluator` will compare `EngineTrace` / `SafetyDecision` against `OracleScenario` in Phase 3+. | Ensure `IndependentEvaluator` binds `scenario_id` and `EffectiveConfig` digest; full cost/evidence binding required before Phase 5/6. |
| **F08 (State consistency)** | Online `AUTHORIZE` trace rules do not block Phase 3 synthetic generation, but Phase 3 `IndependentEvaluator` must treat `REVIEW`/`BLOCK`/`AUTHORIZE` consistently. | Deferred to Phase 6 Decision Engine; do not weaken trace invariants. |
| **F09 (Clean-runner packaging reproducibility)** | `safe_twin_research` is separately packaged; Phase 3 adds new modules under `research/src/safe_twin_research/`. | Keep `research/pyproject.toml` isolated; verify clean-runner `uv build` before Phase 8 benchmark freeze. |
| **F10 (Aggregate input work)** | `validate_finite_numbers()` is called on loaded research configs; wide generated configs/payloads could amplify recursion work. | Add an aggregate node/visit budget to `validate_finite_numbers()` before accepting untrusted wide inputs (Phase 3/12). |
| **F11 (Documentation alignment)** | `PROGRESS.md` and `README.md` aligned at `6446075`; `PROGRESS.md` updated for Phase 3A. | Keep `PROGRESS.md` current at each milestone. |
| **F12 (Runtime Oracle isolation)** | Static `import-linter` isolation exists; runtime evaluation against Oracle artifacts begins in Phase 3E/9. | Enforce separate process/artifact storage for Oracle datasets vs. public `EngineScenario` exports. |
| **90% Branch Coverage Backlog** | `research/configuration/loader.py` (`66.67%`), `oracle_scenario.py` (`75.00%`), `actions.py` (`83.33%`) are directly used in Phase 3. | Bring these 3 Phase-3-touched modules to **`>= 90%`** branch coverage during Phase 3B–3E. |

---

## 5. Proposed Phase 3 Implementation Architecture (`research/src/safe_twin_research/`)

All Phase 3 code MUST reside strictly under `research/src/safe_twin_research/` (zero research logic in `src/safe_twin/`):

| Proposed Module | Responsibility | Public Interfaces | Input / Output Contracts | Allowed / Restricted Dependencies | Failure Behavior & Validation / Test Strategy |
|---|---|---|---|---|---|
| `scenarios/config.py` | Generator configuration & validated bounds | `GeneratorConfig` (`BaseModel`, strict/frozen) | In: `EffectiveConfig` + generator params; Out: `GeneratorConfig` | Allowed: `safe_twin.contracts`, `safe_twin_research.configuration`; Restricted: `oracle.*` | Fail-closed `ConfigurationValidationError` on invalid bounds; unit tests for bounds/finite floats |
| `scenarios/rng.py` | Separated deterministic PRNG stream management | `derive_public_rng()`, `derive_latent_rng()` | In: `master_seed: int`, `stream_id`, `index`; Out: isolated `random.Random` / `np.random.Generator` | Allowed: stdlib `hashlib`, `random`; Restricted: global unseeded RNG, `oracle.*` | Reject negative/non-int seeds; property test for stream independence & determinism |
| `scenarios/observable.py` | Public `ObservableResource` & feature generation | `generate_observable_resources()` | In: `GeneratorConfig`, `rng_public`; Out: `tuple[ObservableResource, ...]` | Allowed: `safe_twin.contracts.environment`, `rng.py`; Restricted: `oracle.*` | Fail on `> MAX_RESOURCES_PER_ENV`; Hypothesis tests for finite metrics & vocabulary |
| `scenarios/topology.py` | Directed dependency graph generation | `generate_dependency_edges()` | In: `resources`, `GeneratorConfig`, `rng_public`; Out: `tuple[PublicDependencyEdge, ...]` | Allowed: `safe_twin.contracts.environment`, `rng.py`; Restricted: `oracle.*` | Fail if `> MAX_DEPENDENCIES_PER_ENV` or dangling IDs; graph integrity tests |
| `scenarios/actions.py` | Public `CanonicalAction` & `PublicSimulationInput` generation | `generate_public_action()`, `generate_public_sim_inputs()` | In: `ObservableEnvironmentState`, `GeneratorConfig`, `rng_public`; Out: `CanonicalAction`, `tuple[PublicSimulationInput, ...]` | Allowed: `safe_twin.contracts.actions`, `scenarios`; Restricted: `oracle.*` | Verify `compute_action_digest` & target existence; unit tests per `InfraActionType` |
| `scenarios/generator.py` | Orchestrate public `EngineScenario` & deterministic `scenario_id` | `SyntheticScenarioGenerator.generate_public()` | In: `GeneratorConfig`, `index`; Out: `EngineScenario` | Allowed: `scenarios.*`, `safe_twin.contracts.scenarios`; Restricted: `oracle.*` (enforced by `import-linter`) | Strict `EngineScenario.model_validate()`; seed-determinism tests |
| `oracle/latent.py` | Restricted latent state sampling | `sample_latent_state()` | In: `GeneratorConfig`, `rng_latent`; Out: `tuple[ResearchAttribute, ...]` | Allowed: `oracle_scenario.py`, `rng.py`; Restricted: any `safe_twin.evaluation`/`control` | Finite float checks; isolation test verifying `EngineScenario` never reads it |
| `oracle/consequence.py` | Scientifically approved `c_true` calculation | `compute_ground_truth_consequence()` | In: `EngineScenario`, `latent_state`; Out: `OracleConsequence` | Allowed: `oracle.*`, `oracle_scenario.py`; Restricted: `safe_twin.evaluation.*` | Fail-closed on unsupported action/state; `c_true >= 0.0` finite; unit tests per rule |
| `oracle/provider.py` | Ground-Truth Oracle & `harm_label` classification | `GroundTruthOracle.evaluate()` | In: `EngineScenario`, `latent_state`, metadata; Out: `OracleScenario` | Allowed: `oracle.*`, `oracle_scenario.py`; Restricted: online planes | Never importable by `safe_twin.*`; AST & `import-linter` isolation tests |
| `scenarios/provenance.py` | F01 provenance verification & public projection | `verify_provenance_invariance()`, `export_public_scenarios()` | In: `list[OracleScenario]`; Out: `list[EngineScenario]`, `ProvenanceReport` | Allowed: `contracts.projection`, `oracle_scenario.py`; Restricted: online planes | Fail on any `FORBIDDEN_RESEARCH_KEYS` or digest mismatch; paired perturbation tests |
| `scenarios/serialization.py` | Deterministic JSONL & SHA-256 manifest writer | `write_dataset_artifacts()` | In: `list[EngineScenario]`, `list[OracleScenario]`, `out_dir`; Out: `DatasetManifest` | Allowed: `loader.py` / safe path checks, `hashlib`, `json`; Restricted: online planes | Canonical sorted JSON (`allow_nan=False`), separate public vs. oracle files, SHA-256 manifest |
