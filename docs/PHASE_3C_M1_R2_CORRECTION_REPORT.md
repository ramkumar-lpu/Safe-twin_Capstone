# SAFE-TWIN — Phase 3C M1-R2 Targeted Correction Report

> **Date**: 2026-12-01  
> **Verdict**: `PHASE_3C_M1_R2_READY_FOR_INDEPENDENT_REVIEW`  
> **Controlling Audit**: `docs/audits/CODEX_PHASE_3C_M1_R1_CLOSURE_AUDIT.md` (`b1e9fa59dd6c3c1b0e753d3d6bb2694c03c907546ddc2bb36dd4d6fc083de6ec`)  
> **Preserved R1 Snapshot**: `/home/ram/safetwin-verify/m1-r1-snapshot` (`137`-path fingerprint `17d74e3f6abddbe469a645896a0ba023e62e89fdfde01c537ec7b59efacc9a53`)  
> **Isolated Native Verification Workspace**: `/home/ram/safetwin-verify/m1-r2-verify` (CPython `3.11.18`)  
> **Status**: Ready for independent review; **not** independently accepted. `M2` integration and `M3+` remain **BLOCKED**; production execution remains **DISABLED**.

---

## 1. Before/After Source Inventory & Traceability

- **Accepted Baseline**: HEAD `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`, `129`-path baseline fingerprint `bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3`.
- **Frozen R1 Candidate**: `137`-path fingerprint `17d74e3f6abddbe469a645896a0ba023e62e89fdfde01c537ec7b59efacc9a53`; corrected `136`-path fingerprint `56e2b0cd267ad195a451bf5ba8e4ab289ee9ec080169d0f71faeaaf2a95774c0` (historical R1 report line 90 truncated 63-char reference preserved untouched).
- **Files Modified/Added in M1-R2**:
  - Modified: `research/src/safe_twin_research/oracle/intake.py` (`M1-01`)
  - Modified: `research/src/safe_twin_research/oracle/fixtures.py` (`M1-03`, `M1-04`, `M1-08`)
  - Modified: `docs/PROGRESS.md` (status update to M1-R2)
  - Added: `tests/research/test_phase_3c_m1_r2_closure.py`
  - Added: `docs/PHASE_3C_M1_R2_CORRECTION_REPORT.md`
  - Added: `docs/PHASE_3C_M1_R2_CANDIDATE_MANIFEST.txt`
- **Preserved Closed Findings**: `M1-02`, `M1-05`, `M1-06`, and `M1-07` were preserved without redesign and verified via the 63 original selected regression tests.
- **Preserved External Workspaces**: `/home/ram/safetwin-verify/m2-provisional` (`7c15b24f0fec1a8fc1f4e8b4883a346f79c5cdf88805d23e930048b6d64cf9f8`), `/home/ram/safetwin-verify/m2-adversarial`, `/home/ram/safetwin-verify/m1-r1-internal`, and `/home/ram/safetwin-audit/r1-closure.6vNTZGXW` were not modified.

---

## 2. Root Causes, R1 Counterexamples & R2 Closures

