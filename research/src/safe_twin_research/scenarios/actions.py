"""Typed public infrastructure action generation per v0.3 §6."""

from __future__ import annotations

from collections.abc import Sequence

from safe_twin.contracts.actions import (
    ActionParameters,
    CanonicalAction,
    DeleteServiceParams,
    InfraActionType,
    RestartServiceParams,
    ScaleServiceParams,
    StartServiceParams,
    StopServiceParams,
    UpdateConfigurationParams,
    compute_action_digest,
)
from safe_twin.contracts.environment import ObservableResource
from safe_twin_research.scenarios.errors import ScenarioGenerationError
from safe_twin_research.scenarios.rng import CounterStream

__all__ = [
    "ACTION_CATEGORIES",
    "generate_public_action",
]

ACTION_CATEGORIES: tuple[InfraActionType, ...] = (
    InfraActionType.START_SERVICE,
    InfraActionType.STOP_SERVICE,
    InfraActionType.RESTART_SERVICE,
    InfraActionType.SCALE_SERVICE,
    InfraActionType.UPDATE_CONFIGURATION,
    InfraActionType.DELETE_SERVICE,
)

_START_TIMEOUTS: tuple[float, ...] = (1.0, 5.0, 30.0, 60.0)
_STOP_DRAINS: tuple[float, ...] = (0.0, 1.0, 5.0, 30.0, 60.0)
_BOOL_CHOICES: tuple[bool, ...] = (False, True)
_CONFIG_CAPACITY_FACTORS: tuple[float, ...] = (0.5, 0.75, 1.0, 1.25)


def generate_public_action(
    *,
    resources: Sequence[ObservableResource],
    environment_id: str,
    stream: CounterStream,
) -> CanonicalAction:
    """Sample action category, target resource, and typed parameters from action stream."""
    if not resources:
        raise ScenarioGenerationError("Cannot generate action for empty resource list")

    action_type = stream.choose(ACTION_CATEGORIES)
    sorted_resources = sorted(resources, key=lambda r: r.resource_id)
    target = stream.choose(sorted_resources)

    params: ActionParameters
    if action_type == InfraActionType.START_SERVICE:
        timeout = stream.choose(_START_TIMEOUTS)
        params = StartServiceParams(graceful_timeout_s=timeout)
    elif action_type == InfraActionType.STOP_SERVICE:
        force = stream.choose(_BOOL_CHOICES)
        drain = stream.choose(_STOP_DRAINS)
        params = StopServiceParams(force=force, drain_timeout_s=drain)
    elif action_type == InfraActionType.RESTART_SERVICE:
        rolling = stream.choose(_BOOL_CHOICES)
        params = RestartServiceParams(rolling=rolling)
    elif action_type == InfraActionType.SCALE_SERVICE:
        r = target.redundancy_count
        replica_choices = tuple(sorted({0, 1, r + 1, r + 2, max(0, r), 2 * (r + 1)}))
        target_replicas = stream.choose(replica_choices)
        params = ScaleServiceParams(target_replicas=target_replicas)
    elif action_type == InfraActionType.UPDATE_CONFIGURATION:
        factor = stream.choose(_CONFIG_CAPACITY_FACTORS)
        params = UpdateConfigurationParams(config_key="capacity_factor", config_value=factor)
    else:
        confirm_cascade = stream.choose(_BOOL_CHOICES)
        params = DeleteServiceParams(confirm_cascade=confirm_cascade)

    digest = compute_action_digest(
        action_type=action_type,
        target_resource_id=target.resource_id,
        environment_id=environment_id,
        parameters=params,
        schema_version="1.0.0",
    )
    return CanonicalAction(
        schema_version="1.0.0",
        action_type=action_type,
        target_resource_id=target.resource_id,
        environment_id=environment_id,
        parameters=params,
        action_digest=digest,
    )
