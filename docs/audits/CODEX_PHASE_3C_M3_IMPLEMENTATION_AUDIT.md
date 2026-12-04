# Independent Phase 3C-M3 replay audit

**PHASE_3C_M3_REQUIRES_CORRECTION**

The normal indexed path reproduced the reference latent records and rejected self-rehashed alterations. Four findings remain at the replay and provider interfaces. M1 and M2 acceptance stand. M4 requires separate authorization after closure.

## Findings and minimal corrections

| ID and severity | Location and controlling rule | Independent observation | Required correction |
|---|---|---|---|
| M3-01 High | realization.py:231, v0.8 §7 B2 Stage 4 precedence | With a valid admission carrying a different well-formed root ID and recomputed latent digest, injected regeneration exhaustion was never reached (0 regeneration calls). Observed REPLAY_MISMATCH. With matching ID the same fault produced REPLAY_EXHAUSTED. The contract gives exhaustion priority over comparison mismatch. | Regenerate with the validated trusted key after auxiliary validation. Compare the supplied ID in the final mismatch decision. Add a simultaneous-failure regression. |
| M3-02 High | realization.py:218–231, §3 and §7 B1/B2 | A provider returning None was called once per request. Valid auxiliary data produced raw AttributeError. An altered receipt produced INVALID_AUXILIARY_LATENT first. Both require UNTRUSTED_ROOT before semantic construction. RestrictedRootContext validates exact bytes, length and derived ID at construction, but the caller reads the provider result before establishing that contract. | Immediately validate the returned context, exact 32-byte key and freshly derived ID, and map invalid or absent context to UNTRUSTED_ROOT using the authenticated request identity. Normalize provider-raised errors at this boundary as well. |
| M3-03 High | realization.py:219–227, §3 secret-root handling, §7 Stage 4 error identity, RULE-SEC-05 | A provider raising RuntimeError with a harmless diagnostic marker caused the marker to appear in the outward OracleReplayError. The original exception was also explicitly chained. Provider exception text can contain sensitive material. The typed-error path re-raises the provider's own reason and IDs, including the constructor's placeholder IDs on invalid key length. | Emit a fixed, nonsecret reason and the authenticated scenario/realization identity. Keep provider exception text and chains out of outward errors and ordinary traceback logging. Test a sterile marker and verify outward identity. |
| M3-04 Medium | replay.py:269, §3 strict prefix and cursor identity | After cursor("mask","a",sub_id=0), requesting sub_id=False returned the very same cursor. Cached tuple lookup precedes validation and Python considers False equal to 0. Cold creation rejects that input. | Check strict prefix types before every cache lookup. Test warm and cold sub_id and step_index aliases and that invalid requests leave valid counters unchanged. |

Source paths above are under research/src/safe_twin_research/oracle/. The provider findings concern ordinary boundary failures. The cache issue concerns direct stream callers. Indexed realization constructs integer coordinates internally.

## Independent replay evidence

A separate standard-library reference encoded the eight ordered ASCII JSON fields without trailing LF, used HMAC-SHA256, read the leading eight bytes as unsigned big-endian, and applied rejection before modulo. Using a sterile fixed key, public scenario identity and realization 3, it compared every complete resource and edge record, shock cell, and used prefix counter on 15 valid indexed scenarios. All matched across seven domains and all 15 combinations of public state and original fleet size 1–5. Slot indices, reserve order, degradation grid, delays, sorted directed edges and sensitivity weights were included. Reproduced supplied tests additionally checked permutations, deterministic regeneration, root-ID derivation, and primitive bounds. Fresh streams are appropriate for regeneration; within a realization, repeated operations on a prefix must continue its cursor.

For degraded two-slot fleets the unconditioned masses for failed/failed, usable/failed, failed/usable and usable/usable are 16,24,24,36 over 100. Rejecting the complete last outcome and dividing by 64 gives 1/4, 3/8, 3/8 and zero. The implementation consumes the whole trial in slot order and retains the cursor across retries. All-failed is accepted. Running slot zero and degraded singleton are usable without a trial; stopped fleets are inactive.

The deterministic primitive checks exercised bounds 1, 2^64−1 and 2^64, strict weights and cumulative equality, rejection at the limit, singleton consumption, zero-cost deterministic Bernoulli, and mid-operation exhaustion. In the separate shock probe the largest uint64 forced rejection. A false occurrence consumed two words; a true occurrence with rejection at occurrence and severity consumed four. Each resource-step started its own prefix and severity continued that prefix. The reference compared all 30 nonpersistent steps per resource, occurrence 2/100, and uniform severities 0.15, 0.30 and 0.50.

The auditor independently serialized tagged shock and restricted-latent preimages, excluding their self-digests. The shock hash matched both tensor and provenance fields; the latent hash matched provenance. The latter bound release identity, all three versions, realization, root identity, resource and edge records and the tagged shock payload. Version literals were safe-twin-oracle-{replay,model,solver}-v0.1 respectively.

## Trusted admission, fixture isolation and limitations

Public sidecar verification authenticates the indexed scenario and release binding. Genuine refusal at candidate 48 made zero provider calls. The implementation takes the stage-3 scenario directly from the supplied receipt, then obtains the root, then calls construct_unlabeled_oracle_input, which verifies retained admission state before semantic construction. Consequently a refusal itself does not attest receipt validity. Keep the intake-to-refusal handoff trusted, or authenticate the public scenario against retained admission state before using it for any externally authoritative refusal. This requires no latent semantic construction. No arbitrary trusted in-process tamper resistance is claimed.

