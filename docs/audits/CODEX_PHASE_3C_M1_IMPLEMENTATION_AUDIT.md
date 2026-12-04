# Independent Phase 3C-M1 implementation audit

**PHASE_3C_M1_REQUIRES_CORRECTION** · 1 December 2026

The reviewed candidate matches the supplied fingerprint. All 59 selected native tests passed. Nevertheless, candidate 48 demonstrates a material staging defect: its authenticated public delete meets the refusal predicate, yet an invalid auxiliary start delay stops preliminary intake before that predicate can be applied. Independent checks also found legal fixture inputs rejected and structurally contradictory fixture outputs accepted, including one with a correctly recomputed digest. Return M1 for targeted corrections. The approved science remains closed. M2 has not been authorized.

## Integrity and scope

HEAD `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`. The baseline SHA-256 over the accepted 129 paths was `bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3`. Both authorized tracked modifications used HEAD blob bytes for this baseline. All other paths used raw working-tree bytes. Manifest encoding was lowercase SHA-256, two spaces, repository-relative path, case-insensitive path order, LF between entries and no terminal LF.

The supplied M1 report lists the changes but does not publish the 137-path manifest or hashing procedure. Independent reconstruction uniquely matched the supplied digest among the enumerated one-document completions: 129 tracked candidate files + six new Oracle modules + one new test + implementation authorization. The 136-path code/test candidate alone yields `1198f1e7d6489b81970df1315b0a997198567431eb81e9a1bf0d36c12fc53232`. The 137-path digest was **947ab14d1418d9ae5b5d7e4f4c5328bb5d0bcde8c853e5ef2fc6ffd3f06d445e** on Windows, immediately after copying to native ext4, and again in both trees after verification. Scientific authority, progress and M1 reporting were checked independently.

| Raw document | SHA-256 |
|---|---|
| Approved specification | 6c95aec4d3f6d3ff90f8ecc02aeb352b8c82a49435f324efdce41dcef4d4226a |
| Decision register | 3b202e0d465ec9d67e1cdac45377dea4840e74452942be04a87d70f29e6e05b5 |
| Verification plan | 7d71f4cd2ac5704a9f10836af1a2053b3e77e31695f8c341fb544029803e13fc |
| Independent v0.8 audit | d00b89d362b253e4c7518ef0034ae470b2015e692f8c2d11899de2e21997791a |
| Scientific approval | 8c10e66b9231785e2bbccf6dd5f78d9f3824faea7f81f64254fa9e7972428c38 |
| M1 authorization | e6d1c71dd12f2ee935d25c9c28f47c319a8fe238d152488c02c78309526069ad |
| M1 report | 1631c11e742785c0949db0729572a012638ad163dd24f4fb468b5c87718e664c |
| Working PROGRESS | f04af2470b1ee10ae144028465dc60647b1a8eac88205c469576f11f00729ba5 |

Default porcelain produced **47 entries**. Complete enumeration gave **52**: two tracked modifications and 50 untracked paths. The six new Oracle modules collapse to one directory in default output. The 41 earlier documents survive (32 scientific/revision files, eight independent reviews, scientific approval); two M1 documents and seven Python files explain the remainder. Historical scientific documents and audits matched the earlier recorded digests, with the current v0.8 audit and approval checked against the supplied bindings. No ignored Python source was reported under the new Oracle/test scope. No implementation path is omitted from the reproduced 137. The protected Git diff excluding only PROGRESS and oracle_scenario.py exited 0 with empty output.

## Requirement traceability

