# SAFE-TWIN Phase 3A-R1 v0.3 correction report

**Date** 2026-12-01. **Foundation** `64460759b952a00ac271fddcec1f9de928ae38e6`. **Readiness** `READY_FOR_PROJECT_LEAD_APPROVAL`. This is a documentation correction and compatibility check. Independent acceptance and implementation authorization remain separate decisions.

## Findings and corrections

| Focused v0.2 finding | v0.3 location | Correction |
|---|---|---|
| Observable dictionary was coherent, but numeric conversion and reachable support needed precision | §§2–4 | Separate integer capacity, integer milli-work, and correctly rounded binary64 division. Distinguish reachable and wider support. Retain synthetic role, tier, fleet and demand semantics. |
| Primary skip could consume optional draws and change later edges | §5, §9 T04 | Continue immediately on skip. Update degrees after insertion and use updated weights. Specify cyclic fallback and singleton draw. Tight cap is 98 edges. |
| Integer RNG, rejection bounds and exhaustion needed exact rules | §3, §9 T02 | Validate integer arguments and positive weights, use nonwrapping arithmetic, count rejected words, and fail before hashing word 4097. Preserve v0.2 stream namespaces. Domain separation does not imply statistical independence. |
| Scale needed target-specific redundancy | §6, §9 T05–T06 | Preserve exact typed draws for six actions. Use the selected target’s reserve count. Candidate eligibility conveys neither Oracle support nor execution permission. |
| Config serializer cannot serialize a scenario. ID assembly and external digest checks needed rules | §7, §9 T06 | Use the source primitive normalizer and an explicit research-side encoder. Include defaults and original names, preserve array order, normalize signed zero, and hash the complete envelope excluding only scenario_id. Reject either supplied digest mismatch. |
| Replay and manifest metadata lacked exact binding | §§7–7.2, §9 T06–T07 | Pin CPython and lock bytes. Bind approved profile, lock and canonical config via a trusted external release record. Define all nine metadata values and hash the entire JSONL including every LF. |
| A visit budget has different implications for one record, repeated scans and the pool | §9.1, §9 T07/T09 | Scope 100,000 visits to one primitive preflight. Define depth, types, key counting, cycles, numeric/string and byte limits. A maximum ordinary graph takes approximately 32,500 visits before its envelope. Verify independent record and pool limits. |
| Unchecked models must be rejected before dumping | §§9–9.1 | External profile intake uses bounded bytes or exact primitives and rejects unchecked models without dumping them. Global F10 remains open. |
| Record and membership leakage require separate verification | §§7.2–8, §9 T11 | Keep one complete outcome-blind pool, prohibit partial release and deduplication, and separate manifests, restricted replay, joins and offline selection. |
| Filesystem publication needed a separate design | §7.2, §9 T09 | Exclude writers from 3B. Defer trusted-root, descriptor-relative atomic publication to 3D. |
| Earlier milestone requirements conflicted | §§10–11 | One register takes precedence only upon explicit lead approval. Preserve distinct 3C and 3D gates, independent 3E acceptance and Phase 4 block. |
| Foundation conditions and independent reproducibility evidence remain binding | §§8–11, §9 T01–T11 | Preserve coverage, runtime and package isolation, trusted root, and native acceptance conditions. Require independent golden vectors and bounded maximum-input regressions. |

## Source compatibility and register coverage

`ObservableResource` accepts the proposed states, criticalities, finite rates, replica counts and role/tier values. The IDs, relation and `capacity_factor` match `SAFE_IDENTIFIER_PATTERN`. The three public simulation inputs match their actual key-specific types. All six sampled action models fit the source discriminator and numeric constraints. `compute_action_digest()` already binds schema version, action type, environment, target and typed parameters. `normalize_json_value()` provides finite-value and signed-zero normalization. `compute_core_config_sha256()` defines the canonical public config digest.

- **OD-01/02/03/05 and CD-01–04** are addressed in §§2–7 and §§10–12 through service vocabulary, discrete synthetic distributions, graph control flow, typed actions, source precedence, disabled execution and provisional targets.
- **OD-04/07/08/09/10** remain mandatory before 3C under §§10–11. The latent catalog, numerical and consequence semantics, harm policy, boundary outcomes and Oracle contract hardening are retained.
- **OD-06** remains mandatory before 3D under §§10–11. The targeted denominator, subgroup and correlation definitions, selection rules and confirmatory gates remain unresolved. The development count is a design choice.
- **P3-REQ-01–07** map to §§2–7 and §9 T01–T07. **P3-REQ-08–12** map to the deferred scientific and statistical gates in §§10–11. **P3-REQ-13–15** map to §§7–10 and T08/T09/T11 for public noninterference, offline isolation, work limits and coverage.
- **F01–F12** remain binding under §§8–11. F01 and F12 need independent proof at their gates. F02 trusted root and F03 fail-closed amendments remain in force. F04–F08 retain CI, revalidation, canonical hashing and trace/state conditions. F09 and global F10 remain open. F11 alignment awaits authorization.

No Phase 3B specification blocker was identified after the correction. The Project Lead must still approve the exact profile and record the digests from authoritative bytes. Implementation evidence, golden vectors, coverage and later milestone decisions remain pending. No digest or vector was fabricated.

## Shared changes requiring explicit future authorization

- Changes to shared production validation or work limits, including `scan_forbidden_keys()`, `validate_finite_numbers()`, nested revalidation and production byte or string limits.
- Changes to production contracts, serialization APIs, canonical normalization, or action and configuration hashing. The proposed scenario encoder is research-local and uses an existing helper unchanged.
- Changes to existing shared tests, including any action coverage work outside research-scoped tests.
- Changes to root `pyproject.toml`, CI, import-linter, packaging, dependencies or lockfiles.

## Recommended future Phase 3B scope

Authorize a research-only public generator under `safe_twin_research.scenarios`, its research-local intake bounds, research-scoped tests and independent vectors. Allow the fixed 1,000 unlabeled development candidates, separate structural fixtures, and bounded in-memory records, JSONL and public manifest bytes. Explicitly enumerate any shared import or coverage changes. Filesystem publication, Oracle or latent generation, offline joins and selection, labels, prevalence, held-out data, benchmark work and execution remain outside 3B.

## Workspace verification

This correction adds only `docs/SAFE_TWIN_PHASE_3A_R1_GENERATOR_SPEC_v0.3.md` and this report. The existing progress edit and five untracked Phase 3 documents were preserved. HEAD remains the accepted foundation, and the scoped source, research, test, configuration, lockfile and CI diff is empty. The v0.2 SHA-256 remains `4e5c53edbfb25668587bfbc3c47721ae526d67c753accaf2f4215847e7a5fa77`. Effective config remains `0.2.2`, proposed version `0.2.3-proposed`, A001 proposed and unapplied, Mode B pending, benchmark hashes null, and production execution disabled. No generator, tests, Docker workloads, commits or pushes were performed.
