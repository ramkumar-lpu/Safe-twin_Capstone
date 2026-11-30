# SAFE-TWIN independent Phase 0–2 remediation acceptance audit

Audit date 2026-11-30. Workspace `E:\Capstone_SAfe_Twin`, with local verification in Kali WSL2 at `/mnt/e/Capstone_SAfe_Twin`. The original audit and remediation report are retained as historical evidence. Findings below apply to the audited working tree.

## Executive verdict

| Decision | Verdict | Basis |
| --- | --- | --- |
| Phase 0 | PASS WITH CONDITIONS | Engineering foundation and local boundary checks are present. Record the reviewed tree and reconcile status documentation. Remote CI remains unverified. |
| Phase 1 | FAIL | Amendment application lacks trusted approval authentication. YAML fixture handling improved, with residual filesystem and typed-error gaps. |
| Phase 2 | FAIL | Public schema and import isolation improved. Public-data provenance and trace consistency remain incomplete. |
| First local Git checkpoint | READY AS AN UNAPPROVED BASELINE | A local checkpoint can preserve evidence and make the next remediation diff reviewable. Phase acceptance should remain a separate decision. |
| Phase 3 | NO-GO | F03 is an acceptance blocker. F01 and F02 also require boundary conditions to be closed or explicitly scoped before entry. |
| Production deployment | UNAUTHORIZED | Research configuration is ineligible. Execution infrastructure and runtime isolation are outside the verified scope. |

## Acceptance matrix

The path prefixes used below are `src/safe_twin/` for production and `research/src/safe_twin_research/` for research. Tests are relative to `tests/`. Original findings and severity come from the [original audit](CODEX_AUDIT_REPORT.md). Source findings based on inspection are labeled as such. The existing suite provided bounded negative tests. No active exploitation or filesystem race was attempted.

| Finding and original root cause | Severity | Status | Phase 3 blocker |
| --- | --- | --- | --- |
| F01 Generic public feature keys and forwarded nested objects could carry research information | HIGH | PARTIALLY_RESOLVED | Yes. Establish public-data provenance at generator/intake design review. |
| F02 YAML parsing and path handling lacked pre-parse bounds and strict keys | HIGH | PARTIALLY_RESOLVED | Yes unless an immutable, trusted directory boundary is explicitly enforced for the research workflow and typed failures are addressed. |
| F03 Amendment acceptance and version provenance lacked binding | HIGH | PARTIALLY_RESOLVED | Yes. Application must fail closed until trusted evidence verification exists. |
| F04 CI pytest omitted the research path | HIGH | VERIFIED_CLOSED | No for the original workflow defect. Remote execution remains unverified. |
| F05 Unchecked model APIs could bypass validation | MEDIUM | PARTIALLY_RESOLVED | Covered by F03 where approval is concerned. Otherwise no independent blocker. |
| F06 Incomplete canonical hashing and wire-representation binding | MEDIUM | VERIFIED_CLOSED | No. Digest verification establishes content integrity. |
| F07 Cross-contract identities and budgets lacked bindings | MEDIUM | PARTIALLY_RESOLVED | No independent blocker for offline generation. |
| F08 Result, failure, decision, trace and execution semantics were incomplete | MEDIUM | PARTIALLY_RESOLVED | No independent blocker for offline generation. |
| F09 Packaging tests checked exclusion and minimal import only | MEDIUM | PARTIALLY_RESOLVED | No independent blocker. |
| F10 Unbounded collections and repeated scans | MEDIUM | PARTIALLY_RESOLVED | No independent blocker at the declared fixture scale. |
| F11 Documentation and checkpoint drift | LOW | PARTIALLY_RESOLVED | No independent blocker. |
| F12 Static isolation is narrower than runtime isolation | INFORMATIONAL | ACCEPTABLE_DEFERRAL | No for offline work with independent Oracle process and artifact controls before any evaluation. |

