# Phase 3C-M3-R1 independent closure audit

**PHASE_3C_M3_R1_REQUIRES_CORRECTION**

M3-01 and M3-04 are closed. Two high-severity Stage 4 findings remain. The eleven supplied tests passed; separate auditor probes demonstrated both residual defects.

## Dispositions

**M3-01 — Closed.** The supplied root ID is checked in the final canonical comparison. A different well-formed ID with a recomputed latent digest no longer short-circuits reconstruction. The table records provider calls and calls to generate_latent_realization. Exhaustion was injected at the latter boundary.

| Receipt or condition | Result | Provider | Regeneration |
|---|---|---:|---:|
| Genuine public refusal, reproduced original test | Refused | 0 | 0 (early return) |
| Valid replay | Validated input | 1 | 1 |
| Wrong supplied root ID + exhaustion | REPLAY_EXHAUSTED | 1 | 1 |
| Matching root ID + exhaustion | REPLAY_EXHAUSTED | 1 | 1 |
| Wrong supplied root ID alone | REPLAY_MISMATCH | 1 | 1 |
| Malformed latent delay + forced exhaustion | INVALID_AUXILIARY_LATENT | 1 | 0 |
| None provider return + malformed delay, altered receipt hash, or valid receipt (each) | UNTRUSTED_ROOT | 1 | 0 |
| Invalid context with uninitialized slots | AttributeError | 1 | 0 |

**M3-02 — Requires correction, high.** The original None-return witnesses now pass. An unrelated object, incorrect key type, short key, non-string ID, and a claimed ID inconsistent with the key each produced UNTRUSTED_ROOT (1 provider call, 0 regeneration). However, realization.py:236 reads restricted_root_key outside the exception guard. A provider returning an uninitialized instance of RestrictedRootContext caused raw AttributeError. Section 7 requires typed root rejection before latent validation. Capture both attributes once under an ordinary-exception guard, validate exact types, length and derived ID, and use an internally constructed immutable snapshot throughout replay. The present code passes the same provider object on and rereads its attributes; stable values are assured for an ordinary valid frozen context, but were never captured at the boundary. Add a missing-slot regression for valid and malformed auxiliary data.

**M3-03 — Requires correction, high.** Message sanitization succeeded for a RuntimeError marker, provider-raised OracleReplayError carrying incorrect reason and IDs, invalid context construction, and nested exceptions. Each produced UNTRUSTED_ROOT (1/0 calls), the fixed unavailable-context diagnostic and the correct identity on an authentic receipt. The marker was absent from str, repr, exception fields and standard formatted traceback; cause and context were None. Provider exceptions are caught as Exception and the outward error is raised outside the handler. No provider diagnostic is explicitly logged or serialized on this path. Process-control BaseException subclasses remain outside the guard.

The §7 requirement for authenticated error identity still fails at realization.py:215,219–224,243–244 and 258–259. Changing only the scenario ID and expected realization on a copy of a genuine non-refusing receipt, then inducing an ordinary provider failure, returned UNTRUSTED_ROOT with the substituted scenario ID and realization 7. The retained admission was for the original scenario and realization 0 (1/0 calls). Range validation cannot authenticate either field. construct_unlabeled_oracle_input checks retained admission state only at line 262, after both root-error exits. Resolve error identity from a narrowly scoped retained-admission lookup, without latent construction; define a fail-closed outcome for a missing retained identity rather than attributing it to receipt values. Preserve precedence for valid admissions, and test replacement of each identity field. Coordinate any required shared intake interface change separately. The current defect is independent of future M5 refusal integration.

**M3-04 — Closed.** replay.py now validates the complete prefix before lookup. Cold and primed mask and shock caches rejected False, True, 0.0, 1.0, out-of-range and string coordinates with unchanged membership and counters. Repeated valid retrieval returned the original cursor and advanced one word. The message encoder and counter limit were unchanged.

## Integrity and scope

HEAD 10d99f6d47a902a766d9fb8fe1850be8c602f9a8. Verified unique manifest paths, raw member hashes and canonical sorted-line fingerprints. All SHA-256 bindings below are full 64-digit values.

