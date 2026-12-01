# SAFE-TWIN Phase 3B-R4 independent final acceptance audit

**Date** 2026-12-01. **Verdict** `PHASE_3B_PASS`. Recommend immediate Project-Lead acceptance of Phase 3B at the reviewed snapshot. No further Phase 3B remediation cycle is indicated. Phase 3C requires its own scientific decisions and explicit authorization. This audit grants neither.

## Workspace, release and preservation

HEAD is `64460759b952a00ac271fddcec1f9de928ae38e6`. The only tracked change is `docs/PROGRESS.md`. The tracked protected-path diff against HEAD exited 0 and produced no output. Direct byte comparison against the independent R3 native snapshot found exactly one changed implementation file, `research/src/safe_twin_research/scenarios/config.py`, and the four added R4 research test files. Earlier test files and other source files match R3 byte for byte. The scoped implementation change is within the configuration-preflight authorization.

The R3 121 paths plus its audit report and four new R4 test files yield the historical R4 126. The current R4 remediation report adds the 127th path, and `docs/PROGRESS.md` changed after the historical snapshot. Current 127-path fingerprint, excluding this audit report, is `3722916decd4470ada41d4ab621bfe78f17213de36b9e7f894b44e384b5397e6`. The prior R3 fingerprint is `fbec7f51ecd9f1eba90573894af440cc3329cca2e1af49548cd716eebb83c370`. The current digest hashes LF-joined rows of lowercase per-file SHA-256, two spaces and Git path, sorted in PowerShell. The mounted source and copied snapshot were verified before and after testing. The R3 and historical R4 directories were inspected read-only.

| Release binding | Independently observed |
| --- | --- |
| Approved profile raw SHA-256 | `89c11031a3bbc818312b43dc82dd55287a759d318b0ec31629780e3a48e0073c` |
| Canonical public EffectiveConfig SHA-256 | `24f8e8e5fe27fe28a32b3da9a070cf353ab65947c7ed65797951cd9b67c9b11a` |
| Lock raw SHA-256 | `463e5da0b1b95afa153597a838c415ce573cd164a0214966aeb9b21d070a1` |
| Lock Git object | Working raw object equals HEAD blob `9523b7f032e97198c4dbcc3d11a0de9452067b41`. |
| Release YAML raw SHA-256 | `caaa6e5413b87a165fcbd85a4eda488e5d84eb6b9d3dcfea19190498a679ca48` |
| Runtime, seed and candidate count | CPython 3.11.18, 42, exactly 1000 |

The independent replay loaded the canonical config and A001, used the existing fail-closed resolver, projected the effective public config, and observed the approved digest. It confirmed effective `0.2.2`, proposed `0.2.3-proposed`, A001 `proposed_not_accepted` with no applied amendments, Mode B `pending_prompt_2_mode_b`, null benchmark hashes and false production eligibility. Production execution remains disabled.

## B01–B05 closure

| Finding | Status | Evidence |
| --- | --- | --- |
| B01 release integrity | CLOSED | Source unchanged on the authorization/snapshot path, except that config validation now preflights input. Exact-type regressions across single, pool and indexed entry points passed, and the approved snapshot replay matched. |
| B02 projection and shared validation | CLOSED | R4 completes the config-side preflight. Typed and external scenario entry points retain the shared source/profile/digest path and canonical defaults. Focused sentinel and full regression results passed. |
| B03 bounded processing | CLOSED | UTF-8 byte limits and primitive config preflight now precede recursive source validation. Existing record/pool bounds and typed failures passed. Scope is the research boundary. |
| B04 manifest | CLOSED | Exact expected output and complete digest reproduced. The resolved historical typo was not reopened. |
| B05 exact integer and topology helpers | CLOSED | Implementation unchanged. Added tests cover invalid domains, sequence and weight bounds, invalid family/fixture, and failure without consuming RNG words. |

### Configuration preflight

`research/src/safe_twin_research/scenarios/config.py:82–87,255–449` uses the same three statuses as `UnresolvedRequirementNotice` and seed range `0..2**31-1` as `ReproducibilityConfig` in the foundation contract. The public release still requires seed 42. The broader counter-stream integer range is a separate helper contract. The validation introduces no different sampling distribution or scientific restriction.

Exact nested models and tuple cardinalities are checked before traversing collections. Scalar checks cover exact strings, booleans and numbers, finite float budgets, bounded seed, allowed requirement status and UTF-8 lengths. The UTF-8 helper rejects surrogate encoding errors as `ReleaseBindingError`. The complete projected dict/list tree goes through `preflight_primitive_record()` before recursive `EffectiveConfig.model_validate()`. The three strict tuple shapes are deliberately reconstructed afterward. Foundation semantic validation still enforces narrower domains and relations, including range and digest consistency. No caller model is recursively dumped by this projection.

