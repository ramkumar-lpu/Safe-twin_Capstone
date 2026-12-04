# Independent Phase 3C v0.8 three-edit closure review

**PHASE_3C_SPEC_READY_FOR_PROJECT_LEAD_APPROVAL** · 1 December 2026

All three outstanding findings close at specification level. The consequence-failure evidence rule now agrees with the parent validator, fixture 23 has a literal sterile witness, and two implementations can calculate the same pre-draw reservation from the script alone. All twelve findings are closed. Phase 3C implementation remains blocked pending separate authorization.

## Integrity and anti-regression

Observed HEAD `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`. The 129-file fingerprint was `bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3`. I used the accepted case-insensitive path sort, lowercase raw SHA-256, two spaces and the path, joined by LF without a trailing LF. Only PROGRESS used the HEAD blob. Intake had one tracked progress edit (two lines replaced) and 39 untracked Phase 3C documents. All 35 historical documents, including seven independent audits, matched previously observed digests. The protected diff against HEAD exited 0 with empty output.

| Raw artifact | Verified SHA-256 |
|---|---|
| v0.8 specification (S) | 6c95aec4d3f6d3ff90f8ecc02aeb352b8c82a49435f324efdce41dcef4d4226a |
| v0.8 register (R) | 3b202e0d465ec9d67e1cdac45377dea4840e74452942be04a87d70f29e6e05b5 |
| v0.8 verification plan | 7d71f4cd2ac5704a9f10836af1a2053b3e77e31695f8c341fb544029803e13fc |
| v0.8 correction report | f47d0b13dae9c3f1f1216da21d3530b456298efd8f08ed46928da45681cbbdd6 |
| Working-tree PROGRESS | 7adc1b46c5a49fa25c3fe87b2dcd99dda715e2b8432ba85f577093ef1ec504b2 |
| Controlling v0.7 audit | 65667f8439aad9a917596c8f9d2f233500dcc629ecc839c5ead9727cb8ef11b5 |

The raw unified diffs confirmed **5 / 2 / 2** hunks. Specification hunks start at old lines 1 (metadata), 38 (primitive witness), 159 (numerical-result evidence), 177 (reservation and bounds), and 226 (fixture 23). Register hunks start at 1 and 19, updating version references and OD-09/10. Plan hunks start at 1 and 22, updating metadata and OT-04/06/07. The successor correction report summarizes this review cycle. No normative change appeared in §3 keyed replay, the equilibrium solver, normal actions, directed reducers, threshold policy or budgets. The other 29 fixture cases retain their prior dispositions. Some unchanged OT wording refers to v0.7; the cited definitions are byte-identical, so this is editorial.

## Three-edit closure matrix

| Edit and controlling v0.7 audit line | Disposition | Independent check |
|---|---|---|
| §7.15 evidence, line 70 | CLOSED | Both keys are mandatory. Both are non-null exactly for consequence-stage WIDTH_AND_THRESHOLD_FAILED, WIDTH_EXCEEDED or THRESHOLD_STRADDLE. The former consequence-only presence annotation is gone. |
| §2.2 and fixture 23, line 74 | CLOSED | The literal word sequence determines both mask classifications, cursor ranges, completed prefix and exhaustion index. OT-04 repeats the witness. |
| §8 and OT-07, line 80 | CLOSED | Admission reserves every scripted output under both envelope alternatives before any draw. Fields and per-operation maxima match the versioned schemas. OT-07 requires this same rule. |

### Consequence-failure evidence

| Failure stage and reason | Completed worlds | partial_diagnostics and certificate_endpoints |
|---|---|---|
| Baseline solver/arithmetic | None | Both explicitly null |
| Intervention solver/arithmetic | Baseline | Both explicitly null |
| Early consequence arithmetic | Baseline and intervention | Both explicitly null |
| Consequence width/threshold | Baseline and intervention | Both non-null; validate full partition, endpoints, baseline exposure and recomputed reason |

Every unresolved result has null harm_label. Missing keys, fabricated early evidence, or an endpoint inconsistent with one directed addition of the reported weighted partitions fail semantic validation on construction and external read. Rehashing the variant cannot repair these contradictions. The post-replay digest covers the complete validated variant except its own digest. OT-06 explicitly tests the early arithmetic case and the complete-evidence case.

### Fixture 23