| M1 requirement | Implementation and disposition |
|---|---|
| A · Strict research model base | Partial. contracts.py:73–138 defines strict frozen models, required version, closed fields, tuple conversion, finite exact floats and checked identifiers. Fixture enum decoding and nested legacy validation have exceptions below. |
| B · Interval representation | Implemented and verified. contracts.py:141–161 accepts ordered signed finite intervals, normalizes negative zero, rejects int/bool endpoints, simultaneous flags and non-point exact flags. Directed operations belong to M2. |
| C · Input/provenance structures | Largely implemented. contracts.py:164–371 validates index, identities, sorted resources/edges, slot indices/counts, public graph alignment, shock shape/grid and matching stored shock digests. The matching strings alone carry no replay authenticity. Use the full model at the correct stage. |
| D · Bounded byte ingress | Implemented byte, depth, token, joint visit and string limits. Source prechecks combined size before parsing; accepted bounded parser processes each tree before the joint walk. Joint input allocation remains bounded by the transport cap. |
| E · Caller-bound public admission | Partial. intake.py verifies exact raw bytes including final LF, identities and independent indices, but constructs the full auxiliary model prematurely (M1-01). No restricted provider opens. |
| F · Canonical serialization/preimages | Research renderer and shock/latent/result projections agree with independent reference checks. Helpers are projections, not trusted validators. Fixture admission does not establish the specified content identity (M1-03). |
| G · Six fixture families and reservation | Partial. All six families exist. Reservation reports agree with independent counts on admitted cases. Structural output invariants, legal edge/uint64-boundary inputs and streaming behavior require correction. |
| H · Structural result unions/errors | Partial. Normal result discriminators, null evidence and certified-label checks are present. Runtime error identity, stage-specific reasons and diagnostic consistency need correction. No externally trusted M5 result reader was found. |
| Assigned legacy hardening | Partial. Direct construction checks identifier syntax, uniqueness and public membership. Parent construction can skip the nested uniqueness check (M1-05). |

## Findings requiring correction

Paths below use `research/src/safe_twin_research/` as their base. Severity describes the current milestone.

| ID | Severity | Approved requirement and implementation location | Concrete evidence and minimum correction |
|---|---|---|---|
| M1-01 | High | §§2.1, 7 B1, stages 1/3/4. oracle/intake.py:247, :283 | A valid public candidate 48 has DELETE with confirm_cascade=false and a protected target/dependency. Changing only auxiliary start_delay_s to 0 yields stage-1 INVALID_ENVELOPE. Public metadata/record binding and refusal must precede latent semantic construction. Return the verified public record plus bounded deferred auxiliary data, move its typed construction to the later path, keep syntactic limits and trusted public checks at ingress. Test refusal with semantically invalid but syntactically valid auxiliary data. |
| M1-02 | High | §§2.2, 3, 8. oracle/fixtures.py:382, :460, :539; reused scenarios/intake.py:109, :152 | A valid randbelow(m=2^64) is rejected as INVALID_BYTES by the Phase 3B integer ceiling, although the typed step explicitly permits it. The same ceiling affects a legal Bernoulli denominator or single weight at 2^64. A valid edge_sensitivity prefix res-0000->res-0001 fails SAFE_ID validation. Implement scoped research fixture integer admission, retaining token/byte/work caps and public Phase 3B behavior; validate edge prefixes as a pair of bounded resource IDs, and validate domain-specific sub/step indices. |
| M1-03 | High | §§2.2, 7 fixture hash projection, 8. oracle/fixtures.py:642–659, :689 | The public reserve_replay_fixture_admission accepted a modified one-step script carrying an all-zero stale fixture_record_id. Recompute the input projection excluding only its own ID before returning admitted input. Bind results to the independently checked input ID at the paired fixture boundary. Preserve generic preimage utilities as non-authenticating renderers. |
| M1-04 | High | §2.2 common and per-family output rules. oracle/fixtures.py:110–122, :178–199, :222–245, :339–377, :428–439, :468–478, :502–523 | An OK primitive result with EMPTY_INTERVAL and null results validated with its correct self-hash. A mask with bits [2,1] validated, as did OK replay with failure index −1. Output schemas admit inconsistent status/evidence combinations; an unconstrained integer value also breaks the premise that the reservation bounds every validated output. Add per-variant structural validators for status/reason/nulls, binary bits and agreement with accepted, ordered counters, prefix and failure bounds, operation-dependent value/length checks against the bound input, row/trace identity and bounded arrays. Apply status/availability checks to equilibrium, certificate, trajectory and budget families as well. These checks need no draws or solver. |
| M1-05 | High | §7 item 17 and assigned OracleScenario hardening. contracts/oracle_scenario.py:37, :50, :87 | Direct lists reject duplicates, but a nested OracleConsequence copied with two identical valid IDs was accepted by OracleScenario. Membership alone permits duplicates. Revalidate the nested consequence from primitive fields at the research boundary (including unchecked construction/update), then check membership. Preserve valid accepted inputs. |
| M1-06 | Medium | §§2.2, 7 strict primitive reconstruction. oracle/fixtures.py:253 | A valid running FixtureResourceSpec supplied as checked primitives with criticality="low" was rejected, while the equivalent enum instance is representable. Reuse the strict enum decoder used at oracle/contracts.py:112, :423. Add a primitive round trip for the fixture resource/action path. |
| M1-07 | Medium | §7.15 typed error and structural result rules. oracle/errors.py:34, :52; oracle/contracts.py:602, :679 | Replay error construction accepted scenario_id="x" and realization_index=−1. Literal annotations do not validate error codes/stages at runtime. Also, source allows UNIT_BOUND_SCC at consequence with completed worlds because the final stage has no arithmetic-only reason check; the certified ID-set validator checks a disjoint union but never compares the sets with each record's affected_class. Validate code, stage and authenticated identity bounds; restrict consequence reasons to applicable arithmetic/decision reasons and check class-to-list consistency. Full certificate recomputation remains M5. |
| M1-08 | Medium | §8 streaming structural reservation. oracle/fixtures.py:659–687 | Source eagerly constructs a tuple of n model objects and both complete output templates before measuring either. For 5,000 five-slot mask steps the output exceeds 100,000 visits, yet every output model is materialized first. Existing transport/script caps make this bounded, but the specified early streaming rejection is missing. Accumulate the same canonical statistics per operation, stopping when a hard cap is crossed, then take envelope maxima. |

