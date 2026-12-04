# SAFE-TWIN — Phase 3C Scientific Decision Register

> **Date**: 2026-12-01  
> **Specification**: [SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.1.md](./SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.1.md)  
> **Accepted Phase 3B Checkpoint**: `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`  
> **Global Status**: All five Phase 3C decisions (`OD-04`, `OD-07`, `OD-08`, `OD-09`, `OD-10`) remain **`PROPOSED_PENDING_INDEPENDENT_REVIEW`**.

---

## Summary Table

| Decision ID | Topic | Status | Blocking Gate |
|---|---|---|---|
| **OD-04** | Restricted Latent-State Model & Independent CSPRNG Root | `PROPOSED_PENDING_INDEPENDENT_REVIEW` | Phase 3C Implementation |
| **OD-07** | Mathematical Consequence Model & Certified Cyclic Solver | `PROPOSED_PENDING_INDEPENDENT_REVIEW` | Phase 3C Implementation |
| **OD-08** | Harm Classification Rule, Thresholds & Weights | `PROPOSED_PENDING_INDEPENDENT_REVIEW` | Phase 3C Implementation |
| **OD-09** | Action Intervention Semantics (All 6 `InfraActionType`s) | `PROPOSED_PENDING_INDEPENDENT_REVIEW` | Phase 3C Implementation |
| **OD-10** | Versioned Oracle Contracts & Bounded Intake | `PROPOSED_PENDING_INDEPENDENT_REVIEW` | Phase 3C Implementation |

---

## OD-04 — Restricted Latent-State Model

- **Decision ID**: `OD-04`
- **Status**: `PROPOSED_PENDING_INDEPENDENT_REVIEW`
- **Existing Requirement**: `PHASE_3_OPEN_DECISIONS.md` §2 (`OD-04`), `P3-REQ-10`, `FOUNDATION_ACCEPTANCE_DECISION.md` §3.1 (`F01`). `OracleScenario.latent_state` exists only as a generic `tuple[ResearchAttribute, ...]`; no latent variables, priors, or restricted randomness protocol are defined.
- **Proposed Resolution**: Define a typed, domain-separated latent catalog ($\mathbf{q}_i(0), \delta_i, C_{i,\text{eff}}(t), \tau_{i,\text{start}}, \tau_{i,\text{prov}}, \tau_{i,\text{drain}}, s_{ij}, \xi_i(t)$) sampled from an independent $\ge 256$-bit OS CSPRNG root $K_{\text{restricted}}$ (never derived from public seed `42`), indexed by `(scenario_id, realization_index, domain, entity_id[, t])` so baseline and intervention share identical exogenous draws.
- **Alternatives Considered**:
  1. Deriving latent RNG from public seed `42` with a different domain string (rejected: violates `F01`/security separation if public seed is known).
  2. Continuous Beta/LogNormal sampling via `scipy`/`numpy` (rejected: platform-dependent transcendental rounding; discrete grids preserve exact binary64 reproducibility).
- **Mathematical Rationale**: Entity-indexed exogenous streams guarantee common random numbers (CRN) between paired baseline and intervention runs without action-dependent draw-consumption drift.
- **Contract Compatibility**: Compatible with `EngineScenario` (`ObservableResource` $C, D, r$) without modifying `src/safe_twin/contracts/`; introduces `RestrictedLatentState` under `safe_twin_research.contracts`.
- **Scientific Limitations**: Synthetic priors ($\text{Bern}(0.95)/\text{Bern}(0.60)$, discrete delay/sensitivity grids, $0.02$ shock probability) are uncalibrated and do not represent empirical cloud-fleet failure rates.
- **Required Approval**: Independent review + explicit Project-Lead approval of `SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.1.md` §2.
- **Verification Criteria**: Paired exogenous invariance tests, no derivation from seed `42`, counter non-consumption across regimes, and boundary checks for `m_i=1`, `stopped`, and `C=0`.

---

## OD-07 — Mathematical Consequence Model

