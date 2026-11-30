# SAFE-TWIN Low-Level Design (LLD)

> **Status**: Architecture Blueprint — Pre-Implementation  
> **Last Updated**: 2026-11-30  
> **Related Documents**: [HIGH_LEVEL_DESIGN.md](./HIGH_LEVEL_DESIGN.md), [DATA_CONTRACTS.md](./DATA_CONTRACTS.md), [TESTING_STRATEGY.md](./TESTING_STRATEGY.md)

---

## 1. Python Package Structure (`src/safe_twin/`)

All source code resides under `src/safe_twin/` using `src`-layout packaging, strict `__all__` exports, and `mypy --strict` typing.

```text
src/safe_twin/
├── __init__.py
├── config/                    # Pydantic Settings, feature flags, environment loading
├── core/                      # Dependency-free domain contracts & pure interfaces (NO FastAPI/PG/Redis/Docker/K8s/LLM/Network)
│   ├── actions/               # CanonicalAction, ActionType, normalization interfaces
│   ├── twins/                 # TwinState, TwinSnapshot, EnvironmentEntity
│   ├── graphs/                # DependencyGraph wrapper (NetworkX), blast-radius primitives
│   ├── simulation/            # ISimulationEngine, FidelityLevel (F0/F1/F2), SimulationResult
│   ├── uncertainty/           # IUncertaintyEstimator (pluggable; ensemble candidate), UncertaintyEstimate
│   ├── decisions/             # IDecisionEngine, SafetyDecision, DecisionVerdict, FailureReason
│   └── errors.py              # Typed exception hierarchy & fail-closed failure taxonomy
├── control/                   # Control Plane
│   ├── api/                   # FastAPI routers, middleware, dependency injection
│   ├── auth/                  # IAM, RBAC, JWT/API-key verification
│   ├── policies/              # Policy engine, rule evaluator, policy versioning
│   ├── orchestration/         # EvaluationOrchestrator, JobScheduler, state machine
│   └── tenants/               # Tenant management, quota enforcement
├── evaluation/                # Evaluation Data Plane
│   ├── intake/                # ActionIntakePipeline, validation, sanitization
│   ├── adapters/              # StructuredInfraAdapter (MVP), PythonAdapter (1st code), Bash/SQL (future)
│   ├── analysis/              # StaticCodeAnalyzer, AST & pattern hazard detectors
│   ├── simulation/            # F0StructuralEngine, F1StateAwareEngine, F2ProbabilisticEngine (no Docker/exec)
│   ├── sandbox/               # SandboxEngine (ISandboxExecutor), SandboxEvidenceAggregator (Phase 10+)
│   ├── refinement/            # AdaptiveRefinementController
│   └── counterfactuals/       # CounterfactualGenerator & evaluator
├── execution/                 # Execution Plane (DISABLED during Phases 0–14)
│   ├── firewall/              # ActionFirewall, bound AuthorizationToken & atomic nonce verification
│   ├── gateway/               # ControlledExecutionGateway, scoped credentials
│   └── monitoring/            # PostExecutionVerifier, EmergencyTerminator
├── research/                  # Separately Packaged & Executed Research Plane (Excluded from Prod Artifacts)
│   ├── oracle/                # GroundTruthOracle (FORBIDDEN import from online planes)
│   ├── scenarios/             # SyntheticScenarioGenerator (outputs EffectiveConfig for online)
│   ├── baselines/             # F0Only, F1Only, F2Only, StaticRule baselines
│   ├── benchmarks/            # Frozen benchmark loader & hash verifier
│   ├── evaluator/             # IndependentEvaluator (compares predictions vs Oracle offline)
│   └── experiments/           # ExperimentRunner, statistical & calibration analysis
├── infrastructure/            # Cross-cutting infrastructure adapters
│   ├── database/              # SQLAlchemy/asyncpg repositories, Alembic migrations
│   ├── cache/                 # Redis client, rate limiter
│   ├── queue/                 # In-process asyncio queue (Phase 1), Celery adapter (Phase 14)
│   ├── audit/                 # Hash-chained tamper-evident AuditLogger
│   └── observability/         # structlog, correlation IDs, Prometheus metrics
└── cli/                       # Typer/Click CLI client (decoupled via SDK/API)
```

