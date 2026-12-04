# Independent Phase 3C v0.6 surgical closure review

**PHASE_3C_SPEC_REQUIRES_REVISION** · 1 December 2026

The contraction proof, cyclic schedule, shared quotient display, off-grid equilibrium fixtures, conditional mask law and whole-variant result hash now address substantive v0.5 defects. The remaining issues affect what two implementations would accept, hash or report. In particular a legal replay script exceeds a hard parser limit, a malformed auxiliary record can change a public refusal into an ingress error depending on the chosen API, and a rehashed result can carry mutually inconsistent decision fields under the listed local checks. The scientific approval register should stay pending. The defects admit local edits.

## Integrity and unified diff

HEAD was `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`. The 129-file fingerprint was `bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3`. I used raw working-tree bytes except the accepted PROGRESS blob, the established case-insensitive path sort, lowercase hashes, two spaces before each path and LF joining without a trailing LF. The protected Git diff exited 0 with empty output. Intake had the two authorized progress substitutions and 29 untracked documents. Twenty earlier proposal/revision files and four older independent reports matched the digests recorded in the v0.5 audit. The fifth historical audit itself matched `888d450bbcf7255ca5e6a60ec07a623901323f6c3adfd9344935e315a801cd07`. Raw current digests follow.

| Document | SHA-256 |
|---|---|
| Oracle specification | a0dfe25fb9228debf735a48a493a6ab5504ddf0a2976556a973f2da7ee7f0d3e |
| Scientific decision register | 53801c8aee7beccc53f54e5ec499367c70751528932e1e5b2b5598a2d9c8be62 |
| Verification plan | 1c15e50a42b28f16e5e8b951f68b2bf70e679119153fd2a53d02a5d6d5ec1f46 |
| Correction report | 6031d99a1c2e497359c12b89e3e29ab4f4dd6ce65121139684d4bfadd5a84f27 |

The specification unified diff has five hunks (old lines 1, 23, 87, 126, 184). Raw byte comparison confirmed §3 (3,858 bytes), §4 (1,561), the §5.1 primitive table (1,621) and §6 (3,984). Eighteen fixture rows match byte for byte, including 18b–f and 19. Changed rows introduce the fixture edge type, trace opt-in, explicit weights, exact-zero and threshold reasons, budget witness and replay operation. The register changes one hunk and the verification plan two. The retired raw envelope, digest allowlist, scalar summary estimates and shorthand outcome descriptions have identifiable replacements. One omission matters: the old §2.1 argument-level candidate index has no independent argument in the replacement signature, although §7 requires equality with a requested index. §7's replacement field list also leaves parent validation incomplete. The retained normal action and numerical budget definitions show no regression. Historical §9 reducers and v0.3 draw definitions informed the comparison.

## Closure matrix

| Finding | Disposition | Remaining severity | Normative evidence and correction below |
|---|---|---|---|
| C01 | CLOSED | None | §§5.1–2 now specify both endpoint maps, certified residual radius, old-vector reads and immediate shortcut return. |
| C02 | PARTIALLY_CLOSED | High | §§5.3, 7.14–15 define the quotient correctly. Parent decision agreement and directed diagnostic reducers still need A/B below. |
| C03 | PARTIALLY_CLOSED | High | §§2.1, 3, 7 give indexed authentication and full trusted replay. Bind the expected request and detached metadata, and define the external byte interface (B). |
| C04 | CLOSED | None | §§2.2, 6 preserve stopped slots, positive start/provision delays, zero drain and event precedence. |
| C05 | PARTIALLY_CLOSED | High | §7 whole-variant preimage fixed. Parent checks, outcome wire fields and sterile outputs need B/C. |
| C06 | PARTIALLY_CLOSED | Medium | §9 restores rates, strata-independent sensitivity and affected classes. §5.3 still names several reductions without defining their interval summands (A). |
| C07 | CLOSED | None | §§1–3, 9, OT-08 retain public/restricted separation and deferred isolation tests. |
| N01 | CLOSED | None | §§5.1, 5.3, 7.10, fixtures 16/19 distinguish point proof, exact rational decision and widened display. |
| N02 | PARTIALLY_CLOSED | High | §§2.1–2, 7.7b, 8 now admit 0.9999. Gaps remain in fixture bounds, output contracts and intake (B/C). |
| N03 | PARTIALLY_CLOSED | High | §7.15 and stages 1–8 distinguish replay failure, refusal and numerical stages. Make dispatch, nulls and reason availability deterministic (B). |
| N04 | CLOSED | None | §5.2 and #22 define charge before evaluation, 200 iterations, 50,000 shared rows and no caching. |
| N05 | CLOSED | None | §6 retains both saturation predicates for a decreasing factor and the baseline predicate for an increasing factor. |

