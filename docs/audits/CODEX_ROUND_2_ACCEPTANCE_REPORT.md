# SAFE-TWIN Round 2 independent acceptance audit

**Date** 2026-11-30. **Baseline** `a4ea29a0407ac14c12bcc8b37450c15f3b6ae6a5`, also the current HEAD. This report evaluates the uncommitted Round 2 changes against that baseline.

## Verdicts

| Gate | Verdict | Basis |
| --- | --- | --- |
| Phase 0 | PASS WITH CONDITIONS | The local checkpoint exists and the workflow retains the corrected research test invocation. Cold-cache packaging and remote CI remain unverified. |
| Phase 1 | FAIL | Amendment application now fails closed. The YAML loader still needs its trust anchor defined and enforced at the actual entry point. |
| Phase 2 | FAIL | Action integrity and trace checks improved. The public-data provenance gate remains outstanding, and Round 2 coverage is unverified. |
| Phase 3 | NO-GO | Resolve the YAML trust boundary, review the generator provenance design, and verify coverage against the corrected snapshot before seeking phase approval. |
| Production | UNAUTHORIZED | The research projection remains ineligible and automatic execution remains disabled. |

## Git diff review

`git rev-parse HEAD` returned the baseline SHA above. The tracked diff contained 12 files, 529 insertions and 163 deletions. It touches the research amendment resolver, schemas, exports and scenario projection, production trace and YAML loader, five test files, and the progress log. The remediation report was also present as an untracked file. `git diff --check` exited 0 with no output. The scoped `git diff --exit-code` for `research/config`, `config`, `uv.lock`, `.github`, and the prior audit directory exited 0 with no output. Git emitted line-ending conversion warnings on the initial diff, and the scoped review was repeated with `core.safecrlf=false`.

The amendment tests deliberately replace the former positive application expectation with a negative authorization assertion. Digest, base, gate, conflict, provenance and forbidden-path cases remain represented. The YAML suite adds contained regular file, absolute/relative paths, symlink rejection, FIFO and descriptor checks. The trace suite extends the existing test with version and failure assertions and changes the expected message for the equivalent completed-stage rule. The projection test retains its paired fixture and additionally checks equality with the original public model. The packaging tests retain the existing artifact and import assertions while changing dependency acquisition. No weakening of security assertions was identified in these changes. Two important omissions are an explicit invalid incoming digest projection regression and coverage of the root's ancestor trust assumption.

## Acceptance matrix

Statuses reflect independent source review and retained baseline evidence. Current runtime results are separately identified below.

| Finding | Status | Evidence and remaining risk |
| --- | --- | --- |
| F01 HIGH — Research data provenance | PARTIALLY_RESOLVED | `research/src/safe_twin_research/contracts/projection.py:18–77` reconstructs the public scenario and supplies the original digest to `CanonicalAction`, whose validator checks the payload. Public feature values remain schema-validated, with observable origin unverified. The generator gate remains outstanding. |
| F02 HIGH — YAML containment | PARTIALLY_RESOLVED | `src/safe_twin/core/configuration/loader.py:100–190` pins descriptors below the opened root. Initial root resolution still trusts the path to the root. See the trust-boundary analysis below. |
| F03 HIGH — Amendment authorization | VERIFIED_CLOSED | `research/src/safe_twin_research/configuration/amendment_resolver.py:100–232` has no application path. Closing the existing blocker depends on retaining this deny behavior until a trusted authority exists. |
| F04 HIGH — CI research path | VERIFIED_CLOSED | `.github/workflows/ci.yml:29–48` retains locked sync and relative research imports and measures both packages with branches. This is closure of the original invocation defect. F09 tracks clean-runner reproducibility. |
| F05 MEDIUM — Unchecked Pydantic instances | PARTIALLY_RESOLVED | The resolver reconstructs research and approval inputs from dumps, and the negative test at `tests/unit/test_amendment_resolver.py:165` exercises unchecked instances. General unchecked model serialization and direct helper assumptions remain, including `src/safe_twin/core/configuration/validation.py:48`. |
| F06 MEDIUM — Canonical digest integrity | VERIFIED_CLOSED | Round 1 digest checks and signed-zero normalization are retained. The projector now preserves the incoming digest. The existing canonical hashes are unkeyed and provide content integrity. |
| F07 MEDIUM — Cross-contract binding | PARTIALLY_RESOLVED | `src/safe_twin/contracts/traces.py:69–82` binds stages to the decision config version. Trace digests are still shape-validated without a bound request, and cost and evidence provenance remain unbound. |
| F08 MEDIUM — State and execution consistency | PARTIALLY_RESOLVED | AUTHORIZE traces now reject trace-level failures and still require a completed stage. A mixed trace can contain a failed stage alongside a completed one. Stage failure aggregation needs a policy before downstream reliance. Validated execution flags remain literal false. |
| F09 MEDIUM — Packaging reproducibility | PARTIALLY_RESOLVED | Both package builds in `tests/isolation/test_packaging_isolation.py:25,154` now use offline resolution. Cache inputs are implicit. Runtime imports still use dependency paths from the invoking environment. |
| F10 MEDIUM — Aggregate input cost | PARTIALLY_RESOLVED | Collection and depth bounds remain. The recursive public prevalidation scan still lacks an aggregate work bound for wide input. |
| F11 LOW — Documentation and checkpoint | PARTIALLY_RESOLVED | The local baseline and pending audit are recorded. `docs/PROGRESS.md:48` still says to begin Phase 0 as though implementation does not exist. README status also remains stale. |
| F12 INFORMATIONAL — Runtime isolation | ACCEPTABLE_DEFERRAL | Static and packaging boundaries remain in scope. Separate Oracle execution and access controls are required before evaluation uses Oracle data. Deployed process, network and DB controls require separate evidence before deployment. |