| Finding | Root Cause in R1 | R1 Reproduction (`/home/ram/safetwin-verify/m1-r1-snapshot`) | R2 Fix & Verification (`test_phase_3c_m1_r2_closure.py` + Adapted Probes) |
|---|---|---|---|
| **M1-01** (`oracle/intake.py`) | `construct_unlabeled_oracle_input` checked only `sha256(auxiliary_payload_bytes) == auxiliary_sha256` on the caller-supplied `AdmittedReleaseIntake` dataclass; `dataclasses.replace` could swap payload, digest, and `expected_index`. | Candidate 48 copied receipt with `start_delay_s=2`, replacement `auxiliary_sha256`, and `expected_index=100` constructed `UnlabeledOracleInput` (`start_delay_s == 2`). | `admit_release_candidate_intake` retains an authoritative `_TrustedAdmissionRecord` in `_TRUSTED_ADMISSIONS` keyed by a 256-bit `secrets.token_hex(32)` `admission_token`. `_verify_trusted_admission_binding` verifies every field (`expected_index`, `expected_realization_index`, `joint_visits`, `joint_string_bytes`, `auxiliary_sha256`, payload bytes, `public_meta`, `release_binding`, `verified_scenario`) against the retained Stage-1 record. All 6 tamper/substitution cases reject with `OracleReplayError("INVALID_AUXILIARY_LATENT")`; Candidate 48 with `start_delay_s=0` still refuses at Stage 3 before Stage 4; valid and permitted `DELETE_SERVICE` pass. |
| **M1-03** (`oracle/fixtures.py`) | `validate_paired_fixture_result` trusted `fixture_input.fixture_record_id` without revalidating the model or recomputing its canonical digest; `BudgetCounterFixtureInput` did not verify nested `equilibrium_input.fixture_record_id`. | Copied `choose(1)->choose(2)` input and `model_construct` unchecked input both accepted `value=1`; `budget_counter` accepted `equilibrium_input.fixture_record_id="0"*64`. | `_verify_fixture_input_digests` and `_revalidate_fixture_input_model` revalidate `fixture_input` from dumped JSON, recompute canonical input digest, and verify nested `equilibrium_input.fixture_record_id` at both `validate_fixture_input_record` and `validate_paired_fixture_result`. All copied, unchecked, stale-nested, and stale-output cases reject with `OracleIngressError("INVALID_ENVELOPE")` / `ValueError`. |
| **M1-04** (`oracle/fixtures.py`) | Missing input-conditioned and structural result invariants across the 6 audited cases. | (1) `choose(1)` with `0` words accepted (`final_counter=0`); (2) zero-exposure action with `opt-in=False` accepted `intervention`; (3) `charged_f_rows=1, last_charged_row=None` accepted; (4) `e_lo=e_hi=1.0` accepted `ZERO_BASELINE_EXPOSURE`; (5) `RUNNING` marker with `slot_count=1` accepted; (6) `sweep_role="upper", iteration=0` accepted. | Enforced: (1) op-specific cursor consumption (`choose`/`weighted`/`randbelow` >= 1, `choose(1)`/`weighted([1])`/`randbelow(1)` == 1, deterministic `bernoulli(0,d)`/`bernoulli(d,d)` == 0 with matching bool, nondeterministic `bernoulli` >= 1, `degraded_mask_trial(m)` >= `m`); (2) `ZERO_BASELINE_EXPOSURE` with `opt-in=False` forbids `intervention` and `transition_events`; (3) `charged_f_rows > 0` requires non-null `last_charged_row`; (4) `direct_certificate` enforces `e_hi==0` -> `ZERO_BASELINE_EXPOSURE`, `e_lo==0<e_hi` -> `UNRESOLVED_DENOMINATOR`, `e_lo>0` -> certified/unresolved with matching endpoints; (5) `TransitionEventSummary` enforces `slot_count==0` for service markers, `slot_count>=1` for slot states, and §6 `event_class` compatibility; (6) `ChargedRowIdentity` enforces `iteration==0` for `dag`/`shortcut` and `1<=iteration<=200` for `upper`/`lower`/`residual` plus `scc_index < len(resource_ids)`. |
| **M1-08** (`oracle/fixtures.py`) | `_StreamingEnvelopeStats` used `base_depth=1` and `1 + sd`, omitting the `step_outputs` array-item depth level (`2`). | 4095/4097 singleton reported depth `2` (ref `3`); Fixture 23 / 5-op mixed reported depth `4` (ref `5`). | Updated `ok_acc`/`ex_acc` to `base_depth=2` and `max_depth = max(max_depth, 2 + sd)`. Independently verified `(28704, 229798, 45086, 384350)` depth `3` (4097 singleton), `(28690, 229686, 45064, 384162)` depth `3` (4095 singleton), `(28690, 229704, 45080, 384272)` depth `5` (Fixture 23), `(64, 679, 82, 872)` depth `5` (5-op mixed), depth limit `32` vs `33`, and profiler-verified early rejection (`< 5000` calls) on 5000 five-slot masks. |

---

## 3. Interface Changes, Trust Boundary & M2 Reconciliation Implications