- **Decision ID**: `OD-07`
- **Status**: `PROPOSED_PENDING_INDEPENDENT_REVIEW`
- **Existing Requirement**: `PHASE_3_OPEN_DECISIONS.md` §2 (`OD-07`), `P3-REQ-11`, `RESEARCH_SPECIFICATION.md` §4. No `c_true` equation, dependency operator, or units exist (`unit_note = "provisional_unverified_ground_truth"`).
- **Proposed Resolution**: Evaluate $N=30$ discrete 1s steps using $F_i(\mathbf{a}) = b_i \min_{j \in \mathcal{N}^+(i)}(1 - s_{ij} + s_{ij} a_j)$ with Greatest Fixed Point (GFP) semantics via descending Kleene iteration from $\mathbf{b}$, reverse-topological pass on DAGs, contraction-certified bounds ($L_{\text{SCC}} < 1$) + `UNRESOLVED_NUMERICAL` fallback on uncertifiable cycles, and normalized criticality-weighted gross incremental loss $c_{\text{true}} \in [0,1]$ (returning `ZERO_BASELINE_EXPOSURE` when denominator $=0$).
- **Alternatives Considered**:
  1. Residual-only stopping $\|F(\mathbf{a}) - \mathbf{a}\|_\infty < \epsilon$ (rejected: near-unit cyclic counterexample proves small residual can mask $O(0.5)$ solution error).
  2. Signed net incremental loss as primary `c_true` (rejected: allows beneficial side effects on unrelated services to mask localized harm).
  3. Introducing an external LP solver dependency (rejected for Phase 3C: violates minimal dependency policy; LP formulation retained as mathematical reference).
- **Mathematical Rationale**: Knaster–Tarski guarantees GFP existence; descending iteration from $\mathbf{b}$ yields monotone upper bounds and exact contraction error bounds when $L_{\text{SCC}} < 1$.
- **Contract Compatibility**: Outputs finite `c_true_lower`/`c_true_upper` $\in [0,1]$ (or `None` when unresolved/zero-exposure) plus `affected_resource_ids` and diagnostic totals.
- **Scientific Limitations**: Instantaneous step equilibration is a synthetic abstraction; normalized gross loss can be diluted by large unrelated fleets; no traffic conservation across edges.
- **Required Approval**: Independent mathematical review + Project-Lead approval of `SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.1.md` §3.
- **Verification Criteria**: All 18 hand-computable fixtures (DAG chains, unit cycles, near-unit cycles, multiple fixed points, zero exposure, beneficial interventions) and independent DAG/LP cross-checks.

---

## OD-08 — Harm Classification

- **Decision ID**: `OD-08`
- **Status**: `PROPOSED_PENDING_INDEPENDENT_REVIEW`
- **Existing Requirement**: `PHASE_3_OPEN_DECISIONS.md` §2 (`OD-08`), `P3-REQ-11`. No `harm_label` rule or threshold $\tau_{\text{harm}}$ is approved (`OD-04`/`CD-04`).
- **Proposed Resolution**: Evaluate candidate threshold $\tau_{\text{harm}} = 0.05$ with criticality weights `(1, 2, 4, 8)` (`low, medium, high, critical`). Classify `harm_label = True` iff $\underline{c}_{\text{true}} \ge \tau_{\text{harm}}$ (equality is harmful, fail-safe), `False` iff $\overline{c}_{\text{true}} < \tau_{\text{harm}}$, and `UNRESOLVED_NUMERICAL` (`harm_label = None`) if the certified interval straddles $\tau_{\text{harm}}$. Separate `ZERO_BASELINE_EXPOSURE`, `REFUSED_POLICY`, and `UNSUPPORTED_INPUT` from safe (`False`).
- **Alternatives Considered**:
  1. Mapping unresolved/zero-exposure/refused outcomes to `harm_label = False` (rejected: violates fail-closed safety principle).
  2. Tuning $\tau_{\text{harm}}$ to force `0.22–0.25` (`A001`) prevalence (rejected: violates scientific integrity and `OQ-03`).
- **Mathematical Rationale**: Interval-based classification prevents numerical uncertainty near $\tau_{\text{harm}}$ from flipping binary ground-truth labels silently.
- **Contract Compatibility**: Requires explicit `OracleOutcomeStatus` and nullable `harm_label: bool | None` in `HarmClassification` (`OracleScenario.harm_label: bool` cannot represent unresolved/refused cases without a status wrapper).
- **Scientific Limitations**: $\tau_{\text{harm}} = 0.05$ and weights `(1, 2, 4, 8)` are uncalibrated synthetic proposals; sensitivity analysis across $\tau_{\text{harm}}$ and weight ratios is mandatory.
- **Required Approval**: Independent review + Project-Lead approval of `SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.1.md` §4.
- **Verification Criteria**: Threshold equality fixture, straddling interval fixture (`UNRESOLVED_NUMERICAL`), refused/zero-exposure separation, and sensitivity diagnostic plan.