With ordinary digests recomputed independently after each mutation, scenario/action, dataset, profile, configuration and lock binding mutations returned SIDECAR_MISMATCH with zero provider calls; wrong candidate returned INDEX_MISMATCH with zero. Wrong replay, model or solver version and wrong realization returned INVALID_AUXILIARY_LATENT with one call. Wrong root ID alone, slot state, efficiency, all three delays, edge sensitivity, shock occurrence and severity each returned REPLAY_MISMATCH with one call. Altered auxiliary bytes plus their matching self-hash failed retained receipt validation. The reproduced internal expired-token check returned INVALID_AUXILIARY_LATENT. Valid admission succeeded with one provider call. Raising unavailable providers preceded bad auxiliary data; invalid returned objects and early root-ID comparison have the exceptions documented above.

Fixture 23 was independently rebuilt and stamped. Its two trials yielded (1,1) rejected at counters 0–2 and (0,1) accepted at 2–4. Exactly 4,092 singleton choices then completed; 4,094 outputs, failure index 4,094, final counter 4,096, and exactly 4,096 sequential callback invocations. Normal indexed code constructs its own stream from authenticated identity and provider context. The strict input schema, bounded fixture-only route, separate script evaluator and absence of any dispatch from indexed data to the sterile callback establish route separation. The accepted fixture contract binds script and result identities and enforces bounds. Root key is excluded from the context repr and from the intended record preimages. Neither numerical module logs keys. The exception path in M3-03 needs correction.

## Integrity, scope and execution

| Verified binding | SHA-256 |
|---|---|
| Accepted M2-R1, 146 paths | 75af663dee38d474f895ee4a465760cb0236c27e44ae25b126852814db6fe13d |
| Accepted M2-R1 subset, 144 | a06340e7dd8ec80e3d456150f4aa76817d030a0fddd68a0147ff0bd6fe4dd8fd |
| M2-R1 independent audit | 2050a7b6555b4f89222b4f29cf878ef83e2f9ca68fd2d1083662a1a156c8b82f |
| M2 acceptance decision | 4e35f480373a212fba4b4092115e48bf013e1a050112aaed355b0ed0fd1da08f |
| M3 authorization | a1885311dcd41b512c09abc810be1f5fa140d41ccd40972c3ad9d8f21f37d326 |
| M3 full, 151 paths | 1b209c716204e7140ffd3e0c3e26b2d6de9eb7299e9d96acc6881051402e7751 |
| M3 subset, 148 | 93d900dfd358f0d8fb1a825555f20b61ac7105a78c2b7c66d2c6cdd4acddca60 |
| M3 implementation report | 5323ee13b713b2ef59e317324dfc25ec79a35da300784436deb9d5bc25c0f611 |
| Internal adversarial report | a435bd8ba0e9408881ab5554a05027d351cbaae013795cd0573a166277dac994 |
| Isolated adversarial test | d1cc1753a6ce99c676efc56d36649fc9ccb1302ee68b99242f2d40b3030e970c |
| Approved specification | 6c95aec4d3f6d3ff90f8ecc02aeb352b8c82a49435f324efdce41dcef4d4226a |
| Verification plan | 7d71f4cd2ac5704a9f10836af1a2053b3e77e31695f8c341fb544029803e13fc |

HEAD 10d99f6d47a902a766d9fb8fe1850be8c602f9a8. Checked unique members and raw bytes against the accepted M2 snapshot, current candidate and three preserved M3 workspaces. The M3 subset excludes three implementation authorizations. The only changed prior member was docs/PROGRESS.md. Five new members comprised the two governance records, replay.py, realization.py and the submitted test. Accepted M1/M2 source and tests retained their bytes. Source inspection found no M4–M6 implementation.

Fresh private ext4 workspace /home/ram/safetwin-audit/m3.AxF9sazj used CPython 3.11.18 and frozen offline provisioning. Four submitted and four hash-verified internal adversarial tests ran together once: **8 passed in 5.55s** (exit 0). The independent probes ran separately. Two auditor setup errors were corrected in the isolated probe: a one-resource tensor violated the minimum of five, and the shock digest reference initially omitted its required preimage type tag. The corrected probe exited 0. No candidate changes or pytest rerun were needed.

| Explicit research coverage, eight tests only | Statements | Pure branches |
|---|---:|---:|
| replay.py | 185/187 | 77/78 |
| realization.py | 100/101 | 30/30 |

Coverage JSON contains both modules. The missing 400→404 edge propagates a non-exhaustion OracleReplayError from a fixture operation. Normal validated script primitives raise only exhaustion there; a trusted callback could raise another error. Keeping the defensive re-raise is appropriate. No artificial execution was required. The internal 101 passes in 23.69s remain separate evidence. Final M6 coverage obligations remain open.

Offline lock check printed “Resolved 41 packages in 2ms”; Ruff printed “All checks passed!” and “4 files already formatted”; strict mypy printed “Success: no issues found in 2 source files”; import isolation printed “Contracts: 4 kept, 0 broken.” All exited 0.

Initial inventory 88 entries (2 modified tracked, 86 untracked); final 89 (2 modified tracked, 87 untracked). Protected tracked diff against HEAD exited 0 excluding only docs/PROGRESS.md and research/src/safe_twin_research/contracts/oracle_scenario.py. This audit added only this report. Production execution remains disabled.
