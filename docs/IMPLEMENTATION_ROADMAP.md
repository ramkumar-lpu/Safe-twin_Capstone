# SAFE-TWIN Implementation Roadmap (Phases 0–16)

> **Status**: Architecture Blueprint — Pre-Implementation  
> **Last Updated**: 2026-11-30  
> **Governance**: Every phase ends at a mandatory completion gate (`RULE-POS-05`). No Phase N+1 work begins until Phase N is explicitly approved.  
> **Related Documents**: [PROGRESS.md](./PROGRESS.md), [TESTING_STRATEGY.md](./TESTING_STRATEGY.md), [AGENTS.md](../AGENTS.md)

---

## 1. Phase Dependency Graph

```mermaid
flowchart LR
    P0["P0: Foundation"] --> P1["P1: Config & Data Contracts"]
    P1 --> P2["P2: Schemas & Trust Boundaries"]
    P2 --> P3["P3: Synthetic Envs & Oracle"]
    P2 --> P4["P4: Digital Twin & Graph"]
    P2 --> P10["P10: Static Analysis & Sandbox"]
    P3 --> P5["P5: Multi-Fidelity Sim & Uncertainty"]
    P4 --> P5
    P5 --> P6["P6: Adaptive Refinement & Decision"]
    P6 --> P7["P7: Research Diagnostics"]
    P7 --> P8["P8: Power Analysis & Benchmark Freeze"]
    P8 --> P9["P9: Controlled Research Experiments"]
    P10 --> P11["P11: Action Firewall & Policy"]
    P6 --> P11
    P6 --> P12["P12: Backend APIs & Dashboard"]
    P11 --> P12
    P12 --> P13["P13: Multi-Tenancy, SDK & Agents"]
    P13 --> P14["P14: Distributed Infrastructure"]
    P14 --> P15["P15: Live Twin & Runtime Monitoring"]
    P15 --> P16["P16: Security Audits & Conditional Prod"]
```

---

## 2. Phase Specifications & Acceptance Criteria

