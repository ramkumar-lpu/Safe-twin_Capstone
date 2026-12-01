# SAFE-TWIN | Phase 3A-R1 — Generator Specification v0.2

**Status:** PROPOSED FOR INDEPENDENT REVIEW — NOT AUTHORIZED  
**Foundation:** `64460759b952a00ac271fddcec1f9de928ae38e6`  
**Scope:** deterministic, unlabeled, synthetic development candidates only.

## 1. Authority and change control

Inputs: PHASE_3_OPEN_DECISIONS.md (OD-01–10, CD-01–04); PHASE_3_REQUIREMENTS_TRACEABILITY.md (P3-REQ-01–15); PHASE_3_SCIENTIFIC_SPECIFICATION.md; PHASE_3_IMPLEMENTATION_PLAN.md; ground_truth.yaml; RESEARCH_SPECIFICATION.md; SAFE_TWIN_PHASE_3A_REVIEW_SPEC.md (v0.1); Codex independent scientific review (Pasted text(6).txt), especially sections 1–7. All new conventions below are proposed synthetic design choices, not empirical estimates or recovered patent definitions. Literature motivation and limitations from v0.1 remain; no new literature claims. Actual local source is not available to this author: Codex must check every field and canonical serializer against the checkpoint before acceptance. Any incompatibility blocks approval, not permission to silently adapt.

Preserve effective config 0.2.2, proposed 0.2.3, A001 unapplied, natural prevalence 0.15–0.30, targeted borderline 0.18–0.22, tags 500/1250, rho_target null, seed 42, Mode B pending, benchmark hashes null, execution disabled. Do not modify original YAML or scientific configuration schema. Generator profile is a separate versioned research-only specification, not an amendment. No production behavior, dependencies, tests, commits or deployment authorized by this document.

## 2. Observable dictionary and exact support (OD-01/02)

| Field | Meaning and generation support |
|---|---|
| resource_type | literal `service` |
| capacity C | aggregate nominal configured fleet capacity, synthetic work units/s; equal-sized replicas; positive float 100–10000 |
| current_load D | offered demand rate, not measured throughput; remains meaningful for stopped services; float 0–12000 |
| redundancy_count r | configured additional replicas beyond one primary; integer 0–4; general synthetic support capped at 999 to permit total fleet <=1000 |
| state | running, degraded, stopped; configured fleet remains present when stopped; unknown excluded from random support |
| criticality | low, medium, high, critical; ordinal policy category, no approved numeric weights yet |
| features | exactly service_role and tier; omit region and availability_zone; order by key |
| snapshot_version | integer 1; independent initial snapshots, not a live history |
| public inputs | exactly enable_cascading_check=True, simulation_horizon_steps=30, traffic_profile=nominal; order by key |

Per-replica nominal rate C/(r+1). Scale target is total configured replicas, including zero; scale preserves original per-replica nominal rate as proposed convention. Availability of configured replicas is not implied by r. Recovery, primary failure and reserve activation are Oracle decisions, not public generation. Horizon N=30 steps, dt=1 synthetic second; interval t covers [t,t+1), t=0..29. No actual execution. Zero capacity, unknown, extreme bounds, singleton and two-node graphs belong to separately named structural fixtures, not random candidates or automatically supported Oracle inputs.

## 3. Exact deterministic random protocol

Use SHA-256 counter streams (stdlib, no new dependency), not platform-dependent distribution libraries. This replaces the unspecified PRNG in v0.1. Define J(x) as UTF-8 ASCII JSON with sorted object keys, separators comma/colon, ensure_ascii=True, allow_nan=False; seed messages contain only ASCII strings and integers. Public root seed is unsigned 64-bit integer 42 for the fixed profile; reject bool, negative, overflow. Index integer 0..999; reject bool. Domain strings below are exact. For each independent stream, counter starts at 0. Next word = unsigned big-endian integer of first 8 bytes of SHA256(J(["safe-twin-public-v0.2",seed,index,domain,counter])); increment counter. Maximum 4096 words per stream, fail explicitly on exhaustion. No fallback seed or retries of whole candidates.

