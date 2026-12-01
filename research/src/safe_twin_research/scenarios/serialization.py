"""Canonical scenario serialization, profile validation, external intake, and pool."""

from __future__ import annotations

import hashlib
import math
import re
from dataclasses import dataclass

from pydantic import BaseModel, ValidationError

from safe_twin.contracts.actions import (
    CanonicalAction,
    DeleteServiceParams,
    InfraActionType,
    RestartServiceParams,
    ScaleServiceParams,
    StartServiceParams,
    StopServiceParams,
    UpdateConfigurationParams,
)
from safe_twin.contracts.environment import (
    MAX_DEPENDENCIES_PER_ENV,
    MAX_FEATURES_PER_RESOURCE,
    MAX_RESOURCES_PER_ENV,
    ObservableEnvironmentState,
    ObservableResource,
    PublicDependencyEdge,
    PublicResourceFeature,
    PublicResourceFeatureKey,
    ResourceCriticality,
    ResourceState,
)
from safe_twin.contracts.scenarios import (
    MAX_PUBLIC_SIM_INPUTS,
    EngineScenario,
    PublicSimulationInput,
    PublicSimulationInputKey,
)
from safe_twin_research.scenarios.config import (
    APPROVED_CANDIDATE_COUNT,
    TrustedReleaseContext,
    verify_checked_release_context,
)
from safe_twin_research.scenarios.errors import (
    DuplicateCandidateError,
    IntakeValidationError,
    PoolBudgetError,
    ScenarioGenerationError,
)
from safe_twin_research.scenarios.generator import (
    _generate_public_internal,
    canonical_encode_json,
    compute_scenario_id,
    generate_public,
)
from safe_twin_research.scenarios.intake import (
    MAX_RECORD_BYTES,
    parse_bounded_json_record,
    preflight_primitive_record,
)

__all__ = [
    "MAX_MANIFEST_BYTES",
    "MAX_POOL_BYTES",
    "PublicCandidatePool",
    "generate_pool",
    "serialize_scenario_record",
    "validate_v03_profile_conformance",
    "verify_external_scenario_record",
]

MAX_POOL_BYTES: int = 64 * 1024 * 1024  # 64 MiB
MAX_MANIFEST_BYTES: int = 64 * 1024  # 64 KiB

_ENV_ID_V03_PATTERN = re.compile(r"^env-[0-9a-f]{32}$")
_ALLOWED_RANDOM_STATES = frozenset(
    {ResourceState.RUNNING, ResourceState.DEGRADED, ResourceState.STOPPED}
)
_ALLOWED_ROLE_TIER_PAIRS = frozenset(
    {
        ("api", "core"),
        ("api", "edge"),
        ("worker", "batch"),
        ("worker", "auxiliary"),
        ("store", "core"),
        ("store", "auxiliary"),
        ("gateway", "edge"),
        ("gateway", "core"),
    }
)
_ALLOWED_START_TIMEOUTS = frozenset({1.0, 5.0, 30.0, 60.0})
_ALLOWED_STOP_DRAINS = frozenset({0.0, 1.0, 5.0, 30.0, 60.0})
_ALLOWED_CAPACITY_FACTORS = frozenset({0.5, 0.75, 1.0, 1.25})


@dataclass(frozen=True, slots=True)
class PublicCandidatePool:
    """In-memory bounded unlabeled candidate pool, JSONL bytes, and canonical manifest."""

    scenarios: tuple[EngineScenario, ...]
    jsonl_bytes: bytes
    manifest: dict[str, object]
    manifest_bytes: bytes
    public_dataset_sha256: str
    manifest_sha256: str


def _validated_scenario_to_envelope(scenario: EngineScenario) -> dict[str, object]:
    """Build canonical envelope with all required defaults from a validated EngineScenario."""
    dumped = scenario.model_dump(
        mode="json",
        by_alias=False,
        exclude_unset=False,
        exclude_defaults=False,
        exclude_none=False,
    )
    return {
        "schema_version": dumped["schema_version"],
        "observable_environment": dumped["observable_environment"],
        "proposed_action": dumped["proposed_action"],
        "public_simulation_inputs": dumped["public_simulation_inputs"],
    }


def _check_str(val: object, name: str, max_len: int = 128) -> str:
    if type(val) is not str or not val or len(val) > max_len:
        raise IntakeValidationError(f"{name} must be a non-empty str <= {max_len} chars")
    return val