### F01 — Research isolation

`contracts/environment.py:59–115` and `contracts/scenarios.py:30–95` replace generic feature keys with enums and validate each value. `research/contracts/projection.py:18–83` explicitly reconstructs resources, edges, environment, action wrapper and simulation inputs. Action parameters are passed through as a typed model and revalidated by the action field. Projection recomputes the digest, so callers requiring validation of the incoming digest must validate before projection. `contracts/_common.py:78–112` rejects restricted mapping keys and revalidates strict contract instances. Scenario IDs and evidence references are syntax-constrained. The production import boundary is checked by both the AST tests and import-linter.

Regression evidence includes `unit/test_core_contracts.py:160,229`, `isolation/test_schema_isolation.py:79,102,133,206`, `isolation/test_research_config_isolation.py:16,66` and `isolation/test_boundaries.py:31,65`. The invariance test changes selected hidden fields at fixed public input. That demonstrates direct field exclusion for the fixture. By inspection, allowlisted numeric and Boolean values, action parameters, identifiers and free-text trace fields can still encode restricted data. Phase 3 needs public-first generation with approved observables, independent identifier derivation, a one-way public export, and paired hidden-state perturbation tests across generator, projection and persisted public artifacts. Treat legitimate correlations between observables and outcomes separately from dependence on protected labels or metadata.

### F02 — YAML security

`core/configuration/loader.py:36–95,116–184` checks UTF-8 byte size before event parsing, rejects anchors and aliases, bounds depth and nodes before composition, rejects duplicate/non-string mapping keys, and uses a bounded read. The default depth limit bounds recursive composition for accepted input. The context manager closes a successfully wrapped descriptor on normal completion and read exceptions. Tests at `unit/test_configuration_validation.py:197,206,229` cover the core negative cases using small fixtures.

Static review found that `Path.resolve` and the containment check at lines 98–113 occur before open. Stable out-of-root paths are rejected. On systems with `O_NOFOLLOW`, it applies to the final component of the resolved path. Resolution follows symlinks first and does not pin parent directories. There is no descriptor-based regular-file check after open. A directory controlled by an untrusted writer is outside the demonstrated guarantee, and a byte cap alone does not bound blocking I/O. Errors from path resolution, encoding a direct text input, and some explicit built-in YAML scalar constructors can escape the typed error handlers. If `fdopen` fails before ownership transfers, there is no explicit descriptor cleanup. These are source-review findings. The tests do not exercise concurrent path mutation or descriptor ownership failure. Anchor/alias handling is shared across research and production because the research loader delegates to this loader.

### F03 — Amendment governance

`research/configuration/schemas.py:163–173` defines a plain caller-constructible `ApprovalEvidence`. `research/configuration/amendment_resolver.py:41–56,69–191` checks public SHA-256 bindings over amendment payload and base config, base version, and equality with the amendment’s declared gate. Amendment lifecycle status is intentionally excluded from the content hash. A missing approval or mismatched gate leaves the amendment unapplied. The default rejects multiple applications, checks conflicting write paths, and appends historical active IDs. The only application entry point found is the resolver, also exported by `research/configuration/__init__.py`.

The resolver has no signature, trusted registry or authenticated principal check. It uses the caller-supplied approver name for provenance. `unit/test_amendment_resolver.py:29–43,83–106` is affirmative evidence: the test locally constructs ordinary evidence and calls the same exported resolver to apply a test candidate. This path has no test-only authorization seam. Existing tests at lines 46, 71, 109, 129, 151, 163 and 196 cover canonical A001 state, absent evidence, digest tampering, base/gate mismatches, proposal/rejection, conflicts and path scope. Those checks do not establish authentic approval.

