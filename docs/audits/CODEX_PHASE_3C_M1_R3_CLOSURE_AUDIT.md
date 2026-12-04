# Independent M1-R3 micro closure audit

**PHASE_3C_M1_ACCEPTED_FOR_M2_AUTHORIZATION**

M1-01 is closed. Independent concurrent admissions preserved the 4,096-record cap and FIFO order, and both newly admitted receipts remained usable. A lookup that acquired its record before eviction completed successfully. A later lookup returned typed INVALID_AUXILIARY_LATENT.

## Integrity and change scope

HEAD matched 10d99f6d47a902a766d9fb8fe1850be8c602f9a8. The 129-path baseline matched bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3 after substituting HEAD blob bytes for the two tracked modifications. Verified the supplied 64-character SHA-256 bindings and manifest membership.

| Binding | Verified SHA-256 |
|---|---|
| Frozen R2 snapshot, 138 paths | da251c6c8d000a0cb88353352898ffcde3be9bc2c47b606d03ed1d23d0e73965 |
| R3 full manifest, 139 paths | aeec364bf5a01cda8db7c51a9b813a165029d54fa609d47e429a431c404f5e63 |
| R3 code/test, 138 paths with authorization omitted | f31b2d7758bdf879a56abc97e3bce6d93d1ce2589d7b79e3a0b63867c26de2dd |
| R3 correction report | ca4be35fdd80d317d21a1a88c3184f1839155a31aa8893b09c51d206397d7e34 |
| Controlling R2 audit | cc889f3e5c512acc261ab5e770e18333bf325f7a0bb67feaaaf21116ae8c9180 |

Every R2 snapshot row and every R3 candidate row matched raw file bytes. The two shared paths with changed bytes were docs/PROGRESS.md and research/src/safe_twin_research/oracle/intake.py. The only additional manifest member was tests/research/test_phase_3c_m1_r3_concurrency.py. Fixtures, legacy and other Oracle contracts, accepted production files, dependency manifests and uv.lock match the prior verified bytes. Protected diff against HEAD exited 0 after excluding the two authorized tracked modifications. The R3 manifest verified in the native copy before and after verification and in the original before report creation.

## Registry review and independent evidence

At intake.py:438–441 one lock covers the capacity check, FIFO pop and append. The production lookup at :477–478 uses the same lock. Those are the registry's production accesses. Preparation and serialization precede lock acquisition, and receipt comparison, deferred parsing and construction follow release. There is no provider access in these paths. The lock sections neither invoke another lock-taking path nor wait on user operations. Lookup acquires a strong local reference to a frozen record of detached bytes and scalar fields. Eviction removes the mapping entry while the acquired record remains valid. The stage-1 public refusal and deferred receipt-binding logic otherwise match R2.

Independent probe.py used sterile registry population and genuine indexed candidate 48 admissions. A one-shot per-thread barrier before lock acquisition reproduced contention without stopping threads inside the critical section.

| Independent case | Observed |
|---|---|
| Two admissions starting at 4,095 | Ended at 4,096. Exactly one oldest entry evicted. Both new receipts constructed. |
| Two admissions starting at 4,096 | Ended at 4,096. Exactly the two oldest entries evicted. Both new receipts constructed. |
| Reader stopped just after synchronized lookup, followed by eviction | Acquired record remained usable. A later lookup failed with INVALID_AUXILIARY_LATENT. |
| Candidate 48, changed expected index or auxiliary payload plus replacement digest | Both receipts rejected. Genuine public refusal held. |
 
The first probe instrumentation retriggered the barrier on the with-line exit event and reached its bounded timeout. The corrected one-shot trace exited 0 with all assertions satisfied. Submitted regressions additionally exercised malformed latent content under public refusal, copied and foreign-token receipt checks and sequential lifecycle behavior.

## Native verification and retained evidence