def _check_finite_float(val: object, name: str, low: float, high: float) -> float:
    if type(val) is not float or not math.isfinite(val) or not (low <= val <= high):
        raise IntakeValidationError(f"{name} must be finite float in [{low}, {high}]")
    return val


def _check_exact_int(val: object, name: str, low: int, high: int) -> int:
    if type(val) is not int or not (low <= val <= high):
        raise IntakeValidationError(f"{name} must be exact int in [{low}, {high}]")
    return val


def _project_action_params(params: object, action_type: InfraActionType) -> dict[str, object]:
    if isinstance(params, StartServiceParams) and type(params) is StartServiceParams:
        if params.action_type != action_type:
            raise IntakeValidationError("Action parameter action_type mismatch")
        t = _check_finite_float(params.graceful_timeout_s, "graceful_timeout_s", 0.0, 600.0)
        if t <= 0.0:
            raise IntakeValidationError("graceful_timeout_s must be > 0")
        return {"action_type": action_type.value, "graceful_timeout_s": t}
    if isinstance(params, StopServiceParams) and type(params) is StopServiceParams:
        if params.action_type != action_type or type(params.force) is not bool:
            raise IntakeValidationError("Invalid STOP_SERVICE parameters")
        d = _check_finite_float(params.drain_timeout_s, "drain_timeout_s", 0.0, 600.0)
        return {"action_type": action_type.value, "force": params.force, "drain_timeout_s": d}
    if isinstance(params, RestartServiceParams) and type(params) is RestartServiceParams:
        if params.action_type != action_type or type(params.rolling) is not bool:
            raise IntakeValidationError("Invalid RESTART_SERVICE parameters")
        return {"action_type": action_type.value, "rolling": params.rolling}
    if isinstance(params, ScaleServiceParams) and type(params) is ScaleServiceParams:
        if params.action_type != action_type:
            raise IntakeValidationError("Invalid SCALE_SERVICE parameters")
        tr = _check_exact_int(params.target_replicas, "target_replicas", 0, 1000)
        return {"action_type": action_type.value, "target_replicas": tr}
    if isinstance(params, UpdateConfigurationParams) and type(params) is UpdateConfigurationParams:
        if params.action_type != action_type:
            raise IntakeValidationError("Invalid UPDATE_CONFIGURATION parameters")
        ck = _check_str(params.config_key, "config_key", 128)
        cv = params.config_value
        if type(cv) is float:
            if not math.isfinite(cv):
                raise IntakeValidationError("config_value float must be finite")
        elif type(cv) is str:
            if len(cv) > 1024:
                raise IntakeValidationError("config_value string exceeds 1024 chars")
        elif type(cv) not in (int, bool):
            raise IntakeValidationError("Invalid config_value scalar type")
        return {"action_type": action_type.value, "config_key": ck, "config_value": cv}
    if isinstance(params, DeleteServiceParams) and type(params) is DeleteServiceParams:
        if params.action_type != action_type or type(params.confirm_cascade) is not bool:
            raise IntakeValidationError("Invalid DELETE_SERVICE parameters")
        return {"action_type": action_type.value, "confirm_cascade": params.confirm_cascade}
    raise IntakeValidationError("Unchecked or unsupported action parameter model")


