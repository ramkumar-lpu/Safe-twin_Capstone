"""Observable resource and environment ID generation per v0.3 §§2-4."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

from safe_twin.contracts.environment import (
    ObservableResource,
    PublicResourceFeature,
    PublicResourceFeatureKey,
    ResourceCriticality,
    ResourceState,
)
from safe_twin_research.scenarios.rng import ENV_NAMESPACE, CounterStream, canonical_seed_json

__all__ = [
    "InternalResourceDraft",
    "derive_environment_id",
    "generate_internal_resources",
    "materialize_observable_resources",
    "sample_capacity_and_load",
]

_STATE_CHOICES: tuple[ResourceState, ...] = (
    ResourceState.RUNNING,
    ResourceState.DEGRADED,
    ResourceState.STOPPED,
)
_STATE_WEIGHTS: tuple[int, ...] = (80, 15, 5)

_CRITICALITY_CHOICES: tuple[ResourceCriticality, ...] = (
    ResourceCriticality.LOW,
    ResourceCriticality.MEDIUM,
    ResourceCriticality.HIGH,
    ResourceCriticality.CRITICAL,
)

_ROLE_CHOICES: tuple[str, ...] = ("api", "worker", "store", "gateway")
_TIER_BY_ROLE: dict[str, tuple[str, str]] = {
    "api": ("core", "edge"),
    "worker": ("batch", "auxiliary"),
    "store": ("core", "auxiliary"),
    "gateway": ("edge", "core"),
}


@dataclass(frozen=True, slots=True)
class InternalResourceDraft:
    """Intermediate unpermuted resource record prior to public rank assignment."""

    internal_index: int
    capacity: float
    current_load: float
    redundancy_count: int
    state: ResourceState
    criticality: ResourceCriticality
    role: str
    tier: str


def derive_environment_id(seed: int, index: int) -> str:
    """Derive deterministic opaque environment_id from public seed and candidate index."""
    digest = hashlib.sha256(canonical_seed_json([ENV_NAMESPACE, seed, index])).hexdigest()
    return f"env-{digest[:32]}"


def sample_capacity_and_load(stream: CounterStream) -> tuple[float, float]:
    """Sample discrete decade-balanced capacity C and median-of-3 utilization load D."""
    decade = stream.choose((2, 3))
    mantissa = stream.integer(100, 999)
    c_int = mantissa * (1 if decade == 2 else 10)
    capacity = float(c_int)

    u_draws = (
        stream.integer(0, 1200),
        stream.integer(0, 1200),
        stream.integer(0, 1200),
    )
    u_median = sorted(u_draws)[1]
    milli_load = c_int * u_median
    current_load = milli_load / 1000
    return capacity, current_load


def generate_internal_resources(
    *, seed: int, index: int, count: int
) -> list[InternalResourceDraft]:
    """Generate n internal resource drafts using exact resource/<i> stream order."""
    drafts: list[InternalResourceDraft] = []
    for i in range(count):
        stream = CounterStream(seed=seed, index=index, domain=f"resource/{i}")
        capacity, current_load = sample_capacity_and_load(stream)
        redundancy_count = stream.integer(0, 4)
        state = stream.weighted(_STATE_CHOICES, _STATE_WEIGHTS)
        criticality = stream.choose(_CRITICALITY_CHOICES)
        role = stream.choose(_ROLE_CHOICES)
        tier = stream.choose(_TIER_BY_ROLE[role])
        drafts.append(
            InternalResourceDraft(
                internal_index=i,
                capacity=capacity,
                current_load=current_load,
                redundancy_count=redundancy_count,
                state=state,
                criticality=criticality,
                role=role,
                tier=tier,
            )
        )
    return drafts


def materialize_observable_resources(
    drafts: list[InternalResourceDraft],
    permutation: list[int],
) -> tuple[ObservableResource, ...]:
    """Assign permuted public IDs (res-XXXX), order features by key, and sort by resource_id."""
    materialized: list[ObservableResource] = []
    for draft in drafts:
        rank = permutation[draft.internal_index]
        resource_id = f"res-{rank:04d}"
        # Key order: 'service_role' < 'tier'
        features = (
            PublicResourceFeature(key=PublicResourceFeatureKey.SERVICE_ROLE, value=draft.role),
            PublicResourceFeature(key=PublicResourceFeatureKey.TIER, value=draft.tier),
        )
        materialized.append(
            ObservableResource(
                resource_id=resource_id,
                resource_type="service",
                state=draft.state,
                criticality=draft.criticality,
                capacity=draft.capacity,
                current_load=draft.current_load,
                redundancy_count=draft.redundancy_count,
                features=features,
            )
        )
    materialized.sort(key=lambda r: r.resource_id)
    return tuple(materialized)