## A. Numerical certification and diagnostics

The minimum of affine provider responses has sup-norm Lipschitz constant at most the largest internal slope. Multiplication by the row's upper availability and upward rounding gives the conservative row bound. Empty internal sets contribute zero. The SCC maximum, positive downward denominator and upward residual bound justify the componentwise lower enclosure. In the supplied affine example the exact radius is 0.5 at trial 1, whereas substituting zero for L gives 0.05 and falsely excludes the fixed point. The synchronous upper, lower trial and residual sweeps use the prescribed vectors. Only the radius-adjusted trial contributes to the accumulating certified lower bound. Empty intervals fail. Both exact stopping predicates must pass before iteration 200. A wide sound interval can propagate at 200. External [0.8,1] fails the shortcut, and rounded stagnation at the supplied trial conceals residual 2^-73. No change to the solver or row budget is warranted.

Finite ordered endpoints and mutually exclusive point flags apply at construction and read. Scalar lifts and justified domain intersections preserve point proofs. Signed products use all corners, subtraction crosses endpoints, division requires positive lower denominator, and symbolic infinity in a domain clamp is separate from a nonfinite operand. In §5.1 read the min/intersection singleton rules as applying to proved enclosures only. [0,0.8] with the one flag fails. The shared display gives exact one and zero for the two point examples. At N=[0,1], E=[minsub,1], the upper branch caps before division, the lower branch clamps to zero, both flags are false and both exact tests fail. The inclusive threshold and width are 1/20 and 1/10000. Structural stopped/deleted gates and joint positive-edge ancestry give a sufficient work-identity proof. Separate identical widened intervals do not. Equal rates can also arise by saturation without identical inputs, so read “iff” as a rule for this particular proof.

**A — insert after §5.3 “Canonical reduction order”.** The current list names total shortfall and per-world exposure without specifying their directed summands. At equal offered and completed work a widened subtraction can have a negative lower endpoint, incompatible with §7.11. Weighting a sum after rounding also gives different bytes from summing weighted terms. Proposed text:

> For each ordered (i,t) lift offered work O=D_i times the one-second step. Use §5.1 W for completed work and intersect(sub(O,W),nonnegative) for absolute shortfall. The world totals sum respectively O, W, shortfall and mul(lift(w_i),W) with the last sum stored as weighted_exposure. In the paired reduction form G=gross_clip(W0,W1) and S=exact zero on proved work identity, otherwise sub(W0,W1). Sum G and mul(lift(w_i),G) separately for target and complement. Sum S and mul(lift(w_i),S) for unweighted and weighted signed net loss. Per-resource gross_loss and baseline_completed_work sum G and W0 over that resource's steps. Start each sum at proved zero. Apply exactly one add to the two reported weighted gross partitions to obtain N. Use E from the baseline world. Classify by E_hi==0, then E_lo==0, otherwise E_lo>0.

## B. Intake, provenance and result contracts

The accepted verifier takes raw bytes or a primitive dict, release_context and expected_index and returns EngineScenario. Its indexed comparison uses reserialization. The additional comparison to the exact canonical JSONL including its single LF is essential. The accepted bounded walker and serializer need no modification. The v0.6 signature instead accepts an already typed UnlabeledOracleInput but measures len(research_json_bytes); it takes a required trusted_root before the refusal gate. Neither length/hash equality on PublicReleaseMetadata nor the trusted source for the requested realization is pinned by the string “Require exact equality across”. For example change just raw_public_sidecar_bytes_len by one, or submit a different valid candidate/index together. Internal equality alone cannot establish the original request.

