# SAFE-TWIN independent Phase 3B implementation audit

**Date** 2026-12-01. **Verdict** `PHASE_3B_FAIL`. **Recommendation** Withhold Phase 3B acceptance and keep Phase 3C blocked. The checked release inputs match the approved bindings. The implementation does not enforce those bindings through every supported generation entry point. The full native suite was stopped before staging, as required when source review identifies a HIGH blocker.

## Workspace and release integrity

HEAD is `64460759b952a00ac271fddcec1f9de928ae38e6`. The only tracked modification is `docs/PROGRESS.md` (5 insertions, 3 deletions). The observed untracked set is:

- Docs: `PHASE_3A_R1_V03_CORRECTION_REPORT.md`, `PHASE_3B_IMPLEMENTATION_REPORT.md`, `PHASE_3_IMPLEMENTATION_PLAN.md`, `PHASE_3_OPEN_DECISIONS.md`, `PHASE_3_REQUIREMENTS_TRACEABILITY.md`, `PHASE_3_SCIENTIFIC_SPECIFICATION.md`, and the v0.2 and v0.3 generator specifications.
- Research: `research/config/phase_3b_release_record.yaml` and ten `research/src/safe_twin_research/scenarios/` modules: `__init__.py`, `actions.py`, `config.py`, `errors.py`, `generator.py`, `intake.py`, `observable.py`, `rng.py`, `serialization.py`, and `topology.py`.
- Tests: `tests/research/test_phase_3b_generator.py` and `tests/research/test_phase_3b_intake_and_pool.py`.

No unexpected tracked implementation, shared test, canonical config, dependency, lockfile or CI changes were found. The scoped Git diff exited 0 with no output. The inventory includes all Git-visible tracked and nonignored untracked files except this report. The 114-path fingerprint is `a7beff9528b32a36e1b34ffb55d6ff92667c0bf0a99a22a4bff8767cbe86f859`, SHA-256 of LF-joined rows of lowercase per-file SHA-256, two spaces and path, sorted in PowerShell. The search for JSONL, .env, PEM, key and log filenames outside Git and venv returned no matches. Source review found no credential-bearing fields or dataset writer in the new package. This was a scoped inventory and source review.

| Binding | Independently observed |
| --- | --- |
| Profile raw bytes | `89c11031a3bbc818312b43dc82dd55287a759d318b0ec31629780e3a48e0073c` |
| Canonical public EffectiveConfig | `24f8e8e5fe27fe28a32b3da9a070cf353ab65947c7ed65797951cd9b67c9b11a` |
| Accepted lock blob | `463e5da0b1b95afa153597a838c415ce573cd164a0214966aeb9b21d070a1` |
| Working-tree lock | Byte-identical to the accepted Git blob |

The configuration probe used the existing native CPython 3.11.18 interpreter, the trusted YAML loader and fail-closed resolver, the authoritative public projection and `compute_core_config_sha256()`. It returned exit 0. Effective and proposed versions were `0.2.2` and `0.2.3-proposed`, with applied IDs `()` and audit reason `status:proposed_not_accepted` for A001. Mode B was `pending_prompt_2_mode_b`, both benchmark hashes were null and public production eligibility was false. The existing literal-false execution flags and disabled execution plane are unchanged.

## Security and compliance findings

References in this section are relative to `research/src/safe_twin_research/scenarios/` unless otherwise noted. Findings were established by source inspection and existing test assertions. No bypass reproduction was executed.

| ID | Severity | Evidence and acceptance consequence |
| --- | --- | --- |
| B01 | HIGH | **Release verification is bypassable across supported APIs.** `generator.py:78–105` checks model classes, index, config version and seed, with no trusted release verification. The function is exported. `config.py:83–172` accepts paths/root for loading and caller-provided release, profile, config and bytes for verification. Descriptor-safe loading protects containment but does not establish that the bytes or approval record came from the approved release source. Verification compares caller-provided values to each other, does not check the fixed approved checkpoint, exact path or exact 1000 count against trusted facts, and does not revalidate the record/profile before use. The two-candidate test expressly supplies a changed release and matching profile to reach pool limits through the supported API. An approval literal and matching hashes are insufficient as authority. |
| B02 | HIGH | **External profile and serialization boundaries are weaker than v0.3.** `serialization.py:68–84` dumps any EngineScenario instance, without distinguishing validated internal results from unchecked objects, then checks bytes after allocation. `serialization.py:87–131` accepts any bounded source-valid scenario with self-consistent digests when no index is supplied. Supplying a profile alone has no effect. Candidate shape, action/profile allowlists, ordering and supported simulation inputs are therefore not enforced by default. The index branch delegates to the same unverified generator. A self-consistent unkeyed digest attests content, not profile membership. |
| B03 | MEDIUM | **Hard bounds and failure typing are incomplete.** `serialization.py:134–186` permits pool and manifest limits to be raised via unconstrained overrides and accepts a shorter profile. `intake.py:39–58,174–239` bounds raw JSON and preflights visits/strings, but a primitive tree can expand past the per-record byte cap when escaped and re-encoded for validation. The external verifier does not enforce the resulting byte cap. UTF-8 encoding of a decoded lone surrogate can escape as a raw encoding exception. `config.py:110–115` also dumps a caller-supplied config before validating its primitives. These are research-local findings. |
| B04 | MEDIUM | **Manifest claim disagrees with the reference.** The standalone reference produced a different manifest hash from the implementation report using the prescribed nine keys, factual release bindings and a final LF. The pool test checks manifest keys and the dataset hash computed from produced bytes. It does not independently compare the entire manifest against a reference. Capture the exact implementation-produced manifest in a later authorized run and reconcile the discrepancy before accepting it. |
| B05 | LOW | **Exact helper types and direct helper bounds.** `rng.py:29–32` rejects bool but accepts int subclasses despite the exact-int rule. `topology.py:22–36` only guards the lower node bound. The normal generator supplies n in [5,50], but the exported helper can allocate beyond that profile range. Validate exact helper arguments and cap graph work before allocating. |