## F03 amendment authorization

The exported resolver revalidates its inputs, checks candidate IDs, target paths and base compatibility, and verifies supplied digest bindings. With even matching evidence and a matching declared gate, it records `no_trusted_approval_authority`. The result always uses the validated base as effective config and records an empty applied list. Accepted YAML status alone cannot apply changes. The separate assessment at lines 68–97 returns metadata and a compatibility flag. Its schema has literal-false authority flags and carries no effective configuration. Source search found no other supported amendment application entry point. Projection from a research config assumes a trusted base and does not apply amendments. Version validation rejects same-version transitions and historical ID reuse. It does not validate monotonic semantic version order, despite the remediation report's reference to regression checks. This is residual design work for any future application mechanism.

The focused evidence in `tests/unit/test_amendment_resolver.py:47–227` covers A001, caller-created matching evidence, hypothetical assessment, accepted YAML with no evidence, tampering, wrong base and gate, unchecked models, and duplicate or incompatible proposals. These tests were reviewed in source during this audit.

## F01 research data provenance

The rebuilt action now validates the supplied digest against the action fields and typed parameters. The restricted Oracle fields are outside the public contract and the projector does not read them. The invariance fixture at `tests/isolation/test_schema_isolation.py:133–217` holds the public input fixed while changing consequence, label, latent state, cohort, stratum and rho. It verifies direct structural noninterference for projection and preserves the source public model. It does not show that the public input was generated independently of restricted values. Features, identifiers and topology can remain syntactically valid even when derived from information the online engine should never receive.

The Round 2 remediation report documents public-first generation from approved observables, independent identifier derivation, and paired perturbation tests across generation, projection and persisted public artifacts. Require those design controls at Phase 3 entry and exercise the runtime tests before relying on generated datasets. Add a projection regression for rejecting a mismatched incoming digest through the supported validation boundary.

## F02 filesystem containment and parser behavior

The loader rejects lexical escapes, opens descendant directories relative to pinned descriptors with directory and no-follow flags, and opens final input nonblocking and no-follow. It uses `fstat` to reject a FIFO, directory or other non-regular file before reading. Reads are bounded. Ordinary open, stat, wrap and read error paths close the descriptors they own. Missing flags fail closed. The platform check does not explicitly test support for `os.open(..., dir_fd=...)`, so an implementation exposing the flags without that interface can raise an untyped error. A non-`OSError` from descriptor wrapping is outside its explicit cleanup. The tests at `tests/unit/test_configuration_validation.py:229–338` cover default resource limits and bounded negative fixtures, descendant and root-final symlinks, non-regular files and simulated `fdopen` failure.

At line 132 the root is opened by pathname and no-follow applies only to its last component. Nothing verifies or pins ancestors of `allowed_root` before that open. The public research loaders accept the root as an argument and simply delegate. The remediation report documents trusted ownership of the root itself but does not establish trusted ancestry or a stable root supplied by service configuration. Require a trusted root descriptor or constrain root selection and ancestry at the actual boundary. The exported `resolve_safe_config_path` closes its checked descriptor and returns a pathname. It is suitable for a point-in-time check and cannot preserve containment for a later reopen. Internal research reads use the descriptor-based loader.

