"""Phase 3B-R4 targeted branch-coverage tests for serialization.py."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from safe_twin.contracts.actions import (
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
from safe_twin.contracts.environment import (
    ObservableEnvironmentState,
    ObservableResource,
    PublicDependencyEdge,
    PublicResourceFeature,
    PublicResourceFeatureKey,
    ResourceCriticality,
    ResourceState,
)
from safe_twin.contracts.scenarios import (
    EngineScenario,
    PublicSimulationInput,
    PublicSimulationInputKey,
)
from safe_twin_research.scenarios import (
    IntakeValidationError,
    authorize_phase_3b_release,
    generate_public,
    serialize_scenario_record,
    verify_external_scenario_record,
)


def _ref_bytes(obj: object) -> bytes:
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


def _recompute_id(rec: dict[str, object]) -> dict[str, object]:
    env = {
        "schema_version": rec["schema_version"],
        "observable_environment": rec["observable_environment"],
        "proposed_action": rec["proposed_action"],
        "public_simulation_inputs": rec["public_simulation_inputs"],
    }
    return {"scenario_id": hashlib.sha256(_ref_bytes(env)).hexdigest(), **env}


@pytest.mark.unit
def test_r4_serialization_unchecked_action_params_and_nested_models(repo_root: Path) -> None:
    """R4: Cover unchecked model_construct fixtures for all 6 action types & nested models."""
    ctx = authorize_phase_3b_release(repo_root.resolve())
    scn0 = generate_public(ctx, 0)
    env0 = scn0.observable_environment

    def _wrap_act(act: object) -> EngineScenario:
        return EngineScenario.model_construct(
            schema_version="1.0.0",
            scenario_id=scn0.scenario_id,
            observable_environment=env0,
            proposed_action=act,  # type: ignore[arg-type]
            public_simulation_inputs=scn0.public_simulation_inputs,
        )

    def _make_act(atype: InfraActionType, params: object) -> CanonicalAction:
        return CanonicalAction.model_construct(
            schema_version="1.0.0",
            action_type=atype,
            target_resource_id="res-0000",
            environment_id=env0.environment_id,
            parameters=params,  # type: ignore[arg-type]
            action_digest="a" * 64,
        )

    bad_params_cases = [
        (
            InfraActionType.START_SERVICE,
            StartServiceParams.model_construct(
                action_type=InfraActionType.STOP_SERVICE,  # type: ignore[arg-type]
                graceful_timeout_s=5.0,
            ),
        ),
        (
            InfraActionType.START_SERVICE,
            StartServiceParams.model_construct(
                action_type=InfraActionType.START_SERVICE, graceful_timeout_s=0.0
            ),
        ),
        (
            InfraActionType.STOP_SERVICE,
            StopServiceParams.model_construct(
                action_type=InfraActionType.STOP_SERVICE,
                force="no",  # type: ignore[arg-type]
                drain_timeout_s=1.0,
            ),
        ),
        (
            InfraActionType.RESTART_SERVICE,
            RestartServiceParams.model_construct(
                action_type=InfraActionType.RESTART_SERVICE,
                rolling="yes",  # type: ignore[arg-type]
            ),
        ),
        (
            InfraActionType.SCALE_SERVICE,
            ScaleServiceParams.model_construct(
                action_type=InfraActionType.START_SERVICE,  # type: ignore[arg-type]
                target_replicas=1,
            ),
        ),
        (
            InfraActionType.UPDATE_CONFIGURATION,
            UpdateConfigurationParams.model_construct(
                action_type=InfraActionType.START_SERVICE,  # type: ignore[arg-type]
                config_key="capacity_factor",
                config_value=1.0,
            ),
        ),
        (
            InfraActionType.UPDATE_CONFIGURATION,
            UpdateConfigurationParams.model_construct(
                action_type=InfraActionType.UPDATE_CONFIGURATION,
                config_key="capacity_factor",
                config_value=float("nan"),
            ),
        ),
        (
            InfraActionType.UPDATE_CONFIGURATION,
            UpdateConfigurationParams.model_construct(
                action_type=InfraActionType.UPDATE_CONFIGURATION,
                config_key="capacity_factor",
                config_value="x" * 1025,
            ),
        ),
        (
            InfraActionType.UPDATE_CONFIGURATION,
            UpdateConfigurationParams.model_construct(
                action_type=InfraActionType.UPDATE_CONFIGURATION,
                config_key="capacity_factor",
                config_value=[1, 2],  # type: ignore[arg-type]
            ),
        ),
        (
            InfraActionType.DELETE_SERVICE,
            DeleteServiceParams.model_construct(
                action_type=InfraActionType.DELETE_SERVICE,
                confirm_cascade="yes",  # type: ignore[arg-type]
            ),
        ),
        (InfraActionType.START_SERVICE, object()),
    ]
    for atype, params in bad_params_cases:
        with pytest.raises(IntakeValidationError):
            serialize_scenario_record(_wrap_act(_make_act(atype, params)))

    with pytest.raises(IntakeValidationError):
        serialize_scenario_record("not-a-scenario")  # type: ignore[arg-type]
    with pytest.raises(IntakeValidationError):
        serialize_scenario_record(_wrap_act("not-an-action"))

    bad_feat_res = ObservableResource.model_construct(
        resource_id="res-0000",
        resource_type="service",
        state=ResourceState.RUNNING,
        criticality=ResourceCriticality.LOW,
        capacity=100.0,
        current_load=50.0,
        redundancy_count=0,
        features=("bad-feat",),  # type: ignore[arg-type]
    )
    bad_env_feat = ObservableEnvironmentState.model_construct(
        schema_version="1.0.0",
        environment_id=env0.environment_id,
        snapshot_version=1,
        resources=(bad_feat_res,),
        dependencies=(),
    )
    with pytest.raises(IntakeValidationError, match="unchecked feature"):
        serialize_scenario_record(
            EngineScenario.model_construct(
                schema_version="1.0.0",
                scenario_id=scn0.scenario_id,
                observable_environment=bad_env_feat,
                proposed_action=scn0.proposed_action,
                public_simulation_inputs=scn0.public_simulation_inputs,
            )
        )

    bad_env_edge = ObservableEnvironmentState.model_construct(
        schema_version="1.0.0",
        environment_id=env0.environment_id,
        snapshot_version=1,
        resources=env0.resources,
        dependencies=("bad-edge",),  # type: ignore[arg-type]
    )
    with pytest.raises(IntakeValidationError, match="unchecked edge"):
        serialize_scenario_record(
            EngineScenario.model_construct(
                schema_version="1.0.0",
                scenario_id=scn0.scenario_id,
                observable_environment=bad_env_edge,
                proposed_action=scn0.proposed_action,
                public_simulation_inputs=scn0.public_simulation_inputs,
            )
        )

    bad_sim_cases: list[object] = [
        ("bad",),
        (
            PublicSimulationInput.model_construct(
                key=PublicSimulationInputKey.TRAFFIC_PROFILE, value="x" * 65
            ),
        ),
        (
            PublicSimulationInput.model_construct(
                key=PublicSimulationInputKey.TRAFFIC_PROFILE,
                value=1.5,  # type: ignore[arg-type]
            ),
        ),
        [scn0.public_simulation_inputs[0]],
    ]
    for bad_sim in bad_sim_cases:
        with pytest.raises(IntakeValidationError):
            serialize_scenario_record(
                EngineScenario.model_construct(
                    schema_version="1.0.0",
                    scenario_id=scn0.scenario_id,
                    observable_environment=env0,
                    proposed_action=scn0.proposed_action,
                    public_simulation_inputs=bad_sim,  # type: ignore[arg-type]
                )
            )


@pytest.mark.unit
def test_r4_serialization_all_profile_violations_with_valid_digests(repo_root: Path) -> None:
    """R4: Test every v0.3 profile rule independently of digests on source-valid records."""
    ctx = authorize_phase_3b_release(repo_root.resolve())
    scn0 = generate_public(ctx, 0)
    base = json.loads(serialize_scenario_record(scn0).decode("utf-8"))

    def _check_rejects(mutated: dict[str, object], match_pat: str) -> None:
        rec = _recompute_id(mutated)
        with pytest.raises(IntakeValidationError, match=match_pat):
            verify_external_scenario_record(rec)

    m = json.loads(json.dumps(base))
    m["observable_environment"]["snapshot_version"] = 2
    _check_rejects(m, "snapshot_version")

    m = json.loads(json.dumps(base))
    m["observable_environment"]["resources"] = m["observable_environment"]["resources"][:4]
    m["observable_environment"]["dependencies"] = []
    res0_id = m["observable_environment"]["resources"][0]["resource_id"]
    params_obj = scn0.proposed_action.parameters
    m["proposed_action"]["target_resource_id"] = res0_id
    m["proposed_action"]["action_digest"] = compute_action_digest(
        action_type=scn0.proposed_action.action_type,
        target_resource_id=res0_id,
        environment_id=scn0.observable_environment.environment_id,
        parameters=params_obj,
        schema_version="1.0.0",
    )
    _check_rejects(m, r"outside v0\.3 random support")

    m = json.loads(json.dumps(base))
    m["observable_environment"]["resources"][0]["resource_id"] = "res-9999"
    m["observable_environment"]["dependencies"] = []
    m["proposed_action"]["target_resource_id"] = "res-9999"
    m["proposed_action"]["action_digest"] = compute_action_digest(
        action_type=scn0.proposed_action.action_type,
        target_resource_id="res-9999",
        environment_id=scn0.observable_environment.environment_id,
        parameters=params_obj,
        schema_version="1.0.0",
    )
    _check_rejects(m, "contiguous sorted resource_id")

    for field, val, pat in (
        ("resource_type", "database", "resource_type"),
        ("redundancy_count", 5, "redundancy_count"),
        ("capacity", 100.5, "integer-valued float"),
        ("capacity", 1005.0, "discrete grid"),
        ("current_load", 100.1234, r"C\*u/1000 grid"),
    ):
        m = json.loads(json.dumps(base))
        m["observable_environment"]["resources"][0][field] = val
        _check_rejects(m, pat)

    m = json.loads(json.dumps(base))
    m["observable_environment"]["resources"][0]["capacity"] = 100.0
    m["observable_environment"]["resources"][0]["current_load"] = 1201.0
    _check_rejects(m, "utilization")

    m = json.loads(json.dumps(base))
    m["observable_environment"]["resources"][0]["features"] = [
        {"key": "service_role", "value": "api"}
    ]
    _check_rejects(m, "exactly 2 features")

    m = json.loads(json.dumps(base))
    m["observable_environment"]["resources"][0]["features"] = [
        {"key": "service_role", "value": "api"},
        {"key": "tier", "value": "batch"},
    ]
    _check_rejects(m, r"ordered \(service_role, tier\)")

    m = json.loads(json.dumps(base))
    m["observable_environment"]["dependencies"] = [
        {"source_id": "res-0000", "target_id": "res-0001", "relation_type": "reads_from"}
    ]
    _check_rejects(m, "relation_type")

    m = json.loads(json.dumps(base))
    m["observable_environment"]["dependencies"] = [
        {"source_id": "res-0000", "target_id": "res-0000", "relation_type": "depends_on"}
    ]
    _check_rejects(m, "Self-loop")

    m = json.loads(json.dumps(base))
    m["observable_environment"]["dependencies"] = [
        {"source_id": "res-0001", "target_id": "res-0002", "relation_type": "depends_on"},
        {"source_id": "res-0000", "target_id": "res-0001", "relation_type": "depends_on"},
    ]
    _check_rejects(m, "strictly sorted")

    env_id = scn0.observable_environment.environment_id
    for p_obj, pat in (
        (StartServiceParams(graceful_timeout_s=12.5), "START_SERVICE"),
        (StopServiceParams(force=False, drain_timeout_s=12.5), "STOP_SERVICE"),
        (ScaleServiceParams(target_replicas=999), "SCALE_SERVICE"),
        (
            UpdateConfigurationParams(config_key="other_key", config_value=1.0),
            "UPDATE_CONFIGURATION",
        ),
        (
            UpdateConfigurationParams(config_key="capacity_factor", config_value=2.0),
            "UPDATE_CONFIGURATION",
        ),
    ):
        m = json.loads(json.dumps(base))
        m["proposed_action"] = {
            "schema_version": "1.0.0",
            "action_type": p_obj.action_type.value,
            "target_resource_id": "res-0000",
            "environment_id": env_id,
            "parameters": p_obj.model_dump(mode="json"),
            "action_digest": compute_action_digest(
                action_type=p_obj.action_type,
                target_resource_id="res-0000",
                environment_id=env_id,
                parameters=p_obj,
                schema_version="1.0.0",
            ),
        }
        _check_rejects(m, pat)

    m = json.loads(json.dumps(base))
    m["public_simulation_inputs"][2]["value"] = "peak"
    _check_rejects(m, "public_simulation_inputs")

    with pytest.raises(IntakeValidationError, match="do not match generated index 1"):
        verify_external_scenario_record(
            serialize_scenario_record(scn0), release_context=ctx, expected_index=1
        )
    assert isinstance(
        PublicDependencyEdge(
            source_id="res-0000", target_id="res-0001", relation_type="depends_on"
        ),
        PublicDependencyEdge,
    )
    assert isinstance(
        PublicResourceFeature(key=PublicResourceFeatureKey.TIER, value="core"),
        PublicResourceFeature,
    )
