# SAFE-TWIN — Phase 3C-M1 R1 Internal Verification Report

> **Date**: 2026-12-01  
> **Verdict**: `M1_R1_INTERNAL_VERIFICATION_PASSED_M2_PLAN_READY`  
> **Status Distinction**: This is an **internal self-verification** in an isolated native WSL workspace (`/home/ram/safetwin-verify/m1-r1-internal`). It does **not** constitute independent Codex acceptance; `M1-R1` remains `PHASE_3C_M1_R1_READY_FOR_INDEPENDENT_REVIEW`.

---

## 1. Original M1-R1 Candidate Preservation

The original `M1-R1` candidate in `/mnt/e/Capstone_SAfe_Twin` was verified before and preserved untouched:
- **Full 137-path fingerprint**: `17d74e3f6abddbe469a645896a0ba023e62e89fdfde01c537ec7b59efacc9a53`
- **Code/test 136-path fingerprint**: `56e2b0cd267ad195a451bf5ba8e4ab289ee9ec080169d0f71faeaaf2a95774c`
- **M1-R1 Correction Report SHA-256**: `610c2adaf80e6e247443aea41f8933bb04f441cc4a2eb675ef7c510248cc8886`

---

## 2. Adversarial Self-Verification (`M1-01`–`M1-08`)

Additional adversarial and coverage tests were written and retained in the isolated workspace only:
- **Location**: `/home/ram/safetwin-verify/m1-r1-internal/tests/research/test_phase_3c_m1_r1_adversarial.py`
- **Raw SHA-256**: `0d2f42b5daf58b7037ef38e37e86115ae37c83f9ac8fa22a3bf5b348d65b60e4`
- **Discovered Defects**: **None** (`0` new implementation defects discovered across `M1-01`–`M1-08`).

| Finding | Adversarial Probes Executed | Outcome |
|---|---|---|
| **M1-01** | Candidate `48` with `shock_tensor="not-a-dict"`, `latent_edges=[{"bad": 1}]`, `replay_provenance={"realization_index": 999}` reaches Stage 3 `check_public_delete_cascade_refusal(...) is True`; `construct_unlabeled_oracle_input` rejects all three with `OracleReplayError("INVALID_AUXILIARY_LATENT")`; bool/out-of-range indices, missing envelope keys, wrong `schema_version`/`type_tag`, non-dict `engine_scenario`, mismatched `candidate_index`, and `> 65536`-byte sidecar rejected at Stage 1. | **PASSED** |
| **M1-02** | Legal `2^64` boundaries (`randbelow(2^64)`, `bernoulli(2^64, 2^64)`, `weighted([2^64])`, `weighted([1, 2^64-1])`), `2^64 + 1` rejection, bool rejections, all 7 domain `sub_id`/`step_index` rules (`mask` `sub_id=4`, `exogenous_shock` `step_index=29`), and `<src>-><dst>` edge prefixes. | **PASSED** |
| **M1-03** | Independent `hashlib.sha256` input/output digests across primitive, equilibrium, certificate, replay, and budget families; `OracleUnsupportedFixtureResult` binding & mismatch checks. | **PASSED** |
| **M1-04** | Per-variant status/reason/null/enclosure/decision invariants across primitive (`UNRESOLVED`+`NONE`), equilibrium (`>1.0` enclosure), certificate (`ZERO_BASELINE_EXPOSURE`, `CERTIFIED_HARMFUL` null cert), and budget (`charged_f_rows > test_w_max`). | **PASSED** |
| **M1-05** | `OracleConsequence.model_copy(update=...)` and `model_construct(...)` duplicate-ID bypasses rejected by `OracleScenario`. | **PASSED** |
| **M1-06** | `FixtureResourceSpec(criticality="low")` and `ActionTrajectoryFixtureInput` JSON primitive round-trip. | **PASSED** |
| **M1-07** | `OracleReplayError` `scenario_id="x"` / `realization_index=-1`, `OracleUnresolvedNumericalResult` `consequence`+`UNIT_BOUND_SCC`, and `OracleCertifiedResult` `affected_class` mismatches rejected. | **PASSED** |
| **M1-08** | Incremental early termination (`calls < 5000`) on `5,000` 5-slot masks + exact independent reservation verification across all 5 scripts. | **PASSED** |

---

## 3. Independent Reservation Verification (Task 4)

Verified via an independent standard `json.dumps` + recursive structural counter (`_independent_visit_count`) against `reserve_replay_fixture_admission`:

