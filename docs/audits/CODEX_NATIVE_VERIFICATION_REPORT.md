# SAFE-TWIN native WSL verification report

**Date** 2026-12-01. **Baseline** `a4ea29a0407ac14c12bcc8b37450c15f3b6ae6a5`. **Result** One approved sequential attempt completed. All 101 tests passed, both packages exceeded the 80% branch minimum, and multiple security-sensitive modules missed the 90% target.

## Phase verdicts

| Gate | Verdict | Basis |
| --- | --- | --- |
| Phase 0 | PASS WITH CONDITIONS | Lock, static checks, and local packaging tests passed. F09 fresh-runner reproducibility remains open. |
| Phase 1 | PASS WITH CONDITIONS | F02 loader and F03 fail-closed amendment regressions passed. Root selection must remain trusted. Security-sensitive loader coverage is below target. |
| Phase 2 | PASS WITH CONDITIONS | Structural research boundary tests and all import contracts passed. Several security-sensitive modules missed 90%. Generator semantics remain subject to the Phase 3 exit gate. |
| Phase 3 | CONDITIONAL GO FOR HUMAN APPROVAL | Foundation source blockers are closed within their stated scope, and the independent local run meets both aggregate minima. The project lead must explicitly accept the outstanding coverage and packaging conditions before authorizing Phase 3. |
| Phase 4 | BLOCKED | Generator provenance evidence must pass the Phase 3 exit gate. |
| Production | UNAUTHORIZED | Research configuration is ineligible and execution remains disabled. |

## Storage, snapshot and provisioning

The Kali WSL registration points to the Windows C: drive. Before creation, Windows reported 73,871,831,040 bytes free on C:, and Kali ext4 reported 951G available. The existing uv cache occupied 146M. The workspace at `/home/ram/safetwin-audit/foundation-20261201.R9gyhwmG` had mode 700. It contained a fresh venv, copied cache, verification outputs and a 90-file snapshot of current tracked and nonignored untracked source, including all uncommitted remediation. The mounted venv and generated project files were excluded.

The original and copied inventories independently checked against the same 90-file manifest. Before and after verification, its SHA-256 was `4d2fec6faaf500d5b1aa94bbb3c392ba1652b1f3b9910a4e7ad4020ddb3fe25f`. Native `sha256sum --strict -c` passed after the suite, and the original PowerShell inventory reproduced the same count and digest after the run. Original HEAD remained the baseline. Only this report was added to the original workspace.

Provisioning used native CPython 3.11.18, uv 0.13.10 and the checked-in lock. uv resolved 41 packages and installed 40 including the project. The isolated cache contained Hatchling 1.33.0, packaging 26.4, pathspec 1.1.1, pluggy 1.7.0, tomlkit 0.15.3 and trove-classifiers 2026.9.21.13. Cached Hatchling metadata requires those dependencies and additionally tomli on Python versions below 3.11. These are available artifact versions, with no separate trace of the isolated resolver's selected build versions. Provisioning and all runs used offline settings. No download was needed. An initial read-only cache inventory attempted to use `rg` and printed `bash: line 1: rg: command not found`. The subsequent read-only `find` and `grep` inventory succeeded.

## Actual sequential outputs

| Command | Exit | Observed output |
| --- | ---: | --- |
| `uv sync --locked --offline --python /home/ram/.local/bin/python3.11 --group dev` | 0 | `Resolved 41 packages in 32ms`, `Prepared 1 package in 571ms`, `Installed 40 packages in 50ms` |
| `.venv/bin/python --version` | 0 | `Python 3.11.18` |
| `uv lock --check` | 0 | `Resolved 41 packages in 1ms` |
| `uv run ruff format --check .` | 0 | `79 files already formatted` |
| `uv run ruff check .` | 0 | `All checks passed!` |
| `uv run mypy` | 0 | `Success: no issues found in 33 source files` |
| `PYTHONPATH=research/src uv run lint-imports` | 0 | `Analyzed 47 files, 151 dependencies.` and `Contracts: 4 kept, 0 broken.` |
| `timeout 300s env PYTHONPATH=research/src uv run pytest -p no:cacheprovider --cov=safe_twin --cov=safe_twin_research --cov-branch --cov-report=term-missing --cov-report=json:<workspace>/coverage.json -v` | 0 | `collecting ... collected 101 items`, `101 passed in 12.53s`. Zero failures or skips. |
| `sha256sum --strict -c <workspace>/source.sha256` | 0 | All 90 paths reported `OK`. |

