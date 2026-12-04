# SAFE-TWIN Phase 3C v0.5 independent final closure review

**Primary verdict** `PHASE_3C_SPEC_REQUIRES_REVISION`  
**Date** 2026-12-01

v0.5 restores the random transformations, fixes the pre-division cap, specifies public-only refusal and corrects the lossless legacy eligibility test. Three bounded specification defects remain. The cyclic kernel references a contraction bound it no longer defines and the display branches can emit exactness flags on non-point intervals. The published result projection omits fields that identify an unresolved result and its numerical evidence. Several fixture payloads cannot express their own reference cases, and raw public bytes lack a wire representation compatible with the JSON intake rule. A targeted correction can preserve the model, solver, accepted Phase 3B behavior and both numerical caps. Implementation remains blocked.

## Checkpoint and document integrity

```text
10d99f6d47a902a766d9fb8fe1850be8c602f9a8
count=129 fingerprint=bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3
protected_diff_exit=0
```

The fingerprint used sorted lowercase SHA-256/path rows, LF separators without a trailing LF, Git blob bytes for the authorized progress file and raw working-tree bytes for every other tracked path. The only tracked changes were the two authorized Phase 3C progress lines. The twenty-four expected untracked Phase 3C documents were present, including four historical independent audits outside the tracked fingerprint. The latter were individually hashed. Protected source, research, tests, configuration, dependencies, lockfile, CI, release binding and acceptance records match the checkpoint. All four v0.5 raw digests and all twenty historical raw digests match the reported or previously independently observed values.

| Document | Observed raw SHA-256 |
| --- | --- |
| PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.2.md | `39dafb4fd7595bc10e57c2da4f6838980ed5714435bc5bcebc335e316194e865` |
| PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.3.md | `a9d5e7c5146ba595b2c619c0096047ec4e5abcaf0f1f991425c76223809544b4` |
| PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.4.md | `7edb8ff4012a302461a2430c919cab45fd1e4041867466bd9bc54784df86372a` |
| PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.5.md | `1180d1a0ff8c7ac6ddf2b14825ac4bb78f6fc61e78bb6c74aee7c4e05526d385` |
| PHASE_3C_ORACLE_VERIFICATION_PLAN.md | `764136f48f055014f865f2be40d0f402b93f0f1a37b159a09dc347cca9628d31` |
| PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.2.md | `3868ed2d0a3b189c84dd571f26acad8c05e94aa84e33532a13731ef65165c81f` |
| PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.3.md | `c5bd2992bb3c5c94e4149fe5eb1f7bbd664e7195e364ff64e95a705ed8ebc850` |
| PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.4.md | `570cb076e7f6f99fa557f68264b61100f3b72fe4eac154a90c90368f7ee1cd1c` |
| PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.5.md | `e30759affe7e108911d361014f007e09b379632ed5890e222a90a35668e8b3e2` |
| PHASE_3C_SCIENTIFIC_DECISION_REGISTER.md | `38317bdf47bd2d3f101d6a71b2e6f7d56eea88d4671c538cf314f49d479c8f61` |
| PHASE_3C_SPECIFICATION_REPORT.md | `6c923806207c84856798a2378b62e7ad1572dd758ff63c897709a74e200ec501` |
| PHASE_3C_V02_CORRECTION_REPORT.md | `216af13c8f71d0949e53b8a42047f4efa9fda4249910df70bfe5218c4e7e0741` |
| PHASE_3C_V03_CORRECTION_REPORT.md | `9f17714089647d428f718077fe64e479a79ace43851f0ed6546e63e817ce4401` |
| PHASE_3C_V04_CORRECTION_REPORT.md | `be1cabc14a70a2faf51e08817d22b52e0734a611daa6c2a0477f64be808783f3` |
| PHASE_3C_V05_CORRECTION_REPORT.md | `425f9098fd0f0b56b24ccf554f58e29067af9b4d44173939b835dbd7f28fc08a` |
| SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.1.md | `68df16a237af9da4d06d33cc817fc23755bc5c744072be0360893d0fea7e9f17` |
| SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.2.md | `343ea4d13e199d844801d542b85d425e4555e42d19c5bf8446d375d0f2ce3a55` |
| SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.3.md | `f3f9bcfac6cff8a9f97c99b6a639a561eda94d9541eac5aae9171cd4919006c3` |
| SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.4.md | `6468fc6130188f77fd40b3148c13d4434dcfe7dcc6320e5b5341a24b6a6b2d69` |
| SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.5.md | `7df66a94ad732b6023763067d34c5ee350f7ec6d929cb58d3194e8ede6e8fbba` |
| CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.1.md | `07cb5dc4969f38e13bbf28260706491439b19d60550746b45e70142c0f0f8f5e` |
| CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.2.md | `c5dc1aec2026838341010e04076ed7bff32898c63061ed4b81bb48caa25c9e6c` |
| CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.3.md | `fc933722824e8f6e1c7acd62ba6a620af89977b445f43607527f563916d2ac35` |
| CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.4.md | `86db6f39d99c08137187d47769cf2b761e5d7c81673f16b026a8a12ed75d03fb` |

Effective config `0.2.2`, proposed config `0.2.3-proposed`, A001 `proposed_not_accepted` and unapplied, empty active amendments, Mode B `pending_prompt_2_mode_b`, null benchmark hashes, production eligibility false and execution disabled remain binding. This was a documentation and source-contract review using hand calculations. No projects, generators, replay, Oracle or tests were executed. [Foundation acceptance](../FOUNDATION_ACCEPTANCE_DECISION.md) · [Phase 3B acceptance](../PHASE_3B_ACCEPTANCE_DECISION.md)

