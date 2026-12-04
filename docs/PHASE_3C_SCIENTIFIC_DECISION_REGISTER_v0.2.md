# SAFE-TWIN — Phase 3C Scientific Decision Register v0.2

> **Date**: 2026-12-01  
> **Specification**: [SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.2.md](./SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.2.md)  
> **Accepted Phase 3B Checkpoint**: `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`  
> **Supersedes (for review)**: `docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER.md` (v0.1 preserved unmodified)  
> **Global Status**: All five Phase 3C decisions (`OD-04`, `OD-07`, `OD-08`, `OD-09`, `OD-10`) remain **`PROPOSED_PENDING_INDEPENDENT_REVIEW`**.

---

## Summary Table

| Decision ID | Topic | Status | Blocking Gate |
|---|---|---|---|
| **OD-04** | Restricted Latent-State Model, Conditional Mask & HMAC-SHA256 Replay | `PROPOSED_PENDING_INDEPENDENT_REVIEW` | Phase 3C Implementation |
| **OD-07** | Normative Work Model, Certified Interval Solver & LP Reference | `PROPOSED_PENDING_INDEPENDENT_REVIEW` | Phase 3C Implementation |
| **OD-08** | Rational Threshold `1/20`, Weights `(1,2,4,8)`, Diagnostics & Sensitivity | `PROPOSED_PENDING_INDEPENDENT_REVIEW` | Phase 3C Implementation |
| **OD-09** | Complete Six-Action Transition Semantics & Event Precedence | `PROPOSED_PENDING_INDEPENDENT_REVIEW` | Phase 3C Implementation |
| **OD-10** | Research-Local Versioned Contracts & Status-Discriminated Payloads | `PROPOSED_PENDING_INDEPENDENT_REVIEW` | Phase 3C Implementation |

---

## OD-04 — Restricted Latent-State Model

- **Decision ID**: `OD-04`
- **Status**: `PROPOSED_PENDING_INDEPENDENT_REVIEW`
- **Existing Requirement**: `PHASE_3_OPEN_DECISIONS.md` §2 (`OD-04`), `P3-REQ-10`, `FOUNDATION_ACCEPTANCE_DECISION.md` §3.1 (`F01`).
- **Proposed Resolution**:
  - **Keyed Replay**: Single normative `HMAC-SHA256` construction with $\ge 256$-bit OS CSPRNG root $K_{\text{restricted}}$ (never derived from seed `42`, no secret generated now) and canonical ASCII JSON message `["safe-twin-oracle-v0.1", pairing_key, realization_index, domain, entity_id, sub_id, step_index, counter]` (`counter ∈ [0, 4095]`, `pairing_key = scenario_id` scoped to same-scenario baseline vs. intervention).
  - **Replica States & Conditional Mask**: Explicit states `{INACTIVE, BOOTING, USABLE, FAILED}`; `stopped` uses `INACTIVE` (restored cleanly on `START`); `degraded, m>=2` uses conditional i.i.d. `Bernoulli(60, 100)` rejection-sampled on `sub_id=0` until $\sum q < m$ (all-zero `FAILED` fleet permitted), conditionally independent of $\delta_i$ given `state_i` (two separate degradation mechanisms).
  - **Capacity Semantics**: Preserve $c_{i,\text{nom}} = C_i / (r_i + 1)$ during scale; upper bound $0 \le C_{i,\text{eff}}^{(u)}(t) \le \phi_i^{(u)}(t) \cdot m_i^{(u)}(t) \cdot c_{i,\text{nom}}$ (allowing scale-up above original $C_i$).
  - **Independent Shocks & Delays**: $\xi_i(t)$ non-persistent (applies to step $t$ only); delays independent across entities and actions; solver-only/structural fixtures separated from sampled profile.
- **Alternatives Considered**: (1) Deriving from seed `42` (rejected: violates security separation); (2) Forced replacement on degraded mask (rejected: distorts marginal failure probabilities); (3) Action-independent `environment_id` pairing (deferred: out of Phase 3C scope).
- **Mathematical Rationale**: Exact integer rejection sampling and entity-indexed streams guarantee deterministic replay and common random numbers for paired baseline/intervention evaluation.
- **Contract Compatibility**: Zero changes to `src/safe_twin/contracts/`; `RestrictedLatentState` carries actual bounded `exogenous_shocks` tensor + digest.
- **Scientific Limitations**: Priors (`0.95`, `0.60`, `0.02`, discrete grids) are uncalibrated synthetic choices.
- **Required Approval**: Independent review + Project-Lead approval of `SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.2.md` §2.
- **Verification Criteria**: Fixed nonsecret indexed-randomness vectors, conditional mask distribution checks, joint latent replay, and paired exogenous invariance.

