# SAFE-TWIN Foundation Closure Acceptance Review

**Date** 2026-12-01. **Baseline and current HEAD** `a4ea29a0407ac14c12bcc8b37450c15f3b6ae6a5`. This review covers the current working tree, including uncommitted changes.

## Acceptance decisions

| Gate | Verdict | Evidence |
| --- | --- | --- |
| Phase 0 | PASS WITH CONDITIONS | Local foundation and workflow are in place. Clean-runner packaging remains outstanding. |
| Phase 1 | PASS WITH CONDITIONS | F02 and F03 close on source review for the current trusted-caller boundary. Current verification is pending. |
| Phase 2 | PASS WITH CONDITIONS | F01 closes structurally. Generator provenance is a proposed mandatory Phase 3 exit gate. Current verification is pending. |
| Phase 3 | NO-GO pending verification and approval | No current HIGH source blocker was established in the reviewed Phase 0–2 interfaces. A full native verification run and explicit phase approval are pending. |
| Phase 4 | BLOCKED | Phase 3 generator provenance gate must pass before Phase 4. |
| Production | UNAUTHORIZED | Execution remains disabled. |

Conditional phase verdicts describe source readiness. They confer no phase approval and do not attest the coverage thresholds.

## Git and integrity evidence

The tracked baseline diff reports 14 files changed, 715 insertions and 167 deletions. It includes the progress log, research resolver/configuration schemas and exports, research loading/projection, production loading and trace checks, and six test files. Three existing untracked documents were included in the source inventory. The previous Round 2 independent report is one of those untracked documents and has been preserved. `git -c core.safecrlf=false diff --check a4ea29a` exited 0 with no output. The scoped baseline diff for `config`, `research/config`, `uv.lock`, `.github`, and `src/safe_twin/execution` exited 0 with no diff.

Research YAML matches the baseline. Effective version is `0.2.2`, proposed version is `0.2.3-proposed`, A001 is pending, `proposed_not_accepted` and unapplied. Natural harmful prevalence is 0.15–0.30, the A001 proposal is 0.22–0.25, and targeted borderline prevalence is 0.18–0.22. Freeze status is `design_frozen_pending_validation`, Mode B remains `pending_prompt_2_mode_b`, and both benchmark hashes are null. Research projection declares production eligibility false and validated decision flags remain literal false.

## Finding-by-finding disposition

| Finding | Disposition | Basis |
| --- | --- | --- |
| F01 HIGH — Current structural isolation | VERIFIED_CLOSED | Field projection, contract validation and import boundaries retained. Tampered incoming action digest check now has a regression assertion. |
| F01 — Generator provenance | ACCEPTABLE_DEFERRAL | Mandatory Phase 3 exit gate for the generator-dependent requirements below. |
| F02 HIGH — YAML containment | VERIFIED_CLOSED | Root anchored traversal fixes the Round 2 finding within the trusted-caller boundary. Runtime regression evidence awaits the full run. |
| F03 HIGH — Amendment authorization | VERIFIED_CLOSED | Round 2 deny behavior remains. No new amendment application path found. |
| F04 HIGH — CI research path | VERIFIED_CLOSED | Relative research path and both coverage namespaces remain present. Remote execution is unverified. |
| F05 MEDIUM — Unchecked instances | PARTIALLY_RESOLVED | Projection and resolver validate their inputs. Direct-helper and unchecked serialization assumptions remain. |
| F06 MEDIUM — Canonical hashing | VERIFIED_CLOSED | Canonical hashes retained, and projection validates rather than replaces the action digest. |
| F07 MEDIUM — Cross-contract binding | PARTIALLY_RESOLVED | Trace stages match decision config version. Request, cost and evidence binding remain incomplete. |
| F08 MEDIUM — State consistency | PARTIALLY_RESOLVED | AUTHORIZE traces reject trace failures and require a completed stage. Mixed-stage aggregation remains open. |
| F09 MEDIUM — Packaging reproducibility | PARTIALLY_RESOLVED | Offline build inputs depend on cache state. Clean-runner reproducibility is a separate outstanding acceptance condition. |
| F10 MEDIUM — Aggregate input cost | PARTIALLY_RESOLVED | Local limits remain. Wide-input aggregate work is still unbounded by a global limit. |
| F11 LOW — Documentation alignment | PARTIALLY_RESOLVED | Baseline and pending review recorded. README and progress next-step text still describe older phase state. |
| F12 INFORMATIONAL — Runtime isolation | ACCEPTABLE_DEFERRAL | Static package controls remain in place. Runtime Oracle isolation must be verified before evaluation uses Oracle artifacts. |

