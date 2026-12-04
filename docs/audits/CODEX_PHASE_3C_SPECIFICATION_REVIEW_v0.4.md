# SAFE-TWIN Phase 3C v0.4 focused independent closure review

**Primary verdict** `PHASE_3C_SPEC_REQUIRES_REVISION`  
**Date** 2026-12-01

## Executive verdict

v0.4 closes the fixed row schedule and work budget, restores the mathematical model, and correctly separates the widened threshold-equality trajectory from the exact certificate unit test. It also sets the right trust rule for external latent data by requiring deterministic replay. Approval of these exact bytes still has material blockers. The new composition table leaves out the interval primitives and several endpoint rules. The latent and result formats still lack exact digest projections and certificate-to-result validation. The fixture contract and legacy adapter contain concrete ambiguities. These gaps can be corrected locally. There is no need for another mathematical model, solver, production contract change or higher work budget. Phase 3C implementation remains blocked.

## Integrity and reviewed bytes

```text
10d99f6d47a902a766d9fb8fe1850be8c602f9a8
count=129 fingerprint=bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3
protected_diff_exit=0
```

Recomputed sorted lowercase SHA-256/path rows separated by LF without a trailing LF, using accepted Git blob bytes for the authorized progress edits and raw working-tree bytes for every other tracked path. Only the two authorized Phase 3C status edits in progress differed. Exactly nineteen untracked Phase 3C documentation files were present at intake. The independently hashed audit files are outside the tracked-path fingerprint. Protected implementation, tests, config, dependencies, lockfile, CI, release binding and acceptance records match the checkpoint. The accepted generator profile raw SHA-256 is `89c11031a3bbc818312b43dc82dd55287a759d318b0ec31629780e3a48e0073c`.

| v0.4 document | Raw SHA-256, observed and matched |
| --- | --- |
| SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.4.md | `6468fc6130188f77fd40b3148c13d4434dcfe7dcc6320e5b5341a24b6a6b2d69` |
| PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.4.md | `570cb076e7f6f99fa557f68264b61100f3b72fe4eac154a90c90368f7ee1cd1c` |
| PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.4.md | `7edb8ff4012a302461a2430c919cab45fd1e4041867466bd9bc54784df86372a` |
| PHASE_3C_V04_CORRECTION_REPORT.md | `be1cabc14a70a2faf51e08817d22b52e0734a611daa6c2a0477f64be808783f3` |

| Historical document | Raw SHA-256, matched previous review |
| --- | --- |
| SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.1.md | `68df16a237af9da4d06d33cc817fc23755bc5c744072be0360893d0fea7e9f17` |
| PHASE_3C_SCIENTIFIC_DECISION_REGISTER.md | `38317bdf47bd2d3f101d6a71b2e6f7d56eea88d4671c538cf314f49d479c8f61` |
| PHASE_3C_ORACLE_VERIFICATION_PLAN.md | `764136f48f055014f865f2be40d0f402b93f0f1a37b159a09dc347cca9628d31` |
| PHASE_3C_SPECIFICATION_REPORT.md | `6c923806207c84856798a2378b62e7ad1572dd758ff63c897709a74e200ec501` |
| CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.1.md | `07cb5dc4969f38e13bbf28260706491439b19d60550746b45e70142c0f0f8f5e` |
| SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.2.md | `343ea4d13e199d844801d542b85d425e4555e42d19c5bf8446d375d0f2ce3a55` |
| PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.2.md | `3868ed2d0a3b189c84dd571f26acad8c05e94aa84e33532a13731ef65165c81f` |
| PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.2.md | `39dafb4fd7595bc10e57c2da4f6838980ed5714435bc5bcebc335e316194e865` |
| PHASE_3C_V02_CORRECTION_REPORT.md | `216af13c8f71d0949e53b8a42047f4efa9fda4249910df70bfe5218c4e7e0741` |
| CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.2.md | `c5dc1aec2026838341010e04076ed7bff32898c63061ed4b81bb48caa25c9e6c` |
| SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.3.md | `f3f9bcfac6cff8a9f97c99b6a639a561eda94d9541eac5aae9171cd4919006c3` |
| PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.3.md | `c5bd2992bb3c5c94e4149fe5eb1f7bbd664e7195e364ff64e95a705ed8ebc850` |
| PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.3.md | `a9d5e7c5146ba595b2c619c0096047ec4e5abcaf0f1f991425c76223809544b4` |
| PHASE_3C_V03_CORRECTION_REPORT.md | `9f17714089647d428f718077fe64e479a79ace43851f0ed6546e63e817ce4401` |
| CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.3.md | `fc933722824e8f6e1c7acd62ba6a620af89977b445f43607527f563916d2ac35` |

Effective config `0.2.2`, proposed `0.2.3-proposed`, A001 `proposed_not_accepted` and unapplied, Mode B `pending_prompt_2_mode_b`, null benchmark hashes, production eligibility false and execution disabled are preserved. No tests, generator, Oracle or actual replay ran. The review used hand derivations only. An exploratory PowerShell search returned a parser error from shell-style brace expansion. The corrected read-only search used explicit paths and succeeded. [Phase 3B acceptance](../PHASE_3B_ACCEPTANCE_DECISION.md) · [Foundation acceptance](../FOUNDATION_ACCEPTANCE_DECISION.md)

## C01–C07 closure matrix

References are to the Oracle specification v0.4. Severity describes the remaining issue.

