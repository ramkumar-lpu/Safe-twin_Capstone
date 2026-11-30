"""Hypothesis property-based tests for Phase 2 schemas and invariants."""

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from pydantic import ValidationError

from safe_twin.contracts import (
    ComputeBudget,
    EngineScenario,
    InfraActionType,
    ObservableEnvironmentState,
    ObservableResource,
    ResourceCriticality,
    ResourceState,
    ScaleServiceParams,
    compute_action_digest,
)
from safe_twin.contracts.actions import CanonicalAction


@pytest.mark.property
@given(
    scenario_id=st.text(alphabet="0123456789abcdef", min_size=64, max_size=64),
    replicas=st.integers(min_value=0, max_value=1000),
)
@settings(max_examples=50)
def test_scenario_round_trip_and_digest_determinism(scenario_id: str, replicas: int) -> None:
    """Valid 64-hex scenarios round-trip identically and action digests are deterministic."""
    params = ScaleServiceParams(target_replicas=replicas)
    d1 = compute_action_digest(
        action_type=InfraActionType.SCALE_SERVICE,
        target_resource_id="svc-a",
        environment_id="env-1",
        parameters=params,
    )
    d2 = compute_action_digest(
        action_type=InfraActionType.SCALE_SERVICE,
        target_resource_id="svc-a",
        environment_id="env-1",
        parameters=params,
    )
    assert d1 == d2

    scn = EngineScenario(
        scenario_id=scenario_id,
        observable_environment=ObservableEnvironmentState(
            environment_id="env-1",
            snapshot_version=1,
            resources=(
                ObservableResource(
                    resource_id="svc-a",
                    resource_type="service",
                    state=ResourceState.RUNNING,
                    criticality=ResourceCriticality.LOW,
                    capacity=50.0,
                    current_load=10.0,
                    redundancy_count=1,
                ),
            ),
        ),
        proposed_action=CanonicalAction(
            action_type=InfraActionType.SCALE_SERVICE,
            target_resource_id="svc-a",
            environment_id="env-1",
            parameters=params,
            action_digest=d1,
        ),
    )
    reloaded = EngineScenario.model_validate(scn.model_dump(mode="python"))
    assert reloaded == scn


@pytest.mark.property
@given(
    bad_id=st.text(min_size=0, max_size=80).filter(
        lambda s: len(s) != 64 or not all(c in "0123456789abcdef" for c in s)
    )
)
@settings(max_examples=50)
def test_invalid_scenario_identifiers_rejected(bad_id: str) -> None:
    """Any scenario_id not matching 64 lowercase hex characters is rejected."""
    params = ScaleServiceParams(target_replicas=1)
    digest = compute_action_digest(
        action_type=InfraActionType.SCALE_SERVICE,
        target_resource_id="svc-a",
        environment_id="env-1",
        parameters=params,
    )
    with pytest.raises(ValidationError):
        EngineScenario(
            scenario_id=bad_id,
            observable_environment=ObservableEnvironmentState(
                environment_id="env-1",
                snapshot_version=1,
                resources=(),
            ),
            proposed_action=CanonicalAction(
                action_type=InfraActionType.SCALE_SERVICE,
                target_resource_id="svc-a",
                environment_id="env-1",
                parameters=params,
                action_digest=digest,
            ),
        )


@pytest.mark.property
@given(
    amount=st.one_of(
        st.floats(min_value=-1000.0, max_value=0.0, allow_nan=False, allow_infinity=False),
        st.just(float("nan")),
        st.just(float("inf")),
        st.just(float("-inf")),
    )
)
@settings(max_examples=50)
def test_non_positive_compute_budgets_rejected(amount: float) -> None:
    """Zero, negative, NaN, and +/-Inf compute budgets are always rejected."""
    with pytest.raises(ValidationError):
        ComputeBudget(amount=amount)