def _scenario_to_bounded_primitives(scenario: object) -> dict[str, object]:
    """Project an EngineScenario field-by-field into bounded primitives WITHOUT model_dump()."""
    if type(scenario) is not EngineScenario:
        raise IntakeValidationError("scenario must be an exact EngineScenario instance")

    sv = _check_str(scenario.schema_version, "schema_version", 16)
    sid = _check_str(scenario.scenario_id, "scenario_id", 64)

    env = scenario.observable_environment
    if type(env) is not ObservableEnvironmentState:
        raise IntakeValidationError("EngineScenario contains unchecked observable_environment")
    env_sv = _check_str(env.schema_version, "env.schema_version", 16)
    env_id = _check_str(env.environment_id, "environment_id", 128)
    snap_ver = _check_exact_int(env.snapshot_version, "snapshot_version", 1, (1 << 31) - 1)

    if type(env.resources) is not tuple or len(env.resources) > MAX_RESOURCES_PER_ENV:
        raise IntakeValidationError("resources must be a tuple within MAX_RESOURCES_PER_ENV")
    if type(env.dependencies) is not tuple or len(env.dependencies) > MAX_DEPENDENCIES_PER_ENV:
        raise IntakeValidationError("dependencies must be a tuple within MAX_DEPENDENCIES_PER_ENV")

    res_list: list[dict[str, object]] = []
    for res in env.resources:
        if type(res) is not ObservableResource:
            raise IntakeValidationError("ObservableEnvironmentState contains unchecked resource")
        if not isinstance(res.state, ResourceState) or not isinstance(
            res.criticality, ResourceCriticality
        ):
            raise IntakeValidationError("ObservableResource has invalid state or criticality")
        if type(res.features) is not tuple or len(res.features) > MAX_FEATURES_PER_RESOURCE:
            raise IntakeValidationError(
                "ObservableResource features exceed MAX_FEATURES_PER_RESOURCE"
            )
        feat_list: list[dict[str, object]] = []
        for feat in res.features:
            if type(feat) is not PublicResourceFeature or not isinstance(
                feat.key, PublicResourceFeatureKey
            ):
                raise IntakeValidationError("ObservableResource contains unchecked feature")
            feat_list.append(
                {"key": feat.key.value, "value": _check_str(feat.value, "feature.value", 32)}
            )
        res_list.append(
            {
                "resource_id": _check_str(res.resource_id, "resource_id", 128),
                "resource_type": _check_str(res.resource_type, "resource_type", 128),
                "state": res.state.value,
                "criticality": res.criticality.value,
                "capacity": _check_finite_float(res.capacity, "capacity", 0.0, 1_000_000.0),
                "current_load": _check_finite_float(
                    res.current_load, "current_load", 0.0, 1_000_000.0
                ),
                "redundancy_count": _check_exact_int(
                    res.redundancy_count, "redundancy_count", 0, 1000
                ),
                "features": feat_list,
            }
        )

    dep_list: list[dict[str, object]] = []
    for dep in env.dependencies:
        if type(dep) is not PublicDependencyEdge:
            raise IntakeValidationError("ObservableEnvironmentState contains unchecked edge")
        dep_list.append(
            {
                "source_id": _check_str(dep.source_id, "source_id", 128),
                "target_id": _check_str(dep.target_id, "target_id", 128),
                "relation_type": _check_str(dep.relation_type, "relation_type", 128),
            }
        )

    act = scenario.proposed_action
    if type(act) is not CanonicalAction or not isinstance(act.action_type, InfraActionType):
        raise IntakeValidationError("EngineScenario contains unchecked proposed_action")
    act_dict: dict[str, object] = {
        "schema_version": _check_str(act.schema_version, "action.schema_version", 16),
        "action_type": act.action_type.value,
        "target_resource_id": _check_str(act.target_resource_id, "target_resource_id", 128),
        "environment_id": _check_str(act.environment_id, "action.environment_id", 128),
        "parameters": _project_action_params(act.parameters, act.action_type),
        "action_digest": _check_str(act.action_digest, "action_digest", 64),
    }

    if (
        type(scenario.public_simulation_inputs) is not tuple
        or len(scenario.public_simulation_inputs) > MAX_PUBLIC_SIM_INPUTS
    ):
        raise IntakeValidationError("public_simulation_inputs exceeds MAX_PUBLIC_SIM_INPUTS")
    sim_list: list[dict[str, object]] = []
    for sim_inp in scenario.public_simulation_inputs:
        if type(sim_inp) is not PublicSimulationInput or not isinstance(
            sim_inp.key, PublicSimulationInputKey
        ):
            raise IntakeValidationError("EngineScenario contains unchecked simulation input")
        if type(sim_inp.value) is str and len(sim_inp.value) > 64:
            raise IntakeValidationError("Simulation input string exceeds 64 chars")
        if type(sim_inp.value) not in (int, str, bool):
            raise IntakeValidationError("Simulation input has invalid value type")
        sim_list.append({"key": sim_inp.key.value, "value": sim_inp.value})

    return {
        "schema_version": sv,
        "scenario_id": sid,
        "observable_environment": {
            "schema_version": env_sv,
            "environment_id": env_id,
            "snapshot_version": snap_ver,
            "resources": res_list,
            "dependencies": dep_list,
        },
        "proposed_action": act_dict,
        "public_simulation_inputs": sim_list,
    }