Byte, depth and node caps and duplicate/non-string key, anchor, alias and unsafe-tag checks remain present. Direct UTF-8 encoding errors are now typed. Built-in scalar constructors can still raise conversion exceptions outside the `yaml.YAMLError` handler. This does not expand the permitted read boundary, but typed-error handling remains incomplete.

## F09 clean CI packaging

Both manifests declare an isolated Hatchling build requirement as a range. The project's locked dev sync can populate some build cache entries when installing the project, and setup-uv also enables cache restoration. Neither is an explicit, exact build-dependency bootstrap for both test builds. The offline subprocesses therefore depend on usable local cached build requirements and resolution metadata. An empty or insufficient cache can fail even with the development dependencies installed. A fresh CI runner could succeed if its sync populates everything the isolated builds reuse. The checked-in workflow has no evidence that this is guaranteed. Its separate online packaging build runs after pytest and cannot provide cache inputs to the earlier test step.

For reproducible testing, provision exact build requirements as declared inputs and verify the production and research builds with a fresh runner or a controlled empty cache populated only by that bootstrap. A local run against a warm cache only demonstrates behavior with those available artifacts.

## Research configuration integrity

Both research YAML files match the tracked baseline in Git. Their observed SHA-256 values also match those in the earlier independent report.

| Item | Observed |
| --- | --- |
| Effective and proposed version | `0.2.2` and `0.2.3-proposed` |
| A001 | `proposed_not_accepted`, pending and absent from active IDs |
| Natural harmful prevalence | `0.15–0.30` |
| Proposed A001 prevalence | `0.22–0.25` |
| Targeted borderline prevalence | `0.18–0.22` |
| Benchmark freeze and Mode B | `design_frozen_pending_validation` and `pending_prompt_2_mode_b` |
| Benchmark hashes | Both null |
| Production eligibility | Research projection explicitly sets false. Validated decision flags remain literal false. |

Ground truth SHA-256 `A1B1F933031AA9E592FBB86ED42711EA9806EC3E40E99DC420E9C618D9D40F25`. A001 SHA-256 `FA2C8CB257EC789296465F2DFD7B51FB8085AF31B1D8F381F72028801D88AC4F`.

## Verification results and limits

Antigravity reports 30, 34, 32 and 2 passing tests in four grouped runs, and successful static commands. Those are reported results. This audit performed source and Git inspection only. The HIGH gate findings triggered the requested stop before full coverage. No independent Round 2 test, package build, fresh runner, or remote CI run was performed.

| Round 2 coverage requirement | Result |
| --- | --- |
| Production aggregate branch coverage of at least 80% | UNVERIFIED |
| Research aggregate branch coverage of at least 80% | UNVERIFIED |
| Security-sensitive module branch coverage of 90% | UNVERIFIED |

The previous baseline independently measured 84.50% production and 81.03% research branch coverage. Those values apply to the baseline. Grouped test counts cannot establish Round 2 coverage.

## Native WSL verification proposal

Once the HIGH findings are ready for review, first inspect native storage with `findmnt -T "$HOME"` and `df -h "$HOME"`, and inspect the uv cache location and available artifacts read-only. Availability and free space were not measured at this gate. With explicit approval, create a fresh directory under the native WSL home, such as `~/safetwin-audit/round2-<snapshot-id>`. Inventory tracked paths and nonignored untracked paths and copy current working-tree bytes, including uncommitted remediation. Exclude Git metadata, the mounted virtual environment, caches, coverage databases, and generated artifacts. Compare SHA-256 manifests between source and staged snapshot and recheck the source after copying.

Create a fresh Linux virtual environment using the exact locked dependencies. Confirm the isolated build inputs for both packages separately because their backend constraints are not pinned in the lock. Try cache-only provisioning with approval and stop if inputs are missing unless their acquisition is separately approved. In the staged snapshot, run lock validation, Ruff format and lint, Mypy and import-linter sequentially. Run a single time-bounded full pytest branch-coverage command measuring both namespaces with JSON output. Record exit codes, failure output, per-package aggregates and per-module branch counts. If that attempt fails or times out, record the precise blocker and stop. The proposal remains pending and no workspace was created.
