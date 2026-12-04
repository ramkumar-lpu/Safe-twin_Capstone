# SAFE-TWIN — Phase 3C-M1 R1 Targeted Correction Report

> **Date**: 2026-12-01  
> **Verdict**: `PHASE_3C_M1_R1_READY_FOR_INDEPENDENT_REVIEW`  
> **Controlling Audit**: [CODEX_PHASE_3C_M1_IMPLEMENTATION_AUDIT.md](./audits/CODEX_PHASE_3C_M1_IMPLEMENTATION_AUDIT.md) (`eb8bbe545cb153138fe1bc95ba0b7f445fd19e4fcf263b1e1d59b0534035a7c0`)  
> **Approved Scientific Authority**: [SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.8.md](./SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.8.md) (`6c95aec4d3f6d3ff90f8ecc02aeb352b8c82a49435f324efdce41dcef4d4226a`) & [PHASE_3C_SCIENTIFIC_APPROVAL_DECISION.md](./PHASE_3C_SCIENTIFIC_APPROVAL_DECISION.md) (`8c10e66b9231785e2bbccf6dd5f78d9f3824faea7f81f64254fa9e7972428c38`)  
> **Authorization**: [PHASE_3C_IMPLEMENTATION_AUTHORIZATION.md](./PHASE_3C_IMPLEMENTATION_AUTHORIZATION.md) (Milestone `M1` only; `M2`–`M6` remain **BLOCKED**; production execution **DISABLED**)

---

## 1. Executive Verdict

**`PHASE_3C_M1_R1_READY_FOR_INDEPENDENT_REVIEW`** — All eight independent audit findings (`M1-01` through `M1-08`) have implemented corrections and passing regression evidence (`63/63` selected tests passing, `0` failures, `0` skips). `M1` remains awaiting independent review (not marked accepted); `M2`–`M6` remain blocked.

---

## 2. Initial Integrity Verification

- **Accepted `HEAD`**: `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`
- **Accepted 129-Path Baseline Fingerprint**: `bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3` (substituting `HEAD` blobs for `docs/PROGRESS.md` and `oracle_scenario.py`)
- **Pre-R1 Candidate Fingerprints**: `137`-path `947ab14d1418d9ae5b5d7e4f4c5328bb5d0bcde8c853e5ef2fc6ffd3f06d445e`; `136`-path code/test `1198f1e7d6489b81970df1315b0a997198567431eb81e9a1bf0d36c12fc53232`.
- **Historical & Authority Digests Verified**: Audit `eb8bbe54...`, M1 Report `1631c11e...`, Authorization `e6d1c71d...`, Approval `8c10e66b...`, Spec `v0.8` `6c95aec4...`, Register `v0.8` `3b202e0d...`, Plan `v0.8` `7d71f4cd...`, Spec Audit `v0.8` `d00b89d3...`, Pre-R1 `PROGRESS.md` `f04af247...`.
- **Complete Initial `git status --short --untracked-files=all`**: `53` entries (`2` tracked modifications + `51` untracked files, no unrelated changes).

---

## 3. Eight-Finding Correction Matrix

