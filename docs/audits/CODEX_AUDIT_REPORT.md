# SAFE-TWIN independent Phase 0–2 acceptance audit

## Executive summary

**Phase 3 recommendation: NO-GO.** Phase 0 **PASS WITH CONDITIONS**. Phase 1 **FAIL**. Phase 2 **FAIL**. The current source separates engine and research packages and excludes research artifacts in the existing production packaging test. The acceptance blockers are incomplete public-feature isolation, YAML resource handling, amendment approval and version provenance, and CI’s omission of the research import path. No live Oracle disclosure, executable authorization, or hostile workload was observed. The phase verdicts apply to the obligations currently visible in the tree. Historical phase metrics are separate claims.

## Checkpoint, scope, and inventory

The Windows workspace `E:\Capstone_SAfe_Twin` is the same checkout as `/mnt/e/Capstone_SAfe_Twin` under Kali WSL2. Verification uses the existing uv 0.13.10 environment and CPython 3.11.18. The `master` branch has no commits and the project is untracked. The initial fingerprint of `src`, `research`, `tests`, `docs`, and `.github` was `e624005495f5c2969cbcf86897f8a9d1efea496a8de61fca445979e138e26d24`, matching the last audit. The commands use offline uv with synchronization disabled. The repository’s packaging test builds and installs the project’s own wheel temporarily as part of the authorized suite. No third-party dependencies were installed.

| Path | Implemented or present |
| --- | --- |
| `src/safe_twin/core/configuration/` | Loader, typed error classes, configuration validation, canonical UTF-8 JSON, core SHA-256, explicit deferred benchmark hash functions |
| `src/safe_twin/contracts/` | Strict model base, effective configuration, six infrastructure action types, observable resources and edges, public scenarios and requests, budgets, simulation and uncertainty results, decisions and failures, engine traces and sandbox evidence |
| `src/safe_twin/{control,evaluation,execution}/` | Namespace scaffolding |
| `research/src/safe_twin_research/` | Restricted configuration, YAML loaders, amendment resolution and audit, Oracle scenario, explicit projections to public configuration and scenario |
| `research/config/` | Canonical provisional configuration and A001 amendment |
| `tests/`, `.github/workflows/ci.yml`, `.pre-commit-config.yaml` | Unit, integration, property and isolation tests, packaging check, CI, and local check configuration |
| `pyproject.toml`, `research/pyproject.toml`, `uv.lock` | Production and research build manifests, static and test configuration, dependency lock |
| `AGENTS.md`, `README.md`, `docs/` | Project rules, blueprint, assumptions, progress and completion reports through Phase 2 |

The blueprint includes requirements, high- and low-level design, data contracts, database and deployment design, threat and sandbox models, API and SDK, scale, testing, roadmap, decisions, architecture review, and research specifications. The code supports configuration and schema boundaries today. An Oracle evaluator, synthetic generator, digital twin, graph engine, simulations, uncertainty estimator, adaptive decision pipeline, firewall, sandbox runner, API, dashboard, and runtime monitoring are deferred. F0/F1/F2 are simulation fidelities independent of sandbox execution. The current decision and evidence classes describe data; they do not run actions. The four planes and modular monolith remain the appropriate architectural baseline.

## Security and acceptance findings

Findings marked confirmed are established by reading the named code or the recorded tests. Potential runtime effects are labeled where the consumer does not yet exist. Static evidence is used for security-sensitive failure modes. No exploit payloads, stress cases, or arbitrary submitted code were executed.

### F01 · HIGH · Public schema accepts research-derived data through generic fields · Blocks Phase 3

**Evidence** — `src/safe_twin/contracts/_common.py:57–82` checks `key_str in FORBIDDEN_RESEARCH_KEYS` while walking dictionary keys. `src/safe_twin/contracts/environment.py:45–55` defines `key: str` and `value: str | int | float | bool` for `AttributeEntry`. `src/safe_twin/contracts/scenarios.py:20–28` admits these entries as `public_simulation_inputs`. At `research/src/safe_twin_research/contracts/projection.py:16–23`, the projector copies `observable_environment=src.observable_environment` and `public_simulation_inputs=src.public_simulation_inputs`. Scalar fields in `src/safe_twin/contracts/{actions,decisions,failures,traces,evidence}.py` also admit unrestricted semantic content, including config values, evidence references, failure messages and refinement reasons. The scenario ID pattern at `_common.py:20` checks 64 lowercase hexadecimal characters. It cannot establish whether the ID was derived from a hidden label. `research/src/safe_twin_research/contracts/oracle_scenario.py:31–45` contains the separately typed restricted scenario fields.