**B1 — replace the §2.1 signature and add this binding rule to §7.** 

> At the external boundary accept exact bytes raw_public_sidecar and research_json_bytes, a trusted release context, expected_index and expected_realization_index from the caller, and a trusted restricted-context provider opened only at stage 4. Bound the sidecar to 1..65536 and the combined byte lengths to 1048576 before parsing. Reject model instances. Preflight public and research primitive trees against one shared 100000-visit and 1048576 aggregate UTF-8 string budget, depth 32, individual string 1024 bytes and numeric token 128 bytes. Stage 1 performs syntactic preflight on the whole transport and public validation only. Stage 4 constructs strict latent tuples/enums from checked primitives. Malformed transport fails stage 1; syntactically valid latent fields with invalid semantics cannot override a stage 3 refusal. Check metadata length and SHA-256 against the sidecar bytes. Require metadata and binding indices equal expected_index, verify the sidecar at that index, and compare it byte for byte to canonical serialization plus its single LF (serialize_scenario_record already supplies the LF). Require engine_scenario equality with the verified record, derive scenario/environment/action identities from it, and compare release dataset, profile, lock, generator and config with the accepted release context/record. Compare replay versions with §3 literals, realization with expected_realization_index and root ID with the trusted provider's derived ID. Accept only the reconstructed canonical latent bytes.

Stage 4 correctly compares the complete expected latent projection even after self-rehash. The nested shock projection excludes its digest and both stored shock digest fields must match its recomputation. Whole-variant result hashing excludes only its own digest, so changed failure evidence changes preimage bytes. Post-replay provenance carries the validated latent digest. A hash detects changed bytes relative to an expected hash. It cannot certify correct numerical execution.

**B2 — insert after §7 item 15.** Item 14 expressly compares N/E to diagnostics but does not require the stored certified_label to equal the enclosing status. Its nullable field allows even a certified harmful parent with certified_label=null. The unresolved reason enum admits baseline THRESHOLD_STRADDLE before there is any quotient. Optional values described as “present iff” also need a unique canonical encoding. Proposed text:

> On creation and external read use one validator. All declared nullable fields serialize explicitly, including null, and all undeclared fields are forbidden. Counters are strict integers in [0,50000]. Check world tags, authenticated IDs, sorted diagnostic classes and exact critical subset. Check E from baseline and N from one partition addition, compare endpoint values, validate §5.3 policy literals, and recompute finite range, exact width, threshold, shared display, status and reason. On certification require certificate.certified_label == harm_label == recomputed decision; on failed width/threshold require null label, both completed worlds, diagnostics and matching endpoints, with exactly the §5.3 failure reason. For arithmetic failure before complete consequence evidence exists retain completed worlds only and null unfinished diagnostics/endpoints. At baseline and intervention accept only solver/arithmetic failure reasons. Stage 6 zero requires E_hi==0; unresolved denominator requires E_lo==0<E_hi. Never synthesize missing evidence. Stage 1 malformed/unchecked/index/profile failures count once as invalid. Stage 2 sterile unsupported is outside experimental counts. Stage 3 refusal has zero rows and null replay, worlds, label and result digest. Stage 4 failure carries authenticated request identity only and counts once as replay_failed; check unavailable root first, malformed auxiliary semantic data second, exhaustion during reconstruction third and comparison mismatch last. Stages 5/7 numerical failure retain zero/one completed world respectively. Stage 8 yields exactly one consequence failure or one certified boolean. Verify the whole validated post-replay variant digest after these checks.

This covers the eleven requested paths, including both certified statuses. Preserve the four aggregates and nine leaves of §9. For normal unsupported count only eligible normal support failures if any exist; sterile fixtures always contribute zero. Rates divide harmful by certified, unresolved numerical by accepted, and certified by total; zero denominators are undefined. Four thresholds and three weight vectors compare common scenario and latent IDs, status transitions, common-certified estimates and certified overlap. Alternative models require preregistration. No cohort is generated. The legacy adapter's exact point, binary64 representability, unambiguous affected IDs, verified matching scenario and separately validated 1..128-character metadata agree with the accepted schema, including finite optional rho in [-1,1]. N=[1,1], E=[10,10.001] cannot pass.
## C. Sterile fixtures, bounds and verification

