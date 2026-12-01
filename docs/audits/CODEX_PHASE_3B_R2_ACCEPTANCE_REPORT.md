# SAFE-TWIN Phase 3B-R2 independent final acceptance audit

**Date** 2026-12-01. **Verdict** `PHASE_3B_FAIL`. Withhold Project-Lead acceptance and keep Phase 3C blocked. R2 preserves deterministic replay and removes the R1 split between cached approval and consumption. Exact release-field validation and typed serialization conformance remain HIGH acceptance blockers. The full native suite stop rule applies.

## Workspace fingerprint and approved bindings

HEAD is `64460759b952a00ac271fddcec1f9de928ae38e6`. The only tracked edit is `docs/PROGRESS.md`. Untracked items are the two generator specs, Phase 3 scientific specification, implementation plan, open decisions and traceability, correction and implementation reports, both remediation reports, both earlier independent audits, release YAML, ten scenarios modules and two research test files. Relative to the R1 116-path inventory, the two additional paths are the R1 audit and R2 remediation report. The new 118-path fingerprint is `07403d4de13962880c3ba8d90580ddeeef39f1bc16b112d697b1239f3be754a8`. Method: hash LF-joined rows of lowercase per-file SHA-256, two spaces and Git path, sorted by PowerShell, for all tracked and nonignored untracked files excluding this audit report. The prior R1 fingerprint was `684d8a91b10b5a8fe02b02e321ac698919c6a4a07417b4e07763268eb726ecea`.

The scoped Git diff for existing production and research source, tests, config, dependency manifests, lockfile and CI exited 0 without changes. The raw lock Git object matched the accepted blob `9523b7f032e97198c4dbcc3d11a0de9452067b41`. The release YAML raw SHA-256 remained `caaa6e5413b87a165fcbd85a4eda488e5d84eb6b9d3dcfea19190498a679ca48` and its contents match the accepted fields. No unauthorized modification was observed. The scoped filename search found no dataset JSONL or historical task logs.

| Binding | Observed |
| --- | --- |
| Raw profile SHA-256 | `89c11031a3bbc818312b43dc82dd55287a759d318b0ec31629780e3a48e0073c` |
| Canonical public EffectiveConfig SHA-256 | `24f8e8e5fe27fe28a32b3da9a070cf353ab65947c7ed65797951cd9b67c9b11a` |
| Raw approved lock SHA-256 | `463e5da0b1b95afa153597a838c415ce573cd164a0214966aeb9b21d070a1` |

The focused WSL probe independently used the trusted source loader, amendment resolver, public projection and `compute_core_config_sha256()`. Both processes reported CPython 3.11.18, seed 42, and count 1000. Effective config was `0.2.2`, proposed `0.2.3-proposed`, A001 `proposed_not_accepted` with empty applied IDs, Mode B `pending_prompt_2_mode_b`, both benchmark hashes null and production eligibility false. Execution remains disabled.

## B01–B05 closure matrix

Module paths below are relative to `research/src/safe_twin_research/scenarios/`.

