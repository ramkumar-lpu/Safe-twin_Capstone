# SAFE-TWIN — Phase 3C Scientific Decision Register v0.8

> **Date**: 2026-12-01  
> **Specification**: [SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.8.md](./SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.8.md)  
> **Verification Plan**: [PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.8.md](./PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.8.md)  
> **Accepted Phase 3B Checkpoint**: `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`  
> **Supersedes (for review)**: `docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.7.md` (`v0.1`–`v0.7` preserved unmodified)  
> **Global Status**: All five Phase 3C decisions (`OD-04`, `OD-07`, `OD-08`, `OD-09`, `OD-10`) and the numerical budget / unresolved-outcome tradeoff remain **`PROPOSED_PENDING_INDEPENDENT_REVIEW`**.

---

## Project-Lead Decision Summary Table

*(Scientific approval is distinct from Phase 3C implementation authorization. Raw SHA-256 bindings for `v0.8` deliverables are recorded in [PHASE_3C_V08_CORRECTION_REPORT.md](./PHASE_3C_V08_CORRECTION_REPORT.md) without circular self-reference.)*

| Decision ID | Exact Scientific Choice Requiring Approval | Status |
|---|---|---|
| **OD-04** | `HMAC-SHA256` (`safe-twin-oracle-replay-v0.1`, `32`-byte OS CSPRNG $K_{\text{restricted}}$, never derived from seed `42`); restored `randbelow`/`weighted`/`bernoulli`/`choose` exact transforms; full canonical deterministic replay comparison for external latent data; `scenario_id` pairing; conditional `degraded` mask ($0.6^k 0.4^{m-k}/(1-0.6^m)$); independent $\delta_i$, delays, sensitivities, and $n \times 30$ shocks; preserved $c_{i,\text{nom}}$ scale-up bound. | `PROPOSED_PENDING_INDEPENDENT_REVIEW` |
| **OD-07** | $N=30$ discrete 1s steps; optimistic GFP convention; $S_i = \min(D_i, C_{\text{eff},i} g_i)$; IEEE-754 binary64 primitive endpoint table & proof-flag transfer (`z`/`o` invariants on input/construction/read, exact scalar lifts); explicit `F_lower`/`F_upper` maps, `L_SCC` definition, and immediate shortcut return; fixed 3-sweep scalar cyclic kernel (`u_old <- u_new`, `x_old <- x_new`, `l_cert <= u_new`, `e <= R/down(1-L)`, `Fraction` `10^-10` stop, $K_{\max}=200$); shared pre-capped display (`[0,0]` `z=T`, `[1,1]` `o=T`, else widened `z=F,o=F`). | `PROPOSED_PENDING_INDEPENDENT_REVIEW` |
| **Budget Tradeoff** | $K_{\max}=200$, $W_{\max}=50{,}000$ charged $F$-rows per `(scenario_id, realization_index)` across both worlds and 30 steps (no optional evaluation caching), and consequence width $\le 1/10{,}000$ (accepting `UNRESOLVED_NUMERICAL` on budget exhaustion). | `PROPOSED_PENDING_INDEPENDENT_REVIEW` |
| **OD-08** | Exact rational threshold $\tau_{\text{harm}} = 1/20$, criticality weights `(1, 2, 4, 8)`, exact `Fraction` decision certificate (`20*N_lo >= E_hi` vs `20*N_hi < E_lo`, width `<= 1/10000`, persisted binary64 endpoints, parent cross-validated on certified and unresolved endpoints), canonical `(resource_id, t)` directed-summand reduction (`O`, `W`, `shortfall`, `G`, `S`, per-resource `gross_loss`/`baseline_completed_work`), `N = add(weighted_target_loss, weighted_non_target_loss)`, disjoint sorted affected partition, exhaustive 9-leaf/4-aggregate ledger, and sensitivity variants. | `PROPOSED_PENDING_INDEPENDENT_REVIEW` |
| **OD-09** | Narrow indexed Phase 3B admission from raw external bytes (`raw_public_sidecar` `1..65,536` bytes + `research_json_bytes`, combined `<= 1 MiB`, caller `expected_index`/`expected_realization_index`, Stage 4 `restricted_context_provider`) + six concrete bounded sterile fixture unions (`FixtureEdgeRecord` admitting `[0,1]` incl. `0.9999`, C2 grouped `TransitionEventSummary` `<= 200` with `truncated=false` from first three §6 classes, C2 `ReplayStepOutput` with `op_index`/`cursor_before`/`cursor_after`/`failing_op_index`/`final_counter`, pinned Fixture 23 primitive word-sequence witness `0,0,60,0` + `4,092` zeros, `ChargedRowIdentity` with `world=fixture, step=0`, Edit 3 structural replay output reservation); 6-action $\times$ 3-state transitions; 5-stage precedence; `DELETE_SERVICE` refusal. | `PROPOSED_PENDING_INDEPENDENT_REVIEW` |
| **OD-10** | Research-local `ResearchVersionedContractModel` (`schema_version: Literal["1.0.0"]` required everywhere, `PublicReleaseMetadata`, `7,244` JSON input visits / `9,334` joint visits incl. sidecar parse + `<= 65,536`-byte sidecar, `3,629` result visits); 8-stage evaluation path; B2 single parent validator & status/evidence invariants across all 11 outcome/error paths (`INVALID_AUXILIARY_LATENT` Stage 4 subreason, Edit 1 `OracleUnresolvedNumericalResult` non-null `partial_diagnostics`/`certificate_endpoints` iff `consequence` + width/threshold reason); whole-variant `canonical_result_sha256` on all post-replay normal results; lossless-only legacy `OracleScenario` adapter (proved exact quotient + binary64 representable). | `PROPOSED_PENDING_INDEPENDENT_REVIEW` |

---

## Traceability Summary (`v0.8`)

- **OD-04**: `Spec v0.8` §3 (`OT-03`, `OT-04`). Zero production contract changes.
- **OD-07 & Budget Tradeoff**: `Spec v0.8` §§4–5 (`OT-01`, `OT-02`). No LP/arbitrary-precision runtime solver dependencies.
- **OD-08**: `Spec v0.8` §§5.3, 9 (`OT-01`, `OT-09`). Model-form sensitivity preregistration gated before downstream use.
- **OD-09**: `Spec v0.8` §§2, 6 (`OT-05`). Compatible with `src/safe_twin/contracts/actions.py`.
- **OD-10**: `Spec v0.8` §§7–8 (`OT-06`, `OT-07`). Preserves `src/safe_twin/contracts/` and `OracleScenario` untouched.