**Required remediation.** Source approved values through a trusted release boundary independent of request data. Bind the exact checkpoint, profile location and bytes, lock, canonical config, approved runtime and exact seed/count there. Make public generation and index verification require that checked context, and keep unchecked computation internal. Validate before any dump. Enforce profile-level validation for external records independently of unkeyed identity checks, with explicit indexed replay for membership claims. Make hard maximums non-overridable except for lower validated test limits, bound encoding before use and return typed failures. Add regressions that exercise those trust paths without relying on self-consistent caller authorization. Preserve the direct accepted-release and complete-pool cases.

## Specification-to-code traceability

| v0.3 scope | Source evidence | Assessment |
| --- | --- | --- |
| §§2–4 observables and deterministic randomness | `observable.py`, `rng.py`, `generator.py` | On the intended path the public streams, resource draw order, integer capacity and milli-load conversion, roles and tiers, enum order, state weights, snapshot version and public simulation inputs match. Capacity is computed before the three median draws, then load uses one division. The arithmetic and nonwrapping rejection selection match. Raised helper input issues remain under B05. |
| §5 topology | `topology.py`, `observable.py` | All three families use consumer-to-provider edges, early primary skip with no optional draw, immediate degree updates, sorted remaining candidates, and sorted cyclic reversal with singleton draw. The ordinary n range produces at most 98 edges. Permuted ranks and sorted output do not expose the internal index through the resource ID alone. |
| §6 actions | `actions.py`, unchanged production action contracts | Fixed category order, sorted target choice, and all typed draws agree with the spec. Scale uses the chosen target’s reserve count. The authoritative action hash binds schema, environment, target and parameters. No execution or Oracle support is inferred. |
| §7 scenario and manifest | `generator.py`, `serialization.py`, `config.py` | Canonical encoder normalizes signed zero and preserves arrays, fields and defaults. On the intended path scenario IDs hash the envelope excluding self ID. Output is in-memory with one LF per record and manifest. Trust and complete external profile checks fail review under B01–B03. Manifest claim needs reconciliation under B04. |
| §§8–9 isolation and intake | `__init__.py`, `errors.py`, `intake.py`, imports of all ten new modules and foundation packaging config | Source has no direct Oracle, restricted replay, cohort selection, latent or execution imports, and no writer. Exact primitive trees, duplicate-key checks, ancestry cycles, finite values, numeric tokens and depth are addressed in bounded JSON intake. Later artifact-level and runtime isolation evidence is still required. |

## Reference evidence

I separated the reviewed stdlib reference definitions from the test module and ran only that reference, without loading any generator, production RNG or production serializer for the vector calculation. It is independent of the implementation under test, with reference code supplied by the implementation author. It is not a second independently authored full generator. No dataset was written. The reference command exited 0.

| Vector | Observed |
| --- | --- |
| Seed bytes | `["safe-twin-public-v0.2",42,0,"size",0]` encoded as UTF-8 |
| First 64-bit hash word | `0x56266022b7f7b745` |
| Rejection, `rej_test`, bound (2^{63}+1) | `5963704682367214047` after 5 words |
| First empty cyclic fixture index at n=2 | 9, with skip followed by one singleton selection; the graph is the pair in both directions |
| Scenario ID index 0 | `8404857ccc2ced832f03315a3932c4889bd9af5c3aba6dd22a82d5387d75b437` |
| Scenario ID index 1 | `b5fb8604ab009c93fd031cf481624d1c93ba9b14966893e6fb912e10859537d2` |
| Scenario ID index 999 | `8ff11d6cc602f386c5c732bc14cfacf13afc04abc570d0c028042229f3048e91` |
| Complete public reference JSONL | 1000 records, 9038665 bytes, `3ac1cd9ffc6459566d5a73cf9aadcfa1f243c24037e448147bc4eb8a6d5875dc` |
| Complete public reference manifest | 541 bytes, `230accc133fa5b5fd79f96d70d6954b45df78c75e023c1fcfd81623a2e412dcc` |
| Implementation report manifest claim | 541 bytes, `ac99262c5fe3a5e8c9a7b3bec838eaa3d8533fbf18a712dd1a6411c2880d5751` |

