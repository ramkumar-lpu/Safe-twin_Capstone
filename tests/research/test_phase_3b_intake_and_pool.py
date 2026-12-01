"""Phase 3B-R1 B01-B04, T01, T07, T09, T10 & T11 trust, intake, and pool tests."""

from __future__ import annotations

import hashlib
import json
import platform
from collections import Counter
from pathlib import Path

import pytest

from safe_twin.contracts._common import FORBIDDEN_RESEARCH_KEYS
from safe_twin.contracts.actions import CanonicalAction, InfraActionType, compute_action_digest
from safe_twin.contracts.configuration import EffectiveConfig
from safe_twin.contracts.environment import ResourceState
from safe_twin.contracts.scenarios import EngineScenario
from safe_twin_research.configuration import load_research_config, project_to_effective_config
from safe_twin_research.scenarios import (
    APPROVED_CHECKPOINT,
    APPROVED_EFFECTIVE_CONFIG_SHA256,
    APPROVED_GENERATOR_VERSION,
    APPROVED_LOCK_SHA256,
    APPROVED_PROFILE_PATH,
    APPROVED_PROFILE_SHA256,
    MAX_MANIFEST_BYTES,
    MAX_POOL_BYTES,
    MAX_RECORD_BYTES,
    MAX_RECORD_VISITS,
    DuplicateCandidateError,
    GeneratorProfileConfig,
    IntakeValidationError,
    Phase3BReleaseRecord,
    PoolBudgetError,
    ReleaseBindingError,
    ScenarioGenerationError,
    TrustedReleaseContext,
    authorize_phase_3b_release,
    canonical_encode_json,
    generate_pool,
    generate_public,
    load_release_record,
    parse_bounded_json_record,
    preflight_primitive_record,
    serialize_scenario_record,
    verify_external_scenario_record,
    verify_release_bindings,
)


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


def _load_raw_bindings(
    repo_root: Path,
) -> tuple[Phase3BReleaseRecord, GeneratorProfileConfig, EffectiveConfig, bytes, bytes]:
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
    return release, profile, effective, profile_bytes, lock_bytes