FixtureEdgeRecord admits finite binary64 0.9999, with distinct consumer/provider, sorted unique pairs, consumer owned by the SCC and provider internal or declared external. External IDs are sorted and disjoint. Normal sensitivities retain the four-point grid. Primitive abs/intersect take only a, intersection also takes a domain, other operations take a and b. Direct certificate decisions remain sterile. Fixture digests include their discriminator, schema and fixture_only flag; outputs include the input digest. The unsupported result in §7.15 omits the universally required input_record_id and uses an unspecified fixture_id. §2.2 still lists bare “status”, “reason_code” and “draws” on several paths. Two implementations could return different valid-looking witnesses for the same stopped trajectory or rejected mask.

**C1 — insert after §2.2 variant definitions.**

> All fixture objects require schema_version="1.0.0". Inputs/outputs require the declared variant, fixture_only=true and fixture_record_id; every output also requires input_record_id. Reject unknown keys. Use the input discriminator and digest for unsupported output identity; remove unspecified fixture_id. For primitive fixtures return OK/NONE and one result per operation, otherwise the first arithmetic failure reason and null results. Equilibrium/budget outputs on success carry EQUILIBRIUM_CERTIFIED/NONE and n intervals aligned to the digest-bound sorted input IDs; on failure return UNRESOLVED_NUMERICAL with the first applicable §5 arithmetic, unit-bound or budget reason and null enclosures. Counters are strict bounded integers. Budget row identity uses world=fixture, step=0, zero-based SCC processing index, iteration 0 for shortcut/DAG or 1..200 for cyclic sweeps, role in {dag,shortcut,upper,lower,residual} and the charged resource ID, null before any row. Direct certificate uses §5.3 with NONE on success, null certificate when E_lo==0 and null test_decision except on certification. Action output uses the stage-specific availability and reasons of §7.15 with experimental harm_label always null and the certified boolean carried only by test_decision. On explicit sterile zero-exposure trace opt-in permit completed intervention and events without producing a decision. All otherwise unavailable declared fields serialize null. Resource IDs are bounded SAFE_IDs, sorted and unique, edges sorted and unique, shocks and slot vectors aligned to that order, action target a fixture resource.

**C2 — replace §2.2's grouped event and replay-output clauses.** Scaling from one to 1,000 needs two slot-transition groups for a running target, not 1,998 records. The stated key alone does not say whether APPLY_EXOGENOUS_SHOCK is included. Counting it produces up to 1,500 resource/step groups. For genuine action transition events the cap is ample: one target, at most ten original rolling slots, at most one recovery and initiation per slot. No truncation is needed under the following definition.

> Emit only intervention state changes scheduled by the first three event classes of §6. Order groups by step, §6 precedence, resource_id and resulting state; retain service-marker changes separately. Within a group count all changed slots exactly once in ascending slot order. Record step 0..29, event_class from those three literals, resource_id from the input, slot_count 0..1000 and target_state from {INACTIVE,BOOTING,USABLE,FAILED,REMOVED,STOPPED,SCALED_TO_ZERO,DELETED,RUNNING,DEGRADED_RESET}. Service-only markers have slot_count=0. Emit no shock, equilibrium or work records in this sequence. Emit no truncation (truncated=false). One-target rolling generates at most twenty slot groups and a final service reset. Bulk scale, shutdown, delete and start generate only bounded bulk groups and service markers. Reject unexpected excess as a contract error.

> Replay fixtures use only nonsecret test keys and §3 prefix domains, indices and bounded identifiers. Choose and weighted return zero-based indices. Bernoulli uses exact non-bool integers 0<=num<=den<=2^64 and weighted uses positive strict integers with sum<=2^64. A mask-trial op consumes all m slot draws once in slot order and returns their bits, acceptance=(bits are not all one), and cursor before/after. Continue subsequent ops on the same prefix. Use one output per completed op in order, storing its op index, value and counter range; on exhaustion keep the completed prefix and failing op index, final_counter=4096, and reject before hashing another word. On OK the failing index is null. Pin a nonsecret vector with rejected and accepted masks and a singleton choose repeated to reach the boundary. Bound the encoded input and output independently as below. No real root or experimental label enters a fixture.

