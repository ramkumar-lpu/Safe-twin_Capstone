# SAFE-TWIN — Phase 0–2 Targeted Foundation Closure Report

> **Status**: Targeted Foundation Closure Complete — **Pending Independent Codex Verification**  
> **Date**: 2026-12-01  
> **Baseline Commit**: `a4ea29a0407ac14c12bcc8b37450c15f3b6ae6a5` (`chore: snapshot unapproved phase 0-2 remediation baseline`, preserved)  
> **Audit Reference**: [CODEX_ROUND_2_ACCEPTANCE_REPORT.md](./audits/CODEX_ROUND_2_ACCEPTANCE_REPORT.md) (preserved unmodified)  
> **Scope**: Targeted closure of F02 root trust boundary, F01 structural/Phase 3 gate classification, and F09 packaging reproducibility strategy. F03 (`VERIFIED_CLOSED`) and all research configuration files (`research/config/ground_truth.yaml`, `research/config/amendments/A001.yaml`) were preserved untouched.

---

## 1. Exact Remaining Findings Addressed

From [CODEX_ROUND_2_ACCEPTANCE_REPORT.md](./audits/CODEX_ROUND_2_ACCEPTANCE_REPORT.md):

1. **F02 (HIGH — YAML Root Trust Boundary & Loader Robustness)**:
   - Previously, `_open_contained_regular_file()` opened `allowed_root` directly by pathname (`os.open(allowed_root, ...)`), so `O_NOFOLLOW` only protected the final component of `allowed_root` and did not verify or pin ancestors of `allowed_root`.
   - `load_research_config()` and `load_amendment_file()` delegated `allowed_root` without enforcing an explicit root trust policy.
   - `_open_contained_regular_file()` did not verify `os.open in os.supports_dir_fd`.
   - `load_yaml_file()` only caught `OSError` (not non-`OSError` exceptions) around `os.fdopen(file_fd, "rb")` cleanup.
   - `parse_yaml_safely()` did not wrap non-`YAMLError` built-in scalar conversion errors (`ValueError`, `OverflowError`, `TypeError`) into `ConfigurationValidationError`.
2. **F01 (HIGH — Research Data Provenance Classification)**:
   - Structural projection noninterference and `CanonicalAction.action_digest` validation exist, but a regression test for rejecting a tampered/mismatched incoming `action_digest` via `project_to_engine_scenario()` was missing.
   - Generator-level provenance (deriving public features, identifiers, and topology solely from approved observable state independently of Oracle labels and latent state) cannot be demonstrated until the Phase 3 synthetic generator exists.
3. **F09 (MEDIUM — Packaging Reproducibility)**:
   - `uv build --offline` in `tests/isolation/test_packaging_isolation.py` relies on `hatchling>=1.25.0,<2.0.0` being present in the local `uv` cache because `[build-system]` requirements are not pinned inside `uv.lock`.
4. **Retained Medium/Low Findings (Documented Residual Scope)**:
   - **F05 (MEDIUM)**: Unchecked `model_construct` inputs remain outside the resolver/projector boundary (e.g., direct helpers like `validation.py`).
   - **F07 / F08 (MEDIUM)**: Trace-level request/cost/evidence provenance binding and mixed-stage failure aggregation policies remain deferred to Phase 3+ evaluation engine design.
   - **F10 (MEDIUM)**: Aggregate work bound for wide recursive inputs in `validate_finite_numbers()` remains residual.
   - **F11 (LOW)**: `README.md` / `docs/PROGRESS.md` historical phase markers remain to be reconciled on Phase 0–2 acceptance.

---

## 2. Files Modified in This Task

- `src/safe_twin/core/configuration/loader.py`
- `research/src/safe_twin_research/configuration/loader.py`
- `tests/unit/test_configuration_validation.py`
- `tests/isolation/test_schema_isolation.py`
- `tests/isolation/test_research_config_isolation.py`
- `docs/PHASE_0_2_FOUNDATION_CLOSURE_REPORT.md`

---

## 3. F02 Root Containment Correction

Implemented in `src/safe_twin/core/configuration/loader.py` and `research/src/safe_twin_research/configuration/loader.py`:

