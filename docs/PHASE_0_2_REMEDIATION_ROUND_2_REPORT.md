# SAFE-TWIN — Phase 0–2 Targeted Remediation Round 2 Report

> **Status**: Round 2 Remediation Complete — **Pending Independent Codex Re-Audit**  
> **Date**: 2026-11-30  
> **Baseline Commit**: `a4ea29a0407ac14c12bcc8b37450c15f3b6ae6a5` (`chore: snapshot unapproved phase 0-2 remediation baseline`, 87 files)  
> **Audit Baselines**: [CODEX_AUDIT_REPORT.md](./audits/CODEX_AUDIT_REPORT.md), [CODEX_REAUDIT_REPORT.md](./audits/CODEX_REAUDIT_REPORT.md) (both preserved unmodified)  
> **Disclaimer**: All corrections are marked **pending independent verification**. Remote GitHub Actions remains **UNVERIFIED**.

---

## 1. Baseline Commit & Remaining Finding Inventory

- **Local Unapproved Baseline Commit**: `a4ea29a0407ac14c12bcc8b37450c15f3b6ae6a5` (87 files, clean working tree prior to Round 2 edits).
- **Remaining Findings Addressed**:
  - **F03 (HIGH)**: Amendment authorization authenticity (`PARTIALLY_RESOLVED` -> `RESOLVED_PENDING_INDEPENDENT_VERIFICATION`).
  - **F01 (HIGH)**: Research data provenance (`PARTIALLY_RESOLVED` -> `RESOLVED_PENDING_INDEPENDENT_VERIFICATION` for Phase 0–2 structural scope; generator-level provenance documented as explicit Phase 3 entry requirement).
  - **F02 (HIGH)**: YAML filesystem containment & typed errors (`PARTIALLY_RESOLVED` -> `RESOLVED_PENDING_INDEPENDENT_VERIFICATION`).
  - **F07 / F08 (MEDIUM)**: Trace-to-decision `config_version` and failure consistency (`RESOLVED_PENDING_INDEPENDENT_VERIFICATION`).
  - **F09 (MEDIUM)**: Offline `--offline` flag on `uv build` inside packaging isolation test (`RESOLVED_PENDING_INDEPENDENT_VERIFICATION`).

---

## 2. Root Causes & Exact Corrections

1. **F03 (Amendment Authorization Authenticity)**:
   - *Root Cause*: `resolve_amendments()` previously applied changes when `status == ACCEPTED` and caller-supplied `ApprovalEvidence` matched local SHA-256 digests, without a trusted approval authority.
   - *Correction*: Disabled actual amendment application in `research/src/safe_twin_research/configuration/amendment_resolver.py`. Even with valid `ApprovalEvidence`, `resolve_amendments()` fails closed (`applied_amendment_ids = ()`, reason `"no_trusted_approval_authority"`, `effective_version` stays `"0.2.2"`). Added input revalidation via `model_validate`, version regression/reuse checks, and separated non-authoritative `assess_amendment_hypothetical()` returning `HypotheticalAmendmentAssessment(is_authoritative=False, authorizes_effective_config=False)`.
2. **F01 (Research Data Provenance)**:
   - *Root Cause*: `project_to_engine_scenario()` recomputed `action_digest` instead of validating incoming digest provenance, and `EngineTrace` did not bind `simulation_stages` `config_version` or trace-level `failures` to `AUTHORIZE`.
   - *Correction*: `research/src/safe_twin_research/contracts/projection.py` now preserves and validates `act.action_digest` directly. `src/safe_twin/contracts/traces.py` enforces `stage.config_version == decision.config_version` and forbids `failures` on `AUTHORIZE`.
   - *Phase 3 Entry Requirement*: Public-first generation from approved observables, independent opaque identifier derivation, and paired hidden-state perturbation tests across generator, projection, and persisted public artifacts remain mandatory Phase 3 entry criteria.
