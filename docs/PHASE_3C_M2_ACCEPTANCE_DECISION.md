# SAFE-TWIN — Phase 3C Milestone M2 Formal Acceptance Decision

> **Date**: 2026-12-01  
> **Verdict**: `PHASE_3C_M2_ACCEPTED_FOR_M3_AUTHORIZATION`  
> **Controlling Independent Audit**: `docs/audits/CODEX_PHASE_3C_M2_R1_CLOSURE_AUDIT.md` (`2050a7b6555b4f89222b4f29cf878ef83e2f9ca68fd2d1083662a1a156c8b82f`)  
> **Accepted M2-R1 Candidate**: `146`-path `75af663dee38d474f895ee4a465760cb0236c27e44ae25b126852814db6fe13d`; `144`-path code/test `a06340e7dd8ec80e3d456150f4aa76817d030a0fddd68a0147ff0bd6fe4dd8fd`  
> **Preserved Snapshot**: `/home/ram/safetwin-verify/m2-accepted-snapshot`

---

## 1. Closed Findings (`M2-01` through `M2-03`) & Retained M1 Acceptance

All three Phase 3C M2 numerical findings are independently closed, and all eight M1 findings retain formal acceptance (`docs/PHASE_3C_M1_ACCEPTANCE_DECISION.md`, `139`-path `aeec364bf5a01cda8db7c51a9b813a165029d54fa609d47e429a431c404f5e63`):
- **M2-01 (Cross-SCC shortcut, §5.2)**: `equilibrium.py` checks `scc_set` membership first, reads `b_intervals` only within the current SCC, reads `finalized` enclosures for upstream graph nodes, and reads `ext` for external providers.
- **M2-02 (`interval_min` exact-one evidence, §5.1)**: `arithmetic.py` preserves `is_exact_one=True` when `lo == hi == 1.0` and a proved-one operand is selected against an interval entirely `>= 1.0`.
- **M2-03 (`compute_display_consequence` validation, §5.3)**: `arithmetic.py` validates finiteness (`ARITHMETIC_OVERFLOW`), ordering/non-negativity (`EMPTY_INTERVAL`), and positive exposure (`INVALID_DIVISION_DOMAIN`) before `Fraction` conversion.

## 2. Independent vs. Internal Evidence

- **Independent Codex Audit (`CODEX_PHASE_3C_M2_R1_CLOSURE_AUDIT.md`)**: Executed in `/home/ram/safetwin-audit/m2r1.vCiO12zq` (CPython `3.11.18`); verified **13 passed in 2.68s** (4 closure + 9 existing M2 tests) plus independent `probe.py` checks.
  - `oracle/arithmetic.py`: `177/180` statements, `87/90` (`96.67%`) pure branches.
  - `oracle/equilibrium.py`: `239/240` statements, `119/122` (`97.54%`) pure branches.
- **Internal Antigravity Evidence (separately identified)**: `93 passed in 18.09s` combined M1+M2 regression run in `/home/ram/safetwin-verify/m2-reconcile-verify`.

## 3. Future Integration, Lifetime, Coverage & Security Obligations

- **External Provider Mapping Responsibility**: `solve_equilibrium` requires callers to supply complete validated `external_providers` mappings for all external provider IDs referenced in `condensation.providers_by_node`; missing keys raise `KeyError`. Future `M4`–`M5` integration must supply complete validated provider mappings and prevent raw `KeyError` leakage at the final Oracle boundary.
- **Process-Local Admission Receipt Lifetime**: `_TRUSTED_ADMISSIONS` retains at most `4096` FIFO entries per process; later stages must handle `OracleReplayError("INVALID_AUXILIARY_LATENT")` fail-closed on expiry.
- **Outstanding M6 Coverage Gates**: Final M6 thresholds (`>= 80%` pure branch per package, `>= 90%` per applicable new/modified module) remain **due at M6**.
- **Production & Deployment Restrictions**: Accepted HEAD `10d99f6d47a902a766d9fb8fe1850be8c602f9a8` (`129`-path `bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3`), `v0.8` specification (`6c95aec4d3f6d3ff90f8ecc02aeb352b8c82a49435f324efdce41dcef4d4226a`), unapplied `A001`, pending `Mode B`, null benchmark hashes, and **disabled production execution** remain in force.
