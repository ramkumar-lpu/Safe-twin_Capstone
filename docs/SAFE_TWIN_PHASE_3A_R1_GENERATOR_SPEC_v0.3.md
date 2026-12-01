# SAFE-TWIN | Phase 3A-R1 — Generator Specification v0.3

**Status:** PROPOSED FOR INDEPENDENT REVIEW — NOT AUTHORIZED  
**Foundation:** `64460759b952a00ac271fddcec1f9de928ae38e6`  
**Scope:** deterministic, unlabeled, synthetic development candidates only.

## 1. Authority and change control

Inputs: PHASE_3_OPEN_DECISIONS.md (OD-01–10, CD-01–04); PHASE_3_REQUIREMENTS_TRACEABILITY.md (P3-REQ-01–15); PHASE_3_SCIENTIFIC_SPECIFICATION.md; PHASE_3_IMPLEMENTATION_PLAN.md; ground_truth.yaml; RESEARCH_SPECIFICATION.md; SAFE_TWIN_PHASE_3A_REVIEW_SPEC.md (v0.1); the initial and focused independent scientific reviews in the project conversation. This document incorporates the focused review corrections. All new conventions below are proposed synthetic design choices, not empirical estimates or recovered patent definitions. Literature motivation and limitations from v0.1 remain; no new literature claims. Actual local source is not available to this author: Codex must check every field and canonical serializer against the checkpoint before acceptance. Any incompatibility blocks approval, not permission to silently adapt.

Preserve effective config 0.2.2, proposed 0.2.3-proposed, A001 unapplied, natural prevalence 0.15–0.30, targeted borderline 0.18–0.22, tags 500/1250, rho_target null, seed 42, Mode B pending, benchmark hashes null, execution disabled. Do not modify original YAML or scientific configuration schema. Generator profile is a separate versioned research-only specification, not an amendment. No production behavior, dependencies, tests, commits or deployment authorized by this document.

## 2. Observable dictionary and exact support (OD-01/02)

| Field | Meaning and generation support |
|---|---|
| resource_type | literal `service` |
| capacity C | aggregate nominal configured fleet capacity, synthetic work units/s; equal-sized replicas; profile support 100–10000 inclusive; random output 100–9990 on the discrete grid below |
| current_load D | offered demand rate, not measured throughput; remains meaningful for stopped services; profile support 0–12000 inclusive; random maximum 11988 |
| redundancy_count r | configured additional replicas beyond one primary; integer 0–4; general synthetic support capped at 999 to permit total fleet <=1000 |
| state | running, degraded, stopped; configured fleet remains present when stopped; unknown excluded from random support |
| criticality | low, medium, high, critical; ordinal policy category, no approved numeric weights yet |
| features | exactly service_role and tier; omit region and availability_zone; order by key |
| snapshot_version | integer 1; independent initial snapshots, not a live history |
| public inputs | exactly enable_cascading_check=True, simulation_horizon_steps=30, traffic_profile=nominal; order by key |

Per-replica nominal rate C/(r+1). Scale target is total configured replicas, including zero; scale preserves original per-replica nominal rate as proposed convention. Availability of configured replicas is not implied by r. Recovery, primary failure and reserve activation are Oracle decisions, not public generation. Horizon N=30 steps, dt=1 synthetic second; interval t covers [t,t+1), t=0..29. No actual execution. Zero capacity, unknown, extreme bounds, singleton and two-node graphs belong to separately named structural fixtures, not random candidates or automatically supported Oracle inputs.

## 3. Exact deterministic random protocol

Use SHA-256 counter streams (stdlib, no new dependency), not platform-dependent distribution libraries. This replaces the unspecified PRNG in v0.1. Define J(x) as UTF-8 ASCII JSON with sorted object keys, separators comma/colon, ensure_ascii=True, allow_nan=False; seed messages contain only ASCII strings and integers. Public root seed is unsigned 64-bit integer 42 for the fixed profile; reject bool, negative, overflow. Index integer 0..999; reject bool. Domain strings below are exact. For each independent stream, counter starts at 0. Next word = unsigned big-endian integer of first 8 bytes of SHA256(J(["safe-twin-public-v0.2",seed,index,domain,counter])); increment counter. Counters 0 through 4095 are usable. Each word consumed, including a word rejected by sampling, advances the counter once. Requesting word 4097 fails before hashing. No fallback seed or retries of whole candidates. Keep the exact v0.2 seed and environment namespaces and draw laws as specified here. The v0.3 profile digest changes. Replay matches prior interpretations only where their draw consumption and canonical bytes match this specification.

