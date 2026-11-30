# SAFE-TWIN Threat Model

> **Status**: Architecture Blueprint — Pre-Implementation  
> **Last Updated**: 2026-11-30  
> **Methodology**: STRIDE + Zero-Trust Boundary Analysis  
> **Related Documents**: [SANDBOX_ARCHITECTURE.md](./SANDBOX_ARCHITECTURE.md), [HIGH_LEVEL_DESIGN.md](./HIGH_LEVEL_DESIGN.md), [DATABASE_DESIGN.md](./DATABASE_DESIGN.md)

---

## 1. Trust Zones & Boundaries

```mermaid
flowchart TB
    Z1["Zone 1: External / Untrusted (AI Agents, Clients, Raw Actions)"]
    Z2["Zone 2: Edge / API Gateway (TLS, AuthN, Rate Limit, Schema Validation)"]
    Z3["Zone 3: Control Plane (RBAC, Tenant Isolation, Policy, Orchestration)"]
    Z4["Zone 4: Evaluation Data Plane (Normalizer, Twin, F0/F1/F2, Decision Engine)"]
    Z5["Zone 5: SandboxEngine (Phase 10+ Untrusted Code Execution — Ephemeral, No Network)"]
    Z6["Zone 6: Data Stores (PostgreSQL RLS + Encryption, Redis)"]
    Z7["Zone 7: Research Plane & Oracle (SEPARATE PACKAGE, CREDS & STORAGE)"]
    Z8["Zone 8: Execution Plane (Future — Action Firewall & Live Infra)"]

    Z1 -->|"TB-1"| Z2
    Z2 -->|"TB-2"| Z3
    Z3 -->|"TB-3"| Z4
    Z4 -->|"TB-4 (Highest Risk)"| Z5
    Z3 -->|"TB-5"| Z6
    Z4 -->|"TB-5"| Z6
    Z4 -.->|"TB-6: FORBIDDEN (Static/Dynamic/Schema/Build Isolation)"| Z7
    Z3 -->|"TB-7: Bound Token + Atomic Nonce + Revalidation"| Z8
```

---

## 2. STRIDE Analysis by Component

| Component | Spoofing | Tampering | Repudiation | Info Disclosure | DoS | Elevation of Privilege |
|-----------|----------|-----------|-------------|-----------------|-----|------------------------|
| **API Gateway / IAM** | Forged JWT/API key | Modified request payload in transit | Missing auth logs | Verbose error stack traces | Request flooding | Role/tenant spoofing |
| **Action Intake & Adapters** | Impersonated `agent_id` | Prompt injection / encoding tricks | Unlogged raw input | Parser error leaks | Zip-bomb / deeply nested AST | Parser RCE via unsafe `eval`/`yaml.load` |
| **F2 Sandbox** | — | Host/fixture tampering | Missing exit/diff logs | Host env/secret leakage | Fork bomb, disk/RAM exhaustion | Container/VM escape to host |
| **Decision Engine** | Spoofed simulation result | Policy bypass | Missing decision rationale | Exposing internal policy thresholds | Budget exhaustion | Hardcoded `AUTHORIZE` or fail-open bug |
| **Research Oracle** | — | Label poisoning | Unversioned experiment | **Ground-truth leakage to online engine** | — | Online service reading `research.*` |
| **Audit Log** | Forged `actor_id` | Log truncation/editing | Unrecorded admin actions | Secrets logged in raw action | Log disk exhaustion | — |

---

## 3. Critical Threat Scenarios & Mitigations

| ID | Threat Scenario | Severity | Technical Mitigation | Target Phase |
|----|-----------------|----------|----------------------|--------------|
| **T-001** | **Sandbox Escape** via malicious `SandboxEngine` payload | Critical | Non-root, `cap-drop=ALL`, read-only rootfs, `seccomp`, no host mounts; Firecracker (preferred) or gVisor in production; never execute on host. | Phase 10 / 16 |
| **T-002** | **Prompt Injection / Obfuscation** in action payload | High | Treat all action inputs as untrusted data; AST/structural parsing only; static obfuscation flags; never pass raw action to LLM-only decisioning. | Phase 1 / 10 |
| **T-003** | **Research Oracle Leakage** to online engine | Critical | Separately packaged/executed Oracle excluded from prod builds; `EffectiveConfig` strips hidden labels/strata/cohort/raw config; separate DB creds & schema; static/dynamic/schema/deployment tests. | Phase 2 / 3 |
| **T-004** | **Cross-Tenant Data Contamination** | Critical | `tenant_id` mandatory on all contracts, PostgreSQL Row-Level Security (RLS), tenant-prefixed Redis keys, per-tenant sandbox destruction. | Phase 2 / 13 |
| **T-005** | **Authorization Replay / Parameter Tampering** | High | Token bound to tenant, principal, canonical action digest, normalized parameters hash, target resource, snapshot version, policy version, decision ID, timestamps, and single-use nonce; atomic Redis consumption + revocation list; auth service unavailability fails closed (`BLOCK`). | Phase 11 / 15 |
| **T-006** | **Resource Exhaustion / Algorithmic DoS** | High | Strict request size limits, AST depth limits, per-tenant quotas, adaptive compute budgets, `cgroups` + wall-clock `SIGKILL` timeouts. | Phase 6 / 10 / 13 |
| **T-007** | **Supply-Chain Compromise** | High | Pinned dependencies, minimal dependency policy (`RULE-DIS-02`), automated vulnerability/secret scanning in CI (`pip-audit`, `gitleaks`). | Phase 0 |
| **T-008** | **Audit Log Tampering** | High | Append-only DB permissions, SHA-256 hash chaining (`prev_entry_hash -> entry_hash`), periodic external WORM export. | Phase 2 / 11 |
| **T-009** | **Unauthorized Execution Bypassing Firewall** | Critical | Execution Plane disabled in Phases 0–14; Action Firewall default-deny requiring verified `AUTHORIZE` token; short-lived scoped credentials. | Phase 11 / 15 |
| **T-010** | **TOCTOU Environment Drift** | High | `EnvironmentStateRevalidator` verifies live state hash matches evaluated `TwinSnapshot.state_hash` immediately prior to execution. | Phase 15 |

---

## 4. Residual Risks & Security Testing

- **Residual Risks**: Zero-day kernel/hypervisor vulnerabilities in container/VM runtimes; synthetic-to-real modeling gaps where an action behaves differently against live infrastructure than against a twin snapshot.
- **Security Testing Requirements**: Automated boundary/isolation tests (`import-linter`, RLS tests), input fuzzing (Hypothesis), sandbox escape test suite (Phase 10), and independent third-party penetration testing before Phase 16 production approval.
