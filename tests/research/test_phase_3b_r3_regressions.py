"""Phase 3B-R3 regression-first tests for B01-B03, T04/T09 max topology, and T05 scale matrix."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from pathlib import Path
from typing import TypeVar

import pytest

from safe_twin.contracts.actions import (
    CanonicalAction,
    InfraActionType,
    ScaleServiceParams,
    StartServiceParams,
    compute_action_digest,
)
from safe_twin.contracts.configuration import (
    EffectiveConfig,
    FidelitySettingsConfig,
)
from safe_twin.contracts.environment import (
    ObservableEnvironmentState,
    ObservableResource,
    PublicResourceFeature,
    PublicResourceFeatureKey,
    ResourceCriticality,
    ResourceState,
)
from safe_twin.contracts.scenarios import EngineScenario
from safe_twin_research.configuration import load_research_config, project_to_effective_config
from safe_twin_research.scenarios import (
    APPROVED_CHECKPOINT,
    APPROVED_EFFECTIVE_CONFIG_SHA256,
    APPROVED_GENERATOR_VERSION,
    APPROVED_LOCK_SHA256,
    APPROVED_PROFILE_PATH,
    APPROVED_PROFILE_SHA256,
    APPROVED_PYTHON_IMPLEMENTATION,
    APPROVED_PYTHON_VERSION,
    MAX_RECORD_BYTES,
    GeneratorProfileConfig,
    IntakeValidationError,
    PoolBudgetError,
    ReleaseBindingError,
    VerifiedReleaseSnapshot,
    authorize_phase_3b_release,
    canonical_encode_json,
    generate_pool,
    generate_public,
    generate_public_action,
    load_release_record,
    serialize_scenario_record,
    verify_external_scenario_record,
    verify_release_bindings,
)
from safe_twin_research.scenarios.rng import CounterStream

_RT = TypeVar("_RT")


class _SubInt(int):
    pass


class _SubStr(str):
    pass


class _EqualAny:
    def __init__(self, target: object) -> None:
        self._target = target

    def __eq__(self, other: object) -> bool:
        return other == self._target


def _ref_canonical_bytes(obj: object) -> bytes:
    def _norm(v: object) -> object:
        if isinstance(v, float):
            return 0.0 if v == 0.0 else v
        if isinstance(v, dict):
            return {str(k): _norm(val) for k, val in sorted(v.items(), key=lambda kv: str(kv[0]))}
        if isinstance(v, (list, tuple)):
            return [_norm(x) for x in v]
        return v

    return json.dumps(
        _norm(obj), sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")


@pytest.mark.unit
def test_r3_b01_snapshot_exact_member_types_and_values(repo_root: Path) -> None:
    """B01: Reject float/bool/subclasses/custom-eq/wrong-value on EVERY snapshot field."""
    ctx = authorize_phase_3b_release(repo_root.resolve())
    scn0 = generate_public(ctx, 0)
    raw0 = serialize_scenario_record(scn0)
    base_snap = ctx.snapshot

    bad_snapshots: list[VerifiedReleaseSnapshot] = [
        base_snap._replace(public_seed=42.0),  # type: ignore[arg-type]
        base_snap._replace(candidate_count=1000.0),  # type: ignore[arg-type]
        base_snap._replace(public_seed=_SubInt(42)),
        base_snap._replace(candidate_count=_SubInt(1000)),
        base_snap._replace(foundation_checkpoint=_SubStr(APPROVED_CHECKPOINT)),
        base_snap._replace(generator_version=_SubStr(APPROVED_GENERATOR_VERSION)),
        base_snap._replace(profile_path=_SubStr(APPROVED_PROFILE_PATH)),
        base_snap._replace(profile_sha256=_SubStr(APPROVED_PROFILE_SHA256)),
        base_snap._replace(effective_config_sha256=_SubStr(APPROVED_EFFECTIVE_CONFIG_SHA256)),
        base_snap._replace(lock_sha256=_SubStr(APPROVED_LOCK_SHA256)),
        base_snap._replace(python_implementation=_SubStr(APPROVED_PYTHON_IMPLEMENTATION)),
        base_snap._replace(python_version=_SubStr(APPROVED_PYTHON_VERSION)),
        base_snap._replace(approval_status=_SubStr("APPROVED_FOR_PHASE_3B_ONLY")),
        base_snap._replace(public_seed=_EqualAny(42)),  # type: ignore[arg-type]
        base_snap._replace(foundation_checkpoint=_EqualAny(APPROVED_CHECKPOINT)),  # type: ignore[arg-type]
        base_snap._replace(profile_sha256="0" * 64),
        base_snap._replace(effective_config_sha256="0" * 64),
        base_snap._replace(lock_sha256="0" * 64),
        base_snap._replace(python_implementation="PyPy"),
        base_snap._replace(python_version="3.11.17"),
        base_snap._replace(approval_status="REVOKED"),
    ]

    for bad_snap in bad_snapshots:
        altered = authorize_phase_3b_release(repo_root.resolve())
        altered._snapshot = bad_snap
        with pytest.raises(ReleaseBindingError):
            generate_public(altered, 0)
        with pytest.raises(ReleaseBindingError):
            generate_pool(altered)
        with pytest.raises(ReleaseBindingError):
            verify_external_scenario_record(raw0, release_context=altered, expected_index=0)


@pytest.mark.unit
def test_r3_b02_typed_serializer_enforces_profile_conformance(repo_root: Path) -> None:
    """B02: serialize_scenario_record must reject source-valid out-of-profile EngineScenario."""
    ctx = authorize_phase_3b_release(repo_root.resolve())
    scn0 = generate_public(ctx, 0)

    # 1. Valid source EngineScenario with out-of-profile environment_id ('env-custom-1')
    bad_env_id = "env-custom-1"
    bad_act = CanonicalAction(
        schema_version="1.0.0",
        action_type=scn0.proposed_action.action_type,
        target_resource_id=scn0.proposed_action.target_resource_id,
        environment_id=bad_env_id,
        parameters=scn0.proposed_action.parameters,
        action_digest=compute_action_digest(
            action_type=scn0.proposed_action.action_type,
            target_resource_id=scn0.proposed_action.target_resource_id,
            environment_id=bad_env_id,
            parameters=scn0.proposed_action.parameters,
            schema_version="1.0.0",
        ),
    )
    bad_env = ObservableEnvironmentState(
        schema_version="1.0.0",
        environment_id=bad_env_id,
        snapshot_version=1,
        resources=scn0.observable_environment.resources,
        dependencies=scn0.observable_environment.dependencies,
    )
    env_payload = {
        "schema_version": "1.0.0",
        "observable_environment": bad_env.model_dump(mode="json"),
        "proposed_action": bad_act.model_dump(mode="json"),
        "public_simulation_inputs": [
            s.model_dump(mode="json") for s in scn0.public_simulation_inputs
        ],
    }
    out_of_profile_scn = EngineScenario(
        schema_version="1.0.0",
        scenario_id=hashlib.sha256(_ref_canonical_bytes(env_payload)).hexdigest(),
        observable_environment=bad_env,
        proposed_action=bad_act,
        public_simulation_inputs=scn0.public_simulation_inputs,
    )
    with pytest.raises(IntakeValidationError, match=r"env-<32hex>"):
        serialize_scenario_record(out_of_profile_scn)

    # 2. Valid source EngineScenario with UNKNOWN state & out-of-allowlist action parameter
    res0_unknown = ObservableResource(
        resource_id="res-0000",
        resource_type="service",
        state=ResourceState.UNKNOWN,
        criticality=ResourceCriticality.LOW,
        capacity=100.0,
        current_load=50.0,
        redundancy_count=0,
        features=scn0.observable_environment.resources[0].features,
    )
    bad_start = StartServiceParams(graceful_timeout_s=12.5)
    bad_start_act = CanonicalAction(
        schema_version="1.0.0",
        action_type=InfraActionType.START_SERVICE,
        target_resource_id="res-0000",
        environment_id=scn0.observable_environment.environment_id,
        parameters=bad_start,
        action_digest=compute_action_digest(
            action_type=InfraActionType.START_SERVICE,
            target_resource_id="res-0000",
            environment_id=scn0.observable_environment.environment_id,
            parameters=bad_start,
            schema_version="1.0.0",
        ),
    )
    bad_env2 = ObservableEnvironmentState(
        schema_version="1.0.0",
        environment_id=scn0.observable_environment.environment_id,
        snapshot_version=1,
        resources=(res0_unknown, *scn0.observable_environment.resources[1:]),
        dependencies=scn0.observable_environment.dependencies,
    )
    env_payload2 = {
        "schema_version": "1.0.0",
        "observable_environment": bad_env2.model_dump(mode="json"),
        "proposed_action": bad_start_act.model_dump(mode="json"),
        "public_simulation_inputs": [
            s.model_dump(mode="json") for s in scn0.public_simulation_inputs
        ],
    }
    out_of_profile_scn2 = EngineScenario(
        schema_version="1.0.0",
        scenario_id=hashlib.sha256(_ref_canonical_bytes(env_payload2)).hexdigest(),
        observable_environment=bad_env2,
        proposed_action=bad_start_act,
        public_simulation_inputs=scn0.public_simulation_inputs,
    )
    with pytest.raises(IntakeValidationError, match=r"outside v0\.3 random support"):
        serialize_scenario_record(out_of_profile_scn2)


@pytest.mark.unit
def test_r3_b02_b03_effective_config_projection_bounds_before_recursive_validate(
    repo_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """B02/B03: Reject unchecked/oversized EffectiveConfig (e.g. enabled_tiers) pre-validate."""
    cfg_root = repo_root / "research" / "config"
    release = load_release_record(cfg_root / "phase_3b_release_record.yaml", cfg_root)
    research_cfg = load_research_config(cfg_root / "ground_truth.yaml", cfg_root)
    effective = project_to_effective_config(research_cfg)
    profile = GeneratorProfileConfig(
        profile_sha256=release.profile_sha256,
        effective_config_sha256=release.effective_config_sha256,
        lock_sha256=release.lock_sha256,
    )
    profile_bytes = (repo_root / release.profile_path).read_bytes()
    lock_bytes = (repo_root / "uv.lock").read_bytes()

    bad_fs = FidelitySettingsConfig.model_construct(
        enabled_tiers=["F0"] * 100,  # type: ignore[arg-type]
        f0_mode="structural_dependency_provisional",
        f1_mode="state_aware_propagation_provisional",
        f2_mode="probabilistic_budgeted_provisional",
    )
    bad_cfg = EffectiveConfig.model_construct(
        **{**effective.model_dump(mode="python"), "fidelity_settings": bad_fs}
    )

    # Sentinel: EffectiveConfig.model_validate must NOT be invoked for unchecked bad_fs!
    monkeypatch.setattr(
        EffectiveConfig,
        "model_validate",
        classmethod(
            lambda *_a, **_kw: (_ for _ in ()).throw(
                AssertionError("EffectiveConfig.model_validate must not run")
            )
        ),
    )
    with pytest.raises(ReleaseBindingError):
        verify_release_bindings(
            release_record=release,
            profile=profile,
            effective_config=bad_cfg,
            profile_bytes=profile_bytes,
            lock_bytes=lock_bytes,
        )


@pytest.mark.unit
def test_r3_b03_canonical_encode_json_rejects_none_and_oversized_limits() -> None:
    """B03: Public canonical_encode_json rejects max_bytes=None and > MAX_RECORD_BYTES."""
    with pytest.raises(PoolBudgetError):
        canonical_encode_json({"a": 1}, max_bytes=None)  # type: ignore[arg-type]
    with pytest.raises(PoolBudgetError):
        canonical_encode_json({"a": 1}, max_bytes=MAX_RECORD_BYTES + 1)
    with pytest.raises(PoolBudgetError):
        canonical_encode_json({"a": 1}, max_bytes=True)
    with pytest.raises(PoolBudgetError):
        canonical_encode_json({"a": 1}, max_bytes=0)


@pytest.mark.unit
def test_r3_b03_t06_omitted_defaultable_fields_canonical_policy(repo_root: Path) -> None:
    """B03/T06: Canonicalize validated defaults consistently; reject missing required/mismatched."""
    ctx = authorize_phase_3b_release(repo_root.resolve())
    scn0 = generate_public(ctx, 0)
    full_dict = json.loads(serialize_scenario_record(scn0).decode("utf-8"))

    # Omitting non-empty defaultable 'dependencies' changes envelope -> scenario_id mismatch
    omitted = dict(full_dict)
    omitted["observable_environment"] = dict(full_dict["observable_environment"])
    del omitted["observable_environment"]["dependencies"]
    with pytest.raises(IntakeValidationError, match="scenario_id mismatch"):
        verify_external_scenario_record(omitted)

    # Omitting defaultable 'schema_version' canonicalizes validated default "1.0.0" consistently
    omitted_sv = dict(full_dict)
    del omitted_sv["schema_version"]
    canonicalized = verify_external_scenario_record(omitted_sv)
    assert canonicalized == scn0
    assert serialize_scenario_record(canonicalized) == serialize_scenario_record(scn0)

    # Omitting required field raises IntakeValidationError (never raw KeyError)
    missing_req = dict(full_dict)
    del missing_req["observable_environment"]
    with pytest.raises(IntakeValidationError):
        verify_external_scenario_record(missing_req)


@pytest.mark.unit
def test_r3_t04_t09_generator_family_maximum_topology_98_edges(repo_root: Path) -> None:
    """T04/T09: 50 resources, 97 forward edges (2 per node, 1 for n-2) + 1 reverse = 98 edges."""
    ctx = authorize_phase_3b_release(repo_root.resolve())
    max_idx = next(
        idx
        for idx in range(1000)
        if CounterStream(seed=42, index=idx, domain="size").integer(5, 50) == 50
    )
    scn_max = generate_public(ctx, max_idx)
    max_dict = json.loads(serialize_scenario_record(scn_max).decode("utf-8"))

    # Construct 97 forward edges (i -> i+1, i -> i+2 for i=0..47; 48 -> 49) + reverse (1 -> 0)
    forward_edges: list[tuple[int, int]] = []
    for i in range(48):
        forward_edges.append((i, i + 1))
        forward_edges.append((i, i + 2))
    forward_edges.append((48, 49))
    assert len(forward_edges) == 97
    all_edges = [*forward_edges, (1, 0)]
    assert len(all_edges) == 98

    edge_dicts = sorted(
        [
            {
                "source_id": f"res-{u:04d}",
                "target_id": f"res-{v:04d}",
                "relation_type": "depends_on",
            }
            for u, v in all_edges
        ],
        key=lambda e: (e["source_id"], e["target_id"], e["relation_type"]),
    )
    joint_env = {
        "schema_version": "1.0.0",
        "observable_environment": {
            **max_dict["observable_environment"],
            "dependencies": edge_dicts,
        },
        "proposed_action": max_dict["proposed_action"],
        "public_simulation_inputs": max_dict["public_simulation_inputs"],
    }
    joint_rec = {
        "scenario_id": hashlib.sha256(_ref_canonical_bytes(joint_env)).hexdigest(),
        **joint_env,
    }
    validated = verify_external_scenario_record(joint_rec)
    assert len(validated.observable_environment.resources) == 50
    assert len(validated.observable_environment.dependencies) == 98
    # Verify reciprocal pair exists
    edge_pairs = {(e.source_id, e.target_id) for e in validated.observable_environment.dependencies}
    assert ("res-0000", "res-0001") in edge_pairs and ("res-0001", "res-0000") in edge_pairs


@pytest.mark.unit
def test_r3_t05_exhaustive_scale_parameter_matrix_all_r_and_states() -> None:
    """T05: Exhaustively cover reserve counts r=0,1,2,3,4 across all 3 target states."""
    expected_sets = {
        0: (0, 1, 2),
        1: (0, 1, 2, 3, 4),
        2: (0, 1, 2, 3, 4, 6),
        3: (0, 1, 3, 4, 5, 8),
        4: (0, 1, 4, 5, 6, 10),
    }

    class _SeqActionStream(CounterStream):
        def __init__(self, choices: list[int]) -> None:
            super().__init__(seed=42, index=0, domain="action")
            self._it = iter(choices)

        def choose(self, items: Sequence[_RT]) -> _RT:
            return items[next(self._it)]

    for state in (ResourceState.RUNNING, ResourceState.DEGRADED, ResourceState.STOPPED):
        for r_val, expected_choices in expected_sets.items():
            res = ObservableResource(
                resource_id="res-0000",
                resource_type="service",
                state=state,
                criticality=ResourceCriticality.HIGH,
                capacity=1000.0,
                current_load=400.0,
                redundancy_count=r_val,
                features=(
                    PublicResourceFeature(key=PublicResourceFeatureKey.SERVICE_ROLE, value="api"),
                    PublicResourceFeature(key=PublicResourceFeatureKey.TIER, value="core"),
                ),
            )
            observed: list[int] = []
            for s_idx, expected_rep in enumerate(expected_choices):
                act = generate_public_action(
                    resources=(res,),
                    environment_id="env-scale",
                    stream=_SeqActionStream([3, 0, s_idx]),
                )
                assert act.target_resource_id == "res-0000"
                assert isinstance(act.parameters, ScaleServiceParams)
                assert type(act.parameters.target_replicas) is int
                assert act.parameters.target_replicas == expected_rep
                observed.append(act.parameters.target_replicas)
            assert tuple(observed) == expected_choices
