# SAFE-TWIN — Phase 3C v0.2 Specification Correction Report

> **Date**: 2026-12-01  
> **Verdict**: `PHASE_3C_V02_READY_FOR_INDEPENDENT_REVIEW` (Phase 3C Implementation **BLOCKED**)  
> **Accepted Phase 3B Checkpoint**: `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`  
> **Accepted 129-File Fingerprint**: `bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3`  
> **Controlling Review**: [CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.1.md](./audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.1.md) (preserved unmodified)

---

## 1. Revised Deliverables (`v0.2`)

All `v0.1` documents and historical audits remain preserved unmodified:
1. [SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.2.md](./SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.2.md)
2. [PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.2.md](./PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.2.md)
3. [PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.2.md](./PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.2.md)
4. [PHASE_3C_V02_CORRECTION_REPORT.md](./PHASE_3C_V02_CORRECTION_REPORT.md) (this report)
5. [PROGRESS.md](./PROGRESS.md) (updated for `v0.2` specification revision only)

---

## 2. C01–C07 Correction Matrix

*(Note: No finding is marked independently `CLOSED`; all await independent review.)*

| Finding & Status | Original Finding | Exact Correction | Revised Section | Mathematical Justification | Remaining Limitation | Independent Verification Criterion |
|---|---|---|---|---|---|---|
| **C01** `CORRECTED_PENDING_INDEPENDENT_REVIEW` | Numerical certification incomplete; residual-only/ambiguous cyclic policy. | Specified one finite solver: Tarjan SCC condensation, outward-rounded `nextafter` interval arithmetic, exact-GFP-at-$\mathbf{b}$ check, monotonic endpoint contraction ($\overline{L}_{\text{SCC}} < 1, K_{\max}=200, W_{\max}=50{,}000$), uniform `UNRESOLVED_NUMERICAL` for $\overline{L}_{\text{SCC}} \ge 1$, and LP dominance/maximality proof without solver dependency. | `Spec v0.2` §3.2; `Register v0.2` OD-07 | Monotone operator theory + geometric contraction bound $\frac{\overline{L}}{1-\overline{L}}\Delta^{(k)}$ with outward rounding bounds true GFP error. | Unit-bound SCCs without $F(\mathbf{b})=\mathbf{b}$ return `UNRESOLVED_NUMERICAL`. | `OT-01`, `OT-02` (25 fixtures, DAG reference, exact small cyclic optima, budget exhaustion). |
| **C02** `CORRECTED_PENDING_INDEPENDENT_REVIEW` | Unit-cycle fixture 8 wrong; contradictory product/min rate formulas; clipping/exposure edge cases. | Corrected Fixture 8 ($b=(0.5,1), s=1 \implies$ exact $(0,0)$, solver returns `UNRESOLVED_NUMERICAL`), Fixtures 9–10, 5, 11, 16–18; adopted single minimum served-rate equation $S_i^{(u)}(t)=\min(D_i, C_{\text{eff},i}^{(u)}(t)g_i(\mathbf{a}^{*,(u)}(t)))$, $\Delta t=1\text{ s}$, frozen universe $V$, per-resource/per-step gross clipping, $E_{\text{upper}}=0 \to \text{ZERO\_BASELINE\_EXPOSURE}$, $E_{\text{lower}}=0<E_{\text{upper}} \to \text{UNRESOLVED\_DENOMINATOR}$, width $\le 10^{-4}$. | `Spec v0.2` §§3.1, 3.3, 8 | Eliminates double-counting and division-by-zero; outward interval subtraction encloses gross loss without masking harm. | Global denominator dilution and no traffic conservation across edges. | `OT-01` (Fixtures 1–25, rounding/exposure/interval fixtures). |
| **C03** `CORRECTED_PENDING_INDEPENDENT_REVIEW` | Ambiguous HMAC/SHA-256 replay, degraded mask law, and scale-up capacity bound. | Selected HMAC-SHA256 exclusively with $\ge 256$-bit CSPRNG $K_{\text{restricted}}$ (never derived from seed 42), exact 8-field JSON message, `scenario_id` pairing scope, conditional i.i.d. rejection-sampled degraded mask ($\sum q < m$, independent of $\delta_i$ given `state`), replica states `{INACTIVE,BOOTING,USABLE,FAILED}`, and corrected bound $\phi_i m_i c_{\text{nom}}$. | `Spec v0.2` §2; `Register v0.2` OD-04 | Exact integer rejection sampling and entity/step indexing guarantee CRN pairing for same-scenario baseline vs intervention. | Cross-action pairing across different actions on one environment is out of Phase 3C scope; priors uncalibrated. | `OT-03`, `OT-04` (nonsecret fixed vectors, conditional mask checks, paired invariance). |
| **C04** `CORRECTED_PENDING_INDEPENDENT_REVIEW` | Action transitions incomplete; rolling/delete/timing ambiguities; Fixture 18 placeholder. | Defined explicit Oracle support profile, complete 6-action $\times$ 3-state transition table, deterministic 4-stage event precedence table (`t=0..29`, `t=30` zero work, per-duration `ceil`, rolling tie-breaking, `DELETE_SERVICE` refusal for `high`/`critical` or static dependents), and 6 worked action trajectories (`18a`–`18f`). | `Spec v0.2` §§5, 8 (18a–18f); `Register v0.2` OD-09 | Unambiguously maps every `(state, action, params, latent)` tuple to a unique trajectory. | Constant delays and sequential rolling boot abstract away real orchestrator dynamics. | `OT-05` (full 6-action $\times$ 3-state matrix, rolling ties, refusal without trajectory). |
| **C05** `CORRECTED_PENDING_INDEPENDENT_REVIEW` | `VersionedContractModel` conflicts with public forbidden-key guard; missing fields/statuses/shock tensor. | Defined research-local `ResearchVersionedContractModel`, 8 status-discriminated `OracleOutcomeStatus` variants with precedence, bounded `exogenous_shocks` tensor + digest, full byte/digest/root-id bindings, bounded preflight, and parallel `OracleEvaluationResult` + legacy `OracleScenario` adapter. | `Spec v0.2` §6; `Register v0.2` OD-10 | Status discrimination prevents fictitious `c_true`/`harm_label`/`intervention` payloads; research base preserves production guards. | Inherits 500-resource / 2000-edge / 100,000-visit caps. | `OT-06`, `OT-07` (status precedence, tamper checks, worst-case preflight, adapter). |
| **C06** `CORRECTED_PENDING_INDEPENDENT_REVIEW` | Binary64 `0.05` vs `10^-9` tolerance, "direct/downstream" mislabeling, missing sensitivity & denominators. | Adopted exact rational threshold `1/20`, removed `10^-9` tolerance override, relabeled `target_loss` / `non_target_loss` (weighted/unweighted) + `definitely_affected_ids` / `possibly_affected_ids`, disclosed dilution, and specified threshold/weight/model-form sensitivity and conditional outcome-rate denominators. | `Spec v0.2` §4; `Register v0.2` OD-08 | Exact rational comparison avoids binary64 `0.05` boundary errors; interval membership separates definite from possible impact. | Threshold `1/20` and weights `(1,2,4,8)` remain uncalibrated synthetic proposals. | `OT-01` (Fixture 19), `OT-09` (sensitivity & denominator reporting). |
| **C07** `CORRECTED_PENDING_INDEPENDENT_REVIEW` | Linear Oracle-to-engine arrow and unqualified theorem/model claims. | Replaced linear diagram with two branches from immutable public bytes joining only offline; separated `F01` record invariance from membership/selection leakage; retained `F12` runtime isolation; qualified Knaster–Tarski existence vs empirical validity and model-form circularity. | `Spec v0.2` §§1, 7 | Clarifies zero online path for Oracle/latent/selection artifacts and avoids overclaiming mathematical theorems. | Runtime `F12` and dataset `F01` remain open until Phase 3D/3E. | `OT-08` (import/AST/invariance checks; `F12` at 3E). |

