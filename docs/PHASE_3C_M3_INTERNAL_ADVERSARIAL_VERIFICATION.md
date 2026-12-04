# SAFE-TWIN — Phase 3C-M3 Focused Internal Adversarial Verification Report

> **Date**: 2026-12-01  
> **Verdict**: `M3_INTERNAL_ADVERSARIAL_VERIFICATION_PASSED`  
> **Original M3 Candidate**: `151`-path `1b209c716204e7140ffd3e0c3e26b2d6de9eb7299e9d96acc6881051402e7751`; `148`-path code/test `93d900dfd358f0d8fb1a825555f20b61ac7105a78c2b7c66d2c6cdd4acddca60` (preserved untouched)  
> **Preserved M3 Snapshot**: `/home/ram/safetwin-verify/m3-initial-snapshot`  
> **Adversarial Workspace**: `/home/ram/safetwin-verify/m3-adversarial` (CPython `3.11.18`)  
> **Adversarial Test File**: `/home/ram/safetwin-verify/m3-adversarial/tests/research/test_phase_3c_m3_internal_adversarial.py` (`d1cc1753a6ce99c676efc56d36649fc9ccb1302ee68b99242f2d40b3030e970c`)  
> **Discovered Defects**: **None** (`0` defects in `replay.py` or `realization.py`)  
> **Status**: Internal adversarial verification only; does **not** replace independent Codex acceptance. `M4`–`M6` remain **BLOCKED**; production execution remains **DISABLED**.

---

## 1. Missing-Branch Risk Classification (Pre-Adversarial `/tmp/m3_combined_cov.json`)

- **`oracle/realization.py` (28/30 -> 30/30)**:
  - `[91, 110]`: Invalid/unsupported `ResourceState.UNKNOWN` (`ValueError`) — invalid input / defensive guard.
  - `[101, 99]`: `if accepted:` false branch during `degraded_mask_trial` retry in `generate_latent_realization` — valid boundary behaviour.
- **`oracle/replay.py` (49/78 -> 77/78)**:
  - `[79, 80]`, `[97, 98]`, `[240, 241]`: `UNTRUSTED_ROOT` provenance/key-length/context guards — security & provenance checks.
  - `[109, 110]`..`[160, 161]`, `[295, 296]`..`[346, 347]`: `build_replay_message` and primitive input validation guards — invalid input handling.
  - `[270, 291]`: `cursor()` returning an already-active `PrefixCursor` without resetting counter — valid boundary behaviour.
  - `[382, 415]`, `[386, 387]`, `[388, 389]`, `[392, 393]`: `run_replay_fixture_script` `status="OK"` across `RandBelowStep`, `BernoulliStep`, `WeightedStep` — valid boundary behaviour.
  - `[400, 404]` (sole remaining missing arc): defensive re-raise of non-`REPLAY_EXHAUSTED` `OracleReplayError` in `run_replay_fixture_script`, unreachable during valid fixture draws because `RestrictedReplayStream` raises only `REPLAY_EXHAUSTED` during draws.

---

## 2. Independent Verification Results (`test_phase_3c_m3_internal_adversarial.py`)

- **Independent Reference Replay & Full Realization Comparison**: Sterile `_RefStream` (stdlib `hmac`, `hashlib`, `json`, exact `int` arithmetic) verified all 7 domains, 8-field ASCII JSON prefix, big-endian uint64 extraction, realization-index separation, and field-by-field equivalence across 15 public scenarios covering `running`, `stopped`, and `degraded` resources plus 30-step non-persistent `ShockTensor` (`1` draw when occurrence `False`, `2` draws when `True`).
- **Primitive & Prefix Boundaries**: Verified `randbelow(1)`, `randbelow(2^64)`, rejection at `2^64-1`, invalid/bool bounds (`0` words consumed), `bernoulli(0, p_den)` and `bernoulli(p_den, p_den)` (`0` words), exact weight sum `2^64`, active cursor continuity on repeated `stream.cursor(...)`, and mid-`degraded_mask_trial(2)` exhaustion at counter `4095 -> 4096` without hashing word `4096`.
- **Root, Admission, Tampering & Precedence**: Verified `UNTRUSTED_ROOT` on `!= 32`-byte keys and mismatched `restricted_root_id`, key omission from `repr(RestrictedRootContext)`, rejected `[1, 1]` mask retry inside `generate_latent_realization`, single-field tampering with recomputed self-digests (`degradation_factor`, `drain_delay_s`, `sensitivity`, shock severity -> `REPLAY_MISMATCH`), expired receipt (`INVALID_AUXILIARY_LATENT`), Candidate 48 public refusal before provider access, and `verify_trusted_replay_input` signature isolation (`"word_override" not in params`).

---

## 3. Static Gates, 101-Test Combined Suite & Pure Branch Coverage

Executed in `/home/ram/safetwin-verify/m3-adversarial` (CPython `3.11.18`, preserving isolated M1 tests `0c765d62...` and `2bbe67ab...`):
- `uv lock --check --offline`: `Resolved 41 packages in 1ms` (exit `0`)
- `uv run --offline ruff check .`: `All checks passed!` (exit `0`)
- `uv run --offline ruff format --check .`: `199 files already formatted` (exit `0`)
- `uv run --offline mypy`: `Success: no issues found in 53 source files` (exit `0`)
- `PYTHONPATH=src:research/src uv run --offline lint-imports --no-cache`: `Analyzed 74 files, 326 dependencies. Contracts: 4 kept, 0 broken.` (exit `0`)
- **Focused M3 adversarial tests**: **4 passed in 1.92s** (exit `0`)
- **Combined 101-test suite** (`97` M3 tests incl. packaging isolation + `4` new adversarial M3 tests): **101 passed in 23.69s** (exit `0`, `/tmp/m3_adv_combined_cov.json`):

| Scope | Statement | Pure Branch | Missing Branches |
|---|---:|---:|---:|
| `src/safe_twin/` | 831/934 (88.97%) | 180/238 (75.63%) | 58 |
| `research/src/safe_twin_research/` | 3201/3675 (87.10%) | 1176/1554 (75.68%) | 378 |
| `oracle/replay.py` | 185/187 (98.93%) | 77/78 (98.72%) | 1 (`[400, 404]`) |
| `oracle/realization.py` | 100/101 (99.01%) | 30/30 (100.00%) | 0 |
| `oracle/arithmetic.py` | 177/180 (98.33%) | 87/90 (96.67%) | 3 |
| `oracle/equilibrium.py` | 239/240 (99.58%) | 119/122 (97.54%) | 3 |
| `oracle/fixtures.py` | 643/760 (84.61%) | 272/398 (68.34%) | 126 |
| `oracle/intake.py` | 206/232 (88.79%) | 78/98 (79.59%) | 20 |
| `oracle/contracts.py` | 381/413 (92.25%) | 113/146 (77.40%) | 33 |
| `oracle/errors.py` | 38/42 (90.48%) | 14/18 (77.78%) | 4 |
| `oracle/serialization.py` | 52/54 (96.30%) | 24/26 (92.31%) | 2 |
| `contracts/oracle_scenario.py` | 62/62 (100.00%) | 11/12 (91.67%) | 1 |

*Note: Final M6 coverage thresholds (`>= 80%` per package, `>= 90%` per applicable module) remain future obligations and are not claimed as passed.*