### Analytical sizes

I counted each object/list, key and scalar once. The 2,090 public subtree includes 50 resource and 98 edge records. Input root contributes 14 outside its children (container, schema/tag pairs, seven nested keys, two latent arrays). Public metadata has **nine** visits (container plus four key/value pairs including schema), versus seven in §8. Other pieces are 21 release, 17 provenance, 50×(17+5×7)=2,600 resource/slot, 98×9=882 edges and 11+50+50+1500=1,611 shocks. Total structural upper bound **7,244**. Detached bytes add their size directly; parsing the public sidecar also consumes traversal work (up to another public tree). With the prior conservative 133 bytes/visit for this fixed ASCII normal profile, 7,244×133+65,536=1,028,988 bytes. Depth 7 is within 32.

Certified outer fields contribute 1+12 scalar key/values, six nested keys and five array keys/containers. The children contribute release 21, replay 17, two worlds 2×53, partition 75, certificate 31, at most 100 resource record copies ×33, and 50 affected IDs across lists. Total **3,629**, depth 4 and at most 482,657 bytes at 133 per visit. These two small deltas are harmless for intake, though OT-07 currently requires lower figures. The accepted parser separately limits each string to 1,024 UTF-8 bytes, aggregate string bytes to 1 MiB and numeric tokens to 128 bytes. These normal profiles use short ASCII IDs and fixed keys and bounded numbers. Normal size is a conservative structural envelope, not evidence a released candidate simultaneously attains every maximum.

| Fixture shape | Independent assessment of input/output envelope |
|---|---|
| Primitive | At most ten operations with two 11-visit intervals each and fixed metadata. Under 400 visits and depth 5 including versioned operation objects. Output has at most ten intervals. With bounded IDs, keys and binary64 numbers this fits 64 KiB. |
| Equilibrium | At most 50 IDs, 98×9 edge visits, 50×11 interval visits and 50 external ID/interval objects (under 900 visits). Below 2,500 plus small envelope, depth under 8. Output 50 intervals. With 128-byte ASCII IDs and 133 bytes/visit fits 400,000 bytes. |
| Direct certificate | Four finite binary64 endpoints; result adds at most one 31-visit certificate, depth under 6. Under 100 visits and 16 KiB for fixed metadata. |
| Action | Resource trees roughly 50×35, edges 882, shocks 1,551, plus bounded action and envelope. 4,500 input visits is plausible under the stable accepted action fields. Output depends on what diagnostics and events include. Even 200 versioned six-field groups cost about 3,000 visits; cap all strings, assign exact result fields (C1/C2), and test the coherent maximum. Depth under 10 for those explicit shapes. A 133-bytes-per-visit bound alone cannot prove an 8,000-visit output fits 800,000 bytes. |
| Replay | One unversioned two-field weighted step with 16 weights costs 1+2+2+16=21 visits. 5,000 steps give **105,000** before the script list, envelope or nested schema versions. Weights can each be 10^18 (sum fits 2^64), producing over **1.5 MB** of digit/comma bytes alone. Even valid pre-exhaustion parsing breaches both hard limits. Nested tuples, rejection evidence, short strings and numeric-token compliance cannot repair those aggregate violations. |
| Budget | Adds one small versioned wrapper to equilibrium, and at most one row record to its result. Depth increases by one. Under 3,000 visits and 400,000 bytes under C1 bounded types. No 50,000-row output trace is specified or needed. |

**C3 — replace §8 fixture estimate and corresponding OT-07 inequalities.**