3. **F02 (YAML Filesystem Containment)**:
   - *Root Cause*: `Path.resolve()` ran before `open()`, `O_NOFOLLOW` applied only to the final component, there was no `S_ISREG` check, `os.fdopen` failure lacked explicit `os.close(file_fd)`, and opening a FIFO without `os.O_NONBLOCK` blocked indefinitely in the kernel.
   - *Correction*: Implemented descriptor-relative traversal in `src/safe_twin/core/configuration/loader.py` (`_open_contained_regular_file`): opens `allowed_root` and each parent directory with `os.O_RDONLY | O_DIRECTORY | O_NOFOLLOW` (handling both `ELOOP` and `ENOTDIR` as `PathTraversalError`), opens `final_part` with `os.O_RDONLY | o_nofollow | o_nonblock`, verifies `stat.S_ISREG(os.fstat(file_fd).st_mode)` before reading, wraps `os.fdopen` with explicit `os.close(file_fd)` on failure, and fails closed if `O_DIRECTORY`/`O_NOFOLLOW`/`O_NONBLOCK` are unsupported.

---

## 3. Files Modified Against Baseline (`a4ea29a0407ac14c12bcc8b37450c15f3b6ae6a5`)

- `research/src/safe_twin_research/configuration/__init__.py`
- `research/src/safe_twin_research/configuration/amendment_resolver.py`
- `research/src/safe_twin_research/configuration/schemas.py`
- `research/src/safe_twin_research/contracts/projection.py`
- `src/safe_twin/contracts/traces.py`
- `src/safe_twin/core/configuration/loader.py`
- `tests/isolation/test_packaging_isolation.py`
- `tests/isolation/test_schema_isolation.py`
- `tests/unit/test_amendment_resolver.py`
- `tests/unit/test_configuration_validation.py`
- `tests/unit/test_core_contracts.py`
- `docs/PROGRESS.md` & `docs/PHASE_0_2_REMEDIATION_ROUND_2_REPORT.md`

---

## 4. Before-and-After Behavior

- **Amendment Resolution**: Before: caller-constructed `ApprovalEvidence` applied `ACCEPTED` amendments -> After: fails closed (`no_trusted_approval_authority`), `effective_version` remains `"0.2.2"`, `A001` remains `proposed_not_accepted` and unapplied.
- **YAML File Loading**: Before: `Path.resolve()` + final `O_NOFOLLOW` without `S_ISREG` or `O_NONBLOCK` -> After: component-by-component `openat` (`O_DIRECTORY | O_NOFOLLOW`), `O_NONBLOCK` + `S_ISREG` regular-file check, explicit `fd` cleanup.
- **Packaging Build**: Before: `uv build` without `--offline` could stall on network check -> After: `uv build --offline` completes in `~14s`.

---

## 5. Regression Tests & Verification Outputs

### Static Checks (Executed sequentially, all `exit 0`)
- `uv lock --check` -> `exit 0` (`Resolved 41 packages in 10ms`)
- `uv run ruff format --check .` -> `exit 0` (`76 files already formatted`)
- `uv run ruff check .` -> `exit 0` (`All checks passed!`)
- `uv run mypy` -> `exit 0` (`Success: no issues found in 33 source files`)
- `PYTHONPATH=research/src uv run lint-imports` -> `exit 0` (`Analyzed 47 files, 151 dependencies.` / `Contracts: 4 kept, 0 broken.`)

### Focused Test Runs (Executed after final code edits, all `exit 0`)
- `tests/unit/test_amendment_resolver.py` + `tests/isolation/test_schema_isolation.py`: **`30 passed in 20.00s`** (`exit 0`, covers all 10 mandatory `F03` tests, `Assess`, and `F01` invariance).
- `tests/unit/test_configuration_validation.py` + `tests/unit/test_core_contracts.py`: **`34 passed in 25.60s`** (`exit 0`, covers parent/final/root symlinks, FIFO rejection, `fd` cleanup, and `EngineTrace` consistency).
- `tests/integration/` + `tests/isolation/test_boundaries.py` + `tests/isolation/test_research_config_isolation.py` + `tests/property/` + `tests/unit/test_foundation.py`: **`32 passed in 26.52s`** (`exit 0`).
- `tests/isolation/test_packaging_isolation.py`: **`2 passed in 22.38s`** (`exit 0`).
- **Total across all 4 suites**: **`98 passed, 0 failed, 0 skipped`**.