- **Platform Capability Check (`_require_dir_fd_containment_support`)**: Explicitly verifies `O_DIRECTORY`, `O_NOFOLLOW`, `O_NONBLOCK`, and `os.open in os.supports_dir_fd`, failing closed with `ConfigurationValidationError` if any are unsupported.
- **Explicit Trusted Root Policy (`_open_trusted_root_fd`)**:
  - Rejects non-`Path` or relative `allowed_root` values (`PathTraversalError`) and any `..` traversal segments in `allowed_root.parts` (`PathTraversalError`).
  - Opens the filesystem anchor (`allowed_root.anchor`, i.e., `/`) with `os.O_RDONLY | O_DIRECTORY`, then traverses **every ancestor component** of `allowed_root.parts[1:]` using `os.open(part, os.O_RDONLY | O_DIRECTORY | O_NOFOLLOW, dir_fd=cur_fd)`.
  - Rejects `ELOOP` / `ENOTDIR` at any ancestor or root component with `PathTraversalError`, closing all intermediate descriptors on error.
- **Entry-Point Enforcement**:
  - `load_yaml_file()` and `resolve_safe_config_path()` both traverse via `_open_contained_regular_file()` -> `_open_trusted_root_fd()`.
  - `resolve_safe_config_path()` docstring explicitly states it is a point-in-time check only and callers reading YAML MUST use `load_yaml_file()` to read from the pinned descriptor directly (avoiding check-then-open TOCTOU races).
  - `load_research_config()` and `load_amendment_file()` in `research/src/safe_twin_research/configuration/loader.py` enforce `_validate_research_root_policy(allowed_root)` before delegating to `load_yaml_file()`.
- **Typed Error & Cleanup Hardening**:
  - `load_yaml_file()` catches `Exception` around `os.fdopen(file_fd, "rb")` and closes `file_fd` before raising `ConfigurationValidationError`.
  - `parse_yaml_safely()` wraps `(yaml.YAMLError, ValueError, OverflowError, TypeError)` into `ConfigurationValidationError` (preserving `DuplicateKeyError`, `UnsafeYamlError`, `InputLimitError`).
  - Preserved `O_NONBLOCK` final open, `stat.S_ISREG(os.fstat(file_fd).st_mode)` check, bounded reads, and streaming depth/node caps.

---

## 4. Focused Regression Results (Bounded Verification)

Executed sequentially against the 5 modified Python files (`export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"`):

- `uv run ruff format --check` (5 modified files): **`exit 0`** (`5 files already formatted`)
- `uv run ruff check` (5 modified files): **`exit 0`** (`All checks passed!`)
- `uv run mypy` (5 modified files): **`exit 0`** (`Success: no issues found in 5 source files`)
- `timeout 120s env PYTHONPATH=research/src uv run pytest -p no:cacheprovider tests/unit/test_configuration_validation.py tests/isolation/test_schema_isolation.py tests/isolation/test_research_config_isolation.py -v`:
  - **`52 passed in 19.66s`** (`exit 0`, `0 failed`, `0 skipped`).
  - Newly added focused regressions passing:
    - `test_root_trust_policy_rejects_symlink_ancestors_and_untrusted_roots` (symlinked root ancestor via `load_yaml_file` and `resolve_safe_config_path`, relative root, `..` in root, non-`OSError` `fdopen` descriptor cleanup, missing `os.supports_dir_fd` fail-closed).
    - `test_research_loaders_enforce_root_trust_policy` (`load_research_config` and `load_amendment_file` rejecting symlinked root ancestors and relative roots).
    - `test_projection_rejects_mismatched_incoming_action_digest` (F01 structural validation regression rejecting unchecked `CanonicalAction` with mismatched `action_digest` in `project_to_engine_scenario`).
- **Branch Coverage**: Intentionally not re-run on `/mnt/e/` (deferred to independent Codex verification in a native WSL workspace).

---

## 5. F01 Classification & Proposed Phase 3 Provenance Acceptance Gate

> [!NOTE]
> This section is a **proposed phase-boundary clarification** for independent Codex review, **not** an automatic acceptance of F01.

