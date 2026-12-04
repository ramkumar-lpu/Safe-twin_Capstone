# Independent M1-R1 closure decision after authorized resume

**PHASE_3C_M1_R1_REQUIRES_CORRECTION**

The corrected bindings pass. Four of eight findings close. The 63 selected regressions and four additional internal tests all passed on the frozen native copy. Independent probes still found that the deferred reader accepts a copied admission receipt with changed auxiliary content, and the paired fixture reader accepts an input model whose content conflicts with its recorded digest. Several structural output contradictions remain admissible. The streaming reservation rejects early and reproduces every requested four-number tuple, but understates maximum nesting depth by one. These findings concern M1 contracts; no scientific specification revision or M2 implementation is needed.

## Binding correction, inventory and protected state

The Project Lead superseded only the two incomplete expected strings. Before updating this file I verified its original raw SHA-256 as `425a41437a372d38c9dccde2a91af55000e70b0398b7ae9de537ee6e065ff898`. The original report, including its historical stop, is retained below. The R1 correction report and its line 90 remain intact.

| Binding | Independent result |
|---|---|
| Accepted HEAD | 10d99f6d47a902a766d9fb8fe1850be8c602f9a8 |
| 129-path baseline | bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3 |
| Corrected 136-path candidate | 56e2b0cd267ad195a451bf5ba8e4ab289ee9ec080169d0f71faeaaf2a95774c0 |
| Full 137-path candidate and raw manifest | 17d74e3f6abddbe469a645896a0ba023e62e89fdfde01c537ec7b59efacc9a53 |
| Corrected preparation-document SHA-256 | 451c29ba2bdde77b964b60576e3915576d813297aae9c0257290bf3f5e535d95 |
| Internal verification report | 569169b656e382d53cf6831ae9872feb75c2b80fdef8ee5a100d30530f1f6c39 |
| Additional internal test | 0d2f42b5daf58b7037ef38e37e86115ae37c83f9ac8fa22a3bf5b348d65b60e4 |

Raw-file checks used the accepted lowercase path sort, LF-joined SHA-256/path rows and no terminal LF. The baseline substituted HEAD blobs only for PROGRESS and oracle_scenario.py. Candidate verification used actual bytes. The 137-path manifest matched byte for byte; dropping the implementation authorization gives the corrected 136. All manifest rows verified before and after testing the copy, and again in the original. Current and final complete Git inventory matched the 58-entry listing at the end of the retained preflight, including this existing untracked report: two tracked modifications and 56 untracked files. Protected Git diff exit 0, empty output. Neither supplemental document nor internal test enters the frozen candidate. No provisional M2 source or test entered the original M1 tree. Provisional M2 results were outside this decision.

## Native execution and evidence ownership

Private ext4 workspace: `/home/ram/safetwin-audit/r1-closure.6vNTZGXW`. The isolated source copy used pinned CPython 3.11.18 and the offline cache. Outputs below came from independent execution.

| Check | Observed output | Exit |
|---|---|---:|
| uv sync --offline --frozen --all-packages --python 3.11.18 | Fresh virtual environment; installed 40 packages in 104ms | 0 |
| uv lock --check --offline | Resolved 41 packages in 8ms | 0 |
| ruff check . | All checks passed! | 0 |
| ruff format --check . | 172 files already formatted | 0 |
| mypy, project strict configuration | Success: no issues found in 49 source files | 0 |
| lint-imports --no-cache | Analyzed 65 files, 287 dependencies. Contracts: 4 kept, 0 broken. | 0 |
| Selected pytest with branch coverage of both packages | **63 passed in 11.61s** | 0 |
| Separate pytest of the four hash-verified Antigravity tests, coverage appended | **4 passed in 3.74s** | 0 |
| Auditor-authored probe.py in the native workspace | All observation assertions held, including the counterexamples below | 0 |