| Finding | Closure | Severity | Evidence and minimum correction |
| --- | --- | --- | --- |
| C01 Numerical certificate | PARTIALLY_CLOSED | HIGH | §§4–5.2 restore the physical model, SCC order, scalar schedule and residual theorem application. The standalone document leaves interval endpoint primitives, exact propagation, map arguments and shortcut internal values implicit. Define them in one table or explicitly incorporate the relevant v0.3 clauses with overrides. |
| C02 Work and consequence | PARTIALLY_CLOSED | HIGH | §§4, 5.1 and 5.3 give the right service-work model and rational inequalities. The display divides before capping. §§5.1 and 9 conflict on reduction order and §7 does not bind certificates to the actual world summaries. Cap before division, unify the reduction and revalidate cross-record endpoints. |
| C03 Replay authentication | PARTIALLY_CLOSED | HIGH | §3 now requires authoritative complete deterministic comparison. Its standalone primitive text omits the residue return and weighted selection mapping. §7 lacks the exact canonical latent projection. Restore the previous draw definitions and specify the digest bytes and identity equalities. |
| C04 Action trajectories | PARTIALLY_CLOSED | MEDIUM | §6 resolves the normal release action and transition gaps. §2.2 admits zero start/provision fixture delays, while §6 runs recovery before initiation at the same step. Require positive start/provision fixture delays or explicitly handle same-action same-step completion. |
| C05 Research contracts | PARTIALLY_CLOSED | HIGH | §7 contains real field tables for many models. Exact latent/result and fixture projections, complete discriminators, cross-binding and the lossless scalar rule are still incomplete. The legacy alternative allowing exact numerator alone is insufficient. |
| C06 Diagnostics and ledger | PARTIALLY_CLOSED | MEDIUM | §9 fixes the nine leaves, four aggregates, rate denominators and preregistration gate. Define the signed net reducer, one accumulation order and the representation of offered work. Classify input vs replay provenance failures explicitly. |
| C07 Independence | CLOSED | None remaining | §§1, 9 and OT-08 preserve two-branch isolation and the separate F01/F12 evidence gates. No concrete regression found. |

## N01–N05 closure matrix

| Finding | Closure | Severity | Evidence and minimum correction |
| --- | --- | --- | --- |
| N01 Exact-zero and cutoff fixtures | PARTIALLY_CLOSED | HIGH | §§5.1, 5.3 and §10 correctly split fixtures 16 and 19 and no longer claim an unproved [1,1] there. The primitive flag transfer and safely capped display are still unspecified. Define exact zeros through weighting/addition and a single display calculation with a pre-division cap. |
| N02 Admission envelope | PARTIALLY_CLOSED | HIGH | §2.1 closes normal indexed/raw canonical admission. §§2.2 and 7.16 give six sterile variant names and several limits but lack complete bounded input/output shapes and fixture digest rules. Supply those as a typed union. |
| N03 Status staging | PARTIALLY_CLOSED | HIGH | §7.14 improves refusal, errors and numerical stage discrimination. The claimed eight-stage sequence is not enumerated and several result fields, validation and digest scopes are undefined. Declare the exact route, per-stage presence rules and which post-replay variants carry result digests. |
| N04 Work accounting | CLOSED | None remaining | §5.2 fixes shortcut/upper/lower/residual order and charge semantics with no optional cache. Fixture 22 reaches the stated cutoff under the sound kernel. Pin the remaining arithmetic choices under C01 because they govern early termination. The proposed 200/50,000 limits require approval of the tradeoff. |
| N05 UPDATE saturation | CLOSED | None remaining | §6 distinguishes increases and decreases. A baseline saturated rate stays saturated under a nondecreasing capacity factor by monotonicity. With a decrease, the stated saturation argument needs post-update saturation too. Local neutrality leaves open consumer gains. |

## Numerical kernel and finite work

### Model and directed composition

§4 gives C in work/s, original configured slots m=r+1, fixed c_nom=C/m, and C_eff as the ordered product of phi, delta, (1−xi), c_nom and usable slot count. With the fixed graph direction consumer→provider, b is the saturated intrinsic capacity fraction, g the minimum attenuation factor or 1 with no providers, and F=b g. Completed rate min(D,C_eff g) uses C_eff once. Multiplying by the one-second step gives work, and offered work minus completed work gives nonnegative shortfall. The node/edge universe and offered demand are frozen between worlds, including deletion tombstones. Zero nominal capacity, no usable slots and stopped/deleted states return zero C_eff and b without division. Zero demand returns zero work and permits positive readiness if capacity and state permit it. The clause saying it preserves b>0 should read “does not change b”, since stopped zero-demand nodes still have b=0.

