# Focused independent M1-R2 closure audit

**PHASE_3C_M1_R2_REQUIRES_CORRECTION**

The four prior counterexample groups now reject as required in sequential use. One material M1 issue remains. Two concurrent, valid admissions can exceed the registry's stated 4,096-record bound. M2 remains pending separate authorization.

## Integrity and scope

HEAD matched 10d99f6d47a902a766d9fb8fe1850be8c602f9a8. The 129-path baseline matched bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3 using accepted blob bytes for PROGRESS and oracle_scenario.py. Every frozen manifest row matched original bytes and verified in the native copy before and after testing.

| Binding | Observed SHA-256 |
|---|---|
| 138-path R2 manifest | da251c6c8d000a0cb88353352898ffcde3be9bc2c47b606d03ed1d23d0e73965 |
| 137-path R2 code/test rows, authorization omitted | c66e207a1adbf0cf989e42638c495287787ed8a474de501bcd8849e190160f83 |
| Controlling R1 audit | b1e9fa59dd6c3c1b0e753d3d6bb2694c03c907546ddc2bb36dd4d6fc083de6ec |
| R2 correction report | d14c4b299ab07ba3aff2683bc1feef3eef5bb65695504d7f670741b79dc23919 |
| R2 final internal verification | 8cb08804a738963322f407f354df35881f14a83b1336a3cb6157fb7fe2a24a21 |
| Isolated internal compatibility test | 0c765d623a098ac09ca9ee3bfcecd853ebd5d82c1ca20494701969c9aab71caf |
| Isolated lifecycle and boundaries test | 2bbe67aba20664e90242215fd39c259039be728856340fa83f4df4e246f4a671 |

The intake inventory was 62 entries with two tracked modifications and 60 untracked files. The protected diff exited 0. R1-to-R2 functional changes reviewed are in Oracle intake and fixtures. The two internal test files were copied into the isolated workspace only, outside the frozen candidate. The compatibility diff supplies a valid charged-row witness so the original test_w_max assertion is still reached, and separately asserts rejection of the historical null-row fixture. The reported historical R1 failure was not counted as a pass or rerun.

## Finding dispositions

Paths are under research/src/safe_twin_research/oracle unless stated otherwise.

| Finding | Result | Independent evidence |
|---|---|---|
| M1-01 | PARTIAL · high | intake.py:424–438 and :454–531. Candidate 48 still yielded public refusal with an invalid auxiliary start delay. Deferred construction rejected invalid semantics, replacement bytes and digest, changed index and a token from a different admission. The retained record uses detached serialized public bytes and a digest, so nested objects on the caller receipt cannot modify the authoritative fields. No provider parameter or access is present on preliminary intake. Exact capacity, capacity-plus-one, surviving receipts and typed failure after eviction passed sequentially. Concurrent insertion failed the bound as detailed below. |
| M1-03 | CLOSED | fixtures.py paired validation. The independent choose(1) record changed to choose(2) with its original digest was rejected, both via copied and unchecked models. A correctly rehashed outer budget with stale nested equilibrium digest was rejected. A genuine choose(1) input and matching result passed. |
| M1-04 | CLOSED | fixtures.py structural and paired validators. All six R1 contradictions rejected: zero words for choose(1), intervention with zero-exposure opt-in false, positive rows with null witness, positive exposure reported as zero, RUNNING marker with positive slot count, and upper sweep at iteration zero. A positive choose trace, an opted-in transition and valid primitive/equilibrium cases passed. Invalid event step, membership, class, state, slot limit and order rejected. Submitted R2 tests supplied complementary valid denominator and budget cases. |
| M1-08 | CLOSED | fixtures.py:1283–1309. The guard and reported maximum use the array-item depth. Independent canonical trees matched all four tuples and output depths. Profiling the 5,000-mask case observed rejection at step measurement 4,545. The 5,000 wide weighted instructions failed input traversal. |

M1-02, M1-05, M1-06 and M1-07 remain closed. The reused independent probes again passed the scoped integer/parser checks, legacy nested validation, six action enum round trips, and typed error/stage/partition checks.

### Concurrent admission bound

Approved §7 and §8 bounded staged intake and the R2 registry's stated FIFO capacity require a consistent cap. At intake.py:424–426 the size check, possible eviction and insertion are separate operations. The probe seeded 4,095 records using a sterile shared immutable record, then ran two genuine admission calls. A thread barrier immediately before publication ensured both calls had completed their capacity checks. Both returned and the registry contained **4,097 records**. This exercises ordinary concurrent use of the API. The instrumentation only fixes the schedule and avoids creating thousands of public records.

