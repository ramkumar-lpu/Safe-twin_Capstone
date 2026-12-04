# SAFE-TWIN — Phase 3C Scientific Decision Register v0.3

> **Date**: 2026-12-01  
> **Specification**: [SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.3.md](./SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.3.md)  
> **Accepted Phase 3B Checkpoint**: `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`  
> **Supersedes (for review)**: `docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.2.md` (`v0.1` and `v0.2` preserved unmodified)  
> **Global Status**: All five Phase 3C decisions (`OD-04`, `OD-07`, `OD-08`, `OD-09`, `OD-10`) and the numerical budget tradeoff remain **`PROPOSED_PENDING_INDEPENDENT_REVIEW`**.

---

## Project-Lead Decision Summary Table

*(Scientific approval of these choices is distinct from Phase 3C implementation authorization.)*

| Decision ID | Exact Scientific Choice Requiring Approval | Status |
|---|---|---|
| **OD-04** | `HMAC-SHA256` with `32`-byte OS CSPRNG $K_{\text{restricted}}$ (never derived from seed `42`, `restricted_root_id` kept restricted); 8-field canonical JSON message; `scenario_id` pairing scoped to same-scenario baseline vs. intervention; stable replica slots `{INACTIVE, BOOTING, USABLE, FAILED}`; conditional i.i.d. `degraded, m>=2` mask ($0.6^k 0.4^{m-k}/(1-0.6^m)$, all-zero permitted, independent of $\delta_i$ given `state`); discrete delay/sensitivity/shock priors; preserved $c_{i,\text{nom}}$ scale-up bound $\phi_i m_i c_{i,\text{nom}}$. | `PROPOSED_PENDING_INDEPENDENT_REVIEW` |
| **OD-07** | $N=30$ discrete 1s steps; $F_i(\mathbf{a}) = b_i g_i(\mathbf{a})$ optimistic GFP convention; $S_i = \min(D_i, C_{\text{eff},i} g_i)$; IEEE-754 binary64 per-primitive outward interval arithmetic (`nextafter`), proof-preserving exact `0`/`1`, Tarjan SCC reverse-topological order, exact-GFP-at-$\mathbf{b}$ shortcut, sound residual lower-bound certificate ($e \le R/\text{down}(1-L)$, $\rho \le 10^{-10}$, $K_{\max}=200$), uniform `UNRESOLVED_NUMERICAL` on $\overline{L}_{\text{SCC}} \ge 1$ without exact $\mathbf{b}$ equality, and normalized gross incremental loss with `ZERO_BASELINE_EXPOSURE` / `UNRESOLVED_DENOMINATOR`. | `PROPOSED_PENDING_INDEPENDENT_REVIEW` |
| **Budget Tradeoff** | $K_{\max}=200$, $W_{\max}=50{,}000$ charged $F$-rows per `(scenario_id, realization_index)` across both worlds and 30 steps, and consequence width $\le 1/10{,}000$ (accepting `UNRESOLVED_NUMERICAL` when complex cyclic graphs exhaust $W_{\max}$). | `PROPOSED_PENDING_INDEPENDENT_REVIEW` |
| **OD-08** | Exact rational threshold $\tau_{\text{harm}} = 1/20$, criticality weights `(1, 2, 4, 8)`, pre-division `Fraction` decision certificate ($20 N_{\text{lower}} \ge E_{\text{upper}}$ vs $20 N_{\text{upper}} < E_{\text{lower}}$) + width $\le 1/10{,}000$, canonical `target` + `non_target` partition reconciliation, disjoint sorted affected categories, conditional denominator ledger, and preregistered sensitivity variants. | `PROPOSED_PENDING_INDEPENDENT_REVIEW` |
| **OD-09** | Narrow Phase 3B indexed admission (`5..50` nodes, `<= 98` edges, `r ∈ [0,4]`, `30` steps, exact `float` `capacity_factor`) + separate bounded fixture interface; 6-action $\times$ 3-state transition table; 5-stage deterministic event precedence (`(step, event_class, resource_id, replica_slot)`); corrected saturation $D \le C_{\text{eff}} g$; `DELETE_SERVICE` refusal for `high`/`critical` or static inbound dependents. | `PROPOSED_PENDING_INDEPENDENT_REVIEW` |
| **OD-10** | Research-local `ResearchVersionedContractModel` (public `VersionedContractModel` and forbidden-key guard untouched); 8-stage baseline-first evaluation; 8-status discriminated `OracleEvaluationResult` (`INVALID_INPUT` typed ingress failure, no fictitious payloads); actual bounded $n \times 30$ `exogenous_shocks` tensor; full canonical digest bindings; parallel contract + explicit legacy `OracleScenario` adapter. | `PROPOSED_PENDING_INDEPENDENT_REVIEW` |

---

## Detailed Decision Records

### OD-04 — Restricted Latent-State Model & Replay
- **Existing Requirement**: `PHASE_3_OPEN_DECISIONS.md` (`OD-04`), `P3-REQ-10`, `F01`.
- **Proposed Resolution**: `Spec v0.3` §3 (`safe-twin-oracle-replay-v0.1`, 32-byte $K_{\text{restricted}}$, 8-field JSON message, cursor per prefix with `4096` exhaustion, conditional mask + independent $\delta_i$, $n \times 30$ shock tensor).
- **Alternatives Considered**: Seed-42 derivation (rejected: security violation); forced-replacement mask (rejected: distorts marginal probabilities); cross-action `environment_id` pairing (deferred out of Phase 3C).
- **Mathematical Rationale**: Domain-separated HMAC-SHA256 + exact integer rejection sampling ensures reproducible CRN pairing for same-scenario baseline vs. intervention.
- **Contract Compatibility**: Zero production contract edits; `RestrictedLatentState` carries actual shock tensor + digest.
- **Scientific Limitations**: Priors (`0.95`, `0.60`, `0.02`, discrete grids) are uncalibrated synthetic choices.
- **Required Approval & Verification**: Independent review + Project-Lead approval; `OT-03`, `OT-04`.