## Independent verification

Private native ext4 workspace: `/home/ram/safetwin-audit/m1-independent.GsJorWLS`. Tests and audit probes ran against its source copy and fresh offline virtual environment. Source corpus and 137-path manifest were copied independently of prior build artifacts. Runtime reported `Python 3.11.18`. Test helpers generated individual indexed public records only. No full dataset, restricted replay, real root, experimental labels or Oracle evaluation was generated. Synthetic result-construction tests use fixed fixture booleans.

| Native command/check | Actual output and exit |
|---|---|
| uv sync --offline --frozen --all-packages --python 3.11.18 | Exit 0; local sync log retained. |
| uv lock --check --offline | “Resolved 41 packages in 2ms”, exit 0. |
| ruff check . | “All checks passed!”, exit 0. |
| ruff format --check . | “167 files already formatted”, exit 0. |
| mypy (project strict configuration) | “Success: no issues found in 49 source files”, exit 0. |
| lint-imports --no-cache | “Analyzed 65 files, 281 dependencies.” “Contracts: 4 kept, 0 broken.” Exit 0. |
| pytest -q with branch coverage of both packages | **59 passed in 11.04s**, exit 0. Nine M1, 21 schema-isolation, four boundary, 19 core-contract, two packaging, two R4 intake and two R4 serialization tests. Packaging built offline and exercised the installed artifacts. |
| Independent probe.py | Final run exit 0; observed candidate defects were asserted as observations. Separate from regression coverage. |

The independent script, exact assertions, logs and machine-readable coverage.json are retained alongside the isolated copy. The 9 submitted tests include meaningful positive and rejection checks and real indexed inputs. Limitations include the loose upper bounds at tests/research/test_phase_3c_m1_contracts_and_intake.py:668 (a substantial undercount can pass), placeholder fixture digests at :639, and the final class-name assertion at :1226, which exercises no trajectory behavior. Canonical hashing a value constructed by the same helper is insufficient as an independent preimage check. The independent probes used Python's standard canonical JSON renderer, hashlib and a separate recursive visit counter.

### Boundary and digest evidence

Exact transport size passed; one extra byte failed. Sidecars of 0 and 65537 bytes failed, and malformed 1- and 65536-byte sidecars were tested separately from valid indexed records. Exact syntax bounds of depth 32, a 128-byte finite float token and 1024-byte individual string passed parser validation; plus-one failed. Joint 100000 visits reached semantic validation, whereas 100001 failed primitive preflight. Exact aggregate-string accounting and plus-one were tested directly at the shared budget since JSON syntax consumes some of the same overall transport allowance. The initial independent 128-digit integer probe hit the accepted numeric magnitude guard; it was corrected to a valid 128-byte float token to isolate token length. This also identified the separate approved replay-integer conflict. A diagnostic search hit Windows wildcard/brace syntax and native rg was unavailable; explicit-path Windows reads supplied the line references.