The first selection comprised the 13 submitted M1 tests, schema isolation (21), boundaries (4), core contracts (19), packaging isolation (2), R4 intake (2) and R4 serialization (2). Packaging was executed in the first selection. The additional internal file was copied only into the isolated copy after that run. The two invocations reproduce 67 passing submitted cases, separately attributable. Auditor probes used independent standard JSON/SHA-256 projections, original M1 witness definitions and a Python profiler. Their assertions are separate evidence and excluded from the reported 63/67 coverage. The probe script and its stdout remain in the workspace root beside selected.json and combined.json.

## Eight-finding closure matrix

Locations below are in research/src/safe_twin_research. Each partial disposition requires the bounded correction described in its row.

| Finding | Disposition | Source and independent evidence |
|---|---|---|
| M1-01 · refusal and deferred intake | **PARTIAL · high** | oracle/intake.py:222, :241, :417. Candidate 48 reached public refusal with valid data and with start_delay_s=0. The later constructor rejected the invalid delay and a wrong realization. Both permitted and refused DELETE predicates occurred in individual public examples. Bad metadata, expected candidate index, malformed JSON and oversized input failed at ingress. Preliminary admission accepts no restricted provider. Changing only the deferred bytes was detected. **Residual:** a copied receipt carrying changed auxiliary bytes plus their new matching digest and a changed expected candidate index was accepted by the later reader. A digest stored on the same replaceable receipt cannot establish its stage-1 origin. Bind the later reader to independently retained admission state, or repeat relevant public/auxiliary binding checks from trusted stage-1 inputs. Require typed rejection of substituted receipts, while retaining refusal before semantic construction. |
| M1-02 · integer and prefix boundaries | **CLOSED** | oracle/fixtures.py:122, :696–741, :780–833. Research-only fixture parsing admitted randbelow(2^64), Bernoulli denominator 2^64, a single weight 2^64 and a legal sum of 2^64. Maximum-plus-one, bool, negative and zero where forbidden were rejected. Tested all seven valid domain prefixes, bad steps and malformed edge endpoints. Native internal tests also exercised domain-specific sub_id constraints. Public parser continued to reject 2^64. UTF-8, duplicate-key, oversize token, excessive depth and byte limits remained enforced. |
| M1-03 · fixture digest and paired boundary | **PARTIAL · high** | oracle/fixtures.py:1022–1056, :1240–1283. All six families were admitted from independently stamped bytes. Fresh digests matched; stale input/output and wrong input_record_id failed. **Residual:** after validating a one-item choose input, the paired reader accepted a copied model changing the item count to two, with the original input ID. A correctly hashed result with value 1 was accepted despite being outside the original input's range. An unchecked model produced the same contradiction. A valid outer budget digest also admitted a nested equilibrium input with an incorrect self-digest. Revalidate input structure and recompute its content ID at the paired boundary (including nested versioned fixture identities), or consume an independently verified immutable admission handle. Test copied and unchecked input models. |
| M1-04 · result invariants | **PARTIAL · high** | oracle/fixtures.py:257, :336, :400, :601, :744, :836, :899, :1283 onward. Primitive OK with a failure reason, nonbinary masks, OK with negative failure index, out-of-range replay values and wrong equilibrium vector lengths now reject. Six independent, correctly hashed paired cases still passed: (1) choose(1) reported zero consumed words; (2) a zero-exposure action carried a completed intervention with trace opt-in false; (3) one charged budget row had null last_charged_row; (4) direct-certificate input with e_lo=e_hi=1 paired with ZERO_BASELINE_EXPOSURE and a null certificate; (5) a service-only RUNNING marker carried slot_count=1; (6) a budget upper-sweep witness used iteration zero. Invalid event class, resource, state, step, slot count above 1000 and out-of-order event groups did reject. Enforce operation-specific structural cursor consumption, action opt-in/evidence and marker rules, positive-row witness presence and role/iteration compatibility, and input-conditioned direct-certificate availability. No solver, replay or numerical truth computation is required for these checks. |
| M1-05 · nested legacy validation | **CLOSED** | contracts/oracle_scenario.py:50, :87. Valid legacy input survived. Duplicate direct IDs, copied duplicate IDs, unchecked invalid nested consequence fields and validly spelled nonmember IDs all failed. |
| M1-06 · primitive enums/actions | **CLOSED** | oracle/fixtures.py:105, :475, :521. All six indexed action types round-tripped from JSON primitives through the fixture contract with equality to the original action. Primitive low criticality was accepted; invalid uppercase spelling, integer and bool failed. The decoder uses typed nested action validation. |
| M1-07 · runtime error and normal result consistency | **CLOSED** | oracle/errors.py:57, :81; oracle/contracts.py:587 onward, :670 onward. Invalid code/stage, invalid scenario ID and negative realization failed. A consequence arithmetic failure retained both worlds and explicit null evidence; changing its reason to UNIT_BOUND_SCC failed. A valid certified structural class partition passed and moving the ID into a conflicting partition failed. Full numerical cross-validation remains M5. |
| M1-08 · streaming reservation | **PARTIAL · medium** | oracle/fixtures.py:1059–1146, :1163–1236. The independent serialized trees matched every requested tuple and aggregate string-byte total. A profiler saw early rejection before all output steps were visited. **Residual:** root depth is zero, step_outputs is depth 1 and its record is depth 2. Scalar fields therefore reach depth 3, and mask bits reach depth 5. Implementation reported 2 and 4. Both accumulator checks use base_depth=1 and the returned maximum uses 1+sd. Include the record's array-item depth in both the guard and reported metric. Present fixed shapes remain well below depth 32, but the requested exact measurement is incorrect. |