---

## OD-09 — Action Intervention Semantics

- **Decision ID**: `OD-09`
- **Status**: `PROPOSED_PENDING_INDEPENDENT_REVIEW`
- **Existing Requirement**: `PHASE_3_OPEN_DECISIONS.md` §2 (`OD-09`), `SAFE_TWIN_PHASE_3A_R1_GENERATOR_SPEC_v0.3.md` §6 (deferred intervention obligations for all 6 `InfraActionType`s).
- **Proposed Resolution**: Define exact state-transition, replica-level (deterministic removal of highest-indexed replicas), delay/horizon ($t_{\text{act}} = \lceil \tau \rceil \ge 30$ outside window), dependency-edge retention (deleted provider yields $a_j = 0$ on existing edges), and refusal (`DELETE_SERVICE(confirm_cascade=False)` on critical/depended nodes $\to$ `REFUSED_POLICY`) semantics for all 6 `InfraActionType`s.
- **Alternatives Considered**:
  1. Removing dependency edges upon `DELETE_SERVICE` (rejected: hides cascading outage on dependent consumers).
  2. Treating unsupported `UPDATE_CONFIGURATION` `config_key` values as no-op `harm_label=False` (rejected: must return `UNSUPPORTED_INPUT`).
- **Mathematical Rationale**: Preserving per-replica rate $C/(r+1)$ and deterministic replica indexing ensures `SCALE_SERVICE` and `RESTART_SERVICE(rolling=True)` are well-defined and order-independent.
- **Contract Compatibility**: Matches `src/safe_twin/contracts/actions.py` parameter models and distinguishes `v0.3` generator profile values from wider schema-valid inputs.
- **Scientific Limitations**: Constant provisioning/start delays and sequential per-replica rolling restart abstract away real orchestration scheduling and warmup curves.
- **Required Approval**: Independent review + Project-Lead approval of `SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.1.md` §5.
- **Verification Criteria**: Unit tests covering all 6 actions across `running`, `degraded`, and `stopped` states, beyond-horizon delays, and `confirm_cascade=False` refusal.

---

## OD-10 — Versioned Oracle Contracts

- **Decision ID**: `OD-10`
- **Status**: `PROPOSED_PENDING_INDEPENDENT_REVIEW`
- **Existing Requirement**: `PHASE_3_OPEN_DECISIONS.md` §2 (`OD-10`), `FOUNDATION_ACCEPTANCE_DECISION.md` §3 (`F05`) & §4 (`oracle_scenario.py` coverage backlog). `OracleScenario` lacks `schema_version`, lacks `affected_resource_ids` membership/uniqueness validation, and couples input + output (`harm_label` required at construction).
- **Proposed Resolution**: Define versioned (`schema_version = "1.0.0"`) strict/frozen research contracts (`RestrictedLatentState`, `UnlabeledOracleInput`, `RegimeSimulationResult`, `ConsequenceDiagnostics`, `HarmClassification`, `RestrictedProvenanceMetadata`, `OracleEvaluationResult`) with bounded preflight intake, `scenario_id`/`action_digest` bindings, and `affected_resource_ids` membership/uniqueness validation. Keep `OracleScenario` untouched until authorized Phase 3C migration.
- **Alternatives Considered**:
  1. Mutating `OracleScenario` in place during specification (rejected: violates documentation-only boundary and breaks Phase 3C authorization gate).
  2. Using `OracleScenario` as both input and output to `GroundTruthOracle.evaluate()` (rejected: requires `harm_label` before the Oracle computes it).
- **Mathematical Rationale**: Separating `UnlabeledOracleInput` from `OracleEvaluationResult` enforces causal dataflow and prevents label leakage or pre-populated answers.
- **Contract Compatibility**: Zero changes to `src/safe_twin/contracts/`; all new models reside in `research/src/safe_twin_research/contracts/`.
- **Scientific Limitations**: Contract bounds (e.g., max resources 500, max edges 2000) inherit Phase 2/3B limits.
- **Required Approval**: Independent review + Project-Lead approval of `SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.1.md` §6 and explicit authorization before modifying `research/src/safe_twin_research/contracts/`.
- **Verification Criteria**: Strict validation, bounded intake (`preflight_primitive_record`), unchecked-model rejection (`model_construct()`), `affected_resource_ids` subset/uniqueness checks, and `>= 90%` branch coverage on new/modified contract modules.