| Finding | Severity | Closure | Evidence |
| --- | --- | --- | --- |
| B01 release integrity | HIGH | PARTIALLY_CLOSED | `config.py:86–100,150–174,513–550` replaces the old nested references with a NamedTuple of copied facts after trusted authorization. Single and pool generation read the returned snapshot, and indexed intake routes through checked generation. Descriptor-relative trusted-root reads remain. `config.py:552–584` checks the tuple class and then compares its members by equality. NamedTuple does not enforce member annotations, and context slots permit snapshot replacement. There is no exact per-member type check before equality. Numeric equality can admit an equal-valued non-integer, and string-valued fields likewise lack exact type checks before consumption. The user-required type integrity gate remains open even though valid snapshots reproduce correctly. |
| B02 pre-dump and profile validation | HIGH | PARTIALLY_CLOSED | `serialization.py:118–290,424–440` replaces scenario dumping with explicit projections, size checks and source validation, materially closing the R1 recursive dump path. External intake enforces the environment regex and graph-dependent cap. The typed serializer verifies source contracts and ID, then returns bytes without applying `validate_v03_profile_conformance()`. Its supported output boundary therefore accepts a broader class of source-valid records than v0.3. In `config.py:250–367`, the effective-config projection still places several unchecked nested fields into `EffectiveConfig.model_validate()`; in particular `enabled_tiers` is carried into the recursive pre-validator without checking exact container type and cardinality first. Remaining field work must be bounded before source validation. |
| B03 bounded processing | MEDIUM | PARTIALLY_CLOSED | `intake.py:38–244` and `generator.py:60–92` enforce bounded primitives before normalization, encoding incrementally with LF reserved on record paths. Caps remain 100,000 visits, depth 32, 1,024 UTF-8 bytes per key/string, 1 MiB aggregate strings and input/output records, 128-byte numeric tokens, and the approved integer range. Pool/manifest use 64 MiB/64 KiB, lower-only overrides and duplicate detection. The config projection gap under B02 remains. The public encoder also explicitly accepts `None` or larger byte overrides, which must stay outside a bounded profile contract or be removed from that surface. External verifier hashes a caller primitive envelope at `serialization.py:109–116,455–470` after model validation. Defaultable fields absent from raw input can yield a raw KeyError; default omission should be explicitly rejected with a typed error or canonicalized from validated defaults. |
| B04 manifest | MEDIUM | CLOSED | Both focused runs match the already independently established 541-byte manifest digest; no reopening. |
| B05 helper bounds | LOW | CLOSED | Exact int helper validation and topology bounds are retained. Fixtures remain separate from the main 5–50-node draw law, which is corroborated by exact replay. |

### Source evidence and required corrections

- Validate every snapshot member with exact types and approved values before equality and use, and keep generation and manifests consuming that exact verified representation. The threat boundary is supported typed inputs and trusted integration handling. This is not a claim about containing arbitrary Python execution. Authorization reads a trusted application-selected root; a release checkpoint field remains metadata verified against the approved value rather than runtime Git attestation.
- In `serialize_scenario_record()`, enforce approved profile conformance before emitting bytes. Share the source/profile/digest sequence across external and typed inputs, and hash canonical validated primitives with all defaults. Reject malformed/missing fields using typed failures. Enforce config scalar and nested collection bounds before passing the projected tree into any recursive validator. The phase cannot treat these guards as closing global F10.
- The joint maximum fixture in `tests/research/test_phase_3b_intake_and_pool.py:587–629` constructs a directed 50-cycle plus 48 forward chords. It is an accepted boundary shape for the necessary cardinality/endpoint checks, but it is not a graph the approved generator can produce. The only cyclic family adds the reverse of one original edge, so every generated cyclic graph contains a reciprocal pair. The 50-cycle fixture contains none. Construct a forward graph with two distinct higher-index providers wherever available, plus a reverse of one existing edge, to test the 98-edge boundary with a topology allowed by the family rules. Exact fixed-seed indexed membership remains a separate claim.

## Independent verification and preserved replay

Two fresh WSL CPython 3.11.18 processes used the existing native venv with worktree source on PYTHONPATH and bytecode disabled. The focused script used the approved release, generated and serialized three records, verified them through indexed intake, generated the complete pool in memory, and resolved and hashed configuration through the foundation helpers. The respective subprocess order/hash-seed pairs were `0,1,999 / 0` and `999,0,1 / 99999`. Both exited 0. Wall times including command overhead were 11.82 s and 10.92 s. This is focused replay, not a fresh locked native acceptance environment.

| Index | Scenario ID | Canonical record SHA-256 including LF |
| --- | --- | --- |
| 0 | `8404857ccc2ced832f03315a3932c4889bd9af5c3aba6dd22a82d5387d75b437` | `fbc910b4bc0d352644cbeaee7d65a8852718880076a27b02f2e1cd2dfd458df5` |
| 1 | `b5fb8604ab009c93fd031cf481624d1c93ba9b14966893e6fb912e10859537d2` | `98a08e1e51db54322088ed9ccefdc1f6e5f316f8efb9895b9ab46fb5e8dfdf88` |
| 999 | `8ff11d6cc602f386c5c732bc14cfacf13afc04abc570d0c028042229f3048e91` | `5b2364fa5e6e348b33eaf57ba485c7c49a05d9c77b985e3064a1e468c9797fd1` |

