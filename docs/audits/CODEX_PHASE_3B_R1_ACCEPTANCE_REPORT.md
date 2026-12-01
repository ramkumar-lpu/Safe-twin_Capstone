# SAFE-TWIN Phase 3B-R1 independent remediation acceptance audit

**Date** 2026-12-01. **Verdict** `PHASE_3B_FAIL`. **Recommendation** Withhold acceptance and keep Phase 3C blocked. R1 fixes the ordinary, unchanged-context release flow and reproduces the approved default pool. HIGH gaps persist in the checked-context boundary and typed-model serialization. The manifest discrepancy is resolved and originated in the prior audit reference input.

## Workspace and bindings

HEAD is `64460759b952a00ac271fddcec1f9de928ae38e6`. The only tracked edit is `docs/PROGRESS.md` (5 insertions, 3 deletions). Untracked items are the v0.2/v0.3 specs, correction report, implementation report, R1 remediation report, implementation plan, open decisions, traceability and scientific specification, the prior acceptance audit, the release YAML, ten scenarios modules (package exports, actions, config, errors, generator, intake, observable, rng, serialization and topology), and the two research tests. The scoped diff of existing production/research source, tests, config, dependency manifests, lockfile and CI exited 0 with no output. No unauthorized tracked modification was observed. No persisted JSONL or historical task logs were found by the scoped filename search.

Current inventory fingerprints all 116 tracked or nonignored untracked paths, including implementation and tests, excluding this report. SHA-256 of LF-joined rows of lowercase file SHA-256, two spaces, and Git path sorted in PowerShell is `684d8a91b10b5a8fe02b02e321ac698919c6a4a07417b4e07763268eb726ecea`. The prior 114-path aggregate was `a7beff9528b32a36e1b34ffb55d6ff92667c0bf0a99a22a4bff8767cbe86f859`. It cannot attest individual earlier untracked file bytes. The current raw release YAML SHA-256 is `caaa6e5413b87a165fcbd85a4eda488e5d84eb6b9d3dcfea19190498a679ca48`, matching the remediation inventory. Release fields match the approved values.

| Binding | Observed |
| --- | --- |
| Profile SHA-256, raw bytes | `89c11031a3bbc818312b43dc82dd55287a759d318b0ec31629780e3a48e0073c` |
| Public effective config SHA-256, existing projection/hash helper | `24f8e8e5fe27fe28a32b3da9a070cf353ab65947c7ed65797951cd9b67c9b11a` |
| Lock raw SHA-256 | `463e5da0b1b95afa153597a838c415ce573cd164a0214966aeb9b21d070a1` |
| Raw lock Git object | `9523b7f032e97198c4dbcc3d11a0de9452067b41`, equal to the accepted blob |
| Runtime, public seed and ordinary pool count | CPython 3.11.18, 42, 1000 |

The focused configuration probe obtained effective `0.2.2`, proposed `0.2.3-proposed`, empty applied IDs, and `status:proposed_not_accepted` for A001. Mode B remains `pending_prompt_2_mode_b`, benchmark hashes remain null and production eligibility is false. Canonical configuration and execution code are unchanged.

## B01–B05 closure matrix

References to scenarios modules below are relative to `research/src/safe_twin_research/scenarios/`.

| Finding | Severity | Closure | Evidence and remaining change |
| --- | --- | --- | --- |
| B01 release authority | HIGH | PARTIALLY_CLOSED | `config.py:298–461` binds the release record to approved constants and guards completed context construction. Ordinary single, pool and indexed APIs now require checked context. However, `config.py:129–183,464–485` stores mutable context slots, returns nested object references, and checks cached scalar copies without checking the nested objects against them. `generator.py:197–207` and `serialization.py:388–421` consume the nested release record after that check. The exact current seed/count and manifest facts need to be the same immutable facts verified and consumed. Capture a verified primitive snapshot or revalidate the consumed data before use, with regressions for altered nested state. |
| B02 profile and serialization | HIGH | PARTIALLY_CLOSED | External JSON/dict intake now applies source validation, digests, profile checks and optional indexed replay. The exported serializer still uses a shape-only check at `serialization.py:109–133,256–267`. Exact classes and tuple containers do not establish validity or provenance. An unchecked same-class nested value can reach model_dump without validating scalar fields, action parameters, collection cardinalities, digest or ID. `config.py:260–286` similarly checks some exact nested classes then dumps before bounded field validation. Reject non-trusted objects at the serialization/config boundary, or build a bounded primitive projection before validation/dump. Add same-class unchecked and nested-cardinality regressions. |
| B03 hard bounds and typed failures | MEDIUM | PARTIALLY_CLOSED | Record LF is reserved, pool and manifest overrides are lower-only, duplicates fail, malformed Unicode is typed and the primitive path checks encoding growth. `generator.py:56–81` normalizes the whole input before iterating the encoder, whose individual pieces are materialized before checking their byte counts. That is bounded reasonably on the preflighted external path but does not bound the unchecked typed dumping path. Validate the input before recursive normalization or dumping, cap collections and scalar lengths, and distinguish a generic encoder from a supported bounded profile entry point. |
| B04 manifest discrepancy | MEDIUM | CLOSED | Independent STDLib canonical construction agrees byte for byte with the captured 541-byte implementation output. The prior reference used a mistyped lock digest at byte offset 292. Replacing the approved 0 with 1 reproduces exactly the prior reference hash. Details below. |
| B05 integer and topology helper limits | LOW | CLOSED | `rng.py:29–32` rejects subclasses and bool, and the existing positive weights, rejection and counter logic is retained. `topology.py:27–54` guards exact n and caps it before allocation. Small fixed fixtures are separately exposed; the random generator itself still draws 5–50. The reference and implementation pool hashes did not change. |