`randbelow(m)` for positive integer m <= 2^64: draw word x until x < 2^64 - (2^64 mod m), return x mod m. `integer(a,b)=a+randbelow(b-a+1)`. `choose(list)` uses randbelow(length), even for singleton. `weighted(items,weights)` draws randbelow(sum integer weights), selects first cumulative weight strictly greater than draw. Shuffle uses descending Fisher-Yates i=n-1..1, swap i with randbelow(i+1). Validate arguments before drawing. Numeric arguments must be actual integers, excluding bool. Require 1 <= m <= 2^64, a <= b with span in [1, 2^64], nonempty ordered selection lists of length at most 2^64, and one strictly positive integer weight per item with sum at most 2^64. Perform all bounds, sums and the rejection limit in mathematical integer arithmetic without wraparound. When m divides 2^64 the limit is 2^64 and every word is accepted. Lists are explicitly ordered; never iterate sets or unordered maps for draws. Streams are independent by domain separation in the pseudorandom construction, not a proof of statistical independence. Domain labels: `size`, `family`, `resource/<i>` (decimal index no leading zeros), `topology`, `permute`, `action`. No hidden seed accepted by any public function.

For exact portable numeric sampling, replace continuous log-uniform and scaled Beta(2,2) by documented discrete approximations. Capacity: choose decade d uniformly from [2,3], mantissa m uniformly integer 100..999; Set C_int = m times the integer multiplier 1 for d=2 or 10 for d=3. Set capacity = float(C_int), exactly representable as binary64 (100..9990). This is decade-balanced, NOT log-uniform within decades; intentionally revised for exact arithmetic. Utilization: draw three independent integers 0..1200, take median u; Set milli_load = C_int*u using integer arithmetic, then current_load = milli_load / 1000 using correctly rounded binary64 division (nearest, ties to even). The exact rational rate is already on the thousandth grid. Apply no further decimal rounding. Median-of-three discrete uniforms approximates scaled Beta(2,2), not exact continuous law. C is integer-valued float. D max 11988. No transcendental math or implicit rounding. These choices change v0.1 priors and require approval.

## 4. Joint sampling procedure

1. n=integer(5,50) from size stream. Family weighted [layered,hotspot,cyclic] weights [5,3,2] from family stream.
2. For each internal node i=0..n-1, use its own resource/i stream in this exact order: decade, mantissa, three utilization draws, r=integer(0,4), state weighted [running,degraded,stopped] [80,15,5], criticality choose [low,medium,high,critical], role choose [api,worker,store,gateway], tier choose from corresponding list below. The ordered pseudorandom draws implement the stated synthetic sampling law, including tier conditional on role, D conditional on C, and topology/action conditional on public inputs.

| Role | Uniform tier choices in order |
|---|---|
| api | core, edge |
| worker | batch, auxiliary |
| store | core, auxiliary |
| gateway | edge, core |

3. Generate graph per section 5 using internal indices. Roles do not constrain edges; this is a deliberate simplified model, not a claim about real microservice semantics.
4. Shuffle list [0..n-1] using permute stream. Assign internal node i the public rank permutation[i]; resource ID `res-` plus four-digit zero-padded rank. Environment ID `env-` plus first 32 hex chars of SHA256(J(["safe-twin-env-v0.2",seed,index])). IDs contain no family, topological rank, state or hidden fields. Sort resources by public ID; map and sort edges by (source_id,target_id,relation_type).
5. Select action and target per section 6 using action stream. Assemble exact public inputs, validate contracts from primitives, compute existing action digest via authoritative helper. Construct scenario ID per section 7. Return one candidate; never filter by consequences or hidden metadata.

## 5. Topology algorithm (OD-03)