---

## OD-07 — Mathematical Consequence Model

- **Decision ID**: `OD-07`
- **Status**: `PROPOSED_PENDING_INDEPENDENT_REVIEW`
- **Existing Requirement**: `PHASE_3_OPEN_DECISIONS.md` §2 (`OD-07`), `P3-REQ-11`.
- **Proposed Resolution**:
  - **One Normative Service Model**: $S_i^{(u)}(t) = \min(D_i, C_{i,\text{eff}}^{(u)}(t) \, g_i(\mathbf{a}^{*,(u)}(t)))$ [work units/s], $W_i^{(u)}(t) = S_i^{(u)}(t) \Delta t$ ($\Delta t = 1\text{ s}$), frozen resource universe $V$ (deleted services as zero-capacity tombstones with retained edges).
  - **Normative Finite Solver**: SCC condensation in reverse-topological order; outward-rounded binary64 interval arithmetic (`math.nextafter`); single-pass DAG evaluation; cyclic SCCs certified via exact-GFP-at-$\mathbf{b}$ check OR monotonic endpoint contraction ($\overline{L}_{\text{SCC}} < 1$, $K_{\max}=200$, $W_{\max}=50{,}000$), with uniform `UNRESOLVED_NUMERICAL` fallback when $\overline{L}_{\text{SCC}} \ge 1$ (without exact $\mathbf{b}$ equality) or budget exhausted.
  - **Consequence Enclosure**: Per-resource per-step gross clipping $[\max(0, \underline{W}_i^{(0)}(t) - \overline{W}_i^{(1)}(t)), \max(0, \overline{W}_i^{(0)}(t) - \underline{W}_i^{(1)}(t))]$; `ZERO_BASELINE_EXPOSURE` if $E_{\text{upper}}=0$; `UNRESOLVED_DENOMINATOR` if $E_{\text{lower}}=0 < E_{\text{upper}}$; width gate $c_{\text{upper}} - c_{\text{lower}} \le 10^{-4}$.
- **Alternatives Considered**: (1) Residual-only stopping (rejected: near-unit cyclic counterexample); (2) Power-map contraction (rejected: unnecessary complexity); (3) External LP solver dependency (rejected: violates dependency discipline; LP retained as mathematical reference).
- **Mathematical Rationale**: Knaster–Tarski guarantees GFP existence; outward-rounded interval contraction and monotonic endpoint propagation yield mathematically sound enclosures.
- **Contract Compatibility**: Outputs interval bounds `[c_true_lower, c_true_upper]` and status-discriminated results.
- **Scientific Limitations**: Instantaneous step equilibration, global-denominator dilution, no traffic conservation; Tarski's theorem proves existence only, not empirical validity.
- **Required Approval**: Independent mathematical review + Project-Lead approval of `SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.2.md` §3.
- **Verification Criteria**: All 25 fixtures (including corrected fixtures 5, 8, 9, 10, 11, 16, 17, 18 and new interval/rounding/budget fixtures) and independent DAG/LP reference checks.

---

## OD-08 — Harm Classification

- **Decision ID**: `OD-08`
- **Status**: `PROPOSED_PENDING_INDEPENDENT_REVIEW`
- **Existing Requirement**: `PHASE_3_OPEN_DECISIONS.md` §2 (`OD-08`), `P3-REQ-11`.
- **Proposed Resolution**: Exact rational threshold $\tau_{\text{harm}} = 1/20$ and criticality weights `(1, 2, 4, 8)`. `CERTIFIED_HARMFUL` when $c_{\text{lower}} \ge 1/20$ and width $\le 10^{-4}$; `CERTIFIED_NON_HARMFUL` when $c_{\text{upper}} < 1/20$ and width $\le 10^{-4}$; otherwise `UNRESOLVED_NUMERICAL` (no $10^{-9}$ tolerance override). Diagnostics report weighted/unweighted target & non-target loss, signed net loss, shortfalls, critical-service loss, and `definitely_affected_ids` / `possibly_affected_ids`.
- **Alternatives Considered**: (1) Binary64 `0.05` comparison (rejected: `float(0.05) > 1/20` misclassifies exact `3000/60000`); (2) Causal "direct/downstream" labels (rejected: target loss can include cyclic feedback).
- **Mathematical Rationale**: Exact rational comparison and interval separation prevent floating-point boundary flips.
- **Contract Compatibility**: Uses `OracleOutcomeStatus` and nullable `harm_label: bool | None`.
- **Scientific Limitations**: Threshold `1/20` and weights `(1,2,4,8)` are uncalibrated synthetic proposals; sensitivity analysis mandatory.
- **Required Approval**: Independent review + Project-Lead approval of `SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.2.md` §4.
- **Verification Criteria**: Rational boundary fixture (`3000/60000`), straddling interval fixture, conditional outcome-rate denominators, and preregistered sensitivity variants.