---

## 2. Module Dependency Rules (Enforced DAG)

Dependency direction is strictly acyclic and verified in CI via `import-linter`:

```mermaid
flowchart TD
    CLI["cli"] --> Control["control"]
    Control --> Core["core"]
    Control --> Infra["infrastructure"]
    Control --> Eval["evaluation"]
    Eval --> Core
    Eval --> Infra
    Exec["execution"] --> Core
    Exec --> Infra
    Research["research"] --> Core
    Research --> Infra
    Research -.->|"Public API / Intake only"| Eval

    Control -. "❌ FORBIDDEN" .-> Oracle["research.oracle"]
    Eval -. "❌ FORBIDDEN" .-> Oracle
    Exec -. "❌ FORBIDDEN" .-> Oracle
```

---

## 3. Core Interfaces (Abstract Base Classes / Protocols)

All interfaces use Python `typing.Protocol` or `abc.ABC` with full type annotations and Pydantic v2 models (no `Any` or untyped `dict` in public signatures).

```python
from abc import ABC, abstractmethod
from uuid import UUID


class IActionNormalizer(ABC):
    @abstractmethod
    def normalize(self, raw_payload: RawActionInput, tenant_id: UUID) -> CanonicalAction:
        """Transform raw action input into a validated CanonicalAction."""


class ILanguageAdapter(ABC):
    @abstractmethod
    def supports(self, action_type: ActionType, language: str | None) -> bool: ...

    @abstractmethod
    def extract_structure(self, action: CanonicalAction) -> StructuralAnalysis:
        """Parse AST/tokens safely without executing any code."""


class IDigitalTwinProvider(ABC):
    @abstractmethod
    async def get_snapshot(self, environment_id: UUID, tenant_id: UUID) -> TwinSnapshot: ...

    @abstractmethod
    def fork_ephemeral(self, snapshot: TwinSnapshot) -> TwinState:
        """Create an isolated copy-on-write state for simulation."""


class ISimulationEngine(ABC):
    @property
    @abstractmethod
    def fidelity(self) -> FidelityLevel: ...

    @abstractmethod
    async def simulate(
        self,
        action: CanonicalAction,
        twin_state: TwinState,
        graph: DependencyGraph,
        budget: ComputeBudget,
    ) -> SimulationResult: ...


class IUncertaintyEstimator(ABC):
    @abstractmethod
    def estimate(
        self,
        action: CanonicalAction,
        results: list[SimulationResult],
        twin_state: TwinState,
    ) -> UncertaintyEstimate: ...


class IDecisionEngine(ABC):
    @abstractmethod
    def decide(
        self,
        action: CanonicalAction,
        results: list[SimulationResult],
        uncertainty: UncertaintyEstimate,
        policy_verdicts: list[PolicyEvaluationResult],
    ) -> SafetyDecision: ...


class ISandboxEngine(ABC):
    """Separate from ISimulationEngine (Phase 10+): isolated execution & runtime evidence."""

    @abstractmethod
    async def execute_isolated(
        self,
        action: CanonicalAction,
        twin_fixture: SandboxFixture,
        limits: ResourceLimits,
    ) -> SandboxEvidence: ...


class ISandboxEvidenceAggregator(ABC):
    """Aggregates optional SandboxEvidence into decision evidence without equating it to ground truth."""

    @abstractmethod
    def aggregate(
        self,
        sim_results: list[SimulationResult],
        sandbox_evidence: SandboxEvidence | None,
    ) -> EvidenceBundle: ...


class IOracleProvider(ABC):
    """RESEARCH PLANE ONLY — Never importable by online planes."""

    @abstractmethod
    def evaluate_ground_truth(self, scenario: SyntheticScenario) -> GroundTruthLabel: ...
```

---

## 4. Key State Machines

### 4.1 EvaluationJob Lifecycle FSM