## F02 — Filesystem containment

`src/safe_twin/core/configuration/loader.py:100–230` checks the three open flags and descriptor-relative capability, requires an absolute `Path`, rejects parent traversal, and opens root components individually from the filesystem anchor with directory and no-follow flags. The same descriptor walk protects descendants. The final descriptor is opened nonblocking and no-follow, then checked with `fstat` for a regular file before reading. The public file loader reads the pinned descriptor, bounded to one byte over the cap, and checks UTF-8. Both research loaders at `research/src/safe_twin_research/configuration/loader.py:17–47` enforce root shape and delegate to this path. No internal YAML reader reopens the pathname returned by `resolve_safe_config_path`. The latter is explicitly a point-in-time check.

Containment within the selected root does not authorize root selection. The loader is a local library primitive with a trusted caller supplying the absolute root. An integration must obtain the root from trusted application configuration and protect the directories from unauthorized writers. It must never let request payloads select the root. The library does not enforce file ownership, mount policy or root allowlists.

Directory descriptors are closed during traversal and on normal exceptions. File descriptors are closed on failed type/stat checks and on ordinary wrapper exceptions, and the context manager owns the descriptor during reads. Exceptional interruption around ownership transfer and failures in close itself were not tested. The code retains byte, depth and node bounds and typed failures for invalid encoding and ordinary scalar-conversion errors. New tests at `tests/unit/test_configuration_validation.py:341` and `tests/isolation/test_research_config_isolation.py:90` exercise symlinked ancestors, root policy and delegation. They supplement the previous FIFO, non-regular-file, descendant symlink and descriptor cleanup fixtures.

## F01 — Structural isolation and Phase 3 exit gate

`research/src/safe_twin_research/contracts/projection.py:18–77` explicitly reconstructs approved resources, edges, environment, action and public simulation inputs. It passes the original action digest to the canonical action validator. The new test at `tests/isolation/test_schema_isolation.py:221` constructs unchecked tampered models and expects the specific digest mismatch, so rejection for a different validation failure would fail the test. The existing paired fixture at line 133 holds the public model fixed, changes hidden Oracle fields and checks identical public output. Public schemas validate feature names and values and reject restricted fields. Source inspection and retained AST/import contracts support the current production-to-research boundary. Current import-linter execution is pending.

Deferral covers generator-dependent provenance only. Before accepting Phase 3 outputs, require:

1. An approved specification of observable inputs and evidence that public features and topology derive only from those inputs.
2. No feedback from labels, consequences, latent state, cohort, stratum or rho into public generation. Legitimate correlation between observables and outcomes can remain.
3. Deterministic identifiers and metadata derived from public-only inputs or opaque counters, independently of protected fields.
4. Paired generator-level regressions varying hidden data at fixed observables and comparing public generation, projections and persisted artifacts. Record reproducible provenance hashes without exposing restricted contents.

Phase 4 remains blocked until independent verification of this gate. Existing projection invariance provides structural evidence, with semantic provenance still unverified.

## F03 — Preserved closure

`research/src/safe_twin_research/configuration/amendment_resolver.py:100–232` still leaves the validated base effective, with an empty applied list even for matching caller-created evidence. The hypothetical assessment returns a separate non-authoritative model. The canonical A001 file remains unchanged.