---

## 3. Project-Lead Approval Table (All `PROPOSED_PENDING_INDEPENDENT_REVIEW`)

| Decision ID | Exact Scientific Choice Requiring Approval | Status |
|---|---|---|
| **OD-04** | `HMAC-SHA256` with $\ge 256$-bit $K_{\text{restricted}}$; `scenario_id` pairing; conditional i.i.d. degraded mask + independent $\delta_i$ mechanism; discrete delay/sensitivity/shock priors; preserved $c_{i,\text{nom}}$ scale-up bound. | `PROPOSED_PENDING_INDEPENDENT_REVIEW` |
| **OD-07** | $N=30$ discrete steps; $F_i(\mathbf{a}) = b_i g_i(\mathbf{a})$ GFP optimistic equilibrium; $S_i = \min(D_i, C_{\text{eff},i} g_i)$; outward-rounded interval solver ($\overline{L}_{\text{SCC}}<1$, $K_{\max}=200, W_{\max}=50{,}000$, width $\le 10^{-4}$, `UNRESOLVED_NUMERICAL` fallback); normalized gross loss. | `PROPOSED_PENDING_INDEPENDENT_REVIEW` |
| **OD-08** | Exact rational threshold $\tau_{\text{harm}} = 1/20$, criticality weights `(1, 2, 4, 8)`, interval classification without tolerance override, target/non-target & definite/possible diagnostics, conditional denominators. | `PROPOSED_PENDING_INDEPENDENT_REVIEW` |
| **OD-09** | Oracle support profile, 6-action $\times$ 3-state transition semantics, 4-stage event precedence, `DELETE_SERVICE` static-dependent/`high`/`critical` refusal rule. | `PROPOSED_PENDING_INDEPENDENT_REVIEW` |
| **OD-10** | Research-local `ResearchVersionedContractModel`, 8-status `OracleEvaluationResult`, bounded `exogenous_shocks` tensor, parallel contract + legacy `OracleScenario` adapter. | `PROPOSED_PENDING_INDEPENDENT_REVIEW` |

---

## 4. Preserved Baseline & Blockers

Effective `0.2.2`, proposed `0.2.3-proposed`, `A001` `proposed_not_accepted`, Mode B `pending_prompt_2_mode_b`, `benchmark_freeze` hashes `null`, `is_production_eligible: false`, disabled execution, Phase 3B generator (`v0.3`, seed `42`, `1000` candidates, `3ac1cd9f...`, `ac99262c...`), and all deferred obligations (`F09`, global `F10`, `OD-06`, `F01`, `F12`) remain preserved. **Phase 3C implementation remains BLOCKED.**
