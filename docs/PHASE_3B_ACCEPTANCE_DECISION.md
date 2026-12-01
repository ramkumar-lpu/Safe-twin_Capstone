# SAFE-TWIN — Phase 3B Formal Acceptance Decision

> **Decision Date**: 2026-12-01  
> **Foundation Checkpoint**: `64460759b952a00ac271fddcec1f9de928ae38e6`  
> **Audited 127-Path Fingerprint**: `3722916decd4470ada41d4ab621bfe78f17213de36b9e7f894b44e384b5397e6`  
> **Independent Audit Reference**: [CODEX_PHASE_3B_R4_ACCEPTANCE_REPORT.md](./audits/CODEX_PHASE_3B_R4_ACCEPTANCE_REPORT.md) (`sha256: e62765628ee1055864b5d692e8929d89304c790620beccdae0bcfa611d38c988`, preserved unmodified)  
> **Independent Verification Workspace**: `/home/ram/safetwin-audit/phase3b-r4-independent.9EyQ4eKh` (preserved read-only)  
> **Verdict**: **`PHASE_3B_PASS`** — **Phase 3B ACCEPTED**

---

## 1. Formal Project-Lead Acceptance Decision

Based on the independent Codex R4 audit returning **`PHASE_3B_PASS`** in [CODEX_PHASE_3B_R4_ACCEPTANCE_REPORT.md](./audits/CODEX_PHASE_3B_R4_ACCEPTANCE_REPORT.md), **Phase 3B (Synthetic Public Environment Generator)** is hereby **ACCEPTED** against the independently audited 127-path R4 snapshot (`3722916decd4470ada41d4ab621bfe78f17213de36b9e7f894b44e384b5397e6`).

No further Phase 3B remediation cycle is authorized or required. Historical raw remediation logs were unavailable; formal acceptance relies on the fresh independent native verification performed in `/home/ram/safetwin-audit/phase3b-r4-independent.9EyQ4eKh`.

### Authorization Boundaries

| Gate / Scope | Status |
|---|---|
| **Phases 0–2 (Foundation)** | **ACCEPTED WITH CONDITIONS** (see [FOUNDATION_ACCEPTANCE_DECISION.md](./FOUNDATION_ACCEPTANCE_DECISION.md)) |
| **Phase 3A (`v0.3` Generator Spec)** | **APPROVED** |
| **Phase 3B (Public Environment Generator)** | **ACCEPTED** |
| **Phase 3C Scientific Decision Preparation** | **ELIGIBLE FOR SEPARATE REVIEW** |
| **Phase 3C Implementation** | **BLOCKED PENDING SCIENTIFIC DECISIONS AND EXPLICIT AUTHORIZATION** |
| **Phase 3D–3E** | **BLOCKED** |
| **Phase 4 and Later** | **BLOCKED** |
| **Production Execution** | **DISABLED** |

---

## 2. Approved Release Bindings & Preserved Configuration

All approved release bindings in [phase_3b_release_record.yaml](../research/config/phase_3b_release_record.yaml) and [SAFE_TWIN_PHASE_3A_R1_GENERATOR_SPEC_v0.3.md](./SAFE_TWIN_PHASE_3A_R1_GENERATOR_SPEC_v0.3.md) were independently verified and remain preserved:

| Release Binding | Verified Value |
|---|---|
| `foundation_checkpoint` | `64460759b952a00ac271fddcec1f9de928ae38e6` |
| `generator_version` | `safe-twin-phase-3b-generator-v0.3` |
| `profile_path` | `docs/SAFE_TWIN_PHASE_3A_R1_GENERATOR_SPEC_v0.3.md` |
| `profile_sha256` | `89c11031a3bbc818312b43dc82dd55287a759d318b0ec31629780e3a48e0073c` |
| `effective_config_sha256` | `24f8e8e5fe27fe28a32b3da9a070cf353ab65947c7ed65797951cd9b67c9b11a` |
| `lock_sha256` | `463e5da0b1b95afa153597a838c415ce573cd063164a0214966aeb9b21d070a1` |
| `phase_3b_release_record.yaml` SHA-256 | `caaa6e5413b87a165fcbd85a4eda488e5d84eb6b9d3dcfea19190498a679ca48` |
| Runtime | `CPython` `3.11.18` |
| `public_seed` | `42` |
| `candidate_count` | `1000` |
| `approval_status` | `APPROVED_FOR_PHASE_3B_ONLY` |

Preserved research configuration state:
- Effective configuration version: `0.2.2` (`is_production_eligible: false`)
- Proposed configuration version: `0.2.3-proposed`
- Amendment `A001`: `proposed_not_accepted` (no applied amendments)
- Mode B status: `pending_prompt_2_mode_b`
- Benchmark hashes: `null`

---

## 3. Finding Closure Matrix (B01–B05)

| Finding | Status | Independent Closure Evidence |
|---|---|---|
| **B01** — Release integrity | **CLOSED** | Authorization/snapshot path enforces exact types and approved release bindings; single, pool, and indexed entry points and approved snapshot replay passed. |
| **B02** — Projection and shared validation | **CLOSED** | Configuration preflight completed; typed and external scenario entry points share the source/profile/digest validation path and canonical defaults. |
| **B03** — Bounded processing | **CLOSED** | UTF-8 byte limits, surrogate rejection, and primitive config preflight precede recursive `EffectiveConfig.model_validate()`; record/pool bounds and typed failures passed. |
| **B04** — Manifest | **CLOSED** | Exact manifest bytes (`541`) and SHA-256 digest reproduced independently. |
| **B05** — Exact integer and topology helpers | **CLOSED** | Invalid domains, sequence/weight bounds, invalid family/fixture, and counter preservation on failure verified by R4 tests. |

---

## 4. Acceptance Matrix (T01–T11)

