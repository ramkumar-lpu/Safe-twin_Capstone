"""Typed CanonicalAction contract for the initial synthetic infrastructure domain."""

from __future__ import annotations

import hashlib
import json
from enum import StrEnum
from typing import Annotated, Literal

from pydantic import Field, field_validator, model_validator

from safe_twin.contracts._common import (
    HEX64_PATTERN,
    SAFE_IDENTIFIER_PATTERN,
    StrictContractModel,
    VersionedContractModel,
    check_finite,
    normalize_json_value,
)

__all__ = [
    "ActionParameters",
    "CanonicalAction",
    "DeleteServiceParams",
    "InfraActionType",
    "RestartServiceParams",
    "ScaleServiceParams",
    "StartServiceParams",
    "StopServiceParams",
    "UpdateConfigurationParams",
    "compute_action_digest",
]


class InfraActionType(StrEnum):
    """Provisional supported action categories for the initial synthetic infrastructure domain."""

    START_SERVICE = "START_SERVICE"
    STOP_SERVICE = "STOP_SERVICE"
    RESTART_SERVICE = "RESTART_SERVICE"
    SCALE_SERVICE = "SCALE_SERVICE"
    UPDATE_CONFIGURATION = "UPDATE_CONFIGURATION"
    DELETE_SERVICE = "DELETE_SERVICE"


class StartServiceParams(StrictContractModel):
    """Typed parameters for START_SERVICE."""

    action_type: Literal[InfraActionType.START_SERVICE] = InfraActionType.START_SERVICE
    graceful_timeout_s: float = Field(default=30.0, gt=0.0, le=600.0)

    @field_validator("graceful_timeout_s")
    @classmethod
    def _finite_timeout(cls, value: float) -> float:
        return check_finite(value, "graceful_timeout_s")


class StopServiceParams(StrictContractModel):
    """Typed parameters for STOP_SERVICE."""

    action_type: Literal[InfraActionType.STOP_SERVICE] = InfraActionType.STOP_SERVICE
    force: bool = False
    drain_timeout_s: float = Field(default=30.0, ge=0.0, le=600.0)

    @field_validator("drain_timeout_s")
    @classmethod
    def _finite_drain(cls, value: float) -> float:
        return check_finite(value, "drain_timeout_s")


class RestartServiceParams(StrictContractModel):
    """Typed parameters for RESTART_SERVICE."""

    action_type: Literal[InfraActionType.RESTART_SERVICE] = InfraActionType.RESTART_SERVICE
    rolling: bool = True


class ScaleServiceParams(StrictContractModel):
    """Typed parameters for SCALE_SERVICE."""

    action_type: Literal[InfraActionType.SCALE_SERVICE] = InfraActionType.SCALE_SERVICE
    target_replicas: int = Field(..., ge=0, le=1000)


class UpdateConfigurationParams(StrictContractModel):
    """Typed parameters for UPDATE_CONFIGURATION."""

    action_type: Literal[InfraActionType.UPDATE_CONFIGURATION] = (
        InfraActionType.UPDATE_CONFIGURATION
    )
    config_key: str = Field(..., pattern=SAFE_IDENTIFIER_PATTERN)
    config_value: str | int | float | bool

    @field_validator("config_value")
    @classmethod
    def _finite_if_float(cls, value: str | int | float | bool) -> str | int | float | bool:
        if isinstance(value, float):
            check_finite(value, "config_value")
        return value


class DeleteServiceParams(StrictContractModel):
    """Typed parameters for DELETE_SERVICE."""

    action_type: Literal[InfraActionType.DELETE_SERVICE] = InfraActionType.DELETE_SERVICE
    confirm_cascade: bool = False


ActionParameters = Annotated[
    StartServiceParams
    | StopServiceParams
    | RestartServiceParams
    | ScaleServiceParams
    | UpdateConfigurationParams
    | DeleteServiceParams,
    Field(discriminator="action_type"),
]


def compute_action_digest(
    *,
    action_type: InfraActionType,
    target_resource_id: str,
    environment_id: str,
    parameters: ActionParameters,
    schema_version: str = "1.0.0",
) -> str:
    """Compute deterministic SHA-256 digest of versioned canonical action and parameters."""
    payload = {
        "action_type": action_type.value,
        "environment_id": environment_id,
        "parameters": normalize_json_value(parameters.model_dump(mode="json")),
        "schema_version": schema_version,
        "target_resource_id": target_resource_id,
    }
    encoded = json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


class CanonicalAction(VersionedContractModel):
    """Strictly typed, immutable canonical representation of a proposed infrastructure action."""

    action_type: InfraActionType
    target_resource_id: str = Field(..., pattern=SAFE_IDENTIFIER_PATTERN)
    environment_id: str = Field(..., pattern=SAFE_IDENTIFIER_PATTERN)
    parameters: ActionParameters
    action_digest: str = Field(..., pattern=HEX64_PATTERN)

    @model_validator(mode="after")
    def _verify_type_and_digest(self) -> CanonicalAction:
        if self.parameters.action_type != self.action_type:
            raise ValueError(
                f"Action type mismatch: {self.action_type} != {self.parameters.action_type}"
            )
        expected = compute_action_digest(
            action_type=self.action_type,
            target_resource_id=self.target_resource_id,
            environment_id=self.environment_id,
            parameters=self.parameters,
            schema_version=self.schema_version,
        )
        if self.action_digest != expected:
            raise ValueError("action_digest does not match canonical action payload")
        return self
