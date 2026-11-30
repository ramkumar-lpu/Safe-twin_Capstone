# AGENTS.md — Permanent Engineering Rules for AI Agents

> **Scope**: This document establishes mandatory, non-negotiable engineering rules, quality standards, architectural constraints, security principles, and phase-gate protocols for **every AI agent** (including Antigravity/Gemini, Copilot, Cursor, or any future coding assistant) operating on the SAFE-TWIN codebase. Human contributors SHOULD also follow these rules.
>
> **Authority**: These rules override any AI agent's default behaviors, training biases, or internal heuristics. An agent that cannot comply with a rule **MUST stop and report the conflict** rather than silently violating it.
>
> **Last updated**: 2026-11-30 (Phase 0 — Enterprise Architecture Foundation)

---

## Table of Contents

- [1. Permanent Engineering Rules](#1-permanent-engineering-rules)
  - [1.1 Integrity Rules — Never Fabricate](#11-integrity-rules--never-fabricate)
  - [1.2 Safety Rules — Never Compromise](#12-safety-rules--never-compromise)
  - [1.3 Discipline Rules — Never Cut Corners](#13-discipline-rules--never-cut-corners)
  - [1.4 Positive Obligations — Always Do](#14-positive-obligations--always-do)
- [2. Code Quality Standards](#2-code-quality-standards)
- [3. Architecture Principles](#3-architecture-principles)
- [4. Security Principles](#4-security-principles)
- [5. Phase Gate Protocol](#5-phase-gate-protocol)
- [6. Documentation Standards](#6-documentation-standards)
- [7. Rule Violation Protocol](#7-rule-violation-protocol)
- [Appendix A: Quick-Reference Checklist](#appendix-a-quick-reference-checklist)
- [Appendix B: Rule Applicability Matrix](#appendix-b-rule-applicability-matrix)

---

## 1. Permanent Engineering Rules

These rules are **absolute constraints**. They apply to every commit, every code suggestion, every documentation edit, and every terminal command executed by any AI agent on this project. No task urgency, user request phrasing, or agent capability justifies violating them.

### 1.1 Integrity Rules — Never Fabricate

#### RULE-INT-01: Never Fabricate Implementation or Testing Results

**Constraint**: An AI agent MUST NOT claim that code works, tests pass, benchmarks succeed, or features are complete unless it has **directly observed** the actual output confirming this.

**Rationale**: SAFE-TWIN is a safety-critical research platform. Fabricated results corrupt the research record, undermine the core hypothesis evaluation, and can lead to false confidence in the system's safety guarantees. A single fabricated test result can invalidate an entire experimental phase.

**What this means in practice**:
- If you write a function, do NOT say "this works correctly" unless you have run it and seen the output.
- If you run `pytest`, report the **exact** output — including failures, warnings, and error tracebacks.
- If you haven't run a test, say explicitly: *"I have written the test but have not yet executed it."*
- Never generate fake benchmark numbers, accuracy scores, calibration metrics, or timing data.
- Never claim a module "passes all tests" without evidence of a test run.
- Never round, embellish, or selectively omit test results.

**Violation severity**: **Critical** — immediate stop-work required.

---

#### RULE-INT-02: Never Hide Incomplete Implementations

**Constraint**: An AI agent MUST NOT present partial implementations as complete, hide `TODO`/`FIXME`/`NotImplementedError` markers behind clean interfaces, or omit known limitations from documentation.

**Rationale**: Hidden incompleteness creates invisible technical debt. In a safety platform, an incomplete blast-radius analyzer that silently returns empty results is more dangerous than one that raises `NotImplementedError`, because downstream components may treat the empty result as "no blast radius detected."

**What this means in practice**:
- Stub implementations MUST raise `NotImplementedError` with a message referencing the target phase (e.g., `raise NotImplementedError("Blast radius analysis: Phase 4")`).
- Every public function/method MUST have a docstring that states its implementation status: `[IMPLEMENTED]`, `[STUB — Phase N]`, or `[PARTIAL — see TODOs]`.
- When generating code with known gaps, explicitly list them in your response.
- Never silently swallow exceptions to make code "appear to work."

**Violation severity**: **Critical** — immediate stop-work required.

---

#### RULE-INT-03: Report Actual Command Outputs and Test Failures

**Constraint**: When executing commands, an AI agent MUST report the **actual stdout/stderr output** faithfully. Test failures, lint errors, type-check violations, and build errors MUST be reported as-is, not paraphrased into success.

**Rationale**: The human reviewer depends on accurate agent reports to make phase-gate decisions. A paraphrased "mostly passed" hides the specific failure that may indicate a design flaw.

**What this means in practice**:
- Copy-paste or directly quote command output.
- If output is too long, provide the full error/failure sections and summarize only the passing sections.
- Explicitly state exit codes.
- If a command times out or cannot be run, say so — do not guess the output.

**Violation severity**: **High** — must correct before proceeding.

---

### 1.2 Safety Rules — Never Compromise

#### RULE-SEC-01: Never Introduce Hardcoded Safety Decisions

**Constraint**: An AI agent MUST NOT hardcode safety verdicts (`AUTHORIZE`, `REVIEW`, `BLOCK`) or bypass the Decision Engine's evaluation pipeline with static return values, feature flags that always resolve to "safe," or mock objects in production paths.

**Rationale**: SAFE-TWIN's core value proposition is evidence-based safety evaluation through uncertainty-aware simulation. A hardcoded `AUTHORIZE` defeats the entire system. Even in test code, hardcoded decisions must be clearly marked as test fixtures and must never be importable from production modules.

**What this means in practice**:
- Safety decisions MUST flow through the Decision Engine (or its designated test double).
- Test fixtures that return fixed decisions MUST live in `tests/` directories and MUST NOT be importable from `src/`.
- Never add `if DEBUG: return ActionDecision.AUTHORIZE` or equivalent bypass logic.
- Configuration-driven overrides (e.g., "auto-approve read-only actions") MUST still flow through the policy evaluation pipeline, not bypass it.

**Violation severity**: **Critical** — immediate stop-work required.

---

#### RULE-SEC-02: Never Bypass Security Boundaries

**Constraint**: An AI agent MUST NOT circumvent trust boundaries, tenant isolation, RBAC checks, authentication/authorization gates, or any security control — even to "simplify testing" or "speed up development."

**Rationale**: SAFE-TWIN operates on a zero-trust, defense-in-depth, default-deny security model. Every boundary exists for a reason. Bypassing one "temporarily" creates a path that may survive into production.

**What this means in practice**:
- Never add `# TODO: add auth check later` and ship code without the check.
- Never disable RBAC in test configurations that are also used as development defaults.
- Never create "admin backdoor" endpoints, even for debugging.
- Never store credentials, tokens, or secrets in source code, test fixtures, or configuration files committed to version control.
- Test doubles for auth MUST be explicitly scoped to test contexts and MUST NOT weaken the security model.

**Violation severity**: **Critical** — immediate stop-work required.

---

#### RULE-SEC-03: Never Expose Research Oracle Information to the Online Engine

**Constraint**: An AI agent MUST NOT create any import path, API endpoint, shared memory region, message queue, database view, file path, or any other mechanism by which the Research Oracle's ground-truth data, labels, or internal state could be accessed by the online safety decision engine (Evaluation Data Plane or Control Plane).

**Rationale**: The Research Oracle exists in the Independent Research Plane to provide unbiased ground-truth evaluation of the safety engine's decisions. If the online engine can access Oracle data, the entire research methodology is invalidated — the system would be "cheating" by looking at the answers during the test.

**What this means in practice**:
- The Oracle MUST live in a separately packaged Python namespace (`safe_twin_research.oracle`).
- Production modules (`safe_twin.control`, `safe_twin.evaluation`, `safe_twin.execution`) MUST NOT import from `safe_twin_research`.
- Import boundary enforcement MUST be automated (via lint rules, import-linter, or CI checks).
- Shared infrastructure (database, message bus) MUST use separate schemas/topics/credentials with no cross-access grants.
- If you are unsure whether a data path would leak Oracle information, **stop and ask**.

**Violation severity**: **Critical** — immediate stop-work and architecture review required.

```mermaid
flowchart LR
    subgraph "Online Engine (NEVER accesses Oracle)"
        CP["Control Plane"]
        EDP["Evaluation Data Plane"]
        EP["Execution Plane"]
    end

    subgraph "Independent Research Plane"
        Oracle["Ground-Truth Oracle"]
        Bench["Benchmark Management"]
        Stats["Statistical Analysis"]
    end

    Oracle -- "Ground-truth labels" --> Bench
    Bench -- "Offline metrics only" --> Stats

    CP -. "❌ FORBIDDEN" .-> Oracle
    EDP -. "❌ FORBIDDEN" .-> Oracle
    EP -. "❌ FORBIDDEN" .-> Oracle

    style Oracle fill:#d32f2f,color:#fff,stroke:#b71c1c
    style CP fill:#1565c0,color:#fff
    style EDP fill:#2e7d32,color:#fff
    style EP fill:#ef6c00,color:#fff
```

---

#### RULE-SEC-04: Never Execute Untrusted Code Directly on the Host

**Constraint**: An AI agent MUST NOT execute arbitrary, user-provided, or agent-action code directly on the host operating system. All untrusted code execution MUST occur inside isolated sandbox environments (containers, VMs, or equivalent).

**Rationale**: SAFE-TWIN evaluates potentially harmful AI agent actions. Executing untrusted code on the host could compromise the development environment, exfiltrate data, or corrupt the research infrastructure. Docker alone is NOT considered sufficient isolation for hostile code — defense-in-depth (gVisor, Firecracker, seccomp, AppArmor, or equivalent) is required for production.

**What this means in practice**:
- Never `eval()`, `exec()`, or `subprocess.run()` on user/agent-submitted code outside a sandbox.
- During development (before sandbox infrastructure is built), untrusted code evaluation MUST be simulated/mocked, never actually executed.
- Sandbox implementations MUST enforce resource limits (CPU, memory, disk, network, time).
- File system access from sandboxes MUST be restricted to ephemeral scratch volumes.
- Network access from sandboxes MUST be disabled by default, enabled only via explicit policy.

**Violation severity**: **Critical** — immediate stop-work required.

---

#### RULE-SEC-05: Never Expose Secrets

**Constraint**: An AI agent MUST NOT commit, log, print, or transmit secrets (API keys, database passwords, tokens, private keys, certificates) in source code, documentation, chat responses, CI logs, or any other artifact.

**Rationale**: Leaked secrets can lead to unauthorized access, data breaches, and supply chain attacks. Secrets in git history are extremely difficult to fully remove.

**What this means in practice**:
- Use environment variables or a secrets manager (e.g., `.env` files in `.gitignore`, AWS Secrets Manager, HashiCorp Vault).
- Never hardcode connection strings with embedded credentials.
- Configuration examples MUST use placeholder values (e.g., `DATABASE_URL=postgresql://user:PASSWORD_HERE@host:5432/db`).
- If you accidentally encounter a secret in output, **do not reproduce it** — flag it for the human reviewer.
- Pre-commit hooks SHOULD include secret scanning (e.g., `detect-secrets`, `gitleaks`).

**Violation severity**: **Critical** — immediate remediation required.

---

#### RULE-SEC-06: Never Publish or Push Source Code Without Explicit Approval

**Constraint**: An AI agent MUST NOT execute `git push`, publish packages to PyPI/npm, create GitHub releases, deploy to any environment, or share code externally without **explicit, per-action human approval**.

**Rationale**: SAFE-TWIN is a research project with intellectual property considerations. Premature publication could expose unfinished security mechanisms, leak proprietary research methodology, or violate academic integrity requirements.

**What this means in practice**:
- `git add` and `git commit` to a local branch are permitted.
- `git push`, `gh release create`, `pip publish`, `npm publish`, and any equivalent MUST be preceded by explicit human approval in the conversation.
- Never configure CI/CD to auto-deploy without human gates.
- If asked to "push this," confirm scope (branch, remote, what's included) before executing.

**Violation severity**: **High** — must obtain approval before retrying.

---

### 1.3 Discipline Rules — Never Cut Corners

#### RULE-DIS-01: Never Modify Unrelated Files

**Constraint**: An AI agent MUST NOT modify files outside the scope of the current task. If a cross-cutting change is needed (e.g., a shared utility update), it MUST be flagged to the human reviewer and handled as a separate, tracked change.

**Rationale**: Unscoped modifications create untraceable side effects, make code review harder, and can introduce regressions in unrelated subsystems. In a multi-phase project with strict phase boundaries, an unrelated change can invalidate a completed phase's acceptance criteria.

**What this means in practice**:
- Before editing a file, verify it is within the scope of the current task/phase.
- If you discover a bug in an unrelated file, **report it** but do not fix it in the current changeset.
- Refactoring that spans multiple modules requires explicit approval and a dedicated task.
- Configuration file changes (e.g., `pyproject.toml`, `Dockerfile`) that affect multiple modules must be reviewed for blast radius.

**Violation severity**: **Medium** — must revert and re-scope.

---

#### RULE-DIS-02: Never Install Unnecessary Dependencies

**Constraint**: An AI agent MUST NOT add dependencies to `pyproject.toml`, `requirements.txt`, `package.json`, or any dependency manifest without (a) a clear justification tied to a current-phase requirement, and (b) verification that the dependency is actively maintained, appropriately licensed, and does not introduce known vulnerabilities.

**Rationale**: Every dependency is an attack surface, a maintenance burden, and a potential license encumbrance. SAFE-TWIN's technology stack is deliberately curated. Adding "convenience" libraries undermines architectural discipline.

**What this means in practice**:
- Before adding a dependency, check if the needed functionality can be achieved with the existing stack.
- New dependencies MUST be listed in the PR description with justification.
- Prefer standard library solutions over third-party packages for simple tasks.
- Never add a dependency "just in case" or because it was convenient in another project.
- Pin dependency versions explicitly.

**Violation severity**: **Medium** — must justify or remove.

---

#### RULE-DIS-03: Maintain Strict Module Boundaries

**Constraint**: An AI agent MUST respect the defined package/module structure and MUST NOT create circular dependencies, reach across architectural plane boundaries (except through defined interfaces), or place code in incorrect modules for convenience.

**Rationale**: SAFE-TWIN's four-plane architecture depends on clean module boundaries for security isolation, independent testability, and future distribution. Cross-boundary imports create hidden coupling that makes the system fragile and undeployable.

**What this means in practice**:
- Code in `safe_twin.control` MUST NOT directly import from `safe_twin.evaluation` internals — use defined interfaces.
- Code in any online plane MUST NOT import from `safe_twin_research` (see RULE-SEC-03).
- Shared types, interfaces, and utilities go in a designated shared module (e.g., `safe_twin.core` or `safe_twin.shared`).
- Use `import-linter` or equivalent to enforce boundaries in CI.

```mermaid
flowchart TD
    subgraph "Allowed Dependencies"
        Core["safe_twin.core\n(shared types, interfaces)"]
        Control["safe_twin.control"]
        Eval["safe_twin.evaluation"]
        Exec["safe_twin.execution"]
        Research["safe_twin_research"]
    end

    Control --> Core
    Eval --> Core
    Exec --> Core
    Research --> Core

    Control -- "via interfaces" --> Eval
    Control -- "via interfaces" --> Exec

    Research -. "❌ No imports INTO online planes" .-> Control
    Research -. "❌ No imports INTO online planes" .-> Eval
    Research -. "❌ No imports INTO online planes" .-> Exec

    style Core fill:#7b1fa2,color:#fff
    style Research fill:#d32f2f,color:#fff
```

---

### 1.4 Positive Obligations — Always Do

#### RULE-POS-01: Use Typed Interfaces and Structured Validation

**Constraint**: All public interfaces (function signatures, API contracts, configuration schemas, inter-module messages) MUST use type annotations and Pydantic models for structured validation. `Any`, `dict`, and untyped parameters are prohibited in public APIs.

**Rationale**: Type safety is the first line of defense against integration errors. In a safety-critical system, a mistyped field that silently passes validation can lead to incorrect safety decisions.

**What this means in practice**:
- Every public function MUST have full type annotations (parameters and return type).
- API request/response bodies MUST be Pydantic `BaseModel` subclasses.
- Configuration MUST be loaded through validated Pydantic settings.
- Internal data transfer MUST use typed dataclasses or Pydantic models, never raw dicts.
- Generic containers MUST be parameterized (e.g., `list[ActionResult]`, not `list`).

---

#### RULE-POS-02: Write Automated Tests for Implemented Behavior

**Constraint**: Every implemented function, class, or module MUST have corresponding automated tests. Tests MUST validate actual behavior, not just that code "doesn't crash."

**Rationale**: SAFE-TWIN's research validity depends on verified, reproducible behavior. Untested code is unverified code, and unverified safety logic is dangerous.

**What this means in practice**:
- Unit tests for every public function/method.
- Integration tests for inter-module interactions.
- Property-based tests (Hypothesis) for algorithmic components (simulation, uncertainty estimation, decision logic).
- Tests MUST assert on **specific, meaningful outputs** — not just `assert result is not None`.
- Test names MUST describe the scenario and expected behavior (e.g., `test_decision_engine_blocks_when_uncertainty_exceeds_threshold`).
- Edge cases, boundary conditions, and error paths MUST be tested.

---

#### RULE-POS-03: Maintain Architecture Decision Records

**Constraint**: Every significant architectural decision MUST be recorded in an ADR (Architecture Decision Record) in `docs/adr/`. This includes technology choices, pattern selections, boundary definitions, and trade-off resolutions.

**Rationale**: SAFE-TWIN is a research platform with a 16-phase development plan spanning months. Decisions made in Phase 0 will be questioned in Phase 10. ADRs provide institutional memory and prevent re-litigation of settled decisions.

**What this means in practice**:
- Use the standard ADR format: Title, Status, Context, Decision, Consequences.
- ADRs are numbered sequentially (`0001-modular-monolith.md`, `0002-oracle-isolation.md`, etc.).
- ADRs are **immutable once accepted** — superseded decisions get a new ADR that references the old one.
- An AI agent proposing a significant decision MUST draft the ADR as part of the proposal.

---

#### RULE-POS-04: Update Project Progress After Every Approved Phase

**Constraint**: After every phase completion and approval, the AI agent MUST update the project tracking documentation (`docs/progress.md` or equivalent) with: phase completed, date, key deliverables, any deviations from plan, and open items carried forward.

**Rationale**: Accurate progress tracking is essential for a multi-phase research project. It provides visibility into velocity, scope changes, and accumulated technical debt.

---

#### RULE-POS-05: Stop at Phase Boundaries and Request Approval

**Constraint**: An AI agent MUST NOT begin work on Phase N+1 until Phase N has been explicitly approved by the human project lead. This applies even if the agent "knows" what Phase N+1 requires.

**Rationale**: Phase boundaries are quality gates. Each phase has acceptance criteria that must be verified before building on top of them. Proceeding without approval risks building on an unvalidated foundation.

**What this means in practice**:
- When you complete a phase's deliverables, present them for review and **stop**.
- Do not "get a head start" on the next phase.
- If blocked waiting for approval, work on documentation, tests, or refactoring within the current phase scope.
- Phase boundary crossings MUST be recorded in the progress log.

---

## 2. Code Quality Standards

### 2.1 Python Standards

| Tool | Configuration | Enforcement |
|------|--------------|-------------|
| **Ruff** | Linter + formatter; configured in `pyproject.toml` | CI-blocking; must pass before merge |
| **Mypy** | Strict mode (`--strict`) | CI-blocking; 100% type coverage target for core modules |
| **Pydantic** | v2 with strict validation | All external data boundaries |

**Specific Python rules**:
- Target Python 3.11+ — use modern syntax (`match`, `type` aliases, `|` union syntax).
- All modules MUST have `__all__` exports defined.
- No wildcard imports (`from x import *`).
- No mutable default arguments.
- Docstrings: Google style, mandatory for all public APIs.
- String formatting: f-strings preferred; never `%` formatting.
- Path handling: `pathlib.Path`, never string concatenation.
- Logging: `structlog` or stdlib `logging` with structured output; never `print()` in production code.

### 2.2 Testing Standards

| Framework | Purpose | Scope |
|-----------|---------|-------|
| **Pytest** | Unit and integration testing | All modules |
| **Hypothesis** | Property-based testing | Algorithmic components, data validation, simulation logic |
| **Coverage.py** | Coverage measurement | Minimum 80% line coverage; 100% target for safety-critical paths |

**Specific testing rules**:
- Test files mirror source structure: `src/safe_twin/evaluation/engine.py` → `tests/evaluation/test_engine.py`.
- Fixtures MUST be scoped appropriately (`function`, `class`, `module`, `session`).
- No test interdependencies — every test MUST pass in isolation and in any order.
- Flaky tests are bugs — fix or quarantine them, never ignore.
- Tests MUST NOT require network access, database connections, or Docker unless explicitly marked as integration tests.
- Hypothesis settings: `max_examples=200` for CI, `max_examples=1000` for thorough local runs.

### 2.3 TypeScript/React Standards (Phase 12+)

> [!NOTE]
> TypeScript and React standards apply starting from Phase 12 (Backend APIs and Dashboard). These are **proposed** and will be finalized during Phase 12 planning.

- TypeScript strict mode enabled.
- ESLint + Prettier for linting and formatting.
- React functional components with hooks only — no class components.
- All API responses typed with Zod or equivalent runtime validation.

### 2.4 Pre-Commit Pipeline

```mermaid
flowchart LR
    A["git commit"] --> B["pre-commit hooks"]
    B --> C["Ruff lint"]
    B --> D["Ruff format"]
    B --> E["Mypy strict"]
    B --> F["Secret scanning"]
    B --> G["Import boundary check"]
    C --> H{"All pass?"}
    D --> H
    E --> H
    F --> H
    G --> H
    H -- "Yes" --> I["Commit accepted"]
    H -- "No" --> J["Commit rejected\n(fix and retry)"]

    style J fill:#d32f2f,color:#fff
    style I fill:#2e7d32,color:#fff
```

---

## 3. Architecture Principles

### 3.1 Four-Plane Architecture Is Mandatory

The SAFE-TWIN system is organized into four architectural planes. This structure is a **confirmed architectural decision** (see context document) and is non-negotiable.

| Plane | Purpose | Phase Activation | Runtime Status |
|-------|---------|-----------------|----------------|
| **Control Plane** | API Gateway, IAM, orchestration, policy, human workflows | Phase 0+ | Active |
| **Evaluation Data Plane** | Action intake, normalization, simulation, decision engine | Phase 1+ | Active |
| **Execution Plane** | Action firewall, controlled execution, recovery | Phase 10+ | **Disabled during research** |
| **Independent Research Plane** | Oracle, benchmarks, experiments, statistical analysis | Phase 3+ | Active (isolated) |

> [!IMPORTANT]
> The Execution Plane is **disabled during the research phase**. Code for it may be scaffolded, but it MUST NOT be activated or made callable from the online engine until explicitly enabled in Phase 10+.

### 3.2 Trust Boundaries Are Non-Negotiable

Trust boundaries define where data validation, authentication, authorization, and sanitization MUST occur. They are not suggestions — they are load-bearing security structures.

```mermaid
flowchart TD
    External["External Clients\n(AI Agents, SDKs, Dashboard)"]

    subgraph TB1["Trust Boundary 1: API Gateway"]
        GW["Authentication\nRate Limiting\nInput Validation"]
    end

    subgraph TB2["Trust Boundary 2: Tenant Isolation"]
        TI["Tenant Context Injection\nRBAC Enforcement\nData Partitioning"]
    end

    subgraph TB3["Trust Boundary 3: Evaluation Isolation"]
        EI["Action Normalization\nSchema Validation\nSandbox Boundary"]
    end

    subgraph TB4["Trust Boundary 4: Research Isolation"]
        RI["No Online Access\nSeparate Credentials\nOffline-Only Data Flow"]
    end

    External --> TB1
    TB1 --> TB2
    TB2 --> TB3
    TB3 -.-> |"❌ NEVER"| TB4

    style TB4 fill:#d32f2f,color:#fff
    style TB1 fill:#1565c0,color:#fff
    style TB2 fill:#1565c0,color:#fff
    style TB3 fill:#1565c0,color:#fff
```

### 3.3 Research Oracle Isolation Is Absolute

This principle warrants its own section because of its critical importance to research validity.

**The Ground-Truth Oracle**:
- Lives exclusively in the Independent Research Plane.
- Provides known-correct safety labels for synthetic scenarios.
- Is used **only** for offline evaluation of the safety engine's accuracy, calibration, and decision quality.
- MUST NEVER be accessible to any component that participates in online safety decisions.

**Isolation mechanisms** (confirmed requirements):
1. Separately packaged Python namespace (`safe_twin_research.oracle`).
2. Automated import boundary enforcement in CI.
3. Separate database schema with no cross-access grants.
4. No shared message queues or event buses between Oracle and online planes.

**Isolation mechanisms** (proposed, to be finalized in later phases):
- Separate network segments in production deployment.
- Separate service accounts with no cross-role grants.
- Audit logging of any attempted cross-boundary access.

### 3.4 Modular Monolith First

**Confirmed decision**: SAFE-TWIN starts as a modular monolith with clearly defined service boundaries (Python packages with explicit public APIs and enforced import restrictions).

**Rationale**: The dev environment (single developer machine, 16GB RAM) and research focus do not justify distributed systems complexity. Clean module boundaries now enable future extraction into microservices if and when measured need arises.

**What this means**:
- Communication between planes uses in-process function calls through defined interfaces (abstract base classes, protocols).
- No premature introduction of message queues, service meshes, or RPC frameworks.
- Interfaces MUST be designed as if modules could be deployed independently (no shared mutable state, no implicit coupling).
- Distribution decisions require ADRs with performance/scalability data justifying the split.

> [!WARNING]
> "Distribute only when measured need" means actual profiling data, load test results, or scaling requirements — not theoretical arguments about future scale.

### 3.5 Multi-Fidelity Simulation Pipeline

The simulation pipeline is a core architectural element with three fidelity levels:

| Level | Name | Method | Speed | Accuracy | Phase |
|-------|------|--------|-------|----------|-------|
| **F0** | Structural & Dependency Estimation | Fast structural and dependency-based consequence estimation | Fastest | Provisional | Phase 5 |
| **F1** | State-Aware Simulation | Service state, capacity, redundancy, load, and dependency propagation | Medium | Provisional | Phase 4-5 |
| **F2** | Probabilistic Consequence Simulation | Higher-fidelity probabilistic consequence simulation with configurable budgets | Configurable | Provisional | Phase 5 |

*Note*: F0/F1/F2 operate independently of Docker and arbitrary code execution. `SandboxEngine` (Phase 10+) is a separate abstraction for isolated execution and runtime evidence collection.

**Adaptive refinement** selects the appropriate fidelity based on:
- Risk level of the proposed action
- Uncertainty of lower-fidelity results
- Available computational budget
- Tenant-specific policy constraints

---

## 4. Security Principles

### 4.1 Foundational Security Model

SAFE-TWIN operates on three foundational security principles that inform every design decision:

| Principle | Definition | Implication |
|-----------|-----------|-------------|
| **Zero Trust** | No implicit trust based on network location, identity, or prior authentication | Every request is authenticated and authorized at every boundary |
| **Defense in Depth** | Multiple independent security layers | A single compromised layer does not grant full access |
| **Default Deny** | All access is denied unless explicitly permitted | Permissions are additive; absence of a grant means denial |

### 4.2 Execution Security

> [!CAUTION]
> **Docker alone is NOT sufficient isolation for hostile code.** This is a confirmed architectural constraint. Production-grade isolation requires defense-in-depth: container isolation + runtime security (gVisor/Firecracker) + seccomp profiles + AppArmor/SELinux + network namespace isolation + resource quotas.

**During research phases** (before `SandboxEngine` infrastructure is built in Phase 10+):
- Untrusted code execution is **never** performed on the host or inside F0/F1/F2 research simulations.
- No real infrastructure or container sandbox is required for Phase 5–9 research simulations.

**Execution environment requirements** (for Phase 10+):
- Ephemeral environments: created per-evaluation, destroyed after use.
- No persistent state: sandboxes start from a clean snapshot every time.
- Resource limits: CPU, memory, disk I/O, wall-clock time, network (disabled by default).
- Filesystem: read-only base image + ephemeral scratch volume.
- Capability dropping: minimal Linux capabilities, no `CAP_SYS_ADMIN`, no `CAP_NET_RAW`.

### 4.3 Data Security

- **Tenant data isolation**: Enforced at the data layer (row-level security, schema-per-tenant, or separate databases — decision to be made in Phase 13).
- **Secrets management**: Environment variables for development; dedicated secrets manager for production.
- **Audit logging**: All security-relevant events (authentication, authorization decisions, policy changes, data access) MUST be logged with sufficient context for forensic analysis.
- **Data classification**: Action payloads, simulation results, and Oracle data have different sensitivity levels and handling requirements.

### 4.4 Dependency Security

- All dependencies MUST be pinned to exact versions.
- Dependency updates MUST be reviewed for security advisories.
- Use `pip-audit`, `safety`, or equivalent for automated vulnerability scanning.
- No dependencies from untrusted sources or personal forks without review.

---

## 5. Phase Gate Protocol

### 5.1 Phase Structure

SAFE-TWIN follows a 17-phase (0–16) development plan. Each phase builds on validated outputs of prior phases. Phases are **sequential quality gates**, not arbitrary milestones.

```mermaid
flowchart LR
    P0["Phase 0\nArchitecture\nFoundation"]
    P1["Phase 1\nConfig &\nContracts"]
    P2["Phase 2\nSchemas &\nTrust"]
    P3["Phase 3\nSynthetic &\nOracle"]
    P4["Phase 4\nDigital Twin &\nDep Graph"]
    P5["Phase 5\nSimulation &\nUncertainty"]
    P6["Phase 6\nAdaptive &\nDecision"]
    P7["Phase 7\nResearch\nDiagnostics"]
    P8["Phase 8\nBenchmark\nFreeze"]
    P9["Phase 9\nControlled\nExperiments"]
    P10["Phase 10\nStatic Analysis\n& Sandbox"]
    P11["Phase 11\nAction Firewall\n& Policy"]
    P12["Phase 12\nBackend APIs\n& Dashboard"]
    P13["Phase 13\nMulti-tenancy\n& SDK"]
    P14["Phase 14\nDistributed\nInfra"]
    P15["Phase 15\nLive Twin &\nMonitoring"]
    P16["Phase 16\nSecurity Audit\n& Production"]

    P0 --> P1 --> P2 --> P3 --> P4 --> P5 --> P6 --> P7 --> P8 --> P9 --> P10 --> P11 --> P12 --> P13 --> P14 --> P15 --> P16
```

### 5.2 Gate Requirements

Every phase boundary enforces the following protocol:

| Step | Actor | Action |
|------|-------|--------|
| 1 | AI Agent | Complete all deliverables for current phase |
| 2 | AI Agent | Run full test suite and report results (actual, not fabricated) |
| 3 | AI Agent | Run linting and type checking; report results |
| 4 | AI Agent | Update documentation to reflect current state |
| 5 | AI Agent | Present summary: deliverables, test results, known issues, deviations from plan |
| 6 | AI Agent | **STOP — do not proceed to next phase** |
| 7 | Human Lead | Review deliverables against acceptance criteria |
| 8 | Human Lead | Approve, request changes, or reject |
| 9 | AI Agent | If approved: update progress log and begin next phase |
| 9 | AI Agent | If changes requested: address feedback within current phase scope |

### 5.3 Phase Boundary Rules

- **No pre-work**: Do not scaffold, prototype, or "prepare" Phase N+1 code during Phase N (exception: interface definitions explicitly required by Phase N).
- **No scope creep**: If a Phase N task reveals a need for Phase N+1 functionality, document it as a dependency and stop.
- **Carry-forward tracking**: Any known issue, limitation, or TODO deferred from Phase N MUST be recorded in the phase completion report and tracked for resolution.
- **Regression prevention**: Phase N+1 MUST NOT break any Phase N acceptance criteria. If it does, the regression MUST be fixed before Phase N+1 can be completed.

---

## 6. Documentation Standards

### 6.1 Classification of Statements

All documentation (including code comments, docstrings, ADRs, and design docs) MUST clearly distinguish between the following categories:

| Label | Meaning | Example |
|-------|---------|---------|
| **[CONFIRMED]** | Agreed upon, implemented or committed to | "The system uses a four-plane architecture." |
| **[PROPOSED]** | Recommended but not yet approved | "We propose using OPA for policy evaluation." |
| **[ASSUMPTION]** | Believed true but not verified | "Assuming F1 simulation completes in <100ms for typical actions." |
| **[FUTURE]** | Planned for a later phase, not yet designed | "Kubernetes deployment will be addressed in Phase 14." |
| **[OUT-OF-SCOPE]** | Explicitly excluded from the project | "Real-time video monitoring is out of scope." |
| **[OPEN QUESTION]** | Requires a decision that hasn't been made | "Should tenant data use schema-per-tenant or row-level security?" |

> [!IMPORTANT]
> **Never silently convert an assumption into a confirmed requirement.** If an assumption is validated, explicitly update its classification with a reference to the evidence.

### 6.2 Mermaid Diagram Standards

- Use Mermaid diagrams for architecture, data flows, state machines, and process flows.
- Supported types: `flowchart`, `sequenceDiagram`, `stateDiagram-v2`, `classDiagram`, `erDiagram`.
- Quote node labels containing special characters.
- No HTML tags in labels.
- Keep diagrams focused — one concept per diagram; use multiple diagrams over one complex one.

### 6.3 File Organization

| Document | Location | Purpose |
|----------|----------|---------|
| `AGENTS.md` | Project root | This file — permanent AI agent rules |
| `README.md` | Project root | Project overview and quickstart |
| `docs/adr/` | ADR directory | Architecture Decision Records |
| `docs/progress.md` | Docs | Phase completion tracking |
| `docs/architecture/` | Docs | Architecture design documents |
| `docs/research/` | Docs | Research methodology and results |
| `CHANGELOG.md` | Project root | Version history and notable changes |

---

## 7. Rule Violation Protocol

### 7.1 Severity Levels

| Severity | Definition | Required Action |
|----------|-----------|----------------|
| **Critical** | Violates safety, security, or research integrity | Immediate stop-work. Revert changes. Report to human lead. Do not resume until explicitly cleared. |
| **High** | Compromises code quality, test validity, or progress tracking | Stop current task. Fix violation. Report to human lead. May resume after fix is verified. |
| **Medium** | Violates discipline or process rules | Complete current atomic task. Fix violation before next task. Report in next status update. |
| **Low** | Style, naming, or minor convention deviation | Fix in current or next commit. No stop-work required. |

### 7.2 Self-Correction Protocol

When an AI agent detects that it has violated a rule:

1. **Immediately acknowledge** the violation in the conversation.
2. **Identify the rule** violated (by ID, e.g., RULE-SEC-03).
3. **Assess severity** using the table above.
4. **Take corrective action** appropriate to the severity.
5. **Report** what happened, what was affected, and what was done to correct it.

> [!TIP]
> It is always better to catch and report your own violation than to have it discovered in review. Self-reporting is expected and valued, not penalized.

---

## Appendix A: Quick-Reference Checklist

Use this checklist before submitting any change:

```
Before every commit / code suggestion:
[ ] No fabricated results — all claimed outcomes are based on actual observation
[ ] No hardcoded safety decisions — all verdicts flow through the Decision Engine
[ ] No hidden incompleteness — stubs raise NotImplementedError with phase reference
[ ] No security boundary bypasses — auth, RBAC, tenant isolation intact
[ ] No Oracle data leakage — no import path from online planes to research Oracle
[ ] No untrusted code on host — all execution in sandboxes (or mocked during research)
[ ] No unrelated file modifications — all changes scoped to current task
[ ] No unnecessary dependencies — justified, maintained, licensed, pinned
[ ] No exposed secrets — no credentials in code, logs, or docs
[ ] No unauthorized publishing — no push/deploy without human approval
[ ] Module boundaries respected — no cross-plane imports except through interfaces
[ ] Types and validation — public APIs fully typed, Pydantic for external data
[ ] Tests written — meaningful assertions for all implemented behavior
[ ] Actual outputs reported — real command output, not paraphrased success
[ ] ADR maintained — significant decisions recorded
[ ] Progress updated — phase status current
[ ] Phase boundary respected — stopped if phase deliverables complete
```

---

## Appendix B: Rule Applicability Matrix

| Rule ID | Code Changes | Documentation | Tests | CI/CD Config | Architecture Decisions |
|---------|:---:|:---:|:---:|:---:|:---:|
| RULE-INT-01 (No fabrication) | ✅ | ✅ | ✅ | ✅ | ✅ |
| RULE-INT-02 (No hidden incomplete) | ✅ | ✅ | ❌ | ❌ | ✅ |
| RULE-INT-03 (Actual outputs) | ❌ | ✅ | ✅ | ✅ | ❌ |
| RULE-SEC-01 (No hardcoded safety) | ✅ | ❌ | ✅ | ❌ | ✅ |
| RULE-SEC-02 (No security bypass) | ✅ | ❌ | ✅ | ✅ | ✅ |
| RULE-SEC-03 (Oracle isolation) | ✅ | ❌ | ✅ | ✅ | ✅ |
| RULE-SEC-04 (No host execution) | ✅ | ❌ | ✅ | ✅ | ✅ |
| RULE-SEC-05 (No secrets) | ✅ | ✅ | ✅ | ✅ | ❌ |
| RULE-SEC-06 (No unauthorized push) | ❌ | ❌ | ❌ | ✅ | ❌ |
| RULE-DIS-01 (Scoped changes) | ✅ | ✅ | ✅ | ✅ | ❌ |
| RULE-DIS-02 (No unnecessary deps) | ✅ | ❌ | ❌ | ✅ | ✅ |
| RULE-DIS-03 (Module boundaries) | ✅ | ❌ | ✅ | ❌ | ✅ |
| RULE-POS-01 (Typed interfaces) | ✅ | ❌ | ✅ | ❌ | ✅ |
| RULE-POS-02 (Automated tests) | ✅ | ❌ | ✅ | ❌ | ❌ |
| RULE-POS-03 (ADRs) | ❌ | ✅ | ❌ | ❌ | ✅ |
| RULE-POS-04 (Progress tracking) | ❌ | ✅ | ❌ | ❌ | ❌ |
| RULE-POS-05 (Phase gates) | ✅ | ✅ | ✅ | ✅ | ✅ |

---

> **This document is a living artifact.** It will be updated as the project evolves, but rules may only be **added or strengthened** — never weakened or removed — without an explicit ADR justifying the change and human approval.
