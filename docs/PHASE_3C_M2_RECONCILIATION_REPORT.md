# SAFE-TWIN — Phase 3C Milestone M2 Reconciliation Report

> **Date**: 2026-12-01  
> **Verdict**: `PHASE_3C_M2_RECONCILED_READY_FOR_INDEPENDENT_REVIEW`  
> **Accepted M1 Snapshot**: `/home/ram/safetwin-verify/m1-accepted-snapshot` (`139`-path `aeec364bf5a01cda8db7c51a9b813a165029d54fa609d47e429a431c404f5e63`; `138`-path code/test `f31b2d7758bdf879a56abc97e3bce6d93d1ce2589d7b79e3a0b63867c26de2dd`)  
> **Preserved Provisional M2**: `/home/ram/safetwin-verify/m2-provisional` (`141`-path `7c15b24f0fec1a8fc1f4e8b4883a346f79c5cdf88805d23e930048b6d64cf9f8`; provisional report `be9b82d13369207472ae0cb6c8a0747d7be4af25a61e3edf074a86b30144433d`)  
> **Preserved Adversarial M2**: `/home/ram/safetwin-verify/m2-adversarial` (verification report `9017fc94deef35e35249eab0bdec6353ec7bce22270a34552786c910a5965cbd`; reconciliation plan `3efd767295ffb842b2cd80f8386db376fa92afcfb1459decc5b0a51725065465`)  
> **Reconciliation Verification Workspace**: `/home/ram/safetwin-verify/m2-reconcile-verify` (CPython `3.11.18`)  
> **Status**: Ready for independent review; **not** independently verified or M6-accepted. `M3`–`M6` remain **BLOCKED**; production execution remains **DISABLED**.

---

## 1. Integrated File Inventory & Compatibility Analysis

- **Recorded M1/M2 Governance Docs**:
  - `docs/PHASE_3C_M1_ACCEPTANCE_DECISION.md`
  - `docs/PHASE_3C_M2_IMPLEMENTATION_AUTHORIZATION.md`
  - `docs/PROGRESS.md` (updated to M1 accepted & M2 reconciled)
- **Selectively Integrated M2 Source & Test Files** (byte-identical to frozen provisional/adversarial M2; zero M1 files modified):
  - `research/src/safe_twin_research/oracle/arithmetic.py`
  - `research/src/safe_twin_research/oracle/equilibrium.py`
  - `tests/research/test_phase_3c_m2_provisional_kernel.py`
  - `tests/research/test_phase_3c_m2_adversarial_numerical.py` (`3d81902bbb24b67eeb7dba5b7030483add45a0bfefbd0a0092ecced7b15c9ca3`)
- **Compatibility Check**: Zero M2-side or M1-side code adaptations were required. `equilibrium.py` already constructs `ChargedRowIdentity` with `iteration == 0` for `dag`/`shortcut` and `iteration >= 1` for `upper`/`lower`/`residual`, matching M1-R3's closed `M1-04` Case 6 validator. `NumericalInterval` invariants match `arithmetic.py` and `equilibrium.py` directly.

---

## 2. Numerical Verification Coverage (`v0.8` §4–§5, §7–§8)

Verified in `test_phase_3c_m2_provisional_kernel.py` (5 tests) and `test_phase_3c_m2_adversarial_numerical.py` (4 tests) against independent `fractions.Fraction` references:
- **Directed binary64 interval arithmetic**: `add`, `sub`, `mul`, `div`, `abs`, `min`, `max`, `intersect`, `gross_clip`, `interval_sum`, exact `0`/`1` flags, subnormals (`±2^-1074`), cancellation (`1 + 2^-52 - 1`), `sys.float_info.max` overflow, nonfinite rejection, and invalid division domains.
- **SCC condensation & GFP equilibrium**: Deterministic Tarjan SCC condensation, DAG shortcut, 3-sweep cyclic upper/lower/residual certification, rounded stagnation (`x = 1 - 2^-53, s = 1 - 2^-20`), `F(x) = 0.05 + 0.9x` counterexample, `K_max = 200`, `W_max = 50,000` shared row budget, and charge-before-evaluation (`Fixture 22`).
- **Exact rational certificate & binary64 storage**: `Fraction(0.05) > Fraction(1, 20)` (`CERTIFIED_HARMFUL`), `down(0.05)` (`CERTIFIED_NON_HARMFUL`), `0.04999..0.05001` (`THRESHOLD_STRADDLE`), exact `1/10000` width checks, consequence clipping, and positive-denominator boundaries (`e_hi == 0`, `e_lo == 0 < e_hi`, `e_lo > 0`).

---

## 3. Static Gates, Combined 89-Test Regression & Pure Branch Coverage

Executed in `/home/ram/safetwin-verify/m2-reconcile-verify` (CPython `3.11.18`):
- `uv sync --offline --frozen --all-packages --python 3.11.18`: 40 packages installed (exit `0`)
- `uv lock --check --offline`: `Resolved 41 packages in 3ms` (exit `0`)
- `uv run --offline ruff check .`: `All checks passed!` (exit `0`)
- `uv run --offline ruff format --check .`: `187 files already formatted` (exit `0`)
- `uv run --offline mypy`: `Success: no issues found in 51 source files` (exit `0`)
- `PYTHONPATH=src:research/src uv run --offline lint-imports --no-cache`: `Analyzed 71 files, 305 dependencies. Contracts: 4 kept, 0 broken.` (exit `0`)
- **Combined 89-test selection** (`63` original M1 incl. packaging isolation + `6` R2 closure + `4` R2-compatible internal `0c765d62...` + `4` lifecycle/boundaries `2bbe67ab...` + `3` M1-R3 concurrency + `5` provisional M2 + `4` adversarial M2): **89 passed in 21.91s** (exit `0`, `/tmp/m2_reconcile_cov.json`):

| Scope | Statement | Pure Branch | Missing Branches |
|---|---:|---:|---:|
| `src/safe_twin/` | 831/934 (88.97%) | 180/238 (75.63%) | 58 |
| `research/src/safe_twin_research/` | 2904/3380 (85.92%) | 1057/1438 (73.50%) | 381 |
| `oracle/arithmetic.py` | 173/176 (98.30%) | 83/86 (96.51%) | 3 |
| `oracle/equilibrium.py` | 232/237 (97.89%) | 112/118 (94.92%) | 6 |
| `oracle/fixtures.py` | 643/760 (84.61%) | 272/398 (68.34%) | 126 |
| `oracle/intake.py` | 206/232 (88.79%) | 78/98 (79.59%) | 20 |
| `oracle/contracts.py` | 381/413 (92.25%) | 113/146 (77.40%) | 33 |
| `oracle/errors.py` | 38/42 (90.48%) | 14/18 (77.78%) | 4 |
| `oracle/serialization.py` | 51/54 (94.44%) | 23/26 (88.46%) | 3 |
| `contracts/oracle_scenario.py` | 62/62 (100.00%) | 11/12 (91.67%) | 1 |

*Note: Final M6 coverage thresholds (`>= 80%` per package, `>= 90%` per applicable module) remain future M6 obligations and are not claimed as passed. `M3`–`M5` (restricted replay, action simulation, complete Oracle evaluation) remain unimplemented.*
