# SAFE-TWIN — Phase 3C M1-R3 Atomic Admission Registry Correction Report

> **Date**: 2026-12-01  
> **Verdict**: `PHASE_3C_M1_R3_READY_FOR_INDEPENDENT_REVIEW`  
> **Controlling Audit**: `docs/audits/CODEX_PHASE_3C_M1_R2_CLOSURE_AUDIT.md` (`cc889f3e5c512acc261ab5e770e18333bf325f7a0bb67feaaaf21116ae8c9180`)  
> **Preserved R2 Snapshot**: `/home/ram/safetwin-verify/m1-r2-snapshot` (`138`-path `da251c6c8d000a0cb88353352898ffcde3be9bc2c47b606d03ed1d23d0e73965`; `137`-path code/test `c66e207a1adbf0cf989e42638c495287787ed8a474de501bcd8849e190160f83`)  
> **Verification Workspace**: `/home/ram/safetwin-verify/m1-r2-verify` (CPython `3.11.18`)  
> **Status**: Ready for independent review; **not** independently accepted. `M2` integration and `M3+` remain **BLOCKED**; production execution remains **DISABLED**.

---

## 1. Original Race Reproduction & Exact Source Diff

- **R2 Race Reproduction**: Against the preserved R2 snapshot (`/home/ram/safetwin-verify/m1-r2-snapshot`), seeding `_TRUSTED_ADMISSIONS` to `4095` records and scheduling two genuine `admit_release_candidate_intake` calls with a 2-thread `Barrier(2, timeout=15)` at line 426 produced `len(_TRUSTED_ADMISSIONS) == 4097` (exceeding `_MAX_RETAINED_ADMISSIONS == 4096`).
- **Exact Source Diff (`research/src/safe_twin_research/oracle/intake.py` only; `fixtures.py` untouched)**:

```diff
--- /home/ram/safetwin-verify/m1-r2-snapshot/research/src/safe_twin_research/oracle/intake.py
+++ /mnt/e/Capstone_SAfe_Twin/research/src/safe_twin_research/oracle/intake.py
@@ -4,6 +4,7 @@
 
 import hashlib
 import secrets
+import threading
 from collections import OrderedDict
 from dataclasses import dataclass
 
@@ -109,6 +110,7 @@
 
 _MAX_RETAINED_ADMISSIONS: int = 4096
 _TRUSTED_ADMISSIONS: OrderedDict[str, _TrustedAdmissionRecord] = OrderedDict()
+_TRUSTED_ADMISSIONS_LOCK: threading.Lock = threading.Lock()
 
 
 @dataclass(slots=True)
@@ -421,9 +423,7 @@
     )
     aux_sha256 = hashlib.sha256(aux_bytes).hexdigest()
     admission_token = secrets.token_hex(32)
-    if len(_TRUSTED_ADMISSIONS) >= _MAX_RETAINED_ADMISSIONS:
-        _TRUSTED_ADMISSIONS.popitem(last=False)
-    _TRUSTED_ADMISSIONS[admission_token] = _TrustedAdmissionRecord(
+    trusted_record = _TrustedAdmissionRecord(
         public_meta_bytes=canonical_research_json_bytes(public_meta.model_dump(mode="json")),
         release_binding_bytes=canonical_research_json_bytes(
             release_binding.model_dump(mode="json")
@@ -435,6 +435,10 @@
         joint_string_bytes=budget.string_bytes,
         auxiliary_sha256=aux_sha256,
     )
+    with _TRUSTED_ADMISSIONS_LOCK:
+        while len(_TRUSTED_ADMISSIONS) >= _MAX_RETAINED_ADMISSIONS:
+            _TRUSTED_ADMISSIONS.popitem(last=False)
+        _TRUSTED_ADMISSIONS[admission_token] = trusted_record
 
     return AdmittedReleaseIntake(
         public_meta=public_meta,
@@ -470,7 +474,8 @@
         and 0 <= admitted.expected_realization_index <= 999
         else 0
     )
-    trusted = _TRUSTED_ADMISSIONS.get(admitted.admission_token)
+    with _TRUSTED_ADMISSIONS_LOCK:
+        trusted = _TRUSTED_ADMISSIONS.get(admitted.admission_token)
     if trusted is None:
         raise OracleReplayError(
             "INVALID_AUXILIARY_LATENT",
```

---

## 2. Lock Scope, Lookup Linearization Point & Finite Receipt Lifetime

