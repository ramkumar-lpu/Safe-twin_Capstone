# SAFE-TWIN — Phase 3C Scientific Decision Register v0.5

> **Date**: 2026-12-01  
> **Specification**: [SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.5.md](./SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.5.md)  
> **Accepted Phase 3B Checkpoint**: `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`  
> **Supersedes (for review)**: `docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.4.md` (`v0.1`–`v0.4` preserved unmodified)  
> **Global Status**: All five Phase 3C decisions (`OD-04`, `OD-07`, `OD-08`, `OD-09`, `OD-10`) and the numerical budget tradeoff remain **`PROPOSED_PENDING_INDEPENDENT_REVIEW`**.

---

## Project-Lead Decision Summary Table

*(Scientific approval is distinct from Phase 3C implementation authorization.)*

| Decision ID | Exact Scientific Choice Requiring Approval | Status |
|---|---|---|
| **OD-04** | `HMAC-SHA256` (`safe-twin-oracle-replay-v0.1`, `32`-byte OS CSPRNG $K_{\text{restricted}}$, never derived from seed `42`); restored `randbelow`/`weighted`/`bernoulli`/`choose` exact transforms; full canonical deterministic replay comparison for external latent data; `scenario_id` pairing; conditional `degraded` mask ($0.6^k 0.4^{m-k}/(1-0.6^m)$); independent $\delta_i$, delays, sensitivities, and $n \times 30$ shocks; preserved $c_{i,\text{nom}}$ scale-up bound. | `PROPOSED_PENDING_INDEPENDENT_REVIEW` |
| **OD-07** | $N=30$ discrete 1s steps; optimistic GFP convention; $S_i = \min(D_i, C_{\text{eff},i} g_i)$; IEEE-754 binary64 primitive endpoint table & proof-flag transfer (`is_exact_zero`/`is_exact_one`/work-identity proofs); explicit lower/upper SCC maps & shortcut; fixed 3-sweep scalar cyclic kernel ($e \le R/\text{down}(1-L)$, `Fraction` `10^-10` stop, $K_{\max}=200$); safe pre-capped display function (`N_hi >= E_lo -> 1.0`); normalized gross incremental loss. | `PROPOSED_PENDING_INDEPENDENT_REVIEW` |
| **Budget Tradeoff** | $K_{\max}=200$, $W_{\max}=50{,}000$ charged $F$-rows per `(scenario_id, realization_index)` across both worlds and 30 steps (no optional evaluation caching), and consequence width $\le 1/10{,}000$ (accepting `UNRESOLVED_NUMERICAL` on budget exhaustion). | `PROPOSED_PENDING_INDEPENDENT_REVIEW` |
| **OD-08** | Exact rational threshold $\tau_{\text{harm}} = 1/20$, criticality weights `(1, 2, 4, 8)`, exact `Fraction` decision certificate (`20*N_lo >= E_hi` vs `20*N_hi < E_lo`, width `<= 1/10000`, persisted binary64 endpoints, cross-validated against partitions & `baseline.weighted_exposure`), canonical `(resource_id, t)` reduction, `total_offered_work` interval, `signed_net_loss`/`unweighted_signed_net_loss`, disjoint sorted affected partition, exhaustive 9-leaf/4-aggregate ledger, and sensitivity variants. | `PROPOSED_PENDING_INDEPENDENT_REVIEW` |
| **OD-09** | Narrow indexed Phase 3B admission (`RawPublicRecordEnvelope` with exact raw canonical JSONL + LF, `5..50` nodes, `<=98` edges, `r ∈ [0,4]`, `30` steps, exact float `capacity_factor`) + six concrete bounded sterile fixture variants (`start_delay_s >= 1`, `provision_delay_s >= 1`, `drain_delay_s >= 0`, `stopped` `INACTIVE` slots); 6-action $\times$ 3-state transitions; 5-stage event precedence; corrected saturation; `DELETE_SERVICE` refusal. | `PROPOSED_PENDING_INDEPENDENT_REVIEW` |
| **OD-10** | Research-local `ResearchVersionedContractModel` (`schema_version: Literal["1.0.0"]` required everywhere, analytical max `7,241` input / `3,627` result visits); 8-stage evaluation path; status-discriminated `OracleEvaluationResult` union + typed `OracleIngressError`/`OracleReplayError`; acyclic digest preimages (`ShockTensor`, `RestrictedLatentRecord`, `OracleEvaluationResult` on all post-replay normal results, fixtures); parallel contract + lossless-only legacy `OracleScenario` adapter (proved exact quotient + binary64 representable). | `PROPOSED_PENDING_INDEPENDENT_REVIEW` |

---

## Traceability Summary (`v0.5`)

- **OD-04**: `Spec v0.5` §3 (`OT-03`, `OT-04`). Zero production contract changes.
- **OD-07 & Budget Tradeoff**: `Spec v0.5` §§4–5 (`OT-01`, `OT-02`). No LP/arbitrary-precision runtime solver dependencies.
- **OD-08**: `Spec v0.5` §§5.3, 9 (`OT-01`, `OT-09`). Model-form sensitivity preregistration gated before downstream use.
- **OD-09**: `Spec v0.5` §§2, 6 (`OT-05`). Compatible with `src/safe_twin/contracts/actions.py`.
- **OD-10**: `Spec v0.5` §§7–8 (`OT-06`, `OT-07`). Preserves `src/safe_twin/contracts/` and `OracleScenario` untouched.
