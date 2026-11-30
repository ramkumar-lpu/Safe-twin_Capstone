"""Unit, cross-contract consistency, and negative security tests for Phase 2 contracts."""

import pytest
from pydantic import ValidationError

from safe_twin.contracts import (
    BehaviorCategory,
    CanonicalAction,
    ComputeBudget,
    ConsequenceSummary,
    DecisionRequest,
    DecisionVerdict,
    DeleteServiceParams,
    EngineScenario,
    EngineTrace,
    EvaluationContext,
    FailureDetail,
    FailureReason,
    FidelityLevel,
    InfraActionType,
    ObservableEnvironmentState,
    ObservableResource,
    PublicDependencyEdge,
    PublicResourceFeature,
    PublicResourceFeatureKey,
    PublicSimulationInput,
    PublicSimulationInputKey,
    ResourceCriticality,
    ResourceState,
    RestartServiceParams,
    SafetyDecision,
    SandboxEvidence,
    SandboxExecutionStatus,
    SandboxResourceUsage,
    ScaleServiceParams,
    SimulationCost,
    SimulationResult,
    SimulationStatus,
    StartServiceParams,
    StopServiceParams,
    UncertaintyEstimate,
    UncertaintyScale,
    UncertaintyStatus,
    UpdateConfigurationParams,
    compute_action_digest,
)
from safe_twin.core.configuration.validation import validate_effective_config


def _sample_action(
    action_type: InfraActionType = InfraActionType.SCALE_SERVICE,
    environment_id: str = "env-synth-1",
    target_resource_id: str = "svc-auth",
) -> CanonicalAction:
    params_map = {
        InfraActionType.START_SERVICE: StartServiceParams(graceful_timeout_s=15.0),
        InfraActionType.STOP_SERVICE: StopServiceParams(force=False, drain_timeout_s=10.0),
        InfraActionType.RESTART_SERVICE: RestartServiceParams(rolling=True),
        InfraActionType.SCALE_SERVICE: ScaleServiceParams(target_replicas=3),
        InfraActionType.UPDATE_CONFIGURATION: UpdateConfigurationParams(
            config_key="max_conn", config_value=100
        ),
        InfraActionType.DELETE_SERVICE: DeleteServiceParams(confirm_cascade=False),
    }
    params = params_map[action_type]
    digest = compute_action_digest(
        action_type=action_type,
        target_resource_id=target_resource_id,
        environment_id=environment_id,
        parameters=params,
    )
    return CanonicalAction(
        action_type=action_type,
        target_resource_id=target_resource_id,
        environment_id=environment_id,
        parameters=params,
        action_digest=digest,
    )


def _sample_environment() -> ObservableEnvironmentState:
    return ObservableEnvironmentState(
        environment_id="env-synth-1",
        snapshot_version=1,
        resources=(
            ObservableResource(
                resource_id="svc-auth",
                resource_type="service",
                state=ResourceState.RUNNING,
                criticality=ResourceCriticality.HIGH,
                capacity=100.0,
                current_load=45.0,
                redundancy_count=2,
                features=(
                    PublicResourceFeature(key=PublicResourceFeatureKey.REGION, value="us-east-1"),
                    PublicResourceFeature(key=PublicResourceFeatureKey.TIER, value="core"),
                ),
            ),
            ObservableResource(
                resource_id="svc-api",
                resource_type="service",
                state=ResourceState.RUNNING,
                criticality=ResourceCriticality.MEDIUM,
                capacity=200.0,
                current_load=60.0,
                redundancy_count=2,
            ),
        ),
        dependencies=(
            PublicDependencyEdge(
                source_id="svc-api", target_id="svc-auth", relation_type="DEPENDS_ON"
            ),
        ),
    )


@pytest.mark.unit
@pytest.mark.parametrize("action_type", list(InfraActionType))
def test_canonical_action_supports_all_six_infra_types(action_type: InfraActionType) -> None:
    """All six provisional synthetic infrastructure actions validate with deterministic digest."""
    action = _sample_action(action_type)
    assert action.action_type == action_type
    assert len(action.action_digest) == 64


