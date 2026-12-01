"""Public EngineScenario generator per v0.3 §§4-7."""

from __future__ import annotations

import hashlib
import json

from pydantic import ValidationError

from safe_twin.contracts._common import normalize_json_value
from safe_twin.contracts.environment import ObservableEnvironmentState
from safe_twin.contracts.scenarios import (
    EngineScenario,
    PublicSimulationInput,
    PublicSimulationInputKey,
)
from safe_twin_research.scenarios.actions import generate_public_action
from safe_twin_research.scenarios.config import (
    APPROVED_CANDIDATE_COUNT,
    TrustedReleaseContext,
    verify_checked_release_context,
)
from safe_twin_research.scenarios.errors import (
    IntakeValidationError,
    PoolBudgetError,
    ScenarioGenerationError,
)
from safe_twin_research.scenarios.intake import (
    MAX_RECORD_BYTES,
    preflight_primitive_value,
)
from safe_twin_research.scenarios.observable import (
    derive_environment_id,
    generate_internal_resources,
    materialize_observable_resources,
)
from safe_twin_research.scenarios.rng import CounterStream
from safe_twin_research.scenarios.topology import (
    TopologyFamily,
    generate_topology_edges,
    materialize_dependency_edges,
)

__all__ = [
    "canonical_encode_json",
    "compute_scenario_id",
    "generate_public",
]

_FAMILIES: tuple[TopologyFamily, ...] = ("layered", "hotspot", "cyclic")
_FAMILY_WEIGHTS: tuple[int, ...] = (5, 3, 2)
_CANONICAL_ENCODER = json.JSONEncoder(
    sort_keys=True,
    separators=(",", ":"),
    ensure_ascii=False,
    allow_nan=False,
)


def canonical_encode_json(value: object, *, max_bytes: int = MAX_RECORD_BYTES) -> bytes:
    """Bound and validate primitive input BEFORE normalization, then stream-encode UTF-8 JSON."""
    if type(max_bytes) is not int or not (1 <= max_bytes <= MAX_RECORD_BYTES):
        raise PoolBudgetError(
            f"max_bytes must be an exact int in [1, {MAX_RECORD_BYTES}], got {max_bytes!r}"
        )

    # Enforce §9.1 primitive bounds BEFORE normalizing.
    preflight_primitive_value(value)

    normalized = normalize_json_value(value)
    chunks: list[bytes] = []
    total = 0
    for piece in _CANONICAL_ENCODER.iterencode(normalized):
        try:
            piece_bytes = piece.encode("utf-8")
        except UnicodeEncodeError as exc:
            raise IntakeValidationError(
                f"Invalid Unicode / lone surrogate during canonical encoding: {exc}"
            ) from exc
        total += len(piece_bytes)
        if total > max_bytes:
            raise PoolBudgetError(
                f"Canonical JSON output exceeds maximum byte limit ({max_bytes} bytes)"
            )
        chunks.append(piece_bytes)
    return b"".join(chunks)


def compute_scenario_id(envelope: dict[str, object]) -> str:
    """Compute SHA-256 lowercase hex scenario_id from canonical envelope bytes."""
    return hashlib.sha256(canonical_encode_json(envelope, max_bytes=MAX_RECORD_BYTES)).hexdigest()


def _public_simulation_inputs() -> tuple[PublicSimulationInput, ...]:
    """Return exact ordered public simulation inputs per v0.3 §2."""
    return (
        PublicSimulationInput(
            key=PublicSimulationInputKey.ENABLE_CASCADING_CHECK,
            value=True,
        ),
        PublicSimulationInput(
            key=PublicSimulationInputKey.SIMULATION_HORIZON_STEPS,
            value=30,
        ),
        PublicSimulationInput(
            key=PublicSimulationInputKey.TRAFFIC_PROFILE,
            value="nominal",
        ),
    )


def _generate_public_internal(
    *,
    seed: int,
    index: int,
    candidate_count: int = APPROVED_CANDIDATE_COUNT,
) -> EngineScenario:
    """Internal deterministic public scenario builder (not exported as a public API)."""
    if type(index) is not int or not (0 <= index < candidate_count):
        raise ScenarioGenerationError(f"index {index!r} out of range [0, {candidate_count - 1}]")

    size_stream = CounterStream(seed=seed, index=index, domain="size")
    n = size_stream.integer(5, 50)

    family_stream = CounterStream(seed=seed, index=index, domain="family")
    family = family_stream.weighted(_FAMILIES, _FAMILY_WEIGHTS)

    drafts = generate_internal_resources(seed=seed, index=index, count=n)

    topology_stream = CounterStream(seed=seed, index=index, domain="topology")
    internal_edges = generate_topology_edges(n=n, family=family, stream=topology_stream)

    permute_stream = CounterStream(seed=seed, index=index, domain="permute")
    permutation = permute_stream.shuffle(list(range(n)))

    resources = materialize_observable_resources(drafts, permutation)
    dependencies = materialize_dependency_edges(internal_edges, permutation)
    environment_id = derive_environment_id(seed, index)

    obs_env = ObservableEnvironmentState(
        schema_version="1.0.0",
        environment_id=environment_id,
        snapshot_version=1,
        resources=resources,
        dependencies=dependencies,
    )

    action_stream = CounterStream(seed=seed, index=index, domain="action")
    proposed_action = generate_public_action(
        resources=resources,
        environment_id=environment_id,
        stream=action_stream,
    )

    sim_inputs = _public_simulation_inputs()

    envelope: dict[str, object] = {
        "schema_version": "1.0.0",
        "observable_environment": obs_env.model_dump(
            mode="json",
            by_alias=False,
            exclude_unset=False,
            exclude_defaults=False,
            exclude_none=False,
        ),
        "proposed_action": proposed_action.model_dump(
            mode="json",
            by_alias=False,
            exclude_unset=False,
            exclude_defaults=False,
            exclude_none=False,
        ),
        "public_simulation_inputs": [
            item.model_dump(
                mode="json",
                by_alias=False,
                exclude_unset=False,
                exclude_defaults=False,
                exclude_none=False,
            )
            for item in sim_inputs
        ],
    }
    scenario_id = compute_scenario_id(envelope)

    try:
        return EngineScenario(
            schema_version="1.0.0",
            scenario_id=scenario_id,
            observable_environment=obs_env,
            proposed_action=proposed_action,
            public_simulation_inputs=sim_inputs,
        )
    except ValidationError as exc:
        raise ScenarioGenerationError(f"Generated EngineScenario failed validation: {exc}") from exc


def generate_public(
    release_context: TrustedReleaseContext,
    index: int,
) -> EngineScenario:
    """Deterministically generate one validated unlabeled public EngineScenario."""
    snap = verify_checked_release_context(release_context)
    return _generate_public_internal(
        seed=snap.public_seed,
        index=index,
        candidate_count=snap.candidate_count,
    )