The reference sweep applies the six action formulas and requested numeric conversion throughout. Separate per-parameter forced vectors and an independent exhaustion run were not established. The checked-in exhaustion assertion substitutes a hash failure before attempting the next word. The checked-in cross-process test compares generated bytes at two hash seeds and index orders. It was reviewed but not executed in this audit. Full runtime equivalence between the implementation and reference remains unverified.

## T01–T11 acceptance matrix

| Gate | Source-reviewed test evidence | Audit disposition |
| --- | --- | --- |
| T01 | Full pool test asserts count, record bounds and forbidden-key text scan. Construction validates typed models. | Partial. Independent validation of every serialized record and digest is absent from the test. |
| T02 | Generator test checks first word, reference rejection/count, weighted/shuffle comparisons and exhaustion before hashing. | Substantive. Add exact-type and limit edge cases. |
| T03 | Numeric test compares the capacity and load vector to the reference and checks range and float types. | Partial. No forced extrema or explicit stopped-load/replica fixtures. |
| T04 | Four layered samples compare draws and edges. A forced empty n=2 cyclic fallback checks exact count. | Partial. Add specific hotspot and maximum graph assertions. |
| T05 | Forty generated samples cover six categories, target membership, a discriminator mismatch and empty resource list. | Partial. Does not force every parameter choice and each target state as described. |
| T06 | Three dictionaries and IDs are compared to the independent helper, and subprocess bytes compared across seeds/order. | Partial. Python equality does not distinguish all numeric types or signed zero, and no explicit signed-zero or reference canonical byte assertion covers these cases. Cross-process execution remains unverified here. |
| T07 | Count, LF, caps, duplicate scenario and lower-budget failures are tested. | Fails specification review. The test constructs a two-candidate release accepted by the verifier. Complete manifest hash is not independently asserted, and duplicate environment handling lacks a dedicated fixture. |
| T08 | AST check scans the ten scenario modules for named forbidden imports. | Structural only. Runtime, import-linter and artifact isolation checks were not rerun. |
| T09 | Profile/lock mismatch, duplicate keys, NaN, invalid UTF-8, depth, integer tokens, cycles, string/visit cap and supplied scenario ID tested. | Incomplete. No representative maximum valid graph, counterfeit release/unchecked approval, wrong runtime/config, explicit signed-zero assertion or independent action-digest tamper case at external intake. |
| T10 | Actual structure and action-category coverage checked in the pool; no label assertions rely on outcomes. | Appropriate diagnostic intent. Runtime results unverified in this audit. |
| T11 | Public-only API and fixed-pool design reviewed. | Structural evidence only. Paired hidden perturbations, persisted artifacts and membership/runtime evidence remain due at 3D/3E. |

No historical task-1082/task-1086 logs were found in the workspace. The reported 8 passes in 25.58 seconds and static-check outputs are implementation-agent reports and were not independently rerun. There is no basis to infer test manipulation.

## Verification and coverage

Git status, diff, fingerprint, file hashes and source inspection were performed before any reference calculation. The scoped diff exited 0. The binding probe and standalone reference exited 0 with the results above. An initial PowerShell audit search exited with `Missing argument in parameter list.` due to unsupported brace expansion. It was corrected in the successful inventory/source search. No verification suite attempt was started.

| Measure | Result |
| --- | --- |
| Native snapshot setup and fresh locked sync | Not started after HIGH finding |
| Ruff format/lint, Mypy, import-linter and full pytest | Not executed for this audit |
| Production aggregate branch coverage, minimum 80% | UNVERIFIED |
| Research aggregate branch coverage, minimum 80% | UNVERIFIED |
| New scenarios modules, applicable 90% target | UNVERIFIED per module |
| Production actions.py and applicable security-sensitive modules, 90% targets | UNVERIFIED |
| Deferred loader, Oracle and later module coverage | Existing gates remain open |

## Scientific and architectural preservation

The approved default reference emits exactly 1000 unlabeled development candidates. The implementation’s supported pool interface fails to enforce that exact count against an independent authority. There is no source evidence of harm labeling, prevalence measurement, latent or Oracle generation, held-out generation, targeted cohorts, filesystem publication or execution in the new modules. These structural observations establish neither independent runtime compliance nor scientific model validity.

Retain OD-04/07/08/09/10 before 3C and OD-06 before 3D. F09 clean-runner build proof, global F10, F01 generator provenance and F12 runtime isolation remain open at their existing gates. Phase 4 remains blocked pending independent Phase 3E acceptance and provenance evidence. The Project Lead should require correction of B01 and B02 and a review of B03–B05, then establish an independent implementation/manifest replay and one bounded native verification against the corrected snapshot before accepting 3B.