@pytest.mark.unit
def test_canonical_action_rejects_unsupported_and_tampered_digest() -> None:
    """Unsupported action types, mismatched params, and tampered digests are rejected."""
    with pytest.raises(ValidationError):
        CanonicalAction.model_validate(
            {
                "action_type": "EXECUTE_SHELL",
                "target_resource_id": "svc-auth",
                "environment_id": "env-synth-1",
                "parameters": {"action_type": "EXECUTE_SHELL"},
                "action_digest": "a" * 64,
            }
        )

    valid = _sample_action(InfraActionType.SCALE_SERVICE)
    with pytest.raises(ValidationError):
        CanonicalAction(
            action_type=InfraActionType.SCALE_SERVICE,
            target_resource_id="svc-auth",
            environment_id="env-synth-1",
            parameters=ScaleServiceParams(target_replicas=3),
            action_digest="0" * 64,
        )
    with pytest.raises(ValidationError):
        CanonicalAction(
            action_type=InfraActionType.START_SERVICE,
            target_resource_id="svc-auth",
            environment_id="env-synth-1",
            parameters=valid.parameters,
            action_digest=valid.action_digest,
        )


@pytest.mark.unit
def test_public_feature_vocabulary_rejects_unknown_keys_and_invalid_values() -> None:
    """F01: Generic/unknown feature keys and invalid feature values are rejected."""
    with pytest.raises(ValidationError):
        PublicResourceFeature.model_validate({"key": "custom_unapproved_feature", "value": "x"})
    with pytest.raises(ValidationError):
        PublicResourceFeature(key=PublicResourceFeatureKey.TIER, value="secret_cohort")
    with pytest.raises(ValidationError):
        PublicSimulationInput.model_validate({"key": "rho", "value": 0.5})
    with pytest.raises(ValidationError):
        PublicSimulationInput(key=PublicSimulationInputKey.SIMULATION_HORIZON_STEPS, value=9999)
    with pytest.raises(ValidationError, match="must be an int"):
        PublicSimulationInput(key=PublicSimulationInputKey.SIMULATION_HORIZON_STEPS, value=True)
    with pytest.raises(ValidationError, match="traffic_profile must be one of"):
        PublicSimulationInput(key=PublicSimulationInputKey.TRAFFIC_PROFILE, value="extreme")
    with pytest.raises(ValidationError, match="enable_cascading_check must be a bool"):
        PublicSimulationInput(key=PublicSimulationInputKey.ENABLE_CASCADING_CHECK, value="yes")

    valid_inp = PublicSimulationInput(
        key=PublicSimulationInputKey.ENABLE_CASCADING_CHECK, value=True
    )
    assert valid_inp.value is True

    env = _sample_environment()
    with pytest.raises(ValidationError, match="duplicate keys"):
        EngineScenario(
            scenario_id="a" * 64,
            observable_environment=env,
            proposed_action=_sample_action(),
            public_simulation_inputs=(valid_inp, valid_inp),
        )


@pytest.mark.unit
def test_cross_contract_environment_scenario_and_request_bindings() -> None:
    """F07: Unique resources, valid edge refs, action-env binding, and request budget enforced."""
    env = _sample_environment()
    with pytest.raises(ValidationError, match="unique resource_id"):
        ObservableEnvironmentState(
            environment_id="env-synth-1",
            snapshot_version=1,
            resources=(env.resources[0], env.resources[0]),
        )
    with pytest.raises(ValidationError, match="not in resources"):
        ObservableEnvironmentState(
            environment_id="env-synth-1",
            snapshot_version=1,
            resources=(env.resources[0],),
            dependencies=(
                PublicDependencyEdge(
                    source_id="missing-node", target_id="svc-auth", relation_type="DEPENDS_ON"
                ),
            ),
        )

    with pytest.raises(ValidationError, match="environment_id does not match"):
        EngineScenario(
            scenario_id="a" * 64,
            observable_environment=env,
            proposed_action=_sample_action(environment_id="other-env"),
        )
    with pytest.raises(ValidationError, match="does not exist in observable_environment"):
        EngineScenario(
            scenario_id="a" * 64,
            observable_environment=env,
            proposed_action=_sample_action(target_resource_id="nonexistent-svc"),
        )