### Trust boundary notes

Descriptor-relative artifact reads use a filesystem anchor, no-follow and nonblocking flags, and a regular-file check. The caller must choose the workspace root from trusted configuration. The checkpoint comparison authenticates the release-record field against the approved constant. The code does not independently attest Git checkout identity at runtime, which remains a trusted deployment/snapshot precondition. The tested workspace independently passed that check.

The authority improvements address a counterfeit release submitted as untrusted data. The audit does not claim a hostile Python process can be contained by a Python token. The remaining B01 issue is the explicit supported-boundary integrity requirement for a legit context whose nested state changes after authorization, including mutation or replacement by trusted integration code. The verifier checks one representation and the generator consumes another. Internal complete-candidate generation is private by naming and no longer exported via the package; low-level public helper functions still expose deterministic pieces, and should remain clearly designated as helper operations without approval or release semantics.

B02 profile validation checks count, contiguous resource IDs, ordered features, state, capacity/load lattice, replica support, edge types and sorted uniqueness, typed action support, target-scale semantics, and exact simulation tuple. Enum and endpoint enforcement come from the preceding source validation. The profile checker leaves `environment_id` at the generic contract pattern and applies a global edge cap of 98 instead of the graph-size-dependent `2n-2`. A small graph can therefore satisfy checks while exceeding the allowed topology budget. Enforce the v0.3 environment ID form and graph-dependent bound, and state which graph structure rules are validated without an index. Exact indexed comparison provides a separate, stronger membership test if sourced from an intact checked context. Self-consistent hashes alone only bind content.

No adversarial bypass was executed. The negative regression cases were inspected in source and the release/digest/canonical flow was exercised on the approved unmodified inputs. No Oracle, latent, outcome selection, dataset publication or execution path was found in the scenarios modules. Global F10 remains unresolved.

## B04 authoritative manifest

The following UTF-8 line is followed by exactly one LF, with no BOM or other delimiter.

```json
{"candidate_count":1000,"effective_config_sha256":"24f8e8e5fe27fe28a32b3da9a070cf353ab65947c7ed65797951cd9b67c9b11a","foundation_checkpoint":"64460759b952a00ac271fddcec1f9de928ae38e6","generator_version":"safe-twin-phase-3b-generator-v0.3","lock_sha256":"463e5da0b1b95afa153597a838c415ce573cd063164a0214966aeb9b21d070a1","profile_sha256":"89c11031a3bbc818312b43dc82dd55287a759d318b0ec31629780e3a48e0073c","public_dataset_sha256":"3ac1cd9ffc6459566d5a73cf9aadcfa1f243c24037e448147bc4eb8a6d5875dc","public_seed":42,"python_version":"3.11.18"}
```

The independent expected object used approved literals, raw-file hashes, the authoritative config digest and the independently replayed reference dataset digest. A standalone stdlib encoder sorted keys, used compact separators and appended LF. Comparing the exact bytes captured from the implementation returned `expected 541 ac99262c5fe3a5e8c9a7b3bec838eaa3d8533fbf18a712dd1a6411c2880d5751 byte_equal True`. There is no differing byte between expected and implementation. SHA-256 without LF is `cd2d648138d8e4770ede7aded666634380f081db8e35e8ac7fdff24b090be8a8`.

The prior reference's hash `230accc133fa5b5fd79f96d70d6954b45df78c75e023c1fcfd81623a2e412dcc` is reproduced by changing exactly the zero-based byte 292 (the 38th character of the `lock_sha256` value) from ASCII `0` to `1`. The prior reference thus hashed a lock value containing `573cd163164a` where the accepted lock contains `573cd063164a`. This corrects the earlier audit's reference-input error. Tests, release facts and golden expectations were preserved.