The resolver verifies the requested base and applies the declared resulting version. Schema validation limits version string length. No transition policy enforces valid resulting version, prevents regression, checks historical ID reuse, or defines compatible final version selection when caller-enabled composition is allowed. Audit provenance therefore binds the data seen by the resolver without establishing the decision authority. Close by disabling real application until an independent trusted approval and gate source is wired through the resolver. Add explicit version and composition rules plus a negative test for unauthenticated evidence. Canonical A001 stayed proposed, unapplied and untouched in this audit.

### F04 — CI reproducibility

`.github/workflows/ci.yml:26–49` installs Python 3.11, synchronizes the lockfile, passes relative research `PYTHONPATH` to lint-imports and pytest, and explicitly requests branch coverage for both namespaces. The packaging step runs separately without the step-local research path. No developer-specific absolute path appears in the workflow. Local checks used the existing locked environment offline and used isolated test build directories. The workflow does not itself run the local `uv lock --check` check and a fresh `uv sync` and remote GitHub Actions run were outside this verification. Packaging regression coverage is listed under F09.

### F05 — Public boundary revalidation

`contracts/_common.py:98–112` and `contracts/configuration.py:163–165` revalidate instances used by supported model entry points. `unit/test_core_contracts.py:229` exercises unchecked nested model rejection and immutability. Direct helper use remains a separate trust assumption. Several nested config and research models have their own frozen config without instance revalidation, and `core/configuration/validation.py:48–54` reads eligibility from its model argument without revalidating it. The amendment resolver consumes supplied research and approval instances directly. Validate all externally sourced payloads at their actual entry point. Treat unchecked copy, construct and direct serialization as trusted internal operations.

### F06 — Hashing and wire representation

`contracts/actions.py:120–169` includes schema version and canonical action parameters, and validates the declared action digest. `core/configuration/serialization.py:13–48` and `contracts/configuration.py:210–235` implement canonical config serialization and check a supplied effective-config hash. Signed zero is normalized. See `unit/test_configuration_validation.py:83`, `unit/test_core_contracts.py:127`, and `property/test_reproducibility_hashing.py:68,81,125` for mismatch, deterministic sensitivity, golden serialization and unavailable benchmark hashes. Hashes remain unkeyed. Existing config allows hash attachment as a separate operation, so a caller requiring a published digest must also require its presence.

### F07 — Cross-contract bindings

`contracts/environment.py:139–153` checks unique resource IDs and endpoint presence, `contracts/scenarios.py:74–95` binds action environment and target, and `contracts/requests.py:51–65` binds action categories and compute budget. See `unit/test_core_contracts.py:193,269` and `property/test_contracts_properties.py:28,118`. Trace hashes are shape-validated at `contracts/traces.py:40–44`. No trace validator links them to an actual scenario/request or verifies stage evidence provenance, cost reconciliation or config-version identity. Before decision evaluation uses such objects, bind the trace to evaluated inputs at the orchestrator boundary.

### F08 — State and execution safety

`contracts/simulation.py:111–120` enforces several status/failure rules, `contracts/uncertainty.py:59–91` validates score and failure states, `contracts/decisions.py:43–69` requires evidence for AUTHORIZE and rejects failure-bearing decisions, and `contracts/traces.py:69–77` requires a completed stage for AUTHORIZE. Execution flags are literal false at validated boundaries and the execution package is scaffolding. See `unit/test_core_contracts.py:351,488`. Mixed trace states still require an explicit policy: the completed-stage rule alone does not reconcile trace-level failures, failed stages, cost or evidence relationships. The contract shape provides no evidence of an executable authorization mechanism.

### F09 — Installed artifacts

`isolation/test_packaging_isolation.py:14–171` builds production wheel and sdist, checks required and excluded members, and imports production contracts and a functional YAML parser through an isolated interpreter. Research wheel metadata declares `safe-twin>=0.1.0a0` at `research/pyproject.toml:10–14`, also checked at `integration/test_repo_invariants.py:20`. The functional test adds dependency paths sourced from the invoking environment. It thereby verifies functionality with those dependencies present while leaving metadata-only dependency resolution unverified. The research check inspects metadata and package build. A clean, dependency-resolved installation of both artifacts was outside the verified path. The isolation test selects the POSIX `bin/python` layout used in CI and WSL2.