### Coverage & Full-Suite Timing Observation
- **Round 2 Full Branch Coverage**: **`UNVERIFIED`** (no completed `--cov-branch` full-suite run succeeded locally; pre-Round-2 baseline coverage from `CODEX_REAUDIT_REPORT.md` was Production `84.50%` branch, Research `81.03%` branch).
- **Full-Suite Timeout Attempts**:
  - Combined `pytest --cov=safe_twin --cov=safe_twin_research --cov-branch` full-suite runs timed out (`exit 124`) across multiple attempts: `task-717` (`300s`), `task-729` (`300s`), `task-761` (`300s`), `task-765` (`300s`), and `task-815` (`480s`).
  - Partial `--cov` diagnostic runs also timed out (`task-769` `120s`, `task-773` `60s`, `task-777` `60s`, `task-781` `180s`, `task-785` `60s`, `task-789` `35s`, `task-793` `90s`, `task-799` `30s`, `task-807` `120s`, `task-811` `20s`, `task-819` `45s`, `task-823` `60s`).
- **WSL2 `/mnt/e/` Filesystem Performance Concern**: `COVERAGE_DEBUG=trace` confirmed `coverage.py` spends excessive time performing `should_trace` / `realpath` / `stat` checks (`falls outside the --source spec`) across hundreds of `.venv` and stdlib files hosted on the WSL2 `/mnt/e/` 9p Windows NTFS mount. Without `--cov`, the 4 grouped suites completed in `~94.5s` total (`20.00s + 25.60s + 26.52s + 22.38s`).

---

## 6. Research Integrity Verification

All research parameters in `research/config/ground_truth.yaml` and `research/config/amendments/A001.yaml` remain unmodified from baseline `a4ea29a0407ac14c12bcc8b37450c15f3b6ae6a5`:
- `effective_version: "0.2.2"`, `proposed_version: "0.2.3-proposed"`
- `A001`: `proposed_not_accepted`, unapplied
- Natural harmful prevalence: `0.15–0.30`; A001 proposed: `0.22–0.25`; Targeted borderline: `0.18–0.22`
- Freeze status: `design_frozen_pending_validation`; Mode B: `pending_prompt_2_mode_b`; benchmark hashes `null`; production execution disabled.

---

## 7. Residual Risks & Independent Re-Audit Instructions

- **Trusted Approval Authority (`F03`)**: Real amendment application remains disabled until a future phase introduces an authenticated approval authority and Gate B verification.
- **Filesystem Trust Assumption (`F02`)**: Descriptor-relative containment assumes Linux/WSL2 `O_DIRECTORY | O_NOFOLLOW | O_NONBLOCK` semantics and trusted ownership of `allowed_root` itself.
- **Generator Provenance (`F01`)**: Semantic correlation/leakage prevention must be verified when the Phase 3 generator and Oracle are designed.
- **Remote CI**: `.github/workflows/ci.yml` remains **UNVERIFIED** remotely (no push performed).

**Independent Re-Audit Commands**:
```bash
uv lock --check
uv run ruff format --check .
uv run ruff check .
uv run mypy
PYTHONPATH=research/src uv run lint-imports
PYTHONPATH=research/src uv run pytest -p no:cacheprovider --cov=safe_twin --cov=safe_twin_research --cov-branch --cov-report=term-missing -v
git status --short
git diff --stat a4ea29a0407ac14c12bcc8b37450c15f3b6ae6a5
```