The wrapper exited 0. Raw command output, including the complete test listing and coverage output, is retained in the native workspace as `sync.log`, `python.log`, `lock.log`, `format.log`, `lint.log`, `mypy.log`, `imports.log`, `pytest.log` and `fingerprint.log`. The machine-readable result is `coverage.json`. There was no second attempt.

### Security regression results

```text
collecting ... collected 101 items
tests/isolation/test_packaging_isolation.py::test_production_build_excludes_research_and_installs_cleanly PASSED [  7%]
tests/isolation/test_packaging_isolation.py::test_research_package_builds_and_declares_engine_dependency PASSED [  8%]
tests/isolation/test_research_config_isolation.py::test_research_loaders_enforce_root_trust_policy PASSED [ 23%]
tests/isolation/test_schema_isolation.py::test_oracle_projection_invariance_when_hidden_fields_change PASSED [ 42%]
tests/isolation/test_schema_isolation.py::test_projection_rejects_mismatched_incoming_action_digest PASSED [ 43%]
tests/unit/test_amendment_resolver.py::test_canonical_ground_truth_and_a001_remain_unapplied PASSED [ 53%]
tests/unit/test_amendment_resolver.py::test_caller_created_evidence_with_valid_digests_and_gates_fails_closed PASSED [ 54%]
tests/unit/test_amendment_resolver.py::test_hypothetical_assessment_is_explicitly_non_authoritative PASSED [ 55%]
tests/unit/test_configuration_validation.py::test_filesystem_containment_symlinks_non_regular_and_fd_cleanup PASSED [ 77%]
tests/unit/test_configuration_validation.py::test_root_trust_policy_rejects_symlink_ancestors_and_untrusted_roots PASSED [ 78%]
```

The full run exercised the original assertions. Snapshot verification confirms that the copied tests match the current worktree.

## Coverage

| Scope | Covered statements | Statement coverage | Covered branches | Branch coverage | Statements and branches combined |
| --- | ---: | ---: | ---: | ---: | ---: |
| Production | 896/934 | 95.93% | 208/238 | 87.39% | 94.20% |
| Research | 311/319 | 97.49% | 59/64 | 92.19% | 96.61% |
| Combined | 1207/1253 | 96.33% | 267/302 | 88.41% | 94.79% |

Both package branch thresholds passed. The 90% per-module branch target was missed in modules including the production YAML loader, research YAML loader, decision, trace, uncertainty and simulation contracts. Modules with no measured branches show N/A.