> Keep up to 5,000 instructions so a compact script can reach exhaustion. Admit a script only when its complete versioned primitive input and the worst-case defined output for that script each fit 100,000 visits, depth 32, 1,024 UTF-8 bytes per string, 1 MiB aggregate string bytes, 128-byte numeric tokens and 1 MiB canonical bytes. Charge each weight and witness individually. Count visits and reserve worst-case output before evaluation, returning an ingress bound error on excess. Limit all prefix and row identifiers to the applicable §3/accepted SAFE_ID vocabulary. For normal input/results use structural upper bounds 7,244 and 3,629 under the present field tables, with a separate charge for sidecar parsing. OT-07 shall test maximum coherent accepted records and one-over-limit records per constraint, including many weighted instructions, compact exhaustion and the complete event summary. Recalculate whenever a field changes.

### Fixture reconciliation

These are mathematical/contract dispositions. “Supported” indicates that the expected scientific behavior follows; all serialized results still depend on the common fixture clauses above.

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
| 23 | Conditional on C2/C3. Law (1/4,3/8,3/8,0) correct; output currently does not identify the rejected trial's consumed cursor interval. |
| 24 | Supported. Scale-up contributes no gross loss; separate primitive fixture encloses 250. |
| 25 | Conditional on B1/C1. Public malformed/index failure and sterile unsupported state/key are distinct. Unchecked models fail at ingress. Unsupported fixture must bind its input digest. |

### Verification plan and approval

| Gate | Assessment |
|---|---|
| OT-01 | Retain exact primitive/reference, display, threshold and charge-boundary cases. Add explicit reducer comparison from A. |
| OT-02 | Sufficient for the scientific cyclic schedule including external providers, stagnation and wide-hull propagation. |
| OT-03 | Add B1 expected index/realization and sidecar length/hash mismatch tests. |
| OT-04 | Preserve paired shock invariance and verify cursor ranges on a rejected full mask under C2. |
| OT-05 | Retain six actions, all states, delays, zero-exposure opt-in and bounded event summaries. Specify included classes under C2. |
| OT-06 | Add a self-rehashed contradictory label/status pair, wrong world, impossible stage/reason and unavailable evidence cases from B2. |
| OT-07 | Revise asserted maxima under C3 and verify maximum coherent serialization during implementation. |
| OT-08 | Assigned record-level F01 and later membership/publication F01 and operational F12 isolation retained. |
| OT-09 | Rate denominators, affected partition, common-latent sensitivity and directed signed/unsigned reducers retained subject to A. |

Keep separate ≥80% aggregate branch coverage per package, ≥90% for applicable new/modified Oracle and research contract modules, assigned oracle_scenario.py hardening, offline lock check, Ruff format/lint, strict mypy, import-linter, packaging isolation and independent fingerprinted native WSL acceptance. These are future implementation gates.

The five scientific decisions and numerical budget tradeoff remain pending Project-Lead approval. Effective 0.2.2, proposed 0.2.3-proposed, proposed/unapplied A001, empty active amendments, pending_prompt_2_mode_b, null benchmark hashes, false production eligibility and disabled execution are preserved by the protected fingerprint and acceptance records. F09 clean-runner reproducibility, global F10, OD-06 before confirmatory work, F01 provenance before Phase 4, F12 runtime isolation and all assigned foundation obligations retain their original gates. Priors, threshold and weights are synthetic choices. Original patent and external mathematical materials remain unavailable. There is no empirical calibration, predictive-validity, novelty or equivalence finding. This review used document arithmetic and byte comparisons only. No implementation, tests, replay, roots or labels were produced.

## Final Git status

```text
 M docs/PROGRESS.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.2.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.3.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.4.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.5.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.6.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.2.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.3.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.4.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.5.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.6.md
?? docs/PHASE_3C_SPECIFICATION_REPORT.md
?? docs/PHASE_3C_V02_CORRECTION_REPORT.md
?? docs/PHASE_3C_V03_CORRECTION_REPORT.md
?? docs/PHASE_3C_V04_CORRECTION_REPORT.md
?? docs/PHASE_3C_V05_CORRECTION_REPORT.md
?? docs/PHASE_3C_V06_CORRECTION_REPORT.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.1.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.2.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.3.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.4.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.5.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.6.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.1.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.2.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.3.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.4.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.5.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.6.md
```