def _validate_resource_v03(res: ObservableResource, expected_id: str) -> None:
    if res.resource_id != expected_id:
        raise IntakeValidationError(
            f"Expected contiguous sorted resource_id '{expected_id}', got '{res.resource_id}'"
        )
    if res.resource_type != "service":
        raise IntakeValidationError(f"Unsupported resource_type '{res.resource_type}'")
    if res.state not in _ALLOWED_RANDOM_STATES:
        raise IntakeValidationError(f"State '{res.state.value}' outside v0.3 random support")
    if not (0 <= res.redundancy_count <= 4):
        raise IntakeValidationError(
            f"redundancy_count {res.redundancy_count} outside v0.3 support [0, 4]"
        )

    c_int = int(res.capacity)
    if res.capacity != float(c_int):
        raise IntakeValidationError(f"capacity {res.capacity} is not an integer-valued float")
    is_decade_2 = 100 <= c_int <= 999
    is_decade_3 = 1000 <= c_int <= 9990 and (c_int % 10 == 0)
    if not (is_decade_2 or is_decade_3):
        raise IntakeValidationError(f"capacity {res.capacity} not on v0.3 discrete grid")

    milli_load = round(res.current_load * 1000.0)
    if res.current_load != milli_load / 1000.0 or milli_load % c_int != 0:
        raise IntakeValidationError(f"current_load {res.current_load} not on v0.3 C*u/1000 grid")
    u_val = milli_load // c_int
    if not (0 <= u_val <= 1200):
        raise IntakeValidationError(f"utilization {u_val} outside v0.3 [0, 1200] support")

    if len(res.features) != 2:
        raise IntakeValidationError("v0.3 resource must have exactly 2 features")
    f0, f1 = res.features
    if (
        f0.key != PublicResourceFeatureKey.SERVICE_ROLE
        or f1.key != PublicResourceFeatureKey.TIER
        or (f0.value, f1.value) not in _ALLOWED_ROLE_TIER_PAIRS
    ):
        raise IntakeValidationError("v0.3 resource features must be ordered (service_role, tier)")


def validate_v03_profile_conformance(scenario: EngineScenario) -> None:
    """Enforce necessary v0.3 generator-profile constraints independently of digest checks.

    Note: Passing unindexed profile conformance does not establish exact deterministic
    reachability/membership in the 1000-candidate pool; indexed replay via a verified
    TrustedReleaseContext is required for exact membership claims.
    """
    if scenario.schema_version != "1.0.0":
        raise IntakeValidationError(f"Unsupported schema_version '{scenario.schema_version}'")

    env = scenario.observable_environment
    if _ENV_ID_V03_PATTERN.match(env.environment_id) is None:
        raise IntakeValidationError(
            f"environment_id '{env.environment_id}' does not match v0.3 'env-<32hex>' format"
        )
    if env.snapshot_version != 1:
        raise IntakeValidationError(f"snapshot_version must be 1, got {env.snapshot_version}")
    n = len(env.resources)
    if not (5 <= n <= 50):
        raise IntakeValidationError(f"Resource count {n} outside v0.3 random support [5, 50]")
    max_edges_for_n = min(98, 2 * n - 2)
    if len(env.dependencies) > max_edges_for_n:
        raise IntakeValidationError(
            f"Dependency count {len(env.dependencies)} exceeds v0.3 limit ({max_edges_for_n}) "
            f"for n={n}"
        )

    for idx, res in enumerate(env.resources):
        _validate_resource_v03(res, f"res-{idx:04d}")

    seen_edges: set[tuple[str, str, str]] = set()
    prev_edge: tuple[str, str, str] | None = None
    for dep in env.dependencies:
        if dep.relation_type != "depends_on":
            raise IntakeValidationError(f"Unsupported relation_type '{dep.relation_type}'")
        if dep.source_id == dep.target_id:
            raise IntakeValidationError(f"Self-loop rejected at '{dep.source_id}'")
        edge_key = (dep.source_id, dep.target_id, dep.relation_type)
        if edge_key in seen_edges:
            raise IntakeValidationError(f"Duplicate dependency edge {edge_key}")
        if prev_edge is not None and edge_key <= prev_edge:
            raise IntakeValidationError("Dependencies must be strictly sorted")
        seen_edges.add(edge_key)
        prev_edge = edge_key

    act = scenario.proposed_action
    target_res = next(r for r in env.resources if r.resource_id == act.target_resource_id)
    params = act.parameters
    if isinstance(params, StartServiceParams):
        if params.graceful_timeout_s not in _ALLOWED_START_TIMEOUTS:
            raise IntakeValidationError("START_SERVICE graceful_timeout_s outside v0.3 allowlist")
    elif isinstance(params, StopServiceParams):
        if params.drain_timeout_s not in _ALLOWED_STOP_DRAINS:
            raise IntakeValidationError("STOP_SERVICE drain_timeout_s outside v0.3 allowlist")
    elif isinstance(params, RestartServiceParams):
        pass
    elif isinstance(params, ScaleServiceParams):
        r = target_res.redundancy_count
        allowed_scale = {0, 1, r + 1, r + 2, max(0, r), 2 * (r + 1)}
        if params.target_replicas not in allowed_scale:
            raise IntakeValidationError(
                f"SCALE_SERVICE target_replicas {params.target_replicas} "
                f"not in {sorted(allowed_scale)}"
            )
    elif isinstance(params, UpdateConfigurationParams):
        if (
            params.config_key != "capacity_factor"
            or type(params.config_value) is not float
            or params.config_value not in _ALLOWED_CAPACITY_FACTORS
        ):
            raise IntakeValidationError(
                "UPDATE_CONFIGURATION outside v0.3 capacity_factor allowlist"
            )
    elif isinstance(params, DeleteServiceParams):
        pass
    else:  # pragma: no cover
        raise IntakeValidationError(f"Unsupported action parameters for {act.action_type}")

    sim = scenario.public_simulation_inputs
    if len(sim) != 3 or (
        (sim[0].key, sim[0].value),
        (sim[1].key, sim[1].value),
        (sim[2].key, sim[2].value),
    ) != (
        (PublicSimulationInputKey.ENABLE_CASCADING_CHECK, True),
        (PublicSimulationInputKey.SIMULATION_HORIZON_STEPS, 30),
        (PublicSimulationInputKey.TRAFFIC_PROFILE, "nominal"),
    ):
        raise IntakeValidationError("public_simulation_inputs do not match exact v0.3 constants")