`randbelow(m)` for positive integer m <= 2^64: draw word x until x < 2^64 - (2^64 mod m), return x mod m. `integer(a,b)=a+randbelow(b-a+1)`. `choose(list)` uses randbelow(length), even for singleton. `weighted(items,weights)` draws randbelow(sum integer weights), selects first cumulative weight strictly greater than draw. Shuffle uses descending Fisher-Yates i=n-1..1, swap i with randbelow(i+1). Lists always explicitly ordered; never iterate sets or unordered maps for draws. Streams are independent by domain separation in the pseudorandom construction, not a proof of statistical independence. Domain labels: `size`, `family`, `resource/<i>` (decimal index no leading zeros), `topology`, `permute`, `action`. No hidden seed accepted by any public function.

For exact portable numeric sampling, replace continuous log-uniform and scaled Beta(2,2) by documented discrete approximations. Capacity: choose decade d uniformly from [2,3], mantissa m uniformly integer 100..999; C=m*10^(d-2) as float (100..9990). This is decade-balanced, NOT log-uniform within decades; intentionally revised for exact arithmetic. Utilization: draw three independent integers 0..1200, take median u; D=round-half-even(C*u/1000 to 3 decimal places), computed as integer milli-work rate C*u then divide by 1000 once to binary64. Median-of-three discrete uniforms approximates scaled Beta(2,2), not exact continuous law. C is integer-valued float. D max 11988. No transcendental math or implicit rounding. These choices change v0.1 priors and require approval.

## 4. Joint sampling procedure

1. n=integer(5,50) from size stream. Family weighted [layered,hotspot,cyclic] weights [5,3,2] from family stream.
2. For each internal node i=0..n-1, use its own resource/i stream in this exact order: decade, mantissa, three utilization draws, r=integer(0,4), state weighted [running,degraded,stopped] [80,15,5], criticality choose [low,medium,high,critical], role choose [api,worker,store,gateway], tier choose from corresponding list below. All draws independent by construction except specified conditional tier, D conditional on C, and topology/action conditional on public inputs.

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

Relation literal `depends_on` (identifier string, not enum); edge i->j means consumer i requires provider j. No self-loops, duplicate pairs, dangling endpoints. All lists of eligible internal indices ascending. Maintain incoming degree counts, update immediately after every insertion. For i=0..n-2: draw randbelow(4); if zero, skip primary edge (allows multiple sinks and disconnected components). Otherwise choose one j>i: uniform for layered/cyclic, weight 1+current incoming degree for hotspot. Insert i->j. If at least one unused j>i remains, draw randbelow(10); if <3 choose one additional distinct provider using same selection law and insert. No extra-edge draw when no eligible provider remains. For cyclic family only: if graph empty insert 0->1; sort existing pairs lexicographically, choose one pair uniformly, insert its reverse. Exactly one reverse insertion; guaranteed cycle, not a general model of cyclic systems. Layered/hotspot are DAGs. At n<=50 edges <=99, below 2000. No enforced connectivity or global sink. For structural fixtures n=1 empty, n=2 explicit no-edge, one-edge and two-cycle fixtures; not part of random family law. Report degree, component, depth for DAGs and SCC sizes offline, not in engine records. Cyclic solver deferred; no availability computed here.

## 6. Complete public action generation (OD-05)

Action category choose uniformly in order START_SERVICE, STOP_SERVICE, RESTART_SERVICE, SCALE_SERVICE, UPDATE_CONFIGURATION, DELETE_SERVICE. Every category eligible for every generated service state (running/degraded/stopped); intentionally includes no-op, potentially refused and out-of-Oracle-support requests. Choose target uniformly from sorted resource IDs. This is candidate eligibility, not permission to execute or a claim of Oracle support. No category resampling. All discriminators explicit matching action_type. Parameter draws in table order, all values exact typed primitives.