| Object | SHA-256 |
|---|---|
| Accepted M2, 146 | 75af663dee38d474f895ee4a465760cb0236c27e44ae25b126852814db6fe13d |
| Accepted M2 subset, 144 | a06340e7dd8ec80e3d456150f4aa76817d030a0fddd68a0147ff0bd6fe4dd8fd |
| M2 acceptance | 4e35f480373a212fba4b4092115e48bf013e1a050112aaed355b0ed0fd1da08f |
| M3 authorization | a1885311dcd41b512c09abc810be1f5fa140d41ccd40972c3ad9d8f21f37d326 |
| Frozen M3, 151 | 1b209c716204e7140ffd3e0c3e26b2d6de9eb7299e9d96acc6881051402e7751 |
| Frozen subset, 148 | 93d900dfd358f0d8fb1a825555f20b61ac7105a78c2b7c66d2c6cdd4acddca60 |
| Repository R1, 152 | 78b4f1d8b7f56b8bf37778127a56223c833fd5d4cfb5c2fe7561fc1fafa59d98 |
| R1 subset, 149 | 04a5d7a57a3bbe67dbd7887108ea8f7e08093fd5eb3bed696a9599d1560b3aea |
| Correction report | 3bbec35630912e668d0d4f9a2a37df6659658a4ffd4f08c8b600e5b86053f7cb |
| New closure test | 823661a158acf5fd8e1475dfeb31de80089a887246898572c180c91f2c665e4b |
| Controlling independent audit | d831fa6c63ab6607a681c7ee4c95fbbf190ed9799547d4b3546e6a264c22b500 |
| Internal adversarial report | a435bd8ba0e9408881ab5554a05027d351cbaae013795cd0573a166277dac994 |
| Isolated adversarial test | d1cc1753a6ce99c676efc56d36649fc9ccb1302ee68b99242f2d40b3030e970c |
| Approved v0.8 specification | 6c95aec4d3f6d3ff90f8ecc02aeb352b8c82a49435f324efdce41dcef4d4226a |
| Verification plan | 7d71f4cd2ac5704a9f10836af1a2053b3e77e31695f8c341fb544029803e13fc |

Verified m2-accepted-snapshot against M2 and m3-initial-snapshot, m3-pre-r1-snapshot, m3-adversarial and retained m3.AxF9sazj against frozen M3. The internal m3-r1-verify workspace matched R1 except for its byte-identical pre-R1 PROGRESS.md. The independent run used the bound repository. Only replay.py and realization.py changed functionally. The new closure test was the only added manifest member; PROGRESS.md was the only changed non-code member. Prior tests, accepted M1/M2 source, specification, lockfile and production code retained their bytes. The isolated adversarial test and the correction and audit reports sit outside the candidate manifest.

## Verification and remaining gates

Fresh private ext4 workspace /home/ram/safetwin-audit/m3r1.LUF95UMO, CPython 3.11.18, offline frozen provisioning. Verified the isolated adversarial test before copying. Four original, four internal adversarial and three closure tests ran together once: **11 passed in 6.84s** (exit 0). Coverage explicitly targeted the research package. JSON reported:

| Module | Covered statements | Pure branches |
|---|---:|---:|
| replay.py | 185/187 | 77/78 |
| realization.py | 107/109 | 32/32 |

The 400→404 defensive non-exhaustion re-raise remains appropriate. Green branch counts do not cover missing-slot attribute exceptions or authenticate error fields. Antigravity's 104 passes in 22.28 seconds remain internal evidence. Separate auditor probes exited 0 and recorded the outcomes above. Offline lock verification printed “Resolved 41 packages in 3ms”. Ruff printed “All checks passed!” and “5 files already formatted”. Strict mypy printed “Success: no issues found in 2 source files”. Import isolation printed “Contracts: 4 kept, 0 broken.” All exited 0.

The affected-path run reproduced valid replay and rejection of self-rehashed altered data. The exact diff preserves shock and latent preimages, generation, fixture-only routing and exhaustion before word 4097. Prior independent 15-scenario references, rejection-sampling and literal Fixture 23 accounting remain applicable. All probes used nonsecret fixtures. M1/M2 acceptance stands. Correction report §2 explicitly tracks public-scenario authentication against retained state before externally authoritative M5 refusal, without restricted access or latent semantic construction. M6 coverage gates remain open. M4 remains blocked.

Initial Git inventory was 92 (2 modified tracked, 90 untracked). The audit alone brings it to 93 (2 modified tracked, 91 untracked). Protected tracked diff against HEAD exited 0, excluding only the previously recorded docs/PROGRESS.md and research/src/safe_twin_research/contracts/oracle_scenario.py.