## Anti-regression assessment

Compared the actual v0.4 and v0.5 section text against the three corrections requested in the previous independent review, and consulted the v0.3 primitive and replay rules. The exact service-work equations, greatest-equilibrium convention, provider-first SCC traversal, three-sweep structure, no numerical cache, 200 iteration and 50,000 row caps, normal six-action semantics and public/restricted separation remain. Indexed raw admission mirrors accepted generator behavior. The numerical comparison did reveal a removed definition of L_SCC and removed explicit result fields, detailed below. The prior C07, N04 and N05 policy closures stand. In particular, the work count order and trace are still specified in the numerical section and fixture 22, with the per-realization shared scope repeated in the register. Restore the necessary executable details adjacent to the kernel.

## Closure matrix

References are to the v0.5 normative specification unless identified otherwise. Severity is for the remaining defect.

| Finding | Closure | Severity | Evidence and minimum correction |
| --- | --- | --- | --- |
| C01 Numerical certificate | PARTIALLY_CLOSED | HIGH | §§5.1–5.2 restore sign-correct primitives and endpoint maps, but §5.2 uses an undefined L_SCC and does not advance the old vectors explicitly. Restore v0.4's conservative bound, shortcut return and rejection handling, and pin vector handoff. |
| C02 Work/consequence | PARTIALLY_CLOSED | HIGH | §§4–5.3 correct the service-work equations and quotient cap. §5.3's exactness flags can contradict display endpoints, and §7 does not yet define all decision revalidation paths. Emit consistent point intervals/flags and bind the exact policy on every applicable result. |
| C03 Replay | PARTIALLY_CLOSED | HIGH | §3 draw semantics and deterministic replay authentication are restored. §§2.1, 7 still need a consistent wire envelope and explicit identity comparisons to the authenticated record/context. The trusted comparison mechanism itself is adequate. |
| C04 Action semantics | CLOSED | None remaining | §§2.2, 6 resolve the zero-delay timing conflict by positive start/provision and allow zero drain. Normal transitions, stopped slots and stable slot semantics are coherent. Fixture field completeness belongs to N02. |
| C05 Research contracts | PARTIALLY_CLOSED | HIGH | §7 items 10, 14–16 and digest projections contain real definitions, but lack checked flags, a full status payload table, result inclusion of numerical failure evidence and exact fixture fields. Restore those contracts without changing public models. |
| C06 Diagnostics/ledger | PARTIALLY_CLOSED | MEDIUM | §§5.3, 7 and 9 fix E/N order, signed field types and Stage 1/4 ledger categories. Restore the removed signed/per-resource reduction, affect-class rules and rate/sensitivity definitions by explicit incorporation or a short table. |
| C07 Isolation | CLOSED | None remaining | §§1–2 and OT-08 preserve the public/restricted dataflow and fixture isolation intent. Assigned F01 and F12 evidence remains due. |
| N01 Exact zero and threshold fixture | PARTIALLY_CLOSED | HIGH | §5.1 proves zero weight/sum and §10 correctly separates #16/#19. §5.3 still labels widened display as exact at zero or one. Define one shared construction/read display and validate flags. |
| N02 Admission/fixture envelope | PARTIALLY_CLOSED | HIGH | §2.1 authenticates indexed raw public membership. §§2.2, 7 fail to define a wire carriage and some exact fixture shapes. Fixture #9 is inadmissible under the declared sensitivity enum. Use fixture-specific bounded records and pin intake limits. |
| N03 Status staging | PARTIALLY_CLOSED | HIGH | §7 enumerates eight stages and correctly separates early exposure stops and refusal. Stage 4 auxiliary errors, variant presence/digest scope and exact evidence checks are underspecified. Add a field and reason table for each stage. |
| N04 Work accounting policy | CLOSED | None remaining | §5.2, register budget row and §10 #22 preserve sweeps, cutoff, scope and no-cache policy. Restore omitted numerical dependencies under C01 to make the trace executable. |
| N05 UPDATE saturation | CLOSED | None remaining | §6 correctly retains baseline saturation for nondecreasing factors, post-update saturation for the decreasing case and separate consumer effects. |

## Group A — Numerical certification

### Primitive cases, equations and arithmetic

