# Independent Phase 3C v0.7 direct-patch closure review

**PHASE_3C_SPEC_REQUIRES_REVISION** · 1 December 2026

The seven specification hunks are genuine. The directed diagnostics, caller-bound admission, grouped transition witness, normal record bounds and certified-label validation satisfy the v0.6 corrections. Three local edits remain. The numerical-failure field table conflicts with its new parent validator, fixture 23 describes a reference vector without supplying one, and §8 requires a reservation without defining which worst-case output to charge. The last issue can change admission for the same script. None requires changing the solver, randomness algorithm, public generator or numerical budget.

## Integrity and anti-regression

HEAD `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`; 129 tracked paths, established lowercase SHA-256/two-space/path rows in case-insensitive path order joined by LF without a final LF. Only the authorized PROGRESS entry used HEAD blob bytes. Fingerprint `bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3`. Protected diff exit 0, empty output. Intake contained 34 untracked Phase 3C documents and two progress-line replacements. Raw digests matched the request.

| Document | Raw SHA-256 |
|---|---|
| Specification | 0b25c9db7bf3ebb95acef852b6a72a2705184ce19f56101e08dd902e6e207556 |
| Register | 083f7a07c41479715eece0f62fd306abdc38f037a4ae21922c401afa4f9f7812 |
| Verification plan | 5c50b9cd78358a1228d11a5655997d27f05f261c6c372d3cb988d47c5dc62e24 |
| Correction report | 903f79151b49bfbf39824259516eed2e3afbd7e2fe12678716fb32959b454267 |
| PROGRESS | 0408844e34482fbb26636f8801cf66ff942c0f482aab1dfa91572dc9a5709c30 |
| Controlling v0.6 independent audit | 9596d0aeba7f23f95c2b0aaca288fb9a016b7d11c469b196b29f6152193c57ea |

Twenty-four earlier scientific/revision documents and five older independent audits matched previously recorded hashes. For the sixth audit the prior review recorded final content, status and 30,600 bytes but did not publish a raw digest. The present digest is a new observation. Its report body agrees with the earlier authored text. An exploratory Windows wildcard search produced error 123; the explicit-path search succeeded in checking the correction report and plan for a literal vector.

The complete specification diff has seven hunks starting at old lines 1, 23, 35, 104, 150, 169 and 220. They replace version metadata, the intake signature, fixture summaries/witnesses, reducer definitions, result/identity rules, size estimates and fixture rows 23/25 respectively. Raw unchanged section lengths were §3 3,858 bytes, §4 1,561, §5.1 3,478, §5.2 3,021, §6 3,984, §7 items 1–14 5,492, items 16–17 657, and §9 1,832. Every other fixture row matched. The register has one hunk and the plan two. OT-02 and OT-08 retain their prior requirements. No deleted solver, action, isolation or budget rule was found.

## Auditor-patch closure

| Patch | Disposition | Independent finding |
|---|---|---|
| A, §5.3 | CLOSED | Each ordered resource/step contributes offered O, completed W, nonnegative intersected shortfall and weight-times-W exposure. Paired gross G and signed S are weighted before summing. Identity establishes exact signed zero; per-resource G and W0 are explicit. Each sum starts at proved zero, N takes one directed partition addition, E comes from baseline, with zero, uncertain and positive exposure distinguished. Structural/ancestry identity suffices; saturation can independently produce equality. Fields, exact Fraction decisions and shared display agree. |
| B1, §§2.1, 7 | CLOSED | Both byte arguments are strict, the two caller indices exclude bool and lie in [0,999]. Stage 1 enforces 1..65536 sidecar bytes and joint 1 MiB, 100000 visits, 1 MiB aggregate strings, depth 32, individual string 1024 and token 128. Typed latent construction and restricted provider access first occur at stage 4. |
| B2, §7.15 | PARTIALLY_CLOSED | Certified parent checks and whole-variant digest are complete. The field table still demands consequence evidence the validator orders null on early arithmetic failure. Edit 1. |
| C1, §§2.2, 7.15–17 | CLOSED for common fixture identity and discriminators | All six variants carry version 1.0.0, sterile tag, input/output hash binding, exact declared keys and explicit unavailable-field nulls. Unsupported output identifies actual input_variant and input_record_id. Per-variant arithmetic, equilibrium and certificate payload availability is defined. |
| C2, §2.2 transition events | CLOSED | Only the recovery/provision, initiation/next-boot and shutdown/delete classes enter the witness. The order is step, precedence, resource, resulting state. The distinct marker vocabulary and zero-slot marker distinguish simultaneous service and slot changes. No shock or solve/work entries. |
| C2, §2.2 replay witness (§10 task group C3) | PARTIALLY_CLOSED | The typed result can represent a full rejected mask and cursor history. The instruction “Pin a nonsecret vector” has no literal vector or known-word witness. Edit 2. |
| C3, §8 and OT-07 (§11 task group C4) | PARTIALLY_CLOSED | Counts, caps and timing of rejection are correct. Precise worst-case reservation remains unspecified. Edit 3. |