```mermaid
stateDiagram-v2
    [*] --> PENDING: Action Submitted
    PENDING --> NORMALIZING: Worker Picked Up
    NORMALIZING --> FAILED: Invalid / Malformed Input
    NORMALIZING --> SIMULATING: CanonicalAction Valid
    SIMULATING --> REFINING: SimulationStep Complete
    REFINING --> SIMULATING: Escalate (F0->F1 or F1->F2)
    REFINING --> DECIDING: Confidence or Budget Reached
    DECIDING --> AWAITING_REVIEW: Verdict == REVIEW
    DECIDING --> COMPLETED: Verdict == AUTHORIZE or BLOCK
    AWAITING_REVIEW --> COMPLETED: Human Approve / Reject / Timeout->BLOCK
    SIMULATING --> FAILED: Unrecoverable Error / Timeout
    PENDING --> CANCELLED: Client Cancelled
```

### 4.2 Adaptive Refinement FSM

```mermaid
stateDiagram-v2
    [*] --> Run_F0
    Run_F0 --> Evaluate_Uncertainty_F0
    Evaluate_Uncertainty_F0 --> Emit_Evidence: Low Risk & High Confidence OR Policy Hard-Block
    Evaluate_Uncertainty_F0 --> Run_F1: Ambiguous / Elevated Risk & Budget Allows
    Run_F1 --> Evaluate_Uncertainty_F1
    Evaluate_Uncertainty_F1 --> Emit_Evidence: Confidence Met OR Budget Exhausted
    Evaluate_Uncertainty_F1 --> Run_F2: High Uncertainty & High Blast Radius & F2 Allowed
    Run_F2 --> Emit_Evidence: Sandbox Observation Complete / Timeout
```

---

## 5. Error Handling & Concurrency Model

### 5.1 Typed Exception Hierarchy & Failure Semantics
All failures are explicitly categorized and **fail closed** (`BLOCK` or `REVIEW`—never `AUTHORIZE`; `REVIEW` never permits automatic execution):

| Failure Class | Exception / Reason Code | Default Verdict |
|---------------|-------------------------|-----------------|
| Policy violation | `PolicyViolationError` | `BLOCK` |
| Unsupported action | `UnsupportedActionError` | `BLOCK` or `REVIEW` (policy-configured; never `AUTHORIZE`) |
| Insufficient evidence | `InsufficientEvidenceError` | `REVIEW` |
| Uncertainty threshold exceeded | `UncertaintyExceededError` | `REVIEW` |
| Compute budget exhausted | `ComputeBudgetExhaustedError` | `REVIEW` (or `BLOCK` if high risk) |
| Simulation failure | `SimulationFailureError` | `BLOCK` or `REVIEW` (fail-closed) |
| Sandbox failure | `SandboxFailureError` | `REVIEW` or `BLOCK` (fail-closed) |
| Infrastructure unavailable | `InfrastructureUnavailableError` | `BLOCK` (Action Firewall / Auth unavailable fails closed) |
| Stale environment snapshot | `StaleSnapshotError` | `BLOCK` (requires fresh snapshot & re-evaluation) |
| Oracle isolation breach | `OracleIsolationViolationError` | Critical startup/CI halt |

> [!CAUTION]
> **Fail-Closed Principle**: Any unhandled exception, sandbox crash, or timeout in the Evaluation Data Plane MUST fail closed (`BLOCK` or `REVIEW` per policy), never `AUTHORIZE`.

### 5.2 Concurrency & Configuration
- **API & Orchestration**: `asyncio` event loop in FastAPI; non-blocking DB (`asyncpg`) and Redis (`redis.asyncio`) I/O.
- **CPU-Bound / Sandbox**: Bounded `ProcessPoolExecutor` or isolated subprocess/container runner with strict `asyncio.wait_for` wall-clock timeouts.
- **Configuration**: `pydantic-settings` (`BaseSettings`) loading typed `AppConfig`, `SecurityConfig`, `SimulationConfig`, `SandboxConfig`, and `ResearchConfig` from environment variables with `.env` support for local development only.