- **Trust Boundary Explanation (M1-01)**: `AdmittedReleaseIntake` now carries `admission_token: str = ""` bound to `_TRUSTED_ADMISSIONS` (in-process `OrderedDict` capped at `4096` entries). Python in-process object encapsulation or module-level state is **not** a security boundary against arbitrary code execution in the same Python process (`RULE-SEC-04` requires OS/container sandboxing for untrusted code); this binding protects against accidental or caller-mediated receipt mutation/substitution across the Stage 1 -> Stage 4 API boundary in trusted Python execution.
- **Interface Changes & M2 Reconciliation**:
  - `AdmittedReleaseIntake` adds optional trailing field `admission_token: str = ""`.
  - `TransitionEventSummary`, `ChargedRowIdentity`, and `BudgetCounterFixtureResult` enforce stricter §2.2/§6 structural invariants on construction (`ChargedRowIdentity` with `sweep_role in {"upper","lower","residual"}` now requires `iteration >= 1`). M2's `equilibrium.py` already uses `iteration >= 1` for cyclic sweeps and `iteration == 0` for `dag`/`shortcut`, so it remains compatible; fresh full-suite verification is still required during future M2 reconciliation.

---

## 4. Verification Outcomes & Pure Branch Coverage

Executed in isolated native workspace `/home/ram/safetwin-verify/m1-r2-verify` (CPython `3.11.18`):

| Check | Outcome | Exit |
|---|---|---:|
| `uv sync --offline --frozen --all-packages --python 3.11.18` | Fresh `.venv`, 40 packages | 0 |
| `uv lock --check --offline` | `Resolved 41 packages in 5ms` | 0 |
| `uv run --offline ruff check .` | `All checks passed!` | 0 |
| `uv run --offline ruff format --check .` | `173 files already formatted` | 0 |
| `uv run --offline mypy` | `Success: no issues found in 49 source files` | 0 |
| `PYTHONPATH=src:research/src uv run --offline lint-imports --no-cache` | `Analyzed 66 files, 289 dependencies. Contracts: 4 kept, 0 broken.` | 0 |
| **1. Original 63 selected regression tests** (incl. packaging isolation) | **63 passed in 10.84s** | 0 |
| **2. 4 internal R1 tests** (`test_phase_3c_m1_r1_adversarial.py`, separate run) | **3 passed, 1 failed in 3.42s** — `test_adversarial_m1_03_and_m1_04_all_six_fixture_families` failed at line 528 because its old R1 fixture used `charged_f_rows=6, last_charged_row=None` expecting `test_w_max`, which R2 now rejects earlier via M1-04 Case 3 (`charged_f_rows > 0 requires non-null last_charged_row`). | 1 |
| **3. Combined 63 selected + 6 new M1-R2 tests** (`test_phase_3c_m1_r2_closure.py`) | **69 passed in 12.18s** | 0 |
| **4. Adapted Codex probe reproduction on R2** | `ALL_ADAPTED_CODEX_COUNTEREXAMPLES_REJECTED_ON_R2` | 0 |

### Combined Pure Branch Coverage (`/tmp/m1_r2_combined_cov.json`, 69 tests)

| Scope | Statement | Pure Branch | Missing Branches |
|---|---:|---:|---:|
| `src/safe_twin/` | 831/934 (88.97%) | 180/238 (75.63%) | 58 |
| `research/src/safe_twin_research/` | 2461/2962 (83.09%) | 831/1234 (67.34%) | 403 |
| `oracle/fixtures.py` | 631/760 (83.03%) | 259/398 (65.08%) | 139 |
| `oracle/intake.py` | 186/227 (81.94%) | 67/98 (68.37%) | 31 |
| `oracle/contracts.py` | 381/413 (92.25%) | 113/146 (77.40%) | 33 |
| `oracle/errors.py` | 38/42 (90.48%) | 14/18 (77.78%) | 4 |
| `oracle/serialization.py` | 51/54 (94.44%) | 23/26 (88.46%) | 3 |
| `contracts/oracle_scenario.py` | 62/62 (100.00%) | 11/12 (91.67%) | 1 |

*Note: Final M6 gates (>=80% pure branch per package and >=90% per applicable new/modified module) remain future M6 requirements and are **not** claimed as passed here.*