**Impact and verification** — Confirmed schema-level channel through supported validated inputs. Current tests demonstrate rejection of named dictionary fields and omission of the enclosing Oracle fields, but they do not prove information-flow isolation for arbitrary scalar content. No generator derives public identifiers from Oracle labels today, and no online engine consumes the data. Review the type of each copied field and the distinction between a mapping key and the value stored in an `AttributeEntry.key` field. No runtime reproduction was performed.

**Correction** — Use a typed, audited public feature vocabulary and validate provenance at the research-to-engine handoff. Generate public identifiers from approved public inputs or independently assigned opaque identifiers. Constrain evidence references and log fields. Add tests showing identical public serialized output when only restricted labels or metadata change.

### F02 · HIGH · YAML resource bounds and key handling are incomplete · Blocks Phase 3

**Evidence** — `src/safe_twin/core/configuration/loader.py:29–53` uses a `SafeLoader` subclass, rejects duplicate mapping keys and unsupported tags. At lines 56–64, `_check_depth` recursively visits values without an alias/node work budget. Lines 92–112 call `yaml.load(...)` before `_check_depth` and end with `return {str(k): v for k, v in parsed.items()}`. String conversion can conflate distinct YAML keys after duplicate checking. Lines 67–82 resolve and compare paths before file operations. Lines 123–130 use `stat()` followed by `read_text()`.

**Impact and verification** — Duplicate and unsafe-tag checks and ordinary path containment passed in the existing suite. Resource use during construction and traversal is not bounded by the post-parse depth check. Non-string keys and filesystem changes between resolution and reading have weaker error and containment guarantees than the loader name suggests. Static finding. No resource-exhaustion or filesystem race reproduction was performed.

**Correction** — Reject non-string mapping keys and unsupported aliases, enforce depth and node budgets before construction, bound reads at the file handle, and preserve a typed error surface. Review handle-based containment if the directory is concurrently writable by untrusted actors. Add small deterministic regression cases.

### F03 · HIGH · Amendment acceptance and effective-version provenance are not bound · Blocks Phase 3

**Evidence** — `research/src/safe_twin_research/configuration/amendment_resolver.py:45–57` accepts `satisfied_gates: frozenset[str]`. Lines 73–112 sort amendments by ID, require `ACCEPTED`, compare the gate string, and assign `working_data["effective_version"] = amendment.resulting_version` after every application. Lines 114–119 replace active amendment IDs with the newly applied IDs. The schema permits status and gate metadata from YAML (`research/src/safe_twin_research/configuration/schemas.py:64–77`, `configuration/loader.py:27–34`).

**Impact and verification** — The function implements deterministic resolution of its inputs. It cannot attest that an input marked accepted was approved by the project lead. Two eligible disjoint amendments can leave a combined state under the last amendment's version. Current canonical A001 is verified unapplied. `tests/property/test_reproducibility_hashing.py:80–98` tests order for amendments that never apply, so it does not cover this state. Review resolver flow and the existing accepted-amendment fixture at `tests/unit/test_amendment_resolver.py:64–82`.

**Correction** — Resolve from trusted approval evidence bound to the exact amendment identity and base. Define composition and version semantics or reject ambiguous multi-amendment combinations, retain historical active IDs, and cover applied and rejected paths. Keep A001 pending.

### F04 · HIGH · Checked-in CI omits the research path for pytest · Blocks Phase 3

**Evidence** — `.github/workflows/ci.yml:40–44` runs `PYTHONPATH=research/src uv run lint-imports`, then separately runs `uv run pytest --cov=safe_twin`. `tests/unit/test_amendment_resolver.py:1–16` imports the research package during collection. The root package installs only `src/safe_twin` (`pyproject.toml:31–40`).

**Impact and verification** — Confirmed CI/local configuration mismatch. A clean run has no declared research path for pytest and does not measure research coverage. Remote failure remains an inference because remote CI was not executed. Inspect step-local environment assignment and module-level imports.

**Correction** — Expose research to the test step by explicit path or declared install and run the verified two-package branch-coverage command from a named clean checkpoint.

### F05 · MEDIUM · Unchecked Pydantic APIs bypass normal guarantees · Does not independently block Phase 3

