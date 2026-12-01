# SAFE-TWIN Phase 3B-R3 independent acceptance audit

**Date** 2026-12-01. **Verdict** `PHASE_3B_FAIL`. Withhold acceptance and keep Phase 3C blocked. R3 closes the R2 release-snapshot exact-type defect and the typed/external serializer divergence. The acceptance gates below identify the remaining scoped work.

## Workspace and release integrity

HEAD is the accepted foundation `64460759b952a00ac271fddcec1f9de928ae38e6`. Only `docs/PROGRESS.md` has tracked changes. The untracked inventory contains the approved and prior specifications, prior audits and reports, release YAML, ten scenarios modules, and three research test files. The three additional paths relative to the 118-path R2 inventory are the R2 audit, R3 remediation report, and `tests/research/test_phase_3b_r3_regressions.py`. No unauthorized protected-path modification was found. The scoped Git diff for existing source, tests, config, dependency manifests, lock and CI exited 0 with no output.

The 121-path source SHA-256 is `fbec7f51ecd9f1eba90573894af440cc3329cca2e1af49548cd716eebb83c370`. It hashes LF-joined rows of lowercase per-file SHA-256, two spaces and Git path, sorted in PowerShell. It includes tracked and nonignored untracked files and excludes this report. The previous R2 fingerprint was `07403d4de13962880c3ba8d90580ddeeef39f1bc16b112d697b1239f3be754a8`. Before staging, C: had 82.10 GB free (PowerShell filesystem units), native ext4 had 951G available, and the uv cache was 146M. The private staging directory is `/home/ram/safetwin-audit/phase3b-r3.fv8yvtiX`.

| Binding | Observed |
| --- | --- |
| Approved profile raw SHA-256 | `89c11031a3bbc818312b43dc82dd55287a759d318b0ec31629780e3a48e0073c` |
| Public EffectiveConfig canonical SHA-256 | `24f8e8e5fe27fe28a32b3da9a070cf353ab65947c7ed65797951cd9b67c9b11a` |
| Lock raw SHA-256 | `463e5da0b1b95afa153597a838c415ce573cd164a0214966aeb9b21d070a1` |
| Lock Git object | Raw working bytes match accepted blob `9523b7f032e97198c4dbcc3d11a0de9452067b41`. |
| Release record raw SHA-256 | `caaa6e5413b87a165fcbd85a4eda488e5d84eb6b9d3dcfea19190498a679ca48`, matching R2 |
| Runtime, seed and count | CPython 3.11.18, public seed 42, 1000 candidates |

## B01–B05 closure matrix

Paths in this section are relative to `research/src/safe_twin_research/scenarios/`.

| Finding | Status | Evidence |
| --- | --- | --- |
| B01 exact snapshot integrity | CLOSED | `config.py:613–665` checks all nine string and two integer fields by exact type before comparing to approved values. `generator.py:201–211` and `serialization.py:572–600` consume the returned snapshot, and indexed intake at `serialization.py:493–502` routes through checked generation. The current tests replace snapshot members with equal-valued floats, subclasses and custom equality objects across single, pool and indexed boundaries. Trusted-root selection remains a caller requirement. |
| B02 shared serialization and config projection | PARTIALLY_CLOSED | `serialization.py:432–505` shares source validation, profile enforcement, validated-default encoding and digest checks across both entry points. Typed projection caps cardinalities before traversal, and neither path dumps the caller's models. `config.py:250–428` adds exact nested types and container/cardinality checks. It still forwards `req.status` after a type-only check and `rp.random_seed` after a type-only check into source validation. The assembled config tree has no primitive preflight before `EffectiveConfig.model_validate()`. This is a residual MEDIUM config completeness issue. Bounded collections and plain scalars materially limit the work, so it does not trigger the HIGH stop rule. |
| B03 bounded encoding and defaults | PARTIALLY_CLOSED | `generator.py:60–85` enforces exact positive cap no larger than 1 MiB and preflights before normalization. Shared source validation materializes defaults before the ID is hashed and maps validation failure to typed errors. The config-boundary residual above remains. Global F10 is separate. |
| B04 manifest | CLOSED | Current normal replay matches the authoritative 541-byte manifest. The historical typo remains resolved. |
| B05 helper bounds | CLOSED | Exact integer and topology bounds remain, with no observed regression in output or tests. |

**Minimum config correction.** Before `config.py:424`, validate the complete research-side primitive projection, including approved integer range, valid requirement statuses and UTF-8 byte bounds with typed failure handling. Preserve tuple semantics when handing data to the strict foundation model or reconstruct them deliberately after preflight. Add focused sentinel assertions for rejected status, seed bounds and multibyte note size, plus a positive approved-config digest assertion. The existing sentinel checks an oversized, wrong-container `enabled_tiers` fixture. It does not establish complete preflight of other fields.