| Action | Parameters and sampling | Deferred intervention obligation |
|---|---|---|
| START_SERVICE | graceful_timeout_s float choose [1.0,5.0,30.0,60.0] | timeout/recovery, already running/degraded behavior |
| STOP_SERVICE | force bool choose [False,True]; drain_timeout_s float choose [0.0,1.0,5.0,30.0,60.0], independent of force | force/drain precedence, zero and beyond-horizon timing |
| RESTART_SERVICE | rolling bool choose [False,True] | rolling fleet scheduling, stopped/degraded semantics |
| SCALE_SERVICE | target_replicas int choose sorted unique set {0,1,r+1,r+2,max(0,r),2*(r+1)} | equal target, provisioning, stable replica identity, removal and stopped behavior |
| UPDATE_CONFIGURATION | config_key literal `capacity_factor`; config_value float choose [0.5,0.75,1.0,1.25] | proposed dimensionless nominal capacity multiplier, not a real config key; exact interaction with hidden factors and timing pending |
| DELETE_SERVICE | confirm_cascade bool choose [False,True] | refusal versus deletion, dependency retention and explicit invariant |

No arbitrary config keys, shell commands, real service identifiers or credentials. Schema-valid inputs outside this finite generation profile are not silently accepted as supported simulation inputs. All six categories retained even if future Oracle cannot label some; explicit outcome status and denominators required before 3C/3D. Existing action digest must bind exact parameters, target, environment and schema version; never recompute an incoming digest to hide tampering. Source audit reports typed bounds 600s, target replicas 0..1000 and identifier config key; Codex must verify literal `capacity_factor` and all ID formats against actual regex and strict types. No silent parameter omission.

## 7. Identity, canonical bytes and public artifacts

Use actual validated model schema version (expected 1.0.0). Construct public scenario ID = SHA256 of canonical bytes of complete EngineScenario primitive payload excluding only scenario_id, including schema_version, observable_environment, proposed_action (including action_digest), public_simulation_inputs. Use existing foundation canonical serialization helper, not a second conflicting serializer. Normative expected encoding: JSON-mode primitive dump with all defaults, sorted object keys, compact separators, UTF-8, finite floats, normalized signed zero; tuple order as sections 2/4. Codex must verify exact helper options and float representation; if incompatible, revise this document before coding. Replay scope pinned CPython 3.11.18 and accepted uv.lock, no claim of cross-version float-byte stability. Seed encoding J is independent of contract serializer and uses no floats. Record profile version and SHA256 of exact approved specification bytes (not self-embedded), effective public config digest and checkpoint. Verify seed 42 and profile identity before generating.

One public candidate per index 0..999. No train/test split or held-out generation in 3B. All development candidates; fixtures separate and never included in prevalence/calibration. Duplicate scenario IDs or environment IDs within pool fail entire export; no silent deduplication or replacement. Future splits require separate approved public seed domains and duplicate/structural overlap checks, not merely distinct IDs. No repeated latent evaluations in 3B. Future restricted join key (scenario_id, latent realization index, model version) stays offline.

Public JSONL: canonical scenario bytes followed by LF, index order, no BOM or blank lines. Public manifest exact allowed keys: generator_version, profile_sha256, effective_config_sha256 (public EffectiveConfig only), foundation_checkpoint, public_seed, candidate_count, public_dataset_sha256, python_version, lock_sha256. No restricted hashes, latent seeds, cohort/stratum/rho or outcome-dependent counts. Manifest canonical JSON + LF. Public generator returns bytes/records; optional development export uses trusted caller-selected absolute root and fixed filenames `public_scenarios.jsonl`, `public_manifest.json`; no request paths. Exclusive new directory, descriptor-relative nofollow regular-file writes, bounded bytes (64 MiB total candidate file, 64 KiB manifest), atomic publish of completed directory or fail without publishing partial dataset; no overwrite. Codex must check platform support and approve concrete safe writer design before filesystem implementation; in-memory serialization is sufficient for 3B if writer explicitly deferred to 3D. Never use real system action execution.

