"""Explicit allowlisted projection from OracleScenario to public EngineScenario."""

from __future__ import annotations

from safe_twin.contracts.actions import CanonicalAction, compute_action_digest
from safe_twin.contracts.environment import (
    ObservableEnvironmentState,
    ObservableResource,
    PublicDependencyEdge,
    PublicResourceFeature,
)
from safe_twin.contracts.scenarios import EngineScenario, PublicSimulationInput
from safe_twin_research.contracts.oracle_scenario import OracleScenario

__all__ = ["project_to_engine_scenario"]


def project_to_engine_scenario(oracle_scenario: OracleScenario) -> EngineScenario:
    """Explicitly reconstruct only allowlisted public EngineScenario fields.

    Rebuilds every nested public model from validated primitive fields rather than
    forwarding existing nested objects or performing generic dict key deletion.
    """
    src = oracle_scenario.engine_scenario
    env = src.observable_environment
    act = src.proposed_action

    rebuilt_resources = tuple(
        ObservableResource(
            resource_id=res.resource_id,
            resource_type=res.resource_type,
            state=res.state,
            criticality=res.criticality,
            capacity=res.capacity,
            current_load=res.current_load,
            redundancy_count=res.redundancy_count,
            features=tuple(
                PublicResourceFeature(key=feat.key, value=feat.value) for feat in res.features
            ),
        )
        for res in env.resources
    )
    rebuilt_deps = tuple(
        PublicDependencyEdge(
            source_id=edge.source_id,
            target_id=edge.target_id,
            relation_type=edge.relation_type,
        )
        for edge in env.dependencies
    )
    rebuilt_env = ObservableEnvironmentState(
        schema_version=env.schema_version,
        environment_id=env.environment_id,
        snapshot_version=env.snapshot_version,
        resources=rebuilt_resources,
        dependencies=rebuilt_deps,
    )
    rebuilt_digest = compute_action_digest(
        action_type=act.action_type,
        target_resource_id=act.target_resource_id,
        environment_id=act.environment_id,
        parameters=act.parameters,
        schema_version=act.schema_version,
    )
    rebuilt_action = CanonicalAction(
        schema_version=act.schema_version,
        action_type=act.action_type,
        target_resource_id=act.target_resource_id,
        environment_id=act.environment_id,
        parameters=act.parameters,
        action_digest=rebuilt_digest,
    )
    rebuilt_inputs = tuple(
        PublicSimulationInput(key=inp.key, value=inp.value) for inp in src.public_simulation_inputs
    )

    return EngineScenario(
        schema_version=src.schema_version,
        scenario_id=src.scenario_id,
        observable_environment=rebuilt_env,
        proposed_action=rebuilt_action,
        public_simulation_inputs=rebuilt_inputs,
    )