Relation literal `depends_on` (identifier string, not enum); edge i->j means consumer i requires provider j. No self-loops, duplicate pairs, dangling endpoints. All lists of eligible internal indices ascending. Maintain incoming degree counts, update immediately after every insertion. For i=0..n-2: draw randbelow(4); if zero, immediately continue to the next node without drawing a provider, optional-edge gate or optional provider. Otherwise choose one j>i: uniform for layered/cyclic, weight 1+current incoming degree for hotspot. Insert i->j and immediately increment the provider’s incoming degree. If at least one unused j>i remains, consume one randbelow(10); if <3 choose and insert one additional distinct provider, using the updated incoming degrees for hotspot weights. Increment the optional provider’s incoming degree immediately after insertion. No extra-edge draw when no eligible provider remains. For cyclic family only: if graph empty insert 0->1 without a draw and increment its provider’s incoming degree. Sort existing pairs lexicographically; consume one uniform selection even for a singleton; insert the selected pair’s reverse and update its provider’s incoming degree. Exactly one reverse insertion; guaranteed cycle, not a general model of cyclic systems. Layered/hotspot are DAGs. Before reversal there are at most 2n-3 forward edges for n>=2, including the fallback case. Reversal yields at most 2n-2, hence at most 98 for n<=50 and below the contract’s 2000-edge cap. No enforced connectivity or global sink. For structural fixtures n=1 empty, n=2 explicit no-edge, one-edge and two-cycle fixtures; not part of random family law. Report degree, component, depth for DAGs and SCC sizes offline, not in engine records. Cyclic solver deferred; no availability computed here.

## 6. Complete public action generation (OD-05)

Action category choose uniformly in order START_SERVICE, STOP_SERVICE, RESTART_SERVICE, SCALE_SERVICE, UPDATE_CONFIGURATION, DELETE_SERVICE. Every category eligible for every generated service state (running/degraded/stopped); intentionally includes no-op, potentially refused and out-of-Oracle-support requests. Choose target uniformly from sorted resource IDs. This is candidate eligibility, not permission to execute or a claim of Oracle support. No category resampling. All discriminators explicit matching action_type. Parameter draws in table order, all values exact typed primitives.

| Action | Parameters and sampling | Deferred intervention obligation |
|---|---|---|
| START_SERVICE | graceful_timeout_s float choose [1.0,5.0,30.0,60.0] | timeout/recovery, already running/degraded behavior |
| STOP_SERVICE | force bool choose [False,True]; drain_timeout_s float choose [0.0,1.0,5.0,30.0,60.0], independent of force | force/drain precedence, zero and beyond-horizon timing |
| RESTART_SERVICE | rolling bool choose [False,True] | rolling fleet scheduling, stopped/degraded semantics |
| SCALE_SERVICE | target_replicas int choose sorted unique set {0,1,r+1,r+2,max(0,r),2*(r+1)}, where r is the selected target’s redundancy_count | equal target, provisioning, stable replica identity, removal and stopped behavior |
| UPDATE_CONFIGURATION | config_key literal `capacity_factor`; config_value float choose [0.5,0.75,1.0,1.25] | proposed dimensionless nominal capacity multiplier, not a real config key; exact interaction with hidden factors and timing pending |
| DELETE_SERVICE | confirm_cascade bool choose [False,True] | refusal versus deletion, dependency retention and explicit invariant |

No arbitrary config keys, shell commands, real service identifiers or credentials. Schema-valid inputs outside this finite generation profile are not silently accepted as supported simulation inputs. All six categories retained even if future Oracle cannot label some; explicit outcome status and denominators required before 3C/3D. Existing action digest must bind exact parameters, target, environment and schema version; never recompute an incoming digest to hide tampering. The source accepts the listed typed values and identifier strings. Times are finite floats, with start in (0,600] and stop drain in [0,600]; scale accepts integers in [0,1000]. The key and ID formats match SAFE_IDENTIFIER_PATTERN. No silent parameter omission.

## 7. Identity, canonical bytes and public artifacts

Use schema version 1.0.0 and the existing compute_action_digest() unchanged. Validate nested public fields from bounded primitives and build the complete EngineScenario envelope with all fields except scenario_id. Include schema_version, observable_environment, proposed_action (including its digest), and public_simulation_inputs. For nested validated models use model_dump(mode="json", by_alias=False, exclude_unset=False, exclude_defaults=False, exclude_none=False). Preserve the specified array order.

The research-side canonical encoder first applies safe_twin.contracts._common.normalize_json_value() to validated JSON-mode primitives. This converts sequences to arrays, rejects nonfinite floats and normalizes signed zero to 0.0. Then use json.dumps with sort_keys=True, separators=(",", ":"), ensure_ascii=False and allow_nan=False, followed by UTF-8 encoding without BOM. The config-specific serializer is used only through the EffectiveConfig hashing helper. Hash the envelope bytes with SHA-256, insert the lowercase hex ID, then validate the complete EngineScenario. For supported external profile records, enforce the bounded input and profile checks, verify the supplied action digest through the action validator, independently recompute the scenario ID, and reject either mismatch without replacement. If an external record is authenticated as a specific generated index, also compare its canonical bytes with that index’s expected record. Replay is pinned to CPython 3.11.18 and the exact approved uv.lock, with the foundation checkpoint and approved generator release recorded. Cross-runtime float-byte equivalence is outside the replay guarantee.