| Script | Input Visits | Input Bytes | Output Visits | Output Bytes | Status |
|---|---:|---:|---:|---:|---|
| `4,097` singleton `choose(1)` | `28,704` | `229,798` | `45,086` | `384,350` | Admitted (exact match) |
| `4,095` singleton `choose(1)` | `28,690` | `229,686` | `45,064` | `384,162` | Admitted (exact match) |
| Literal Fixture `23` (`2` masks + `4,093` `choose(1)`) | `28,690` | `229,704` | `45,080` | `384,272` | Admitted (exact match) |
| `5,000` `weighted` (`16` weights) | `> 100,000` | — | — | — | Rejected at ingress (`INVALID_BYTES`) |
| `5,000` five-slot `degraded_mask_trial(5)` | `< 100,000` | `< 1 MiB` | `> 100,000` | — | Rejected incrementally (`calls < 5000`) |

**Explanation of Prior `4095` Attribution**: In `CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.8.md`, the `4,095`-instruction row was the **Literal Fixture `23` two-mask script** (`2` `degraded_mask_trial(2)` + `4,093` `choose(1)` = `4,095` total instructions), whereas `4,095` pure singleton `choose(1)` instructions have `(28690, 229686, 45064, 384162)` (`18` fewer input bytes, `16` fewer output visits, `110` fewer output bytes). Both are now distinctly tested and verified.

---

## 4. Isolated Workspace Verification Results & Pure Branch Coverage

All checks ran inside `/home/ram/safetwin-verify/m1-r1-internal` (`uv sync --offline --frozen --all-packages --python 3.11.18`):
- **Ruff check**: `All checks passed!` (exit `0`)
- **Ruff format**: `170 files already formatted` (exit `0`)
- **Offline lock**: `Resolved 41 packages in 1ms` (exit `0`)
- **Strict mypy**: `Success: no issues found in 49 source files` (exit `0`)
- **Import-linter**: `Analyzed 65 files, 287 dependencies. Contracts: 4 kept, 0 broken.` (exit `0`)
- **Pytest (63 original + 4 adversarial = `67 passed in 14.33s`, exit `0`)**

| Scope | Stmts | Covered | Stmt % | Branches | Covered | Missing | Pure Branch % |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Production package** (`safe_twin`) | 934 | 831 | 88.97% | 238 | 180 | 58 | **75.63%** |
| **Research package** (`safe_twin_research`) | 2844 | 2332 | 82.00% | 1158 | 740 | 418 | **63.90%** |
| `contracts/oracle_scenario.py` | 62 | 62 | 100.00% | 12 | 11 | 1 | **91.67%** |
| `oracle/__init__.py` | 7 | 7 | 100.00% | 0 | 0 | 0 | **N/A** |
| `oracle/contracts.py` | 413 | 381 | 92.25% | 146 | 113 | 33 | **77.40%** |
| `oracle/errors.py` | 42 | 38 | 90.48% | 18 | 14 | 4 | **77.78%** |
| `oracle/fixtures.py` | 678 | 539 | 79.50% | 330 | 174 | 156 | **52.73%** |
| `oracle/intake.py` | 191 | 161 | 84.29% | 90 | 66 | 24 | **73.33%** |
| `oracle/serialization.py` | 54 | 51 | 94.44% | 26 | 23 | 3 | **88.46%** |

---

## 5. Reproducible Commands

```bash
cd /home/ram/safetwin-verify/m1-r1-internal
uv sync --offline --frozen --all-packages --python 3.11.18
uv run --offline ruff check .
uv run --offline ruff format --check .
uv lock --check --offline
uv run --offline mypy
PYTHONPATH=src:research/src uv run --offline lint-imports --no-cache
PYTHONPATH=src:research/src uv run --offline pytest \
  tests/research/test_phase_3c_m1_contracts_and_intake.py \
  tests/research/test_phase_3c_m1_r1_adversarial.py \
  tests/isolation/test_schema_isolation.py \
  tests/isolation/test_boundaries.py \
  tests/unit/test_core_contracts.py \
  tests/isolation/test_packaging_isolation.py \
  tests/research/test_phase_3b_r4_intake.py \
  tests/research/test_phase_3b_r4_serialization.py \
  --cov=safe_twin --cov=safe_twin_research --cov-branch \
  --cov-report=json:/tmp/m1_r1_internal_cov.json -q
```