## Independent reservation comparison

Tuple order is input visits, input canonical bytes, reserved output visits, reserved output canonical bytes. For every row the independent script constructed both complete versioned output-envelope alternatives from the input definitions, reserved all operations, and counted JSON keys, containers, scalars, UTF-8 strings and exact canonical bytes. The source caps integer token widths at input; output maxima are bounded by the approved op-specific integer, bool and mask domains. No replay word was drawn.

| Input script | Independent reference = candidate tuple | Depth reported / reference |
|---|---|---|
| 4,097 choose(1) | (28704, 229798, 45086, 384350) | 2 / 3 |
| 4,095 choose(1) | (28690, 229686, 45064, 384162) | 2 / 3 |
| 2 degraded_mask_trial(2) + 4,093 choose(1) | (28690, 229704, 45080, 384272) | 4 / 5 |
| Original five-op mixed witness | (64, 679, 82, 872) | 4 / 5 |

The retained original probe explicitly called compare on two masks plus 4,093 singleton choices. Its five operations were choose(1), a two-slot mask, randbelow(2^64−1), Bernoulli(1,2) and weighted([1,2]). The distinct pure-singleton script has 18 fewer input bytes, 16 fewer output visits and 110 fewer reserved output bytes than the literal two-mask fixture. The 5,000 × 16-weight script failed input bounds. For 5,000 five-slot masks the independent call profiler observed **4,545** measured steps before rejection. Source inspection confirms the loop accumulates two envelope totals without constructing all output models.

## Pure coverage and acceptance obligations

Each cell shows covered/total and percentage. Selected and combined JSON were emitted separately. The four internal tests improved research coverage by 38 branch destinations; the reproduced combined counts agree with the supplied internal report.

| Scope | Selected statement | Selected branch | Combined statement | Combined branch |
|---|---:|---:|---:|---:|
| src/safe_twin/ | 831/934 (88.97%) | 180/238 (75.63%) | 831/934 (88.97%) | 180/238 (75.63%) |
| research/src/safe_twin_research/ | 2286/2844 (80.38%) | 702/1158 (60.62%) | 2332/2844 (82.00%) | 740/1158 (63.90%) |
| /contracts/oracle_scenario.py | 62/62 (100.00%) | 11/12 (91.67%) | 62/62 (100.00%) | 11/12 (91.67%) |
| /oracle/__init__.py | 7/7 (100.00%) | 0/0 (N/A) | 7/7 (100.00%) | 0/0 (N/A) |
| /oracle/contracts.py | 381/413 (92.25%) | 113/146 (77.40%) | 381/413 (92.25%) | 113/146 (77.40%) |
| /oracle/errors.py | 38/42 (90.48%) | 14/18 (77.78%) | 38/42 (90.48%) | 14/18 (77.78%) |
| /oracle/fixtures.py | 502/678 (74.04%) | 143/330 (43.33%) | 539/678 (79.50%) | 174/330 (52.73%) |
| /oracle/intake.py | 152/191 (79.58%) | 59/90 (65.56%) | 161/191 (84.29%) | 66/90 (73.33%) |
| /oracle/serialization.py | 51/54 (94.44%) | 23/26 (88.46%) | 51/54 (94.44%) | 23/26 (88.46%) |