### 7.1 Trusted approval inputs

The Project Lead approves a release record outside this specification, controlled by the trusted research caller. It identifies the exact approved raw UTF-8 profile bytes, the accepted uv.lock bytes from the approved foundation checkout, and the canonical public EffectiveConfig digest. Compute the profile and lock hashes directly from those raw bytes, with no line-ending normalization. Compute the config digest from the validated public projection of canonical effective 0.2.2 with A001 unapplied using compute_core_config_sha256(). This hashes canonical config data excluding its hashes field. Compare the three computed digests with the externally approved release record before generation and reject drift. A version or seed match alone is insufficient. Neither this specification nor caller-supplied request data supplies trusted digest values. No digest is embedded in the file whose bytes it hashes.

### 7.2 Pool and in-memory artifacts

Generate exactly one candidate for each index 0..999 in ascending order. Fixtures are separate. Duplicate scenario or environment IDs fail the entire pool; no deduplication, replacement or partial output. Future splits need separate approved public seed domains and structural overlap checks. The future restricted join tuple (scenario_id, latent realization index, model version) stays offline.

Public JSONL consists of complete canonical scenario bytes, including scenario_id, with exactly one LF per record including the last, no BOM and no blank lines. Count all bytes including delimiters against the 64 MiB pool cap as each record is added. The public manifest is an object with exactly these keys and values:

| Key | Value |
|---|---|
| generator_version | String `safe-twin-phase-3b-generator-v0.3` |
| profile_sha256 | Lowercase SHA-256 of exact approved profile bytes |
| effective_config_sha256 | Lowercase canonical public config digest verified in §7.1 |
| foundation_checkpoint | String `64460759b952a00ac271fddcec1f9de928ae38e6` |
| public_seed | JSON integer 42 |
| candidate_count | JSON integer 1000, verified against the complete pool |
| public_dataset_sha256 | Lowercase SHA-256 of complete JSONL bytes including every LF |
| python_version | String `3.11.18`, verified on CPython before generation |
| lock_sha256 | Lowercase SHA-256 of the exact approved lock bytes |

Encode the manifest with the same canonical encoder and append exactly one LF. Include that LF in the 64 KiB manifest cap. No restricted hashes, seeds, cohort or outcome-dependent metadata. 3B returns only bounded in-memory records, JSONL and manifest bytes. Filesystem publication is deferred to 3D and requires separate authorization and a reviewed trusted-root, descriptor-relative, atomic no-replace writer design. No publication path or writer belongs in 3B.

## 8. Security and module boundaries

`research/src/safe_twin_research/scenarios/` contains config, rng, observable, topology, actions, generator and public-only serialization. No import of oracle, restricted contracts, offline selection or production execution. Only validated EffectiveConfig and public profile enter generation. Future `offline/` orchestration owns joins, mixed provenance and restricted manifests; `oracle/` owns latent and consequence. Production-to-research ban retained. Separate public root and independently generated restricted root (at least 256 bits from OS CSPRNG, stored only in restricted replay environment) for future latent generation; never derive restricted root from public seed or public ID. Restricted selection has separate domain/key. No secret generation in 3B. Future F12 process/storage/credential separation mandatory before Oracle artifact consumption.

F01 conditional functional noninterference: for fixed public inputs and randomness, all permitted hidden perturbations leave public bytes unchanged; not unconditional statistical independence. Public pool membership and order outcome-blind; offline targeted selection cannot change online export. IDs, filenames, counts and manifests tested separately for membership leakage. Public replay intentionally reveals public family generation if seed known; family is not hidden label, but engine receives only scenario records, not replay manifest. Do not claim graph family is unidentifiable from public topology. F01 remains open until actual generator, projection and persisted artifact tests independently pass in 3E.

## 9. Engineering requirements and acceptance tests