**Evidence** — `src/safe_twin/contracts/_common.py:73–82` uses `ConfigDict(strict=True, extra="forbid", frozen=True)` and a before-validator. There is no project source use of `model_construct`. The only production `model_copy(update=...)` is `src/safe_twin/core/configuration/hashing.py:30–38`, using a locally constructed `ReproducibilityHashes`. The default instance-revalidation policy is unchanged. Scenario projection forwards nested model instances at `research/src/safe_twin_research/contracts/projection.py:16–23`. Normally validated collections use tuples and nested frozen models, for example `src/safe_twin/contracts/environment.py:45–93`.

**Impact and verification** — No mutable container was identified in the normal validated public environment path. Unchecked construction or copy can create values that the normal validation path would reject and can compromise deep immutability if those instances cross a trust boundary. This is a misuse risk, absent an identified untrusted ingress caller. The existing immutability test (`tests/unit/test_core_contracts.py:142–150`) covers ordinary assignment and tuple mutation.

**Correction** — Build trusted boundary objects from validated primitives, review nested instance revalidation, and prevent unchecked constructors or updates from handling external inputs. Keep trusted internal copies narrowly scoped and covered by invariant tests.

### F06 · MEDIUM · Hashes and wire representations have incomplete binding tests · Does not independently block Phase 3

**Evidence** — `src/safe_twin/contracts/actions.py:118–160` hashes the action type, environment, target and serialized parameters with sorted JSON and compares the digest in an after-validator. It also checks parameter action type, separately from the discriminated union. `src/safe_twin/core/configuration/serialization.py:13–39` normalizes signed zero for configuration, excludes `hashes`, and uses sorted compact JSON. `src/safe_twin/contracts/configuration.py:179–186, 198–213` accepts caller-supplied hash strings of the correct shape. General validation at `src/safe_twin/core/configuration/validation.py:36–45` does not recompute them. Action hashing does not include the versioned model’s `schema_version` or mirror the config signed-zero normalization.

**Impact and verification** — Existing tests cover action digest tampering, type checks and round trips (`tests/unit/test_core_contracts.py:101–138`, `tests/property/test_contracts_properties.py:28–78`). Recomputing SHA-256 over changed input is possible by design, so it proves content consistency under validation and supplies no source authentication. A shape-valid configuration hash can be inconsistent with configuration bytes. Cross-runtime and future version semantics remain unverified.

**Correction** — Verify supplied config digests or make them derived-only. Specify hash versioning and signed-zero behavior, add canonical golden fixtures, and use separate authenticated provenance where required.

### F07 · MEDIUM · Cross-contract identities and budget constraints lack a binding layer · Does not independently block Phase 3

**Evidence** — `src/safe_twin/contracts/environment.py:77–93` models dependencies without cross-reference or uniqueness validation. `scenarios.py:20–28` does not join the action’s environment or target to the snapshot. `requests.py:16–43` bounds `ComputeBudget.amount`, but does not bind it to `EffectiveConfig` limits or establish tenant/principal provenance. `traces.py:30–46` checks digest shapes without recomputation and uses an independent evaluation identifier. The result and decision contracts carry version/identity fields without a shared evaluation envelope (`simulation.py:71–89`, `decisions.py:24–43`). Paths in this paragraph are relative to `src/safe_twin/contracts/`.

**Impact and verification** — Type and format guards work for tested cases. Unit tests cover non-positive, non-finite, Boolean and string budgets (`tests/unit/test_core_contracts.py:154–159`). A future consumer could correlate independently well-formed records incorrectly. A tenant ID in a model establishes no authenticated identity. Compare fields and validators directly.

**Correction** — Define snapshot and tenant binding rules, enforce action-target and edge integrity, and correlate request, result, trace and decision in a validated evaluation envelope. Resolve the relationship between request and configured budgets before engine integration.

### F08 · MEDIUM · Completion, failure, decision, and execution semantics need tighter modeling · Does not independently block Phase 3

**Evidence** — `src/safe_twin/contracts/decisions.py:37–54` uses `is_executable_token: Literal[False] = False`, rejects `AUTHORIZE` with structured failures and rejects `REVIEW` or `BLOCK` with automatic execution. The after-validator has no equivalent prohibition for `AUTHORIZE` and requires neither evidence nor a linked completed evaluation. `simulation.py:83–89` requires failure for non-completed states, but permits `COMPLETED` with failure. `uncertainty.py:49–83` rejects non-finite values, disallows numeric values for unavailable estimates, and validates ranges for available estimates, but does not bind failure status to `failure` presence. `failures.py:14–33` defines the structured taxonomy. `evidence.py:45–69` bounds finite resource metrics and declares `is_ground_truth: Literal[False] = False`. These paths are relative to `src/safe_twin/contracts/`.