## F09 — Build reproducibility

The production and research packaging tests still call `uv build --offline` at `tests/isolation/test_packaging_isolation.py:25,154`. Both manifests specify `hatchling>=1.25.0,<2.0.0` separately from the locked runtime/dev dependency graph. CI restores a cache when available and runs locked sync before pytest. That sync can seed some build artifacts. It does not explicitly provision exact backend and transitive build inputs for both isolated builds. The separate CI build occurs after pytest. A fresh runner can pass if preparation supplies the required cache inputs, but the checked-in workflow does not establish that condition. Warm-cache success would not close F09.

The closure report proposes pinning the complete build dependency set or supplying a verified wheelhouse. Neither change appears in the implementation or CI. A cold-cache proof using explicit, reproducible build preparation remains outstanding.

## Test evidence and coverage

The closure report claims `52 passed in 19.66s`, zero failures/skips, Ruff format and lint success, and Mypy success on five modified files. These are reported focused results. The diff adds targeted negative tests for root ancestry, unsupported descriptor capability, cleanup, both research loader entry points, and wrong digest. Existing invariance and parser assertions remain. The earlier amendment test expectation changes intentionally enforce fail-closed behavior. No weakened security assertion was identified in the reviewed diff. No current pytest, static-check suite, build or remote CI was run independently in this preparation stage.

| Measurement | Current status |
| --- | --- |
| Production branch coverage, minimum 80% | UNVERIFIED |
| Research branch coverage, minimum 80% | UNVERIFIED |
| Security-sensitive modules, target 90% branch coverage | UNVERIFIED |

## Native WSL verification proposal

Read-only inspection found Kali WSL home on ext4 (`/dev/sdd`), with `951G` available, uv `0.13.10` and native CPython `3.11.18` installed. The initial cache glob probe exited 1. A subsequent directory search found Hatchling 1.33.0 in the uv archive and cached wheel/index entries. Cache inspection does not establish completeness for the whole lockfile and both builds. No download is planned. Whether downloads are required is unverified. Missing artifacts will stop preparation and be reported.

Snapshot source is the current working-tree bytes for the exact Git selection `git ls-files --cached --others --exclude-standard`, sorted uniquely and excluding this audit output. It contains 90 paths: 25 under src, 13 under research, 13 under tests, 27 under docs, and 12 across workflow, app, config, infrastructure, scripts and root files. It includes all 14 tracked remediation edits and the three existing untracked documents. The digest of LF-joined rows of lowercase SHA-256, two spaces and path, sorted by PowerShell path, is `4d2fec6faaf500d5b1aa94bbb3c392ba1652b1f3b9910a4e7ad4020ddb3fe25f`. Refresh the inventory and fingerprint immediately before copying, verify the copied manifest, and recheck the source after copying. Exclude Git metadata, mounted venv, caches, coverage databases and generated artifacts.

After consolidated approval, create a new private directory under `/home/ram/safetwin-audit/` and a fresh native venv. Use the checked-in lock with `uv sync --locked --offline --python 3.11 --group dev`. For this single current-tree run, stage an isolated snapshot of the existing uv cache for the unchanged packaging tests, record the Hatchling artifact and resolved transitive build inputs where observable, and keep F09 open. Exact build dependency preparation for clean CI requires a later tracked correction. Run sequentially with offline/no-sync mode for verification after provisioning:

1. `uv lock --check`
2. `uv run ruff format --check .`
3. `uv run ruff check .`
4. `uv run mypy`
5. `PYTHONPATH=research/src uv run lint-imports`
6. `timeout 300s env PYTHONPATH=research/src uv run pytest -p no:cacheprovider --cov=safe_twin --cov=safe_twin_research --cov-branch --cov-report=term-missing --cov-report=json -v`

Capture exit codes and output, record package and per-module branch totals, and verify fingerprints. Stop after a failure or timeout and report it without retrying. Workspace creation and verification are pending approval.