The independent run selected the three checked-in R4 sentinel cases. A malformed requirement status, negative seed and a 600-character note occupying 1,200 UTF-8 bytes all raised `ReleaseBindingError` before the sentinel permitted recursive validation. The full suite separately exercises a lone surrogate, invalid nested types/cardinalities, bad hashes, and a positive approved-config digest. The guards are scoped to Phase 3B. Global F10 remains open.

## Historical run and coverage integrity

The historical directory `/home/ram/safetwin-audit/phase3b-r4.PQa9cRE7` verified all 126 manifest entries. Direct comparison to the current tree matched all entries except the progress document. Both historical coverage artifacts are present. `coverage.json` identifies coverage.py 7.18.0, branch mode and a timestamp of 11:46:36 on 2026-12-01, later than the separate research artifact. Its source inventory and reported branch figures are consistent with the final protected implementation. The historical directory contained no standalone command logs. The historical test count, exit history and chronology of failed attempts could not be established from raw logs. No inference about misconduct is warranted.

The denominator reduction is localized. Comparing executed and missing arcs by enclosing function in historical coverage JSON, the R3 inline config projection carried 50 branch outcomes. R4 carries 40 in the projection and 8 in the new shared UTF-8 helper, net minus two. Other config functions retain their denominators, so config moves 140→138 and research 542→540. The source diff consolidates repeated string guards and adds status, seed, Unicode and tree preflight checks. Config has zero excluded lines in both runs. The only three excluded lines across the measured packages are the same pre-existing `rng.py:140` and `serialization.py:416–417` fallback lines. The coverage configuration, thresholds and prior test bytes are unchanged.

The four new test files assert typed rejections, branch-specific reasons or meaningful accepted outputs. They cover release file containment, primitive limits, invalid helper inputs, projected action/model fields and out-of-profile records with consistent digests. No skip or xfail markers were added. The independent full run reported zero skips. R4 reaches newly covered paths by exercising behavior, with no evidence of weakening checks to raise coverage.

## T01–T11 acceptance matrix

| Gate | Independent evidence |
| --- | --- |
| T01 | Full 1,000-record validation and digest tests passed. |
| T02 | Seed/word, rejection, exact integer and exhaustion vectors passed. R4 invalid inputs preserve counter state. |
| T03 | Numeric extrema and stopped-service demand and reserves passed. |
| T04 | Graph skip, draw consumption, hotspot and cyclic fixtures, bounds and 50-node/98-edge family geometry passed. |
| T05 | All six action forms and exhaustive selected-target scale cases passed. |
| T06 | Canonical reference samples, signed zero, defaults, digests and fresh-process hash-seed/order replay passed. |
| T07 | Exact count, independent manifest and pool checks, collision and atomic cap tests passed. |
| T08 | All four import contracts and both cached offline packaging tests passed. Runtime Oracle isolation remains a later gate. |
| T09 | Snapshot, typed/source profile, malformed primitive, bounded projection and sentinel checks passed. |
| T10 | Development diagnostics only. No label, prevalence or empirical validity claim. |
| T11 | Public-only in-memory outputs are in scope. Full generator, artifact and membership provenance remains due at 3D/3E. |

## Fresh independent native WSL verification

The private native workspace is `/home/ram/safetwin-audit/phase3b-r4-independent.9EyQ4eKh`, on the Linux ext4 volume. Before staging the Windows C: drive reported 81.94 GB free in PowerShell filesystem units and Linux reported 950G available. No active pytest process was found before staging. A fresh native venv was built from the approved lock and a copied existing offline cache. The mounted venv was excluded. UV_OFFLINE=1 applied to the suite and its packaging subprocesses. Full logs, the source manifest and coverage JSON are retained in the private workspace. The full suite ran once; the only separate pytest call selected the three required config sentinel probes. Both packaging checks ran within the full suite.