### Admission and outcome counterexamples

Candidate 43 returned for caller index 42 fails indexed admission even if correctly serialized. Realization 1 presented for expected 0 fails stage 4 on an admitted non-refused action. A sidecar length off by one or an incorrect digest fails metadata validation. Missing/extra LF fails raw equality against serialize_scenario_record, which already appends exactly one LF. An unchecked model fails the exact-bytes check. Malformed auxiliary syntax fails stage 1; a well-formed but semantically invalid auxiliary latent on a publicly refused action returns the stage 3 refusal without opening the restricted provider. Public scenario, environment and action derive from the verified record; release/config/profile/lock/generator from the trusted release; replay versions, realization and root from their independent sources. Comparing both shock digests and the full reconstructed canonical latent rejects self-rehashed substitutions.

| Outcome/error path (§7.15) | Required result on construction and read |
|---|---|
| Invalid input | Stage 1 ingress error, one invalid leaf, no fabricated identity. |
| Sterile unsupported | Input variant and digest bind the reason, experimental denominator excludes it. |
| Refused policy | Zero rows, null worlds, label, result digest and replay provenance. |
| Replay failure | Authenticated request only. Priority is unavailable root, invalid auxiliary semantics, exhaustion, then replay mismatch. One replay_failed leaf. |
| Zero baseline exposure | Baseline only, E_hi=0, no intervention or label. |
| Unresolved denominator | Baseline only, E_lo=0<E_hi. Positive E_lo rejects this status. |
| Baseline numerical failure | No completed worlds. THRESHOLD_STRADDLE fails the solver/arithmetic reason check. |
| Intervention numerical failure | Exactly the completed baseline; wrong tags or fabricated intervention reject. |
| Consequence numerical failure | Both worlds. Width/threshold failures require the partition, endpoints and exact reason. Early arithmetic failure remains contradictory under the table. |
| Certified harmful | Both worlds, validated evidence, true parent and certificate label. Null or false certificate label fails. |
| Certified nonharmful | Both worlds, validated evidence, false parent and certificate label. True parent fails. |

One validator enforces explicit nulls, closed fields and strict counters 0..50000. It checks world tags, authenticated membership, sorted disjoint affected classes, exact critical subset, baseline E and one-add partition N, policy literals, exact rational range/width/threshold, recomputed display and status. A claimed N=100 against a zero partition sum fails even after rehash. Only after semantic validation is the digest of the whole tagged variant excluding its own digest verified. This authenticates no solver execution. Legacy conversion still requires an exact common quotient representable losslessly, unambiguous membership, a matching validated engine scenario and validated external metadata.

## Independent resource calculations

Normal research input has 2,090 public subtree visits + 9 public metadata + 21 release + 17 replay + 50×(17+5×7) resource/slot + 98×9 edges + (11+50+50+1500) shocks + 14 outer = **7,244**. Parsing a second public tree gives at most 9,334 joint visits. At 133 bytes/visit for this fixed public profile the joint transport bound is 963,452+65,536=1,028,988. Maximum depth 7. Certified result has 1+12 root/scalar visits, six child keys, ten list keys/containers, 21+17 provenance, 2×53 world summaries, 75 partition, 31 certificate, 100×33 duplicated diagnostic records, and 50 affected IDs = **3,629**, depth 4, at most **482,657 bytes**. New fixture objects add no fields to these normal shapes.