Proposed APIs include generate_public(validated_profile, effective_config, index), generate_pool(...) and bounded serialization. Generated trusted typed records may be serialized after validation. External profile input is accepted only as bounded UTF-8 JSON bytes or exact primitive trees. Reject unchecked model instances and custom containers at this boundary without dumping or coercing them. Validate EffectiveConfig from trusted bounded primitives or trusted validated projection and verify §7.1 before generation.

### 9.1 Per-record preflight and independent output limits

- Limit incoming JSON to 1 MiB before decoding and bound emitted canonical record bytes, including LF, to 1 MiB. Reject invalid UTF-8, duplicate object keys, and non-JSON numeric constants. Enforce depth during bounded parsing, before building or traversing an excessive tree. Reject numeric tokens longer than 128 ASCII bytes before conversion, counting signs, decimal point and exponent notation; exact decoded integers must be in [-2^63, 2^64-1]. Use CPython binary64 for finite JSON floating-point tokens.
- For one primitive record, count one visit for every object, array, scalar value and object key. Root depth is 0. Each key, member value or array element is at parent depth plus one. Reject upon exceeding 100,000 visits or depth 32. For Python primitives accept only exact dict, list, str, int, float, bool and None types and exact string keys. Reject nonfinite floats, unsupported types and cycles. Count repeated references once per occurrence, with cycle detection on the current ancestry. Cap UTF-8 length of every key and string value at 1,024 bytes, and aggregate key/value string UTF-8 bytes at 1 MiB within a primitive tree. Check character length before encoding any string that could exceed its byte limit. Apply equivalent bounds during JSON intake.
- Apply the visit budget once per primitive-record preflight, never cumulatively across nested model scans or the complete pool. Check model and exact profile support after preflight, including generation-specific types, collections and action allowlists. The wider 500-resource/2,000-edge source shape, even with four features per resource, takes approximately 32,500 visits before the small scenario envelope. The per-record byte/string limits apply to research profile intake only. They are not new limits on general production contracts, which can accept longer strings or wider integers.
- Enforce independent limits of 1,000 candidate records, 64 MiB exact JSONL bytes including LFs, and 64 KiB manifest bytes including its LF. Check before accepting each contribution or returning any result. At the 50-resource and 98-edge generation maxima, the fixed short ASCII identifiers, two features and bounded scalars leave ample room under 64 KiB per generated record, so the 1,000-record pool fits under 64 MiB. Require a conservative size-bound check and maximum-shape tests in implementation. On budget exhaustion reject without a partial dataset.
- This research-local preflight addresses the authorized profile boundary only. Global F10 remediation requires separately authorized shared changes, including any aggregate guard in validate_finite_numbers(), scan_forbidden_keys() or nested model validation. Keep the foundation obligation open until independently verified.

| Test | Required evidence |
|---|---|
| T01 schema | 1000 candidates validate strictly, exact fields/types, no forbidden keys recursively; every action digest verifies |
| T02 randomness | Independent seed-message byte and SHA-256 word vectors; rejection/weighted/shuffle vectors, rejected-word accounting and exhaustion before word 4097 hashes; invalid seed/index and bounds |
| T03 numeric | Independent integer-to-binary64 vectors, C/D discrete support and exact median transform; bounds, float type, stopped offered demand, replica semantics |
| T04 topology | Independent primary skip, optional-edge draw consumption and empty cyclic fallback vectors; deterministic edge order, endpoint/duplicate/self checks, DAG and cyclic properties, multiple sinks possible, permuted IDs |
| T05 action | forced fixtures for all six categories, every parameter choice and each state; exact scale deduplication and config allowlist; no ignored fields in serialized digest |
| T06 bytes | independent reference vectors for indices 0,1,999; compare fresh processes, PYTHONHASHSEED values and shuffled generation order; canonical output unchanged; signed-zero, float spelling, all six typed actions and supplied scenario ID/digest verification vectors |
| T07 pool | exact 1000 indices, no replacement, collision failure, fixed order, independent complete JSONL and manifest hash vectors, record/pool budget exhaustion and exact LF accounting; fixtures excluded |
| T08 isolation | AST/import contracts, negative hidden input tests, no Oracle import or execution calls, production wheel/sdist exclusion retained |
| T09 trust | unchecked model, nested tampering, maximum legitimate primitive records, per-record work/depth/byte/string limits, nonfinite input and signed zero; no 3B file writer |
| T10 distribution | analytic support checks and report realized counts; no exact quota, no prevalence calculation or tuning; statistical checks diagnostic not flaky pass gates |
| T11 provenance | public-only API and bytes now; paired hidden perturbations, projection, membership and persisted artifact checks remain mandatory in 3D/3E |