| Module | Statements | Branches | Branch coverage | 90% target |
| --- | ---: | ---: | ---: | --- |
| `research/src/safe_twin_research/configuration/amendment_resolver.py` | 92/93 | 41/42 | 97.62% | Met |
| `research/src/safe_twin_research/configuration/loader.py` | 25/31 | 4/6 | 66.67% | Missed |
| `research/src/safe_twin_research/configuration/projection.py` | 8/8 | 0/0 | N/A | N/A |
| `research/src/safe_twin_research/configuration/schemas.py` | 119/120 | 11/12 | 91.67% | Met |
| `research/src/safe_twin_research/contracts/oracle_scenario.py` | 41/41 | 3/4 | 75.00% | Missed |
| `research/src/safe_twin_research/contracts/projection.py` | 16/16 | 0/0 | N/A | N/A |
| `src/safe_twin/contracts/_common.py` | 51/53 | 22/24 | 91.67% | Met |
| `src/safe_twin/contracts/actions.py` | 67/68 | 5/6 | 83.33% | Missed |
| `src/safe_twin/contracts/configuration.py` | 116/118 | 21/24 | 87.50% | Missed |
| `src/safe_twin/contracts/decisions.py` | 36/37 | 7/8 | 87.50% | Missed |
| `src/safe_twin/contracts/environment.py` | 79/80 | 15/16 | 93.75% | Met |
| `src/safe_twin/contracts/evidence.py` | 34/34 | 0/0 | N/A | N/A |
| `src/safe_twin/contracts/failures.py` | 19/19 | 0/0 | N/A | N/A |
| `src/safe_twin/contracts/requests.py` | 33/33 | 4/4 | 100.00% | Met |
| `src/safe_twin/contracts/scenarios.py` | 46/46 | 17/18 | 94.44% | Met |
| `src/safe_twin/contracts/simulation.py` | 69/69 | 14/16 | 87.50% | Missed |
| `src/safe_twin/contracts/traces.py` | 43/43 | 12/14 | 85.71% | Missed |
| `src/safe_twin/contracts/uncertainty.py` | 51/54 | 18/22 | 81.82% | Missed |
| `src/safe_twin/core/configuration/errors.py` | 10/10 | 0/0 | N/A | N/A |
| `src/safe_twin/core/configuration/hashing.py` | 16/16 | 0/0 | N/A | N/A |
| `src/safe_twin/core/configuration/loader.py` | 155/182 | 53/64 | 82.81% | Missed |
| `src/safe_twin/core/configuration/serialization.py` | 19/20 | 7/8 | 87.50% | Missed |
| `src/safe_twin/core/configuration/validation.py` | 28/28 | 13/14 | 92.86% | Met |

## Conditions and research integrity

- **F02 remains closed for trusted callers.** Any future integration must select the absolute configuration root from trusted application configuration, prevent request input from choosing it, and protect the root hierarchy from unauthorized writers. Use the pinned-descriptor loader for reads. No ownership or root-selection authority is inferred from symlink-safe containment.
- **F01 structural closure stands.** The Phase 3 exit gate must verify approved observable derivation, hidden-label and latent-state independence, identifier and metadata leakage prevention, and paired generator-level regressions across generation, projection and persisted artifacts. Phase 4 stays blocked until independent verification of that gate.
- **F03 remains closed.** Canonical A001 remains proposed and unapplied, and the effective configuration remains `0.2.2`. Caller-created evidence and hypothetical assessments cannot apply it through the supported resolver.
- **F09 remains partially resolved.** Both packaging tests passed using a staged, warm cache. Fresh-runner reproducibility and remote GitHub Actions remain unverified. Exact build dependency preparation in CI remains outstanding.
- **Coverage and earlier residuals.** Review the modules below the 90% target explicitly before phase approval. General unchecked-helper boundaries, trace request/cost/evidence binding, aggregate input work, documentation drift and future runtime Oracle isolation retain the dispositions from the foundation review.

The scoped baseline diff for configuration and execution returned exit 0 with no diff. Ground truth SHA-256 was `A1B1F933031AA9E592FBB86ED42711EA9806EC3E40E99DC420E9C618D9D40F25`. A001 SHA-256 was `FA2C8CB257EC789296465F2DFD7B51FB8085AF31B1D8F381F72028801D88AC4F`. Natural harmful prevalence remains 0.15–0.30, proposed A001 bounds 0.22–0.25, and targeted borderline prevalence 0.18–0.22. Freeze status is `design_frozen_pending_validation`, Mode B is `pending_prompt_2_mode_b`, and both benchmark hashes remain null. No phase, amendment, benchmark or execution authorization was granted by this verification.

