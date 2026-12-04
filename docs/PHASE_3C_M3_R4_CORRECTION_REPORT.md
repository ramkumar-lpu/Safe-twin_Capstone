# M3-R4 internal correction report

PHASE_3C_M3_R4_READY_FOR_INDEPENDENT_REVIEW

The controlling R3 independent audit hashes to 45a5715719232eb5ba94b4193d139a853252b1a3efd2d274bf1ed92442b20a80. All 155 members of the R3 manifest verified before edits. The two High findings and the current Project Lead request define this correction.

* Diagnostic disclosure. Intake no longer interpolates validator diagnostics into Stage 4 errors. The public replay boundary emits fixed reasons for provider rejection, invalid auxiliary semantics, stream exhaustion and completed mismatch. It discards nested reasons. A genuine admitted payload with a string in start_delay_s produced the expected typed rejection with retained identity and no marker in the formatted exception.
* Fault classification. OracleInternalError is a RuntimeError with fixed text and retained identity, outside the replay-code taxonomy. Unexpected construction, serialization, internal root-validation and regeneration failures abort. Provider access and attribute capture remain guarded. Replay mismatch requires a completed comparison. Full admission verification follows identity capture and the provider check. No change to registry publication, lookup or eviction.
* Regression scope. Updated the obsolete internal-fault classifications in the R3 regression and added real-input and injected-fault regressions. The retained R3 workspace preserves its original test bytes. Stage 3 refusal, expired-token ordering, authenticated identity and post-capture eviction were exercised by the affected suites.

Private native workspace /home/ram/safetwin-audit/m3r4.O74BwU5f used offline frozen uv dependencies. Final command `pytest -q tests/research/test_phase_3c_m3*.py tests/research/*m1*r3*` returned `16 passed in 3.19s` (0). Focused Ruff returned `All checks passed!` (0). Strict mypy returned `Success: no issues found in 3 source files` (0). During development an intermediate selection returned 11 passed in 2.51s. Ruff initially flagged two empty exception handlers (S110), corrected before final verification. Scientific specifications and downstream phase gates remain unchanged. Independent M3 acceptance is pending.
