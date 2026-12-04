# SAFE-TWIN — Phase 3C Implementation Authorization (Milestone M1 Only)

> **Date**: 2026-12-01  
> **Prior Scientific Verdict**: `PHASE_3C_SCIENTIFIC_SPECIFICATION_APPROVED` ([PHASE_3C_SCIENTIFIC_APPROVAL_DECISION.md](./PHASE_3C_SCIENTIFIC_APPROVAL_DECISION.md))  
> **Authorized Scope**: **Milestone 3C-M1 ONLY** (research contracts, bounded intake, provenance structures, and canonical serialization)  
> **Production Execution**: **DISABLED** (`is_production_eligible: false`)

---

## 1. Explicit Project-Lead Authorization

Following Project-Lead approval of the independently reviewed Phase 3C `v0.8` scientific specification (`PHASE_3C_SPEC_READY_FOR_PROJECT_LEAD_APPROVAL` -> `PHASE_3C_SCIENTIFIC_SPECIFICATION_APPROVED`), Phase 3C research Oracle implementation is authorized under controlled implementation milestones, with **Milestone 3C-M1 only** authorized by this instruction. Subsequent milestones (`M2`–`M6`) require separate continuation instructions.

---

## 2. Approved Scientific Artifact Bindings

- **Accepted `HEAD`**: `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`
- **Accepted 129-File Fingerprint**: `bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3`

| Artifact | Path | Raw SHA-256 |
|---|---|---|
| **Specification (`v0.8`)** | [SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.8.md](./SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.8.md) | `6c95aec4d3f6d3ff90f8ecc02aeb352b8c82a49435f324efdce41dcef4d4226a` |
| **Decision Register (`v0.8`)** | [PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.8.md](./PHASE_3C_SCIENTIFIC_DECISION_REGISTER_v0.8.md) | `3b202e0d465ec9d67e1cdac45377dea4840e74452942be04a87d70f29e6e05b5` |
| **Verification Plan (`v0.8`)** | [PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.8.md](./PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.8.md) | `7d71f4cd2ac5704a9f10836af1a2053b3e77e31695f8c341fb544029803e13fc` |
| **Correction Report (`v0.8`)** | [PHASE_3C_V08_CORRECTION_REPORT.md](./PHASE_3C_V08_CORRECTION_REPORT.md) | `f47d0b13dae9c3f1f1216da21d3530b456298efd8f08ed46928da45681cbbdd6` |
| **Independent Audit (`v0.8`)** | [CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.8.md](./audits/CODEX_PHASE_3C_SPECIFICATION_REVIEW_v0.8.md) | `d00b89d362b253e4c7518ef0034ae470b2015e692f8c2d11899de2e21997791a` |
| **Scientific Approval Record** | [PHASE_3C_SCIENTIFIC_APPROVAL_DECISION.md](./PHASE_3C_SCIENTIFIC_APPROVAL_DECISION.md) | `8c10e66b9231785e2bbccf6dd5f78d9f3824faea7f81f64254fa9e7972428c38` |

---

## 3. Controlled Implementation Sequence (`M1`–`M6`)

- **`M1` (AUTHORIZED NOW)**: Research contracts, bounded intake, provenance structures, and canonical serialization (`M1-A` through `M1-H` + `oracle_scenario.py` M1 structural hardening).
- **`M2` (PENDING SEPARATE AUTHORIZATION)**: Directed arithmetic, numerical intervals, SCC decomposition, and equilibrium certification.
- **`M3` (PENDING SEPARATE AUTHORIZATION)**: Restricted replay, latent resource construction, and shock reconstruction.
- **`M4` (PENDING SEPARATE AUTHORIZATION)**: Six-action simulation and transition witnesses.
- **`M5` (PENDING SEPARATE AUTHORIZATION)**: Complete staged Oracle, consequence diagnostics, certification, and lossless legacy conversion.
- **`M6` (PENDING SEPARATE AUTHORIZATION)**: Full integration, scientific fixtures, verification gates, and independent acceptance preparation.

---

## 4. Remaining Restrictions

- Scientific assumptions, numerical policies, action semantics, and research contracts must not be redesigned.
- Effective configuration `0.2.2`, proposed configuration `0.2.3-proposed`, `A001` `proposed_not_accepted`, empty applied amendments, Mode B `pending_prompt_2_mode_b`, `null` benchmark hashes, `is_production_eligible: false`, and disabled production execution remain preserved.
- No production API changes, no dependency/lockfile changes, no real restricted root generation, no replay/Oracle/generator execution, no commits or pushes.