| Phase | Name | Dependencies | Key Deliverables | Measurable Acceptance Criteria & Gate | Complexity |
|-------|------|--------------|------------------|---------------------------------------|------------|
| **Phase 0** | Enterprise Architecture & Engineering Foundation | Architecture Blueprint Approved | `pyproject.toml` (Python 3.11+, `uv.lock`, no unnecessary infra deps), `src/safe_twin/` & `research/src/safe_twin_research/` src-layout skeletons, `.gitignore`, `.pre-commit-config.yaml`, Ruff, Mypy `--strict`, Pytest, `import-linter`, GitHub Actions CI, local-only git init | Python 3.11 compatibility verified; `ruff`, `mypy --strict`, `lint-imports`, `pytest`, and production wheel/sdist isolation checks pass; zero unnecessary infra dependencies. | Small |
| **Phase 1** | Configuration & Canonical Data Contracts | Phase 0 | `pydantic-settings` config hierarchy, `CanonicalAction`, `SimulationResult`, `SafetyDecision`, `EffectiveConfig`, `ActionIntake` normalizer, structured synthetic infra adapter + Python adapter design | 100% strict Pydantic validation; Hypothesis fuzz tests pass (`200+` examples); zero `Any` in public contracts; core runs without PG/Redis/Docker/network. | Medium |
| **Phase 2** | Core Schemas & Trust Boundaries | Phase 1 | SQLAlchemy models, Alembic migrations, `research.*` schema & credential isolation, RBAC interfaces, hash-chained `AuditLogger` | Migrations upgrade/downgrade cleanly; static, dynamic, schema-level, and deployment-level isolation tests prove online planes cannot access `research.*`. | Medium |
| **Phase 3** | Synthetic Environments & Independent Oracle | Phase 2 | `SyntheticScenarioGenerator` (seeded), separately packaged `GroundTruthOracle`, `EffectiveConfig` sanitizer, `IndependentEvaluator` | Same seed yields bit-identical scenarios; online engine receives no hidden labels/strata/cohort/raw config; prod artifacts exclude Oracle. | Medium |
| **Phase 4** | Digital Twin & Dependency Graph | Phase 2 | `DependencyGraph` (NetworkX), `TwinSnapshot`, copy-on-write `TwinState`, blast-radius reachability | Graph invariants & CoW isolation tests pass; snapshot hashes are deterministic. | Medium |
| **Phase 5** | Multi-Fidelity Simulation & Uncertainty | Phases 3, 4 | Dependency-free F0 (structural), F1 (state-aware), F2 (probabilistic) engines; pluggable `IUncertaintyEstimator` (ensemble candidate) | All 3 fidelity tiers emit valid `SimulationResult` + `UncertaintyEstimate` without Docker/network/exec; fail-closed on errors. | Large |
| **Phase 6** | Adaptive Refinement & Decision Engine | Phase 5 | `AdaptiveRefinementController`, `DecisionEngine`, counterfactual evaluator, `EvaluationOrchestrator` FSM, explicit failure taxonomy | Escalation (`F0->F1->F2`) respects budgets; produces `AUTHORIZE`/`REVIEW`/`BLOCK` with disclaimer; `REVIEW` never auto-executes. | Large |
| **Phase 7** | Research Diagnostics & Reproducibility | Phase 6 | `ExperimentRunner`, `IndependentEvaluator` metrics (FAR/FBR/Review Rate/ECE), config/git/seed manifest logger | Rerunning same experiment config + seed produces identical diagnostic outputs; dev-only tuning enforced. | Medium |
| **Phase 8** | Statistical Power Analysis & Benchmark Freeze | Phase 7 | Power analysis calculations, preregistered acceptance criteria, dev vs. locked test split separation, SHA-256 frozen benchmarks, baselines | Benchmark manifest frozen and hash-verified; all baselines execute end-to-end; explicit amendment approval workflow active. | Medium |
| **Phase 9** | Controlled Research Experiments | Phase 8 | Full benchmark runs, statistical comparisons with confidence intervals, documented experimental failure criteria & limitations | All metrics reported with CIs and limitations; zero fabricated results (`RULE-INT-01`); independent of Docker/SandboxEngine. | Large |
| **Phase 10** | Static Code Analysis & Secure Sandbox | Phase 2 | Python AST analyzer (1st code adapter; Bash/SQL future), `SandboxEngine` abstraction, hardened Docker executor (after WSL2/Docker verification) | Docker runtime, virtualization, resource enforcement, and network isolation verified first; sandbox escape/PID/network/timeout tests pass. | Large |
| **Phase 11** | Action Firewall & Policy Enforcement | Phases 6, 10 | Declarative policy engine, `ActionFirewall`, bound `AuthorizationToken` + atomic Redis nonce replay protection, revocation, fail-closed auth | Violating/modified actions blocked; replayed/expired/revoked tokens rejected; auth unavailability fails closed. | Medium |
| **Phase 12** | Backend APIs & Enterprise Dashboard | Phases 6, 11 | FastAPI `/api/v1` endpoints, OpenAPI spec, React + TypeScript web console, human review UI | API integration tests pass; React console builds cleanly and completes review workflow. | XL |
| **Phase 13** | Multi-Tenancy, SDK & Agent Integrations | Phase 12 | PostgreSQL RLS enforcement, per-tenant quotas/rate limits, `SafeTwinClient` Python SDK, CLI, agent adapters | Cross-tenant isolation tests pass; SDK & CLI integration tests pass. | Large |
| **Phase 14** | Distributed Infrastructure & Scalability | Phase 13 | Celery + RabbitMQ F0/F1/F2 worker pools, DLQs, Prometheus/Grafana/OpenTelemetry observability | Load tests meet or document variance against proposed latency/throughput targets. | XL |
| **Phase 15** | Live Digital Twin & Runtime Monitoring | Phase 14 | Live state ingestion, `EnvironmentStateRevalidator` (TOCTOU guard), Execution Gateway, emergency termination, rollback | Controlled execution enabled only behind explicit feature gate; TOCTOU drift blocks execution. | XL |
| **Phase 16** | Security Audits & Conditional Production | Phase 15 | Third-party pen-test, gVisor/Firecracker validation, supply-chain/SBOM audit, DR drill | Zero critical/high unresolved findings; formal sign-off for conditional production. | XL |