One versioned weighted instruction with 16 weights costs 23 visits (21 even without schema_version). For 5,000 instructions that is 115,000 before envelope. Sixteen weights of 10^18 sum to 16×10^18 < 2^64. Their decimal digits alone occupy 1,520,000 bytes. Input preflight rejects the complete script regardless of eventual cursor exhaustion. Small weights still violate visits; byte overflow depends on the weights.

A separate 4,097-instruction choose(1) script consumes precisely 4,096 words before op index 4096 fails. A versioned input op uses seven visits and 55 canonical bytes, an output record with version, op_index, value=0 and cursor bounds uses eleven visits and at most 93 bytes. Reserving even all 4,097 possible records costs 45,067 output visits and 385,118 bytes including one separator per record. Input costs 28,679 visits and 229,432 bytes on the same basis. The fixed envelopes with short legal prefix, two 64-character output digests, discriminator, statuses, counters and failing index fit within an extra 1,024 bytes and 64 visits each. Individual keys/strings and integer tokens are well inside 1024/128, nesting below 8; total strings are bounded by encoded bytes. This establishes coherent representability without executing replay. The two-mask witness below adds only two nested mask objects and four bits to a compact script of comparable size.

Event bound: one target, at most ten original slots and positive restart delays. Rolling contributes at most ten initiations, ten recoveries and a service reset. Bulk start/provision generates at most one slot group per stage plus service markers; scaling to 1,000 still groups identical added slots. Scale-down, stop and delete each use one bulk transition with a bounded marker. Stopped no-op generates none. Even allowing separate reset/running markers stays far below 200. Unexpected excess rejects; truncated is always false. Sterile opt-in permits intervention trace after zero exposure, while normal evaluation returns early.

## Smallest localized corrections

1. **§7.15, OracleUnresolvedNumericalResult.** The two field annotations say “present iff failure_stage == consequence”; B2 requires “null unfinished diagnostics/endpoints”. For an arithmetic failure in the first consequence reduction both worlds exist but neither a complete partition nor four endpoints exist. Rehashing cannot make both requirements hold. Replace those two presence annotations with:

   > Serialize both keys on every variant. Both are non-null iff failure_stage is consequence and reason_code is WIDTH_AND_THRESHOLD_FAILED, WIDTH_EXCEEDED or THRESHOLD_STRADDLE. In that case validate the complete partition, endpoints and recomputed reason. For a consequence arithmetic failure retain both completed worlds and serialize both keys null. At baseline/intervention both keys are null.

2. **§2.2 replay clause and fixture 23.** The prefix, first four draws and expected mask outcomes are absent. Two permitted nonsecret prefixes can yield different first masks. For the allowed known-word reference, replace “Pin a nonsecret vector …” with:

   > The fixture-23 reference for the cursor transformation uses the sterile word sequence 0,0,60,0 followed by 4,092 zeros at word indices 4..4095. This is a primitive reference witness only. For two consecutive degraded_mask_trial(2) operations the returned bits and accepted flags are ([1,1],false) at [0,2) and ([0,1],true) at [2,4). Then 4,092 choose(1) operations return index 0 and consume one word each. The next choose(1), op_index 4094, fails before requesting another word, with 4,094 completed outputs and final_counter=4096. Compare this known-word transformation at the sterile primitive boundary. The public fixture API retains the existing §3 keyed stream; OT-03 independently verifies that stream using nonsecret fixed vectors.

   This reference requires no counter override, secret material, production API or actual replay. A distinct all-singleton script above covers the requested 4,096 completed operations.

3. **§8, replace “Count visits and reserve worst-case output before evaluation” with a computable admission rule.** The present text allows a reachability-aware reservation or a componentwise structural maximum. For example 5,000 five-bit mask instructions can complete at most 819 whole trials before exhausting the stream, whereas reserving all 5,000 versioned mask outputs exceeds 100,000 visits. Those two readings produce different admissions. Adopt one conservative structural rule:

   > Before any draw, count the actual validated versioned input. Use a streaming bound for the complete versioned output envelope with both 64-character digest fields, discriminator, fixture_only, step_outputs array, status, failing_op_index and final_counter. For each scripted op reserve one versioned ReplayStepOutput including its actual zero-based op_index, cursor_before=cursor_after=4096 for digit width, and the maximum serialized value for its type: m−1 for randbelow, false for bernoulli, item_count−1 for choose, len(weights)−1 for weighted, or a versioned MaskTrialOutput with m_orig single-digit bits and accepted=false. Charge every object, array, key and scalar and its depth, every UTF-8 key/value string, each numeric token and the exact §7 canonical JSON byte length including punctuation. Use all n output records for a conservative upper bound on every prefix. Take the componentwise maxima for envelope alternatives (OK,null) and (REPLAY_EXHAUSTED,n−1) with final_counter=4096. Digest placeholders are 64 lowercase hex characters. Reservation templates are size witnesses only and need not be semantically executable. Reject before evaluation as soon as any actual-input or reserved-output bound exceeds §8. Actual outputs must also pass validation. Use this same rule for OT-07.