The original independent M1 run covered 591/888 research branches, 62/98 fixture branches and 52/76 intake branches. Against that baseline, R1 selected coverage is 702/1158 research, 143/330 fixtures (187 missing), and 59/90 intake. Combined, fixtures still miss 156 branches and intake misses 24. The four new submitted regressions exercise the original failure examples, including conditional refusal, uint64 admission, digest checks and streaming rejection. Their fixture checks do not cover copied paired inputs, stale nested fixture IDs, all input-conditioned result invariants, or independently reconstructed maximum depth. The four internal tests extend evidence but did not catch these demonstrated failures.

Current M1 corrections are the four partial findings and regressions that distinguish invalid and valid behavior at those boundaries. The ≥80% pure branch threshold separately per package and ≥90% per applicable Oracle/research contract module remain final M6 gates. Lower selected-suite percentages alone did not determine this verdict. Full numerical certification, latent reconstruction and later-stage scientific integration remain at their assigned milestones. The corrected fingerprints protect effective 0.2.2, proposed 0.2.3-proposed, unapplied A001, empty active amendments, pending Mode B, null benchmark hashes and disabled production eligibility/execution. OD-06, F09, global F10, F01 and F12 remain in force.

No candidate source, tests, scientific records, dependencies or progress files were changed. The audit used individual indexed public fixtures and sterile structural data only. No dataset generation, Oracle evaluation, action simulation, restricted replay, real root, M2 integration or M3 development occurred.

---

## Retained original preflight evidence

The following is the earlier audit record in its original bytes. Its verdict applied at preflight and was superseded by the authorized resumed decision above. Its final status listing also matches the complete Git inventory after this update.

# Independent Phase 3C-M1 R1 closure audit

**PHASE_3C_M1_R1_AUDIT_BLOCKED** · Integrity preflight

Two supplied SHA-256 bindings are incomplete. The full frozen candidate passes byte verification. The original and supplemental audit require the separate 136-path fingerprint to match exactly, and the supplemental request binds the preparation document separately. The observed values cannot be substituted for the requested bindings without confirmation.

| Artifact | Supplied | Independently observed |
|---|---|---|
| 136-path M1 code/test candidate | `56e2b0cd267ad195a451bf5ba8e4ab289ee9ec080169d0f71faeaaf2a95774c` (63 hex digits) | `56e2b0cd267ad195a451bf5ba8e4ab289ee9ec080169d0f71faeaaf2a95774c0` |
| M2 implementation preparation document, outside the M1 manifest | `451c29ba2bdde77b964b60576d813297aae9c0257290bf3f5e535d95` (56 hex digits) | `451c29ba2bdde77b964b60576e3915576d813297aae9c0257290bf3f5e535d95` |

The first supplied value omits the final zero. The second omits the interior sequence `e3915576`. These discrepancies concern the expected references. The evidence does not establish that candidate files changed.

## Independently verified preflight