At word indices 0..3 the sequence is 0,0,60,0. All four words pass the randbelow(100) rejection bound. The strict comparison with 60 gives [1,1] and then [0,1]. Each trial consumes both slots. The first rejects at [0,2), the second accepts at [2,4). The 4,092 remaining zero words at indices 4..4095 each select index zero in choose(1). Thus 4,094 operations complete, and the next operation, index 4094, fails with counter 4096 before another word is requested. The fixture row, §2.2 and OT-04 agree. This is a hand derivation at the sterile primitive boundary. The public fixture API still uses §3 HMAC replay, OT-03 retains separate nonsecret keyed-vector verification, and no raw-word argument or counter override was added.

### Structural reservation and bounds

The complete validated input is counted first. For the output, §8 charges the versioned envelope, both 64-character hex digests, discriminator, fixture flag, status, output array, failure index and final counter. Every scripted op contributes one versioned record with its actual index and both cursor fields set to 4096 for length. Nonnegative integer values are bounded by m−1, item_count−1 or len(weights)−1 as applicable. JSON false is one byte longer than true. Each mask reserves its versioned object, all m_orig single-digit integer bits and accepted=false. These bounds cover both boolean outcomes and every legal bit array. The schema requires 1..5000 instructions, so n−1 is always defined.

Taking componentwise maxima of (OK,null) and (REPLAY_EXHAUSTED,n−1), both with final_counter=4096, covers every actual prefix, including a zero-length completed prefix. Count objects, keys, arrays, scalars, depth, individual and aggregate UTF-8 strings, numeric tokens, punctuation and canonical bytes. Before evaluation reject excess over 100,000 visits, depth 32, 1,024 bytes per string, 1 MiB aggregate strings, 128 bytes per numeric token or 1 MiB canonical bytes. Actual outputs undergo independent validation. The same all-instruction reservation applies even when the script cannot reach its final instructions.

| Shape | Independent calculation | Result |
|---|---|---|
| Normal input | 2,090 public + 9 metadata + 21 release + 17 provenance + 2,600 latent resources/slots + 882 edges + 1,611 shocks + 14 outer | 7,244 research visits; second public parse gives 9,334 joint. At 133 bytes/visit plus 65,536 raw sidecar bytes, transport ≤1,028,988. |
| Certified normal result | 13 outer/scalar + 6 nested keys + 10 array keys/containers + 21 release + 17 provenance + 106 worlds + 75 partition + 31 certificate + 100×33 diagnostic copies + 50 IDs | 3,629 visits, ≤482,657 bytes. |
| Oversized weighted input | Versioned object, three keys, version and op values, weights array, 16 integers = 23 visits per instruction | 5,000×23=115,000 before envelope. Reject at ingress. With 16 weights of 10^18 per instruction, decimal digits alone take 1,520,000 bytes. |
| Compact exhaustion | 4,097 versioned choose(1) instructions ×7 input visits; all 4,097 reserved output records ×11 | 28,679 input and 45,067 reserved output visits. At ≤56/94 bytes per record including separator, ≤229,432/385,118 bytes before envelopes. Exactly 4,096 operations complete; index 4096 fails. |
| Literal two-mask fixture | 4,095 instructions: two masks and 4,093 singleton choices. Each mask input also has seven visits. Replacing a scalar output with a versioned two-bit mask adds eight visits. | 28,665 input and 45,061 reserved output visits. Input ≤2×65+4,093×56=229,338 bytes; output ≤4,095×94+2×55=385,040 bytes. |

For the two compact examples, use short legal prefix identifiers. Fixed envelope allowance of 1,024 bytes and 64 visits per side includes version, fixed metadata, digests, script/output array and status fields. The literal primitive reference words are not serialized as an extra script argument. A canonical two-bit mask value occupies 56 bytes versus one for scalar zero. All string and numeric tokens in these witnesses fit their individual bounds. The per-record byte estimates include a separator even for the last record and use maximum cursor/index digit width; they are conservative.

## Complete finding dispositions

| Finding | Disposition | Basis |
|---|---|---|
| C01 | CLOSED | Directed SCC certificate and synchronous solver preserved, §§5.1–2. |
| C02 | CLOSED | Work, consequence and exact decision reducers preserved, §5.3. |
| C03 | CLOSED | Independent request and trusted canonical replay binding preserved, §§2.1, 3, 7. |
| C04 | CLOSED | Normal action timing and slot semantics preserved, §6. |
| C05 | CLOSED | §7.15 field table now agrees with parent and digest rules. |
| C06 | CLOSED | Signed/weighted diagnostics and rate ledger preserved, §§5.3, 9. |
| C07 | CLOSED | Research isolation and downstream provenance gates preserved, OT-08. |
| N01 | CLOSED | Exact flags, common display and threshold equality preserved, §§5.1, 5.3. |
| N02 | CLOSED | Pinned primitive witness and deterministic bounded fixture admission, §§2.2, 8, 10. |
| N03 | CLOSED | §7.15 now defines compatible retained worlds and nullable evidence at every numerical failure stage. |
| N04 | CLOSED | 200 iterations, 50,000 shared charged rows and no numerical cache preserved, §5.2. |
| N05 | CLOSED | UPDATE saturation rules preserved, §6. |

