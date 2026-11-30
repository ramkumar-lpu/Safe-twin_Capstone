"""Observable public environment state contracts with strict typed feature vocabulary."""

from __future__ import annotations

import re
from enum import StrEnum
from typing import Annotated

from pydantic import BeforeValidator, Field, field_validator, model_validator

from safe_twin.contracts._common import (
    SAFE_IDENTIFIER_PATTERN,
    StrictContractModel,
    VersionedContractModel,
    check_finite,
    coerce_list_to_tuple,
)

__all__ = [
    "MAX_DEPENDENCIES_PER_ENV",
    "MAX_FEATURES_PER_RESOURCE",
    "MAX_RESOURCES_PER_ENV",
    "ObservableEnvironmentState",
    "ObservableResource",
    "PublicDependencyEdge",
    "PublicResourceFeature",
    "PublicResourceFeatureKey",
    "ResourceCriticality",
    "ResourceState",
]

MAX_RESOURCES_PER_ENV: int = 500
MAX_DEPENDENCIES_PER_ENV: int = 2000
MAX_FEATURES_PER_RESOURCE: int = 4

_REGION_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]{1,30}[a-z0-9]$")
_ALLOWED_TIERS = frozenset({"core", "edge", "batch", "auxiliary"})
_ALLOWED_ROLES = frozenset({"api", "worker", "store", "gateway"})


class ResourceCriticality(StrEnum):
    """Public criticality tier of an observable resource."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ResourceState(StrEnum):
    """Observable operational state of an infrastructure resource."""

    RUNNING = "running"
    STOPPED = "stopped"
    DEGRADED = "degraded"
    UNKNOWN = "unknown"


class PublicResourceFeatureKey(StrEnum):
    """Explicit allowlisted public feature vocabulary for observable resources."""

    REGION = "region"
    TIER = "tier"
    AVAILABILITY_ZONE = "availability_zone"
    SERVICE_ROLE = "service_role"


class PublicResourceFeature(StrictContractModel):
    """Typed, vocabulary-constrained public resource feature (rejects unknown keys/values)."""

    key: PublicResourceFeatureKey
    value: str = Field(..., min_length=1, max_length=32)

    @model_validator(mode="after")
    def _validate_value_for_key(self) -> PublicResourceFeature:
        if (
            self.key
            in (PublicResourceFeatureKey.REGION, PublicResourceFeatureKey.AVAILABILITY_ZONE)
            and _REGION_PATTERN.match(self.value) is None
        ):
            raise ValueError(f"Invalid {self.key.value} value: '{self.value}'")
        if self.key == PublicResourceFeatureKey.TIER and self.value not in _ALLOWED_TIERS:
            raise ValueError(f"Invalid tier '{self.value}'; allowed: {sorted(_ALLOWED_TIERS)}")
        if self.key == PublicResourceFeatureKey.SERVICE_ROLE and self.value not in _ALLOWED_ROLES:
            raise ValueError(
                f"Invalid service_role '{self.value}'; allowed: {sorted(_ALLOWED_ROLES)}"
            )
        return self


class ObservableResource(StrictContractModel):
    """Publicly observable resource node in the environment model."""

    resource_id: str = Field(..., pattern=SAFE_IDENTIFIER_PATTERN)
    resource_type: str = Field(..., pattern=SAFE_IDENTIFIER_PATTERN)
    state: ResourceState
    criticality: ResourceCriticality
    capacity: float = Field(..., ge=0.0, le=1_000_000.0)
    current_load: float = Field(..., ge=0.0, le=1_000_000.0)
    redundancy_count: int = Field(..., ge=0, le=1000)
    features: Annotated[
        tuple[PublicResourceFeature, ...], BeforeValidator(coerce_list_to_tuple)
    ] = Field(default=(), max_length=MAX_FEATURES_PER_RESOURCE)

    @field_validator("capacity", "current_load")
    @classmethod
    def _finite_metrics(cls, val: float) -> float:
        return check_finite(val, "resource_metric")

    @model_validator(mode="after")
    def _unique_feature_keys(self) -> ObservableResource:
        keys = [f.key for f in self.features]
        if len(set(keys)) != len(keys):
            raise ValueError("ObservableResource features must not contain duplicate keys")
        return self


class PublicDependencyEdge(StrictContractModel):
    """Publicly observable dependency edge between two resources."""

    source_id: str = Field(..., pattern=SAFE_IDENTIFIER_PATTERN)
    target_id: str = Field(..., pattern=SAFE_IDENTIFIER_PATTERN)
    relation_type: str = Field(..., pattern=SAFE_IDENTIFIER_PATTERN)


class ObservableEnvironmentState(VersionedContractModel):
    """Public snapshot of observable environment resources and validated dependency edges."""

    environment_id: str = Field(..., pattern=SAFE_IDENTIFIER_PATTERN)
    snapshot_version: int = Field(..., ge=1)
    resources: Annotated[tuple[ObservableResource, ...], BeforeValidator(coerce_list_to_tuple)] = (
        Field(..., max_length=MAX_RESOURCES_PER_ENV)
    )
    dependencies: Annotated[
        tuple[PublicDependencyEdge, ...], BeforeValidator(coerce_list_to_tuple)
    ] = Field(default=(), max_length=MAX_DEPENDENCIES_PER_ENV)

    @model_validator(mode="after")
    def _validate_graph_integrity(self) -> ObservableEnvironmentState:
        resource_ids = [r.resource_id for r in self.resources]
        if len(set(resource_ids)) != len(resource_ids):
            raise ValueError("ObservableEnvironmentState resources must have unique resource_id")
        known_ids = set(resource_ids)
        for edge in self.dependencies:
            if edge.source_id not in known_ids:
                raise ValueError(f"Dependency edge source_id '{edge.source_id}' not in resources")
            if edge.target_id not in known_ids:
                raise ValueError(f"Dependency edge target_id '{edge.target_id}' not in resources")
        return self