### F10 — Resource limits

`contracts/environment.py:126–153` caps graph collections and uses a resource-ID set. `contracts/scenarios.py:66–84` caps public inputs, and `contracts/_common.py:78–95` caps walker depth. `unit/test_core_contracts.py:160,193,229,269,351` exercises related validation. Depth and local collection maxima do not bound total pre-validation scanning work. Nested parent and child validators can visit the same payload, and tuple conversion occurs before length checks in the relevant fields. The suite does not establish a global payload/work budget or scalability under wide input. Require bytes and aggregate work bounds when accepting externally supplied payloads.

### F11 — Documentation and provenance

`docs/PROGRESS.md:4,13–16` now marks audit pending and holds Phase 3. Its next step at line 48 still says to start Phase 0, as if no code exists. README project status likewise says no implementation exists and its suggested pytest command omits the research path and research coverage. The remediation report lists completion as its own claim subject to audit. Regression evidence for the underlying milestones is the local suite, particularly `isolation/test_boundaries.py:78` and `integration/test_repo_invariants.py:34`. No documentation-consistency test was found. Git has no first commit, so historical artifacts and tests cannot be compared against an authoritative pre-remediation tree.

### F12 — Runtime isolation deferral

`docs/PHASE_0_2_REMEDIATION_REPORT.md:55,160–166` defers process/network/database isolation to Phases 3, 10 and 15, and distinguishes Python immutability and static checks from OS isolation. `docs/ARCHITECTURE_DECISIONS.md:61–74` establishes the separate packaging/execution and disabled execution model. `isolation/test_boundaries.py:31–84` and the packaging tests prove only the declared static/install checks. Accept deferral for the Phase 0–2 library and offline workflows, with separate execution and no online access to Oracle inputs/results as a Phase 3 design condition. Deployed DB and network enforcement will need its own verification before activation.

## Newly discovered or clarified issues

- **Approval identity remains unauthenticated (HIGH, F03).** Existing positive tests demonstrate that the exported resolver trusts caller-supplied evidence. Binding checks remain useful after trusted identity and gate verification are established.
- **Resolved path containment is time-sensitive (F02).** The default filesystem guarantees depend on control of the full configuration directory tree and on the OS. The report’s no-follow description should be qualified accordingly.
- **Trace authority remains unbound (F07/F08).** Matching syntactic identifiers and a completed stage do not establish that a trace belongs to an evaluated request. No real execution path was observed.

## Research configuration integrity

| Required state | Observed in current tree |
| --- | --- |
| Effective and proposed versions | `0.2.2` and `0.2.3-proposed` in `research/config/ground_truth.yaml:1–3` |
| A001 status and provenance | `proposed_not_accepted`, targets `0.2.2`, pending and absent from active IDs. See `research/config/amendments/A001.yaml:1–11` and `ground_truth.yaml:65–69`. |
| Natural harmful prevalence | `0.15–0.30` in `ground_truth.yaml:48–49` |
| Proposed A001 prevalence | `0.22–0.25` in `A001.yaml:8–11`, consistent with `docs/PHASE_1_COMPLETION_REPORT.md:157` |
| Targeted borderline prevalence | `0.18–0.22` in `ground_truth.yaml:50–51` |
| Freeze status / Mode B | `design_frozen_pending_validation` / `pending_prompt_2_mode_b` in `ground_truth.yaml:69–73` |
| Benchmark digests | Both null in `ground_truth.yaml:74–75`. Calculator stubs at `core/configuration/hashing.py:41–48`. |
| Production eligibility | Research projection explicitly sets false at `research/configuration/projection.py:30`. |