Sequentially the 4,096th admission retained the oldest record, and the next evicted it. The old receipt then raised typed INVALID_AUXILIARY_LATENT and the newer receipt still constructed. FIFO expiry provides a fail-closed result. The approved stage sequence does not promise indefinite receipt lifetime. Document the finite lifetime at integration and ensure ordinary staging has a defined response to expiry. Existing lookups fetch one immutable record reference, so a lookup that acquires it can finish against those bytes even if its registry entry is subsequently evicted. Serialize the capacity check, eviction and publication under the same registry lock and define the lookup linearization point, then add a deterministic concurrent boundary regression.

The registry retains no auxiliary payload bytes. It retains canonical public line bytes, bounded metadata/binding bytes, a fixed digest, counters and a token per record. At the intended cap, public payload storage alone is bounded by 4,096 × 65,536 = 268,435,456 bytes. The fixed schemas put metadata and binding serialized bytes below 2 KiB combined per record, or less than 264 MiB total serialized retained bytes including public lines. Token, Python object and mapping overhead are additional. Caller-held receipts separately own their deferred payloads. The measured race invalidates the exact 4,096-record guarantee.

## Independent reservation evidence

Tuple order is input visits, input bytes, reserved output visits, reserved output bytes. Both canonical result envelopes and each operation maximum were reconstructed outside the candidate. Depth and string-byte assertions were independent.

| Script | Exact tuple | Output depth |
|---|---|---:|
| 4,097 choose(1) | (28704, 229798, 45086, 384350) | 3 |
| 4,095 choose(1) | (28690, 229686, 45064, 384162) | 3 |
| Two two-slot masks + 4,093 choose(1) | (28690, 229704, 45080, 384272) | 5 |
| Original five-operation mixed script | (64, 679, 82, 872) | 5 |

## Native execution and pure coverage

Private ext4 workspace /home/ram/safetwin-audit/r2.uHBuJbjv, CPython 3.11.18, fresh offline frozen environment. Provisioning exited 0. Offline lock resolved 41 packages in 1ms. Ruff reported All checks passed and 177 files already formatted. Strict mypy reported no issues in 49 source files. Import-linter analyzed 66 files and 289 dependencies, with 4 contracts kept and 0 broken. Each command exited 0.

The combined pytest selection ran once with branch-enabled machine-readable coverage and exited 0 with **77 passed in 16.40s**. It included the 63 original selected cases, packaging isolation within those cases, six submitted R2 cases, four compatible internal cases and four lifecycle/boundary cases. Independent probe.py ran separately and exited 0 after asserting the concurrency observation. Its initial run stopped on an auditor variable collision, which was corrected in the isolated probe. No submitted tests were edited. Coverage JSON, probe and logs remain in the isolated workspace.

| Scope | Statements covered/total | Branches covered/total |
|---|---:|---:|
| Production | 831/934 | 180/238 (75.63%) |
| Research | 2493/2962 | 861/1234 (69.77%) |
| Oracle fixtures | 643/760 | 272/398 (68.34%) |
| Oracle intake | 200/227 | 77/98 (78.57%) |
| Oracle contracts | 381/413 | 113/146 (77.40%) |
| Oracle errors | 38/42 | 14/18 (77.78%) |
| Oracle serialization | 51/54 | 23/26 (88.46%) |
| Legacy Oracle scenario | 62/62 | 11/12 (91.67%) |

M1 requires the concurrent registry correction and its regression. The final 80% per-package and 90% applicable-module branch gates remain M6 obligations. Directed solver, trusted replay, simulation and numerical certificate truth remain in M2–M5. Frozen science, configuration, release and production code are protected by the baseline and scope checks. Audit probes used individual indexed public candidates and sterile fixture data. Production execution remains disabled.

## Final Git inventory

~~~text
 M docs/PROGRESS.md
 M research/src/safe_twin_research/contracts/oracle_scenario.py
?? docs/PHASE_3C_IMPLEMENTATION_AUTHORIZATION.md
?? docs/PHASE_3C_M1_IMPLEMENTATION_REPORT.md
?? docs/PHASE_3C_M1_R1_CANDIDATE_MANIFEST.txt
?? docs/PHASE_3C_M1_R1_CORRECTION_REPORT.md
?? docs/PHASE_3C_M1_R1_INTERNAL_VERIFICATION_REPORT.md
?? docs/PHASE_3C_M1_R2_CANDIDATE_MANIFEST.txt
?? docs/PHASE_3C_M1_R2_CORRECTION_REPORT.md
?? docs/PHASE_3C_M1_R2_FINAL_INTERNAL_VERIFICATION.md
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
?? docs/audits/CODEX_PHASE_3C_M1_R2_CLOSURE_AUDIT.md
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
?? tests/research/test_phase_3c_m1_r2_closure.py
~~~
