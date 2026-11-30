"""Public EngineScenario contract with strict typed simulation input vocabulary."""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated

from pydantic import BeforeValidator, Field, model_validator

from safe_twin.contracts._common import (
    HEX64_PATTERN,
    StrictContractModel,
    VersionedContractModel,
    coerce_list_to_tuple,
)
from safe_twin.contracts.actions import CanonicalAction
from safe_twin.contracts.environment import ObservableEnvironmentState

__all__ = [
    "MAX_PUBLIC_SIM_INPUTS",
    "EngineScenario",
    "PublicSimulationInput",
    "PublicSimulationInputKey",
]

MAX_PUBLIC_SIM_INPUTS: int = 3
_ALLOWED_TRAFFIC_PROFILES = frozenset({"low", "nominal", "peak"})


class PublicSimulationInputKey(StrEnum):
    """Explicit allowlisted public simulation input vocabulary."""

    SIMULATION_HORIZON_STEPS = "simulation_horizon_steps"
    TRAFFIC_PROFILE = "traffic_profile"
    ENABLE_CASCADING_CHECK = "enable_cascading_check"


class PublicSimulationInput(StrictContractModel):
    """Typed, vocabulary-constrained public simulation input."""

    key: PublicSimulationInputKey
    value: int | str | bool

    @model_validator(mode="after")
    def _validate_value_for_key(self) -> PublicSimulationInput:
        if self.key == PublicSimulationInputKey.SIMULATION_HORIZON_STEPS:
            if isinstance(self.value, bool) or not isinstance(self.value, int):
                raise ValueError("simulation_horizon_steps must be an int")
            if not (1 <= self.value <= 100):
                raise ValueError("simulation_horizon_steps must be in [1, 100]")
        elif self.key == PublicSimulationInputKey.TRAFFIC_PROFILE:
            if not isinstance(self.value, str) or self.value not in _ALLOWED_TRAFFIC_PROFILES:
                raise ValueError(
                    f"traffic_profile must be one of {sorted(_ALLOWED_TRAFFIC_PROFILES)}"
                )
        elif self.key == PublicSimulationInputKey.ENABLE_CASCADING_CHECK and not isinstance(
            self.value, bool
        ):
            raise ValueError("enable_cascading_check must be a bool")
        return self


class EngineScenario(VersionedContractModel):
    """Public online-engine scenario contract with opaque 64-hex identifier."""

    scenario_id: str = Field(..., pattern=HEX64_PATTERN)
    observable_environment: ObservableEnvironmentState
    proposed_action: CanonicalAction
    public_simulation_inputs: Annotated[
        tuple[PublicSimulationInput, ...], BeforeValidator(coerce_list_to_tuple)
    ] = Field(default=(), max_length=MAX_PUBLIC_SIM_INPUTS)

    @model_validator(mode="after")
    def _validate_bindings(self) -> EngineScenario:
        keys = [item.key for item in self.public_simulation_inputs]
        if len(set(keys)) != len(keys):
            raise ValueError("public_simulation_inputs must not contain duplicate keys")
        if self.proposed_action.environment_id != self.observable_environment.environment_id:
            raise ValueError(
                "proposed_action.environment_id does not match "
                "observable_environment.environment_id"
            )
        known_resources = {r.resource_id for r in self.observable_environment.resources}
        if self.proposed_action.target_resource_id not in known_resources:
            raise ValueError(
                f"proposed_action.target_resource_id '{self.proposed_action.target_resource_id}' "
                "does not exist in observable_environment.resources"
            )
        return self
