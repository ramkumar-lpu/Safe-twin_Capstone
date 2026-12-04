# Phase 3C M2-R1 independent closure audit

**PHASE_3C_M2_ACCEPTED_FOR_M3_AUTHORIZATION**

All three numerical findings are closed. M3 requires separate Project Lead authorization. Accepted M1 evidence stands and production execution remains disabled.

## Closure evidence

| Finding | Disposition | Independently observed outcome |
|---|---|---|
| M2-01, cross-SCC shortcut (§5.2) | Closed | The original graph charged 16 rows. Q returned [0,0], P [0,5e-324], A [0,1.5e-323] and B [0.49999999999999956,0.5000000000000002]. Exact rational comparisons contained (Q,P,A,B) = (0,0,0,1/2). All four exact-one flags were false. Reversing both resource and edge order produced the identical result. |
| M2-02, minimum proof (§5.1) | Closed | Both argument orders of min(1,2), two proved ones, and proved one against [1,3] yielded proved one. A competing point below one, an interval crossing one, and two unproved singleton ones yielded no exact-one flag. Exact-zero selection survived. The provider minimum now propagates the proven endpoint through row evaluation. |
| M2-03, display validation (§5.3) | Closed | The original infinite upper exposure raised typed ARITHMETIC_OVERFLOW. Reversed exposure (1,0) raised typed EMPTY_INTERVAL. All four endpoint positions rejected NaN and both infinities. Reversed numerator bounds and negative lower bounds raised EMPTY_INTERVAL. Zero lower exposure raised INVALID_DIVISION_DOMAIN in the display helper while the decision helper retained its distinct zero and uncertain exposure statuses. |

The shortcut now reads base proof only inside the current SCC, finalized proof for previously solved graph members, and the supplied enclosure for external providers. Independent probes confirmed a two-row shortcut for a saturated internal cycle, proved-one external provider, zero-sensitivity edge, and all-zero bases. Reduced, upper-one uncertain, and unproved singleton-one external evidence all forced further evaluation. Omitting a required external mapping raised KeyError before a result was returned. Callers must supply complete validated provider maps. The loop charges each shortcut row even after a failed condition. At cap 10 the reciprocal witness recorded two shortcut rows and eight actual point evaluations, refused row 11, and retained (fixture,0,0,2,upper,b).

Independent Fraction comparisons enclosed both exact clipped quotient endpoints, including minimum-subnormal exposure, upper clipping, and exact zero/one. Decision and display intervals matched. Exact threshold equality at 1/20 certified harmful. Width 1/10000 passed and moving the numerator upper endpoint one binary64 step higher failed certification. The separate auditor probe script exited 0.

## Integrity and scope

HEAD was 10d99f6d47a902a766d9fb8fe1850be8c602f9a8. Raw member bytes, unique paths and canonical manifest fingerprints were checked. The 144-path subset excludes the original and M2 implementation authorizations.

| Binding | SHA-256 |
|---|---|
| Accepted M1, 139 paths | aeec364bf5a01cda8db7c51a9b813a165029d54fa609d47e429a431c404f5e63 |
| Frozen M2 and retained independent workspace, 145 paths | 5aa5f7b948f5f6deeb89e7ccc9eb9d47341086bc0c0b9ccd71c638e7b6a8af22 |
| R1 full, 146 paths | 75af663dee38d474f895ee4a465760cb0236c27e44ae25b126852814db6fe13d |
| R1 subset, 144 paths | a06340e7dd8ec80e3d456150f4aa76817d030a0fddd68a0147ff0bd6fe4dd8fd |
| R1 correction report | c9c72e02b0c29db66658e614b1ad30007c75e81553d8d5bf12a4f1863d74ca71 |
| Controlling independent audit | 63ac445a980555ac0cd558e9793ec7e10eaf59d4be0c5f1b5a98f0d2f8088808 |
| Approved v0.8 specification | 6c95aec4d3f6d3ff90f8ecc02aeb352b8c82a49435f324efdce41dcef4d4226a |

Compared with frozen M2, arithmetic.py changed only minimum evidence and display validation. equilibrium.py changed only shortcut provider selection and the placement of SCC membership construction. The sole new manifest member was test_phase_3c_m2_r1_numerical_closure.py. The candidate also contained an updated PROGRESS.md. Existing numerical tests and accepted M1 implementation retained their bytes. The internal reconciliation workspace held R1 code/tests but retained the pre-R1 PROGRESS.md, accounting for its different full fingerprint. Independent execution used a fresh copy from the bound repository.

## Regression and coverage

Private native ext4 workspace /home/ram/safetwin-audit/m2r1.vCiO12zq used CPython 3.11.18 and offline frozen uv provisioning. The four closure and nine existing M2 tests ran together once. Pytest printed **13 passed in 2.68s** (exit 0). Coverage explicitly selected research/src/safe_twin_research with branch tracing. Both modules appeared in cov.json.

| Module | Covered statements | Covered branches |
|---|---:|---:|
| arithmetic.py | 177/180 | 87/90 (96.67%) |
| equilibrium.py | 239/240 | 119/122 (97.54%) |

Offline lock check printed “Resolved 41 packages in 2ms”. Ruff printed “All checks passed!” and “5 files already formatted”. Strict mypy printed “Success: no issues found in 2 source files”. Import isolation printed “Contracts: 4 kept, 0 broken.” All exited 0. Antigravity's 93 passes in 18.09s remain internal evidence. The prior independent M2 budget and numerical evidence applies outside the changed paths. M6 aggregate and module coverage gates remain open.

Git inventory went from 79 entries (2 modified tracked, 77 untracked) to 80 (2 modified tracked, 78 untracked) with this audit. The protected tracked diff against HEAD exited 0, excluding only the previously recorded docs/PROGRESS.md and research/src/safe_twin_research/contracts/oracle_scenario.py changes.