def _validate_and_encode_scenario_primitives(
    primitive: dict[str, object],
) -> tuple[EngineScenario, bytes]:
    """Shared validation pipeline for both typed serialization and external intake.

    Sequence:
        1. Exact primitive preflight (depth, visits, strings, cycles, finite).
        2. Bounded canonical JSON encoding (<= MAX_RECORD_BYTES - 1).
        3. Source-contract validation (EngineScenario + CanonicalAction.action_digest).
        4. Approved v0.3 profile conformance (independent of digest checks).
        5. Canonical validated envelope (including required defaults) + scenario_id check.
        6. Bounded canonical serialization with single LF (<= MAX_RECORD_BYTES).
    """
    checked_primitive = preflight_primitive_record(primitive)
    bounded_json_bytes = canonical_encode_json(checked_primitive, max_bytes=MAX_RECORD_BYTES - 1)

    try:
        scenario = EngineScenario.model_validate_json(bounded_json_bytes)
    except ValidationError as exc:
        raise IntakeValidationError(f"EngineScenario validation failed: {exc}") from exc

    validate_v03_profile_conformance(scenario)

    canonical_envelope = _validated_scenario_to_envelope(scenario)
    expected_id = compute_scenario_id(canonical_envelope)
    if scenario.scenario_id != expected_id:
        raise IntakeValidationError(
            f"scenario_id mismatch: supplied {scenario.scenario_id}, expected {expected_id}"
        )

    full_canonical = {
        "scenario_id": scenario.scenario_id,
        **canonical_envelope,
    }
    record_bytes = canonical_encode_json(full_canonical, max_bytes=MAX_RECORD_BYTES - 1) + b"\n"
    return scenario, record_bytes


def serialize_scenario_record(scenario: EngineScenario) -> bytes:
    """Validate EngineScenario field-by-field without model_dump() and encode <= 1 MiB."""
    primitive = _scenario_to_bounded_primitives(scenario)
    _, record_bytes = _validate_and_encode_scenario_primitives(primitive)
    return record_bytes


def verify_external_scenario_record(
    raw: bytes | dict[str, object],
    *,
    release_context: TrustedReleaseContext | None = None,
    expected_index: int | None = None,
) -> EngineScenario:
    """Validate bounded external scenario, action digest, scenario_id, and v0.3 profile."""
    if isinstance(raw, BaseModel):
        raise IntakeValidationError("Unchecked Pydantic BaseModel instances are rejected at intake")
    if isinstance(raw, bytes):
        primitive = parse_bounded_json_record(raw)
    else:
        primitive = preflight_primitive_record(raw)

    scenario, record_bytes = _validate_and_encode_scenario_primitives(primitive)

    if expected_index is not None:
        if release_context is None:
            raise ScenarioGenerationError(
                "release_context is required for indexed membership verification"
            )
        verify_checked_release_context(release_context)
        expected_scenario = generate_public(release_context, expected_index)
        if record_bytes != serialize_scenario_record(expected_scenario):
            raise IntakeValidationError(
                f"External record canonical bytes do not match generated index {expected_index}"
            )

    return scenario