- **Lock Scope**: `_TRUSTED_ADMISSIONS_LOCK` (`threading.Lock`) protects **only** the `OrderedDict` capacity check + FIFO `popitem(last=False)` + insertion in `admit_release_candidate_intake`, and the single `.get(admitted.admission_token)` lookup in `_verify_trusted_admission_binding`. All JSON parsing, Pydantic validation, canonical serialization, and `_TrustedAdmissionRecord` construction occur **outside** the lock.
- **Lookup Linearization Point**: The single `with _TRUSTED_ADMISSIONS_LOCK: trusted = _TRUSTED_ADMISSIONS.get(admitted.admission_token)` call. Because `trusted` is an immutable `_TrustedAdmissionRecord` (`@dataclass(frozen=True, slots=True)` holding only `bytes`, `int`, and `str`), any lookup that acquires `trusted` before a concurrent FIFO eviction completes validation safely against those detached bytes, while any lookup after eviction observes `None` and raises `OracleReplayError("INVALID_AUXILIARY_LATENT")`.
- **Finite Receipt Lifetime**: The registry retains at most `4096` records (`_MAX_RETAINED_ADMISSIONS = 4096`) in FIFO order; later stages/integrations must handle `OracleReplayError("INVALID_AUXILIARY_LATENT")` fail-closed if a Stage 1 receipt is held past `4096` subsequent admissions.

---

## 3. Deterministic Concurrency Regressions & Verification Outcomes

Added `tests/research/test_phase_3c_m1_r3_concurrency.py` (3 tests, all with `timeout=15` bounded waits):
- `test_m1_r3_sequential_capacity_fifo_and_eviction`: Verifies `4095`, `4096`, and `4097` (FIFO eviction of oldest, typed `INVALID_AUXILIARY_LATENT` on evicted receipt, survival of newer receipts).
- `test_m1_r3_concurrent_admissions_at_4095_and_4096`: Uses a 2-thread `Barrier(2, timeout=15)` before `_TRUSTED_ADMISSIONS_LOCK` acquisition at both `4095` and `4096` initial entries; verifies `len(_TRUSTED_ADMISSIONS) == 4096`, FIFO eviction, and valid construction of both concurrent receipts.
- `test_m1_r3_concurrent_lookup_linearization_and_eviction`: Pauses a reader deterministically right after acquiring `_TrustedAdmissionRecord` while evicting its key under `4096` capacity; verifies the in-flight reader finishes cleanly and subsequent post-eviction lookup raises `OracleReplayError("INVALID_AUXILIARY_LATENT")`.

### Static Gates & Test Suites (`/home/ram/safetwin-verify/m1-r2-verify`, CPython `3.11.18`)

- `uv lock --check --offline`: `Resolved 41 packages in 2ms` (exit `0`)
- `uv run --offline ruff check .`: `All checks passed!` (exit `0`)
- `uv run --offline ruff format --check .`: `176 files already formatted` (exit `0`)
- `uv run --offline mypy`: `Success: no issues found in 49 source files` (exit `0`)
- `PYTHONPATH=src:research/src uv run --offline lint-imports --no-cache`: `Analyzed 67 files, 290 dependencies. Contracts: 4 kept, 0 broken.` (exit `0`)
- **3 new M1-R3 concurrency tests** (`test_phase_3c_m1_r3_concurrency.py`): **3 passed in 0.95s** (exit `0`)
- **Combined 80-test suite** (63 original selected incl. packaging isolation + 6 R2 closure + 4 R2-compatible internal `0c765d62...` + 4 lifecycle/boundaries `2bbe67ab...` + 3 M1-R3 concurrency): **80 passed in 18.68s** (exit `0`, `/tmp/m1_r3_combined_cov.json`):

| Scope | Statement | Pure Branch | Missing Branches |
|---|---:|---:|---:|
| `src/safe_twin/` | 831/934 (88.97%) | 180/238 (75.63%) | 58 |
| `research/src/safe_twin_research/` | 2499/2967 (84.23%) | 862/1234 (69.85%) | 372 |
| `oracle/fixtures.py` | 643/760 (84.61%) | 272/398 (68.34%) | 126 |
| `oracle/intake.py` | 206/232 (88.79%) | 78/98 (79.59%) | 20 |
| `oracle/contracts.py` | 381/413 (92.25%) | 113/146 (77.40%) | 33 |
| `oracle/errors.py` | 38/42 (90.48%) | 14/18 (77.78%) | 4 |
| `oracle/serialization.py` | 51/54 (94.44%) | 23/26 (88.46%) | 3 |
| `contracts/oracle_scenario.py` | 62/62 (100.00%) | 11/12 (91.67%) | 1 |

*Note: Final M6 coverage thresholds (>=80% per package, >=90% per applicable module) remain future M6 obligations.*