| Gate | Status | Independent Evidence |
|---|---|---|
| **T01** | **PASS** | Full 1,000-record validation and digest tests passed. |
| **T02** | **PASS** | Seed/word, rejection, exact integer, exhaustion, and counter-preservation tests passed. |
| **T03** | **PASS** | Numeric extrema and stopped-service demand/reserve tests passed. |
| **T04** | **PASS** | Graph skip, draw consumption, hotspot/cyclic fixtures, bounds, and 50-node/98-edge geometry tests passed. |
| **T05** | **PASS** | All six action forms and exhaustive selected-target scale cases passed. |
| **T06** | **PASS** | Canonical reference samples, signed zero, defaults, digests, and fresh-process `PYTHONHASHSEED`/order replay passed. |
| **T07** | **PASS** | Exact count, independent manifest/pool checks, collision, and atomic cap tests passed. |
| **T08** | **PASS** | All four import contracts and both cached offline packaging tests passed (runtime Oracle isolation remains a later gate). |
| **T09** | **PASS** | Snapshot, typed/source profile, malformed primitive, bounded projection, and sentinel checks passed. |
| **T10** | **PASS** | Development diagnostics only; no label, prevalence, or empirical validity claim. |
| **T11** | **PASS** | Public-only in-memory outputs verified; full generator, artifact, and membership provenance remains due at Phases 3D/3E. |

---

## 5. Independent Verification & Coverage Summary

From `/home/ram/safetwin-audit/phase3b-r4-independent.9EyQ4eKh`:

- **Full Native Suite**: **`132 passed in 93.69 seconds`**, zero failures, zero skips.
- **Static & Boundary Checks**:
  - `uv lock --check`: exit `0` (`Resolved 41 packages in 1ms`)
  - `uv run ruff format --check .`: exit `0` (`115 files already formatted`)
  - `uv run ruff check .`: exit `0` (`All checks passed!`)
  - `uv run mypy`: exit `0` (`Success: no issues found in 43 source files`)
  - `PYTHONPATH=research/src uv run lint-imports --no-cache`: exit `0` (`Analyzed 59 files, 234 dependencies`, **`Contracts: 4 kept, 0 broken`**)
  - Both cached offline packaging tests (`test_production_build_excludes_research_and_installs_cleanly`, `test_research_package_builds_and_declares_engine_dependency`) passed under `UV_OFFLINE=1`.
  - `sha256sum --strict -c source.sha256`: all 127 entries `OK`.
- **Coverage Measurements**:
  - **Production branch coverage**: **`211/238` (`88.66%`)**; statements `897/934` (`96.04%`)
  - **Research branch coverage**: **`511/540` (`94.63%`)**; statements `1395/1438` (`97.01%`)
  - **Combined branch coverage**: **`722/778` (`92.80%`)**
  - **Combined statement coverage**: **`2292/2372` (`96.63%`)**
  - **Applicable `scenarios/` modules (`>= 90%` branch target)**: `actions.py` `12/12` (`100.00%`), `config.py` `125/138` (`90.58%`), `generator.py` `8/8` (`100.00%`), `intake.py` `76/80` (`95.00%`), `observable.py` `4/4` (`100.00%`), `rng.py` `40/40` (`100.00%`), `serialization.py` `159/166` (`95.78%`), `topology.py` `28/28` (`100.00%`).
  - **Production `contracts/actions.py`**: `6/6` (`100.00%`) branch coverage.

---

## 6. Deterministic Reference Outputs

Verified in-memory (no dataset files generated or published in repository):

| Reference | Value |
|---|---|
| `generator_version` | `safe-twin-phase-3b-generator-v0.3` |
| `runtime` | `CPython 3.11.18` |
| `public_seed` | `42` |
| `candidate_count` | `1000` |
| `jsonl_bytes` | `9038665` |
| `public_dataset_sha256` | `3ac1cd9ffc6459566d5a73cf9aadcfa1f243c24037e448147bc4eb8a6d5875dc` |
| `manifest_bytes` | `541` |
| `manifest_sha256` | `ac99262c5fe3a5e8c9a7b3bec838eaa3d8533fbf18a712dd1a6411c2880d5751` |
| **Index 0** `scenario_id` | `8404857ccc2ced832f03315a3932c4889bd9af5c3aba6dd22a82d5387d75b437` |
| **Index 1** `scenario_id` | `b5fb8604ab009c93fd031cf481624d1c93ba9b14966893e6fb912e10859537d2` |
| **Index 999** `scenario_id` | `8ff11d6cc602f386c5c732bc14cfacf13afc04abc570d0c028042229f3048e91` |

---

## 7. Scope, Limitations & Deferred Obligations

Phase 3B acceptance covers **only** the deterministic public synthetic environment generator under `safe_twin_research.scenarios`. **Phase 3B acceptance is not empirical validation of the future Ground-Truth Oracle, simulation engine, or core scientific hypothesis.**

The following obligations remain open and binding at their assigned gates:
- **F09**: Clean-runner cold-cache build verification before benchmark freeze (Phase 8).
- **F10 (Global)**: Aggregate input-bound obligations across remaining foundation/future interfaces.
- **OD-04, OD-07, OD-08, OD-09, OD-10**: Scientific decisions required before Phase 3C implementation.
- **OD-06**: Statistical/power specification required before Phase 3D.
- **F01**: Full generator provenance and hidden-information invariance across Oracle and dataset artifacts.
- **F12**: Runtime process, database, and artifact Oracle isolation.
- **Phase 3E**: Independent Phase 3E acceptance required before Phase 4.
- All other outstanding foundation obligations from [FOUNDATION_ACCEPTANCE_DECISION.md](./FOUNDATION_ACCEPTANCE_DECISION.md) at their original assigned gates.