The frozen node/edge universe and common offered demand define a paired service-work estimand. The original per-replica rate is C/(r+1), effective capacity applies the factor, efficiency, shock and usable count, and b clips the capacity fraction to one. Served rate is min(D,C_eff g). It carries capacity once and is multiplied by one second to obtain work. Structural zero bypasses division. Zero demand has no effect on b and gives zero work. The attenuation factor is monotone in provider availability and antitone in sensitivity on the unit cube. The optimistic greatest fixed point follows by descending exact iteration from b, and the provider-first DAG pass consists of one interval row per singleton without a self-loop. [Tarski's theorem](https://msp.org/pjm/1955/5-2/pjm-v5-n2-p11-p.pdf)

The restored §5.1 table passes the required sign and numeric cases under its finite binary64 assumptions.

| Required case | Independent result |
| --- | --- |
| [1,2]−[3,4] | Crossed endpoints 1−4 and 2−3 produce [down(−3),up(−1)], a sound enclosure. |
| abs([-2,1]) | Zero crossing yields [0,2]. |
| Finite weight × proved zero | The absorbing zero branch returns [0,0] and z=true. Adding such terms from the empty proved zero makes all-zero exposure exact. |
| Positive result rounds to zero | Multiplication/division widen unless proved otherwise. Gradual underflow and a known nonnegative clamp retain possible positive subnormal magnitude. A rounded zero alone proves no equality. |
| Wholly nonpositive W0−W1 | If the certified upper difference is ≤0, the gross positive part is exactly zero. The explicit short-circuit handles fixture 12. |
| Division and nonfinite rules | Four-corner positive-denominator division is sound; c≤0 cannot be divided. Use a specified reason rather than bare UNRESOLVED, and distinguish a symbolic +∞ domain boundary from an illegal nonfinite interval operand. Nonfinite generated endpoints fail closed. |

Sign-aware min/max and intersection preserve containment, but all flags must refer to the final validated interval. §7 item 10 removed v0.4's implications z⇒lo=hi=0 and o⇒lo=hi=1. A direct fixture can otherwise supply [0,0.8] with o=true; under the internal shortcut, a provider flagged one passes exactly-one evidence even though its upper bound is below one. Require these implications and mutual exclusivity on input and output, and distinguish mathematical proof from a rounded point. Preserve proved point flags through valid intersections. Define finite exact scalar lifts of 0 and 1, including fixture-injected b=1 and internal endpoint values, so two implementations take the same shortcuts. [Python nextafter](https://docs.python.org/3.11/library/math.html#math.nextafter)

### Cyclic kernel

The written lower and upper endpoint maps now use the correct b_lo/s_hi/ext_a_lo and b_hi/s_lo/ext_a_hi, respectively, with internal trial values fixed during each synchronous sweep. For the shortcut, positive-s internal neighbors use exact b_j=1, external neighbors must have finalized lower endpoint 1 and b=0 rows are exact directly. External [0.8,1] cannot certify exact one. Return the proved b interval immediately when all rows pass, as v0.4 explicitly did.

The contraction scan is missing. §5.2 uses `one_minus_L_lo = down(1.0 - L_SCC)` but contains no definition of L_SCC elsewhere. Restore v0.4 §5.1's upward maximum of b_i,hi times maximum internal s_ij,hi per row, with zero for no internal edge. The minimum of edge factors changes by at most the largest internal change. For a residual enclosure at x_new, e≤R+Le then yields a sound rho when the downward denominator is positive. Upward division and directed lower subtraction bound e and the lower endpoint. Using an underestimated L can be unsound. For x=1 and F(x)=.05+.9x, the residual is .05 and the true fixed point is .5. Substituting L=0 falsely certifies .95 as a lower bound. The numerical constants are illustrative exact rationals. No alternative solver is needed.

Explicitly assign u_old←u_new and x_old←x_new after each unsuccessful early stop. Otherwise “old” can mean initial or prior sweep values. Require synchronous role order and the check that l_cert≤u_new before propagation. The lower trial is only a residual probe, with certified lower bounds formed separately. The upper min with previous upper endpoint is sound by monotonicity. The exact Fraction cutoff of 10^-10 is clear. At 200 propagate a valid wide enclosure rather than treating lack of narrowness as arithmetic failure. The rounded-stagnation regression still has a useful test: at x=1−2^-53, s=1−2^-20, the exact residual of (1−s)+sx is 2^-73 although ordinary rounded evaluation can equal x.

Fixture 22 retains the 10-row trace with the restored bound and handoff. F(.5,1)=(.5,.75), so shortcut fails; after the first lower trial the residual is near 1/16, with L upward around 1/2, and the early stop fails. Rows 1–2 are shortcut, 3–4 upper, 5–6 trial, 7–8 residual, 9–10 iteration-two upper, and row 11 is refused before evaluation. Last charged row is the larger-ID node in that upper sweep. Charge once before each row, across both worlds and 30 steps for each scenario/realization. Allow 49,999 and 50,000; attempted 50,001 reports 50,000, retaining only a fully completed baseline if available. The existing caps are an explicit tradeoff, and unresolved results are acceptable. No measured rate follows.

### Consequence, cap and reduction

For nonnegative W0,W1, max(0,W0−W1)≤W0. Positive criticality weights therefore give 0≤N≤E. Restore the literal low/medium/high/critical map 1/2/4/8, weighted exposure formula, baseline/shortfall formulas and three exposure branches in the normative composition section. The current text gives E/N ordering and the register gives weight values, but several reducers and the zero/uncertain exposure predicates were removed from the normative section. Define E as ordered sum of weighted baseline work, N as one directed addition of the reported weighted target and non-target partitions, and retain the recognized nonnegative domain clamps. Use independently validated E_hi=0 for exact zero and E_lo=0<E_hi for unresolved denominator. Only positive E_lo permits a normalized decision.

The upper quotient is capped first when N_hi≥E_lo. Otherwise the nonnegative operand ratio is <1, so upward division stays finite. For the lower, E_hi>0 and validation enforces q_lo≤q_hi≤1 before any display division, hence N_lo/E_hi∈[0,1]. The worked case N=[0,1], E=[2^-1074,1] now correctly has exact and displayed [0,1], an upper cap without division, and WIDTH_AND_THRESHOLD_FAILED. Fraction computes exact dyadic conversions of input floats and exact 1/20 and 1/10,000 comparisons. The decisive label is the exact certificate, even if display crosses the threshold. [Python Fraction](https://docs.python.org/3.11/library/fractions.html)

The remaining §5.3 display defect has two simple cases. With N=E=[1,1], upper becomes 1 with o=true, but the lower ordinarily becomes prev(1). With proved N=[0,0], E=[1,1], lower is 0 with z=true and upper becomes nextafter(0,+∞). Both are sound widened displays with false flags, or exact point displays with true flags. Define a shared function that returns the exact point where proved, otherwise a widened interval with consistent flags. Use that same function on construction and read. Preserve the width and reason precedence even when the display encloses the threshold. The widened trajectory in #16 fails exact harmful and non-harmful checks. The exact unit endpoints in #19 prove harmful equality.

For identity, compare D, exact capacity inputs, structural stopped/deleted condition, and each reachable positive-s provider's exact inputs and relevant edges. The proposed tuple plus identical exact provider subsystem proves equality when the structural gate also agrees. Clarify that matching availability bounds is insufficient and how structural status enters the proof. Extra BOOTING slots that contribute nothing can leave usable count and effective capacity unchanged, as in #18e. §5.3 now aligns the primary E and N partition order on (resource_id, step). Keep structural proof separate from evaluation caching. §7 fixes offered work as an interval, but the rule to sum it and each completed/shortfall/signed field in that order is missing. Restore the short reducer table in Group C.

## Group B — Replay transforms, wire records and cross-validation

### B1. Indexed replay

The exact transforms are restored. An accepted 64-bit word returns word mod m after rejecting words at or above 2^64−(2^64 mod m). The accepted region contains equally many words for each residue. The weighted choice takes the first cumulative total strictly greater than its draw. Cumulatives 15,40,70,100 send draw 15 to the second item 0.50. Bernoulli endpoints consume zero and return their defined bool; others compare against the exact numerator. Singleton choose consumes one. Occurrence and conditional shock intensity share one prefix stream. Rejected all-ones degraded masks consume each slot draw in order before restarting the same cursor. With m slots and k<m ones, conditioning divides (3/5)^k(2/5)^(m−k) by 1−(3/5)^m, leaving m=2 masses (1/4,3/8,3/8,0). Fixed indexed draws remain paired only within the same action-bearing scenario. Running primary uses no draw, and attempted counter 4096 fails before hashing. The keyed namespace, priors and secure root custody are preserved. No root was generated.

### B2. Canonical records and admission

Strict/frozen/extra-forbid research contracts, explicit schema_version, CPython 3.11.18 numeric rendering, UTF-8 without BOM, sorted keys, compact separators, unescaped valid Unicode, duplicate rejection and positive-zero normalization are suitable. Normal public JSONL retains one final LF; research canonical records use no final LF. Source indexed verification recomputes the admitted candidate and compares its canonical record. The required raw equality adds protection against alternate spellings. The 5–50 resource / min(98,2n−2) edge profile, stable r 0–4 / target max 10, nominal traffic, 30-step horizon and true cascading match accepted source. Exact START/STOP float grids, bool fields, scale int grid and float-only UPDATE stay aligned. [Accepted serializer and verifier](../../research/src/safe_twin_research/scenarios/serialization.py) · [Accepted action generation](../../research/src/safe_twin_research/scenarios/actions.py)

The remaining raw-carriage conflict is concrete. `RawPublicRecordEnvelope.raw_jsonl_bytes` is bytes inside a research model required to support ordinary canonical JSON and accepted bounded primitive intake. Python json.dumps has no default bytes encoder, and the accepted bounded primitive walker rejects bytes as a nested value. Turning it into JSON text is a different wire type, with escaped quotes and the terminal LF, and may hit the generic 1,024-byte string limit. Specify separate length-checked raw-byte carriage outside research JSON with a detached checked identity, or one explicit bounded transport encoding and decode-before-replay rule. Count all pieces jointly, retain exact accepted raw byte equality, and preserve the existing public APIs. Do not accept preconstructed models across ingress. State how safe primitive arrays/enums are revalidated into tuples/enums without allowing wrong primitive types. [Python JSON type mapping](https://docs.python.org/3.11/library/json.html#json.JSONEncoder) · [Accepted bounded primitive intake](../../research/src/safe_twin_research/scenarios/intake.py)

### B3. Acyclic digest projections and provenance

The shock and latent preimages are now explicit and can be acyclic. First hash type/version, resource IDs, 30 steps and actual values without the shock digest. Then hash release binding, replay context, ordered latent nodes/edges and selected shock representation without the latent self-digest. Require both stored shock digests equal to the recomputation. Make explicit whether the nested shock model serialization in `shock_tensor` carries its digest (a viable choice) and whether projection-only tags are included. Compare exact validated canonical latent bytes, including the ordered tensor, with deterministic replay under the trusted context. Rehashing modified latent fields cannot satisfy this equality. Require index agreement across envelope, trusted requested member and release binding, nested public record equality, and verified scenario/environment/action, config/profile/lock/generator, realization/version and root ID equalities. A root ID or ordinary hash does not authenticate a record.

The result projection is still incomplete. §7 item 15 names `failure_stage`, `partial_diagnostics` and `certificate_endpoints` on numerical unresolved results. §7 B3.3 lists `diagnostics`, `certificate` and `reason_code`, but omits those unresolved keys. Under an allowlist interpretation, two otherwise identical consequence failures that differ in endpoint evidence can hash identically without those fields being protected. Under a whole-result interpretation they hash differently. Specify canonical tagged variant bytes with all fields for that variant and removal of only its top-level result hash. Require exact validated latent digest and release binding in every post-replay normal result including zero, uncertain denominator and unresolved. Refusal avoids replay and carries no claim of successful validation. Replay errors carry no validated latent result or label. For fixtures define typed input/output preimages with self-exclusion and bind output to the input digest, under separate discriminators. An unspecified `fixture_record_id` exclusion cannot supply those fields by itself.

### B4. Certificate binding

§7 item 14 now expressly rejects a certificate N=[100,100], E=[100,100] attached to partition loss [0,0] and exposure [100,100]. The directed partition sum is zero even if the individual certificate would otherwise classify harmful. This closes that precise attack on certified outputs. The cross-validator must live at the parent result or take authenticated context because the certificate model alone has no world or diagnostic fields. Item 15's unresolved `certificate_endpoints` need an equivalent conditional rule. Require endpoints only when valid N and completed E are available, derive them from the same summaries, and recompute policy constants, exact range, width, decision and safe displayed interval. Match certified status and bool to the recomputed label, and require unresolved reason to match the exact failed check or the prior numerical-stage reason. This verifies record consistency. Numerical coverage and independent reference agreement remain later evidence of correct execution.

## Group C — Fixture, evaluation and research contracts

### C1–C2. Six sterile fixture variants and actions

A fixture has fixture_only=true on input and output and is excluded from pool and production evidence. The wire fields and currently admissible ranges still do not define the following complete unions.

| §2.2 variant | What is closed and what still prevents a deterministic bounded record |
| --- | --- |
| Primitive arithmetic | Bounded 1–10 operations. Specify whether b is required for each op or null for abs; type and bind the domain for intersect and the output presence/reason on a failed op. Reuse the exact interval flags validator. |
| Direct equilibrium | IDs, node intervals and external interval list have finite cardinalities. Both equilibrium and action fixtures still use normal LatentEdgeRecord whose sensitivity grid is {0.25,0.50,0.75,1.0}. #9 requires 0.9999. Define a fixture-only finite sensitivity field in [0,1], edge ownership/uniqueness, and membership rules for attached external providers. Bind sorted output enclosures to node IDs and require harm_label null. |
| Direct certificate | Four finite ordered endpoint fields and sterile test_decision are useful. Specify why valid or absent certificate/decision depends on each status, and include explicit reason_code so the combined failure test can be verified in the serialized result. |
| Action trajectory | Positive start/provision, zero drain, typed action and n×30 shocks solve the main timing problem. Define TransitionEventSummary fields, finite ID/slot/step/event bounds and how ≤100 records summarizes larger modeled runs. For scale 1→1000 with all new slots at one instant, per-slot initiation alone would exceed 100. A deterministic event class/step/count summary works. Pin slot count/order, stopped=all INACTIVE, graph membership, per-status outputs and exact indication for a zero-exposure trace. Use a sterile test decision or a clearly non-release tagged bool whose export is forbidden. |
| Replay cursor | Fixed nonsecret hex key, bounded script count and output intent are present. ReplayDrawStep still says “bounded args” with no typed per-op fields, limits or output cardinality. #23 uses conditional mask trials, but the four listed ops do not by themselves specify an m-slot trial/retry with known words or expected outputs. Define a bounded reference script/witness and choose/weighted argument length, types and bounds. |
| Budget counter | Reusing bounded equilibrium plus test_w_max suffices for input once its graph is fixed. Type status and optional rows and include iteration/SCC or an unambiguous meaning for the last-row identifier. For #22 the witness is iteration 2 upper sweep, largest fixture node ID. |

All six require explicit input/output schema keys, finite member constraints, mutually exclusive variant/status patterns and tagged digest projections. The remaining fixes add no fixture algorithms. Reuse accepted normal Model validation where it fits without changing it. Stage/fixture reason metadata and reason strings must have explicit bounds.

Normal action behavior remains coherent. START releases stopped initialization at successful completion and restores FAILED plus delta on degraded repair even with one healthy slot. STOP at zero drain or force shuts down immediately preserving configured count. Restart rolls in stable slot order, recovers before next boot, and finishes with delta=1 and no extra boot. Scale removes highest IDs, preserves original per-slot capacity, distinguishes zero fleet and keeps stopped positive scaling inactive. UPDATE and DELETE preserve the reviewed conditions. The action fixtures now require positive integer boot/provision delays and keep zero drain; t=29 is integrated and t≥30 is excluded. Spell out if stopped plus scaled-to-zero markers may coexist, so traces remain deterministic. In #11 and #18a explicitly set include_intervention_trace_on_zero_exposure=true to obtain the required traces while keeping the normal early-return contract.

### C3–C4. Eight stages and payload availability

The eight stages are now named and ordered correctly. Stage 1 must first bound the entire external transport and check exact public membership; a structurally valid but incorrect auxiliary replay payload should not be semantically validated before public refusal. State which bounded envelope/header checks occur in stage 1, which auxiliary bytes may be carried opaquely beyond refusal and exactly how malformed auxiliary payloads at stage 4 map to replay codes. The current text calls Stage 4 failures replay_failed but only gives exhausted, mismatch and untrusted-root codes. One acceptable definition classifies bounded but invalid typed latent input as a specific replay mismatch reason. This is separate from public/transport errors at stage 1. Each failure must have one ledger leaf.

| Result path | Required invariant and written contract gap |
| --- | --- |
| INVALID_INPUT | Typed ingress error, no fabricated IDs. Define exact code, stage/allowed reason and bounded body. |
| UNSUPPORTED_INPUT | Sterile only. No completed worlds or provenance presented as authenticated release. Specify required fixture tag/status and unavailable fields. |
| REFUSED_POLICY | Stage 3 uses public identity alone, no trusted replay access or worlds. Define exact refusal reason and whether unused fields are absent or null. |
| Operational replay error | Stage 4 produces typed failure and no validated latent digest, world or label. Define when trusted-context absence and auxiliary replay validation use their codes and fields. |
| ZERO_BASELINE_EXPOSURE | Stage 6 requires a completed baseline and E_hi=0; intervention/certificate unavailable, no label. Require exact release/replay binding and result hash. |
| UNRESOLVED_DENOMINATOR | Completed baseline has E_lo=0<E_hi; same early stop and binding, no ratio or label. |
| Baseline numerical failure | No completed world. No uncomputed exposure or fake zero. Typed reason, row count and validated latent provenance. |
| Intervention numerical failure | May retain the completed baseline, but no completed intervention. Partial diagnostics have their own bounded shape or are absent. |
| Consequence numerical failure | Both completed worlds; no bool. State when endpoint evidence may be present and validate it when present. Persist failure stage, reason and that evidence in result hash. |
| Certified harmful/non-harmful | Both completed worlds, full typed diagnostics, exact release/replay binding, matching certificate/status bool and result hash. |

The status names and high-level state distinctions exist. §7 item 15 is not a complete tagged field table. Compared to v0.4, it removes types/null semantics for affect lists, counters, error metadata, reason enums and several provenance/summaries. For example “full summaries/diagnostics/certificate” does not define whether an empty possibly-affected list is mandatory in canonical bytes. Pin field names, types, tags, required/null/omitted behavior and reason precedence for every variant. Preserve per-resource IDs and criticality equality to authenticated V and never conflate partial and completed worlds. Bind reason/diagnostic availability and immutable serialization to the same validated object.

### C5–C6. Diagnostics, ledger and legacy

The signed weighted and unweighted types and interval total offered work are improvements. Define each signed term as W0−W1, multiply by w only for weighted signed loss, and accumulate with the same left-to-right (resource_id, step) order as gross, exposure and completed/offered totals. Shortfall is a separate absolute nonnegative interval. Preserve empty exact zeros. Define definite when gross lower>0, possible when lower=0<upper, confirmed unaffected when upper=0. Validate the disjoint, sorted partition of V only when total certified coverage exists. Affected and critical subset membership and criticality must agree with authenticated public resources. Uncomputed resources get no affected class.

The nine-leaf / four-aggregate tree and Stage 1 vs 4 provenance split are now explicit. Unsupported normally remains zero after narrow admission. Fixture data stay outside the ledger. Restore v0.4 §9's exact harmful-among-certified, numerical-over-accepted and certification-over-total rates (undefined on zero denominators), the four threshold and three weighting variants, common latent/ID sensitivity, status transitions, certified subset overlap and the alternative-model preregistration gate. v0.5 §9 explicitly incorporates only the count tree. OT-09 and the decision register refer to other rules but do not supply them. Keep OD-06 deferred.

Legacy eligibility itself closes the exact numerator loophole. For N=[1,1], E=[10,10.001], the rational lower and upper differ despite a narrow harmful classification, so no conversion. For exact q, round-trip Fraction(float(q))==q is a valid binary64 representability proof. Require no possible affected IDs, and pass separately validated matching EngineScenario and supplied stratum/cohort metadata. In actual OracleScenario, sampling_stratum and cohort are 1–128 characters, and rho is None or a finite number within [-1,1]. Preserve source validation and map the proved definite IDs into affected_resource_ids. No cohort generation belongs to this phase. [Legacy OracleScenario](../../research/src/safe_twin_research/contracts/oracle_scenario.py)

### C7. Independent analytical size bounds

Count exactly one visit per container, key and value under the accepted walker. The previously verified public shape at n=50, edges=98 is 50×27+98×7+54=2,090 visits. Public release/replay are 21+17. Latent resources include 250 slot objects and are 50×(17+5×7)=2,600; latent edges are 98×9=882; shocks are 11+50 IDs+50 row containers+1,500 floats=1,611. v0.4's outer/container contribution is 13. If public bytes are carried as one checked leaf under RawPublicRecordEnvelope, the 7 envelope visits are joined by **one outer raw_public key**, giving 13+8 total outer/carriage increment over the prior total. The resulting bookkeeping count is **7,242** (relative to 7,234), not 7,241. If raw bytes are carried out of band, recount that chosen transport and charge its raw length to the joint budget. One visit is immaterial to the 100,000 cap.

For the v0.4 full result shape including nested schema versions, the verified illustrative 3,595 visits become 3,627 when the two offered-work scalars become intervals (+20) and the signed field is added (+12). This includes two arrays containing up to 100 copies total of per-resource/critical records, plus up to 50 combined affected IDs. The calculation is valid for that restored shape. §7 item 15's present shorthand does not establish a definitive upper bound for the actual serialized union. Any added version tags or fields need to be counted explicitly. Use conservative analytical targets and later validate actual maximum coherent records.

Release nesting fits depth 7 and the restored result tree fits depth 4, both within depth 32. With admitted ASCII IDs, release strings, fixed keys, finite binary64 tokens (<32 ASCII bytes for the pinned renderer) and a coarse 133 bytes per ordinary visit, the normal input tree is <964 KiB in a conservative calculation, and the result <483,000 bytes. More precisely 7,242×133=963,186 bytes before the separately bounded raw line; adding 65,536 raw bytes gives 1,028,722 bytes, beneath 1,048,576. That arithmetic is valid for a checked raw byte sidecar with the stated per-visit overestimate. It does not prove a JSON-escaped/base64 carriage fits, because such carriage changes the length and per-string applicability. For the specifically accepted raw line a separate loose structural bound is 50×512 +98×128 +2,000 <41,000 bytes, using the fixed resource fields, two small features, res-nnnn IDs, 36-character environment ID, action grids, digest lengths and fixed metadata. Thus 65,536 is comfortably above the legitimate raw line bound. Preserve independent aggregate string, per-string 1,024 bytes, numeric token 128 bytes, depth, visit and raw/canonical byte limits at intake. Account explicitly for the raw-byte field. [Accepted canonical intake](../../research/src/safe_twin_research/scenarios/intake.py)

For action trajectories, the listed resource fields (including one schema version plus up to ten slot strings) allow about 50×35 visits. Edge trees add up to 882, shocks 1,551, so ~4,183 before action and envelope. The 4,500 estimate may fit a concrete compact input, but the action result's 5,800 is not independently derivable without an event summary schema. The 5,000-step replay script also defeats §8's claim that action trajectory is the largest fixture. Even a small object per scripted op with an op and one scalar arg costs at least 5 visits, over 25,000 for that array. The upper bound depends on the missing bounded per-op arguments. Bound argument arrays/strings and require aggregate primitive preflight before tuple/model construction. Do not require the false 4,500 maximum of every fixture. These counting corrections do not by themselves make legitimate records unsafe.

## All 30 fixture dispositions

These are hand-derived reference values. Finite expectations assume the noted missing kernel and contract rules are restored. All fixture decisions are sterile.

| Fixture | Exact mathematical result | Finite outcome and label availability |
| --- | --- | --- |
| 1 | W0=2,400, W1=0, N=E=4,800, c=1. | Narrow enclosing interval near 1, harmful test decision. A singleton requires proof. |
| 2 | Stopped target gives W0=W1=0 and E=0 despite D=80. | Proved zero exposure, no label, skip intervention in normal flow. |
| 3 | C=D=0 gives zero work/exposure without dividing by C. | Proved zero exposure, no label. |
| 4 | Unit-sensitive consumer and provider both lose 3,000. N=E=6,000. | Narrow DAG interval, harmful test decision. |
| 5 | a=(7/8,3/4,1/2,0). N=5,625, E=12,000, c=15/32. | Narrow outward DAG interval, harmful test decision. |
| 6 | N=3,000, E=9,000, c=1/3. | Non-singleton outward enclosure, harmful test decision. |
| 7 | Consumer attenuation 3/4. N=3,750, E=6,000, c=5/8. | Narrow outward enclosure, harmful test decision. |
| 8 | Reciprocal unit sensitivities with b=(.5,1) give unique (0,0); F(b)=(.5,.5). | Restored L bound gives nonpositive denominator and UNIT_BOUND_SCC, no label. |
| 9 | Injected b=(1,1), s=stored 0.9999, greatest point (1,1). Residual at (.5,.5)=(1−s)/2, error .5. | Shortcut would give exact [1,1]^2 and no label. Current LatentEdgeRecord rejects the input sensitivity. |
| 10 | Every (x,x) is fixed in the unit case, greatest (1,1). | Exact shortcut using validated point-one flags, equilibrium only and no label. |
| 11 | Work after START is 50 at step 5 plus 2,400 later. W1=2,450, E=0. | Proved zero exposure, no label and separate opted-in fixture intervention trace. |
| 12 | W0=3,000, W1=3,750, N=0, signed net −750. | Upper difference per step <0 proves exact zero gross. Non-harmful test decision; display flag fix applies. |
| 13 | All stopped or all demand zero with no dependencies gives E=0. | Exact zero carried through weight/sum; no label. |
| 14 | Unchanged isolated non-target, weighted target=6,000, non-target=0, E=9,000, c=2/3. | Proved identity gives exact zero non-target; narrow harmful test decision. |
| 15 | Provider demand zero, target loss zero, consumer loses 3,000 work and c=1. | Consumer definitely affected. Narrow harmful test decision. Set low weight explicitly if asserting weighted N=E=3,000. |
| 16 | Exact 3,000/60,000=1/20. Directed weighted sums widen. | Exact inequalities do not prove either label; THRESHOLD_STRADDLE, no label. |
| 17 | E=[1,1] gives the two exact endpoint pairs from N. Both straddle; only the wider exceeds width. | Narrow THRESHOLD_STRADDLE, wide WIDTH_AND_THRESHOLD_FAILED. No bool. |
| 18a | Timeout 30 or 5 gives W1=2,000, timeout 1 gives zero; baseline E=0. | Proved zero exposure/no label; traces require explicit fixture opt-in. |
| 18b | Work 2,400 vs 400, weighted N=4,000 and E=4,800, c=5/6. | Narrow harmful test decision. |
| 18c | One slot out for five steps. N=800, E=4,800, c=1/6. | Both rolling modes match, harmful test decision. |
| 18d | One 50-rate slot out for each step 0–9 and both restored at 10. W1=2,500, N=500, E=3,000. | Narrow around 1/6, harmful test decision. |
| 18e | Rates 100 then 125 from step 5, W1=3,625 vs 3,000, N=0. | Equal exact work before provisioning (same usable count and local inputs), strict improvement after it. Non-harmful test decision and exact gross zero with consistent flags. |
| 18f | Critical false and low-with-dependent false refuse. Healthy low isolated false and confirmed full-sensitivity deletion both lose all modeled work. | Two refusals with no intervention/label. Other two harmful test decisions, c=1 encompassed. |
| 19 | Direct endpoints prove 20×3,000=60,000. | Exact certificate marks test_decision=true despite possible crossing float display. No released label. |
| 20 | External lower e gives ((1+e)/2,(3+e)/4), upper (1,1). At e=stored 0.8 use the stored float's exact rational value. | Wide true hull prevents early stop at tolerance. At K=200 sound bounds propagate, no harm label. Requires expressible external edge and restored L/handoff. |
| 21 | N=[0,10], E=[0,100] cannot certify positive exposure. | UNRESOLVED_DENOMINATOR, no quotient/label. |
| 22 | Mixed b reciprocal half-sensitivity gives initial first residual of order 1/16 and cannot stop after first sweep cycle. | Ten charged rows and attempt 11 rejected. BUDGET_EXHAUSTED, no label. Exact last role/row detailed under Group A. |
| 23 | Degraded m=2 has conditional mass (1/4,3/8,3/8,0). | All-ones consumes a full trial, cursor resumes, counter 4096 fails before hashing. No label. Complete the sterile reference script/witness shape. |
| 24 | (a) Five healthy slots scale to ten, capacity 100→200, positive exposure, no gross loss. (b) 1.25×2×100=250. | (a) Narrow non-harmful test decision with positive provision delay. (b) Arithmetic enclosure containing 250, no label. |
| 25 | Unauthenticated/out-of-profile indexed and unchecked typed model cases fail ingress; well-formed unsupported fixture is distinct. | INVALID_INPUT vs UNSUPPORTED_INPUT, with no label. |

## OT-01–OT-09 assessment

| Item | Future acceptance test disposition |
| --- | --- |
| OT-01 | Arithmetic, underflow, zero, cap and threshold tests are measurable. Add invalid flag input and exact-zero/one display–flag consistency, and pin all typed arithmetic failure reasons. |
| OT-02 | Provider-order, shortcut, rounded stagnation and fixed sweeps are appropriate. Verify restored L upper-bound formula, handoff and sound 200-iteration propagation; ensure fixture 9 is actually admitted. |
| OT-03 | Restored modulo/cumulative transforms and tamper checks are measurable. Bind full versioned projection, exact trusted context equalities and validated raw-byte carriage. |
| OT-04 | Conditional law and paired indexing are measurable independently of statistical testing. Complete the fixture 23 reference script and consumption witnesses. |
| OT-05 | Grid/state tests, positive fixture delays, stopped initialization, all four DELETE cases and split #24 are appropriate. Specify deterministic trace compression and explicit zero-exposure trace opt-in. |
| OT-06 | Correct certificate mismatch and legacy counterexamples. Test exact field/reason tables and unresolved evidence cross-binding after restoration. Refusal must avoid replay and both worlds. |
| OT-07 | Replace fixed 7,241 and unsupported fixture maxima with the bounds from the finalized wire/variant tables. Retain maximum coherent round-trip, all digest tampering, raw LF, schema version and primitive preflight checks. |
| OT-08 | Preserve import isolation, public invariance and distinct F01 membership/ordering/publication and F12 runtime evidence gates. |
| OT-09 | Restore exact reducers, rates and sensitivity definitions first, then test them and the disjoint affected sets and distinct invalid/replay_failed routing. |

Preserve ≥80% aggregate branch coverage separately per package and ≥90% for applicable new or modified Oracle/research contract modules, including assigned Oracle hardening. Keep offline lock validation, Ruff, strict mypy, import-linter, packaging isolation and independently fingerprinted native WSL acceptance. No acceptance test or solver demonstration was executed.

## Smallest remaining correction set and approval readiness

1. Restore the removed L_SCC formula, shortcut output and vector handoff. Validate interval flags and make display endpoints/flags consistent in one read/write function. Reinsert the small omitted exposure, signed and diagnostics reduction definitions. Preserve the fixed sweep budget and current solver.
2. Choose exact bounded raw-byte carriage and checked identity equalities, bind every canonical tagged normal result field except its own hash, and apply certificate-to-result validation to certified and unresolved consequence evidence. Make stage 1 versus stage 4 typed failures and payload presence explicit.
3. Complete the six fixture contracts with bounded typed fields and hash projections, including the off-grid equilibrium edge, deterministic event-summary and replay-script shapes. Correct the affected fixture rows and analytical visit estimates. The one-visit input discrepancy alone is a documentation correction.

The verified v0.5 digest set is not ready for Project-Lead approval. Preserve separate approval decisions for OD-04, OD-07, OD-08, OD-09, OD-10 and the numerical unresolved-outcome tradeoff in any corrected digest-bound register. Specification readiness, Project-Lead scientific approval, implementation authorization and empirical validation are distinct gates. No required change calls for a new solver, exact accumulation, higher numerical budgets or production contract edits.

One-second synthetic work units, optimistic greatest equilibrium, attenuation/latent priors and threshold/weights remain proposed scientific choices. The original patent and mathematical materials are unavailable. No empirical calibration, novelty, predictive performance or original-model equivalence is inferred. Retain F09, global F10, OD-06, F01, F12 and all assigned foundation obligations. Phase 4 remains blocked.

## Final Git status

```text
 M docs/PROGRESS.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.2.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.3.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.4.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.5.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.2.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.3.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.4.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.5.md
?? docs/PHASE_3C_SPECIFICATION_REPORT.md
?? docs/PHASE_3C_V02_CORRECTION_REPORT.md
?? docs/PHASE_3C_V03_CORRECTION_REPORT.md
?? docs/PHASE_3C_V04_CORRECTION_REPORT.md
?? docs/PHASE_3C_V05_CORRECTION_REPORT.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.1.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.2.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.3.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.4.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.5.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.1.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.2.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.3.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.4.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.5.md
```