## Fixtures and verification gates

All 30 specification dispositions are confirmed by the changed witness or by the prior independent derivations for byte-identical rows. Case numbers below identify sterile expectations.

| Cases | Confirmed results, in order |
|---|---|
| 1–7 | Harmful; zero exposure; zero exposure; harmful at full loss; harmful at 15/32; harmful at 1/3; harmful at 5/8. |
| 8–10 | Unit-bound unresolved despite exact zero equilibrium; exact shortcut at stored 0.9999; exact shortcut at unit sensitivity. |
| 11–17 | Zero exposure with sterile intervention work 2,450; nonharmful gain; zero exposure; harmful target loss 2/3; harmful consumer-only loss; widened 1/20 trajectory unresolved; narrow straddle versus combined width/threshold failure. |
| 18a–18f | Three zero-exposure start traces; drain loss 5/6; single-slot restart loss 1/6; rolling two-slot loss 1/6; scale-up zero gross loss; two delete refusals and two harmful admitted examples. |
| 19–25 | Exact endpoint equality harmful; full 200-iteration wide enclosure; uncertain denominator; ten charged rows then refusal before row 11; pinned two-mask exhaustion witness; nonharmful scale and separate arithmetic bound 250; indexed ingress rejection versus digest-bound sterile unsupported outcome. |

OT-01 preserves directed arithmetic, reducers and exact thresholds; OT-02 preserves DAG/SCC certification; OT-03 preserves trusted admission and keyed replay; OT-04 binds the literal primitive witness; OT-05 preserves the six-action matrix and grouped events; OT-06 covers all eleven paths including null early-consequence evidence; OT-07 binds the exact structural reservation, hard-limit tests and coherent maxima; OT-08 preserves isolation/provenance gates; OT-09 preserves diagnostics and sensitivity comparisons. These are future implementation checks.

## Scientific approval candidates

Every row below binds jointly to **S** and **R**, the exact raw SHA-256 digests in the integrity table. Each row awaits Project-Lead scientific approval. The descriptions follow the register's division of responsibility, particularly OD-09's admission/action boundary and the separate numerical-budget row.

| Decision | Candidate choice | Binding |
|---|---|---|
| OD-04 | Synthetic latent/stochastic priors, conditional degraded masks, scenario-paired shocks, restricted HMAC stream and full trusted reconstruction | S + R |
| OD-07 | Greatest equilibrium and minimum served-rate work model over 30 one-second steps; directed enclosures and residual certification | S + R |
| OD-08 | Normalized gross loss, weights 1/2/4/8, inclusive harmful threshold 1/20, exact width limit 1/10000 and prespecified sensitivity comparisons | S + R |
| OD-09 | Indexed admission, public refusal, six action semantics and six sterile fixture boundaries, including bounded numerical/replay witnesses | S + R |
| OD-10 | Research-only contracts, trusted provenance, eight-stage evaluation, validated unresolved evidence, whole-variant digest and lossless legacy conversion | S + R |
| Numerical budget and unresolved-outcome tradeoff | Maximum 200 cyclic iterations and 50,000 charged rows across both worlds; no numerical caching; retain unresolved outcomes when certification fails | S + R |

No material specification blocker remains. Effective 0.2.2, proposed 0.2.3-proposed, proposed/unapplied A001, empty active amendments, pending_prompt_2_mode_b, null benchmark hashes, false production eligibility and disabled execution remain protected. F09, global F10, OD-06, F01, F12 and all assigned foundation obligations retain their gates. Future implementation verification includes ≥80% aggregate branch coverage separately per package, ≥90% for applicable new/modified Oracle/research contract modules, assigned oracle_scenario.py hardening, offline lock validation, Ruff format/lint, strict mypy, import-linter, packaging isolation and independently fingerprinted native WSL acceptance.

Original patent and external mathematical materials remain unavailable. Empirical calibration, predictive validity, novelty and original-model equivalence remain unestablished. This document records scientific specification readiness only. No implementation tests, generator, Oracle or replay were executed.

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
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.8.md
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
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.1.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.2.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.3.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.4.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.5.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.6.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.7.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.8.md
```
