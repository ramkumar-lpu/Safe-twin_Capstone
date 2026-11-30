# SAFE-TWIN — Phase 0–2 Foundation Conditional Acceptance Decision & Conditions Register

> **Decision Date**: 2026-12-01  
> **Baseline Commit Preserved**: `a4ea29a0407ac14c12bcc8b37450c15f3b6ae6a5`  
> **Independent Verification Basis**: [CODEX_FOUNDATION_ACCEPTANCE_REPORT.md](./audits/CODEX_FOUNDATION_ACCEPTANCE_REPORT.md), [CODEX_NATIVE_VERIFICATION_REPORT.md](./audits/CODEX_NATIVE_VERIFICATION_REPORT.md) (both preserved unmodified)  
> **Closure Reference**: [PHASE_0_2_FOUNDATION_CLOSURE_REPORT.md](./PHASE_0_2_FOUNDATION_CLOSURE_REPORT.md)

---

## 1. Project-Lead Conditional Acceptance Decision

| Gate / Phase | Decision | Conditions & Scope |
|---|---|---|
| **Phase 0** — Engineering Foundation | **ACCEPTED WITH CONDITIONS** | Local foundation, lockfile, static checks, and local packaging tests passed; F09 clean-runner CI reproducibility remains open. |
| **Phase 1** — Configuration & Canonical Data Contracts | **ACCEPTED WITH CONDITIONS** | F02 root-anchored containment and F03 fail-closed amendment authorization verified; trusted root selection required by integrations; loader coverage below 90% target. |
| **Phase 2** — Core Schemas & Trust Boundaries | **ACCEPTED WITH CONDITIONS** | F01 structural isolation and all 4 import contracts passed; generator provenance deferred to mandatory Phase 3 exit gate; several security-sensitive modules below 90% branch target. |
| **Phase 3** — Synthetic Environments & Independent Oracle | **ELIGIBLE FOR SEPARATE IMPLEMENTATION AUTHORIZATION** | Separate Phase 3 specification and explicit human authorization required before any Phase 3 implementation begins. |
| **Phase 4** — Digital Twin & Dependency Graph | **BLOCKED** | Blocked pending Phase 3 acceptance and independent verification of the Phase 3 generator provenance exit gate. |
| **Production Deployment** | **UNAUTHORIZED** | Research configuration (`0.2.2`) is non-eligible for production, `A001` remains `proposed_not_accepted`, and automatic execution remains disabled. |

### Conditional Acceptance Rationale
All HIGH-severity source blockers in the reviewed Phase 0–2 interfaces (`F01` structural isolation, `F02` filesystem containment within trusted-caller boundaries, `F03` fail-closed amendment authorization, and `F04` CI research namespace path) have been verified closed or acceptably scoped by independent source review and native WSL verification. Aggregate branch coverage exceeds the 80% minimum for both packages. Remaining medium/low items and per-module 90% coverage gaps are explicitly tracked below with binding closure gates before affected interfaces or benchmark freezes are relied upon.

---

## 2. Preserved Independent Native WSL Verification Evidence

From [CODEX_NATIVE_VERIFICATION_REPORT.md](./audits/CODEX_NATIVE_VERIFICATION_REPORT.md) (snapshot manifest SHA-256 `4d2fec6faaf500d5b1aa94bbb3c392ba1652b1f3b9910a4e7ad4020ddb3fe25f`, 90 paths):

- **Test Execution**: **`101 passed in 12.53 seconds`**, zero failures, zero skips.
- **Coverage Metrics**:
  - **Production statement coverage**: **`95.93%`** (`896/934`)
  - **Production branch coverage**: **`87.39%`** (`208/238`) — exceeds 80% aggregate minimum
  - **Research statement coverage**: **`97.49%`** (`311/319`)
  - **Research branch coverage**: **`92.19%`** (`59/64`) — exceeds 80% aggregate minimum
  - **Combined statement coverage**: **`96.33%`** (`1207/1253`)
  - **Combined branch coverage**: **`88.41%`** (`267/302`)