## Public entry points and regression evidence

- `authorize_phase_3b_release()` verifies immutable release facts from descriptor-relative reads and the config projection. Reconstructed contexts lacking the private token fail. Issued contexts retain copied primitive facts and do not consume original nested objects. This is an integration guard within the trusted Python process.
- `generate_public()` and `generate_pool()` enforce snapshot authority; pool count is exactly 1000 and byte overrides can only lower hard maxima. Indexed intake validates the same authority and compares complete canonical record bytes. Unindexed intake provides necessary profile conformance, independently of exact indexed membership.
- `serialize_scenario_record()` projects fields explicitly before any recursive encoding. Both record paths check profile constraints including the environment format, resource bounds/order, features/states, selected-target action parameters, topology-dependent edge cap and the exact simulation triple. Source action digest and canonical scenario ID must match.
- `canonical_encode_json()` requires an exact integer cap in [1, 1 MiB]. Primitive preflight enforces depth 32, 100,000 visits, 1,024 UTF-8 bytes per key/string, aggregate strings 1 MiB, finite numbers, integer bounds and cycles. Input JSON additionally enforces 1 MiB and 128-byte numbers. Streaming encoding accounts for escape expansion and reserves the trailing LF. Pool and manifest have 64 MiB and 64 KiB hard caps, and duplicate failures return no partial pool.
- The seven R3 regressions passed independently: `7 passed in 1.19s`, exit 0 (1.769 s wall). They exercise exact snapshot types, source-valid out-of-profile typed serialization with a recomputed ID, malformed config prevalidation sentinel, bound argument rejection, canonical defaults and typed missing fields, joint max topology and exhaustive scale. The complete run below exercises the earlier checked-in adversarial cases. No new bypass program was written. Earlier task-1255/task-1298 logs were not found. The historical pre-fix claim remains unverified. No inference about test manipulation is warranted.

## T01–T11 acceptance evidence

| Gate | Assertions and conclusion |
| --- | --- |
| T01 | All 1,000 lines parse as source models and are checked for action and scenario identity. Complete reference digest matched. |
| T02 | Hash word, seed message, rejection and word counts, weighted/shuffle sequences, exact helper types, and exhaustion before hashing. |
| T03 | Numeric endpoints and forced stopped service with retained offered demand 750.0 and three reserves. |
| T04 | Layered/hotspot parity and draw counts, skip and cyclic fallback, exact size guards. The 50-node fixture has 97 forward edges and one reverse of an existing edge, valid for the cyclic family and not claimed as an indexed record. |
| T05 | All six typed actions and forced allowed parameters across three target states; exhaustive selected-target scale support for reserve counts 0–4 and exact integer output. |
| T06 | Exact canonical reference bytes for indices 0,1,999, fresh-process comparison at hash seeds 0 and 99999 with shuffled order, explicit signed zero, tamper and default tests. |
| T07 | 1,000 records, exact JSONL and manifest structure, lower-only limits, duplicate scenario/environment rejection and snapshot tamper across the three entry points. |
| T08 | AST boundary assertions, import-linter and production/research artifact isolation tests. |
| T09 | Snapshot integrity, same-class unchecked model and pre-dump checks, graph/ID/profile cases, Unicode, escaping and input limits. Config preflight residual remains. |
| T10 | Counts and category support are diagnostics only, independent of outcome labels. |
| T11 | Public-only in-memory artifacts. Hidden-state perturbation, persisted artifacts and membership-level provenance remain gated at 3D/3E. |

## Native verification

One sequential verification ran against the exact 121-path snapshot using a fresh native venv and copied offline cache. There were no dependency downloads or retries. Both packaging isolation tests ran in the full suite. Full command logs, the input manifest and `coverage.json` remain in the native workspace. The Linux post-run manifest check exited 0, and the mounted source fingerprint and accepted HEAD matched after the run.