**Impact and verification** — Confirmed contract inconsistency. A normal validated `REVIEW` permitting automatic execution, or `AUTHORIZE` containing explicit failure data, is rejected. A caller can still create an `AUTHORIZE` record without evidence or a link to completed evaluation. No current decision producer or execution consumer exists. Read the after-validators alongside `tests/unit/test_core_contracts.py:219–320`.

**Correction** — Make outcome and failure combinations explicit, require final decisions to bind to validated evaluation evidence, and remove or force off automatic-execution fields during research. Keep executable authorization a separate control-plane type when the applicable phase is approved.

### F09 · MEDIUM · Packaging test covers exclusion and a minimal installed import · Does not independently block Phase 3

**Evidence** — `tests/isolation/test_packaging_isolation.py:24–54` builds a wheel and sdist and checks named archive entries. Lines 56–84 create a temporary virtualenv, install the wheel `--no-deps --no-index`, then use `python -I` to import `safe_twin, safe_twin.core` and expect a `ModuleNotFoundError` for research. `research/pyproject.toml:5–16` omits a dependency on `safe-twin`, despite the research loader importing engine APIs (`research/src/safe_twin_research/configuration/loader.py:7–12`).

**Impact and verification** — The existing test genuinely checks production artifact entry names, installation of the local wheel, and package absence in that clean interpreter. It does not prove that the installed functional contract or loader can import with the published runtime metadata, that research installs standalone, or that a renamed copied research artifact would be detected. The existing packaging case passed.

**Correction** — Assert a positive production archive manifest. Import representative functional APIs from the installed wheel with the locked runtime dependencies, and test the research distribution’s declared engine dependency separately.

### F10 · MEDIUM · Unbounded graph input and nested scanning create prospective scale limits · Does not independently block Phase 3

**Evidence** — `src/safe_twin/contracts/environment.py:59–93` has unbounded resource, edge and attribute tuple counts. `_common.py:57–82` scans nested payloads before model-level validation. The configuration scanner uses similar recursion at `src/safe_twin/contracts/configuration.py:61–73`.

**Impact and verification** — Source-level cost risk. There is no public ingress or measured graph throughput. Scale claims and distribution choices remain unverified. Inspect collection bounds and nested validation paths.

**Correction** — Specify byte, cardinality and depth limits at ingress and benchmark representative graph sizes before choosing infrastructure changes.

### F11 · LOW · Documentation and checkpoint claims need reconciliation · Does not independently block Phase 3

**Evidence** — `README.md:165, 202, 274–307` links F2 to sandbox execution in parts of the README and declares Phase 0 with no implementation. `docs/PROGRESS.md:4, 13–17, 48` records Phase 2 pending approval while its closing instruction points to Phase 0. `docs/PHASE_2_COMPLETION_REPORT.md:119–126` records 72 formatted files and calls an untracked tree clean. `research/config/ground_truth.yaml:10–13` lists file/database categories beyond the infrastructure-only current action schema at `src/safe_twin/contracts/actions.py:33–41`.

**Impact and verification** — Confirmed documentation drift and distinction between prospective support and built contracts. The current format check counts 73 files and Git has no commit checkpoint. Prior reports are historical records.

**Correction** — Align the README and progress summary, track explicit approvals against a named source snapshot, and label future action categories and provisioning clearly.

### F12 · INFORMATIONAL · Scope of the verified isolation controls · Does not independently block Phase 3

**Evidence** — `pyproject.toml:96–135` declares four import-linter contracts and production-only build targets appear at lines 31–40. `tests/isolation/test_boundaries.py:11–76` includes a negative AST import test. `src/safe_twin/core/configuration/hashing.py:41–48` raises phase-labeled `NotImplementedError` for benchmark hashes.

**Impact and verification** — The observed build and import checks support static dependency direction and package isolation. There is no observed online Oracle import, production execution path, or benchmark output. Process, network, data-store isolation and runtime enforcement remain deferred.

**Correction** — Keep static checks and add runtime evidence when the relevant boundaries become executable. Preserve independently controlled Oracle storage and permissions.

## Research integrity and test quality

