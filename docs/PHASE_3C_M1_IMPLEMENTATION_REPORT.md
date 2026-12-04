# SAFE-TWIN — Phase 3C Milestone M1 Implementation Report

> **Date**: 2026-12-01  
> **Verdict**: `PHASE_3C_M1_READY_FOR_INDEPENDENT_REVIEW`  
> **Authorization**: [PHASE_3C_IMPLEMENTATION_AUTHORIZATION.md](./PHASE_3C_IMPLEMENTATION_AUTHORIZATION.md) (Milestone `M1` only)  
> **Approved Scientific Authority**: [SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.8.md](./SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.8.md) (`6c95aec4d3f6d3ff90f8ecc02aeb352b8c82a49435f324efdce41dcef4d4226a`) & [PHASE_3C_SCIENTIFIC_APPROVAL_DECISION.md](./PHASE_3C_SCIENTIFIC_APPROVAL_DECISION.md) (`8c10e66b9231785e2bbccf6dd5f78d9f3824faea7f81f64254fa9e7972428c38`)

---

## 1. Executive Verdict

**`PHASE_3C_M1_READY_FOR_INDEPENDENT_REVIEW`** — Milestone 3C-M1 (research contracts, bounded external intake, caller-bound public admission, provenance structures, canonical serialization, deterministic §8 replay output reservation, and `oracle_scenario.py` M1 structural hardening) is implemented and verified. Milestones `M2`–`M6` remain unimplemented and blocked pending separate authorization; production execution remains **DISABLED**.

---

## 2. Initial Integrity Verification

- **Accepted `HEAD`**: `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`
- **Accepted 129-File Fingerprint**: `bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3`
- **Verified Pre-M1 Digests**: Spec `v0.8` `6c95aec4...`, Register `v0.8` `3b202e0d...`, Plan `v0.8` `7d71f4cd...`, Correction Report `v0.8` `f47d0b13...`, Independent Audit `v0.8` `d00b89d3...`, Scientific Approval `8c10e66b...`, Pre-M1 `PROGRESS.md` `e235b7be...`.
- **Pre-M1 Protected-Path Diff**: Empty (`PROTECTED_PATHS=CLEAN`).

---

## 3. Actual Source & Test Inventory

- **Created Package (`research/src/safe_twin_research/oracle/`)**:
  - `__init__.py`, `errors.py`, `contracts.py`, `serialization.py`, `fixtures.py`, `intake.py`
- **Modified Existing Research Contract**:
  - `research/src/safe_twin_research/contracts/oracle_scenario.py` (added `SAFE_IDENTIFIER_PATTERN` & uniqueness check on `OracleConsequence.affected_resource_ids` and membership check against `observable_environment.resources` in `OracleScenario`)
- **Created M1 Test Suite**:
  - `tests/research/test_phase_3c_m1_contracts_and_intake.py` (9 test functions)

---

## 4. Architecture & Module Responsibility Mapping