- **Boundary & Static Checks**:
  - `uv lock --check`: exit `0` (`Resolved 41 packages in 1ms`)
  - `uv run ruff format --check .`: exit `0` (`79 files already formatted`)
  - `uv run ruff check .`: exit `0` (`All checks passed!`)
  - `uv run mypy`: exit `0` (`Success: no issues found in 33 source files`)
  - `PYTHONPATH=research/src uv run lint-imports`: exit `0` (`Analyzed 47 files, 151 dependencies`, **`Contracts: 4 kept, 0 broken`**)
  - Packaging isolation tests (`test_production_build_excludes_research_and_installs_cleanly`, `test_research_package_builds_and_declares_engine_dependency`): passed using a staged local cache.
  - **Source Integrity**: **`All 90 verified source fingerprints matched`** (`sha256sum --strict -c` exit `0` before and after verification).

> [!IMPORTANT]
> - **Not Claimed**: Every security-sensitive module did **not** achieve the 90% per-module branch coverage target (see Section 4).
> - **Not Claimed**: Fresh-runner CI reproducibility (`F09`) is **not** yet proven; local packaging tests used a staged, warm cache, and remote GitHub Actions has not been executed.

---

## 3. Acceptance Conditions & Residual Risk Register

Unresolved findings remain **OPEN / PARTIALLY_RESOLVED / ACCEPTABLE_DEFERRAL** and are **NOT** classified as closed:

| ID | Severity | Current Status | Risk / Gap Summary | Responsible Phase | Mandatory Closure Criteria |
|---|---|---|---|---|---|
| **F01 (Gen)** | HIGH | `ACCEPTABLE_DEFERRAL` (Phase 3 Gate) | Synthetic generator does not yet exist; observable-only feature derivation and semantic independence from Oracle ground truth are unverified at generator level. | **Phase 3** (blocks Phase 4) | Pass **Mandatory Phase 3 Generator Provenance Exit Gate** (Section 3.1). |
| **F02 (Root)** | HIGH (Boundary Condition) | `VERIFIED_CLOSED` for trusted callers | Loader is a local primitive trusting caller-supplied `allowed_root`; does not enforce ownership, mount policy, or request isolation. | **Phase 12+** (control/service integration) & any CLI/API loader | Future integrations MUST obtain `allowed_root` exclusively from trusted application configuration, never from request payloads, protect root hierarchy from unauthorized writers, and read exclusively via `load_yaml_file()` (pinned descriptor). |
| **F09** | MEDIUM | `PARTIALLY_RESOLVED` | `uv build --offline` depends on cached `hatchling>=1.25.0,<2.0.0` outside `uv.lock`; clean-runner cold-cache build is unproven. | **Before Benchmark Freeze (Phase 8)** / CI hardening | Explicitly pin or provision exact build dependencies in the locked environment/wheelhouse and verify clean-runner/empty-cache packaging builds before benchmark freeze. |
| **F05** | MEDIUM | `PARTIALLY_RESOLVED` | Direct helpers (`validation.py`) and unchecked `model_construct` inputs outside resolver/projector boundaries remain unguarded. | **Phase 3 / Phase 6** (before affected interfaces are used) | Review and harden unchecked-model boundaries and serialization helpers before downstream phases rely on them. |
| **F07** | MEDIUM | `PARTIALLY_RESOLVED` | `EngineTrace` binds stage `config_version`, but request, cost, and evidence provenance bindings remain incomplete. | **Phase 5 / Phase 6** | Enforce request-to-trace, cost, and evidence provenance bindings before simulation/decision engine integration. |
| **F08** | MEDIUM | `PARTIALLY_RESOLVED` | `AUTHORIZE` rejects trace-level failures and requires a completed stage, but mixed-stage (failed + completed) aggregation policy is undefined. | **Phase 6** (Decision Engine) | Define and test deterministic mixed-stage failure aggregation policy before Decision Engine relies on multi-stage traces. |
| **F10** | MEDIUM | `PARTIALLY_RESOLVED` | Recursive `validate_finite_numbers()` lacks an aggregate work/node budget for wide inputs. | **Phase 3 / Phase 12** (before untrusted wide payloads) | Enforce global traversal/work budget across recursive validation helpers before accepting untrusted wide inputs. |
| **F11** | LOW | `PARTIALLY_RESOLVED` | Historical `README.md` / `docs/PROGRESS.md` phase text required alignment. | **This Checkpoint** | Reconciled in `docs/PROGRESS.md` and `README.md` (status section); historical reports preserved unmodified. |
| **F12** | INFO | `ACCEPTABLE_DEFERRAL` | Static package isolation is in place; runtime process, DB, and network Oracle isolation is not yet deployed. | **Phase 3 / Phase 9 / Phase 16** | Verify runtime Oracle isolation (separate schemas, credentials, execution boundaries) before evaluation consumes Oracle artifacts. |