| Command | Exit and wall time | Observed result |
| --- | --- | --- |
| `uv sync --locked --offline --python /home/ram/.local/bin/python3.11 --group dev` | 0 / 582 ms | `Resolved 41 packages in 20ms`, `Installed 40 packages in 42ms` |
| `.venv/bin/python --version` | 0 / 5 ms | `Python 3.11.18` |
| `uv pip list --python .venv/bin/python` | 0 / 67 ms | Logged installed versions, including pytest 9.2.0, coverage 7.18.0, Pydantic 2.14.4 and PyYAML 6.0.4 |
| `timeout 120s env PYTHONPATH=research/src uv run pytest -p no:cacheprovider tests/research/test_phase_3b_r3_regressions.py -q` | 0 / 1769 ms | `7 passed in 1.19s` |
| `uv lock --check` | 0 / 10 ms | `Resolved 41 packages in 0.92ms` |
| `uv run ruff format --check .` | 0 / 24 ms | `109 files already formatted` |
| `uv run ruff check .` | 0 / 28 ms | `All checks passed!` |
| `uv run mypy` | 0 / 2191 ms | `Success: no issues found in 43 source files` |
| `PYTHONPATH=research/src uv run lint-imports --no-cache` | 0 / 375 ms | `Analyzed 59 files, 233 dependencies.` `Contracts: 4 kept, 0 broken.` |
| `timeout 300s env PYTHONPATH=research/src uv run pytest -p no:cacheprovider --cov=safe_twin --cov=safe_twin_research --cov-branch --cov-report=term-missing --cov-report=json:<workspace>/coverage.json -v` | 0 / 98865 ms | `119 passed in 98.04s (0:01:38)`, zero failures or skips. Includes all 18 research tests and both packaging tests. |
| `PYTHONPATH=research/src uv run python -B -c <independent approved-input replay>` | 0 / 9545 ms | Configuration digest and preservation checks, approved pool and sample outputs below. |
| `sha256sum --strict -c <workspace>/source.sha256` | 0 / 5 ms | All 121 entries `OK`. |

### Preserved deterministic outputs

The suite independently compares exact expected sample bytes and fresh-process output across two hash seeds and different generation orders. The separate replay emits exactly the R1-established reference digests. It retained output bytes in memory only.

| Item | Observed |
| --- | --- |
| Index 0 | `8404857ccc2ced832f03315a3932c4889bd9af5c3aba6dd22a82d5387d75b437` |
| Index 1 | `b5fb8604ab009c93fd031cf481624d1c93ba9b14966893e6fb912e10859537d2` |
| Index 999 | `8ff11d6cc602f386c5c732bc14cfacf13afc04abc570d0c028042229f3048e91` |
| JSONL | 1000 candidates, 9038665 bytes, SHA-256 `3ac1cd9ffc6459566d5a73cf9aadcfa1f243c24037e448147bc4eb8a6d5875dc` |
| Manifest | 541 bytes, SHA-256 `ac99262c5fe3a5e8c9a7b3bec838eaa3d8533fbf18a712dd1a6411c2880d5751` |

The replay used the accepted YAML loaders, amendment resolver and public projection, then called `generate_pool(authorize_phase_3b_release(Path.cwd()))`. It printed empty applied IDs, `status:proposed_not_accepted` for A001, effective `0.2.2`, proposed `0.2.3-proposed`, Mode B `pending_prompt_2_mode_b`, approved digest, null benchmark hashes and false production eligibility. Production execution remains disabled.

## Measured coverage

| Scope | Statements | Statement coverage | Branches | Branch coverage | 80% branch gate |
| --- | ---: | ---: | ---: | ---: | --- |
| Production | 897/934 | 96.04% | 211/238 | 88.66% | Met |
| Research | 1254/1411 | 88.87% | 412/542 | 76.01% | **Missed** |
| Combined | 2151/2345 | 91.73% | 623/780 | 79.87% | Package thresholds apply separately |

Research needs at least 22 additional covered branch outcomes at the current denominator to meet 80%. Production `actions.py` met the 90% gate. The scenarios modules below with values under 90% missed their applicable targets. Zero-branch modules are marked N/A. Foundation and later modules are included for visibility without moving their assigned gates. The research configuration loader remains 4/6 and its entry/hardening backlog must be explicitly addressed at its assigned gate.

| Module | Covered branches | Coverage |
| --- | ---: | ---: |
| `research/configuration/amendment_resolver.py` | 41/42 | 97.62% |
| `research/configuration/loader.py` | 4/6 | 66.67% |
| `research/configuration/schemas.py` | 11/12 | 91.67% |
| `research/contracts/oracle_scenario.py` | 3/4 | 75.00% |
| `research/scenarios/__init__.py` | 0/0 | N/A |
| `research/scenarios/actions.py` | 12/12 | 100.00% |
| `research/scenarios/config.py` | 96/140 | 68.57% |
| `research/scenarios/errors.py` | 0/0 | N/A |
| `research/scenarios/generator.py` | 7/8 | 87.50% |
| `research/scenarios/intake.py` | 60/80 | 75.00% |
| `research/scenarios/observable.py` | 4/4 | 100.00% |
| `research/scenarios/rng.py` | 31/40 | 77.50% |
| `research/scenarios/serialization.py` | 117/166 | 70.48% |
| `research/scenarios/topology.py` | 26/28 | 92.86% |
| `production/contracts/_common.py` | 22/24 | 91.67% |
| `production/contracts/actions.py` | 6/6 | 100.00% |
| `production/contracts/configuration.py` | 22/24 | 91.67% |
| `production/contracts/decisions.py` | 7/8 | 87.50% |
| `production/contracts/environment.py` | 15/16 | 93.75% |
| `production/contracts/requests.py` | 4/4 | 100.00% |
| `production/contracts/scenarios.py` | 18/18 | 100.00% |
| `production/contracts/simulation.py` | 14/16 | 87.50% |
| `production/contracts/traces.py` | 12/14 | 85.71% |
| `production/contracts/uncertainty.py` | 18/22 | 81.82% |
| `production/core/configuration/loader.py` | 53/64 | 82.81% |
| `production/core/configuration/serialization.py` | 7/8 | 87.50% |
| `production/core/configuration/validation.py` | 13/14 | 92.86% |