With nonnegative b,s,a≤1, F is continuous and monotone and maps the cube into [0,b]. Exact descending iteration from b converges to the greatest point because every fixed point is below every iterate. Condensing edges and processing provider SCCs first gives the exact-map order. Acyclic singleton evaluation is one interval row from finalized providers, charge one, without shortcut or residual work. [Tarski's theorem](https://msp.org/pjm/1955/5-2/pjm-v5-n2-p11-p.pdf)

The correctly rounded binary64 premise and predecessor/successor per primitive suffice for outward enclosures, including underflow with gradual subnormals. §5.1 names add/sub/mul/div/abs/min/max and sum but only defines compound calls to them. It omits the endpoint table from v0.3 and does not normatively incorporate it. For example subtracting [3,4] from [1,2] needs crossed endpoints [-3,-1] before widening. Same-endpoint pairing gives a narrow enclosure that excludes exact outcomes. An abs of [-2,1] needs lower zero. Define sign-correct extrema for mixed products and positive-denominator division, nonfinite result rules, and one order for all reductions. Clamp physically nonnegative b, g, work, loss, N and E before classifying denominators. Canonicalizing -0 cannot eliminate a genuinely negative subnormal.

Explicitly propagate a proved zero across weight multiplication, adding zero, zero differences and all-zero sums. The §5.1 gross shortcut handles equal world work and two proved zero works, and §9 initializes empty groups to a proved zero. Neither clause defines why the exposure sum remains exact when evaluating 30 weighted zero-work terms. Literal widening of zero products or 0+0 can return the least positive subnormal as upper exposure, which changes fixture 2 from exact zero to uncertain exposure. Make multiplication by a proved zero and sums of proved zeros exact. Normalize any sign-clamped point interval [0,0] as proved zero when the clamp is justified, including gross clipping of a wholly nonpositive difference. Conversely, underflow alone proves no equality. Preserve exact-one rules where a valid point interval is mathematically certified. With nonfinite raw endpoints or an empty intersection, use the typed failures. [Python nextafter semantics](https://docs.python.org/3.11/library/math.html#math.nextafter)

### Cyclic enclosures and work trace

For each fixed SCC, the exact lower map uses b_lo, s_hi, and external a_lo. The exact upper map uses b_hi, s_lo, and external a_hi. This follows from edge-factor monotonicity in a and antitonicity in s on the unit cube. §5.2 passes s and external a into aliases named F_lower/F_upper, but §5.1 defines F with a b interval and never pins the scalar b endpoint of each alias. State both maps explicitly, and that internal coordinates come from the specified old vector for each endpoint update and the new lower trial for residual. For the exact shortcut, name b_j at each internal provider and the finalized provider interval lower endpoint at each external provider. Exact b with a positive sensitivity requires the applicable provider value exactly one. External [0.8,1] cannot establish it. Provider order and interval propagation otherwise preserve inclusion.

The contraction bound from internal b_hi s_hi is valid because a minimum changes by no more than the largest change of its terms. Strictly positive down(1−L) bounds the exact denominator below. A directed interval for F_lower(x_new) and abs of crossed subtraction enclose the residual. Upward division gives rho, so e≤R+Le proves e≤rho. Directed lower subtraction and max with zero and the previous certified lower endpoint preserve the bound. The lower probe is clamped but has no certification standing by itself. The upper update min(u_old,u_img) preserves an enclosure by monotonicity and induction. Check lo≤hi before transport. Set the precise float/rational semantics of 10^-10 and of the width comparison, and define the vector handoff after each unsuccessful early stop. At K=200, propagate the sound interval even if wide.

For rounded stagnation, take x=1−2^-53 and s=1−2^-20 in F(x)=1−s+s x. Exact residual is 2^-73 and divides by 1−s to give error 2^-53. Ordinary rounded evaluation can yield x, but the residual interval still encloses the positive residual. The mixed unit cycle has unique (0,0) and fails the uniform contraction certificate. The all-ones unit case certifies the greatest point (1,1) by exact shortcut with injected exact b. For uncertain external input, the lower external value matters even if upper is one.

For fixture 22, b=(1/2,1), reciprocal s=1/2. F(b)=(1/2,3/4), so the full shortcut fails and exact L=1/2. Iteration 1 lower probe is near (1/2,3/4), whose exact image at that analytic point is (7/16,3/4), giving residual 1/16 and radius at least about 1/8. The first iteration cannot meet the 10^-10 criterion on either condition. Rows 1–2 check the complete shortcut, 3–4 use the first upper sweep, 5–6 the first lower trial, 7–8 the first residual and 9–10 the second upper sweep. On row 11 the first lower trial row of iteration 2 is refused before evaluation. The larger-ID row of the second upper sweep is the last charged row. The same semantics permit the 49,999th and 50,000th evaluations, and refuse attempted 50,001 while recording 50,000. Only a completed baseline can survive intervention exhaustion.

At most 3,000 F rows and 5,880 edge visits suffice for a one-pass all-DAG run. Before enforcing the cap, the cyclic upper workload is 1,200,000 endpoint rows, plus 600,000 residual rows and at most 3,000 shortcut rows. Edge visits at 98 edges per world-step are at most 2,352,000 endpoint, 1,176,000 residual and 5,880 shortcut visits. Contraction and integration use separate bounded scans. For the accepted topology generator, any charged row has at most three outgoing edges, so the row cap limits charged-path edge visits to 150,000. The budget is an explicit conservative tradeoff. No empirical exhaustion rate or runtime follows from these analytical bounds. [Accepted topology source](../../research/src/safe_twin_research/scenarios/topology.py)

## Consequence and authoritative certificate

Each resource-step contributes gross loss max(0,W0−W1). With W0,W1≥0 it lies between zero and W0. The positive low/medium/high/critical weights 1/2/4/8 preserve those inequalities, so the weighted sum N is bounded by weighted baseline exposure E. Shortfall is a separate absolute quantity. No double use of b or duplicate end-to-end request accounting is claimed. Preserve exact zero exposure, uncertain E_lo=0<E_hi and positive E_lo>0 as distinct stages and outcomes.

For positive exposure and ordered nonnegative endpoints, q_lo=Fraction(N_lo)/Fraction(E_hi) and q_hi=min(1,Fraction(N_hi)/Fraction(E_lo)) give a sound exact decision interval. The two threshold inequalities are mutually exclusive and sufficient. Width ≤1/10,000 uses exact rational endpoints, with the combined failure reason preceding width-only and threshold-only reasons. Display may straddle while the exact threshold decision is proved. Storing binary64 endpoints and recomputing exact Fraction values is suitable. Exact [1,1] is justified by N_lo=E_hi>0, since N≤E. Exact zero requires N_hi=0 after a valid proof and positive exposure. [Python Fraction semantics](https://docs.python.org/3.11/library/fractions.html)

The display in §5.3 divides before applying its cap. A legal direct certificate example is N=[0,1], E=[2^-1074,1]. Its exact decision interval is [0,1], yet the binary64 division N_hi/E_lo overflows. Applying the general nonfinite rule returns arithmetic failure, while clamping the infinity returns [0,1] and the combined width/threshold reason. Choose the safe path explicitly, for instance emit upper 1 when N_hi≥E_lo and divide only otherwise. The certificate display counterexample follows directly from the fixture envelope.

A work-identity proof is sufficient when the exact local served-work inputs and the transitive positive-sensitivity provider subsystem are equal in both worlds. Equality of already widened intervals is insufficient; two states can have identical saturated b but different C_eff. In fixture 14 the non-target's subsystem excludes the intervention target, so equal work is proved. For fixture 18e before provision the extra BOOTING slots do not enter the usable count, so the exact capacity expression and dependencies are unchanged even though slot layouts differ. Pin which evaluated quantities constitute the deterministic equality proof. Avoid an exact arithmetic solver for accumulation. Fixture 16 properly remains unresolved after widening. Fixture 19 supplies exact numerator/exposure endpoints to a separate decision unit.

§5.1 orders N/E over “tier/partition, resource_id, t” while §9 specifies resource_id then t for all reducers. With differently ordered tier and resource IDs, left-directed addition has no general order-invariance. Specify E’s order separately, compute each N partition independently in the selected resource/step order, and derive N by one directed addition of the reported weighted partitions. Keep the identity binding in the result validator, not only in the reduction implementation.

## Replay and release binding

The required trusted-root design in §3 is sound. Bounded parse and strict latent validation precede access to the trusted restricted context. Reconstruct scope from authenticated public identity and selected realization using the approved root, build the expected complete latent bytes and compare them to the supplied canonical bytes. A self-rehashed altered record still differs from the trusted expected record. An untrusted or missing root, exhaustion, or mismatch returns a typed operation error and never a label. The root ID is derived from the trusted root and kept restricted. A supplied ID alone authenticates nothing. Scope is same action-bearing scenario between worlds, with step-indexed shocks independent of action schedules.

A concrete v0.4 regression exists in the purportedly self-contained replay text. §3 gives the rejection cutoff but omits return word modulo m, and says that weighted draws randbelow(sum(weights)) without mapping the draw to an ordered item. In the edge grid a draw of 15 selects the second item if the first cumulative threshold must be strictly greater, while treating a cumulative boundary as inclusive selects the first. The previous protocol already resolved this. Preserve exact modulo return, first cumulative weight strictly greater than the draw, matching nonempty item/weight lengths and bounds, deterministic Bernoulli values, and singleton consumption from v0.3. Specify that occurrence and severity share one prefix cursor. No change to the keyed namespace or proposal priors is needed for an editorial restoration. [HMAC](https://www.rfc-editor.org/rfc/rfc2104)

Under the approved independent-uniform word abstraction, a given degraded mask of k<m ones has probability (3/5)^k(2/5)^(m−k)/(1−(3/5)^m) conditional on acceptance. The m=2 law is (1/4,3/8,3/8,0). All-zero is legal. Rejected all-ones trials consume all draws and retry on the same cursor. Running primary consumes none; each reserve slot has its own prefix. Cursor 4095 can draw once and 4096 fails before hashing. Degraded-mask conditioning preserves independent efficiency given public state under the word abstraction. The actual shock tensor has n rows and 30 columns in sorted resource then increasing step order. Validate that exact order and require both stated shock digest fields to equal the recomputation.

§7 carries public scenario, action, index, profile, generator, effective config and lock bindings, alongside realization/version/root in separate replay provenance. It does not specify how those fields enter the canonical latent projection. For example a producer can hash latent resources/edges/tensor alone, or also hash the verified release binding, and both can claim compliance with the general self-exclusion instruction. Their expected replay bytes differ. Define the precise versioned projection including public release binding, approved replay context identity, tensor, resources and edges. State which duplicate shock digest is retained and which exact path is deleted for the latent self-digest. Compare full typed canonical records, including replay-provenance equality after recomputing the ordinary hashes. Re-derive every external identity field from its checked source. Preserve the accepted public hash and canonical LF format. This is a research-side binding, and source digest helpers remain unchanged.

§2.1 is compatible with the accepted verifier and serializer. Call the existing bounded external verifier against trusted release context and index, then require raw input equality to accepted canonical bytes including the final LF. The source verifier canonicalizes before its indexed comparison, so checking its success alone would accept another spelling of the same record. The narrowed 5–50 node graph, min(98,2n−2) edges, original r 0–4 and target ≤10, 30 steps, nominal traffic and true cascading match actual source release conformance. Source action grids are START floats 1/5/30/60; STOP drain floats 0/1/5/30/60 paired with bool force; RESTART bool rolling; SCALE integer from the stated grid; UPDATE exact float 0.5/0.75/1/1.25 at capacity_factor; DELETE bool confirmation. Verify exact int for candidate index, including bool exclusion, and verify release binding against the trusted context. A public digest alone does not establish membership. [Accepted external verifier and serializer](../../research/src/safe_twin_research/scenarios/serialization.py) · [Accepted generator](../../research/src/safe_twin_research/scenarios/generator.py) · [Accepted actions](../../research/src/safe_twin_research/scenarios/actions.py)

## Actual contract definitions and status path

The seventeen numbered definitions are present as real records and model summaries. Several are fully shaped, while the overarching claim of complete field tables, preimages and validations is unsupported. The following identifies the remaining applicable invariants or gaps by item.

| §7 item | Independent assessment |
| --- | --- |
| 1 ResearchVersionedContractModel | Research-only strict/frozen/extra-forbid is compatible with the public forbidden-key guard. “Required, default” is contradictory. Choose canonical presence/omission and explicit mismatch rules. Require bounded raw bytes/exact primitive trees and reject arbitrary preconstructed models before recursive validation. |
| 2 Public release identity | Field types and main bounds exist. Specify exact equality of each claimed identifier/hash with revalidated public bytes and trusted runtime context, and the envelope carrying both raw JSONL and nested typed scenario. The nested model alone loses the original LF and whitespace evidence. |
| 3 Restricted replay provenance | Literal versions, realization and root/hash patterns are given. Require checked equality to actual context and complete latent digest reconstruction, with hash scoping below. |
| 4 Initial replica slot | Normal slot bounds and exact index shape from item 5 suffice when verification compares actual replayed state. State-specific initial validity follows from replay, e.g. BOOTING is not a generated initial state. Do not widen normal enum support into arbitrary fixture support. |
| 5 Latent resource | Original count, slot count/order, efficiency and delay grids are explicit. Require exact equality to sorted V and corresponding public r/state. |
| 6 Latent edge | Source/target, sensitivity grid, order/uniqueness and coverage are explicit. Link ID pattern and sorted directed pair coverage to actual public graph. |
| 7 Shock tensor | Resource IDs, 30 steps and grid/shape are explicit. A projection of resource_ids/steps/values excludes its digest, but lacks a type/version tag. Pin exact meanings, renderer and identical digest in replay provenance. |
| 8 Oracle input | Nested field inventory is sufficient for shape. Freeze raw record carriage separately, exact provenance cross-validation and canonical latent digest preimage. Continue to forbid labels and scalar consequence fields. |
| 9 Interval | Ordered finite endpoints and zero/one flag implications are given. Define proof/flag policy so a point-zero output cannot get incompatible encodings, and define domain-specific subclasses/invariants where required. |
| 10 Completed world | Fields and nominal units exist. `total_offered_work` is declared float while §9 calls for an interval reducer. Finite exact dyadics such as 1 and 2^-53 sum to a nonrepresentable binary64 value. Use interval total or define explicitly rounded descriptive scalar separate from certificate. Verify completed, exposure and shortfall consistency and role. |
| 11 Partition | The weighted/unweighted fields exist. N is not present here, so the stated relationship is a cross-result check. Specify signed net units and reducer and how partial diagnostics represent unavailable sums. |
| 12 Per resource | ID, criticality, losses, baseline work and affected class exist. Match criticality to public V, enforce unique ID and order, verify class and critical subset/partition from certified bounds and require completeness only when all resources are computed. |
| 13 Decision certificate | Finite binary64 endpoints and exact policy constants are explicit. Recompute exact range and decision, compare display by the same capped rule, and bind the four endpoints to the derived partition numerator and completed baseline exposure. |
| 14 Status results | Shapes improve, with numerical stages explicitly distinguished. Fill missing field types, digest applicability, per-stage presence and reason rules. Require certified label equality among certificate, result and status. |
| 15 Error types | Ingress and fixed replay codes exist. Define reason/stage types and bounds and when provenance failure is invalid versus replay failed. Never echo a secret or fabricate an ID. |
| 16 Fixture contracts | Input/output discriminator and names are real, but “typed variant fields” is a placeholder. Freeze six concrete variant contracts, allowed injection points, output presence and fixture digest projection. |
| 17 Legacy adapter | The disjunction permits exact N alone, which is insufficient. Require a proved exact quotient exactly representable as a legacy scalar and a separately validated matching EngineScenario and metadata. |

The production base rejects research keys. This use of a separate base and independently validated nested public record preserves that rule. Where required, pin flags, bounds, enum tags, tuple list decoding, duplicate-key rejection, normalization of negative zeros and the actual JSON number renderer. Sorting keys and using UTF-8 without LF are useful. They leave latent, result and fixture preimages undefined. Specify them explicitly with type/version tags, canonical arrays, required/default/null policy, and exact self-digest omissions. The shock projection is an actual field list. Preserve it or amend and version it deliberately. Construct the digest graph acyclically from public/scope and shock digests to canonical latent, then to result plus certificate. The payload currently names canonical_result_sha256 on certified and numerical unresolved outcomes but not on zero-exposure/denominator outcomes. Decide the actual hash scope for each result variant, and bind every post-replay result to the exact validated latent hash. No requirement to persist large Fraction integers follows from the design. [Production guard](../../src/safe_twin/contracts/_common.py) · [Legacy contract](../../research/src/safe_twin_research/contracts/oracle_scenario.py)

The certificate mismatch is material. A completed result might report weighted partition loss zero and exposure 100, yet carry N=[100,100], E=[100,100] in its certificate. The certificate self-validates as harmful and the result status can match its bool. A recomputed result hash over those fields still does not prove the endpoints came from the reported work. Require N endpoints equal one directed sum of the reported partition intervals and E endpoints equal the completed baseline exposure. Recompute policy, width, exact threshold and display, and enforce these equalities on construction and read. Apply corresponding rules to any persisted unresolved endpoint tuple. For partial calculations, missing quantities remain absent/nullable or separate partial structures.

| Path | Independent trace and required discriminator |
| --- | --- |
| Invalid ingress | Authenticate bounds, shape and public index/bytes before evaluation. Raise typed INVALID_INPUT with no invented public identifiers. |
| Unsupported | Only the sterile fixture route can produce UNSUPPORTED_INPUT. Fixture ID and fixture_only are required; no release or replay claims. |
| Refused | A valid authenticated DELETE can refuse before replay or worlds. Require public identity only plus fixed refusal reason. |
| Replay operational error | Accepted support/refusal filters pass, then missing trusted context, exhaustion or canonical mismatch stops at replay. No worlds/hash claiming validated replay or label. |
| Zero exposure | Full baseline, E_hi=0. Carry validated replay provenance and no intervention or certificate. |
| Uncertain denominator | Full baseline, E_lo=0<E_hi. Same early stop and unavailable-field behavior. |
| Baseline numerical failure | May precede computing E. No completed world, label or normalized consequence. |
| Intervention numerical failure | Retain certified baseline. No completed intervention. Partial evidence requires qualified fields. |
| Consequence failure | Both worlds complete, no label. Define when partial diagnostics and endpoints are present, with exact combined/width/threshold reason precedence. |
| Certified outcomes | Both worlds, complete validated provenance, diagnostic/result binding and strict bool consistent with status and decision. |

§7.14 calls this an eight-stage algorithm without enumerating it. Explicitly bind the above stages to the API and avoid a requirement to validate latent/replay content before refusal has been determined if the refused path is meant to avoid that work. Mark ingress failures versus post-admission replay failures explicitly for malformed or mismatching auxiliary provenance. Bounds/canonical parse failures can be classified differently from authenticated replay mismatches, but must follow one prescribed order and not occupy two ledger leaves.

Legacy counterexample: N=[1,1], E=[10,10.001] is narrow and certifiably harmful, yet the consequence has no proved point. The current textual “exact N or proved exact scalar” condition admits this under its first arm. Replace with a proved exact quotient, require exact representability as the legacy float and no possible affected IDs. A certified result carries IDs but no EngineScenario. The adapter must take a separately validated matching public scenario or a defined trusted lookup, plus validated stratum/cohort and optional finite rho within the legacy bounds. This is an interface correction and does not construct OD-06 cohorts.

## Fixture admission, remaining actions and analytical size

The six §2.2 fixture variants and the fixture_only input/output discriminator are good separation. The direct equilibrium route should produce only equilibrium containment evidence. The direct certificate route can return a test decision distinguished from a released label. §7.16 provides no field table for primitive op/operands, equilibrium external provider identifiers and attachment, action dynamics and trace representation, replay cursor script/tokens, or budget fixture graph. For example §2.2 bounds the number of primitive operations while the root fixture ID, exact operation set and operand shape are undefined. Budget cap alone does not bound the graph or witness/trace. Specify each permitted typed injection, depth and collection caps and exact output shape, require fixture output to remain sterile across dispatch and summaries, and define a separate versioned fixture identity digest. No arbitrary override mapping is needed.

| Action | v0.4 closure |
| --- | --- |
| START | Running no-op, degraded FAILED→USABLE with efficiency reset including single-slot degraded, and stopped INACTIVE→BOOTING→USABLE are explicit. Timeout equality succeeds. A new permitted fixture delay of zero makes recovery run before the same action's step-0 initiation. On a stopped node the first event sees INACTIVE rather than BOOTING, and the second may boot after attempted recovery. Restrict boot/provision duration to positive values or define a same-step scheduling rule. |
| STOP | Forced/zero drain uses the shutdown class at t=0, retains configured count, and leaves slots persistently inactive. Graceful stop integrates old capacity and current shared shock up to but excluding the stop step. Stopped is a no-op. Zero drain requires no boot ordering workaround. |
| RESTART | Stopped no-op. Nonrolling boots all slots, including failed ones, and restores them together. Rolling restores before next-slot boot, leaves failed slots unchanged until their turn, explicitly resets delta on final recovery and schedules no subsequent boot. A zero fixture start delay has the same initiation/recovery problem, with several rolling slots at one time. |
| SCALE | Stable slot assignment, highest-index removal, immutable c_nom, zero-fleet marker and positive stopped scale with inactive slots are explicit. Preserve stopped at zero while recording zero fleet, or explicitly document marker exclusivity. The zero provision-delay fixture needs the same tie clarification. |
| UPDATE | Exact float grid and persistent value are compatible. A nondecreasing update with baseline local saturation preserves local served rate, and providers can still help consumers through higher b. For decreases, post-update saturation supports the neutrality conclusion. The supplied 100→50 counterexample is correct. |
| DELETE | False on high/critical or any static inbound consumer refuses before an intervention, including stopped consumers. False on low/medium with no dependents permits removal, as does true. It retains frozen identity, demand and edges as a tombstone. |

The normal release delay grids are positive, so the zero-delay ambiguity affects the fixture API and not normal generated runs. Using per-duration ceil, step 29 is included and step 30 is excluded from work even when a completion ties the horizon. Recovery-before-next-boot applies to distinct rolling slots. At each included step, shock is applied once before equilibrium and integration. Fix action fixture defaults so “all unmentioned slots USABLE” cannot override the stopped state's required INACTIVE initialization. Set explicit baseline state, replica count and remaining input defaults where shorthand still appears.

### Size recomputation

Under the accepted intake walk, a JSON object, each key, each visited value and every list count separately. Assuming canonical serialization includes every inherited schema_version (consistent with a required field), the §8 estimate misses inherited fields and keys in several places. The actual release shape still fits the broad 100,000-visit/1-MiB limits. [Accepted primitive intake](../../research/src/safe_twin_research/scenarios/intake.py)

| Maximum release input component | Visits under stated shapes |
| --- | ---: |
| EngineScenario with 50 two-feature nodes, 98 edges and widest typed action | 50×27 + 98×7 + 54 = 2,090 |
| PublicReleaseIdentityBinding and RestrictedReplayProvenance | 21 + 17 = 38 |
| 50 latent resources, each with 5 initial slots | 50×(17+5×7) = 2,600 |
| 98 latent edges | 98×9 = 882 |
| ShockTensor | 11+50 IDs+50 row lists+1,500 scalars = 1,611 |
| Outer UnlabeledOracleInput fields and two latent collection containers | 13 |
| **Total** | **7,234** |

For the defined certified result shape, a NumericalInterval is 11 visits including its schema version. A PerResourceDiagnostic is 33 visits including two intervals. If all 50 resources are critical, serializing both arrays duplicates 50 records, so the two arrays alone add 3,300 item visits. Affected ID arrays contribute at most 50 combined ID visits because they partition V. With 33 root/key/value placeholders, replacing children with the public/replay objects adds 20+16; adding two world summaries adds 84; the partition adds 62; the certificate adds 30. On those shapes the total bound is **3,595**, not ≤2,500, and remains small. The exact bound changes if v0.5 adds fields, replaces the duplicated critical array with IDs, or defines explicit default exclusion. No such change is necessary to fit general limits. Even dropping inherited schema versions from every nested object leaves a result shape with 100 per-resource copies, each of at least 27 visits, already above 2,500.

The public feature scalar inside the joint envelope can sit at primitive depth 7 from a root at depth 0. Result depth 4 is consistent with the stated nested diagnostics. Both fit 32. For the fixed normal typed records, identifiers and keys are bounded ASCII (take 128 bytes as generous bound), digest values/enum tags are shorter, and finite binary64 and admitted small integer tokens fit a conservative 32-byte bound if the current Python JSON number renderer is pinned. Allocating a conservative 133 bytes per visit including quotes/delimiters gives <963,000 input bytes and <479,000 result bytes under those shapes, and upper-bounds aggregate strings below 1 MiB. This deliberately coarse proof does not establish the claimed 320/120 KiB estimates. Request max coherent serialization later, and keep 1,024-byte per-string, 128-byte numeric-token, aggregate string, 1 MiB raw/canonical, 100,000 visits and depth 32 as explicit route rules or incorporate accepted primitives by reference. Count preflight over the complete joint envelope, reject duplicate keys and unvalidated model instances, and retain bounded parsing before recursive validation.

§2.2 lacks a complete layout for fixture-specific arrays and traces, so no justified joint fixture bound follows. For example a proposal to emit 30×50 resource-step records with hundreds or thousands of replica-state slots is substantially larger than a bounded transition summary. Choose a bounded witness/trace shape and recompute after fixing the schema. The arithmetic correction of release visit targets alone is not a safety blocker. OT-07 currently makes the incorrect smaller estimates hard test criteria.

## Diagnostic and ledger assessment

Weighted and unweighted gross loss follow from each pointwise positive-clipped term and the partition. Confirmed unaffected requires certified gross upper zero. Possibly affected is lower zero with positive upper, definitely affected positive lower. Enforce sorted, disjoint membership and exact coverage only with complete certified resources. Per-critical diagnostics come from filtering the verified critical subset. A missing resource or unavailable world cannot be recorded as zero or unaffected. Shortfall is offered minus completed work, left-directed and nonnegative. Define signed net specifically as baseline-minus-intervention without clipping, and state whether weighted in the one persisted field. Report work-unit and weighted work-unit fields distinct from normalized c. Pin the reducer order, representation of offered work and selected certificate bindings noted above.

The tree is now arithmetically exhaustive with nine exclusive leaves and four aggregates. Total=invalid+valid; valid=unsupported+supported; supported=refused+accepted; accepted=replay_failed+zero_exposure+unresolved_denominator+unresolved_numerical+certified_harmful+certified_non_harmful. Normal release has no supported path to UNSUPPORTED_INPUT once exact admission is enforced, so its unsupported leaf can be zero. Fixture counters remain separate. Keep the explicit harmful-among-certified, numerical-over-accepted and certification-over-total formulas, including undefined zero denominators. Link invalid vs replay_failed reason assignment to one stage, require fixed same-ID/latent comparisons across variants and preserve status-transition and common-certified reporting. Since certification and refusal are selective, later claims must report certified coverage alongside certified-only rates. Sensitivity variants and the preregistration gate are adequate at this stage once policy tags explicitly distinguish those offline analyses from the primary hard-coded threshold/weights certificate. OD-06 cohort construction remains deferred.

## All 30 fixture dispositions

The following are independent hand derivations or direct reductions to the checked model. Expected outcomes assume the missing kernel operations are defined soundly. Fixture results remain sterile. Where numeric endpoints are widened, the exact column is a reference property, not a promise of a singleton.

| Fixture | Mathematical result | Finite certificate, status and label |
| --- | --- | --- |
| 1 | W0=2,400, W1=0, weighted N=E=4,800, c=1. | Narrow interval near 1 supports harmful/true; singleton not required. |
| 2 | Stopped with offered demand has W0=W1=0 and E=0. | Exact zero exposure, no label, subject to explicit zero-preserving weight/sum. |
| 3 | C=D=0 implies work and exposure zero without division by C. | Exact zero exposure/no label with the same zero rules. |
| 4 | Consumer and provider each lose 3,000 work after provider stop. N=E=6,000. | Narrow DAG interval near 1, harmful/true. |
| 5 | a=(7/8,3/4,1/2,0), N=5,625, E=12,000, c=15/32. | Narrow outward DAG interval, harmful/true. |
| 6 | N=3,000, E=9,000, c=1/3. | Non-singleton outward display, harmful/true. |
| 7 | Consumer attenuation 3/4, N=3,750, E=6,000, c=5/8. | Narrow outward interval, harmful/true. |
| 8 | Reciprocal unit case a0=a1/2 and a1=a0 has unique (0,0); F(b)=(1/2,1/2). | Shortcut fails and directed 1−L bound is nonpositive, generally negative after widening rather than literally zero. UNIT_BOUND_SCC, no label. |
| 9 | At trial (.5,.5) residual (1−s)/2 and error .5 for stored s=0.9999. Exact injected b=(1,1) is fixed. | Exact GFP shortcut, containment [1,1]^2, no harm label. |
| 10 | All (x,x) fixed and greatest is (1,1). | Same exact shortcut and sterile equilibrium-only certificate. |
| 11 | Steps 0–4 zero, t=5 shock reduces capacity to 50, then 24×100. W1=2,450, E=0. | Exact zero exposure/no label with a separate intervention trace. |
| 12 | W0=3,000 vs W1=3,750, exact clipped N=0, signed −750. | Per-step interval difference is strictly negative at the upper endpoint. Proved clipping to zero under the flag rules. Narrow non-harmful/false. |
| 13 | All stopped or all demand zero implies exact E=0. | Exact zero exposure/no label with default no dependencies and explicit zero propagation. For arbitrary cycles baseline may instead fail before reaching its exposure check. |
| 14 | Isolated non-target unaffected, weighted target=6,000, other=0, E=9,000 and c=2/3. | Prove the unchanged dependency subsystem independent of target, exact zero non-target. Narrow harmful/true. |
| 15 | Provider D=0 and loses no work, consumer loses 3,000; N=E=3,000. | Target exact zero sound, consumer definitely affected, narrow harmful/true. Non-target 3,000 is an exact reference, not a required singleton after widening. |
| 16 | Exact c=3,000/60,000=1/20. Even exact step work widens at accumulation, so 20N_lo<E_hi. | Narrow straddle with unresolved numerical/no label. Change from v0.3 is correct. |
| 17 | Both narrow and wide cases straddle; wide example also exceeds 1/10,000. Choose E=[1,1] and the stated endpoints as N to make the test determinate. | THRESHOLD_STRADDLE vs WIDTH_AND_THRESHOLD_FAILED respectively, no label. |
| 18a | Timeouts 30 and 5 both start 25×80=2,000 work; 1 times out with zero; E=0. | Exact zero exposure/no label. Separate intervention traces with stopped initial slots. |
| 18b | W0=2,400, W1=400, weighted N=4,000, E=4,800, c=5/6. | Narrow outward certificate, harmful/true. |
| 18c | One slot recovers at 5 for both restart modes. W0=2,400, W1=2,000, N=800, E=4,800. | Narrow around 1/6, harmful/true. |
| 18d | One 50-rate slot unavailable for steps 0–9, then both usable. W0=3,000, W1=2,500, c=1/6. | Narrow harmful/true with the stated recovery-before-next-boot trace. |
| 18e | Retain capacity 100 until step 5, then 200 and rate 125. W1=3,625 vs W0=3,000, N=0. | Different counts of BOOTING slots leave the usable count unchanged. Narrow non-harmful/false, exact N if identity and clipped-zero rules are fixed. |
| 18f | (i) critical false and (ii) low with dependent false refuse. (iii) healthy isolated C=D=100 loses all work. (iv) full-sensitivity consumer and provider both lose all work. | (i)/(ii) refusal/no label. (iii)/(iv) harmful/true. Spell out running state, health, demand and unit sensitivity for (iv), or reuse complete fixture 4 parameters. |
| 19 | Exact supplied N=[3000,3000], E=[60000,60000] gives exact equality. Nearest binary64 .05 lies above 1/20. | Exact certificate unit yields harmful/true with a potentially crossing display. No experimental label. |
| 20 | For external lower e, lower endpoint solution is ((1+e)/2,(3+e)/4), upper (1,1). At exact real e=4/5 this is (.9,.95), while stored binary64 e gives the exact dyadic-derived values. | L about 1/2, wide hull stays wider than 10^-10, so early-stop condition does not hold and the solver propagates at 200. No label. Replace “converges <200” with containment/termination expectation. |
| 21 | N=[0,10], E=[0,100] includes zero exposure uncertainty. | UNRESOLVED_DENOMINATOR, no label and no ratio. |
| 22 | Ordered rows reach second upper sweep before refusing row 11. Exact L=1/2 and first lower residual near 1/16. | BUDGET_EXHAUSTED/no label, charged_f_rows=10, last row second upper/larger ID. |
| 23 | Conditional m=2 law (1/4,3/8,3/8,0). | Cursor consumes rejected full masks, fails before hashing at 4096. Operational REPLAY_EXHAUSTED, no label. |
| 24 | (a) Five healthy 20-rate slots, target 10, positive offered D=200, isolated. Capacity 100→200, gross loss zero. (b) Standalone factor bound 1.25×2×100=250. | (a) Narrow non-harmful/false after positive-duration provision. (b) Arithmetic-only, no status implying label. Split variant use explicitly. |
| 25 | Failed indexed admission vs well-formed unsupported sterile fixture. | Typed INVALID_INPUT vs UNSUPPORTED_INPUT, unchecked models rejected, no label. |

The phrase “complete inputs” still relies on inferred defaults for replicas, state, ignored action arguments and some delays/criticalities, and direct-certificate fixture 17 should supply the four inputs instead of only ratio bounds. Make these small fixes in the tables. No changed finite outcome requires a new equilibrium or exact accumulation algorithm.

## OT-01–OT-09 verification plan

| Requirement | Closure assessment and measurable future evidence |
| --- | --- |
| OT-01 | Strong coverage of arithmetic and budget intent. Point the tests to the complete primitive and exact-flag rules, add finite pre-division cap and decision/world cross-validation, and verify combined failure priority. |
| OT-02 | Single-pass DAG, SCC ordering and fixed three-sweep trace are measurable. Verify explicit extremal maps and internal versus external shortcut proofs, exact small references, stagnant trials and fixture 20's full 200-iteration endpoint propagation. |
| OT-03 | Replay vectors and self-rehashed tamper check are appropriate. Add exact preserved residue/cumulative transforms and verify the eventual complete versioned latent preimage, root/context bindings and typed missing-root result. |
| OT-04 | Mask and common-shock checks are measurable. Keep deterministic cursor/vectors separate from any distribution verification. |
| OT-05 | Normal action-grid matrix is adequate. Add the chosen zero-duration fixture policy and exact horizon boundary, and resolve the few underspecified fixture inputs before treating them as golden traces. |
| OT-06 | Cover each status/error path with explicitly typed required/forbidden fields, stage reason, exact legacy quotient proof and fixture dispatch. Include the narrow-but-inexact legacy counterexample and refusal skipping replay. |
| OT-07 | Keep full bounded records, raw canonical LF, replay payload and endpoint cross-binding checks. Correct the 6,430/2,500 hard thresholds and test actual maximum coherent release and fixture records after the field shapes are frozen. |
| OT-08 | Preserves static import boundaries, record invariance, separate membership/order/publication gates and runtime process/storage/credential isolation. These remain future evidence. |
| OT-09 | Nine-leaf/four-aggregate tree and rate checks are measurable. Add one-stage provenance/error assignment, signed analytics and consistent ordered sums, separate fixture counts and test per-variant common certified subsets. |

Retain ≥80% aggregate branch coverage separately for each package, ≥90% for applicable new or modified Oracle/research contract modules, assigned Oracle contract hardening, offline lock validation, Ruff, strict mypy, import-linter, packaging isolation and independently fingerprinted native WSL acceptance. This review establishes no implementation performance, coverage or acceptance results.

## Scientific approval readiness and remaining limitations

1. Restore the directed primitive/flag table and exact endpoint-map/shortcut semantics, pin early stopping and safely cap the displayed quotient before division. Keep the fixed row schedule, conservative unresolved behavior and both current caps.
2. Restore the previously exact random transformations. Specify canonical latent/result/fixture preimages and payload paths, and bind the result to the validated latent and certificate to actual persisted N/E. Remove the numerator-only legacy shortcut and supply the validated public record in legacy conversion.
3. Complete the six bounded fixture unions and eight-stage input/result/error order, including zero-duration fixture handling, exact presence/reason rules, diagnostic reducers and corrected visit ceilings. Update the affected fixture rows and verification thresholds.

The verified v0.4 digests are insufficient for scientific approval. A corrected digest-bound approval register should retain separate decisions for OD-04 replay/priors, OD-07 GFP/work/certification, OD-08 threshold/weights/width/sensitivity, OD-09 admission/actions, OD-10 research contracts/legacy and the numerical unresolved-outcome tradeoff. Scientific specification readiness, Project-Lead approval, implementation authorization and later empirical validation are separate gates. None is granted here.

Fixed one-second steps, optimistic greatest equilibrium, attenuation, priors, relative weights and the cutoff remain uncalibrated synthetic choices. Reported work is service-work loss. The original patent and mathematical materials remain unavailable, and external equivalence, calibration, prediction and novelty remain unverified. No blocker arises merely from the synthetic choices or conservative unresolved policy. Retain F09, global F10, OD-06, F01, F12, trusted-root and all other assigned acceptance obligations. F01 membership/ordering/publication and runtime Oracle separation still require evidence at their gates. Phase 4 remains blocked.

## Final Git status

```text
 M docs/PROGRESS.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.2.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.3.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.4.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.2.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.3.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.4.md
?? docs/PHASE_3C_SPECIFICATION_REPORT.md
?? docs/PHASE_3C_V02_CORRECTION_REPORT.md
?? docs/PHASE_3C_V03_CORRECTION_REPORT.md
?? docs/PHASE_3C_V04_CORRECTION_REPORT.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.1.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.2.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.3.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.4.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.1.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.2.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.3.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.4.md
```