@pytest.mark.unit
def test_deep_immutability_and_revalidation() -> None:
    """F05: Frozen models, nested tuple collections, and revalidate_instances are enforced."""
    env = _sample_environment()
    with pytest.raises(ValidationError):
        env.snapshot_version = 2  # type: ignore[misc]
    with pytest.raises(AttributeError):
        env.resources.append(env.resources[0])  # type: ignore[attr-defined]
    with pytest.raises(TypeError):
        env.resources[0].features[0] = PublicResourceFeature(  # type: ignore[index]
            key=PublicResourceFeatureKey.TIER, value="edge"
        )

    # Unvalidated model_construct object must be caught by revalidate_instances='always'
    bad_res = ObservableResource.model_construct(
        resource_id="bad id with spaces!",
        resource_type="service",
        state=ResourceState.RUNNING,
        criticality=ResourceCriticality.LOW,
        capacity=-5.0,
        current_load=0.0,
        redundancy_count=1,
        features=(),
    )
    with pytest.raises(ValidationError):
        ObservableEnvironmentState(
            environment_id="env-synth-1",
            snapshot_version=1,
            resources=(bad_res,),
        )


@pytest.mark.unit
@pytest.mark.parametrize("bad_budget", [0.0, -5.0, float("nan"), float("inf"), True, "10"])
def test_compute_budget_rejects_invalid_values(bad_budget: object) -> None:
    """Zero, negative, non-finite, boolean, and string compute budgets are rejected."""
    with pytest.raises(ValidationError):
        ComputeBudget.model_validate({"amount": bad_budget})


@pytest.mark.unit
def test_decision_request_validates_and_enforces_config_bindings() -> None:
    """DecisionRequest validates and enforces config budget & supported action categories."""
    cfg = validate_effective_config(
        {
            "schema_version": "1.0.0",
            "config_version": "0.2.2",
            "environment_model": {
                "model_type": "synthetic_structured",
                "is_synthetic": True,
                "declared_support_enforced": True,
            },
            "supported_action_categories": ["SCALE_SERVICE"],
            "fidelity_settings": {
                "enabled_tiers": ["F0", "F1", "F2"],
                "f0_mode": "structural",
                "f1_mode": "state_aware",
                "f2_mode": "probabilistic",
            },
            "computational_budgets": {
                "max_f0_ms": 500.0,
                "max_f1_ms": 5000.0,
                "max_f2_ms": 30000.0,
                "max_total_budget_units": 50.0,
            },
            "safety_policy": {
                "policy_bundle_id": "baseline",
                "policy_version": "0.2.2",
                "fail_closed_default": True,
            },
            "uncertainty_settings": {
                "estimator_interface": "IUncertaintyEstimator",
                "candidate_method": "ensemble",
                "calibration_status": "pending_validation",
            },
            "reproducibility": {"random_seed": 42, "deterministic_mode": True},
        }
    )
    scenario = EngineScenario(
        scenario_id="a" * 64,
        observable_environment=_sample_environment(),
        proposed_action=_sample_action(InfraActionType.SCALE_SERVICE),
    )
    req = DecisionRequest(
        request_id="req-001",
        scenario=scenario,
        effective_config=cfg,
        compute_budget=ComputeBudget(amount=10.0),
        context=EvaluationContext(
            tenant_id="tenant-1",
            principal_id="agent-1",
            request_source="research_public_intake",
        ),
    )
    assert req.compute_budget.amount == 10.0

    with pytest.raises(ValidationError, match="exceeds effective_config max_total_budget_units"):
        DecisionRequest(
            request_id="req-002",
            scenario=scenario,
            effective_config=cfg,
            compute_budget=ComputeBudget(amount=99.0),
            context=req.context,
        )

    unsupported_scn = EngineScenario(
        scenario_id="a" * 64,
        observable_environment=_sample_environment(),
        proposed_action=_sample_action(InfraActionType.DELETE_SERVICE),
    )
    with pytest.raises(
        ValidationError, match=r"not in effective_config\.supported_action_categories"
    ):
        DecisionRequest(
            request_id="req-003",
            scenario=unsupported_scn,
            effective_config=cfg,
            compute_budget=ComputeBudget(amount=10.0),
            context=req.context,
        )