## 8. Security and module boundaries

`research/src/safe_twin_research/scenarios/` contains config, rng, observable, topology, actions, generator and public-only serialization. No import of oracle, restricted contracts, offline selection or production execution. Only validated EffectiveConfig and public profile enter generation. Future `offline/` orchestration owns joins, mixed provenance and restricted manifests; `oracle/` owns latent and consequence. Production-to-research ban retained. Separate public root and independently generated restricted root (at least 256 bits from OS CSPRNG, stored only in restricted replay environment) for future latent generation; never derive restricted root from public seed or public ID. Restricted selection has separate domain/key. No secret generation in 3B. Future F12 process/storage/credential separation mandatory before Oracle artifact consumption.

F01 conditional functional noninterference: for fixed public inputs and randomness, all permitted hidden perturbations leave public bytes unchanged; not unconditional statistical independence. Public pool membership and order outcome-blind; offline targeted selection cannot change online export. IDs, filenames, counts and manifests tested separately for membership leakage. Public replay intentionally reveals public family generation if seed known; family is not hidden label, but engine receives only scenario records, not replay manifest. Do not claim graph family is unidentifiable from public topology. F01 remains open until actual generator, projection and persisted artifact tests independently pass in 3E.

## 9. Engineering requirements and acceptance tests

Proposed APIs: generate_public(validated_profile, effective_config, index)->EngineScenario; generate_pool(...)->ordered tuple; serialize_public(record)->bytes. Reject invalid seed/index/profile/config, unsupported bounds, malformed primitive values, digest mismatch, work-budget exhaustion and collisions with typed errors; no partial success or safe label. F05 reconstruct from primitives and validate nested models, or prove revalidate_instances policy; do not trust model_construct/model_copy. F10 bound aggregate traversal before serialization/validation of untrusted inputs (proposed 100000 visits, depth 32, count keys and values, reject cycles, nonfinite values and unsupported types; Codex check compatibility with legitimate existing maximum payloads before modifying shared helper). Scope any production helper/test hardening separately and explicitly in implementation approval, no research logic in production.

| Test | Required evidence |
|---|---|
| T01 schema | 1000 candidates validate strictly, exact fields/types, no forbidden keys recursively; every action digest verifies |
| T02 randomness | SHA256 word and rejection/weighted/shuffle reference vectors; counter exhaustion, invalid seed/index, deterministic replay |
| T03 numeric | C/D discrete support and exact median transform; bounds, float type, stopped offered demand, replica semantics |
| T04 topology | deterministic edge order, endpoint/duplicate/self checks, DAG and cyclic properties, empty graph fallback, multiple sinks possible, permutation independent of internal rank |
| T05 action | forced fixtures for all six categories, every parameter choice and each state; exact scale deduplication and config allowlist; no ignored fields in serialized digest |
| T06 bytes | independent reference vectors for indices 0,1,999; compare fresh processes, PYTHONHASHSEED values and shuffled generation order; canonical output unchanged |
| T07 pool | exact 1000 indices, no replacement, collision failure, fixed order, manifest digest and byte caps; fixtures excluded |
| T08 isolation | AST/import contracts, negative hidden input tests, no Oracle import or execution calls, production wheel/sdist exclusion retained |
| T09 trust | unchecked model, nested tampering, aggregate work/depth limits, nonfinite input, signed zero, unsafe root/path tests if writer implemented |
| T10 distribution | analytic support checks and report realized counts; no exact quota, no prevalence calculation or tuning; statistical checks diagnostic not flaky pass gates |
| T11 provenance | public-only API and bytes now; paired hidden perturbations, projection, membership and persisted artifact checks remain mandatory in 3D/3E |