`research/config/ground_truth.yaml:1–3, 44–83` and `research/config/amendments/A001.yaml:1–11` retain effective `0.2.2`, proposed `0.2.3-proposed`, `proposed_not_accepted`, the base prevalence bounds of `0.15–0.30`, `design_frozen_pending_validation`, `pending_prompt_2_mode_b`, and null benchmark digests. `tests/unit/test_amendment_resolver.py:27–48` asserts A001 is unapplied. `research/src/safe_twin_research/configuration/projection.py:19–33` produces an ineligible research configuration. Generic `EffectiveConfig` eligibility is conditional rather than globally impossible (`src/safe_twin/contracts/configuration.py:212, 240–250`). `src/safe_twin/core/configuration/hashing.py:41–48` defers the benchmark hashes. No fabricated benchmark result or implemented experiment was identified in the audited artifacts. F01 prevents attesting blanket Oracle information exclusion through public inputs.

The authoritative mathematical specifications were unavailable. `docs/ASSUMPTIONS_AND_OPEN_QUESTIONS.md:31–41, 49–52` leaves uncertainty decomposition and propagation, escalation and cost functions, calibration metrics and acceptance targets, effect sizes and sample sizes, and synthetic-to-real validity open. Consequence units and `c_true` semantics also remain provisional (`docs/PHASE_2_COMPLETION_REPORT.md:163–166`).

The current tests cover unsafe-tag rejection, duplicate keys, ordinary input limits and traversal, action invariants, non-finite budgets, canonical amendment state, projections and wheel exclusion. Confidence is lower for semantic research isolation, applied multi-amendment ordering, cross-model joins, graph input size, packaging runtime imports, and failed result combinations. `tests/property/test_version_invariants.py:12–20` varies a five-character forbidden set against a fixed version value. It is a reasonable finite check, but does not test general version parsing. No source hardcoded safety decision was found. The project model currently distinguishes sandbox evidence from ground truth.

## Prioritized corrections and phase verdicts

1. Obtain a stable checkpoint and make CI reproduce the two-package verification. Keep the branch local unless publication is separately approved.
2. Close public research feature channels before introducing a generator or Oracle. Bound the YAML boundary and establish amendment approval and version provenance. Keep A001 unapplied.
3. Add focused regression coverage for hash binding, cross-object consistency, fail-closed semantics, and functional production wheel imports. Record separate statement and branch metrics.
4. Reconcile the documentation and record human gate approval against the corrected checkpoint. Start Phase 3 only after explicit approval. Resolve the ground-truth semantics needed for any Oracle work.

| Phase | Verdict | Basis |
| --- | --- | --- |
| 0 | **PASS WITH CONDITIONS** | Local foundation, lint, typing, and packaging checks are present and operational. Require a reproducible checkpoint and CI for the integrated tree. The historical 12-test snapshot cannot be reconstructed from current Git history. |
| 1 | **FAIL** | Configuration functions and A001 regression are present. YAML limits and amendment approval/provenance require correction. The reported 47-test and 92% historical snapshot is unverified. |
| 2 | **FAIL** | Contracts and static isolation are implemented. Semantic Oracle exclusion and CI parity are not established. |

**Phase 3: NO-GO.** This audit authorizes no changes to implementation or phase state.

## Independent verification results

The current run used the requested command arguments. `UV_NO_SYNC=1` and `UV_OFFLINE=1` kept the existing environment and prevented dependency downloads. Test subprocesses were reviewed before execution. The reviewed packaging test invokes the local build, installs the built wheel with no dependencies, and runs a fixed isolated-interpreter import check. The post-run source and manifest fingerprints matched the opening fingerprints with the new report excluded. Git status was captured before the report was written.

| Command | Exit | Actual result |
| --- | ---: | --- |
| `uv lock --check` | 0 | `Resolved 41 packages in 11ms` |
| `uv run ruff format --check .` | 0 | `73 files already formatted` |
| `uv run ruff check .` | 0 | `All checks passed!` |
| `uv run mypy` | 0 | `Success: no issues found in 33 source files` |
| `PYTHONPATH=research/src uv run lint-imports` | 0 | `Analyzed 43 files, 135 dependencies.` and `Contracts: 4 kept, 0 broken.` |
| `PYTHONPATH=research/src uv run pytest --cov=safe_twin --cov=safe_twin_research --cov-branch --cov-report=term-missing -v` | 0 | `89 passed in 43.89s`. Zero failures and skips. |
| `git status --short` | 0 | Output below |

```text
?? .github/
?? .gitignore
?? .pre-commit-config.yaml
?? .python-version
?? AGENTS.md
?? README.md
?? apps/
?? config/
?? docs/
?? infrastructure/
?? pyproject.toml
?? research/
?? scripts/
?? src/
?? tests/
?? uv.lock
```