| Command | Exit / wall time | Observed result |
| --- | --- | --- |
| `uv sync --locked --offline --python /home/ram/.local/bin/python3.11 --group dev` | 0 / 365 ms | `Resolved 41 packages in 10ms`, `Installed 40 packages in 41ms` |
| `.venv/bin/python --version` | 0 / 5 ms | `Python 3.11.18` |
| `uv pip list --python .venv/bin/python` | 0 / 60 ms | Dependency identity logged, including pytest 9.2.0, coverage 7.18.0, Pydantic 2.14.4 and PyYAML 6.0.4 |
| `PYTHONPATH=research/src uv run pytest -p no:cacheprovider tests/research/test_phase_3b_r4_config.py -q -k preflight_rejects` | 0 / 1313 ms | `3 passed, 3 deselected in 0.79s` |
| `uv lock --check` | 0 / 12 ms | `Resolved 41 packages in 1ms` |
| `uv run ruff format --check .` | 0 / 31 ms | `115 files already formatted` |
| `uv run ruff check .` | 0 / 27 ms | `All checks passed!` |
| `uv run mypy` | 0 / 2278 ms | `Success: no issues found in 43 source files` |
| `PYTHONPATH=research/src uv run lint-imports --no-cache` | 0 / 394 ms | `Analyzed 59 files, 234 dependencies.` `Contracts: 4 kept, 0 broken.` |
| `timeout 300s env PYTHONPATH=research/src uv run pytest -p no:cacheprovider --cov=safe_twin --cov=safe_twin_research --cov-branch --cov-report=term-missing --cov-report=json:<workspace>/coverage.json -v` | 0 / 94444 ms | `132 passed in 93.69s (0:01:33)`, zero failed and zero skipped. Both packaging tests passed. |
| `PYTHONPATH=research/src uv run python -B -c <approved-input replay>` | 0 / 9209 ms | Printed checked release fields, scientific configuration status and the reference outputs below. |
| `sha256sum --strict -c <workspace>/source.sha256` | 0 / 7 ms | All 127 entries `OK`. |

Historical Ruff reported 114 formatted files. The fresh whole-tree check reported 115. Both exited 0; the reviewed source/test bytes match the prior historical manifest. The historical raw command logs needed to attribute the count difference were unavailable. An auxiliary Windows wildcard source search initially returned error 123. The subsequent `rg -g` search and direct byte comparison established the relevant inventory and test status.

## Exact independent coverage

| Scope | Statements | Statement coverage | Covered branches | Branch coverage | 80% gate |
| --- | ---: | ---: | ---: | ---: | --- |
| Production | 897/934 | 96.04% | 211/238 | 88.66% | Met |
| Research | 1395/1438 | 97.01% | 511/540 | 94.63% | Met |
| Combined | 2292/2372 | 96.63% | 722/778 | 92.80% | Per-package gates apply |

| Module | Covered branches | Branch coverage | 90% gate |
| --- | ---: | ---: | --- |
| `scenarios/__init__.py` | 0/0 | N/A | N/A |
| `scenarios/actions.py` | 12/12 | 100.00% | Met |
| `scenarios/config.py` | 125/138 | 90.58% | Met |
| `scenarios/errors.py` | 0/0 | N/A | N/A |
| `scenarios/generator.py` | 8/8 | 100.00% | Met |
| `scenarios/intake.py` | 76/80 | 95.00% | Met |
| `scenarios/observable.py` | 4/4 | 100.00% | Met |
| `scenarios/rng.py` | 40/40 | 100.00% | Met |
| `scenarios/serialization.py` | 159/166 | 95.78% | Met |
| `scenarios/topology.py` | 28/28 | 100.00% | Met |
| `production contracts/actions.py` | 6/6 | 100.00% | Met |

All mandatory thresholds for this gate are met. Coverage obligations already assigned to other milestones retain their original timing.

## Deterministic references

The existing independent test compares canonical reference bytes for the three samples and runs fresh processes with different PYTHONHASHSEED values and index order. It passed. The single approved pool replay additionally checked the full dataset and manifest digests against the established reference. Artifacts remained in memory.

| Output | Observed |
| --- | --- |
| Index 0 | `8404857ccc2ced832f03315a3932c4889bd9af5c3aba6dd22a82d5387d75b437` |
| Index 1 | `b5fb8604ab009c93fd031cf481624d1c93ba9b14966893e6fb912e10859537d2` |
| Index 999 | `8ff11d6cc602f386c5c732bc14cfacf13afc04abc570d0c028042229f3048e91` |
| Dataset | 1000 candidates, 9038665 bytes, SHA-256 `3ac1cd9ffc6459566d5a73cf9aadcfa1f243c24037e448147bc4eb8a6d5875dc` |
| Manifest | 541 bytes, SHA-256 `ac99262c5fe3a5e8c9a7b3bec838eaa3d8533fbf18a712dd1a6411c2880d5751` |

## Project-Lead recommendation and deferred obligations

Accept Phase 3B against this fingerprint. The residual B02/B03 work is closed and the required gates passed independently. Retain F09 clean-runner build proof, global F10, OD-04/07/08/09/10 before Phase 3C, OD-06 before Phase 3D, F01 provenance and F12 isolation at their approved later gates. Phase 4 requires independent Phase 3E acceptance and F01 verification. Preserve the scientific configuration and disabled production execution. No implementation, tests, configuration, approval records, lockfile or CI was modified by this audit.
