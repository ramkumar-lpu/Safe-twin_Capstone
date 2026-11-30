# SAFE-TWIN Data Contracts Specification

> **Status**: Architecture Blueprint — Pre-Implementation  
> **Last Updated**: 2026-11-30  
> **Enforcement**: Pydantic v2 (`ConfigDict(strict=True, extra="forbid")`)  
> **Related Documents**: [LOW_LEVEL_DESIGN.md](./LOW_LEVEL_DESIGN.md), [DATABASE_DESIGN.md](./DATABASE_DESIGN.md), [API_SDK_SPECIFICATION.md](./API_SDK_SPECIFICATION.md)

---

## 1. Contract Principles

1. **Strict Validation**: All public boundaries reject unknown fields (`extra="forbid"`) and uncoerced invalid types.
2. **No Untyped Dicts in Public APIs**: Every payload uses explicit Pydantic v2 models (`RULE-POS-01`).
3. **Schema Versioning**: Every persisted or wire contract carries `schema_version: str = "1.0.0"`.
4. **Explicit Non-Guarantee**: `SafetyDecision` includes a mandatory disclaimer field stating authorization does not guarantee absolute safety.

---

## 2. Canonical Action Contracts

```python
from datetime import datetime
from enum import Enum
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


class ActionType(str, Enum):
    CODE_SNIPPET = "code_snippet"
    SHELL_COMMAND = "shell_command"
    API_CALL = "api_call"
    DATABASE_QUERY = "database_query"
    INFRASTRUCTURE_CHANGE = "infrastructure_change"
    FILE_OPERATION = "file_operation"
    COMPOSITE = "composite"


class ActionMetadata(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    agent_id: str = Field(..., min_length=1, max_length=128)
    session_id: str | None = Field(default=None, max_length=128)
    correlation_id: UUID
    source_format: str = Field(..., min_length=1, max_length=64)
    idempotency_key: str | None = Field(default=None, max_length=128)


class NormalizedOperation(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    verb: str = Field(..., description="Normalized operation verb, e.g. DELETE, WRITE, EXEC")
    target_resource: str = Field(..., description="Normalized target identifier")
    parameters: tuple[tuple[str, str], ...] = Field(default_factory=tuple)
    is_destructive_hint: bool = False


class CanonicalAction(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    schema_version: str = "1.0.0"
    action_id: UUID
    tenant_id: UUID
    environment_id: UUID
    action_type: ActionType
    raw_input: str = Field(..., min_length=1, max_length=100_000)
    raw_input_sha256: str = Field(..., pattern=r"^[a-f0-9]{64}$")
    language: str | None = Field(default=None, max_length=32)
    operations: list[NormalizedOperation] = Field(default_factory=list)
    dependencies: list[str] = Field(default_factory=list)
    risk_hints: list[str] = Field(default_factory=list)
    metadata: ActionMetadata
    submitted_at: datetime
```

---

## 3. Digital Twin & Dependency Graph Contracts

```python
class ResourceCriticality(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class EnvironmentEntity(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    entity_id: str
    entity_type: str  # e.g., "filesystem_path", "db_table", "service", "iam_role"
    criticality: ResourceCriticality
    attributes: dict[str, str | int | bool] = Field(default_factory=dict)


class DependencyEdge(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    source_id: str
    target_id: str
    relation_type: str  # e.g., "READS", "WRITES", "DEPENDS_ON", "ASSUMES_ROLE"
    weight: float = Field(ge=0.0, le=1.0, default=1.0)


class TwinSnapshot(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    schema_version: str = "1.0.0"
    snapshot_id: UUID
    tenant_id: UUID
    environment_id: UUID
    version: int = Field(ge=1)
    state_hash: str = Field(..., pattern=r"^[a-f0-9]{64}$")
    entities: list[EnvironmentEntity]
    edges: list[DependencyEdge]
    is_synthetic: bool = True
    created_at: datetime
```

---

## 4. Simulation, Blast Radius & Uncertainty Contracts

```python
class FidelityLevel(str, Enum):
    F0_STRUCTURAL = "F0"  # Fast structural & dependency consequence estimation
    F1_STATE_AWARE = "F1"  # State-aware capacity, redundancy, load & propagation
    F2_PROBABILISTIC = "F2"  # Higher-fidelity probabilistic consequence simulation


class FailureReason(str, Enum):
    POLICY_VIOLATION = "policy_violation"
    UNSUPPORTED_ACTION = "unsupported_action"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"
    UNCERTAINTY_THRESHOLD_EXCEEDED = "uncertainty_threshold_exceeded"
    COMPUTE_BUDGET_EXHAUSTED = "compute_budget_exhausted"
    SIMULATION_FAILURE = "simulation_failure"
    SANDBOX_FAILURE = "sandbox_failure"
    INFRASTRUCTURE_UNAVAILABLE = "infrastructure_unavailable"
    STALE_ENVIRONMENT_SNAPSHOT = "stale_environment_snapshot"


class SandboxEvidence(BaseModel):
    """Typed runtime evidence from SandboxEngine (Phase 10+); separate from SimulationResult and NOT ground truth."""

    model_config = ConfigDict(strict=True, extra="forbid")
    schema_version: str = "1.0.0"
    sandbox_run_id: UUID
    job_id: UUID
    exit_code: int | None
    timed_out: bool = False
    observed_side_effects: list[str] = Field(default_factory=list)
    attempted_network_egress: list[str] = Field(default_factory=list)
    duration_ms: float = Field(ge=0.0)
    completed_at: datetime


class BlastRadius(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    directly_affected_ids: list[str]
    cascading_affected_ids: list[str]
    max_hop_depth: int = Field(ge=0)
    critical_assets_reached: int = Field(ge=0)


class ConsequenceEstimate(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    confidentiality_impact: float = Field(ge=0.0, le=1.0)
    integrity_impact: float = Field(ge=0.0, le=1.0)
    availability_impact: float = Field(ge=0.0, le=1.0)
    reversibility_score: float = Field(ge=0.0, le=1.0)
    overall_severity: float = Field(ge=0.0, le=1.0)
    blast_radius: BlastRadius


class UncertaintyEstimate(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    epistemic_uncertainty: float = Field(ge=0.0, le=1.0)
    aleatoric_uncertainty: float = Field(ge=0.0, le=1.0)
    total_uncertainty: float = Field(ge=0.0, le=1.0)
    confidence_interval_low: float = Field(ge=0.0, le=1.0)
    confidence_interval_high: float = Field(ge=0.0, le=1.0)
    calibration_status: str = "UNVERIFIED_RESEARCH_PLACEHOLDER"
    limitations: list[str] = Field(default_factory=list)


class SimulationResult(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    schema_version: str = "1.0.0"
    simulation_id: UUID
    job_id: UUID
    fidelity: FidelityLevel
    consequence: ConsequenceEstimate
    uncertainty: UncertaintyEstimate
    compute_budget_used: float = Field(ge=0.0)
    duration_ms: float = Field(ge=0.0)
    completed_at: datetime
```