- **Phase 0–2 Structural Scope (Implemented & Verified)**:
  - `EngineScenario`, `EffectiveConfig`, and `EngineTrace` strictly forbid restricted Oracle/research keys (`extra="forbid"` + recursive `FORBIDDEN_PUBLIC_KEYS` validation).
  - `project_to_engine_scenario()` reconstructs allowlisted public models from primitive fields, enforces `CanonicalAction.action_digest` integrity, and rejects tampered digests (`ValidationError`).
- **Phase 3 Generator-Dependent Scope (Proposed Mandatory Phase 3 Entry/Acceptance Gate)**:
  Before any synthetic benchmark dataset or Phase 3 evaluation pipeline is accepted, independent verification MUST pass all six criteria:
  1. **Observable Feature Provenance**: Every field in `ObservableEnvironmentState`, `PublicResourceFeature`, and `PublicSimulationInput` must trace to an explicitly approved observable-state specification.
  2. **Public Feature Derivation from Approved Observable State**: Public features must be computed exclusively by a pure function of approved observable state inputs, with zero read access to `OracleScenario` restricted fields.
  3. **Independence from Restricted Oracle Labels & Latent Variables**: `harm_label`, `c_true`, `latent_state`, `sampling_stratum`, `cohort`, and `rho` must be generated *after* or strictly *orthogonally* to public observable features (never feeding back into public inputs).
  4. **Identifier & Metadata Leakage Prevention**: `scenario_id`, `environment_id`, `resource_id`, and `snapshot_version` must be derived deterministically from opaque counters or public-only inputs — never encoding stratum, cohort, fault class, or harm label.
  5. **Generator-Level Invariance Tests**: Paired perturbation tests holding approved observable inputs fixed while varying `latent_state`, `harm_label`, `c_true`, `sampling_stratum`, `cohort`, and `rho` must produce bit-identical public `EngineScenario` outputs across generation, projection, and persisted public artifacts.
  6. **Reproducible Provenance Evidence**: Dataset generation runs must emit deterministic manifest digests binding generator version, `EffectiveConfig` digest, and public-artifact hashes without exposing Oracle ground truth.

---

## 6. F09 Packaging Reproducibility Strategy

- **Current State**: `tests/isolation/test_packaging_isolation.py` runs `uv build --offline` for both `safe-twin` and `safe-twin-research` without weakening wheel/sdist research-exclusion or clean-venv import checks. Because `hatchling>=1.25.0,<2.0.0` is declared in `[build-system]` rather than `uv.lock`, `--offline` succeeds only when `hatchling` (and its build transitive dependencies) are already present in the `uv` cache.
- **Reproducible Preparation Strategy (No Undocumented Cache Assumption)**:
  1. **Explicit Build-Dependency Pinning (requires human approval to update `uv.lock`)**: Add `hatchling` (and `packaging`, `pathspec`, `pluggy`, `trove-classifiers` via lock resolution) to the locked `dev` dependency group in `pyproject.toml` and `uv.lock`, OR maintain a verified offline wheelhouse populated by `uv export --frozen` / `pip download` during approved runner image creation.
  2. **Hermetic Build Invocation**: Once `hatchling` is in the locked environment (`.venv`), `uv build --offline --no-build-isolation` (or `python -m build --no-isolation --wheel --sdist` using the locked `build` + `hatchling` packages in `dev`) builds both `safe-twin` and `safe-twin-research` deterministically on a fresh runner with an empty `uv` cache and zero network access.
  3. **CI Workflow Alignment**: Verify both builds in `.github/workflows/ci.yml` against an explicit empty `UV_CACHE_DIR` (or `--no-build-isolation` inside the `--frozen` locked `dev` environment) while preserving all wheel/sdist isolation assertions.

---

## 7. Residual Risks & Boundaries Preserved

- **Baseline Commit Preserved**: `a4ea29a0407ac14c12bcc8b37450c15f3b6ae6a5` remains unmodified at `HEAD`.
- **Closed Findings Preserved**: `F03` (`amendment_resolver.py`) and all research YAML files (`ground_truth.yaml`, `A001.yaml`) were not modified.
- **No Unapproved Actions**: No commits, pushes, dependency downloads, Docker launches, automatic execution enablement, A001 acceptance, or Phase 3 work were performed.
- **Remaining Verification**: Full-suite execution and branch-coverage measurement across all packages remain to be executed by the independent auditor in a native WSL workspace.