---

## OD-09 — Action Intervention Semantics

- **Decision ID**: `OD-09`
- **Status**: `PROPOSED_PENDING_INDEPENDENT_REVIEW`
- **Existing Requirement**: `PHASE_3_OPEN_DECISIONS.md` §2 (`OD-09`), `SAFE_TWIN_PHASE_3A_R1_GENERATOR_SPEC_v0.3.md` §6.
- **Proposed Resolution**: Explicit Oracle support profile (separating source-valid, generator-supported, Oracle-supported, and fixture-only inputs); complete normative transition table across all 6 actions and `{running, degraded, stopped}`; deterministic event precedence table (`t=0` to `t=29`, `t=30` contributes zero work, per-duration `ceil`, rolling recovery before next shutdown).
- **Alternatives Considered**: (1) `DELETE_SERVICE` on `high` allowed without confirmation (reconciled: both `high` and `critical` or static inbound dependents require `confirm_cascade=True`); (2) Assuming `m-1` usable replicas in rolling restart (rejected: previously `FAILED` replicas remain `FAILED` until their turn).
- **Mathematical Rationale**: Every action/state/parameter combination yields a unique, reproducible trajectory.
- **Contract Compatibility**: Matches `src/safe_twin/contracts/actions.py` discriminators.
- **Scientific Limitations**: Sequential per-replica boot and constant delays abstract away real orchestration dynamics.
- **Required Approval**: Independent review + Project-Lead approval of `SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.2.md` §5.
- **Verification Criteria**: Complete 6-action $\times$ 3-state matrix tests, rolling tie-breaking, scale-up/zero-scale, and `DELETE_SERVICE` refusal without fictitious trajectory.

---

## OD-10 — Versioned Oracle Contracts

- **Decision ID**: `OD-10`
- **Status**: `PROPOSED_PENDING_INDEPENDENT_REVIEW`
- **Existing Requirement**: `PHASE_3_OPEN_DECISIONS.md` §2 (`OD-10`), `FOUNDATION_ACCEPTANCE_DECISION.md` §3 (`F05`) & §4 (`oracle_scenario.py` coverage).
- **Proposed Resolution**: Research-local `ResearchVersionedContractModel` base (avoiding `src/safe_twin/contracts/_common.py` `scan_forbidden_keys` conflict); status-discriminated `OracleEvaluationResult` with strict precedence (`INVALID_INPUT` > `UNSUPPORTED_INPUT` > `REFUSED_POLICY` > `ZERO_BASELINE_EXPOSURE` > `UNRESOLVED_DENOMINATOR` > `UNRESOLVED_NUMERICAL` > `CERTIFIED_*`); actual bounded `exogenous_shocks` tensor + digest; complete binding of canonical public/latent/result bytes and `restricted_root_id`; parallel contract + legacy adapter preserving `OracleScenario` untouched.
- **Alternatives Considered**: (1) Inheriting public `VersionedContractModel` (rejected: public forbidden-key guard rejects `latent_state` and `harm_label`); (2) Weakening production guard (rejected: violates safety boundary).
- **Mathematical Rationale**: Status discrimination eliminates fictitious `c_true`/`harm_label`/`intervention` fields on refused/unsupported/unresolved outcomes.
- **Contract Compatibility**: Zero production contract changes; `OracleScenario` preserved with explicit future adapter.
- **Scientific Limitations**: Inherits 500-resource / 2000-edge / 100,000-visit bounds.
- **Required Approval**: Independent review + Project-Lead approval of `SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.2.md` §6.
- **Verification Criteria**: Status-discriminated schema tests, unchecked-model rejection, worst-case byte/visit preflight tests, digest tamper checks, legacy adapter tests, and `>= 90%` branch coverage.
