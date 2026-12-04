# SAFE-TWIN — Phase 3C Formal Scientific Approval Decision

> **Status**: `PHASE_3C_SCIENTIFIC_SPECIFICATION_APPROVED`  
> **Approval Date**: `2026-12-01`  
> **Authorization Basis**: Explicit Project-Lead scientific approval instruction (`2026-12-01`; no cryptographic signature exists; no personal name, identity, or credentials are invented).  
> **Independent Audit Verdict**: `PHASE_3C_SPEC_READY_FOR_PROJECT_LEAD_APPROVAL` ([CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.8.md](./audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.8.md))  
> **Scope**: Synthetic research specification only (`v0.8`). Supersedes the pending-approval status of the `v0.8` documents without modifying any historical `v0.1`–`v0.8` bytes.

---

## 1. Accepted Baseline & Exact Approved Artifact Bindings

- **Accepted `HEAD`**: `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`
- **Accepted 129-File Fingerprint**: `bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3` (case-insensitive sorted 129 tracked paths, substituting accepted `HEAD` blob bytes for `docs/PROGRESS.md`)

| Artifact | Path | Raw SHA-256 |
|---|---|---|
| **Specification (`S`)** | [SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.8.md](./SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.8.md) | `6c95aec4d3f6d3ff90f8ecc02aeb352b8c82a49435f324efdce41dcef4d4226a` |
| **Scientific Decision Register (`R`)** | [PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.8.md](./PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.8.md) | `3b202e0d465ec9d67e1cdac45377dea4840e74452942be04a87d70f29e6e05b5` |
| **Verification Plan** | [PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.8.md](./PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.8.md) | `7d71f4cd2ac5704a9f10836af1a2053b3e77e31695f8c341fb544029803e13fc` |
| **Correction Report (`v0.8`)** | [PHASE_3C_V08_CORRECTION_REPORT.md](./PHASE_3C_V08_CORRECTION_REPORT.md) | `f47d0b13dae9c3f1f1216da21d3530b456298efd8f08ed46928da45681cbbdd6` |
| **Independent Audit (`v0.8`)** | [CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.8.md](./audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.8.md) | `d00b89d362b253e4c7518ef0034ae470b2015e692f8c2d11899de2e21997791a` |
| **Pre-Approval `PROGRESS.md`** | [PROGRESS.md](./PROGRESS.md) | `7adc1b46c5a49fa25c3fe87b2dcd99dda715e2b8432ba85f577093ef1ec504b2` |

---

## 2. Six Approved Scientific Decisions (`S + R` Jointly Bound)

Every decision below is bound jointly to **`S`** (`6c95aec4d3f6d3ff90f8ecc02aeb352b8c82a49435f324efdce41dcef4d4226a`) and **`R`** (`3b202e0d465ec9d67e1cdac45377dea4840e74452942be04a87d70f29e6e05b5`):

| Decision ID | Approved Scope & Preserved Constraints | Status | Binding |
|---|---|---|---|
| **OD-04** | Synthetic latent-state and stochastic assumptions, conditional degraded masks, scenario-paired shocks, restricted HMAC stream (`safe-twin-oracle-replay-v0.1`), and full trusted canonical reconstruction. Exact distributions and replay rules preserved; synthetic assumptions only (not calibrated real-world distributions). | `APPROVED_FOR_PHASE_3C_RESEARCH_SPECIFICATION` | `S + R` |
| **OD-07** | Greatest-equilibrium (GFP) model, minimum served-rate work model over 30 one-second steps, conservative directed binary64 numerical enclosures, and exact `Fraction` residual certification. Exact mathematical definitions and numerical rules preserved. | `APPROVED_FOR_PHASE_3C_RESEARCH_SPECIFICATION` | `S + R` |
| **OD-08** | Normalized gross loss, criticality weights `(1, 2, 4, 8)`, inclusive harmful threshold `1/20`, exact certificate width limit `1/10000`, and prespecified sensitivity comparisons. Synthetic and uncalibrated; amendment `A001` remains `proposed_not_accepted`. | `APPROVED_FOR_PHASE_3C_RESEARCH_SPECIFICATION` | `S + R` |
| **OD-09** | Indexed release admission, public refusal, six action semantics, and six sterile fixture boundaries, including bounded numerical and replay witnesses. Separation between normal release evaluation and sterile fixtures preserved. | `APPROVED_FOR_PHASE_3C_RESEARCH_SPECIFICATION` | `S + R` |
| **OD-10** | Research-only contracts, trusted provenance, eight-stage evaluation, validated unresolved evidence, whole-variant result digests, and lossless-only legacy conversion. No hidden research information may enter production contracts. | `APPROVED_FOR_PHASE_3C_RESEARCH_SPECIFICATION` | `S + R` |
| **Numerical budget and unresolved-outcome tradeoff** | `K_max=200` cyclic iterations, `W_max=50,000` charged rows across both worlds, no numerical caching, and explicit unresolved outcomes when certification cannot be completed. Approved research design constraints (not measured runtime guarantees); limits must not be increased and unresolved outcomes must not be replaced with fabricated labels. | `APPROVED_FOR_PHASE_3C_RESEARCH_SPECIFICATION` | `S + R` |