`git log -1 --oneline` printed `fatal: your current branch 'master' does not have any commits yet`. That establishes local history state. It cannot establish whether another checkout or remote ever received a push. No push was performed during the audit. Historical Phase 0 and Phase 1 counts and percentages could not be rerun against their exact snapshots because those snapshots are absent. See `docs/PHASE_0_COMPLETION_REPORT.md:116` and `docs/PHASE_1_COMPLETION_REPORT.md:124–131`.

### Statement and branch coverage

Branch collection was already enabled at `pyproject.toml:88–90` before the explicit `--cov-branch` argument. The terminal's **94%** is combined statement-plus-branch coverage. Parsed coverage JSON from this run recorded the following counts.

| Scope | Statements covered | Statement coverage | Branch outcomes covered | Branch coverage |
| --- | ---: | ---: | ---: | ---: |
| Production | 661 / 686 | 96.36% | 108 / 134 | 80.60% |
| Research | 221 / 231 | 95.67% | 34 / 42 | 80.95% |
| Combined | 882 / 917 | 96.18% | 142 / 176 | 80.68% |

The combined run missed 35 statements and 34 branch outcomes and reported 32 partial branches. Below is the terminal per-file breakdown. Percentages in the `Cover` column combine statements and branches. Files with zero branches contribute statement coverage only.

```text
Name                                                                  Stmts   Miss Branch BrPart  Cover   Missing
-----------------------------------------------------------------------------------------------------------------
research/src/safe_twin_research/__init__.py                               2      0      0      0   100%
research/src/safe_twin_research/configuration/__init__.py                 5      0      0      0   100%
research/src/safe_twin_research/configuration/amendment_resolver.py      55      2     28      3    94%   37, 41, 116->119
research/src/safe_twin_research/configuration/loader.py                  22      4      0      0    82%   23-24, 33-34
research/src/safe_twin_research/configuration/projection.py               8      0      0      0   100%
research/src/safe_twin_research/configuration/schemas.py                 97      4     12      4    93%   99, 103, 105, 157
research/src/safe_twin_research/contracts/__init__.py                     3      0      0      0   100%
research/src/safe_twin_research/contracts/oracle_scenario.py             32      0      2      1    97%   50->52
research/src/safe_twin_research/contracts/projection.py                   7      0      0      0   100%
src/safe_twin/__init__.py                                                 2      0      0      0   100%
src/safe_twin/contracts/__init__.py                                      12      0      0      0   100%
src/safe_twin/contracts/_common.py                                       40      2     16      2    93%   46, 94
src/safe_twin/contracts/actions.py                                       68      1      6      1    97%   96
src/safe_twin/contracts/configuration.py                                129      7     34      7    91%   57, 114, 116, 140, 156, 234, 237
src/safe_twin/contracts/decisions.py                                     30      1      6      1    94%   53
src/safe_twin/contracts/environment.py                                   47      1      2      1    96%   55
src/safe_twin/contracts/evidence.py                                      34      0      0      0   100%
src/safe_twin/contracts/failures.py                                      19      0      0      0   100%
src/safe_twin/contracts/requests.py                                      24      0      0      0   100%
src/safe_twin/contracts/scenarios.py                                     12      0      0      0   100%
src/safe_twin/contracts/simulation.py                                    49      1      6      2    95%   54->56, 86
src/safe_twin/contracts/traces.py                                        23      0      0      0   100%
src/safe_twin/contracts/uncertainty.py                                   50      4     18      5    87%   52->54, 72, 74, 80, 82
src/safe_twin/control/__init__.py                                         1      0      0      0   100%
src/safe_twin/core/__init__.py                                            1      0      0      0   100%
src/safe_twin/core/configuration/__init__.py                              6      0      0      0   100%
src/safe_twin/core/configuration/errors.py                               10      0      0      0   100%
src/safe_twin/core/configuration/hashing.py                              16      0      0      0   100%
src/safe_twin/core/configuration/loader.py                               63      7     24      3    86%   79, 101-104, 107, 126
src/safe_twin/core/configuration/serialization.py                        20      1      8      1    93%   17
src/safe_twin/core/configuration/validation.py                           28      0     14      1    98%   50->exit
src/safe_twin/evaluation/__init__.py                                      1      0      0      0   100%
src/safe_twin/execution/__init__.py                                       1      0      0      0   100%
-----------------------------------------------------------------------------------------------------------------
TOTAL                                                                   917     35    176     32    94%
============================= 89 passed in 43.89s ==============================
```