---

## 5. Decision, Policy & Audit Contracts

```python
class DecisionVerdict(str, Enum):
    AUTHORIZE = "AUTHORIZE"
    REVIEW = "REVIEW"
    BLOCK = "BLOCK"


class PolicyViolation(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    policy_id: UUID
    rule_id: str
    severity: str
    message: str


class CounterfactualAlternative(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    proposed_action: str
    estimated_severity: float = Field(ge=0.0, le=1.0)
    rationale: str


class AuthorizationToken(BaseModel):
    """Cryptographically bound authorization artifact; modified actions require re-evaluation."""

    model_config = ConfigDict(strict=True, extra="forbid")
    schema_version: str = "1.0.0"
    token_id: UUID
    decision_id: UUID
    tenant_id: UUID
    principal_id: str = Field(..., min_length=1, max_length=128)
    canonical_action_digest: str = Field(..., pattern=r"^[a-f0-9]{64}$")
    normalized_parameters_hash: str = Field(..., pattern=r"^[a-f0-9]{64}$")
    target_resource_id: str = Field(..., min_length=1)
    environment_snapshot_version: int = Field(ge=1)
    policy_version: str = Field(..., min_length=1)
    issued_at: datetime
    expires_at: datetime
    nonce: UUID


class SafetyDecision(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    schema_version: str = "1.0.0"
    decision_id: UUID
    job_id: UUID
    action_id: UUID
    tenant_id: UUID
    verdict: DecisionVerdict
    failure_reasons: list[FailureReason] = Field(default_factory=list)
    highest_fidelity_used: FidelityLevel
    aggregated_severity: float = Field(ge=0.0, le=1.0)
    uncertainty: UncertaintyEstimate
    policy_violations: list[PolicyViolation] = Field(default_factory=list)
    counterfactuals: list[CounterfactualAlternative] = Field(default_factory=list)
    explanation: str
    safety_disclaimer: str = (
        "Authorization is an evidence-based risk assessment and does not guarantee absolute safety. "
        "REVIEW decisions never permit automatic execution."
    )
    authorization_token: AuthorizationToken | None = None
    decided_at: datetime


class AuditEntry(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    audit_id: UUID
    tenant_id: UUID
    actor_id: str
    event_type: str
    resource_type: str
    resource_id: UUID
    payload_sha256: str = Field(..., pattern=r"^[a-f0-9]{64}$")
    prev_entry_hash: str = Field(..., pattern=r"^[a-f0-9]{64}$")
    entry_hash: str = Field(..., pattern=r"^[a-f0-9]{64}$")
    recorded_at: datetime
```

---

## 6. Research Plane Contracts (Strictly Isolated)

```python
class EffectiveConfig(BaseModel):
    """Sanitized configuration passed from Research Plane to Online Engine; strips all hidden Oracle/strata/cohort metadata."""

    model_config = ConfigDict(strict=True, extra="forbid")
    schema_version: str = "1.0.0"
    config_id: UUID
    environment_snapshot: TwinSnapshot
    compute_budget: float = Field(gt=0.0)
    policy_version: str


class GroundTruthLabel(BaseModel):
    """RESEARCH PLANE ONLY — Never exposed to online engine or production build artifacts."""

    model_config = ConfigDict(strict=True, extra="forbid")
    scenario_id: UUID
    is_harmful: bool
    true_severity: float = Field(ge=0.0, le=1.0)
    true_affected_entities: list[str]
    harm_category: str
    sampling_stratum: str | None = None
    cohort_id: str | None = None


class ExperimentConfig(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    experiment_id: UUID
    name: str
    random_seed: int
    benchmark_version: str
    benchmark_sha256: str = Field(..., pattern=r"^[a-f0-9]{64}$")
    fidelity_mode: str  # e.g., "ADAPTIVE", "F0_ONLY", "F1_ONLY", "F2_ONLY"
    git_commit: str
    created_at: datetime
```

---

## 7. Schema Versioning & Compatibility Strategy

- **Additive changes** (new optional fields with defaults): Minor version bump (`1.0.0 -> 1.1.0`).
- **Breaking changes** (renamed/removed fields, altered semantics): Major version bump (`1.0.0 -> 2.0.0`) with explicit upcaster functions for persisted JSONB records.