### 3.1 Mandatory Phase 3 Generator Provenance Exit Gate (F01)
Before Phase 3 is accepted or Phase 4 is unblocked:
1. Approved specification of observable inputs, with evidence that public features and topology derive solely from those approved inputs.
2. Zero feedback from `harm_label`, `c_true`, `latent_state`, `sampling_stratum`, `cohort`, or `rho` into public generation (preserving legitimate observable-to-outcome correlation only through the forward causal/generation model).
3. Deterministic `scenario_id`, `environment_id`, `resource_id`, and `snapshot_version` derived from public-only inputs or opaque counters — never encoding protected fields.
4. Paired generator-level invariance regressions varying hidden Oracle fields at fixed observables and verifying bit-identical outputs across generation, projection, and persisted public artifacts, with reproducible provenance hashes recorded without exposing restricted contents.

---

## 4. Security-Sensitive Module Coverage Backlog (90% Branch Target)

From [CODEX_NATIVE_VERIFICATION_REPORT.md](./audits/CODEX_NATIVE_VERIFICATION_REPORT.md), the following modules missed the 90% per-module branch coverage target and MUST be reviewed and brought to target in the relevant future phases before downstream reliance:

| Module | Observed Branch Coverage | Covered / Total | Responsible Phase / Gate |
|---|---:|---:|---|
| `research/src/safe_twin_research/configuration/loader.py` | **66.67%** | `4/6` | Phase 3 entry/hardening |
| `research/src/safe_twin_research/contracts/oracle_scenario.py` | **75.00%** | `3/4` | Phase 3 |
| `src/safe_twin/contracts/uncertainty.py` | **81.82%** | `18/22` | Phase 5 / Phase 6 |
| `src/safe_twin/core/configuration/loader.py` | **82.81%** | `53/64` | Next configuration hardening pass |
| `src/safe_twin/contracts/actions.py` | **83.33%** | `5/6` | Phase 3 / Phase 4 |
| `src/safe_twin/contracts/traces.py` | **85.71%** | `12/14` | Phase 5 / Phase 6 |
| `src/safe_twin/contracts/configuration.py` | **87.50%** | `21/24` | Next configuration hardening pass |
| `src/safe_twin/contracts/decisions.py` | **87.50%** | `7/8` | Phase 6 |
| `src/safe_twin/contracts/simulation.py` | **87.50%** | `14/16` | Phase 5 |
| `src/safe_twin/core/configuration/serialization.py` | **87.50%** | `7/8` | Next configuration hardening pass |

*(Modules meeting >=90% target: `amendment_resolver.py` 97.62%, `scenarios.py` 94.44%, `environment.py` 93.75%, `validation.py` 92.86%, `_common.py` 91.67%, `schemas.py` 91.67%, `requests.py` 100.00%; `projection.py`, `evidence.py`, `failures.py`, `errors.py`, `hashing.py` have `0/0` branches.)*

---

## 5. Future Verification Strategy

- Expensive verification suites and full `--cov-branch` runs MUST execute on the **native WSL Linux filesystem** (ext4), keeping the `/mnt/e/` Windows development workspace free of `coverage.py` 9p overhead.
- Independent acceptance testing MUST use **fingerprinted source snapshots** (`sha256sum --strict -c`) and **fresh locked environments** (`uv sync --locked --offline --group dev`).
- For this documentation-only checkpoint, implementation, tests, configuration, and `uv.lock` remain untouched and verified against the 90-file manifest; full-suite verification is not repeated unless source integrity verification detects an unexpected change.
