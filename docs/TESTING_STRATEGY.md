# SAFE-TWIN Testing Strategy

> **Status**: Architecture Blueprint — Pre-Implementation  
> **Last Updated**: 2026-11-30  
> **Related Documents**: [AGENTS.md](../AGENTS.md), [RESEARCH_SPECIFICATION.md](./RESEARCH_SPECIFICATION.md), [IMPLEMENTATION_ROADMAP.md](./IMPLEMENTATION_ROADMAP.md)

---

## 1. Testing Philosophy & Standards

- **Zero Fabricated Results (`RULE-INT-01`)**: Every reported test result must come directly from observed tool execution.
- **Frameworks**: `pytest` (unit/integration/system), `hypothesis` (property-based testing: `max_examples=200` CI / `1000` local), `coverage.py` (>= 80% minimum, 100% target on safety-critical decision/firewall paths), `import-linter` (module/Oracle boundary enforcement).
- **No Network or Host Execution**: Core unit and research simulation tests must run completely offline without FastAPI, PostgreSQL, Redis, Docker, Kubernetes, cloud credentials, external LLM APIs, or host execution of untrusted code.

---

## 2. Test Pyramid & Categories

| Category | Directory | Scope & Tools | Runs In |
|----------|-----------|---------------|---------|
| **Unit Tests** | `tests/unit/` | Pure logic, Pydantic validation, F0/F1/Decision FSMs, Hypothesis fuzzing | Every PR (fast) |
| **Boundary & Isolation Tests** | `tests/security/` | Static (`import-linter`), dynamic (runtime `EffectiveConfig`/payload guards), schema-level (`research.*` DB grants), and deployment-level (prod artifact exclusion) Oracle isolation tests; RBAC default-deny; fail-closed error paths | Every PR (CI-blocking) |
| **Integration Tests** | `tests/integration/` | PostgreSQL RLS, Alembic migrations, Redis nonces/rate-limits, FastAPI `TestClient` | Merge / Docker Compose |
| **Research Validation Tests** | `tests/research/` | Seed determinism (identical seed -> identical output), benchmark hash integrity | Phases 3, 7, 8, 9 |
| **Sandbox Security Tests** | `tests/security/sandbox/` | Escape attempts, fork-bomb PID limits, network egress block, timeout `SIGKILL` | Phase 10+ |
| **Performance Tests** | `tests/performance/` | Latency distributions (F0/F1/F2), throughput, memory leak checks | Phase 14+ |

---

## 3. Repository Test Structure

```text
tests/
├── conftest.py                # Shared deterministic fixtures & test-only builders
├── unit/
│   ├── core/
│   ├── control/
│   ├── evaluation/
│   └── research/
├── integration/
├── security/
├── research/
└── performance/
```

---

## 4. Key Testing Rules

1. **Test Fixtures Stay in `tests/`**: Hardcoded test doubles returning fixed `AUTHORIZE`/`BLOCK` verdicts must never be importable from `src/safe_twin/` (`RULE-SEC-01`).
2. **Meaningful Assertions**: Tests must assert on specific domain outcomes, uncertainty bounds, and policy violations—never merely `assert result is not None`.
3. **Isolation & Determinism**: Tests must pass in any order (`pytest-randomly` recommended) with explicit seeds.
4. **Known Limitations**: Automated tests cannot prove absolute safety against zero-day kernel exploits or unmodeled real-world environment drift; independent security audits are required in Phase 16.