- `oracle/errors.py`: Typed `OracleIngressError` (Stage 1/2) and `OracleReplayError` (Stage 4) with bounded 1..256-char reasons.
- `oracle/contracts.py`: `ResearchVersionedContractModel` (`strict=True, extra="forbid", frozen=True, revalidate_instances="always"`, mandatory `schema_version="1.0.0"`), `NumericalInterval` exactness invariants, input/provenance models (`PublicReleaseMetadata`, `PublicReleaseIdentityBinding`, `RestrictedReplayProvenance`, `InitialReplicaSlotRecord`, `LatentResourceRecord`, `LatentEdgeRecord`, `FixtureEdgeRecord`, `ShockTensor`, `UnlabeledOracleInput`), and structural result models (`CompletedWorldSummary`, `DiagnosticPartition`, `PerResourceDiagnostic`, `DecisionCertificate`, `OracleUnsupportedFixtureResult`, `OracleRefusedPolicyResult`, `OracleZeroExposureResult`, `OracleUnresolvedDenominatorResult`, `OracleUnresolvedNumericalResult`, `OracleCertifiedResult`).
- `oracle/serialization.py`: Canonical UTF-8 research JSON (`sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False`, `-0.0 -> +0.0`, no trailing LF) and acyclic preimage helpers (`shock_tensor_preimage_dict`, `restricted_latent_record_preimage_dict`, `oracle_result_preimage_dict`, `fixture_record_preimage_dict`).
- `oracle/intake.py`: Stage 1/2 external admission (`admit_release_candidate_intake`) reusing `parse_bounded_json_record`, `verify_external_scenario_record`, `serialize_scenario_record`, and `verify_checked_release_context` with one shared `100,000`-visit / `1 MiB` primitive budget, caller-supplied `expected_index` / `expected_realization_index`, exact raw-bytes+LF check (no double LF), and frozen admitted profile limits.
- `oracle/fixtures.py`: Six concrete sterile fixture input/output families and `reserve_replay_fixture_admission` (§8 pre-draw input count & componentwise max output reservation across `(OK, null)` and `(REPLAY_EXHAUSTED, n-1)` with `final_counter=4096` and 64-hex digest placeholders).

---

## 5. Requirement-to-Code Traceability (`Spec v0.8`)

- **M1-A (`Spec v0.8` §7, §7.1–7.14)**: `oracle/contracts.py` (`ResearchVersionedContractModel`, `FiniteFloat` rejecting `int`/`bool`/`NaN`/`Inf`, `coerce_json_tuple`, `_decode_criticality`).
- **M1-B (`Spec v0.8` §5.1, §7.10)**: `oracle/contracts.py` (`NumericalInterval._validate_interval_invariants`).
- **M1-C (`Spec v0.8` §7.2–7.9)**: `oracle/contracts.py` (`PublicReleaseMetadata` .. `UnlabeledOracleInput`).
- **M1-D & M1-E (`Spec v0.8` §2.1, §7 B1)**: `oracle/intake.py` (`admit_release_candidate_intake`, `_SharedPrimitiveBudget`, `_check_admitted_profile`).
- **M1-F (`Spec v0.8` §7 B2/B3)**: `oracle/serialization.py` (`canonical_research_json_bytes`, `canonical_research_sha256`, preimage helpers).
- **M1-G (`Spec v0.8` §2.2, §8)**: `oracle/fixtures.py` (6 fixture contract families, `reserve_replay_fixture_admission`).
- **M1-H (`Spec v0.8` §7.11–7.15, Edit 1)**: `oracle/contracts.py` (all 6 result variants, `OracleUnresolvedNumericalResult._validate_stage_and_evidence`).
- **Assigned `oracle_scenario.py` Hardening**: `research/src/safe_twin_research/contracts/oracle_scenario.py` (`_validate_affected_ids`, `_validate_affected_membership`).

---

## 6. Implemented Contract & Trust-Boundary Analysis

- **External Boundary**: Rejects `BaseModel` instances (`UNCHECKED_MODEL`), non-`bytes`, sidecars outside `1..65,536` bytes, combined payloads `> 1 MiB`, duplicate JSON keys, non-finite floats, `bool` for `int`, `int` for `float`, depth `> 32`, strings `> 1,024` UTF-8 bytes, aggregate strings `> 1 MiB`, numeric tokens `> 128` bytes, and `visits > 100,000`.
- **Stage 1 vs Stage 4 Boundary**: `admit_release_candidate_intake` does not accept or open any `restricted_context_provider` and returns `latent_replay_verified=False` (Stage 4 trusted replay reconstruction belongs to `M3`).
- **Incomplete Result Read Boundary**: No externally trusted normal result-read API is exposed in `M1`; result models carry explicit `[PARTIAL — M5]` docstrings where `Fraction` certificate / diagnostic / whole-variant digest cross-validation is deferred to `M5`.

---

## 7. Canonical Serialization & Resource Reservation Evidence

