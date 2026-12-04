# SAFE-TWIN — Phase 3C v0.4 Focused Specification Closure Report

> **Date**: 2026-12-01  
> **Verdict**: `PHASE_3C_V04_READY_FOR_INDEPENDENT_REVIEW` (Phase 3C Implementation **BLOCKED**)  
> **Accepted Phase 3B Checkpoint**: `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`  
> **Accepted 129-File Fingerprint**: `bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3`  
> **Controlling Review**: [CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.3.md](./audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.3.md) (preserved unmodified)

---

## 1. Deliverables (`v0.4`)

All `v0.1`–`v0.3` documents and historical audits remain preserved unmodified:
1. [SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.4.md](./SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.4.md)
2. [PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.4.md](./PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.4.md)
3. [PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.4.md](./PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.4.md)
4. [PHASE_3C_V04_CORRECTION_REPORT.md](./PHASE_3C_V04_CORRECTION_REPORT.md) (this report)
5. [PROGRESS.md](./PROGRESS.md) (updated status entries only)

---

## 2. `C01`–`C07` & `N01`–`N05` Traceability Matrix

*(All addressed findings use `CORRECTED_PENDING_INDEPENDENT_REVIEW`; `C07` was previously closed at specification level.)*

| Finding | Status | Exact `Spec v0.4` Section & Lines | Justification |
|---|---|---|---|
| **C01** | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | §4 (L63–81), §§5.1–5.2 (L86–121) | Self-contained equations restored; complete primitive & compound composition table; domain clamps; single-pass DAG; scalar 3-sweep cyclic kernel + residual proof $e \le R/\text{down}(1-L)$ + exact shortcut. |
| **C02** | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | §4 (L76–81), §5.3 (L123–135), §10 (L217–252) | Normative `S_i`, `W_i`, `N`, `E`, `low=1,med=2,high=4,crit=8`, exact `Fraction` decision certificate (`20*N_lo >= E_hi` vs `20*N_hi < E_lo`, width `<= 1/10000`), and reconciled 30 fixtures. |
| **C03** | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | §3 (L45–60) | Full deterministic canonical replay comparison for external latent data + complete version/root-id/digest bindings. |
| **C04** | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | §6 (L139–154) | Reconciled 5-stage event classes with all 6 actions (`START` `FAILED->USABLE` + `m=1`, `STOP` `t=0` shutdown, `RESTART` rolling `delta=1` & no post-final boot, `SCALE` zero-fleet marker, `DELETE` branches). |
| **C05** | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | §7 (L157–191) | Complete 17-item research-local contract tables, canonical digest projections, 8-stage status payloads, and lossless-only legacy `OracleScenario` adapter. |
| **C06** | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | §9 (L204–214) | Explicit empty-group zeros, directed partition reducers, disjoint sorted $V$ partition, exhaustive 9-leaf/4-aggregate rate ledger, and sensitivity/preregistration protocol. |
| **C07** | `CLOSED_AT_SPEC_LEVEL` (prior) | §1 (L14–18), §9 (L213) | Previously closed in `v0.2`; two-branch immutable public-to-offline architecture and `F01`/`F12` gates preserved. |
| **N01** | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | §5.1–5.3 (L88–135), §10 (L224–252) | `is_exact_zero`/`is_exact_one`/work-identity proofs distinct from subnormals; Fixture 16 marked `UNRESOLVED_NUMERICAL` under widened accumulation; Fixture 19 retained as exact `N/E` unit test. |
| **N02** | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | §2 (L22–41), §7.16 (L189) | Narrow Phase 3B admission (raw canonical JSONL + LF) separated from sterile `evaluate_mathematical_fixture` with `fixture_only: Literal[True]` and bounded variant rules. |
| **N03** | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | §7.14 (L179–188) | 8-stage baseline-first order; `OracleIngressError` for `INVALID_INPUT`; `OracleReplayError`; baseline survival on intervention failure; partial numerical discriminators. |
| **N04** | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | §5.2 (L121), §10 (`22`, L249) | Frozen total order `(world, step, SCC, iteration, sweep_role, resource_id)`, no optional numerical evaluation caching, and explicit 10-row `Fixture 22` trace refusing row `11`. |
| **N05** | `CORRECTED_PENDING_INDEPENDENT_REVIEW` | §6 (L152) | Corrected `UPDATE_CONFIGURATION` saturation for `factor >= 1` vs `factor < 1` with `C=D=100, g=1, factor=0.5 -> 50` and `g=0.5, factor=1.25 -> 62.5`. |

---

## 3. Summary of Kernel, Contracts, Size Proof & Self-Review

- **Numerical Kernel (`Spec v0.4` §§4–5)**: Self-contained binary64 directed interval arithmetic (`nextafter`), `is_exact_zero`/`is_exact_one`/work-identity proofs, single-pass DAGs, Tarjan SCC reverse-topological order, exact-GFP-at-$\mathbf{b}$ shortcut, fixed 3-sweep scalar cyclic kernel (`K_max=200`, `W_max=50,000`, `rho <= 1e-10`), and exact `Fraction` decision certificate.
- **Contract Completeness (`Spec v0.4` §7)**: All 17 research-local contracts, canonical digest projections, status-discriminated outputs, typed errors, fixture contracts, and lossless legacy adapter are defined inline.
- **Analytical Size Proof (`Spec v0.4` §8)**: Maximum admitted input `6,430` visits (`<= 320 KiB`, depth `6`); maximum result `<= 2,500` visits (`< 120 KiB`, depth `4`) — both strictly within `100,000` visits / `1 MiB` / depth `32`.
- **Self-Review Result**: Verified every symbol, equation, primitive/compound rounding rule, contract field table, status payload, and 30-fixture expectation directly in `Spec v0.4` (L1–252) with zero missing normative definitions.

---

## 4. Proposed Project-Lead Approval Table

See [PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.4.md](./PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.4.md) for the complete Project-Lead approval table covering `OD-04`, `OD-07`, the `K_max=200 / W_max=50,000 / width<=1/10,000` budget tradeoff, `OD-08`, `OD-09`, and `OD-10` (all `PROPOSED_PENDING_INDEPENDENT_REVIEW`; scientific approval remains distinct from implementation authorization).