### Missing scenarios branch arcs

Paths are under `research/src/safe_twin_research/scenarios/`. Additional counts are arithmetic minima under the measured denominators. Some defensive arcs may be semantically unreachable given preceding validation. Document reachability before any coverage policy change.

| Module below target | Additional outcomes for 90% | Exact missing arcs |
| --- | ---: | --- |
| `config.py` | 30 | 122→123, 145→146, 165→166, 178→179, 180→181, 183→184, 190→191, 200→201, 229→230, 233→234, 233→236, 245→246, 252→253, 265→272, 285→286, 288→295, 297→298, 302→303, 309→310, 312→321, 323→333, 341→342, 344→345, 349→350, 355→356, 357→364, 369→370, 373→374, 376→377, 449→450, 451→452, 453→454, 490→491, 496→497, 500→501, 506→507, 517→518, 521→522, 523→524, 542→543, 548→557, 580→581, 585→589, 656→657 |
| `generator.py` | 1 | 119→120 |
| `intake.py` | 12 | 50→51, 60→61, 65→66, 78→79, 80→81, 114→115, 119→120, 140→141, 142→143, 151→152, 155→156, 168→169, 172→173, 182→194, 184→185, 201→202, 210→211, 212→213, 223→224, 225→226 |
| `rng.py` | 5 | 58→59, 102→103, 108→109, 111→112, 118→119, 120→121, 122→123, 128→129, 144→145 |
| `serialization.py` | 33 | 146→147, 149→150, 153→154, 158→159, 162→163, 167→168, 171→174, 172→173, 174→175, 174→177, 175→176, 175→179, 177→178, 177→179, 180→184, 181→182, 189→190, 209→210, 211→214, 221→224, 247→248, 258→259, 269→273, 276→279, 280→281, 282→283, 302→303, 306→307, 310→311, 316→317, 320→321, 324→325, 327→328, 330→331, 333→338, 348→349, 356→357, 359→360, 374→375, 376→377, 379→380, 381→382, 390→391, 393→394, 400→401, 406→411, 420→429, 500→501, 589→590 |

Use narrow parameterized regression groups and assert outcomes and diagnostic errors rather than executing branches just to improve the metric.

- **config.py:** Exercise exact release/profile shapes, wrong approved scalar values, and source-valid config changes whose digest must fail. Add bounded projection cases for each scalar/container family with the recursive-validation sentinel. Use a private temporary directory for existing root/traversal, symlink, non-regular, oversized, and typed I/O failure handling. Verify an approved context remains stable after originating-input replacement. Address the remaining config projection checks in the same scope.
- **intake.py:** Exercise UTF-8 multibyte and aggregate thresholds, escaped quote/backslash depth scanning, float token size/finiteness, exact containers, list cycles, depth on primitives and oversized raw bytes. Assert the typed reason and the corresponding maximum accepted boundary.
- **serialization.py:** Use source-valid candidates with independently computed IDs to test each profile field family on input and output, and focused unchecked typed fixtures for each action's actual fields and bounded collections. Check wrong index, canonical defaults and the defensive pool limits. Test bounds separately from digest tampering.
- **rng.py:** Add invalid domain and sequence fixtures, empty sequences, mismatched/nonpositive or overflowing weights, and no-word-consumption on invalid arguments.
- **generator.py:** Exercise invalid public indices with a valid context. The measured missing arc at line 119 is a private defensive duplicate if the wrapper rejects all such inputs first. Confirm reachability and test the private guard deliberately if retained, keeping the public behavior test.
- **topology.py:** Exercise unknown fixture/family and the type/size boundaries without allocation. This module already meets the target.

## Project-Lead recommendation

Withhold acceptance until the scoped config preflight gap and required package/module coverage are addressed. The observed failures call for targeted tests and a small boundary correction, with no generator redesign. Preserve the coherent v0.3 stream law and reference bytes. F09 remains open for a clean runner, since both local packaging tests used an existing cache. Global F10 remains open. OD-04/07/08/09/10 are due before 3C, OD-06 before 3D, and F01/F12 at their approved later gates. Phase 4 remains blocked pending Phase 3E acceptance and provenance verification. No Oracle, labels, targeted/held-out datasets, publication, benchmark freeze or production execution was introduced or authorized by this audit.