- **Canonical JSON Vector**: `canonical_research_json_bytes({"b": -0.0, "a": [1, True, None, "x"]})` -> `b'{"a":[1,true,null,"x"],"b":0.0}'` (no trailing LF).
- **Replay Reservation (§8)**:
  - `5,000`-instruction `16`-weight script (`115,000+` visits): rejected at ingress (`OracleIngressError: INVALID_BYTES`).
  - `4,097`-instruction `choose(1)` compact exhaustion script: admitted (`input_visits <= 28,743`, `reserved_output_visits <= 45,131`, `reserved_output_canonical_bytes <= 1,048,576`).
  - Literal two-mask Fixture `23` script (`2` `degraded_mask_trial(2)` + `4,093` `choose(1)`): admitted (`input_visits <= 28,729`, `reserved_output_visits <= 45,125`).

---

## 8. Tests, Static Checks & Actual Command Results

- **M1 + Core/Isolation Regression (`pytest --cov`)**: `53 passed in 22.97s` (`9` M1 tests + `21` `test_schema_isolation.py` + `4` `test_boundaries.py` + `19` `test_core_contracts.py`).
- **Packaging Isolation & Phase 3B R4 Regression (`pytest`)**: `6 passed in 19.29s` (`2` `test_packaging_isolation.py` + `2` `test_phase_3b_r4_intake.py` + `2` `test_phase_3b_r4_serialization.py`).
- **Ruff (`ruff check .` & `ruff format --check`)**: `All checks passed!`, `8 files already formatted`.
- **Mypy (`uv run --offline mypy`)**: `Success: no issues found in 49 source files`.
- **Import-Linter (`PYTHONPATH=src:research/src uv run --offline lint-imports --no-cache`)**: `Analyzed 65 files, 281 dependencies. Contracts: 4 kept, 0 broken.`

---

## 9. Branch Coverage by Applicable Module

| Module | Stmts | Miss | Branch | BrPart | Cover |
|---|---:|---:|---:|---:|---:|
| `research/src/safe_twin_research/contracts/oracle_scenario.py` | 61 | 0 | 12 | 1 | **99%** |
| `research/src/safe_twin_research/oracle/__init__.py` | 7 | 0 | 0 | 0 | **100%** |
| `research/src/safe_twin_research/oracle/contracts.py` | 399 | 32 | 136 | 29 | **88%** |
| `research/src/safe_twin_research/oracle/errors.py` | 23 | 0 | 4 | 1 | **96%** |
| `research/src/safe_twin_research/oracle/fixtures.py` | 361 | 40 | 98 | 22 | **83%** |
| `research/src/safe_twin_research/oracle/intake.py` | 154 | 29 | 76 | 20 | **77%** |
| `research/src/safe_twin_research/oracle/serialization.py` | 54 | 2 | 26 | 2 | **95%** |
| **TOTAL (M1 scope)** | **1059** | **103** | **352** | **75** | **86%** |

*(Note: Final Phase 3C acceptance requires `>= 90%` module branch coverage across all new/modified Oracle and research contract modules and `>= 80%` aggregate per package across the full native suite; remaining M1 defensive branches will be closed alongside M2–M6.)*

---

## 10. Deferred `M2`–`M6` Obligations, Limitations & Protected State

- **Deferred to `M2`–`M6`**: Directed binary64 arithmetic & SCC/GFP solver (`M2`), HMAC-SHA256 replay & latent reconstruction (`M3`), 6-action simulation & transition events (`M4`), full 8-stage Oracle, `Fraction` certificate/diagnostic cross-validation, trusted result-read API, & lossless legacy adapter (`M5`), full 30-fixture integration & final `>= 90%` coverage/native WSL acceptance (`M6`).
- **Preserved State**: Production `src/safe_twin/`, `pyproject.toml`, `uv.lock`, `research/config/`, and `research/src/safe_twin_research/scenarios/` remain untouched (`0.2.2`, `0.2.3-proposed`, `A001` `proposed_not_accepted`, Mode B `pending_prompt_2_mode_b`, `null` benchmark hashes, `is_production_eligible: false`, execution `DISABLED`).