No golden vectors fabricated here: independently calculate and cross-check during authorized implementation. Focused tests during 3B; Ruff, Mypy strict, import-linter, uv lock check, >=90% branch on modified generator/security modules including actions.py; retain >=80% branch each package. Full native fingerprinted verification at phase acceptance, not repeated mounted-drive runs. F02 trusted root/descriptor containment, F03 fail-closed amendments, F04 research CI path, F06 canonical hashing, F07 request/config/cost/evidence binding before reliance, F08 state consistency, F09 clean-runner build proof before freeze, F11 docs alignment and F12 runtime Oracle separation before consuming restricted artifacts all retained. Loader and Oracle >=90% backlog retained for applicable milestones.

## 10. Binding milestone proposal (resolves contradictory gate language)

Upon explicit Project-Lead approval this is the normative register and supersedes conflicting milestone language in the earlier Phase 3A documents and PROGRESS.md. It does not supersede the accepted foundation conditions or itself authorize any implementation. Align historical status text only under separate authorization. No deferred gate is waived.

| Gate | Required decisions | Status |
|---|---|---|
| 3A-R1 review | OD-01/02/03/05, CD-01–04, P3-REQ-01–07 and applicable 13–15 | proposed here, independent review and lead approval pending |
| 3B | approved v0.3 and trusted release bindings, source compatibility, explicit scoped implementation authorization | not authorized; unlabeled development candidates only |
| 3C | OD-04/07/08/09/10, P3-REQ-10–12 | blocked until separate mathematical specification and approval |
| 3D | OD-06, P3-REQ-08/09, full provenance and selection protocol | blocked until statistical definitions approved |
| 3E | F01/F12 and all applicable foundation conditions, independent native verification | blocked |
| 4 | independent 3E acceptance, verified F01 provenance exit evidence and explicit Project-Lead Phase 3 acceptance | blocked |
| 8/9 | Mode B, preregistration, clean build proof, freeze and confirmatory authorization | blocked; no A001 application |

## 11. Deferred blockers — no waiver

3C: typed indexed latent catalog, shared exogenous draws and baseline evolution; exact recovery timing, scale replica identities, rolling/drain/timeout/config/delete semantics; greatest-fixed-point selection and certified cyclic error bounds (residual-only rule in v0.1 rejected); DAG reference, near-unit cycles, zero-demand readiness; gross incremental weighted service-work estimand versus net and absolute losses, direct/downstream diagnostics, affected IDs tolerance; threshold/weights sensitivity, zero exposure, explicit invariant definition, numerical uncertainty and invalid/refused/unsupported outcomes separate; versioned unlabeled Oracle input and labeled output, nested validation, membership/uniqueness and migration. No c_true or harm_label generation now. v0.1 threshold .05 and weights 1/2/4/8 are not approved. No claim of queueing, unique requests, real-world causal identification or safety.

3D: define borderline denominator and recruitment, tag units/overlap, rho variables and feasible dependence model, balance, inclusion probabilities, natural versus targeted estimands, unresolved counts, offline selection and membership noninterference; natural pilot prevalence measured not forced, no hidden tuning to hit canonical range. 1000 candidates are not power-justified. Hand fixtures separate (v0.1 proposed 200, not a mandatory quota). Final sample size, clustered inference, paired FAR discordance, calibration population, cost/coverage and multiplicity remain Phase 8. No held-out reuse or freeze. Original patent/math source still missing; no novelty or empirical validity claim.

## 12. Traceability and review disposition

OD-01/02/03/05: exact candidate rules sections 2–6; OD-04/07/08/09/10 deferred section 11; OD-06 development count only, statistical blocker retained. CD-01 six actions; CD-02 separate F2/sandbox; CD-03 current contracts authoritative subject to compatibility; CD-04 no final targets. P3-REQ-01 synthetic scope; 02 RNG/bytes; 03/04 dictionary; 05 graph; 06 actions; 07 assembly; 08/09 deferred; 10–12 deferred; 13 functional noninterference and later evidence; 14 isolation; 15 hardening. Every proposal requires explicit lead acceptance after independent review. Final verdict: SPECIFICATION_REVISED_FOR_REVIEW, NOT IMPLEMENTATION_AUTHORIZED. No generator, tests or experiments were run during this documentation correction. The working-tree checkpoint and source contracts were checked read-only.