### OD-07 — Mathematical Consequence Model & Numerical Certification
- **Existing Requirement**: `PHASE_3_OPEN_DECISIONS.md` (`OD-07`), `P3-REQ-11`.
- **Proposed Resolution**: `Spec v0.3` §4 (per-primitive outward intervals, `is_exact_zero`/`is_exact_one`, SCC condensation, sound residual certificate $e \le R/\text{down}(1-L)$, exact-GFP-at-$\mathbf{b}$ shortcut, $W_{\max}=50{,}000$, $S_i=\min(D_i, C_{\text{eff},i} g_i)$, pre-division `Fraction` certificate).
- **Alternatives Considered**: Residual-only stopping (rejected: near-unit cyclic counterexample); power-map contraction (rejected: unnecessary complexity); LP solver dependency (rejected: dependency discipline).
- **Mathematical Rationale**: Triangle inequality + Knaster–Tarski GFP dominance + outward rounding yield rigorous enclosures without arbitrary-precision runtime overhead.
- **Contract Compatibility**: Emits both displayed binary64 enclosure and authoritative `decision_certificate`.
- **Scientific Limitations**: Instantaneous step equilibration, global-denominator dilution, no traffic conservation; Tarski proves existence only.
- **Required Approval & Verification**: Independent review + Project-Lead approval (including $K_{\max}/W_{\max}/\text{width}$ budget tradeoff); `OT-01`, `OT-02`.

### OD-08 — Harm Classification, Diagnostics & Sensitivity
- **Existing Requirement**: `PHASE_3_OPEN_DECISIONS.md` (`OD-08`), `P3-REQ-11`.
- **Proposed Resolution**: `Spec v0.3` §§4.5, 7 (exact rational `1/20`, weights `(1,2,4,8)`, canonical `target`+`non_target` partition sum, disjoint affected sets, 11-bucket denominator ledger, sensitivity variants).
- **Alternatives Considered**: Float `0.05` comparison or `10^-9` tolerance (rejected: boundary misclassifications); causal "direct/downstream" labels (rejected: cyclic feedback).
- **Mathematical Rationale**: Pre-division `Fraction` cross-multiplication eliminates binary64 `0.05` bin-boundary artifacts.
- **Contract Compatibility**: Uses status-discriminated `OracleEvaluationResult` and nullable `harm_label: bool | None`.
- **Scientific Limitations**: `1/20` and `(1,2,4,8)` are uncalibrated synthetic proposals; model-form sensitivity preregistration gated before downstream use.
- **Required Approval & Verification**: Independent review + Project-Lead approval; `OT-01`, `OT-09`.

### OD-09 — Narrow Admission & Six-Action Semantics
- **Existing Requirement**: `PHASE_3_OPEN_DECISIONS.md` (`OD-09`), `v0.3` generator §6.
- **Proposed Resolution**: `Spec v0.3` §§2, 5 (narrow Phase 3B indexed admission + separate fixture route; 6-action $\times$ 3-state table; 5-stage precedence; corrected saturation $D \le C_{\text{eff}} g$; `DELETE_SERVICE` refusal rule).
- **Alternatives Considered**: Broad `500`-node/`1,001`-replica admission (rejected: exceeds `100,000`-visit preflight); $D \le C_{\text{eff}}$ saturation claim (rejected: audit counterexample).
- **Mathematical Rationale**: Unambiguously defines every trajectory and prevents out-of-profile intake conflicts.
- **Contract Compatibility**: Matches `src/safe_twin/contracts/actions.py` discriminators.
- **Scientific Limitations**: Constant delays and sequential rolling boot abstract away real orchestration.
- **Required Approval & Verification**: Independent review + Project-Lead approval; `OT-05`.

### OD-10 — Research-Local Versioned Contracts
- **Existing Requirement**: `PHASE_3_OPEN_DECISIONS.md` (`OD-10`), `F05`, `oracle_scenario.py` coverage backlog.
- **Proposed Resolution**: `Spec v0.3` §6 (`ResearchVersionedContractModel`, 8-stage baseline-first evaluation, 8-status discriminated union, bounded joint intake $\le 100{,}000$ visits, full digest bindings, parallel contract + legacy `OracleScenario` adapter).
- **Alternatives Considered**: Inheriting public `VersionedContractModel` (rejected: forbidden-key guard conflict); mutating `OracleScenario` directly (rejected: breaks legacy compatibility).
- **Mathematical Rationale**: Baseline-first stages and status discrimination eliminate uncomputed predicates and fictitious payloads.
- **Contract Compatibility**: Zero production contract changes; `OracleScenario` preserved.
- **Scientific Limitations**: Bounded to Phase 3B indexed envelope (`n <= 50, |E| <= 98`).
- **Required Approval & Verification**: Independent review + Project-Lead approval; `OT-06`, `OT-07`, `>= 90%` branch coverage.