---

## 3. Complete `C01`–`C07` & `N01`–`N05` Closure Status

All twelve independent specification findings are **CLOSED** at specification level per [CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.8.md](./audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.8.md):

- **Core Findings (`C01`–`C07`)**: `C01` (`CLOSED`), `C02` (`CLOSED`), `C03` (`CLOSED`), `C04` (`CLOSED`), `C05` (`CLOSED`), `C06` (`CLOSED`), `C07` (`CLOSED`).
- **New Findings (`N01`–`N05`)**: `N01` (`CLOSED`), `N02` (`CLOSED`), `N03` (`CLOSED`), `N04` (`CLOSED`), `N05` (`CLOSED`).

---

## 4. Thirty Fixture Dispositions

All 30 specification-level fixture expectations (`1`–`25`, `18a`–`18f`) are confirmed at specification level by reference to [CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.8.md](./audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.8.md) (`Fixtures and verification gates` table). Certified fixture booleans are sterile test decisions (`harm_label = null`), not released experimental harm labels.

---

## 5. Mandatory Future Implementation Verification Obligations (`OT-01`–`OT-09`)

`OT-01` through `OT-09` from [PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.8.md](./PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.8.md) are retained as mandatory future implementation gates, together with:
- At least `80%` aggregate branch coverage separately for `safe_twin` and `safe_twin_research`.
- At least `90%` module-level branch coverage for applicable new or modified Oracle and research contract modules.
- Assigned `oracle_scenario.py` hardening.
- Offline lock validation (`uv lock --check --offline`), Ruff formatting and lint, strict `mypy`, `lint-imports`, packaging isolation, and independently fingerprinted native WSL acceptance.

These gates remain unexecuted during this formal scientific approval task.

---

## 6. Governance Boundaries, Remaining Limitations & Protected State

- **Explicit Stage Distinction**:
  - **Scientific Specification Approval**: **GRANTED** (`2026-12-01`, synthetic research specification `v0.8` only).
  - **Implementation Authorization**: **PENDING** (`BLOCKED_PENDING_IMPLEMENTATION_AUTHORIZATION`).
  - **Implementation Acceptance**: **PENDING**.
  - **Empirical Research Validation**: **PENDING**.
  - **Production Authorization & Execution**: **DISABLED** (`is_production_eligible: false`).
- **Remaining Limitations & Deferred Obligations**:
  - Original patent and external mathematical materials remain unavailable.
  - This approval does **not** establish empirical calibration, predictive validity, novelty, original-model equivalence, production safety, or implementation correctness.
  - `OD-06` remains unresolved and deferred to the applicable dataset-design phase.
  - `F09`, global `F10`, `F01`, `F12`, and all assigned foundation obligations remain preserved at their assigned gates.
- **Protected State Preserved**: Effective configuration `0.2.2`, proposed configuration `0.2.3-proposed`, `A001` `proposed_not_accepted`, empty applied amendments, Mode B `pending_prompt_2_mode_b`, `null` benchmark hashes, `is_production_eligible: false`, and execution `DISABLED`.
- **Final Protected-Path Verification**: `git diff --exit-code -- src tests research pyproject.toml uv.lock` against accepted `HEAD` `10d99f6d47a902a766d9fb8fe1850be8c602f9a8` returned `0` (`PROTECTED_PATHS=CLEAN`).