The actual independent probe output follows. Reservation tuples are input visits, input canonical bytes, reserved output visits and reserved output canonical bytes respectively. The exact comparisons used both versioned envelopes, zero-based operation indices, maximum cursor digit width, placeholder digests, integer/boolean maxima and versioned mask bit arrays. Primitive syntax preflight separately counts depth, numeric tokens and individual/aggregate strings. The untrusted object checks exercise both construction bypass APIs at the exact byte ingress. The legacy defect is at a different model-accepting boundary.

```text
minusLF rejected SIDECAR_MISMATCH
plusLF rejected SIDECAR_MISMATCH
noncanonical rejected SIDECAR_MISMATCH
raw_public_sidecar_sha256 rejected SIDECAR_MISMATCH
raw_public_sidecar_bytes_len rejected SIDECAR_MISMATCH
lock_sha256 rejected SIDECAR_MISMATCH
substituted candidate rejected INDEX_MISMATCH
wrong realization rejected INDEX_MISMATCH
wrong nested scenario rejected INVALID_ENVELOPE
utf8 rejected INVALID_BYTES
duplicate rejected INVALID_BYTES
token129 rejected INVALID_BYTES
nonfinite rejected INVALID_BYTES
string1025 rejected INVALID_BYTES
depth33 rejected INVALID_BYTES
parser exact token128 string1024 depth32 accepted
transport+1 rejected INVALID_BYTES
sidecar 0 rejected INVALID_BYTES
sidecar 65537 rejected INVALID_BYTES
sidecar in-range invalid JSON 1 rejected INVALID_BYTES
sidecar in-range invalid JSON 65536 rejected INVALID_BYTES
construct rejected UNCHECKED_MODEL
copy rejected UNCHECKED_MODEL
visits+1 rejected INVALID_BYTES
string_bytes+1 rejected INVALID_BYTES
joint public+research visits 100000 rejected INVALID_ENVELOPE
joint public+research visits 100001 rejected INVALID_BYTES
DEFECT refusal candidate 48 malformed latent before refusal rejected INVALID_ENVELOPE
DEFECT legacy nested duplicate accepted
DEFECT contradictory primitive OK, nonbit mask, OK with failure index accepted
DEFECT JSON primitive criticality rejected
DEFECT invalid replay error identity accepted
independent UTF8 canonical reference bc6ffca82ca261f6f7a59d9da63dc96918e4b57b49ac3a019537031d169f1f38
shock and latent projection references 317f3bd27d42d70c1af28589ce7f08fc01210449c4cd9c9a6c46b4a8bff35c31 cbd366923ee85b2445d725092d57cfb5946f30ae3f7e0475bf7ebfff72727d7b
exact reservation 4097 (28704, 229798, 45086, 384350)
exact reservation 4095 (28690, 229704, 45080, 384272)
exact reservation 5 (64, 679, 82, 872)
oversized weighted rejected INVALID_BYTES
DEFECT incorrect input self digest admitted
DEFECT legal randbelow 2^64 rejected INVALID_BYTES
DEFECT self-rehashed contradictory fixture accepted 84a82b02583a0d618a1336e52d35467f4db814fb9fc28b623cc828589d1b936c
self-rehashed wrong stage reason rejected ValidationError
normal null fields, nested digests and self exclusion verified at three stages
DEFECT approved edge prefix rejected INVALID_ENVELOPE
```

Stage coverage by inspection and test: invalid ingress raises OracleIngressError; sterile unsupported has digest-bound identity fields and null research result fields; refusal has null replay/worlds/digest and zero rows. Replay errors are isolated but need the runtime checks above. Zero-exposure and unresolved-denominator models check the baseline tag and their exact exposure predicates. Baseline/intervention failures retain zero/one completed worlds. Early consequence arithmetic failure retains both completed worlds and null diagnostic/endpoint keys; width/threshold failure requires both keys and ordered endpoints. Every unresolved label is null. Certified harmful/nonharmful parent and certificate labels must both agree with status. These are structural models explicitly marked partial; no claim of verified Fraction decisions or externally authenticated results follows from them.

## Machine-readable statement and branch coverage

Measured with coverage.py via pytest-cov on the 59 selected repository tests only. Counts are weighted sums of statements and branches in package paths. “Missing” below counts missing branch destinations, not partially covered source lines. The implementation report's Cover column mixes statement and branch measures.

