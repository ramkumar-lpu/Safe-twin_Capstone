# Independent M3-R3 closure audit

**PHASE_3C_M3_R3_REQUIRES_CORRECTION**

The R2 identity-substitution and eviction witnesses are fixed. M3-03 remains open because the replacement exception handlers expose input-derived diagnostic text and classify unexpected implementation faults as ordinary research outcomes.

## Independent boundary findings

1. **High — outward reason discloses rejected input.** A genuine indexed admission carrying the harmless string AUDITOR_MARK in latent_resources[0].start_delay_s produced INVALID_AUXILIARY_LATENT with the marker in str(error). No exception injection was involved. intake.py:606 includes the validator diagnostic in its reason; realization.py:255–269 copies it verbatim. The regeneration handler at lines 321–331 also trusts arbitrary typed reason strings. Raising outside the handler removes ordinary chaining but leaves the reason exposed. Section 7 requires a typed failure attributed to the authenticated request; the restricted diagnostic boundary also requires secret omission. Preserve the approved failure code and identity, and select a bounded, reviewed public reason for each expected failure. Keep raw input, nested reasons and internal diagnostics out of outward strings. Add a real invalid-input marker regression.
2. **High — internal faults become experimental failure classifications.** For a valid request, injecting RuntimeError in latent construction yielded INVALID_AUXILIARY_LATENT (realization.py:257–258). Injecting it in either latent generation or canonical serialization yielded REPLAY_MISMATCH (:323–324). Each used one provider call and the correct retained identity, and omitted the marker. No completed comparison established a mismatch; the admitted input was valid. Under v0.8 §7 B2/C3 those codes describe invalid auxiliary semantics or a failed deterministic comparison, and feed replay-failure accounting. Catch only documented validation and replay failures at these boundaries. Unexpected faults must abort via a sanitized internal-error path outside the scientific result taxonomy. Keep REPLAY_EXHAUSTED ahead of comparison and reserve REPLAY_MISMATCH for an established mismatch. Exercise internal-error classification separately from ordinary replay failures.

**Identity and lifetime.** Independent probes replaced scenario only, realization only, and both on genuine non-refusing receipts. All three invalid-provider cases yielded UNTRUSTED_ROOT. All three valid-provider cases yielded INVALID_AUXILIARY_LATENT. Each called the provider once and carried the original scenario and realization 0. Deterministic removal under the registry lock inside the provider callback placed eviction after identity capture and before full verification. The request was rejected as INVALID_AUXILIARY_LATENT with the captured identity. A subsequent request returned Stage 1 INDEX_MISMATCH without provider access. Identity capture grants no lease on admission. Full receipt verification remains mandatory. Stage 3 refusal, initial token lookup and root checks retain their order. Successful construction now supplies the validated scenario to regeneration and the retained ID to its stream. Expected typed exceptions retain their codes, and final comparison still checks root, bytes and both shock bindings. No previously closed finding was reopened.

## Candidate and evidence bindings

| Object | Independently verified SHA-256 |
|---|---|
| Controlling R2 audit | 8ade6de6596d6a039a3e20ee9bd1f402a4edd5cb20c9b1384de0f754512c587a |
| Frozen R2, 153 paths, historical fingerprint convention | ce2c9dfebcf08005056635fb333f1d6e9c76ba0c7fe951c1a1e34c4b111cf1f2 |
| R3, 155 paths, raw manifest bytes | 3aa08dbb6c8efdc1a0b1d3db6a2f10f7f9a1520ee8f8b493a278d6ba528aa870 |
| R3 correction report | 50f6dc85659724af6d5a90c93798199862646501eefe891a13585c07fc8c1c0a |
| R3 regression | 7ab8e0c63a6baebd7c12cc4f96842304c52d15a7a464a96469c4b14921256e8e |
| realization.py | 533882e9531297c5d786ac513f997d9f165c30b3d683ffe9be713e3e132e956d |
| Historical isolated adversarial test | d1cc1753a6ce99c676efc56d36649fc9ccb1302ee68b99242f2d40b3030e970c |
| Versioned isolated replacement | 25dfd099c857ef8d5a7fbf01b8cc3e470660eaa8a5633bc5ede86ef5c9372bf0 |
| Approved v0.8 specification | 6c95aec4d3f6d3ff90f8ecc02aeb352b8c82a49435f324efdce41dcef4d4226a |

HEAD 10d99f6d47a902a766d9fb8fe1850be8c602f9a8. Rehashed every unique member against the frozen m3-pre-r3-snapshot and current repository. R3 adds the correction report and one regression; it drops no member. Only realization.py and docs/PROGRESS.md changed among prior members. Raw member comparison preserves intake.py, replay.py, arithmetic.py, equilibrium.py and production code. The R3 supplied digest hashes the stored case-sensitive path order including final LF. Applying the previous case-insensitive order without final LF to the same verified entries gives 1d82d40680ba6b584c021bbc33affb5a16fd5b11dcdb452ec9aa11c7af3b3c50.

**Replacement-test scope.** Byte diff changed one comment, the expired-token exception class/code, and the exception class on a second call using the same already-evicted token. All unrelated assertions and imports were preserved. The replacement alone does not assert the full previously requested stage, absent IDs and zero calls; retain those assertions in versioned regression coverage. The original bytes remain preserved.

## Execution and inventory

Fresh private ext4 workspace /home/ram/safetwin-audit/m3r3.MQM5IPqX, CPython 3.11.18, offline frozen uv sync. The R3 regression, two R2 tests and four replacement tests ran together once: **7 passed in 1.83s** (exit 0). Separate auditor probes recorded the outcomes above (exit 0). The internal run reported 189 passed in 33.39s. Its retained collection cache has 177 repository IDs and 16 isolated IDs, four from each of the M1 compatibility, M1 lifecycle, historical M3 and replacement M3 files. Selecting the replacement in place of the historical file yields 177+12=189. Cached historical IDs do not establish a second execution. No full suite was repeated.

Initial Git inventory 100 (2 modified tracked, 98 untracked); final 101 (2 modified tracked, 99 untracked). The audit alone was added. Protected tracked diff against HEAD exited 0 excluding the previously recorded PROGRESS.md and contracts/oracle_scenario.py changes. M4 remains unauthorized.