The current values agree with overlapping facts recorded in the original audit at lines 124–130, and the proposal agrees with the completion report. The exact pre-remediation YAML is unavailable. The current file uses `model_type: synthetic_structured`, has subgroup counts of 500 and 1250, leaves rho target null and requires observable support. The available baseline does not establish a byte-for-byte or field-by-field comparison for all scientific inputs, including those settings. No amendment or benchmark approval is implied.

## Regression quality

The current suite includes specific negative assertions and positive behavior across the matrix above. Several high-value assertions share a single test function, especially contract state and identifier checks. The prior audit provides a count and coverage snapshot. With Git still unborn, an authoritative test-level diff cannot establish which cases were expanded, removed or weakened. Current coverage configuration contains no file-omit list for these modules. Missing tests include authentic approval rejection, end-to-end public provenance at generator stage, path-race handling, complete trace binding and dependency-resolved installation. Overall branch coverage and the requested per-module 90% target are assessed separately below.

## Independent WSL2 checks

The suite ran sequentially with the existing uv environment in offline and no-sync mode. Caches and coverage output were directed outside the workspace or disabled. The test run used the CI targets plus an additional JSON coverage report and disabled pytest cache provider. Both packaging tests ran within pytest.

| Check | Command | Exit | Observed output |
| --- | --- | ---: | --- |
| Lock | `uv lock --check` | 0 | `Resolved 41 packages in 58ms` |
| Format | `uv run ruff format --check .` | 0 | `75 files already formatted` |
| Lint | `uv run ruff check .` | 0 | `All checks passed!` |
| Types | `uv run mypy` | 0 | `Success: no issues found in 33 source files` |
| Imports | `PYTHONPATH=research/src uv run lint-imports --no-cache` | 0 | `Analyzed 45 files, 148 dependencies.` and `Contracts: 4 kept, 0 broken.` |
| Tests and packaging | `PYTHONPATH=research/src uv run pytest -p no:cacheprovider --cov=safe_twin --cov=safe_twin_research --cov-branch --cov-report=term-missing --cov-report=json:/tmp/safetwin-reaudit-coverage.json -v` | 0 | `95 passed in 103.64s (0:01:43)`. 95 collected, zero failures or skips. |
| Workspace | `git status --short` | 0 | Output below. |

The format result differs from the reported 74 files. The observed command reported 75 and all were formatted. The first WSL inventory call inside the Windows sandbox failed with `Access is denied.` and `Error code: Wsl/E_ACCESSDENIED` (exit 1). Approved WSL access succeeded. Early command wrappers had quoting or line-ending errors and produced no valid check results. The initial two Ruff invocations exited 2 with the following error. Both were rerun after pytest with `RUFF_NO_CACHE=true`, yielding the results above.

```text
error: invalid value '1' for '--no-cache'
  [possible values: true, false]

For more information, try '--help'.
```

The import-linter reported all four boundaries kept.

```text
Production code must never import safe_twin_research KEPT
Core must not depend on control, evaluation, execution, or research KEPT
Contracts must not depend on core, planes, or research KEPT
Core and contracts must not depend on external web frameworks or DB adapters KEPT
```

Workspace status before report creation.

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

`git log -6 --oneline` reported `fatal: your current branch 'master' does not have any commits yet`. That is local Git evidence. Remote GitHub Actions remains unverified.

### Statement coverage

| Scope | Covered statements | Statement coverage |
| --- | ---: | ---: |
| Production | 813 / 844 | 96.33% |
| Research | 281 / 294 | 95.58% |
| Both packages | 1094 / 1138 | 96.13% |

### Branch coverage

| Scope | Covered branches | Branch coverage |
| --- | ---: | ---: |
| Production | 169 / 200 | 84.50% |
| Research | 47 / 58 | 81.03% |
| Both packages | 216 / 258 | 83.72% |