## Finding closure matrix

| Finding | Closure | Remaining severity | Normative basis |
|---|---|---|---|
| C01 | CLOSED | None | §§5.1–2 unchanged directed certificate and old-vector schedule. |
| C02 | CLOSED | None | §§5.3, 7.14–15 specify reducers, display and certified parent decision. |
| C03 | CLOSED | None | §§2.1, 3, 7 independent request, exact sidecar and complete trusted reconstruction. |
| C04 | CLOSED | None | §6 unchanged timing, states and slot semantics. |
| C05 | PARTIALLY_CLOSED | High | §7.15 early consequence failure has incompatible evidence fields, edit 1. |
| C06 | CLOSED | None | §§5.3, 7, 9 now agree on signed, weighted and per-resource sums and ledger. |
| C07 | CLOSED | None | §§1–3, 9 and OT-08 preserve research isolation. |
| N01 | CLOSED | None | §§5.1, 5.3 preserve exact point flags and rational thresholds. |
| N02 | PARTIALLY_CLOSED | High | §§2.2, 8 and fixture 23 lack pinned witness and reproducible reservation; edits 2–3. |
| N03 | PARTIALLY_CLOSED | High | §7.15 stage/reason validation fixed except early stage-8 evidence, edit 1. |
| N04 | CLOSED | None | §5.2, fixture 22 retain charge-before-row, no cache and 200/50000 limits. |
| N05 | CLOSED | None | §6 retains increasing/decreasing saturation rules. |

## All 30 fixture dispositions

Mathematical and finite-enclosure findings are specification-level. Certified fixture booleans are sterile test decisions.

| Case | Independent disposition |
|---|---|
| 1 | Supported. 2,400 baseline work, 0 intervention, weighted N=E=4,800. Harmful with a narrow enclosure. |
| 2 | Supported. Initially inactive target, exact E=0. |
| 3 | Supported. Zero capacity and demand imply E=0. |
| 4 | Supported. Unit-dependent consumer and provider lose all 6,000 work. |
| 5 | Supported. Chain loss fraction 5,625/12,000=15/32. |
| 6 | Supported. 3,000/9,000=1/3 requires an enclosing binary64 interval. |
| 7 | Supported. 3,750/6,000=5/8. |
| 8 | Supported. Exact unique zero, but unit slope bound precludes a certificate. |
| 9 | Supported. Stored 0.9999 now admissible; diagnostic trial radius can be large despite small residual. Shortcut at b proves ones. |
| 10 | Supported. Unit cycle has GFP (1,1), shortcut precedes denominator check. |
| 11 | Supported mathematically. Delay five and one half shock give 2,450 intervention work, explicit sterile opt-in, null decision. |
| 12 | Supported. Negative signed net −750; positive loss zero. |
| 13 | Supported. All stopped or zero demand yields zero baseline exposure. |
| 14 | Supported. Unchanged non-target work identity, weighted target fraction 2/3. |
| 15 | Supported. Provider contributes zero lost work yet its consumer loses all 3,000. |
| 16 | Supported. Exact 3,000/60,000 equals threshold; finite accumulation straddles it, no decision. |
| 17 | Supported. Both intervals straddle, only the second also fails width. |
| 18a | Supported with sterile opt-in. Start timeouts 30/5/1 give 2,000/2,000/0 intervention work. |
| 18b | Supported. Five drain steps give 400 work, loss 5/6. |
| 18c | Supported. Single-slot rolling and bulk restart both lose 1/6. |
| 18d | Supported. Sequential five-step boots give 2,500 work and loss 1/6. |
| 18e | Supported. Warm-up has equal usable counts then scale improves work; N=0. |
| 18f | Supported. Two policy refusals before replay, isolated and confirmed cascade examples harmful. |
| 19 | Supported. Exact endpoint cross multiplication certifies equality despite widened binary64 display. |
| 20 | Supported. Lower equilibrium ((1+e)/2,(3+e)/4), upper ones. Wide external hull prevents early stop; 200 iterations propagate. |
| 21 | Supported. E_lo=0<E_hi, no division. |
| 22 | Supported. Rows 1–2 shortcut, 3–4 upper, 5–6 trial, 7–8 residual, 9–10 second upper. Last is larger ID; row 11 refused before evaluation. Exact slope 1/2, computed L is conservative. |
| 23 | Witness structure and conditional law supported. Pin the actual primitive reference and admission rule (edits 2–3). |
| 24 | Supported. Scale-up contributes no gross loss; separate primitive fixture encloses 250. |
| 25 | Supported. Caller-bound indexed membership fails closed; unsupported sterile output binds input_variant and input_record_id. |