No golden vectors fabricated here: independently calculate and cross-check during authorized implementation. Focused tests during 3B; Ruff, Mypy strict, import-linter, uv lock check, >=90% branch on modified generator/security modules including actions.py; retain >=80% branch each package. Full native fingerprinted verification at phase acceptance, not repeated mounted-drive runs. F02 trusted root/descriptor containment, F03 fail-closed amendments, F04 research CI path, F06 canonical hashing, F07 request/config/cost/evidence binding before reliance, F08 state consistency, F09 clean-runner build proof before freeze, F11 docs alignment all retained. Loader and Oracle >=90% backlog retained for applicable milestones.

## 10. Binding milestone proposal (resolves contradictory gate language)

This register supersedes only conflicting milestone language after explicit approval; historical documents remain intact until authorized documentation alignment.

| Gate | Required decisions | Status |
|---|---|---|
| 3A-R1 review | OD-01/02/03/05, CD-01–04, P3-REQ-01–07 and applicable 13–15 | proposed here, independent review and lead approval pending |
| 3B | approved v0.2, source compatibility, explicit scoped implementation authorization | not authorized; unlabeled development candidates only |
| 3C | OD-04/07/08/09/10, P3-REQ-10–12 | blocked until separate mathematical specification and approval |
| 3D | OD-06, P3-REQ-08/09, full provenance and selection protocol | blocked until statistical definitions approved |
| 3E | F01/F12 and all applicable foundation conditions, independent native verification | blocked |
| 4 | explicit acceptance of 3E | blocked |
| 8/9 | Mode B, preregistration, clean build proof, freeze and confirmatory authorization | blocked; no A001 application |

## 11. Deferred blockers — no waiver

3C: typed indexed latent catalog, shared exogenous draws and baseline evolution; exact recovery timing, scale replica identities, rolling/drain/timeout/config/delete semantics; greatest-fixed-point selection and certified cyclic error bounds (residual-only rule in v0.1 rejected); DAG reference, near-unit cycles, zero-demand readiness; gross incremental weighted service-work estimand versus net and absolute losses, direct/downstream diagnostics, affected IDs tolerance; threshold/weights sensitivity, zero exposure, explicit invariant definition, numerical uncertainty and invalid/refused/unsupported outcomes separate; versioned unlabeled Oracle input and labeled output, nested validation, membership/uniqueness and migration. No c_true or harm_label generation now. v0.1 threshold .05 and weights 1/2/4/8 are not approved. No claim of queueing, unique requests, real-world causal identification or safety.

3D: define borderline denominator and recruitment, tag units/overlap, rho variables and feasible dependence model, balance, inclusion probabilities, natural versus targeted estimands, unresolved counts, offline selection and membership noninterference; natural pilot prevalence measured not forced, no hidden tuning to hit canonical range. 1000 candidates are not power-justified. Hand fixtures separate (v0.1 proposed 200, not a mandatory quota). Final sample size, clustered inference, paired FAR discordance, calibration population, cost/coverage and multiplicity remain Phase 8. No held-out reuse or freeze. Original patent/math source still missing; no novelty or empirical validity claim.

## 12. Traceability and review disposition

OD-01/02/03/05: exact candidate rules sections 2–6; OD-04/07/08/09/10 deferred section 11; OD-06 development count only, statistical blocker retained. CD-01 six actions; CD-02 separate F2/sandbox; CD-03 current contracts authoritative subject to compatibility; CD-04 no final targets. P3-REQ-01 synthetic scope; 02 RNG/bytes; 03/04 dictionary; 05 graph; 06 actions; 07 assembly; 08/09 deferred; 10–12 deferred; 13 functional noninterference and later evidence; 14 isolation; 15 hardening. Every proposal requires explicit lead acceptance after independent review. Final verdict: SPECIFICATION_REVISED_FOR_REVIEW, NOT IMPLEMENTATION_AUTHORIZED. No source tests or experiments run; no local checkpoint verification by this author.