The terminal `TOTAL` coverage of 94% combines statement and branch opportunities. Parsed JSON reports 93.84% on that combined measure. All six reported statement and branch percentages reproduced. All measured modules reported zero excluded lines.

### Security-sensitive module coverage

The requested 90% branch target was missed across the remediated scope. Modules without measured branches are marked N/A. Percentages derive from the exact observed numerator and denominator.

| Module | Statements | Branches | Branch coverage | 90% target |
| --- | ---: | ---: | ---: | --- |
| `research/configuration/amendment_resolver.py` | 84/88 | 37/42 | 88.10% | Missed |
| `research/configuration/loader.py` | 18/22 | 0/0 | N/A | N/A |
| `research/configuration/projection.py` | 8/8 | 0/0 | N/A | N/A |
| `research/configuration/schemas.py` | 104/108 | 8/12 | 66.67% | Missed |
| `research/contracts/oracle_scenario.py` | 40/41 | 2/4 | 50.00% | Missed |
| `research/contracts/projection.py` | 17/17 | 0/0 | N/A | N/A |
| `production/contracts/_common.py` | 50/53 | 21/24 | 87.50% | Missed |
| `production/contracts/actions.py` | 67/68 | 5/6 | 83.33% | Missed |
| `production/contracts/configuration.py` | 116/118 | 21/24 | 87.50% | Missed |
| `production/contracts/decisions.py` | 36/37 | 7/8 | 87.50% | Missed |
| `production/contracts/environment.py` | 76/80 | 12/16 | 75.00% | Missed |
| `production/contracts/evidence.py` | 34/34 | 0/0 | N/A | N/A |
| `production/contracts/failures.py` | 19/19 | 0/0 | N/A | N/A |
| `production/contracts/requests.py` | 33/33 | 4/4 | 100.00% | Met |
| `production/contracts/scenarios.py` | 46/46 | 17/18 | 94.44% | Met |
| `production/contracts/simulation.py` | 67/69 | 11/16 | 68.75% | Missed |
| `production/contracts/traces.py` | 35/37 | 3/6 | 50.00% | Missed |
| `production/contracts/uncertainty.py` | 51/54 | 18/22 | 81.82% | Missed |
| `production/core/configuration/errors.py` | 10/10 | 0/0 | N/A | N/A |
| `production/core/configuration/hashing.py` | 16/16 | 0/0 | N/A | N/A |
| `production/core/configuration/loader.py` | 86/98 | 30/34 | 88.24% | Missed |
| `production/core/configuration/serialization.py` | 19/20 | 7/8 | 87.50% | Missed |
| `production/core/configuration/validation.py` | 28/28 | 13/14 | 92.86% | Met |

### Fingerprints

The opening and post-verification inventory each contained 82 files. The aggregate SHA-256 matched before and after the checks.

```text
0E784821BB0A7C914007A16402C110E5C38692BEF8A2D6B225A4EB0EB6EB706A
```

Method: enumerate repository-visible Python, Markdown, YAML, TOML and `uv.lock` files, including hidden paths, with ignored files, `.git`, `.venv` and this report excluded. Sort paths with PowerShell, compute SHA-256 per file, then hash UTF-8 rows of path and digest separated by LF. Original audit SHA-256 `4FB372DD6070970CE07A9679E1532ADC385BD5FA53E056BB37EE800B6B3BDE86`. Ground truth SHA-256 `A1B1F933031AA9E592FBB86ED42711EA9806EC3E40E99DC420E9C618D9D40F25`. A001 SHA-256 `FA2C8CB257EC789296465F2DFD7B51FB8085AF31B1D8F381F72028801D88AC4F`.

Re-review the three remaining HIGH findings against a stable local checkpoint before seeking Phase 3 approval. The first gate is authentic approval or fail-closed amendment application. Record the filesystem trust assumption and the generator’s public-data provenance requirements explicitly. The audit leaves phase approval, A001, benchmark freeze and production deployment pending their respective human decisions.
