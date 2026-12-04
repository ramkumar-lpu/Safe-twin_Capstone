# SAFE-TWIN — Phase 3C Milestone M1 Formal Acceptance Decision

> **Date**: 2026-12-01  
> **Verdict**: `PHASE_3C_M1_ACCEPTED_FOR_M2_AUTHORIZATION`  
> **Controlling Independent Audit**: `docs/audits/CODEX_PHASE_3C_M1_R3_CLOSURE_AUDIT.md` (`343631fd4d2b71f0f975037f17830780926188785eeb5e0f178fc4531933bb01`)  
> **Accepted M1 Candidate (M1-R3)**: `139`-path `aeec364bf5a01cda8db7c51a9b813a165029d54fa609d47e429a431c404f5e63`; `138`-path code/test `f31b2d7758bdf879a56abc97e3bce6d93d1ce2589d7b79e3a0b63867c26de2dd`  
> **Preserved Snapshot**: `/home/ram/safetwin-verify/m1-accepted-snapshot`

---

## 1. Closed Findings (`M1-01` through `M1-08`)

All eight Phase 3C M1 findings are independently closed:
- **M1-01**: Bounded external intake, Stage 3 public refusal before latent construction, and atomic `threading.Lock`-synchronized `4096`-entry FIFO trusted admission registry (`intake.py`).
- **M1-02**: Integer (`[-2^63, 2^64]` for fixtures) and §3 prefix domain boundaries (`fixtures.py`).
- **M1-03**: Paired fixture input revalidation, canonical digest recomputation, and nested `BudgetCounterFixtureInput.equilibrium_input` digest verification (`fixtures.py`).
- **M1-04**: Structural result invariants across replay cursor consumption, zero-exposure action opt-in/evidence, budget row witness presence, direct-certificate exposure availability, service-only event markers, and budget role/iteration compatibility (`fixtures.py`).
- **M1-05**: Nested legacy `OracleScenario` / `OracleConsequence` validation (`contracts/oracle_scenario.py`).
- **M1-06**: Primitive enum and `CanonicalAction` round-trip reconstruction (`fixtures.py`).
- **M1-07**: Typed error codes/stages and post-replay normal result cross-validation (`errors.py`, `contracts.py`).
- **M1-08**: Exact streaming reservation depth (`base_depth=2`, `2 + sd`) and early profiler-verified rejection (`fixtures.py`).

## 2. Independent vs. Internal Evidence

- **Independent Codex Audit (`CODEX_PHASE_3C_M1_R3_CLOSURE_AUDIT.md`)**: Executed in `/home/ram/safetwin-audit/r3.2VSQCzlK` (CPython `3.11.18`); verified `6 passed, 16 deselected in 1.68s` focused M1-R3 concurrency/intake tests plus independent `probe.py` contention/eviction/refusal checks, building on the `77` passing R2 tests independently verified in `CODEX_PHASE_3C_M1_R2_CLOSURE_AUDIT.md`.
- **Internal Antigravity Evidence**: `80 passed in 18.68s` combined M1-R3 run (`63` original selected + `6` R2 closure + `4` R2-compatible internal + `4` lifecycle/boundary + `3` M1-R3 concurrency).

## 3. Operational Lifetime, Coverage & Security Obligations

- **Process-Local FIFO Receipt Lifetime**: `_TRUSTED_ADMISSIONS` retains at most `4096` records FIFO per Python process. Later integration stages (`M4`–`M5`) must treat `OracleReplayError("INVALID_AUXILIARY_LATENT")` as a fail-closed expiry signal and re-admit if a Stage 1 receipt is held across `> 4096` subsequent admissions.
- **Outstanding M6 Coverage Gates**: Final M6 thresholds (`>= 80%` pure branch coverage separately per package and `>= 90%` per applicable new/modified module) remain **due at M6** and are not claimed as satisfied by M1.
- **Security & Deployment Restrictions**: Accepted HEAD `10d99f6d47a902a766d9fb8fe1850be8c602f9a8` (`129`-path `bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3`), `v0.8` scientific specification (`6c95aec4d3f6d3ff90f8ecc02aeb352b8c82a49435f324efdce41dcef4d4226a`), unapplied `A001`, pending `Mode B`, null benchmark hashes, and **disabled production execution** remain strictly in force.
