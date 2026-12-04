# Independent M3-R5 closure audit

**PHASE_3C_M3_R5_REQUIRES_CORRECTION**

The malformed-identity defect is fixed. One new regression affects how valid nonzero realizations are classified during eviction. M4–M6 remain gated.

## High — a diagnostic fallback changes a scientific result

In oracle/intake.py:502, _retained_error_identity performs a second registry lookup and returns an all-zero ID and index 0 on a miss. Its sole call at :588 follows successful full binding verification. The returned values supply error metadata on auxiliary validation failure and provenance mismatch. At :614 the fallback index also participates in the actual provenance comparison.

Independent deterministic scheduling removed the real registry entry under its lock at entry to that second lookup and then ran the original helper. A valid realization 7 replayed successfully without eviction; under eviction it failed INVALID_AUXILIARY_LATENT with its true scenario ID and index 7. With otherwise identical scheduling a valid realization 0 succeeded. Thus neither possible lifetime rule is applied consistently. The public exception did not expose a zero identity: the scientific classification itself was wrong.

Return the immutable record or authenticated identity already acquired by full binding verification and use its index for semantic comparison. Eviction before that verification must still reject. If a later liveness check is deliberately required, represent absence explicitly and reject consistently at every index. Retain the 0 and 7 paired regression. The lower-level construction helper is exported; its fallback metadata should not be interpreted as authenticated outside the outer boundary either.

## Independent evidence

Using genuine non-refusing synthetic admissions at index 7, substituted scenario IDs invalid, empty, integer, null and alternate valid 64-hex all produced INVALID_AUXILIARY_LATENT. Negative, null, string, Boolean and different integer indices and a combined substitution did likewise. All used retained identity and one provider call. Invalid provider plus combined substitution produced UNTRUSTED_ROOT first. Eviction in the provider callback produced INVALID_AUXILIARY_LATENT with the captured identity. Initial expiry produced Stage 1 INDEX_MISMATCH with zero provider calls. An injected shock-generation RuntimeError produced OracleInternalError outside the scientific taxonomy. These outward exceptions omitted the sterile marker and had no chained context.

The unchanged realization.py resolves identity before provider access, then reconstructs the outward rejection using that capture, discarding inner error identity and diagnostic text. Its R4 SHA-256 c9a876347226ab3839be2d9999510371914a97db3faf79f15fa7e1a19454c593 is consistent with an intake-only correction. Previously accepted sanitization and precedence evidence stands.

## Integrity and execution

HEAD 10d99f6d47a902a766d9fb8fe1850be8c602f9a8. Verified the controlling audit 4446ebb309b80929afffbd1c1fbd1b532ad9425eea0ec28191106d418901fe48, R5 report 765491367a754cdf2fd80fa04620d8fceb94d62b4d834ae353934356cca9ad36 and R5 manifest 36547180823ceb6cb266eaefd70733b7d53045b52084f7a420357f4f6e75abf3. Verified all 158 R5 members and all 156 R4 baseline members against the native checkpoint. Two additions: R5 correction report and tests/research/test_phase_3c_m3_r5_retained_identity_binding.py. No removals. Two changed members: docs/PROGRESS.md and research/src/safe_twin_research/oracle/intake.py (R5 SHA-256 7dc644b3f27a330997812183e74335d8f5267d708d7ccc5099810c8510742aa0).

Fresh native CPython 3.11.18, offline frozen sync. Focused M3 and M1 concurrency regressions ran once: 19 passed in 7.74s. Ruff passed; strict mypy reported no issues in three files. All exited 0. Resumable workspace /home/ram/safetwin-audit/r5-product3.m17H3oUl contains research.log, r5.py and r5-probes.log.
