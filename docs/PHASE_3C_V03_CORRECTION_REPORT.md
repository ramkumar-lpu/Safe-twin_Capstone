# SAFE-TWIN — Phase 3C v0.3 Focused Specification Correction Report

> **Date**: 2026-12-01  
> **Verdict**: `PHASE_3C_V03_READY_FOR_INDEPENDENT_REVIEW` (Phase 3C Implementation **BLOCKED**)  
> **Accepted Phase 3B Checkpoint**: `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`  
> **Accepted 129-File Fingerprint**: `bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3`  
> **Controlling Review**: [CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.2.md](./audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.2.md) (preserved unmodified)

---

## 1. Deliverables (`v0.3`)

All `v0.1`, `v0.2`, and historical audit documents remain preserved unmodified:
1. [SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.3.md](./SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.3.md)
2. [PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.3.md](./PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.3.md)
3. [PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.3.md](./PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.3.md)
4. [PHASE_3C_V03_CORRECTION_REPORT.md](./PHASE_3C_V03_CORRECTION_REPORT.md) (this report)
5. [PROGRESS.md](./PROGRESS.md) (updated status entries only)

---

## 2. Finding Correction Matrix (`C01`–`C07`, `N01`–`N05`)

*(Note: `C07` was previously closed at specification level in `v0.2`. All other findings use `CORRECTED_PENDING_INDEPENDENT_REVIEW`.)*

| Finding | Status | Revised Sections | Mathematical / Contract Justification |
|---|---|---|---|
| **C01** | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | `Spec v0.3` §§4.1–4.3; `OT-01`, `OT-02` | Specified binary64 round-to-nearest environment, per-primitive outward `nextafter` table, sign-correct monotonic `F_lower`/`F_upper` maps, Tarjan SCC reverse-topological ordering, exact-GFP-at-$\mathbf{b}$ shortcut, and sound residual lower-bound certificate $e \le R/\text{down}(1-L)$. |
| **C02** | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | `Spec v0.3` §§4.5, 8; `OT-01`, `OT-06` | Retained $S_i = \min(D_i, C_{\text{eff},i} g_i)$, proved $0 \le N \le E$, added pre-division `Fraction` decision certificate ($20 N_{\text{lower}} \ge E_{\text{upper}}$ vs $20 N_{\text{upper}} < E_{\text{lower}}$) distinct from displayed binary64 enclosure, and reconciled all 30 fixtures. |
| **C03** | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | `Spec v0.3` §3; `OT-03`, `OT-04` | Froze `safe-twin-oracle-replay-v0.1`, 32-byte CSPRNG $K_{\text{restricted}}$, 8-field JSON bytes, per-prefix cursor (`4096` exhaustion -> `REPLAY_EXHAUSTED`), conditional `degraded` mask ($P(x \mid k<m)$), running reserve `sub_id`s, shock order, $n \times 30$ tensor, and `scenario_id` pairing scope. |
| **C04** | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | `Spec v0.3` §§5, 8 (`18a`–`18f`); `OT-05` | Defined `(step, event_class, resource_id, replica_slot)` schedule, all `t=0` initiations/completions, `FAILED` handling in `START`/`RESTART`, rolling ties, `SCALE` zero/stopped, `DELETE` static-dependent/`high`/`critical` refusal, and all 6 worked action trajectories. |
| **C05** | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | `Spec v0.3` §6; `OT-06`, `OT-07` | Defined `ResearchVersionedContractModel`, 8-stage baseline-first evaluation, 8-status discriminated union, separate canonical byte formats, full latent/result digest bindings, bounded joint intake ($\le 100{,}000$ visits), and legacy `OracleScenario` adapter rules. |
| **C06** | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | `Spec v0.3` §§4.5, 7; `OT-09` | Derived $N$ from one directed addition of `target` and `non_target` partitions, defined disjoint sorted affected sets, 11-bucket denominator ledger, sensitivity protocol, and explicit model-form preregistration gate. |
| **C07** | `CLOSED_AT_SPEC_LEVEL` (prior) | `Spec v0.3` §7; `OT-08` | Previously closed in `v0.2`; preserved two-branch immutable public-to-offline architecture and retained `F01`/`F12` verification gates. |
| **N01** | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | `Spec v0.3` §§4.2, 4.5, 8; `OT-01` | Added `is_exact_zero` and `is_exact_one` proof flags (distinct from subnormals) and exact `Fraction` pre-division threshold certificate, reconciling Fixtures 2, 3, 6, 11, 13, 16, `18a`, and 19. |
| **N02** | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | `Spec v0.3` §2; `OT-06`, `OT-07` | Froze narrow Phase 3B indexed admission (`5..50` nodes, `<= 98` edges, `r ∈ [0,4]`, `30` steps, exact float `capacity_factor`) separate from the bounded mathematical fixture interface (`evaluate_mathematical_fixture`). |
| **N03** | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | `Spec v0.3` §6; `OT-06` | Defined deterministic 8-stage baseline-first order, typed ingress failure for `INVALID_INPUT` without fabricated IDs, baseline retention on intervention failure, and early stop on zero/unresolved exposure. |
| **N04** | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | `Spec v0.3` §§4.4, 8 (`14,20,22,24`); `OT-01` | Specified `W_max = 50,000` per `(scenario_id, realization_index)` charging before each $F$-row, identity reuse, separate bounded loops, analytical bounds, and updated Fixtures 14, 20, 22, 24. |
| **N05** | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | `Spec v0.3` §5.2; `OT-05` | Corrected `UPDATE_CONFIGURATION` saturation condition to $D_i \le C_{i,\text{eff}}^{(0)}(t) \cdot g_i(\mathbf{a}^{*,(0)}(t))$ with the $C_{\text{eff}}=D=100, g=0.5 \to 62.5$ counterexample. |

---

## 3. Fixture (`1`–`25`, `18a`–`18f`) & `OT-01`–`OT-09` Reconciliation

- All 30 fixtures (`1`–`17`, `18a`–`18f`, `19`–`25`) in `Spec v0.3` §8 reconcile exact mathematical results, certified enclosures, finite solver outcomes, status/label availability, and verification mapping (`OT-01`–`OT-06`), including corrected exact-zero (`2, 3, 11, 13`), non-singleton `1/3` (`6`), mixed cycle (`8`), binary64 `0.9999` (`9`), exact shortcut (`10`), explicit `14`, pre-division `16` & `19`, narrow/wide straddle `17`, dual `START` `18a`, all `DELETE` branches `18f`, external SCC `20`, uncertain exposure `21`, budget trace `22`, mask rejection `23`, scale/capacity `24`, and strict admission `25`.
- `Verification Plan v0.3` updates `OT-01`–`OT-09` per audit §13 while preserving `>= 80%` package and `>= 90%` module branch coverage gates.

---

## 4. Proposed Project-Lead Decision Table

See [PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.3.md](./PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.3.md) for the complete Project-Lead decision table covering `OD-04`, `OD-07`, the `K_max=200 / W_max=50,000 / width<=1/10,000` budget tradeoff, `OD-08`, `OD-09`, and `OD-10` (all `PROPOSED_PENDING_INDEPENDENT_REVIEW`; scientific approval remains distinct from implementation authorization).