def _generate_pool_internal(
    *,
    seed: int,
    candidate_count: int,
    generator_version: str,
    profile_sha256: str,
    effective_config_sha256: str,
    foundation_checkpoint: str,
    python_version: str,
    lock_sha256: str,
    max_pool_bytes: int,
    max_manifest_bytes: int,
) -> PublicCandidatePool:
    scenarios: list[EngineScenario] = []
    seen_scenario_ids: set[str] = set()
    seen_env_ids: set[str] = set()
    chunks: list[bytes] = []
    total_bytes = 0

    for idx in range(candidate_count):
        scn = _generate_public_internal(seed=seed, index=idx, candidate_count=candidate_count)
        if scn.scenario_id in seen_scenario_ids:
            raise DuplicateCandidateError(f"Duplicate scenario_id generated: {scn.scenario_id}")
        env_id = scn.observable_environment.environment_id
        if env_id in seen_env_ids:
            raise DuplicateCandidateError(f"Duplicate environment_id generated: {env_id}")
        seen_scenario_ids.add(scn.scenario_id)
        seen_env_ids.add(env_id)

        rec_bytes = serialize_scenario_record(scn)
        total_bytes += len(rec_bytes)
        if total_bytes > max_pool_bytes:
            raise PoolBudgetError(
                f"Pool JSONL bytes ({total_bytes}) exceed limit ({max_pool_bytes})"
            )
        scenarios.append(scn)
        chunks.append(rec_bytes)

    jsonl_bytes = b"".join(chunks)
    dataset_sha256 = hashlib.sha256(jsonl_bytes).hexdigest()

    manifest: dict[str, object] = {
        "generator_version": generator_version,
        "profile_sha256": profile_sha256,
        "effective_config_sha256": effective_config_sha256,
        "foundation_checkpoint": foundation_checkpoint,
        "public_seed": seed,
        "candidate_count": len(scenarios),
        "public_dataset_sha256": dataset_sha256,
        "python_version": python_version,
        "lock_sha256": lock_sha256,
    }
    manifest_bytes = canonical_encode_json(manifest, max_bytes=max_manifest_bytes - 1) + b"\n"

    return PublicCandidatePool(
        scenarios=tuple(scenarios),
        jsonl_bytes=jsonl_bytes,
        manifest=manifest,
        manifest_bytes=manifest_bytes,
        public_dataset_sha256=dataset_sha256,
        manifest_sha256=hashlib.sha256(manifest_bytes).hexdigest(),
    )


def generate_pool(
    release_context: TrustedReleaseContext,
    *,
    max_pool_bytes: int = MAX_POOL_BYTES,
    max_manifest_bytes: int = MAX_MANIFEST_BYTES,
) -> PublicCandidatePool:
    """Generate the complete 1,000-candidate in-memory pool and canonical public manifest."""
    snap = verify_checked_release_context(release_context)
    if type(max_pool_bytes) is not int or not (1 <= max_pool_bytes <= MAX_POOL_BYTES):
        raise PoolBudgetError(
            f"max_pool_bytes must be an exact int in [1, {MAX_POOL_BYTES}], got {max_pool_bytes!r}"
        )
    if type(max_manifest_bytes) is not int or not (1 <= max_manifest_bytes <= MAX_MANIFEST_BYTES):
        raise PoolBudgetError(
            f"max_manifest_bytes must be an exact int in [1, {MAX_MANIFEST_BYTES}], "
            f"got {max_manifest_bytes!r}"
        )
    if snap.candidate_count != APPROVED_CANDIDATE_COUNT:
        raise ScenarioGenerationError("Approved release pool requires exactly 1000 candidates")

    return _generate_pool_internal(
        seed=snap.public_seed,
        candidate_count=snap.candidate_count,
        generator_version=snap.generator_version,
        profile_sha256=snap.profile_sha256,
        effective_config_sha256=snap.effective_config_sha256,
        foundation_checkpoint=snap.foundation_checkpoint,
        python_version=snap.python_version,
        lock_sha256=snap.lock_sha256,
        max_pool_bytes=max_pool_bytes,
        max_manifest_bytes=max_manifest_bytes,
    )
