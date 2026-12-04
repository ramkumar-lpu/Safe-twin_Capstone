# SAFE-TWIN — Phase 3C-M3 Implementation Report

> **Date**: 2026-12-01  
> **Verdict**: `PHASE_3C_M3_READY_FOR_INDEPENDENT_REVIEW`  
> **Accepted M2 Snapshot**: `/home/ram/safetwin-verify/m2-accepted-snapshot` (`146`-path `75af663dee38d474f895ee4a465760cb0236c27e44ae25b126852814db6fe13d`; `144`-path code/test `a06340e7dd8ec80e3d456150f4aa76817d030a0fddd68a0147ff0bd6fe4dd8fd`)  
> **Verification Workspace**: `/home/ram/safetwin-verify/m3-verify` (CPython `3.11.18`)  
> **Status**: Ready for independent review; **not** independently verified or M6-accepted. `M4`–`M6` remain **BLOCKED**; production execution remains **DISABLED**.

---

## 1. Requirement-to-Implementation Mapping & Inventory

- **New M3 Modules & Tests** (no accepted M1 or M2 code modified):
  - `research/src/safe_twin_research/oracle/replay.py`: Restricted HMAC-SHA256 deterministic stream (`RestrictedRootContext`, `RestrictedRootProvider`, `compute_restricted_root_id`, `build_replay_message`, `PrefixCursor`, `RestrictedReplayStream`, `randbelow`, `bernoulli`, `choose`, `weighted`, `degraded_mask_trial`, `run_replay_fixture_script`).
  - `research/src/safe_twin_research/oracle/realization.py`: Conditional latent realization (`generate_latent_realization`), non-persistent 30-step exogenous shock schedule (`generate_shock_tensor`), and Stage 3/4 public-refusal + trusted replay verification (`verify_trusted_replay_input`).
  - `tests/research/test_phase_3c_m3_replay_and_realization.py`: OT-03 & OT-04 independent-reference tests and Fixture 23 witness.
  - Governance docs: `docs/PHASE_3C_M2_ACCEPTANCE_DECISION.md`, `docs/PHASE_3C_M3_IMPLEMENTATION_AUTHORIZATION.md`, `docs/PROGRESS.md`.

| v0.8 Requirement | Implementation | Verification (`test_phase_3c_m3_replay_and_realization.py`) |
|---|---|---|
| **§3 HMAC stream & 8-field ASCII prefix** | `replay.py` (`build_replay_message`, `PrefixCursor`, `RestrictedReplayStream`) | `test_m3_hmac_stream_independent_vectors_and_boundaries` |
| **§3 Primitives (`randbelow`, `bernoulli`, `choose`, `weighted`, `degraded_mask_trial`)** | `replay.py` (`RestrictedReplayStream.*`) | `test_m3_hmac_stream_independent_vectors_and_boundaries`, `test_m3_degraded_mask_m2_distribution_and_fixture_23` |
| **§3 / §10 Fixture 23** | `replay.py` (`run_replay_fixture_script`) | `test_m3_degraded_mask_m2_distribution_and_fixture_23` |
| **§3 Latent realization & ShockTensor** | `realization.py` (`generate_latent_realization`, `generate_shock_tensor`) | `test_m3_latent_generation_determinism_under_permutation` |
| **§3 / §7 Stage 3 refusal precedence & Stage 4 trusted replay** | `realization.py` (`verify_trusted_replay_input`) | `test_m3_trusted_replay_tampering_refusal_sentinel_and_precedence` |

---

## 2. Verification Details & Key Observations