- HEAD matched `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`. The accepted 129-path fingerprint was `bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3`, using accepted blob bytes for the two authorized tracked modifications.
- The raw manifest and independently reconstructed 137-path candidate both hashed to `17d74e3f6abddbe469a645896a0ba023e62e89fdfde01c537ec7b59efacc9a53`. Each manifest row matched its file's raw bytes. Omitting only the implementation authorization row independently reproduced the 136-path digest above, both from the files and from LF-joined manifest rows without a terminal LF. The correction report itself repeats the 63-character reference at line 90.
- Initial Git inventory matched exactly: 2 modified tracked files and 55 individually enumerated untracked files. The protected diff excluding only PROGRESS.md and oracle_scenario.py exited 0 with empty output. No provisional numerical module or adversarial test appeared among the original candidate's paths. Both supplemental repository documents were outside the manifest.
- The controlling M1 audit, R1 correction report, PROGRESS, original M1 implementation report, v0.8 scientific bindings, approval and implementation authorization matched their supplied raw hashes. Historical scientific documents and audits were checked against the previously recorded hashes.
- The internal verification report matched `569169b656e382d53cf6831ae9872feb75c2b80fdef8ee5a100d30530f1f6c39`. The isolated internal test matched `0d2f42b5daf58b7037ef38e37e86115ae37c83f9ac8fa22a3bf5b348d65b60e4`. These hashes identify the evidence, independently of its test claims.

## Closure and outstanding evidence

The mandatory stop occurred before copying or executing the candidate. M1-01 (refusal precedence), M1-02 (integer and prefix boundaries), M1-03 (digest binding), M1-04 (fixture invariants), M1-05 (nested legacy validation), M1-06 (enum reconstruction), M1-07 (error/result consistency) and M1-08 (streaming reservation) all remain pending independent R1 closure. No finding received a new technical disposition. No tests, static gates, reservation probes or coverage measurements were run in this audit. The reported 63 original tests, four additional internal tests, their coverage, and the three distinct reservation tuples remain internal R1 evidence. The original independent M1 probe used two masks and 4,093 singleton choices for its 4,095-operation witness.

The 137-path match and full Git inventory support isolation of the original M1 candidate. Provisional M2 work was neither audited nor integrated. M2 reconciliation and authorization remain separate. The final package and module branch thresholds and OD-06, F09, global F10, F01 and F12 obligations remain in force. Resume against authoritative full 64-character bindings for the two entries above.

## Final Git status

```text
 M docs/PROGRESS.md
 M research/src/safe_twin_research/contracts/oracle_scenario.py
?? docs/PHASE_3C_IMPLEMENTATION_AUTHORIZATION.md
?? docs/PHASE_3C_M1_IMPLEMENTATION_REPORT.md
?? docs/PHASE_3C_M1_R1_CANDIDATE_MANIFEST.txt
?? docs/PHASE_3C_M1_R1_CORRECTION_REPORT.md
?? docs/PHASE_3C_M1_R1_INTERNAL_VERIFICATION_REPORT.md
?? docs/PHASE_3C_M2_IMPLEMENTATION_PREPARATION.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.2.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.3.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.4.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.5.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.6.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.7.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.8.md
?? docs/PHASE_3C_SCIENTIFIC_APPROVAL_DECISION.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.2.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.3.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.4.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.5.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.6.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.7.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.8.md
?? docs/PHASE_3C_SPECIFICATION_REPORT.md
?? docs/PHASE_3C_V02_CORRECTION_REPORT.md
?? docs/PHASE_3C_V03_CORRECTION_REPORT.md
?? docs/PHASE_3C_V04_CORRECTION_REPORT.md
?? docs/PHASE_3C_V05_CORRECTION_REPORT.md
?? docs/PHASE_3C_V06_CORRECTION_REPORT.md
?? docs/PHASE_3C_V07_CORRECTION_REPORT.md
?? docs/PHASE_3C_V08_CORRECTION_REPORT.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.1.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.2.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.3.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.4.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.5.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.6.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.7.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.8.md
?? docs/audits/CODEX_PHASE_3C_M1_IMPLEMENTATION_AUDIT.md
?? docs/audits/CODEX_PHASE_3C_M1_R1_CLOSURE_AUDIT.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.1.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.2.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.3.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.4.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.5.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.6.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.7.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.8.md
?? research/src/safe_twin_research/oracle/__init__.py
?? research/src/safe_twin_research/oracle/contracts.py
?? research/src/safe_twin_research/oracle/errors.py
?? research/src/safe_twin_research/oracle/fixtures.py
?? research/src/safe_twin_research/oracle/intake.py
?? research/src/safe_twin_research/oracle/serialization.py
?? tests/research/test_phase_3c_m1_contracts_and_intake.py
```