## Verification and scientific readiness

| Gate | Assessment |
|---|---|
| OT-01 | Directed summands and exact reference comparisons added. Point display, fixtures 16/19 and charge boundaries retained. |
| OT-02 | Unchanged DAG/SCC, shortcut, contraction, stagnation and wide-enclosure cases. |
| OT-03 | Adds independent request indices, sidecar length/hash mismatch and stage-4 provider tests. |
| OT-04 | Adds complete rejected-mask cursor ranges, failing index and final counter. Bind to edit 2. |
| OT-05 | Adds first-three-class summaries, scale grouping, sterile trace opt-in and unsupported identity. |
| OT-06 | Adds self-rehashed label contradictions, wrong world, invalid reason, inconsistent endpoints and unavailable evidence. Include edit 1's early-consequence null case. |
| OT-07 | Adds corrected structural counts, separate sidecar cost, coherent maxima, one-over boundaries and exhaustion. Apply edit 3's single reservation algorithm. |
| OT-08 | Preserves import isolation and assigned record and later membership/process isolation evidence. |
| OT-09 | Explicitly tests all directed reducers, affected partition, defined denominators and same-latent sensitivity variants. |

Specification readiness is pending the three edits. OD-04, OD-07, OD-08, OD-09, OD-10 and the budget tradeoff remain proposed. Formal scientific approval and implementation authorization are separate decisions. Future evidence includes separate ≥80% aggregate branch coverage per package, ≥90% applicable Oracle/research module branch coverage, assigned oracle_scenario.py hardening, offline lock validation, Ruff format/lint, strict mypy, import-linter, packaging isolation and independently fingerprinted native WSL acceptance.

Protected configuration retains effective 0.2.2, proposed 0.2.3-proposed, A001 proposed_not_accepted, empty active amendments, Mode B pending_prompt_2_mode_b, null benchmark hashes, false production eligibility and disabled execution. F09, global F10, OD-06, the F01 provenance gate, F12 operational isolation and assigned foundation obligations retain their accepted milestones. Original patent and external mathematical materials remain unavailable. Synthetic priors, thresholds and hand-derived fixture outcomes establish neither empirical calibration nor novelty, predictive validity or original-model equivalence. This review ran no tests, generator, restricted replay or Oracle.

## Final Git status

```text
 M docs/PROGRESS.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.2.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.3.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.4.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.5.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.6.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.7.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.2.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.3.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.4.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.5.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.6.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.7.md
?? docs/PHASE_3C_SPECIFICATION_REPORT.md
?? docs/PHASE_3C_V02_CORRECTION_REPORT.md
?? docs/PHASE_3C_V03_CORRECTION_REPORT.md
?? docs/PHASE_3C_V04_CORRECTION_REPORT.md
?? docs/PHASE_3C_V05_CORRECTION_REPORT.md
?? docs/PHASE_3C_V06_CORRECTION_REPORT.md
?? docs/PHASE_3C_V07_CORRECTION_REPORT.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.1.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.2.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.3.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.4.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.5.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.6.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.7.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.1.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.2.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.3.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.4.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.5.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.6.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.7.md
```