Workspace /home/ram/safetwin-audit/r3.2VSQCzlK on ext4, CPython 3.11.18. Offline frozen uv sync exited 0. Offline lock check resolved 41 packages in 3ms. Focused Ruff lint passed and both files were already formatted. Strict mypy reported no issues in 49 source files. Import-linter analyzed 67 files and 290 dependencies with four contracts kept and zero broken. Each command exited 0.

Focused pytest exited 0 with **6 passed, 16 deselected in 1.68s**, including all three new concurrency tests and the affected intake and receipt regressions. The independent probe ran separately. The **77 passing R2 tests** are prior independently verified evidence for unchanged functionality. Antigravity's **80 in 18.68s** is internal R3 evidence.

M1-02, M1-03, M1-04, M1-05, M1-06, M1-07 and M1-08 retain closure. FIFO is process-local and receipts can expire under turnover. Deferred consumers receive a typed failure after expiry. Final M6 branch gates remain due. M2 requires separate authorization, and production execution remains disabled.

## Final Git inventory

~~~text
 M docs/PROGRESS.md
 M research/src/safe_twin_research/contracts/oracle_scenario.py
?? docs/PHASE_3C_IMPLEMENTATION_AUTHORIZATION.md
?? docs/PHASE_3C_M1_IMPLEMENTATION_REPORT.md
?? docs/PHASE_3C_M1_R1_CANDIDATE_MANIFEST.txt
?? docs/PHASE_3C_M1_R1_CORRECTION_REPORT.md
?? docs/PHASE_3C_M1_R1_INTERNAL_VERIFICATION_REPORT.md
?? docs/PHASE_3C_M1_R2_CANDIDATE_MANIFEST.txt
?? docs/PHASE_3C_M1_R2_CORRECTION_REPORT.md
?? docs/PHASE_3C_M1_R2_FINAL_INTERNAL_VERIFICATION.md
?? docs/PHASE_3C_M1_R3_CANDIDATE_MANIFEST.txt
?? docs/PHASE_3C_M1_R3_CORRECTION_REPORT.md
?? docs/PHASE_3C_M2_IMPLEMENTATION_PREPARATION.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.2.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.3.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.4.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.5.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.6.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.7.md
?? docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.8.md
?? docs/PHASE_3C_SCIENTIFIC_APPROVAL_DECISION.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.2.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.3.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.4.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.5.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.6.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.7.md
?? docs/PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.8.md
?? docs/PHASE_3C_SPECIFICATION_REPORT.md
?? docs/PHASE_3C_V02_CORRECTION_REPORT.md
?? docs/PHASE_3C_V03_CORRECTION_REPORT.md
?? docs/PHASE_3C_V04_CORRECTION_REPORT.md
?? docs/PHASE_3C_V05_CORRECTION_REPORT.md
?? docs/PHASE_3C_V06_CORRECTION_REPORT.md
?? docs/PHASE_3C_V07_CORRECTION_REPORT.md
?? docs/PHASE_3C_V08_CORRECTION_REPORT.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.1.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.2.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.3.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.4.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.5.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.6.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.7.md
?? docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.8.md
?? docs/audits/CODEX_PHASE_3C_M1_IMPLEMENTATION_AUDIT.md
?? docs/audits/CODEX_PHASE_3C_M1_R1_CLOSURE_AUDIT.md
?? docs/audits/CODEX_PHASE_3C_M1_R2_CLOSURE_AUDIT.md
?? docs/audits/CODEX_PHASE_3C_M1_R3_CLOSURE_AUDIT.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.1.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.2.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.3.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.4.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.5.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.6.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.7.md
?? docs/audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.8.md
?? research/src/safe_twin_research/oracle/__init__.py
?? research/src/safe_twin_research/oracle/contracts.py
?? research/src/safe_twin_research/oracle/errors.py
?? research/src/safe_twin_research/oracle/fixtures.py
?? research/src/safe_twin_research/oracle/intake.py
?? research/src/safe_twin_research/oracle/serialization.py
?? tests/research/test_phase_3c_m1_contracts_and_intake.py
?? tests/research/test_phase_3c_m1_r2_closure.py
?? tests/research/test_phase_3c_m1_r3_concurrency.py
~~~
