# Independent M3-R2 focused closure audit

**PHASE_3C_M3_R2_REQUIRES_CORRECTION**

M3-02 closes. M3-03 remains open: a valid provider followed by mandatory receipt rejection still emits substituted request identity. The same altered receipt now yields the correct identity when the provider fails. M3-01 and M3-04 retain closure.

## Findings

**M3-02 — closed.** Missing both context slots, missing either slot, and a short key each produced typed UNTRUSTED_ROOT after one provider call, before regeneration. The submitted regression also exercised an attribute accessor raising a diagnostic marker. The provider and both attribute reads are inside the ordinary-exception guard. Each provider attribute is captured once. Exact immutable bytes and string, length and derived ID are checked, then the local frozen context constructor rechecks its invariant. The probe observed a distinct, equal context passed to the actual stream, and valid replay completed. No provider object reread follows capture. The fixed outward reason excludes provider details; process-control exceptions escape the ordinary-exception guard.

**M3-03 — high, requires correction.** At realization.py's call to construct_unlabeled_oracle_input, retained identity has already been resolved. However, intake.py:502 (_verify_trusted_admission_binding) constructs its own error identity from the receipt before checking it. Independent observations below used a retained realization of 0, an alternate valid-format scenario ID and substituted realization 7. Each cell involved one provider call.

| Replaced receipt field | Invalid provider, UNTRUSTED_ROOT | Valid provider, INVALID_AUXILIARY_LATENT |
|---|---|---|
| Scenario ID | Authentic ID, 0 | Substituted ID, 0 |
| Realization index | Authentic ID, 0 | Authentic ID, 7 |
| Both | Authentic ID, 0 | Substituted ID, 7 |

Rejection protects replay execution, but the Stage 4 failure is misattributed. Section 7 B2 requires authenticated request identity on failure. Carry the immutable identity captured before provider access through all outward Stage 4 receipt-validation failures, including eviction between the two lookups. Preserve full verification, reason-code precedence and authenticated attribution independently. Add the three valid-provider regressions above and a deterministic eviction-between-lookups case. No change to distributions or cursor behavior is needed.

## Narrow intake amendment and token expiry

The identity-only interface is acceptable for its stated purpose. Publication captures the verified public scenario ID and caller-validated indices in an immutable record. Lookup requires an exact nonempty string and an active registry entry, takes the existing registry lock, then copies immutable scalar fields after releasing it. It neither parses auxiliary bytes nor accesses a root provider. Lookup does not refresh FIFO order. The same lock covers the 4096-entry capacity check, eviction and publication. An acquired record survives eviction; the later full lookup may legitimately refuse. The identity-only result grants no replay authority. These properties preserve the accepted M1 synchronization and binding invariants. End-to-end attribution still needs the correction above.

**Expired-token disposition — compatible at initial identity lookup.** Independently removing a genuine non-refusing receipt's token produced OracleIngressError(INDEX_MISMATCH, stage=1), zero provider calls and no replay identity. Empty, wrong-type and absent tokens had the same result. The v0.8 specification does not prescribe an internal token lifecycle. Its §7 B1/B2 and C3 rules distinguish inability to authenticate indexed public provenance from invalid auxiliary data after authentication. An expired initial lookup has no retained identity for the mandatory Stage 4 error fields. Stage 1 classification as invalid is defensible here. Eviction after successful lookup is a distinct case with an authenticated identity already available.

A **versioned replacement regression is authorized** for the historical expired-token expectation only. Preserve the original test bytes (SHA-256 d1cc1753a6ce99c676efc56d36649fc9ccb1302ee68b99242f2d40b3030e970c). Require the precise ingress class, code, stage, absence of attributed IDs and zero provider/regeneration calls. Retain the active-token altered-receipt assertion for Stage 4. Internal 105 passed / 1 failed remains a failed historical run.

Public refusal still precedes identity lookup and provider access. A genuine refusal therefore retains zero restricted access. The lookup does not authenticate the receipt's public scenario before refusal. Keep the M5 obligation to authenticate that scenario before externally authoritative refusal. For active non-refusing receipts the root, auxiliary, exhaustion and comparison order is preserved. The M3-03 attribution defect is current.

## Integrity and execution

| Binding | Independently verified value |
|---|---|
| HEAD | 10d99f6d47a902a766d9fb8fe1850be8c602f9a8 |
| Controlling R1 audit | 0ebea6d2db66b37c0cf28c4b019a0f4845b2b38a9667b59f2971ba0420d55b95 |
| Frozen R1, 152 members | 78b4f1d8b7f56b8bf37778127a56223c833fd5d4cfb5c2fe7561fc1fafa59d98 |
| R2, 153 members | ce2c9dfebcf08005056635fb333f1d6e9c76ba0c7fe951c1a1e34c4b111cf1f2 |
| R2 subset, 150 members | 1bddee843e903f02c1333cf428dcd489bc8fc5362732c9f4aef29857763c85c1 |
| Correction report | 2ceb3191e8d35c21ccbc35104f34519047ab46855923c2f691688f1825396261 |
| New R2 test | 584a0e99e7f360fc6ee99e1d7d3e1e1fc57cfa07a824cc27fd4333b28882b6b7 |

Checked unique manifest members and raw bytes of the accepted M1/M2, initial M3 and pre-R2 snapshots. The internal R2 verification copy differs from the bound repository only in its pre-R2 PROGRESS.md. The narrow source diff adds retained identity lookup in intake.py and uses it and the owned root snapshot in realization.py. Previous specification and authorization bindings remain applicable.

Private native ext4 workspace /home/ram/safetwin-audit/m3r2.Dzzpx3fd used CPython 3.11.18 and offline frozen provisioning. Offline lock check printed “Resolved 41 packages in 2ms”. **31 distinct tests passed**: 22 repository M1 tests, three M3-R1 tests and two M3-R2 tests together (“27 passed in 3.32s”), then the four isolated M1 lifecycle/boundary tests (“4 passed in 0.77s”). Both exits were 0. Independent provider, expiry, snapshot and identity probes ran separately. Previous M3 replay reference evidence was reused.

**Selection reconciliation.** The retained pytest node inventory contains 106 unique IDs across 18 files: 94 in 15 repository files and four each in isolated M1 internal compatibility, M1 lifecycle/boundaries and M3 internal adversarial files. The 102 selection obtained by excluding the failing M3 adversarial file still includes both isolated M1 files (94+4+4). A 102-test output cannot substantiate a repository-only timing or pass count. Cached node IDs establish membership of the combined selection, not the exact invocation of an earlier run. The raw 102-test command was unavailable for independent confirmation. The stated 94-pass timing and internal static gates remain attributed to the submitter.

Initial Git inventory 96 (2 modified tracked, 94 untracked); final 97 with this report alone. Protected tracked diff against HEAD excludes only the previously recorded PROGRESS.md and contracts/oracle_scenario.py. M4 remains unauthorized.