- **Nonsecret Reference Vectors & Stream Boundaries**: Verified `compute_restricted_root_id` (`"root-" + sha256(b"safe-twin-oracle-root-id-v0.1:" + key)[:16]`), `repr(RestrictedRootContext)` key omission, independent `hmac`/`hashlib`/`json` reference vectors, domain/realization separation, singleton `choose` (`1` word), deterministic `bernoulli(0, 100)`/`bernoulli(100, 100)` (`0` words), `weighted` strict cumulative boundary (`draw == 15` on `(15, 25, 30, 30)` selects `0.50`), rejection sampling (`limit = 2^64 - (2^64 % m)`), and counter `4095`/`4096` exhaustion before hashing.
- **Conditional Latent & Fixture 23**: Verified exhaustive `m=2` degraded mask conditional law (`(0,0): 1600, (0,1): 2400, (1,0): 2400, (1,1): 0` out of `6400` accepted), permutation invariance, and literal Fixture 23 (`0,0,60,0` + `4092` zeros -> `([1,1], False)` at `[0,2)`, `([0,1], True)` at `[2,4)`, `4092` `choose(1)->0`, `4094` outputs, `failing_op_index=4094`, `final_counter=4096`, `word_calls == 4096`).
- **Tampering, Refusal Sentinel & Failure Precedence**: Verified Candidate 48 public refusal returns `None` with `provider.calls == 0`; `UNTRUSTED_ROOT` precedes `INVALID_AUXILIARY_LATENT`; self-rehashed latent tampering and self-rehashed shock tampering both raise `OracleReplayError("REPLAY_MISMATCH")`.

---

## 3. Static Gates, 97-Test Combined Suite & Pure Branch Coverage

Executed in `/home/ram/safetwin-verify/m3-verify` (CPython `3.11.18`, preserving isolated M1 tests `0c765d62...` and `2bbe67ab...`):
- `uv lock --check --offline`: `Resolved 41 packages in 1ms` (exit `0`)
- `uv run --offline ruff check .`: `All checks passed!` (exit `0`)
- `uv run --offline ruff format --check .`: `197 files already formatted` (exit `0`)
- `uv run --offline mypy`: `Success: no issues found in 53 source files` (exit `0`)
- `PYTHONPATH=src:research/src uv run --offline lint-imports --no-cache`: `Analyzed 74 files, 326 dependencies. Contracts: 4 kept, 0 broken.` (exit `0`)
- **Focused M3 tests** (`test_phase_3c_m3_replay_and_realization.py`): **4 passed in 0.84s** (exit `0`)
- **Combined 97-test suite** (`93` accepted M1+M2 tests incl. packaging isolation + `4` new M3 tests): **97 passed in 19.71s** (exit `0`, `/tmp/m3_combined_cov.json`):

| Scope | Statement | Pure Branch | Missing Branches |
|---|---:|---:|---:|
| `src/safe_twin/` | 831/934 (88.97%) | 180/238 (75.63%) | 58 |
| `research/src/safe_twin_research/` | 3174/3675 (86.37%) | 1146/1554 (73.75%) | 408 |
| `oracle/replay.py` | 159/187 (85.03%) | 49/78 (62.82%) | 29 |
| `oracle/realization.py` | 99/101 (98.02%) | 28/30 (93.33%) | 2 |
| `oracle/arithmetic.py` | 177/180 (98.33%) | 87/90 (96.67%) | 3 |
| `oracle/equilibrium.py` | 239/240 (99.58%) | 119/122 (97.54%) | 3 |
| `oracle/fixtures.py` | 643/760 (84.61%) | 272/398 (68.34%) | 126 |
| `oracle/intake.py` | 206/232 (88.79%) | 78/98 (79.59%) | 20 |
| `oracle/contracts.py` | 381/413 (92.25%) | 113/146 (77.40%) | 33 |
| `oracle/errors.py` | 38/42 (90.48%) | 14/18 (77.78%) | 4 |
| `oracle/serialization.py` | 52/54 (96.30%) | 24/26 (92.31%) | 2 |
| `contracts/oracle_scenario.py` | 62/62 (100.00%) | 11/12 (91.67%) | 1 |

*Note: Final M6 coverage thresholds (`>= 80%` per package, `>= 90%` per applicable module) remain future obligations. `M4`–`M5` (action simulation, complete Oracle evaluation/certification) remain unimplemented; no real restricted root was generated.*
