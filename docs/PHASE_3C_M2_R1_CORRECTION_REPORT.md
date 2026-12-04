# SAFE-TWIN — Phase 3C-M2-R1 Targeted Numerical Correction Report

> **Date**: 2026-12-01  
> **Verdict**: `PHASE_3C_M2_R1_READY_FOR_INDEPENDENT_REVIEW`  
> **Controlling Independent Audit**: `docs/audits/CODEX_PHASE_3C_M2_IMPLEMENTATION_AUDIT.md` (`63ac445a980555ac0cd558e9793ec7e10eaf59d4be0c5f1b5a98f0d2f8088808`)  
> **Preserved Pre-R1 Snapshot**: `/home/ram/safetwin-verify/m2-pre-r1-snapshot` (`145`-path `5aa5f7b948f5f6deeb89e7ccc9eb9d47341086bc0c0b9ccd71c638e7b6a8af22`; `143`-path code/test `77f012207fb123b3fdb5cc5ba6828f3fef8c74d1ee580d36ec7a8b5ca2f46b6a`)  
> **Verification Workspace**: `/home/ram/safetwin-verify/m2-reconcile-verify` (CPython `3.11.18`)  
> **Status**: Ready for independent review; **not** independently accepted. `M3`–`M6` remain **BLOCKED**; production execution remains **DISABLED**.

---

## 1. Original Counterexamples, Root Causes & Targeted Fixes

| Finding | Pre-R1 Reproduction (`/home/ram/safetwin-verify/m2-pre-r1-snapshot`) | Root Cause & Specification Justification | R1 Fix & Verification (`test_phase_3c_m2_r1_numerical_closure.py`) |
|---|---|---|---|
| **M2-01** (`oracle/equilibrium.py`) | 4-resource graph `A=B=P=1, Q=0`, `A<->B=0.5`, `A->P=1, P->Q=1` returned `A=B=(1.0, 1.0, True)` after `4` rows (`P=(0.0, 5e-324, False)`). | §5.2 shortcut checked `prov in id_set` (entire graph) and read `b_intervals[prov].is_exact_one` instead of checking `scc_set` and finalized upstream `finalized[prov].is_exact_one`. | Defined `scc_set = set(scc.members)` before the shortcut sweep; for `prov in scc_set` checks `b_intervals[prov].is_exact_one`; for `prov in finalized` checks `finalized[prov].is_exact_one`; else checks `ext[prov].is_exact_one`. Preserves zero-base, zero-sensitivity, and complete shortcut row charging. Verified exact `Fraction` containment `A=0, B=1/2` and all 8 shortcut/budget cases. |
| **M2-02** (`oracle/arithmetic.py`) | `interval_min(lift_scalar(1.0), lift_scalar(2.0))` returned `(1.0, 1.0, False, False)`. | `interval_min` required `a.is_exact_one and b.is_exact_one`, violating §5.1 endpoint-selection proof when a proved-one operand is selected against an interval `>= 1.0`. | Updated `o = (lo == 1.0 and hi == 1.0) and ((a.is_exact_one and b.lo >= 1.0) or (b.is_exact_one and a.lo >= 1.0))`. Verified both orders of `min(1,2)`, both-one, `[1.0, 2.0]`, `< 1.0`, crossing `1.0`, unproved singleton-one, and `is_exact_zero` rules. |
| **M2-03** (`oracle/arithmetic.py`) | `compute_display_consequence(0., 1., 1., inf)` raised `OverflowError`; `(0., 1., 1., 0.)` raised `ZeroDivisionError`. | Exported §5.3 helper lacked finite, ordering, and non-negative validation before `Fraction(...)` conversion and division. | Added explicit finite (`ARITHMETIC_OVERFLOW`), ordering/non-negativity (`EMPTY_INTERVAL`), and `e_lo <= 0.0` (`INVALID_DIVISION_DOMAIN`) checks prior to `Fraction` conversion. Verified all `NaN`/`±inf`, reversed, negative, zero-exposure, subnormal, zero-numerator, singleton-one, and clipped cases, plus `evaluate_exact_decision`. |

---

## 2. Static Gates, 93-Test Combined Suite & Pure Branch Coverage

Executed in `/home/ram/safetwin-verify/m2-reconcile-verify` (CPython `3.11.18`):
- `uv lock --check --offline`: `Resolved 41 packages in 1ms` (exit `0`)
- `uv run --offline ruff check .`: `All checks passed!` (exit `0`)
- `uv run --offline ruff format --check .`: `188 files already formatted` (exit `0`)
- `uv run --offline mypy`: `Success: no issues found in 51 source files` (exit `0`)
- `PYTHONPATH=src:research/src uv run --offline lint-imports --no-cache`: `Analyzed 71 files, 305 dependencies. Contracts: 4 kept, 0 broken.` (exit `0`)
- **Separate M2-R1 closure tests** (`test_phase_3c_m2_r1_numerical_closure.py`): **4 passed in 0.38s** (exit `0`)
- **Combined 93-test suite** (`89` M2 pre-R1 tests incl. packaging isolation & preserved isolated M1 internal tests + `4` new M2-R1 tests): **93 passed in 18.09s** (exit `0`, `/tmp/m2_r1_combined_cov.json`):

| Scope | Statement | Pure Branch | Missing Branches |
|---|---:|---:|---:|
| `src/safe_twin/` | 831/934 (88.97%) | 180/238 (75.63%) | 58 |
| `research/src/safe_twin_research/` | 2915/3387 (86.06%) | 1068/1446 (73.86%) | 378 |
| `oracle/arithmetic.py` | 177/180 (98.33%) | 87/90 (96.67%) | 3 |
| `oracle/equilibrium.py` | 239/240 (99.58%) | 119/122 (97.54%) | 3 |
| `oracle/fixtures.py` | 643/760 (84.61%) | 272/398 (68.34%) | 126 |
| `oracle/intake.py` | 206/232 (88.79%) | 78/98 (79.59%) | 20 |
| `oracle/contracts.py` | 381/413 (92.25%) | 113/146 (77.40%) | 33 |
| `oracle/errors.py` | 38/42 (90.48%) | 14/18 (77.78%) | 4 |
| `oracle/serialization.py` | 51/54 (94.44%) | 23/26 (88.46%) | 3 |
| `contracts/oracle_scenario.py` | 62/62 (100.00%) | 11/12 (91.67%) | 1 |

*Note: Final M6 coverage thresholds (`>= 80%` per package, `>= 90%` per applicable module) remain future M6 obligations. `M3`–`M5` remain unimplemented.*