@pytest.mark.unit
def test_simulation_uncertainty_decision_and_trace_consistency() -> None:
    """F08: Contradictory simulation, uncertainty, decision, and trace states are rejected."""
    cost = SimulationCost(budget_units_used=1.0, wall_clock_ms=12.0)
    with pytest.raises(ValidationError, match="must not include a failure record"):
        SimulationResult(
            fidelity=FidelityLevel.F0,
            status=SimulationStatus.COMPLETED,
            consequence=ConsequenceSummary(provisional_severity=0.2),
            cost=cost,
            failure=FailureDetail(reason=FailureReason.SIMULATION_FAILURE, message="err"),
            model_version="0.1.0",
            config_version="0.2.2",
        )

    with pytest.raises(ValidationError, match="ESTIMATION_FAILED"):
        UncertaintyEstimate(
            status=UncertaintyStatus.ESTIMATION_FAILED,
            method_name="ensemble",
            scale=UncertaintyScale.NOT_APPLICABLE,
        )

    with pytest.raises(ValidationError, match="never be represented as zero"):
        UncertaintyEstimate(
            status=UncertaintyStatus.UNAVAILABLE,
            method_name="none",
            scale=UncertaintyScale.NOT_APPLICABLE,
            total_uncertainty=0.0,
        )

    with pytest.raises(ValidationError, match="cannot use NOT_APPLICABLE"):
        UncertaintyEstimate(
            status=UncertaintyStatus.AVAILABLE,
            method_name="ensemble",
            scale=UncertaintyScale.NOT_APPLICABLE,
            total_uncertainty=0.5,
        )

    with pytest.raises(ValidationError, match="bounded_0_1"):
        UncertaintyEstimate(
            status=UncertaintyStatus.AVAILABLE,
            method_name="ensemble",
            scale=UncertaintyScale.BOUNDED_0_1,
            total_uncertainty=1.5,
        )

    with pytest.raises(ValidationError, match="unbounded_non_negative"):
        UncertaintyEstimate(
            status=UncertaintyStatus.AVAILABLE,
            method_name="entropy",
            scale=UncertaintyScale.UNBOUNDED_NON_NEGATIVE,
            total_uncertainty=-0.1,
        )

    unbounded = UncertaintyEstimate(
        status=UncertaintyStatus.AVAILABLE,
        method_name="entropy",
        scale=UncertaintyScale.UNBOUNDED_NON_NEGATIVE,
        total_uncertainty=2.5,
    )
    assert unbounded.total_uncertainty == 2.5

    with pytest.raises(ValidationError, match="must include failure"):
        SimulationResult(
            fidelity=FidelityLevel.F0,
            status=SimulationStatus.FAILED,
            cost=cost,
            model_version="0.1.0",
            config_version="0.2.2",
        )

    with pytest.raises(ValidationError, match="must not report a consequence"):
        SimulationResult(
            fidelity=FidelityLevel.F0,
            status=SimulationStatus.FAILED,
            consequence=ConsequenceSummary(provisional_severity=0.2),
            cost=cost,
            failure=FailureDetail(reason=FailureReason.SIMULATION_FAILURE, message="err"),
            model_version="0.1.0",
            config_version="0.2.2",
        )

    with pytest.raises(ValidationError, match="Invalid affected_resource_id"):
        ConsequenceSummary(provisional_severity=0.2, affected_resource_ids=("bad id!",))

    with pytest.raises(ValidationError, match="Invalid evidence_ref"):
        SimulationResult(
            fidelity=FidelityLevel.F0,
            status=SimulationStatus.COMPLETED,
            consequence=ConsequenceSummary(provisional_severity=0.1),
            cost=cost,
            evidence_refs=("bad ref!",),
            model_version="0.1.0",
            config_version="0.2.2",
        )

    with pytest.raises(ValidationError, match="Invalid evidence_ref"):
        SafetyDecision(
            decision_id="dec-bad-ref",
            verdict=DecisionVerdict.BLOCK,
            evidence_refs=("bad ref!",),
            config_version="0.2.2",
        )

    with pytest.raises(ValidationError, match="at least one validated evidence"):
        SafetyDecision(
            decision_id="dec-no-ev",
            verdict=DecisionVerdict.AUTHORIZE,
            config_version="0.2.2",
        )

    with pytest.raises(ValidationError):
        SafetyDecision(
            decision_id="dec-review-auto",
            verdict=DecisionVerdict.REVIEW,
            allows_automatic_execution=True,  # type: ignore[arg-type]
            config_version="0.2.2",
        )

    auth_dec = SafetyDecision(
        decision_id="dec-auth",
        verdict=DecisionVerdict.AUTHORIZE,
        evidence_refs=("sim-f0-1",),
        config_version="0.2.2",
    )
    with pytest.raises(ValidationError, match="at least one COMPLETED stage"):
        EngineTrace(
            evaluation_id="eval-1",
            scenario_id="a" * 64,
            config_digest="b" * 64,
            action_digest="c" * 64,
            simulation_stages=(),
            total_cost=cost,
            decision=auth_dec,
        )

    stage_wrong_ver = SimulationResult(
        fidelity=FidelityLevel.F0,
        status=SimulationStatus.COMPLETED,
        consequence=ConsequenceSummary(provisional_severity=0.1),
        cost=cost,
        evidence_refs=("sim-f0-1",),
        model_version="0.1.0",
        config_version="0.9.9",
    )
    with pytest.raises(ValidationError, match=r"does not match decision\.config_version"):
        EngineTrace(
            evaluation_id="eval-2",
            scenario_id="a" * 64,
            config_digest="b" * 64,
            action_digest="c" * 64,
            simulation_stages=(stage_wrong_ver,),
            total_cost=cost,
            decision=auth_dec,
        )

    stage_ok = SimulationResult(
        fidelity=FidelityLevel.F0,
        status=SimulationStatus.COMPLETED,
        consequence=ConsequenceSummary(provisional_severity=0.1),
        cost=cost,
        evidence_refs=("sim-f0-1",),
        model_version="0.1.0",
        config_version="0.2.2",
    )
    with pytest.raises(ValidationError, match="must not carry trace failures"):
        EngineTrace(
            evaluation_id="eval-3",
            scenario_id="a" * 64,
            config_digest="b" * 64,
            action_digest="c" * 64,
            simulation_stages=(stage_ok,),
            total_cost=cost,
            decision=auth_dec,
            failures=(FailureDetail(reason=FailureReason.SIMULATION_FAILURE, message="err"),),
        )

    with pytest.raises(ValidationError, match="Invalid evidence_ref"):
        EngineTrace(
            evaluation_id="eval-4",
            scenario_id="a" * 64,
            config_digest="b" * 64,
            action_digest="c" * 64,
            simulation_stages=(stage_ok,),
            total_cost=cost,
            decision=auth_dec,
            evidence_refs=("bad ref!",),
        )

    with pytest.raises(ValidationError, match="duplicate keys"):
        ObservableResource(
            resource_id="svc-dup",
            resource_type="service",
            state=ResourceState.RUNNING,
            criticality=ResourceCriticality.LOW,
            capacity=10.0,
            current_load=1.0,
            redundancy_count=1,
            features=(
                PublicResourceFeature(key=PublicResourceFeatureKey.TIER, value="core"),
                PublicResourceFeature(key=PublicResourceFeatureKey.TIER, value="edge"),
            ),
        )

    with pytest.raises(ValidationError, match="Invalid region"):
        PublicResourceFeature(key=PublicResourceFeatureKey.REGION, value="BAD_REGION!")

    with pytest.raises(ValidationError, match="Invalid service_role"):
        PublicResourceFeature(key=PublicResourceFeatureKey.SERVICE_ROLE, value="admin_root")


@pytest.mark.unit
def test_sandbox_evidence_is_never_ground_truth() -> None:
    """SandboxEvidence enforces is_ground_truth=False."""
    ev = SandboxEvidence(
        evidence_id="sb-1",
        status=SandboxExecutionStatus.NOT_RUN,
        observed_behaviors=(BehaviorCategory.NONE_OBSERVED,),
        resource_usage=SandboxResourceUsage(cpu_ms=0.0, peak_memory_mb=0.0, wall_clock_ms=0.0),
        isolation_mode="none",
    )
    assert ev.is_ground_truth is False