| Finding | Severity | Normative Reference & Source File | Defect & Implemented Correction |
|---|---|---|---|
| **M1-01** | High | `Spec v0.8` §§2.1, 7 B1 (Stages 1/3/4); `oracle/intake.py` | Separated bounded syntactic ingress & public admission (`admit_release_candidate_intake`) from Stage 4 latent semantic construction (`construct_unlabeled_oracle_input`, digest-bound via `auxiliary_payload_bytes`/`auxiliary_sha256`). Added `check_public_delete_cascade_refusal`. Candidate 48 with `start_delay_s=0` now reaches Stage 3 refusal; Stage 4 rejects invalid auxiliary latent with `OracleReplayError("INVALID_AUXILIARY_LATENT")`. |
| **M1-02** | High | `Spec v0.8` §§2.2, 3, 8; `oracle/fixtures.py` | Implemented scoped `_parse_bounded_fixture_json` admitting exact integers in `[-2^63, 2^64]` while preserving Phase 3B `scenarios/intake.py` (`[-2^63, 2^64-1]`). Validated `edge_sensitivity` `entity_id` as `<src>-><dst>` of distinct `SAFE_ID`s and enforced domain-specific `sub_id`/`step_index` bounds. |
| **M1-03** | High | `Spec v0.8` §§2.2, 7, 8; `oracle/fixtures.py` | Added `validate_fixture_input_record` (called by `reserve_replay_fixture_admission`) recomputing `fixture_record_id` excluding self-digest, and `validate_paired_fixture_result` binding `input_record_id` and output `fixture_record_id`. |
| **M1-04** | High | `Spec v0.8` §2.2; `oracle/fixtures.py` | Implemented per-variant structural validators on all six fixture result models (`PrimitiveArithmeticFixtureResult`, `DirectEquilibriumFixtureResult`, `DirectCertificateFixtureResult`, `ActionTrajectoryFixtureResult`, `ReplayCursorFixtureResult`, `BudgetCounterFixtureResult`, `MaskTrialOutput`, `ReplayStepOutput`) plus paired input/output checks in `validate_paired_fixture_result`. |
| **M1-05** | High | `Spec v0.8` §7.17; `contracts/oracle_scenario.py` | Revalidated nested `ground_truth_consequence` from primitive fields inside `OracleScenario._validate_affected_membership` so `model_copy(update=...)` / `model_construct` duplicate IDs are rejected. |
| **M1-06** | Medium | `Spec v0.8` §§2.2, 7; `oracle/fixtures.py` | Reused `_decode_criticality` on `FixtureResourceSpec.criticality` and added `_decode_canonical_action` on `ActionTrajectoryFixtureInput.proposed_action` for strict JSON primitive round-tripping. |
| **M1-07** | Medium | `Spec v0.8` §7.15; `oracle/errors.py`, `oracle/contracts.py` | Added runtime checks on `code`, `stage`, `HEX64` `scenario_id`, and `[0, 999]` `realization_index` in `OracleIngressError`/`OracleReplayError`. Restricted `consequence` `OracleUnresolvedNumericalResult` to arithmetic/decision reasons (rejecting `UNIT_BOUND_SCC`). Enforced `PerResourceDiagnostic.affected_class` agreement with `definitely`/`possibly`/`confirmed_unaffected` ID lists. |
| **M1-08** | Medium | `Spec v0.8` §8; `oracle/fixtures.py` | Replaced eager model-tuple/template materialization in `reserve_replay_fixture_admission` with incremental per-op streaming (`_StreamingEnvelopeStats`, `_measure_single_reserved_step`) that aborts as soon as any hard cap is crossed while preserving componentwise envelope maxima. |

---

## 4. Original Defect Reproduction, Regression Tests & Actual Outcomes

All regressions in `tests/research/test_phase_3c_m1_contracts_and_intake.py` passed (`63/63` suite total):
- `test_m1_01_candidate_48_public_refusal_precedes_auxiliary_latent` (`PASSED`): Candidate 48 with valid latent and with `start_delay_s=0` both reach `check_public_delete_cascade_refusal(...) is True`; `construct_unlabeled_oracle_input` raises `OracleReplayError("INVALID_AUXILIARY_LATENT")` on `start_delay_s=0` and on tampered auxiliary bytes.
- `test_m1_02_legal_uint64_boundaries_and_prefix_validation` (`PASSED`): Admits `randbelow(2^64)`, `bernoulli(p_den=2^64)`, `weighted([2^64])`, and `res-0000->res-0001`; rejects `2^64 + 1`, malformed edge prefixes, invalid domain `sub_id`/`step_index`; verifies `parse_bounded_json_record` still rejects `2^64`.
- `test_m1_03_and_m1_04_fixture_identity_and_result_invariants` (`PASSED`): Rejects stale all-zero `fixture_record_id`, self-rehashed `OK` primitive result with `EMPTY_INTERVAL`/`results=None`, mask bits `[2,1]`, and `OK` replay with `failing_op_index=-1`.
- `test_m1_05_m1_06_m1_07_and_m1_08_regressions` (`PASSED`): Rejects `OracleConsequence.model_copy(update={"affected_resource_ids": ("svc-1", "svc-1")})`; round-trips `FixtureResourceSpec(criticality="low")` and `ActionTrajectoryFixtureInput`; rejects `OracleReplayError` `scenario_id="x"` / `realization_index=-1`, `OracleUnresolvedNumericalResult` `consequence`+`UNIT_BOUND_SCC`, and `OracleCertifiedResult` mismatched `affected_class`; proves incremental early termination (`calls < 5000`) on `5,000` five-slot masks.
- `test_replay_structural_reservation_weighted_compact_and_fixture23` (`PASSED`): Verifies exact independent reservation tuples: `4,097` singleton `(28704, 229798, 45086, 384350)` and `4,095` Fixture-23 two-mask `(28690, 229704, 45080, 384272)`. *(Note: the 5-instruction witness from the private audit workspace was not in this repository and is reported as unavailable for direct reproduction.)*

---

## 5. Actual Verification Commands & Exit Codes