Both runs matched the R1 independent reference for all three records, and for the complete pool of `1000` records and `9038665` JSONL bytes, SHA-256 `3ac1cd9ffc6459566d5a73cf9aadcfa1f243c24037e448147bc4eb8a6d5875dc`. Both manifested `541` bytes, SHA-256 `ac99262c5fe3a5e8c9a7b3bec838eaa3d8533fbf18a712dd1a6411c2880d5751`. No dataset was persisted. No new bypass program was constructed. Security findings above are supported by source review and checked-in regression coverage, not active exploitation.

The independently executed focused regression command was `timeout 120s <existing-native-venv>/bin/python -B -m pytest -p no:cacheprovider tests/research -q`, with absolute worktree production/research PYTHONPATH, offline/no-sync, and bytecode/cache writes disabled in the worktree. It exited 0 and printed `11 passed in 26.39s`. This exercised the checked-in B01 counterfeit/replacement, B02 pre-dump sentinel and malformed record cases, and B03 budget/Unicode/collision cases. These assertions do not cover the newly identified exact-member-type, typed serializer profile, and prevalidation config gaps.

## T01–T11 acceptance matrix

| Gate | Evidence | Acceptance note |
| --- | --- | --- |
| T01 | Pool tests parse all records, verify typed action digest and compare record IDs; independent pool replay matches. | Default replay verified. |
| T02 | Seed-word, rejection counts, upper bound, weighted/shuffle parity, invalid exact ints and pre-hash exhaustion. | No R2 regression found. |
| T03 | Explicit extrema and median comparison, forced stopped service with offered demand 750.0 and reserve count 3. | Previous assertion gap addressed. |
| T04 | Layered/hotspot draw counters and edges, empty cyclic fallback, fixture and size checks. | Default pool agrees; substitute a generator-law maximum topology fixture. |
| T05 | Forced start/stop/restart/update/delete choices across all three states and scale cases; selected-target bounds. | Forced scale coverage is based on sampled reserve cases, not proof that all reserve classes are exhaustively covered. |
| T06 | Exact stdlib reference bytes for 0/1/999, signed-zero and float spelling, tampered digests, fresh-process/order replay. | Normal path confirmed. Canonical default handling at external intake needs correction. |
| T07 | Exact pool and manifest, duplicate IDs, lower budgets. Changed integer snapshots are rejected by existing tests. | Equal-valued wrong-type fields are absent from snapshot negative cases. B01 remains open. |
| T08 | Static forbidden-import assertions and source inspection. | Full import-linter, package isolation and architectural runtime checks remain unverified in this audit. |
| T09 | Sentinel and typed/unchecked fixtures, malformed inputs and bounds, source-valid out-of-profile external rejection. | Add same requirements to typed serializer, exact snapshot metadata type regressions and bounded config projection. Joint max fixture currently proves only the necessary shape checks. |
| T10 | Pool action categories and diagnostic data without label-based quotas. | No scientific validation inferred. |
| T11 | Normal public-only records and no filesystem writer in scenarios code. | F01 record and membership/persistence evidence and F12 runtime isolation remain at later gates. |

## Full native verification and coverage

HIGH findings triggered the prescribed stop before private snapshot creation, offline provisioning, full static gates, packaging checks and the 300-second full pytest run. The 80% package thresholds for production and research remain **UNVERIFIED**. Applicable 90% module thresholds, every scenarios module and production `actions.py`, likewise remain **UNVERIFIED** for the R2 snapshot. Earlier measurements are historical. Historical task-1235 logs were not found by the workspace search, and there is no basis to infer test manipulation.

Preserve F09, global F10, OD-04/07/08/09/10 before 3C, OD-06 before 3D, and later F01/F12 gates. Keep Phase 4 blocked pending Phase 3E acceptance and provenance verification. Correct the identified release type, serialization and bounded config gaps and add narrow regressions before the one full native run. No broad redesign is indicated.