| Scope | Statements | Covered | Statement % | Branches | Covered | Missing | Pure branch % |
|---|---:|---:|---:|---:|---:|---:|---:|
| Production package | 934 | 831 | 88.97 | 238 | 180 | 58 | 75.63 |
| Research package | 2456 | 2044 | 83.22 | 888 | 591 | 297 | 66.55 |
| oracle_scenario.py | 61 | 61 | 100.00 | 12 | 11 | 1 | 91.67 |
| oracle/__init__.py | 7 | 7 | 100.00 | 0 | 0 | 0 | N/A |
| oracle/contracts.py | 399 | 367 | 91.98 | 136 | 103 | 33 | 75.74 |
| oracle/errors.py | 23 | 23 | 100.00 | 4 | 3 | 1 | 75.00 |
| oracle/fixtures.py | 361 | 321 | 88.92 | 98 | 62 | 36 | 63.27 |
| oracle/intake.py | 154 | 125 | 81.17 | 76 | 52 | 24 | 68.42 |
| oracle/serialization.py | 54 | 52 | 96.30 | 26 | 24 | 2 | 92.31 |

Exact missing branch destinations from coverage.json are below. Negative destinations identify a function exit.

```text
oracle_scenario.py [61, 61, 12, 11, 1]
arcs 82->84
research/src/safe_twin_research/oracle/__init__.py [7, 7, 0, 0, 0]
arcs 
research/src/safe_twin_research/oracle/contracts.py [399, 367, 136, 103, 33]
arcs 101->102,113->115,115->116,115->117,157->158,220->221,290->291,335->336,339->340,343->344,350->351,358->359,361->362,363->367,522->523,524->525,547->548,550->554,589->590,591->608,594->595,596->597,598->599,603->604,605->606,612->617,618->619,618->628,657->658,659->660,662->663,670->671,696->697
research/src/safe_twin_research/oracle/errors.py [23, 23, 4, 3, 1]
arcs 60->62
research/src/safe_twin_research/oracle/fixtures.py [361, 321, 98, 62, 36]
arcs 72->73,89->90,92->93,94->95,133->135,158->159,161->162,165->166,170->171,173->172,217->218,267->268,269->271,324->325,324->326,326->327,326->329,327->326,327->328,329->330,329->331,331->332,331->333,333->334,333->336,334->333,334->335,412->413,553->554,556->557,562->563,566->567,572->573,575->576,582->583,591->592
research/src/safe_twin_research/oracle/intake.py [154, 125, 76, 52, 24]
arcs 68->69,77->78,86->87,93->94,102->103,114->115,130->131,147->148,149->150,154->155,158->159,162->163,168->169,170->171,172->173,176->179,180->181,180->182,182->-139,182->183,244->247,261->262,293->294,300->301
research/src/safe_twin_research/oracle/serialization.py [54, 52, 26, 24, 2]
arcs 137->138,152->153
```

The production and research package values describe this selected suite only. Final acceptance still requires ≥80% branch coverage separately per package and ≥90% in applicable Oracle/research contract modules. Missing trust-boundary and structural regressions for the findings above are M1 corrections. Remaining broader coverage, including unobserved defensive branches, stays due at M6. The independent probes were deliberately measured separately to keep the regression coverage reproducible.

## Protected state, deferrals and final status

Production source, accepted Phase 3B generator, release artifacts, dependencies, lockfile, CI, scientific inputs and acceptance records remain protected. Effective 0.2.2, proposed 0.2.3-proposed, proposed/unapplied A001, empty active amendments, Mode B pending_prompt_2_mode_b, null benchmark hashes, false production eligibility and disabled execution are preserved. OD-06, F09, global F10, F01 and F12 retain their gates. M2 directed arithmetic and equilibrium, M3 trusted replay, M4 action simulation, M5 numerical cross-validation/trusted result reading/lossless legacy conversion, and M6 integration, isolation and final coverage remain deferred. The focused passing run provides no scientific or empirical validation. Only this audit was added to the original repository.

```text
 M docs/PROGRESS.md
 M research/src/safe_twin_research/contracts/oracle_scenario.py
?? docs/PHASE_3C_IMPLEMENTATION_AUTHORIZATION.md
?? docs/PHASE_3C_M1_IMPLEMENTATION_REPORT.md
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