| Check | Command | Outcome | Exit |
|---|---|---|---|
| **Ruff lint** | `uv run --offline ruff check .` | `All checks passed!` | `0` |
| **Ruff format** | `uv run --offline ruff format --check .` | `168 files already formatted` | `0` |
| **Offline lock** | `uv lock --check --offline` | `Resolved 41 packages in 6ms` | `0` |
| **Strict mypy** | `uv run --offline mypy` | `Success: no issues found in 49 source files` | `0` |
| **Import-linter** | `PYTHONPATH=src:research/src uv run --offline lint-imports --no-cache` | `Analyzed 65 files, 287 dependencies. Contracts: 4 kept, 0 broken.` | `0` |
| **Selected pytest + cov** | `PYTHONPATH=src:research/src uv run --offline pytest tests/research/test_phase_3c_m1_contracts_and_intake.py tests/isolation/test_schema_isolation.py tests/isolation/test_boundaries.py tests/unit/test_core_contracts.py tests/isolation/test_packaging_isolation.py tests/research/test_phase_3b_r4_intake.py tests/research/test_phase_3b_r4_serialization.py --cov=safe_twin --cov=safe_twin_research --cov-branch --cov-report=json:/tmp/m1_r1_coverage.json -q` | `63 passed in 50.00s` | `0` |

---

## 6. True Statement & Pure Branch Coverage (`/tmp/m1_r1_coverage.json`)

*(Selected 63-test scope only; pure branch percentage = `covered_branches / num_branches`; zero-branch modules = `N/A`.)*

| Scope | Stmts | Covered | Stmt % | Branches | Covered | Missing | Pure Branch % |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Production package** (`safe_twin`) | 934 | 831 | 88.97% | 238 | 180 | 58 | **75.63%** |
| **Research package** (`safe_twin_research`) | 2844 | 2286 | 80.38% | 1158 | 702 | 456 | **60.62%** |
| `contracts/oracle_scenario.py` | 62 | 62 | 100.00% | 12 | 11 | 1 | **91.67%** |
| `oracle/__init__.py` | 7 | 7 | 100.00% | 0 | 0 | 0 | **N/A** |
| `oracle/contracts.py` | 413 | 381 | 92.25% | 146 | 113 | 33 | **77.40%** |
| `oracle/errors.py` | 42 | 38 | 90.48% | 18 | 14 | 4 | **77.78%** |
| `oracle/fixtures.py` | 678 | 502 | 74.04% | 330 | 143 | 187 | **43.33%** |
| `oracle/intake.py` | 191 | 152 | 79.58% | 90 | 59 | 31 | **65.56%** |
| `oracle/serialization.py` | 54 | 51 | 94.44% | 26 | 23 | 3 | **88.46%** |

---

## 7. Complete Modified/Created Inventory, Manifest & Protected State

- **Modified**: `research/src/safe_twin_research/contracts/oracle_scenario.py`, `docs/PROGRESS.md`.
- **Created/Updated (M1 R1)**: `research/src/safe_twin_research/oracle/{__init__,errors,contracts,serialization,intake,fixtures}.py`, `tests/research/test_phase_3c_m1_contracts_and_intake.py`, `docs/PHASE_3C_M1_R1_CANDIDATE_MANIFEST.txt`, `docs/PHASE_3C_M1_R1_CORRECTION_REPORT.md`.
- **Candidate Manifest & Fingerprints**: [PHASE_3C_M1_R1_CANDIDATE_MANIFEST.txt](./PHASE_3C_M1_R1_CANDIDATE_MANIFEST.txt) (137 paths: 129 tracked + 6 Oracle modules + 1 test module + `PHASE_3C_IMPLEMENTATION_AUTHORIZATION.md`; case-insensitive sort; lowercase SHA-256 + two spaces + path; LF separator; no terminal LF; excludes manifest, correction report, and audit reports).
  - **137-path full candidate fingerprint**: `17d74e3f6abddbe469a645896a0ba023e62e89fdfde01c537ec7b59efacc9a53`
  - **136-path code/test candidate fingerprint**: `56e2b0cd267ad195a451bf5ba8e4ab289ee9ec080169d0f71faeaaf2a95774c`
- **Protected-Path Verification**: `src/`, `pyproject.toml`, `uv.lock`, `research/config/`, `research/src/safe_twin_research/scenarios/`, and all historical `v0.1`–`v0.8` docs, approval, authorization, M1 report, and audits remain untouched (`PROTECTED_PATHS=CLEAN`).
- **Remaining Obligations**: `M2`–`M6` remain **BLOCKED** pending separate authorization; final Phase 3C gates (`>= 80%` aggregate branch coverage per package and `>= 90%` per Oracle/research contract module, native WSL acceptance) remain due at `M6`. Production execution remains **DISABLED**.