## Independent reference and implementation replay

Two fresh CPython 3.11.18 processes in the existing native venv imported the audited worktree sources with bytecode writes disabled. They generated the three samples in orders `0,1,999` and `999,0,1` under `PYTHONHASHSEED=0` and `99999` respectively, then generated the complete normal pool in memory. Both exited 0. A separate stdlib-only reference run, extracting only reviewed reference definitions from the research test, imported no production generator or serializer. The reference run exited 0. This reference is independently implemented from the production path, with reference code authored by the remediation team. An independent stdlib manifest comparison also exited 0.

| Index | Scenario ID | Canonical record SHA-256 including LF, both replays and reference |
| --- | --- | --- |
| 0 | `8404857ccc2ced832f03315a3932c4889bd9af5c3aba6dd22a82d5387d75b437` | `fbc910b4bc0d352644cbeaee7d65a8852718880076a27b02f2e1cd2dfd458df5` |
| 1 | `b5fb8604ab009c93fd031cf481624d1c93ba9b14966893e6fb912e10859537d2` | `98a08e1e51db54322088ed9ccefdc1f6e5f316f8efb9895b9ab46fb5e8dfdf88` |
| 999 | `8ff11d6cc602f386c5c732bc14cfacf13afc04abc570d0c028042229f3048e91` | `5b2364fa5e6e348b33eaf57ba485c7c49a05d9c77b985e3064a1e468c9797fd1` |

All three runs agreed on `1000` records, `9038665` JSONL bytes and SHA-256 `3ac1cd9ffc6459566d5a73cf9aadcfa1f243c24037e448147bc4eb8a6d5875dc`. No dataset was written.

## T01–T11 regression matrix

| Gate | Actual source-reviewed assertion or observed replay | Remaining gap |
| --- | --- | --- |
| T01 | Pool test parses all 1,000 lines, validates typed scenarios, checks action digests and compares serialized scenario IDs. | Full test not executed here. ID equality with the generated record is supplemented by the independent pool reference. |
| T02 | Seed/hash, rejection including `2^64`, weight/shuffle parity, invalid integers and pre-hash exhaustion assertions. | Runtime assertion results not independently rerun. |
| T03 | Explicit numeric extrema and median reference. | Numeric extrema test does not itself force a stopped service and check its demand/replica observables. |
| T04 | Layered and hotspot edge/draw parity, max-size graph cap, empty cyclic fallback, n bounds and small graph fixtures. | Full test unexecuted. |
| T05 | Six categories, target membership, scale support at r=0 and r=1 across three states, action discriminator and empty list. | Still no explicit forced matrix for every non-scale parameter choice and target state. |
| T06 | Independent exact bytes for three indices, explicit signed-zero/float spelling and cross-process comparison in tests. | Focused external replay passed independently; full test unexecuted. |
| T07 | Count, LF, keys and exact manifest bytes, two collision types and lower-budget failures. | Default complete replay passed. Mutated-context exact identity remains open. |
| T08 | AST imports and no-writer export check. Source scan found no forbidden dependencies or writer. | Import-linter, wheel/sdist and runtime isolation not rerun. |
| T09 | Counterfeit bindings, wrong file/config/runtime, invalid token and no-context indexed path, malformed input, escaping bounds and n=50 fixture. | Does not prove post-authorization nested integrity or safe handling of same-class unchecked fields. The n=50 fixture is a maximum resource count, with no demonstrated joint maximum valid record shape. |
| T10 | All six action categories checked without label-based quotas. | Default independent run reproduced the pool; scientific validity remains outside scope. |
| T11 | Public-only normal flow with separate replay policy. | Full generator/projection/persisted and membership evidence remains due in 3D/3E. |

The reported `10 passed in 36.64s` comes from the remediation report. Historical task logs were unavailable and no inference about test manipulation is warranted.

## Native verification and coverage

Per the stop rule, no fresh verification workspace, dependency sync, Ruff, Mypy, import-linter, or 300-second full pytest attempt was started. Only read-only integrity checks and the focused native replays above were executed. Production and research package branch coverage against the 80% minimum, all new modules and production `actions.py` against the applicable 90% targets, and deferred module coverage are **UNVERIFIED** for R1. Existing historical coverage figures do not establish current thresholds.

## Required next gate

Bind authorization and output to the same verified release state, close typed pre-dump and external profile gaps, and add focused regressions for both. Then perform one fingerprinted native verification against the corrected tree and report all applicable coverage. Keep F09 and global F10 open, OD-04/07/08/09/10 mandatory before 3C, OD-06 before 3D, and F01/F12 at their later gates. Keep production disabled and Phase 4 blocked pending independent 3E acceptance and provenance verification.