@pytest.mark.unit
def test_b01_trusted_release_boundary_and_adversarial_bypasses(
    repo_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """B01/T09: Reject counterfeit records, changed bindings, wrong runtime, and bypasses."""
    release, profile, effective, profile_bytes, lock_bytes = _load_raw_bindings(repo_root)
    verify_release_bindings(
        release_record=release,
        profile=profile,
        effective_config=effective,
        profile_bytes=profile_bytes,
        lock_bytes=lock_bytes,
    )

    # 1. Counterfeit release record with mutually matching attacker hashes
    fake_profile_bytes = b"# fake spec\n"
    fake_lock_bytes = b"# fake lock\n"
    fake_profile_sha = hashlib.sha256(fake_profile_bytes).hexdigest()
    fake_lock_sha = hashlib.sha256(fake_lock_bytes).hexdigest()
    fake_release = Phase3BReleaseRecord(
        foundation_checkpoint=APPROVED_CHECKPOINT,
        generator_version=APPROVED_GENERATOR_VERSION,
        profile_path=APPROVED_PROFILE_PATH,
        profile_sha256=fake_profile_sha,
        effective_config_sha256=APPROVED_EFFECTIVE_CONFIG_SHA256,
        lock_sha256=fake_lock_sha,
        python_implementation="CPython",
        python_version="3.11.18",
        public_seed=42,
        candidate_count=1000,
        approval_status="APPROVED_FOR_PHASE_3B_ONLY",
    )
    fake_profile = GeneratorProfileConfig(
        profile_sha256=fake_profile_sha,
        effective_config_sha256=APPROVED_EFFECTIVE_CONFIG_SHA256,
        lock_sha256=fake_lock_sha,
    )
    with pytest.raises(ReleaseBindingError, match="does not match approved digest"):
        verify_release_bindings(
            release_record=fake_release,
            profile=fake_profile,
            effective_config=effective,
            profile_bytes=fake_profile_bytes,
            lock_bytes=fake_lock_bytes,
        )

    # 2. Changed checkpoint, profile_path, seed, candidate_count != 1000
    for bad_field, bad_val in (
        ("foundation_checkpoint", "0" * 40),
        ("profile_path", "docs/OTHER.md"),
        ("public_seed", 99),
        ("candidate_count", 2),
    ):
        bad_rel = Phase3BReleaseRecord.model_validate({**release.model_dump(), bad_field: bad_val})
        with pytest.raises(ReleaseBindingError):
            verify_release_bindings(
                release_record=bad_rel,
                profile=profile,
                effective_config=effective,
                profile_bytes=profile_bytes,
                lock_bytes=lock_bytes,
            )

    # 3. Wrong profile_bytes, lock_bytes, or EffectiveConfig
    with pytest.raises(ReleaseBindingError, match="Profile SHA-256 mismatch"):
        verify_release_bindings(
            release_record=release,
            profile=profile,
            effective_config=effective,
            profile_bytes=profile_bytes + b"x",
            lock_bytes=lock_bytes,
        )
    with pytest.raises(ReleaseBindingError, match="Lockfile SHA-256 mismatch"):
        verify_release_bindings(
            release_record=release,
            profile=profile,
            effective_config=effective,
            profile_bytes=profile_bytes,
            lock_bytes=lock_bytes + b"x",
        )
    wrong_seed_cfg = EffectiveConfig.model_validate(
        {
            **effective.model_dump(mode="python"),
            "reproducibility": {"random_seed": 7, "deterministic_mode": True},
            "hashes": None,
        }
    )
    with pytest.raises(ReleaseBindingError, match="random_seed"):
        verify_release_bindings(
            release_record=release,
            profile=profile,
            effective_config=wrong_seed_cfg,
            profile_bytes=profile_bytes,
            lock_bytes=lock_bytes,
        )

    # 4. Unchecked model_construct release/profile/config rejected before dumping
    unchecked_rel = Phase3BReleaseRecord.model_construct(
        **{**release.model_dump(), "candidate_count": 2}
    )
    with pytest.raises(ReleaseBindingError):
        verify_release_bindings(
            release_record=unchecked_rel,
            profile=profile,
            effective_config=effective,
            profile_bytes=profile_bytes,
            lock_bytes=lock_bytes,
        )
    unchecked_cfg = EffectiveConfig.model_construct(
        **{**effective.model_dump(mode="python"), "environment_model": {"bad": 1}}
    )
    with pytest.raises(ReleaseBindingError, match="unchecked nested types"):
        verify_release_bindings(
            release_record=release,
            profile=profile,
            effective_config=unchecked_cfg,
            profile_bytes=profile_bytes,
            lock_bytes=lock_bytes,
        )

    # 5. Wrong runtime rejected
    monkeypatch.setattr(platform, "python_version", lambda: "3.12.0")
    with pytest.raises(ReleaseBindingError, match="Runtime mismatch"):
        verify_release_bindings(
            release_record=release,
            profile=profile,
            effective_config=effective,
            profile_bytes=profile_bytes,
            lock_bytes=lock_bytes,
        )
    monkeypatch.undo()

    # 6. Single-candidate & indexed verification bypass attempts rejected
    ctx = authorize_phase_3b_release(repo_root.resolve())
    with pytest.raises(ReleaseBindingError, match="authorize_phase_3b_release"):
        TrustedReleaseContext(
            token=object(),
            snapshot=ctx.snapshot,
        )
    with pytest.raises(ReleaseBindingError):
        generate_public("not-a-context", 0)  # type: ignore[arg-type]

    scn0 = generate_public(ctx, 0)
    raw0 = serialize_scenario_record(scn0)
    with pytest.raises(ScenarioGenerationError, match="release_context is required"):
        verify_external_scenario_record(raw0, expected_index=0)

    # 7. B01: Post-authorization context tampering rejected across all supported entry points
    for tampered_snap in (
        ctx.snapshot._replace(public_seed=99),
        ctx.snapshot._replace(candidate_count=2),
        ctx.snapshot._replace(generator_version="tampered-v0.3"),
        "not-a-snapshot",
    ):
        altered_ctx = authorize_phase_3b_release(repo_root.resolve())
        altered_ctx._snapshot = tampered_snap  # type: ignore[assignment]
        with pytest.raises(ReleaseBindingError):
            generate_public(altered_ctx, 0)
        with pytest.raises(ReleaseBindingError):
            generate_pool(altered_ctx)
        with pytest.raises(ReleaseBindingError):
            verify_external_scenario_record(raw0, release_context=altered_ctx, expected_index=0)

    # Unchecked TrustedReleaseContext.__new__ without _AUTHORIZATION_TOKEN rejected
    forged_ctx = TrustedReleaseContext.__new__(TrustedReleaseContext)
    forged_ctx._token = object()
    forged_ctx._snapshot = ctx.snapshot
    with pytest.raises(ReleaseBindingError, match="capability token"):
        generate_public(forged_ctx, 0)


@pytest.mark.unit
def test_b02_external_profile_validation_and_unchecked_rejection(
    repo_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """B02/T06/T09: Reject unchecked models pre-dump and self-consistent out-of-profile records."""
    ctx = authorize_phase_3b_release(repo_root.resolve())
    scn0 = generate_public(ctx, 0)

    # Reject unchecked EngineScenario, nested resources, action params, cardinalities,
    # non-finite floats, and oversized scalars BEFORE model_dump() is ever invoked.
    from pydantic import BaseModel

    from safe_twin.contracts.actions import ScaleServiceParams
    from safe_twin.contracts.environment import (
        ObservableEnvironmentState,
        ObservableResource,
        PublicDependencyEdge,
        PublicResourceFeature,
        PublicResourceFeatureKey,
        ResourceCriticality,
    )

    monkeypatch.setattr(
        BaseModel,
        "model_dump",
        lambda *_a, **_kw: (_ for _ in ()).throw(AssertionError("model_dump must not run")),
    )
    unchecked_scn = EngineScenario.model_construct(
        schema_version="1.0.0",
        scenario_id="a" * 64,
        observable_environment={"not": "a model"},  # type: ignore[arg-type]
        proposed_action=scn0.proposed_action,
        public_simulation_inputs=scn0.public_simulation_inputs,
    )
    with pytest.raises(IntakeValidationError, match="unchecked observable_environment"):
        serialize_scenario_record(unchecked_scn)
    with pytest.raises(IntakeValidationError, match="Unchecked Pydantic BaseModel"):
        verify_external_scenario_record(unchecked_scn)  # type: ignore[arg-type]

    bad_res = ObservableResource.model_construct(
        resource_id="res-0000",
        resource_type="service",
        state=ResourceState.RUNNING,
        criticality=ResourceCriticality.LOW,
        capacity=float("nan"),
        current_load=0.0,
        redundancy_count=0,
        features=(),
    )
    bad_env = ObservableEnvironmentState.model_construct(
        schema_version="1.0.0",
        environment_id=scn0.observable_environment.environment_id,
        snapshot_version=1,
        resources=(bad_res,),
        dependencies=(),
    )
    scn_bad_res = EngineScenario.model_construct(
        schema_version="1.0.0",
        scenario_id=scn0.scenario_id,
        observable_environment=bad_env,
        proposed_action=scn0.proposed_action,
        public_simulation_inputs=scn0.public_simulation_inputs,
    )
    with pytest.raises(IntakeValidationError, match="finite float"):
        serialize_scenario_record(scn_bad_res)

    bad_scale = ScaleServiceParams.model_construct(
        action_type=InfraActionType.SCALE_SERVICE, target_replicas=5000
    )
    bad_act = CanonicalAction.model_construct(
        schema_version="1.0.0",
        action_type=InfraActionType.SCALE_SERVICE,
        target_resource_id="res-0000",
        environment_id=scn0.observable_environment.environment_id,
        parameters=bad_scale,
        action_digest="a" * 64,
    )
    scn_bad_act = EngineScenario.model_construct(
        schema_version="1.0.0",
        scenario_id=scn0.scenario_id,
        observable_environment=scn0.observable_environment,
        proposed_action=bad_act,
        public_simulation_inputs=scn0.public_simulation_inputs,
    )
    with pytest.raises(IntakeValidationError, match="target_replicas"):
        serialize_scenario_record(scn_bad_act)

    # Excessive cardinalities (501 resources, 5 features, 2001 edges) & oversized scalar rejected
    too_many_res = EngineScenario.model_construct(
        schema_version="1.0.0",
        scenario_id=scn0.scenario_id,
        observable_environment=ObservableEnvironmentState.model_construct(
            schema_version="1.0.0",
            environment_id=scn0.observable_environment.environment_id,
            snapshot_version=1,
            resources=(scn0.observable_environment.resources[0],) * 501,
            dependencies=(),
        ),
        proposed_action=scn0.proposed_action,
        public_simulation_inputs=scn0.public_simulation_inputs,
    )
    with pytest.raises(IntakeValidationError, match="MAX_RESOURCES_PER_ENV"):
        serialize_scenario_record(too_many_res)

    too_many_feats_res = ObservableResource.model_construct(
        resource_id="res-0000",
        resource_type="service",
        state=ResourceState.RUNNING,
        criticality=ResourceCriticality.LOW,
        capacity=100.0,
        current_load=50.0,
        redundancy_count=0,
        features=(PublicResourceFeature(key=PublicResourceFeatureKey.SERVICE_ROLE, value="api"),)
        * 5,
    )
    too_many_feats_scn = EngineScenario.model_construct(
        schema_version="1.0.0",
        scenario_id=scn0.scenario_id,
        observable_environment=ObservableEnvironmentState.model_construct(
            schema_version="1.0.0",
            environment_id=scn0.observable_environment.environment_id,
            snapshot_version=1,
            resources=(too_many_feats_res,),
            dependencies=(),
        ),
        proposed_action=scn0.proposed_action,
        public_simulation_inputs=scn0.public_simulation_inputs,
    )
    with pytest.raises(IntakeValidationError, match="MAX_FEATURES_PER_RESOURCE"):
        serialize_scenario_record(too_many_feats_scn)

    too_many_edges_scn = EngineScenario.model_construct(
        schema_version="1.0.0",
        scenario_id=scn0.scenario_id,
        observable_environment=ObservableEnvironmentState.model_construct(
            schema_version="1.0.0",
            environment_id=scn0.observable_environment.environment_id,
            snapshot_version=1,
            resources=scn0.observable_environment.resources,
            dependencies=(
                PublicDependencyEdge(
                    source_id="res-0000", target_id="res-0001", relation_type="depends_on"
                ),
            )
            * 2001,
        ),
        proposed_action=scn0.proposed_action,
        public_simulation_inputs=scn0.public_simulation_inputs,
    )
    with pytest.raises(IntakeValidationError, match="MAX_DEPENDENCIES_PER_ENV"):
        serialize_scenario_record(too_many_edges_scn)

    oversized_id_res = ObservableResource.model_construct(
        resource_id="r" * 200,
        resource_type="service",
        state=ResourceState.RUNNING,
        criticality=ResourceCriticality.LOW,
        capacity=100.0,
        current_load=50.0,
        redundancy_count=0,
        features=(),
    )
    oversized_scn = EngineScenario.model_construct(
        schema_version="1.0.0",
        scenario_id=scn0.scenario_id,
        observable_environment=ObservableEnvironmentState.model_construct(
            schema_version="1.0.0",
            environment_id=scn0.observable_environment.environment_id,
            snapshot_version=1,
            resources=(oversized_id_res,),
            dependencies=(),
        ),
        proposed_action=scn0.proposed_action,
        public_simulation_inputs=scn0.public_simulation_inputs,
    )
    with pytest.raises(IntakeValidationError, match="<= 128 chars"):
        serialize_scenario_record(oversized_scn)
    monkeypatch.undo()

    # Self-consistent out-of-profile record (valid action_digest & scenario_id, bad profile)
    base_dict = json.loads(serialize_scenario_record(scn0).decode("utf-8"))
    # Modify state to 'unknown' (valid in EngineScenario, outside v0.3 profile) and recompute ID
    out_of_profile = dict(base_dict)
    out_of_profile["observable_environment"] = dict(base_dict["observable_environment"])
    res0 = dict(base_dict["observable_environment"]["resources"][0])
    res0["state"] = ResourceState.UNKNOWN.value
    out_of_profile["observable_environment"]["resources"] = [
        res0,
        *base_dict["observable_environment"]["resources"][1:],
    ]
    envelope = {
        "schema_version": out_of_profile["schema_version"],
        "observable_environment": out_of_profile["observable_environment"],
        "proposed_action": out_of_profile["proposed_action"],
        "public_simulation_inputs": out_of_profile["public_simulation_inputs"],
    }
    out_of_profile["scenario_id"] = hashlib.sha256(_ref_canonical_bytes(envelope)).hexdigest()
    with pytest.raises(IntakeValidationError, match=r"outside v0\.3 random support"):
        verify_external_scenario_record(out_of_profile)

    # Out-of-profile environment_id (valid SAFE_IDENTIFIER_PATTERN, invalid v0.3 env-<32hex>)
    bad_env_id = "env-custom-1"
    bad_env_act = dict(base_dict["proposed_action"])
    bad_env_act["environment_id"] = bad_env_id
    bad_env_act["action_digest"] = hashlib.sha256(
        _ref_canonical_bytes(
            {
                "action_type": bad_env_act["action_type"],
                "environment_id": bad_env_id,
                "parameters": bad_env_act["parameters"],
                "schema_version": "1.0.0",
                "target_resource_id": bad_env_act["target_resource_id"],
            }
        )
    ).hexdigest()
    bad_env_rec = {
        "schema_version": "1.0.0",
        "observable_environment": {
            **base_dict["observable_environment"],
            "environment_id": bad_env_id,
        },
        "proposed_action": bad_env_act,
        "public_simulation_inputs": base_dict["public_simulation_inputs"],
    }
    bad_env_rec["scenario_id"] = hashlib.sha256(_ref_canonical_bytes(bad_env_rec)).hexdigest()
    with pytest.raises(IntakeValidationError, match=r"env-<32hex>"):
        verify_external_scenario_record(bad_env_rec)

    # Small graph with 5 nodes and 9 edges (< 98, but > 2*5 - 2 = 8) rejected
    idx_5 = next(
        i for i in range(1000) if len(generate_public(ctx, i).observable_environment.resources) == 5
    )
    rec_5 = json.loads(serialize_scenario_record(generate_public(ctx, idx_5)).decode("utf-8"))
    nine_edges = sorted(
        [
            {
                "source_id": f"res-{u:04d}",
                "target_id": f"res-{v:04d}",
                "relation_type": "depends_on",
            }
            for u, v in [(0, 1), (0, 2), (0, 3), (0, 4), (1, 2), (1, 3), (1, 4), (2, 3), (2, 4)]
        ],
        key=lambda e: (e["source_id"], e["target_id"], e["relation_type"]),
    )
    over_edge_rec = {
        "schema_version": "1.0.0",
        "observable_environment": {**rec_5["observable_environment"], "dependencies": nine_edges},
        "proposed_action": rec_5["proposed_action"],
        "public_simulation_inputs": rec_5["public_simulation_inputs"],
    }
    over_edge_rec["scenario_id"] = hashlib.sha256(_ref_canonical_bytes(over_edge_rec)).hexdigest()
    with pytest.raises(IntakeValidationError, match=r"exceeds v0\.3 limit \(8\) for n=5"):
        verify_external_scenario_record(over_edge_rec)

    # Action-digest tampering at external intake rejected without replacement
    tampered_act = dict(base_dict)
    tampered_act["proposed_action"] = {
        **base_dict["proposed_action"],
        "action_digest": "f" * 64,
    }
    tampered_env = {
        "schema_version": tampered_act["schema_version"],
        "observable_environment": tampered_act["observable_environment"],
        "proposed_action": tampered_act["proposed_action"],
        "public_simulation_inputs": tampered_act["public_simulation_inputs"],
    }
    tampered_act["scenario_id"] = hashlib.sha256(_ref_canonical_bytes(tampered_env)).hexdigest()
    with pytest.raises(IntakeValidationError, match="action_digest"):
        verify_external_scenario_record(tampered_act)

    # Verify authentic record with expected_index succeeds
    verified = verify_external_scenario_record(
        serialize_scenario_record(scn0), release_context=ctx, expected_index=0
    )
    assert verified == scn0


@pytest.mark.unit
def test_b03_hard_bounds_escaped_trees_unicode_and_limits(repo_root: Path) -> None:
    """B03/T09: Non-overridable caps, escaped byte expansion, lone surrogates, and max valid."""
    ctx = authorize_phase_3b_release(repo_root.resolve())

    # Escaped primitive tree exceeding encoded limit (control char '\x01' -> '\u0001' 6x)
    # 180 strings * 1000 '\x01' chars: raw char len < 200KB, escaped JSON > 1 MiB
    expanding_tree = {"items": ["\x01" * 1000 for _ in range(180)]}
    with pytest.raises(PoolBudgetError, match="exceeds maximum byte limit"):
        canonical_encode_json(expanding_tree, max_bytes=MAX_RECORD_BYTES - 1)

    # Lone surrogate handled with typed IntakeValidationError
    with pytest.raises(IntakeValidationError, match="lone surrogate"):
        preflight_primitive_record({"bad": "\ud800"})
    with pytest.raises(IntakeValidationError, match="lone surrogate"):
        canonical_encode_json({"bad": "\ud800"})

    # Duplicate key, NaN, bad UTF-8, depth > 32, numeric > 128, int out of range, cycle, visit cap
    with pytest.raises(IntakeValidationError, match="Duplicate JSON"):
        parse_bounded_json_record(b'{"a":1,"a":2}')
    with pytest.raises(IntakeValidationError, match="Non-JSON numeric"):
        parse_bounded_json_record(b'{"a":NaN}')
    with pytest.raises(IntakeValidationError, match="Invalid UTF-8"):
        parse_bounded_json_record(b"\xff\xfe")
    with pytest.raises(IntakeValidationError, match="depth"):
        parse_bounded_json_record((b'{"a":' * 33) + b"1" + (b"}" * 33))
    with pytest.raises(IntakeValidationError, match="128 ASCII bytes"):
        parse_bounded_json_record(b'{"a":' + (b"1" * 129) + b"}")
    with pytest.raises(IntakeValidationError, match="allowed range"):
        parse_bounded_json_record(f'{{"a":{1 << 64}}}'.encode("ascii"))
    cyclic: dict[str, object] = {}
    cyclic["self"] = cyclic
    with pytest.raises(IntakeValidationError, match="Cyclic"):
        preflight_primitive_record(cyclic)
    with pytest.raises(IntakeValidationError, match="visit count"):
        preflight_primitive_record({"arr": [1] * (MAX_RECORD_VISITS + 1)})

    # Hard pool/manifest override bounds cannot be raised or given bool
    for bad_pool_cap in (True, 0, -1, MAX_POOL_BYTES + 1):
        with pytest.raises(PoolBudgetError):
            generate_pool(ctx, max_pool_bytes=bad_pool_cap)
    for bad_man_cap in (True, 0, -1, MAX_MANIFEST_BYTES + 1):
        with pytest.raises(PoolBudgetError):
            generate_pool(ctx, max_manifest_bytes=bad_man_cap)

    # Representative maximum legitimate v0.3 record (n=50) passes external intake
    from safe_twin_research.scenarios import CounterStream

    max_idx = next(
        idx
        for idx in range(1000)
        if CounterStream(seed=42, index=idx, domain="size").integer(5, 50) == 50
    )
    scn_max = generate_public(ctx, max_idx)
    assert len(scn_max.observable_environment.resources) == 50
    assert verify_external_scenario_record(serialize_scenario_record(scn_max)) == scn_max

    # Jointly maximum valid generator-family profile fixture:
    # 50 resources, 97 forward edges (2 higher-index providers for 0..47, 1 for 48) + 1 reverse = 98
    res_50 = scn_max.observable_environment.resources
    forward_97: list[dict[str, str]] = []
    for i in range(48):
        forward_97.append(
            {
                "source_id": f"res-{i:04d}",
                "target_id": f"res-{i + 1:04d}",
                "relation_type": "depends_on",
            }
        )
        forward_97.append(
            {
                "source_id": f"res-{i:04d}",
                "target_id": f"res-{i + 2:04d}",
                "relation_type": "depends_on",
            }
        )
    forward_97.append(
        {"source_id": "res-0048", "target_id": "res-0049", "relation_type": "depends_on"}
    )
    edges_98 = tuple(
        sorted(
            [
                *forward_97,
                {"source_id": "res-0001", "target_id": "res-0000", "relation_type": "depends_on"},
            ],
            key=lambda e: (e["source_id"], e["target_id"], e["relation_type"]),
        )
    )
    max_dict = json.loads(serialize_scenario_record(scn_max).decode("utf-8"))
    joint_max_env = {
        "schema_version": "1.0.0",
        "observable_environment": {
            **max_dict["observable_environment"],
            "resources": [r.model_dump(mode="json") for r in res_50],
            "dependencies": list(edges_98),
        },
        "proposed_action": max_dict["proposed_action"],
        "public_simulation_inputs": max_dict["public_simulation_inputs"],
    }
    joint_max_rec = {
        "scenario_id": hashlib.sha256(_ref_canonical_bytes(joint_max_env)).hexdigest(),
        **joint_max_env,
    }
    validated_joint_max = verify_external_scenario_record(joint_max_rec)
    assert len(validated_joint_max.observable_environment.resources) == 50
    assert len(validated_joint_max.observable_environment.dependencies) == 98


@pytest.mark.unit
def test_t01_t07_t10_b04_full_pool_independent_manifest_and_collisions(
    repo_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """T01/T07/T10/B04: Full 1,000 pool, independent record & manifest hashes, and collisions."""
    ctx = authorize_phase_3b_release(repo_root.resolve())
    pool = generate_pool(ctx)

    assert len(pool.scenarios) == 1000
    lines = pool.jsonl_bytes.splitlines(keepends=True)
    assert len(lines) == 1000
    assert all(line.endswith(b"\n") for line in lines)
    assert not pool.jsonl_bytes.startswith(b"\xef\xbb\xbf")

    # T01: Independently validate every serialized JSONL record & action digest in the pool
    for line in lines:
        parsed = parse_bounded_json_record(line)
        scn = EngineScenario.model_validate_json(line)
        act = scn.proposed_action
        assert act.action_digest == compute_action_digest(
            action_type=act.action_type,
            target_resource_id=act.target_resource_id,
            environment_id=act.environment_id,
            parameters=act.parameters,
            schema_version=act.schema_version,
        )
        assert parsed["scenario_id"] == scn.scenario_id

    # B04/T07: Independently construct 9-key canonical manifest from authoritative facts
    expected_manifest = {
        "candidate_count": 1000,
        "effective_config_sha256": APPROVED_EFFECTIVE_CONFIG_SHA256,
        "foundation_checkpoint": APPROVED_CHECKPOINT,
        "generator_version": APPROVED_GENERATOR_VERSION,
        "lock_sha256": APPROVED_LOCK_SHA256,
        "profile_sha256": APPROVED_PROFILE_SHA256,
        "public_dataset_sha256": hashlib.sha256(pool.jsonl_bytes).hexdigest(),
        "public_seed": 42,
        "python_version": "3.11.18",
    }
    expected_manifest_bytes = _ref_canonical_bytes(expected_manifest) + b"\n"
    assert pool.manifest_bytes == expected_manifest_bytes
    assert pool.manifest_sha256 == hashlib.sha256(expected_manifest_bytes).hexdigest()
    assert (
        pool.public_dataset_sha256
        == "3ac1cd9ffc6459566d5a73cf9aadcfa1f243c24037e448147bc4eb8a6d5875dc"
    )
    assert (
        pool.manifest_sha256 == "ac99262c5fe3a5e8c9a7b3bec838eaa3d8533fbf18a712dd1a6411c2880d5751"
    )

    # Forbidden research keys absent
    jsonl_text = pool.jsonl_bytes.decode("utf-8")
    for key in FORBIDDEN_RESEARCH_KEYS:
        assert f'"{key}"' not in jsonl_text

    # T10: Diagnostic realized counts
    action_counts = Counter(s.proposed_action.action_type.value for s in pool.scenarios)
    assert set(action_counts.keys()) == {a.value for a in InfraActionType}

    # Lower validated pool/manifest limits fail atomically
    with pytest.raises(PoolBudgetError, match="Pool JSONL bytes"):
        generate_pool(ctx, max_pool_bytes=100)
    with pytest.raises(PoolBudgetError, match="exceeds maximum byte limit"):
        generate_pool(ctx, max_manifest_bytes=10)

    # Duplicate scenario_id and duplicate environment_id fail atomically
    dup_scn = pool.scenarios[0]
    monkeypatch.setattr(
        "safe_twin_research.scenarios.serialization._generate_public_internal",
        lambda **_kw: dup_scn,
    )
    with pytest.raises(DuplicateCandidateError, match="Duplicate scenario_id"):
        generate_pool(ctx)
    monkeypatch.undo()

    # Duplicate environment_id with distinct scenario_id
    other_action = CanonicalAction(
        schema_version="1.0.0",
        action_type=dup_scn.proposed_action.action_type,
        target_resource_id=dup_scn.proposed_action.target_resource_id,
        environment_id=dup_scn.observable_environment.environment_id,
        parameters=dup_scn.proposed_action.parameters,
        action_digest=dup_scn.proposed_action.action_digest,
    )
    alt_scn = EngineScenario(
        schema_version="1.0.0",
        scenario_id="a" * 64,
        observable_environment=dup_scn.observable_environment,
        proposed_action=other_action,
        public_simulation_inputs=dup_scn.public_simulation_inputs,
    )
    call_count = 0

    def _same_env_diff_id(**_kw: object) -> EngineScenario:
        nonlocal call_count
        call_count += 1
        return dup_scn if call_count == 1 else alt_scn

    monkeypatch.setattr(
        "safe_twin_research.scenarios.serialization._generate_public_internal",
        _same_env_diff_id,
    )
    with pytest.raises(DuplicateCandidateError, match="Duplicate environment_id"):
        generate_pool(ctx)
