"""Phase 3C Milestone M1 tests: contracts, intake, canonical serialization, and reservation."""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from safe_twin.contracts.actions import (
    CanonicalAction,
    ScaleServiceParams,
    compute_action_digest,
)
from safe_twin.contracts.environment import (
    ObservableEnvironmentState,
    ObservableResource,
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
from safe_twin_research.contracts.oracle_scenario import OracleConsequence, OracleScenario
from safe_twin_research.oracle import (
    BudgetCounterFixtureInput,
    ChargedRowIdentity,
    CompletedWorldSummary,
    DecisionCertificate,
    DiagnosticPartition,
    DirectCertificateFixtureInput,
    DirectEquilibriumFixtureInput,
    FixtureEdgeRecord,
    LatentEdgeRecord,
    LatentResourceRecord,
    NumericalInterval,
    OracleCertifiedResult,
    OracleIngressError,
    OracleRefusedPolicyResult,
    OracleReplayError,
    OracleUnresolvedDenominatorResult,
    OracleUnresolvedNumericalResult,
    OracleUnsupportedFixtureResult,
    OracleZeroExposureResult,
    PerResourceDiagnostic,
    PrimitiveArithmeticFixtureInput,
    PrimitiveOpSpec,
    PublicReleaseIdentityBinding,
    PublicReleaseMetadata,
    RestrictedReplayProvenance,
    ShockTensor,
    admit_release_candidate_intake,
    canonical_research_json_bytes,
    canonical_research_sha256,
    check_public_delete_cascade_refusal,
    construct_unlabeled_oracle_input,
    fixture_record_preimage_dict,
    oracle_result_preimage_dict,
    reserve_replay_fixture_admission,
    restricted_latent_record_preimage_dict,
    shock_tensor_preimage_dict,
    validate_fixture_input_record,
    validate_paired_fixture_result,
)
from safe_twin_research.scenarios.config import (
    TrustedReleaseContext,
    authorize_phase_3b_release,
    verify_checked_release_context,
)
from safe_twin_research.scenarios.generator import generate_public
from safe_twin_research.scenarios.serialization import serialize_scenario_record

_HEX_A = "a" * 64
_HEX_B = "b" * 64
_ROOT_ID = "root-0123456789abcdef"


def _iv(lo: float, hi: float, *, z: bool = False, o: bool = False) -> NumericalInterval:
    return NumericalInterval(
        schema_version="1.0.0",
        lo=lo,
        hi=hi,
        is_exact_zero=z,
        is_exact_one=o,
    )


def _world(world: str, *, e_lo: float = 100.0, e_hi: float = 100.0) -> CompletedWorldSummary:
    return CompletedWorldSummary(
        schema_version="1.0.0",
        world=world,  # type: ignore[arg-type]
        total_offered_work=_iv(100.0, 100.0),
        total_completed_work=_iv(100.0, 100.0),
        weighted_exposure=_iv(e_lo, e_hi, z=(e_hi == 0.0)),
        total_shortfall=_iv(0.0, 0.0, z=True),
    )


def _binding(idx: int = 0, scenario: EngineScenario | None = None) -> PublicReleaseIdentityBinding:
    return PublicReleaseIdentityBinding(
        schema_version="1.0.0",
        candidate_index=idx,
        scenario_id=scenario.scenario_id if scenario else _HEX_A,
        environment_id=scenario.observable_environment.environment_id if scenario else "env-1",
        action_digest=scenario.proposed_action.action_digest if scenario else _HEX_B,
        public_jsonl_sha256=_HEX_A,
        generator_version="safe-twin-phase-3b-generator-v0.3",
        effective_config_sha256=_HEX_A,
        profile_sha256=_HEX_A,
        lock_sha256=_HEX_A,
    )


def _prov(realization_index: int = 0, shock_digest: str = _HEX_B) -> RestrictedReplayProvenance:
    return RestrictedReplayProvenance(
        schema_version="1.0.0",
        replay_protocol_version="safe-twin-oracle-replay-v0.1",
        oracle_model_version="safe-twin-oracle-model-v0.1",
        solver_policy_version="safe-twin-oracle-solver-v0.1",
        realization_index=realization_index,
        restricted_root_id=_ROOT_ID,
        canonical_latent_sha256=_HEX_A,
        exogenous_shocks_digest=shock_digest,
    )


def _make_oracle_input_dict(
    ctx: TrustedReleaseContext, candidate_index: int = 0, realization_index: int = 0
) -> tuple[bytes, bytes, dict[str, object]]:
    snapshot = verify_checked_release_context(ctx)
    scenario = generate_public(ctx, candidate_index)
    sidecar = serialize_scenario_record(scenario)
    sidecar_sha = hashlib.sha256(sidecar).hexdigest()

    resources = sorted(scenario.observable_environment.resources, key=lambda r: r.resource_id)
    res_ids = [r.resource_id for r in resources]
    latent_resources = [
        {
            "schema_version": "1.0.0",
            "resource_id": r.resource_id,
            "m_orig": r.redundancy_count + 1,
            "initial_slots": [
                {"schema_version": "1.0.0", "slot_index": k, "initial_state": "USABLE"}
                for k in range(r.redundancy_count + 1)
            ],
            "degradation_factor": 1.0,
            "start_delay_s": 1,
            "provision_delay_s": 2,
            "drain_delay_s": 1,
        }
        for r in resources
    ]
    edges = sorted(
        scenario.observable_environment.dependencies,
        key=lambda d: (d.source_id, d.target_id),
    )
    latent_edges = [
        {
            "schema_version": "1.0.0",
            "source_id": d.source_id,
            "target_id": d.target_id,
            "sensitivity": 0.5,
        }
        for d in edges
    ]
    shock_values = [[0.0] * 30 for _ in res_ids]
    shock_digest = canonical_research_sha256(
        shock_tensor_preimage_dict(
            resource_ids=tuple(res_ids),
            values=tuple(tuple(row) for row in shock_values),
        )
    )
    payload: dict[str, object] = {
        "schema_version": "1.0.0",
        "type_tag": "unlabeled_oracle_input_v1",
        "public_meta": {
            "schema_version": "1.0.0",
            "candidate_index": candidate_index,
            "raw_public_sidecar_sha256": sidecar_sha,
            "raw_public_sidecar_bytes_len": len(sidecar),
        },
        "release_binding": {
            "schema_version": "1.0.0",
            "candidate_index": candidate_index,
            "scenario_id": scenario.scenario_id,
            "environment_id": scenario.observable_environment.environment_id,
            "action_digest": scenario.proposed_action.action_digest,
            "public_jsonl_sha256": (
                "3ac1cd9ffc6459566d5a73cf9aadcfa1f243c24037e448147bc4eb8a6d5875dc"
            ),
            "generator_version": "safe-twin-phase-3b-generator-v0.3",
            "effective_config_sha256": snapshot.effective_config_sha256,
            "profile_sha256": snapshot.profile_sha256,
            "lock_sha256": snapshot.lock_sha256,
        },
        "engine_scenario": scenario.model_dump(mode="json"),
        "latent_resources": latent_resources,
        "latent_edges": latent_edges,
        "shock_tensor": {
            "schema_version": "1.0.0",
            "resource_ids": res_ids,
            "steps": 30,
            "values": shock_values,
            "exogenous_shocks_digest": shock_digest,
        },
        "replay_provenance": {
            "schema_version": "1.0.0",
            "replay_protocol_version": "safe-twin-oracle-replay-v0.1",
            "oracle_model_version": "safe-twin-oracle-model-v0.1",
            "solver_policy_version": "safe-twin-oracle-solver-v0.1",
            "realization_index": realization_index,
            "restricted_root_id": _ROOT_ID,
            "canonical_latent_sha256": _HEX_A,
            "exogenous_shocks_digest": shock_digest,
        },
    }
    return sidecar, canonical_research_json_bytes(payload), payload


@pytest.mark.unit
def test_numerical_interval_invariants_and_strict_types() -> None:
    zero = _iv(-0.0, 0.0, z=True)
    assert zero.lo == 0.0 and zero.hi == 0.0
    one = _iv(1.0, 1.0, o=True)
    assert one.is_exact_one is True

    with pytest.raises(ValidationError):
        NumericalInterval(
            schema_version="1.0.0", lo=0.0, hi=0.8, is_exact_zero=False, is_exact_one=True
        )
    with pytest.raises(ValidationError):
        NumericalInterval(
            schema_version="1.0.0", lo=0.0, hi=0.0, is_exact_zero=True, is_exact_one=True
        )
    with pytest.raises(ValidationError):
        NumericalInterval(
            schema_version="1.0.0", lo=2.0, hi=1.0, is_exact_zero=False, is_exact_one=False
        )
    with pytest.raises(ValidationError):
        NumericalInterval(
            schema_version="1.0.0", lo=float("nan"), hi=1.0, is_exact_zero=False, is_exact_one=False
        )
    # Missing schema_version and unknown extra field rejected
    with pytest.raises(ValidationError):
        NumericalInterval.model_validate(
            {"lo": 0.0, "hi": 1.0, "is_exact_zero": False, "is_exact_one": False}
        )
    with pytest.raises(ValidationError):
        NumericalInterval.model_validate(
            {
                "schema_version": "1.0.0",
                "lo": 0.0,
                "hi": 1.0,
                "is_exact_zero": False,
                "is_exact_one": False,
                "extra_key": 1,
            }
        )
    # Reject bool for int and int for float
    with pytest.raises(ValidationError):
        PublicReleaseMetadata.model_validate(
            {
                "schema_version": "1.0.0",
                "candidate_index": True,
                "raw_public_sidecar_sha256": _HEX_A,
                "raw_public_sidecar_bytes_len": 10,
            }
        )
    with pytest.raises(ValidationError):
        NumericalInterval.model_validate(
            {
                "schema_version": "1.0.0",
                "lo": 0,
                "hi": 1.0,
                "is_exact_zero": False,
                "is_exact_one": False,
            }
        )


@pytest.mark.unit
def test_oracle_scenario_hardening_preserves_compatibility_and_rejects_bad_ids() -> None:
    with pytest.raises(ValidationError):
        OracleConsequence(c_true=0.1, affected_resource_ids=("svc-1", "svc-1"))
    with pytest.raises(ValidationError):
        OracleConsequence(c_true=0.1, affected_resource_ids=("invalid id!",))

    params = ScaleServiceParams(target_replicas=2)
    digest = compute_action_digest(
        action_type=params.action_type,
        target_resource_id="svc-1",
        environment_id="env-1",
        parameters=params,
    )
    scenario = EngineScenario(
        scenario_id=_HEX_A,
        observable_environment=ObservableEnvironmentState(
            environment_id="env-1",
            snapshot_version=1,
            resources=(
                ObservableResource(
                    resource_id="svc-1",
                    resource_type="service",
                    state=ResourceState.RUNNING,
                    criticality=ResourceCriticality.MEDIUM,
                    capacity=100.0,
                    current_load=20.0,
                    redundancy_count=1,
                    features=(
                        PublicResourceFeature(key=PublicResourceFeatureKey.TIER, value="core"),
                    ),
                ),
            ),
            dependencies=(),
        ),
        proposed_action=CanonicalAction(
            action_type=params.action_type,
            target_resource_id="svc-1",
            environment_id="env-1",
            parameters=params,
            action_digest=digest,
        ),
        public_simulation_inputs=(
            PublicSimulationInput(key=PublicSimulationInputKey.SIMULATION_HORIZON_STEPS, value=30),
        ),
    )
    with pytest.raises(ValidationError):
        OracleScenario(
            engine_scenario=scenario,
            ground_truth_consequence=OracleConsequence(
                c_true=0.5, affected_resource_ids=("svc-missing",)
            ),
            harm_label=True,
            sampling_stratum="s1",
            cohort="c1",
        )


@pytest.mark.unit
def test_canonical_serialization_and_acyclic_digest_vectors() -> None:
    # Exact UTF-8 JSON without trailing LF and -0.0 -> 0.0
    raw = canonical_research_json_bytes({"b": -0.0, "a": [1, True, None, "x"]})
    assert raw == b'{"a":[1,true,null,"x"],"b":0.0}'
    assert not raw.endswith(b"\n")
    assert (
        canonical_research_sha256({"b": -0.0, "a": [1, True, None, "x"]})
        == hashlib.sha256(b'{"a":[1,true,null,"x"],"b":0.0}').hexdigest()
    )

    # Preimages exclude self-digest only
    preimage = shock_tensor_preimage_dict(
        resource_ids=("svc-a", "svc-b", "svc-c", "svc-d", "svc-e"),
        values=tuple((0.0,) * 30 for _ in range(5)),
    )
    assert "exogenous_shocks_digest" not in preimage
    latent_pre = restricted_latent_record_preimage_dict(
        release_binding=_binding().model_dump(mode="python"),
        replay_protocol_version="safe-twin-oracle-replay-v0.1",
        oracle_model_version="safe-twin-oracle-model-v0.1",
        solver_policy_version="safe-twin-oracle-solver-v0.1",
        realization_index=0,
        restricted_root_id=_ROOT_ID,
        latent_resources=[],
        latent_edges=[],
        shock_resource_ids=("svc-a", "svc-b", "svc-c", "svc-d", "svc-e"),
        shock_values=tuple((0.0,) * 30 for _ in range(5)),
    )
    assert "canonical_latent_sha256" not in latent_pre
    assert "exogenous_shocks_digest" not in latent_pre["shock_tensor"]  # type: ignore[operator]

    refused = OracleRefusedPolicyResult(
        schema_version="1.0.0",
        type_tag="oracle_refused_policy_v1",
        status="REFUSED_POLICY",
        release_binding=_binding(),
        reason_code="DELETE_CASCADE_REFUSED",
        replay_provenance=None,
        baseline=None,
        intervention=None,
        diagnostics=None,
        certificate=None,
        harm_label=None,
        charged_f_rows=0,
        canonical_result_sha256=None,
    )
    res_pre = oracle_result_preimage_dict(refused)
    assert "canonical_result_sha256" not in res_pre
    assert res_pre["replay_provenance"] is None

    fix_in = DirectCertificateFixtureInput(
        schema_version="1.0.0",
        fixture_variant="direct_certificate",
        fixture_only=True,
        fixture_record_id=_HEX_A,
        n_lo=0.0,
        n_hi=1.0,
        e_lo=1.0,
        e_hi=1.0,
    )
    assert "fixture_record_id" not in fixture_record_preimage_dict(fix_in)


@pytest.mark.unit
def test_unresolved_and_certified_result_structural_invariants() -> None:
    part = DiagnosticPartition(
        schema_version="1.0.0",
        weighted_target_loss=_iv(10.0, 10.0),
        weighted_non_target_loss=_iv(0.0, 0.0, z=True),
        unweighted_target_loss=_iv(5.0, 5.0),
        unweighted_non_target_loss=_iv(0.0, 0.0, z=True),
        signed_net_loss=_iv(10.0, 10.0),
        unweighted_signed_net_loss=_iv(5.0, 5.0),
    )
    # Consequence arithmetic failure must keep both worlds and serialize both keys null
    early_arith = OracleUnresolvedNumericalResult(
        schema_version="1.0.0",
        type_tag="oracle_unresolved_numerical_v1",
        status="UNRESOLVED_NUMERICAL",
        failure_stage="consequence",
        reason_code="ARITHMETIC_OVERFLOW",
        release_binding=_binding(),
        replay_provenance=_prov(),
        baseline=_world("baseline"),
        intervention=_world("intervention"),
        partial_diagnostics=None,
        certificate_endpoints=None,
        harm_label=None,
        charged_f_rows=10,
        canonical_result_sha256=_HEX_A,
    )
    assert early_arith.partial_diagnostics is None and early_arith.certificate_endpoints is None

    # Early consequence arithmetic failure with non-null partial_diagnostics is rejected
    with pytest.raises(ValidationError):
        OracleUnresolvedNumericalResult(
            schema_version="1.0.0",
            type_tag="oracle_unresolved_numerical_v1",
            status="UNRESOLVED_NUMERICAL",
            failure_stage="consequence",
            reason_code="ARITHMETIC_OVERFLOW",
            release_binding=_binding(),
            replay_provenance=_prov(),
            baseline=_world("baseline"),
            intervention=_world("intervention"),
            partial_diagnostics=part,
            certificate_endpoints=(10.0, 10.0, 100.0, 100.0),
            harm_label=None,
            charged_f_rows=10,
            canonical_result_sha256=_HEX_A,
        )

    # Consequence width/threshold failure requires both non-null
    with pytest.raises(ValidationError):
        OracleUnresolvedNumericalResult(
            schema_version="1.0.0",
            type_tag="oracle_unresolved_numerical_v1",
            status="UNRESOLVED_NUMERICAL",
            failure_stage="consequence",
            reason_code="THRESHOLD_STRADDLE",
            release_binding=_binding(),
            replay_provenance=_prov(),
            baseline=_world("baseline"),
            intervention=_world("intervention"),
            partial_diagnostics=None,
            certificate_endpoints=None,
            harm_label=None,
            charged_f_rows=10,
            canonical_result_sha256=_HEX_A,
        )

    # Baseline failure rejects THRESHOLD_STRADDLE
    with pytest.raises(ValidationError):
        OracleUnresolvedNumericalResult(
            schema_version="1.0.0",
            type_tag="oracle_unresolved_numerical_v1",
            status="UNRESOLVED_NUMERICAL",
            failure_stage="baseline",
            reason_code="THRESHOLD_STRADDLE",
            release_binding=_binding(),
            replay_provenance=_prov(),
            baseline=None,
            intervention=None,
            partial_diagnostics=None,
            certificate_endpoints=None,
            harm_label=None,
            charged_f_rows=1,
            canonical_result_sha256=_HEX_A,
        )

    # Certified result rejects mismatched certificate.certified_label
    cert = DecisionCertificate(
        schema_version="1.0.0",
        n_lo=10.0,
        n_hi=10.0,
        e_lo=100.0,
        e_hi=100.0,
        threshold_rational="1/20",
        width_rational="1/10000",
        weights="1,2,4,8",
        display_consequence=_iv(0.1, 0.1),
        certified_label=False,
    )
    diag = PerResourceDiagnostic(
        schema_version="1.0.0",
        resource_id="svc-1",
        criticality=ResourceCriticality.CRITICAL,
        gross_loss=_iv(10.0, 10.0),
        baseline_completed_work=_iv(100.0, 100.0),
        affected_class="definitely_affected",
    )
    with pytest.raises(ValidationError):
        OracleCertifiedResult(
            schema_version="1.0.0",
            type_tag="oracle_certified_result_v1",
            status="CERTIFIED_HARMFUL",
            harm_label=True,
            release_binding=_binding(),
            replay_provenance=_prov(),
            baseline=_world("baseline"),
            intervention=_world("intervention"),
            diagnostics=part,
            per_resource_diagnostics=(diag,),
            critical_service_diagnostics=(diag,),
            definitely_affected_ids=("svc-1",),
            possibly_affected_ids=(),
            confirmed_unaffected_ids=(),
            certificate=cert,
            charged_f_rows=1,
            canonical_result_sha256=_HEX_A,
        )


@pytest.mark.unit
def test_bounded_external_intake_and_caller_bound_admission(repo_root: Path) -> None:
    ctx = authorize_phase_3b_release(repo_root)
    sidecar, research_bytes, payload = _make_oracle_input_dict(
        ctx, candidate_index=0, realization_index=2
    )

    admitted = admit_release_candidate_intake(
        raw_public_sidecar=sidecar,
        research_json_bytes=research_bytes,
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=2,
    )
    assert admitted.expected_index == 0
    assert admitted.expected_realization_index == 2
    assert admitted.latent_replay_verified is False

    # Unchecked BaseModel rejected
    with pytest.raises(OracleIngressError, match="UNCHECKED_MODEL"):
        admit_release_candidate_intake(
            raw_public_sidecar=admitted.verified_scenario,  # type: ignore[arg-type]
            research_json_bytes=research_bytes,
            trusted_release_ctx=ctx,
            expected_index=0,
            expected_realization_index=2,
        )

    # Missing or double LF rejected
    with pytest.raises(OracleIngressError, match="SIDECAR_MISMATCH"):
        admit_release_candidate_intake(
            raw_public_sidecar=sidecar.rstrip(b"\n"),
            research_json_bytes=research_bytes,
            trusted_release_ctx=ctx,
            expected_index=0,
            expected_realization_index=2,
        )
    with pytest.raises(OracleIngressError, match="SIDECAR_MISMATCH"):
        admit_release_candidate_intake(
            raw_public_sidecar=sidecar + b"\n",
            research_json_bytes=research_bytes,
            trusted_release_ctx=ctx,
            expected_index=0,
            expected_realization_index=2,
        )

    # Wrong expected_index rejected at Stage 1; mismatched realization_index rejected at Stage 4
    with pytest.raises(OracleIngressError, match="INDEX_MISMATCH"):
        admit_release_candidate_intake(
            raw_public_sidecar=sidecar,
            research_json_bytes=research_bytes,
            trusted_release_ctx=ctx,
            expected_index=1,
            expected_realization_index=2,
        )
    admitted_bad_real = admit_release_candidate_intake(
        raw_public_sidecar=sidecar,
        research_json_bytes=research_bytes,
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=3,
    )
    with pytest.raises(OracleReplayError, match="INVALID_AUXILIARY_LATENT"):
        construct_unlabeled_oracle_input(admitted_bad_real)

    # Duplicate JSON keys rejected
    dup_json = b'{"a":1,"a":2}'
    with pytest.raises(OracleIngressError, match="INVALID_BYTES"):
        admit_release_candidate_intake(
            raw_public_sidecar=sidecar,
            research_json_bytes=dup_json,
            trusted_release_ctx=ctx,
            expected_index=0,
            expected_realization_index=2,
        )

    # Combined > 1 MiB rejected
    oversized = b" " * (1_048_576 - len(sidecar) + 1)
    with pytest.raises(OracleIngressError, match="INVALID_BYTES"):
        admit_release_candidate_intake(
            raw_public_sidecar=sidecar,
            research_json_bytes=oversized,
            trusted_release_ctx=ctx,
            expected_index=0,
            expected_realization_index=2,
        )

    # Sidecar length mismatch in metadata rejected
    bad_len_payload = dict(payload)
    bad_len_payload["public_meta"] = {
        **payload["public_meta"],
        "raw_public_sidecar_bytes_len": len(sidecar) - 1,
    }  # type: ignore[dict-item]
    with pytest.raises(OracleIngressError, match="SIDECAR_MISMATCH"):
        admit_release_candidate_intake(
            raw_public_sidecar=sidecar,
            research_json_bytes=canonical_research_json_bytes(bad_len_payload),
            trusted_release_ctx=ctx,
            expected_index=0,
            expected_realization_index=2,
        )


@pytest.mark.unit
def test_replay_structural_reservation_weighted_compact_and_fixture23() -> None:
    def _replay_bytes(script: list[dict[str, object]]) -> bytes:
        preimage: dict[str, object] = {
            "schema_version": "1.0.0",
            "fixture_variant": "replay_cursor",
            "fixture_only": True,
            "test_key_hex": _HEX_B,
            "pairing_key": "sc-1",
            "realization_index": 0,
            "domain": "mask",
            "entity_id": "svc-1",
            "sub_id": 0,
            "step_index": -1,
            "script": script,
        }
        pre_raw = json.dumps(
            preimage, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
        ).encode("utf-8")
        obj = {**preimage, "fixture_record_id": hashlib.sha256(pre_raw).hexdigest()}
        return json.dumps(
            obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
        ).encode("utf-8")

    # 1. Oversized 5,000-instruction 16-weight script -> rejected at ingress (115,000+ visits)
    weighted_script = [
        {"schema_version": "1.0.0", "op": "weighted", "weights": [1] * 16} for _ in range(5000)
    ]
    with pytest.raises(OracleIngressError, match="INVALID_BYTES"):
        reserve_replay_fixture_admission(_replay_bytes(weighted_script))

    # 2. Compact 4,097-instruction choose(1) script -> exact independent reservation bounds
    compact_script = [
        {"schema_version": "1.0.0", "op": "choose", "item_count": 1} for _ in range(4097)
    ]
    compact_report = reserve_replay_fixture_admission(_replay_bytes(compact_script))
    assert (
        compact_report.input_visits,
        compact_report.input_canonical_bytes,
        compact_report.reserved_output_visits,
        compact_report.reserved_output_canonical_bytes,
    ) == (28_704, 229_798, 45_086, 384_350)

    # 3. Literal two-mask Fixture 23 script -> exact independent reservation bounds
    f23_script: list[dict[str, object]] = [
        {"schema_version": "1.0.0", "op": "degraded_mask_trial", "m_orig": 2},
        {"schema_version": "1.0.0", "op": "degraded_mask_trial", "m_orig": 2},
    ] + [{"schema_version": "1.0.0", "op": "choose", "item_count": 1} for _ in range(4093)]
    f23_report = reserve_replay_fixture_admission(_replay_bytes(f23_script))
    assert (
        f23_report.input_visits,
        f23_report.input_canonical_bytes,
        f23_report.reserved_output_visits,
        f23_report.reserved_output_canonical_bytes,
    ) == (28_690, 229_704, 45_080, 384_272)


@pytest.mark.isolation
def test_oracle_m1_import_isolation(repo_root: Path) -> None:
    oracle_dir = repo_root / "research" / "src" / "safe_twin_research" / "oracle"
    for py_file in sorted(oracle_dir.glob("*.py")):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith("safe_twin.evaluation")
            elif isinstance(node, ast.ImportFrom) and node.module:
                assert not node.module.startswith("safe_twin.evaluation")


@pytest.mark.unit
def test_m1_branch_coverage_and_validation_edges(repo_root: Path) -> None:
    """Cover negative/boundary branches across errors, contracts, fixtures, and intake."""
    # OracleIngressError / OracleReplayError message truncation & defaults
    err_in = OracleIngressError("INVALID_BYTES", "", stage=1)
    assert err_in.reason == "Ingress validation failed"
    err_rp = OracleReplayError(
        "REPLAY_MISMATCH", "x" * 300, scenario_id=_HEX_A, realization_index=0
    )
    assert len(err_rp.reason) == 256

    # Serialization edge cases (StrEnum, nonfinite, non-str key, unsupported type)
    assert canonical_research_json_bytes({"k": ResourceState.RUNNING}) == b'{"k":"running"}'
    with pytest.raises(ValueError):
        canonical_research_json_bytes({"x": float("inf")})
    with pytest.raises(ValueError):
        canonical_research_json_bytes({1: "v"})
    with pytest.raises(TypeError):
        canonical_research_json_bytes({1, 2})

    # LatentResourceRecord, LatentEdgeRecord, FixtureEdgeRecord, ShockTensor negative branches
    with pytest.raises(ValidationError):
        LatentResourceRecord.model_validate(
            {
                "schema_version": "1.0.0",
                "resource_id": "svc-1",
                "m_orig": 1,
                "initial_slots": [
                    {"schema_version": "1.0.0", "slot_index": 1, "initial_state": "USABLE"}
                ],
                "degradation_factor": 1.0,
                "start_delay_s": 1,
                "provision_delay_s": 2,
                "drain_delay_s": 1,
            }
        )
    with pytest.raises(ValidationError):
        LatentResourceRecord.model_validate(
            {
                "schema_version": "1.0.0",
                "resource_id": "svc-1",
                "m_orig": 1,
                "initial_slots": [
                    {"schema_version": "1.0.0", "slot_index": 0, "initial_state": "USABLE"}
                ],
                "degradation_factor": 0.9,
                "start_delay_s": 1,
                "provision_delay_s": 2,
                "drain_delay_s": 1,
            }
        )
    with pytest.raises(ValidationError):
        LatentEdgeRecord(
            schema_version="1.0.0", source_id="svc-1", target_id="svc-1", sensitivity=0.5
        )
    with pytest.raises(ValidationError):
        LatentEdgeRecord(
            schema_version="1.0.0", source_id="svc-1", target_id="svc-2", sensitivity=0.9999
        )
    assert (
        FixtureEdgeRecord(
            schema_version="1.0.0", source_id="svc-1", target_id="svc-2", sensitivity=0.9999
        ).sensitivity
        == 0.9999
    )
    with pytest.raises(ValidationError):
        FixtureEdgeRecord(
            schema_version="1.0.0", source_id="svc-1", target_id="svc-1", sensitivity=0.5
        )

    with pytest.raises(ValidationError):
        ShockTensor(
            schema_version="1.0.0",
            resource_ids=("svc-b", "svc-a", "svc-c", "svc-d", "svc-e"),
            steps=30,
            values=tuple((0.0,) * 30 for _ in range(5)),
            exogenous_shocks_digest=_HEX_A,
        )

    # ZeroExposure & UnresolvedDenominator & Intervention UnresolvedNumerical checks
    zero_res = OracleZeroExposureResult(
        schema_version="1.0.0",
        type_tag="oracle_zero_exposure_v1",
        status="ZERO_BASELINE_EXPOSURE",
        release_binding=_binding(),
        replay_provenance=_prov(),
        reason_code="ZERO_EXPOSURE",
        baseline=_world("baseline", e_lo=0.0, e_hi=0.0),
        intervention=None,
        diagnostics=None,
        certificate=None,
        harm_label=None,
        charged_f_rows=1,
        canonical_result_sha256=_HEX_A,
    )
    assert zero_res.charged_f_rows == 1
    with pytest.raises(ValidationError):
        OracleUnresolvedDenominatorResult(
            schema_version="1.0.0",
            type_tag="oracle_unresolved_denominator_v1",
            status="UNRESOLVED_DENOMINATOR",
            release_binding=_binding(),
            replay_provenance=_prov(),
            reason_code="UNCERTAIN_DENOMINATOR",
            baseline=_world("baseline", e_lo=1.0, e_hi=2.0),
            intervention=None,
            diagnostics=None,
            certificate=None,
            harm_label=None,
            charged_f_rows=1,
            canonical_result_sha256=_HEX_A,
        )
    int_fail = OracleUnresolvedNumericalResult(
        schema_version="1.0.0",
        type_tag="oracle_unresolved_numerical_v1",
        status="UNRESOLVED_NUMERICAL",
        failure_stage="intervention",
        reason_code="UNIT_BOUND_SCC",
        release_binding=_binding(),
        replay_provenance=_prov(),
        baseline=_world("baseline"),
        intervention=None,
        partial_diagnostics=None,
        certificate_endpoints=None,
        harm_label=None,
        charged_f_rows=2,
        canonical_result_sha256=_HEX_A,
    )
    assert int_fail.failure_stage == "intervention"

    # Fixture models validation
    prim = PrimitiveArithmeticFixtureInput(
        schema_version="1.0.0",
        fixture_variant="primitive_arithmetic",
        fixture_only=True,
        fixture_record_id=_HEX_A,
        operations=(
            PrimitiveOpSpec(schema_version="1.0.0", op="add", a=_iv(0.0, 1.0), b=_iv(0.0, 1.0)),
            PrimitiveOpSpec(
                schema_version="1.0.0", op="intersect", a=_iv(0.0, 1.0), domain="unit_interval"
            ),
        ),
    )
    assert len(prim.operations) == 2
    with pytest.raises(ValidationError):
        PrimitiveOpSpec(schema_version="1.0.0", op="abs", a=_iv(0.0, 1.0), b=_iv(0.0, 1.0))

    eq_in = DirectEquilibriumFixtureInput(
        schema_version="1.0.0",
        fixture_variant="direct_equilibrium",
        fixture_only=True,
        fixture_record_id=_HEX_A,
        resource_ids=("svc-1",),
        edges=(),
        b_intervals=(_iv(1.0, 1.0, o=True),),
        external_providers=(),
    )
    budget_in = BudgetCounterFixtureInput(
        schema_version="1.0.0",
        fixture_variant="budget_counter",
        fixture_only=True,
        fixture_record_id=_HEX_A,
        equilibrium_input=eq_in,
        test_w_max=10,
    )
    assert budget_in.test_w_max == 10
    row_id = ChargedRowIdentity(
        schema_version="1.0.0",
        world="fixture",
        step=0,
        scc_index=0,
        iteration=1,
        sweep_role="upper",
        resource_id="svc-1",
    )
    assert row_id.world == "fixture"

    # Replay step types in reservation (randbelow, bernoulli, choose, weighted, mask)
    mixed_script = [
        {"schema_version": "1.0.0", "op": "randbelow", "m": 10},
        {"schema_version": "1.0.0", "op": "bernoulli", "p_num": 1, "p_den": 2},
        {"schema_version": "1.0.0", "op": "choose", "item_count": 3},
        {"schema_version": "1.0.0", "op": "weighted", "weights": [15, 25, 30, 30]},
        {"schema_version": "1.0.0", "op": "degraded_mask_trial", "m_orig": 2},
    ]
    mixed_pre: dict[str, object] = {
        "schema_version": "1.0.0",
        "fixture_variant": "replay_cursor",
        "fixture_only": True,
        "test_key_hex": _HEX_B,
        "pairing_key": "sc-1",
        "realization_index": 0,
        "domain": "mask",
        "entity_id": "svc-1",
        "sub_id": 0,
        "step_index": -1,
        "script": mixed_script,
    }
    rep = reserve_replay_fixture_admission(
        canonical_research_json_bytes(
            {**mixed_pre, "fixture_record_id": _independent_fixture_hash(mixed_pre)}
        )
    )
    assert rep.reserved_output_visits > rep.input_visits

    # Intake: wrong type, empty sidecar, bad binding digest
    ctx = authorize_phase_3b_release(repo_root)
    sidecar, _, payload = _make_oracle_input_dict(ctx, candidate_index=0, realization_index=0)
    with pytest.raises(OracleIngressError, match="INVALID_BYTES"):
        admit_release_candidate_intake(
            raw_public_sidecar="not-bytes",  # type: ignore[arg-type]
            research_json_bytes=b"{}",
            trusted_release_ctx=ctx,
            expected_index=0,
            expected_realization_index=0,
        )
    with pytest.raises(OracleIngressError, match="INVALID_BYTES"):
        admit_release_candidate_intake(
            raw_public_sidecar=b"",
            research_json_bytes=b"{}",
            trusted_release_ctx=ctx,
            expected_index=0,
            expected_realization_index=0,
        )
    bad_bind = dict(payload)
    bad_bind["release_binding"] = {**payload["release_binding"], "lock_sha256": _HEX_B}  # type: ignore[dict-item]
    with pytest.raises(OracleIngressError, match="SIDECAR_MISMATCH"):
        admit_release_candidate_intake(
            raw_public_sidecar=sidecar,
            research_json_bytes=canonical_research_json_bytes(bad_bind),
            trusted_release_ctx=ctx,
            expected_index=0,
            expected_realization_index=0,
        )


@pytest.mark.unit
def test_m1_remaining_contract_fixture_and_intake_branches(repo_root: Path) -> None:
    """Cover remaining validation branches for >=90% branch coverage on M1 modules."""
    from safe_twin_research.oracle.fixtures import (
        ActionTrajectoryFixtureInput,
        BernoulliStep,
        DirectCertificateFixtureInput,
        DirectEquilibriumFixtureInput,
        ExternalProviderSpec,
        FixtureResourceSpec,
        WeightedStep,
    )

    # contracts.py: regex/tuple/float guards
    with pytest.raises(ValidationError):
        PublicReleaseMetadata.model_validate(
            {
                "schema_version": "1.0.0",
                "candidate_index": 0,
                "raw_public_sidecar_sha256": "not-hex",
                "raw_public_sidecar_bytes_len": 10,
            }
        )
    with pytest.raises(ValidationError):
        RestrictedReplayProvenance(
            schema_version="1.0.0",
            replay_protocol_version="safe-twin-oracle-replay-v0.1",
            oracle_model_version="safe-twin-oracle-model-v0.1",
            solver_policy_version="safe-twin-oracle-solver-v0.1",
            realization_index=0,
            restricted_root_id="bad-root",
            canonical_latent_sha256=_HEX_A,
            exogenous_shocks_digest=_HEX_B,
        )
    with pytest.raises(ValidationError):
        ShockTensor.model_validate(
            {
                "schema_version": "1.0.0",
                "resource_ids": "not-a-list",
                "steps": 30,
                "values": [],
                "exogenous_shocks_digest": _HEX_A,
            }
        )
    with pytest.raises(ValidationError):
        ShockTensor(
            schema_version="1.0.0",
            resource_ids=("svc-a", "svc-b", "svc-c", "svc-d", "svc-e"),
            steps=30,
            values=tuple((0.0,) * 29 for _ in range(5)),
            exogenous_shocks_digest=_HEX_A,
        )
    with pytest.raises(ValidationError):
        ShockTensor(
            schema_version="1.0.0",
            resource_ids=("svc-a", "svc-b", "svc-c", "svc-d", "svc-e"),
            steps=30,
            values=tuple((0.9,) + (0.0,) * 29 for _ in range(5)),
            exogenous_shocks_digest=_HEX_A,
        )

    # CompletedWorldSummary, DiagnosticPartition, PerResourceDiagnostic, DecisionCertificate
    with pytest.raises(ValidationError):
        _world("baseline", e_lo=-1.0, e_hi=1.0)
    with pytest.raises(ValidationError):
        DiagnosticPartition(
            schema_version="1.0.0",
            weighted_target_loss=_iv(-1.0, 1.0),
            weighted_non_target_loss=_iv(0.0, 0.0, z=True),
            unweighted_target_loss=_iv(0.0, 0.0, z=True),
            unweighted_non_target_loss=_iv(0.0, 0.0, z=True),
            signed_net_loss=_iv(0.0, 0.0, z=True),
            unweighted_signed_net_loss=_iv(0.0, 0.0, z=True),
        )
    with pytest.raises(ValidationError):
        PerResourceDiagnostic(
            schema_version="1.0.0",
            resource_id="svc-1",
            criticality=ResourceCriticality.LOW,
            gross_loss=_iv(-1.0, 1.0),
            baseline_completed_work=_iv(10.0, 10.0),
            affected_class="definitely_affected",
        )
    with pytest.raises(ValidationError):
        PerResourceDiagnostic(
            schema_version="1.0.0",
            resource_id="svc-1",
            criticality=ResourceCriticality.LOW,
            gross_loss=_iv(0.0, 0.0, z=True),
            baseline_completed_work=_iv(-1.0, 1.0),
            affected_class="confirmed_unaffected",
        )
    with pytest.raises(ValidationError):
        DecisionCertificate(
            schema_version="1.0.0",
            n_lo=10.0,
            n_hi=5.0,
            e_lo=10.0,
            e_hi=10.0,
            threshold_rational="1/20",
            width_rational="1/10000",
            weights="1,2,4,8",
            display_consequence=_iv(0.5, 0.5),
            certified_label=True,
        )
    with pytest.raises(ValidationError):
        DecisionCertificate(
            schema_version="1.0.0",
            n_lo=1.0,
            n_hi=1.0,
            e_lo=10.0,
            e_hi=5.0,
            threshold_rational="1/20",
            width_rational="1/10000",
            weights="1,2,4,8",
            display_consequence=_iv(0.5, 0.5),
            certified_label=True,
        )
    with pytest.raises(ValidationError):
        DecisionCertificate(
            schema_version="1.0.0",
            n_lo=1.0,
            n_hi=1.0,
            e_lo=10.0,
            e_hi=10.0,
            threshold_rational="1/20",
            width_rational="1/10000",
            weights="1,2,4,8",
            display_consequence=_iv(0.5, 1.5),
            certified_label=True,
        )

    # OracleUnsupportedFixtureResult & OracleCertifiedResult happy/error paths
    unsup = OracleUnsupportedFixtureResult(
        schema_version="1.0.0",
        type_tag="oracle_unsupported_fixture_v1",
        status="UNSUPPORTED_INPUT",
        fixture_only=True,
        input_variant="action_trajectory",
        input_record_id=_HEX_A,
        reason_code="UNKNOWN_STATE",
        harm_label=None,
        baseline=None,
        intervention=None,
        diagnostics=None,
        certificate=None,
        fixture_record_id=_HEX_B,
    )
    assert unsup.input_variant == "action_trajectory"

    part = DiagnosticPartition(
        schema_version="1.0.0",
        weighted_target_loss=_iv(10.0, 10.0),
        weighted_non_target_loss=_iv(0.0, 0.0, z=True),
        unweighted_target_loss=_iv(5.0, 5.0),
        unweighted_non_target_loss=_iv(0.0, 0.0, z=True),
        signed_net_loss=_iv(10.0, 10.0),
        unweighted_signed_net_loss=_iv(5.0, 5.0),
    )
    diag = PerResourceDiagnostic(
        schema_version="1.0.0",
        resource_id="svc-1",
        criticality=ResourceCriticality.CRITICAL,
        gross_loss=_iv(10.0, 10.0),
        baseline_completed_work=_iv(100.0, 100.0),
        affected_class="definitely_affected",
    )
    cert_ok = DecisionCertificate(
        schema_version="1.0.0",
        n_lo=10.0,
        n_hi=10.0,
        e_lo=100.0,
        e_hi=100.0,
        threshold_rational="1/20",
        width_rational="1/10000",
        weights="1,2,4,8",
        display_consequence=_iv(0.1, 0.1),
        certified_label=True,
    )
    certified = OracleCertifiedResult(
        schema_version="1.0.0",
        type_tag="oracle_certified_result_v1",
        status="CERTIFIED_HARMFUL",
        harm_label=True,
        release_binding=_binding(),
        replay_provenance=_prov(),
        baseline=_world("baseline"),
        intervention=_world("intervention"),
        diagnostics=part,
        per_resource_diagnostics=(diag,),
        critical_service_diagnostics=(diag,),
        definitely_affected_ids=("svc-1",),
        possibly_affected_ids=(),
        confirmed_unaffected_ids=(),
        certificate=cert_ok,
        charged_f_rows=1,
        canonical_result_sha256=_HEX_A,
    )
    assert certified.harm_label is True
    with pytest.raises(ValidationError):
        OracleCertifiedResult(
            **{**certified.model_dump(mode="python"), "definitely_affected_ids": ("svc-1", "svc-1")}
        )
    with pytest.raises(ValidationError):
        OracleCertifiedResult(
            **{**certified.model_dump(mode="python"), "critical_service_diagnostics": ()}
        )

    # fixtures.py negative branches
    with pytest.raises(ValidationError):
        ExternalProviderSpec(schema_version="1.0.0", resource_id="ext-1", interval=_iv(0.0, 1.5))
    with pytest.raises(ValidationError):
        DirectEquilibriumFixtureInput(
            schema_version="1.0.0",
            fixture_variant="direct_equilibrium",
            fixture_only=True,
            fixture_record_id=_HEX_A,
            resource_ids=("svc-1",),
            edges=(
                FixtureEdgeRecord(
                    schema_version="1.0.0",
                    source_id="svc-1",
                    target_id="svc-missing",
                    sensitivity=0.5,
                ),
            ),
            b_intervals=(_iv(1.0, 1.0, o=True),),
            external_providers=(),
        )
    with pytest.raises(ValidationError):
        DirectCertificateFixtureInput(
            schema_version="1.0.0",
            fixture_variant="direct_certificate",
            fixture_only=True,
            fixture_record_id=_HEX_A,
            n_lo=2.0,
            n_hi=1.0,
            e_lo=1.0,
            e_hi=1.0,
        )
    with pytest.raises(ValidationError):
        FixtureResourceSpec(
            schema_version="1.0.0",
            resource_id="svc-1",
            state="stopped",
            criticality=ResourceCriticality.LOW,
            capacity=100.0,
            current_load=50.0,
            m_orig=1,
            initial_slots=("USABLE",),
            degradation_factor=1.0,
            start_delay_s=1,
            provision_delay_s=1,
            drain_delay_s=0,
        )
    with pytest.raises(ValidationError):
        BernoulliStep(schema_version="1.0.0", op="bernoulli", p_num=5, p_den=4)
    with pytest.raises(ValidationError):
        WeightedStep(schema_version="1.0.0", op="weighted", weights=(0, 1))
    with pytest.raises(OracleIngressError, match="INVALID_BYTES"):
        reserve_replay_fixture_admission("not-bytes")  # type: ignore[arg-type]

    # intake.py: deep nesting, long string, sidecar hash mismatch
    ctx = authorize_phase_3b_release(repo_root)
    sidecar, _, payload = _make_oracle_input_dict(ctx, candidate_index=0, realization_index=0)
    deep: object = 1
    for _ in range(34):
        deep = {"a": deep}
    with pytest.raises(OracleIngressError, match="INVALID_BYTES"):
        admit_release_candidate_intake(
            raw_public_sidecar=sidecar,
            research_json_bytes=canonical_research_json_bytes(deep),
            trusted_release_ctx=ctx,
            expected_index=0,
            expected_realization_index=0,
        )
    with pytest.raises(OracleIngressError, match="INVALID_BYTES"):
        admit_release_candidate_intake(
            raw_public_sidecar=sidecar,
            research_json_bytes=canonical_research_json_bytes({"k": "x" * 1025}),
            trusted_release_ctx=ctx,
            expected_index=0,
            expected_realization_index=0,
        )
    bad_sha = dict(payload)
    bad_sha["public_meta"] = {**payload["public_meta"], "raw_public_sidecar_sha256": _HEX_B}  # type: ignore[dict-item]
    with pytest.raises(OracleIngressError, match="SIDECAR_MISMATCH"):
        admit_release_candidate_intake(
            raw_public_sidecar=sidecar,
            research_json_bytes=canonical_research_json_bytes(bad_sha),
            trusted_release_ctx=ctx,
            expected_index=0,
            expected_realization_index=0,
        )
    # ActionTrajectoryFixtureInput unused import check
    assert ActionTrajectoryFixtureInput.__name__ == "ActionTrajectoryFixtureInput"


def _independent_fixture_hash(obj_without_id: dict[str, object]) -> str:
    raw = json.dumps(
        obj_without_id, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


@pytest.mark.unit
def test_m1_01_candidate_48_public_refusal_precedes_auxiliary_latent(repo_root: Path) -> None:
    """M1-01: Candidate 48 with start_delay_s=0 reaches Stage 3 refusal; Stage 4 rejects it."""
    ctx = authorize_phase_3b_release(repo_root)
    sidecar, _, payload = _make_oracle_input_dict(ctx, candidate_index=48, realization_index=0)

    # 1. Valid auxiliary content reaches Stage 3 public refusal
    admitted_ok = admit_release_candidate_intake(
        raw_public_sidecar=sidecar,
        research_json_bytes=canonical_research_json_bytes(payload),
        trusted_release_ctx=ctx,
        expected_index=48,
        expected_realization_index=0,
    )
    assert check_public_delete_cascade_refusal(admitted_ok.verified_scenario) is True

    # 2. start_delay_s=0 (semantically invalid latent) STILL reaches Stage 3 refusal
    bad_aux_payload = dict(payload)
    bad_resources = [dict(r) for r in payload["latent_resources"]]  # type: ignore[attr-defined]
    bad_resources[0]["start_delay_s"] = 0
    bad_aux_payload["latent_resources"] = bad_resources
    admitted_bad_aux = admit_release_candidate_intake(
        raw_public_sidecar=sidecar,
        research_json_bytes=canonical_research_json_bytes(bad_aux_payload),
        trusted_release_ctx=ctx,
        expected_index=48,
        expected_realization_index=0,
    )
    assert check_public_delete_cascade_refusal(admitted_bad_aux.verified_scenario) is True

    # 3. Later Stage 4 semantic construction rejects start_delay_s=0
    with pytest.raises(OracleReplayError, match="INVALID_AUXILIARY_LATENT"):
        construct_unlabeled_oracle_input(admitted_bad_aux)

    # 4. Tampered auxiliary bytes across stage boundary are rejected
    tampered = type(admitted_ok)(
        public_meta=admitted_ok.public_meta,
        release_binding=admitted_ok.release_binding,
        verified_scenario=admitted_ok.verified_scenario,
        expected_index=admitted_ok.expected_index,
        expected_realization_index=admitted_ok.expected_realization_index,
        joint_visits=admitted_ok.joint_visits,
        joint_string_bytes=admitted_ok.joint_string_bytes,
        auxiliary_payload_bytes=b"{}",
        auxiliary_sha256=admitted_ok.auxiliary_sha256,
        latent_replay_verified=False,
    )
    with pytest.raises(OracleReplayError, match="INVALID_AUXILIARY_LATENT"):
        construct_unlabeled_oracle_input(tampered)


@pytest.mark.unit
def test_m1_02_legal_uint64_boundaries_and_prefix_validation() -> None:
    """M1-02: 2^64 replay bounds, edge_sensitivity prefixes, and Phase 3B unchanged ceiling."""
    from safe_twin_research.scenarios.errors import IntakeValidationError
    from safe_twin_research.scenarios.intake import parse_bounded_json_record

    max_u64 = 1 << 64

    def _build_replay(
        *,
        domain: str = "mask",
        entity_id: str = "svc-1",
        sub_id: int = 0,
        step_index: int = -1,
        script: list[dict[str, object]],
    ) -> bytes:
        pre: dict[str, object] = {
            "schema_version": "1.0.0",
            "fixture_variant": "replay_cursor",
            "fixture_only": True,
            "test_key_hex": _HEX_B,
            "pairing_key": "sc-1",
            "realization_index": 0,
            "domain": domain,
            "entity_id": entity_id,
            "sub_id": sub_id,
            "step_index": step_index,
            "script": script,
        }
        obj = {**pre, "fixture_record_id": _independent_fixture_hash(pre)}
        return canonical_research_json_bytes(obj)

    # Legal 2^64 boundaries: randbelow(2^64), bernoulli(den=2^64), weighted([2^64]), edge prefix
    legal_raw = _build_replay(
        domain="edge_sensitivity",
        entity_id="res-0000->res-0001",
        sub_id=0,
        step_index=-1,
        script=[
            {"schema_version": "1.0.0", "op": "randbelow", "m": max_u64},
            {"schema_version": "1.0.0", "op": "bernoulli", "p_num": 1, "p_den": max_u64},
            {"schema_version": "1.0.0", "op": "weighted", "weights": [max_u64]},
        ],
    )
    rep = reserve_replay_fixture_admission(legal_raw)
    assert rep.fixture_input.entity_id == "res-0000->res-0001"

    # 2^64 + 1 rejected in fixture, and Phase 3B parser still rejects 2^64
    with pytest.raises(OracleIngressError, match="INVALID_BYTES"):
        reserve_replay_fixture_admission(
            _build_replay(script=[{"schema_version": "1.0.0", "op": "randbelow", "m": max_u64 + 1}])
        )
    with pytest.raises(IntakeValidationError):
        parse_bounded_json_record(f'{{"x":{max_u64}}}'.encode("ascii"))

    # Malformed edge prefixes and domain/sub_id/step_index mismatches rejected
    for bad_ent in ("res-0000->res-0000", "res-0000", "a->b->c"):
        with pytest.raises(OracleIngressError, match="INVALID_ENVELOPE"):
            reserve_replay_fixture_admission(
                _build_replay(
                    domain="edge_sensitivity",
                    entity_id=bad_ent,
                    script=[{"schema_version": "1.0.0", "op": "choose", "item_count": 1}],
                )
            )
    with pytest.raises(OracleIngressError, match="INVALID_ENVELOPE"):
        reserve_replay_fixture_admission(
            _build_replay(
                domain="mask",
                step_index=0,
                script=[{"schema_version": "1.0.0", "op": "choose", "item_count": 1}],
            )
        )
    with pytest.raises(OracleIngressError, match="INVALID_ENVELOPE"):
        reserve_replay_fixture_admission(
            _build_replay(
                domain="exogenous_shock",
                sub_id=1,
                step_index=0,
                script=[{"schema_version": "1.0.0", "op": "choose", "item_count": 1}],
            )
        )


@pytest.mark.unit
def test_m1_03_and_m1_04_fixture_identity_and_result_invariants() -> None:
    """M1-03 & M1-04: Content identity binding and all six fixture structural result invariants."""
    # Stale all-zero fixture_record_id rejected
    stale_prim = {
        "schema_version": "1.0.0",
        "fixture_variant": "primitive_arithmetic",
        "fixture_only": True,
        "fixture_record_id": "0" * 64,
        "operations": [
            {
                "schema_version": "1.0.0",
                "op": "add",
                "a": {
                    "schema_version": "1.0.0",
                    "lo": 1.0,
                    "hi": 1.0,
                    "is_exact_zero": False,
                    "is_exact_one": True,
                },
                "b": {
                    "schema_version": "1.0.0",
                    "lo": 1.0,
                    "hi": 1.0,
                    "is_exact_zero": False,
                    "is_exact_one": True,
                },
                "domain": None,
            }
        ],
    }
    with pytest.raises(OracleIngressError, match="INVALID_ENVELOPE"):
        validate_fixture_input_record(canonical_research_json_bytes(stale_prim))

    # Correctly hashed input accepted
    prim_pre = {k: v for k, v in stale_prim.items() if k != "fixture_record_id"}
    prim_id = _independent_fixture_hash(prim_pre)
    prim_valid, _ = validate_fixture_input_record(
        canonical_research_json_bytes({**prim_pre, "fixture_record_id": prim_id})
    )

    # Self-rehashed contradictory OK primitive result with EMPTY_INTERVAL & null results rejected
    bad_prim_res_pre: dict[str, object] = {
        "schema_version": "1.0.0",
        "fixture_variant": "primitive_arithmetic",
        "fixture_only": True,
        "input_record_id": prim_id,
        "status": "OK",
        "reason_code": "EMPTY_INTERVAL",
        "results": None,
    }
    bad_prim_res = {
        **bad_prim_res_pre,
        "fixture_record_id": _independent_fixture_hash(bad_prim_res_pre),
    }
    with pytest.raises(ValidationError):
        validate_paired_fixture_result(prim_valid, canonical_research_json_bytes(bad_prim_res))

    # Replay fixture result invariants: mask [2,1], OK with failing_op_index=-1
    rep_pre: dict[str, object] = {
        "schema_version": "1.0.0",
        "fixture_variant": "replay_cursor",
        "fixture_only": True,
        "test_key_hex": _HEX_B,
        "pairing_key": "sc-1",
        "realization_index": 0,
        "domain": "mask",
        "entity_id": "svc-1",
        "sub_id": 0,
        "step_index": -1,
        "script": [{"schema_version": "1.0.0", "op": "degraded_mask_trial", "m_orig": 2}],
    }
    rep_id = _independent_fixture_hash(rep_pre)
    rep_in, _ = validate_fixture_input_record(
        canonical_research_json_bytes({**rep_pre, "fixture_record_id": rep_id})
    )

    # Mask bits [2,1] rejected
    bad_mask_pre: dict[str, object] = {
        "schema_version": "1.0.0",
        "fixture_variant": "replay_cursor",
        "fixture_only": True,
        "input_record_id": rep_id,
        "status": "OK",
        "step_outputs": [
            {
                "schema_version": "1.0.0",
                "op_index": 0,
                "value": {"schema_version": "1.0.0", "bits": [2, 1], "accepted": True},
                "cursor_before": 0,
                "cursor_after": 2,
            }
        ],
        "failing_op_index": None,
        "final_counter": 2,
    }
    with pytest.raises(ValidationError):
        validate_paired_fixture_result(
            rep_in,
            canonical_research_json_bytes(
                {**bad_mask_pre, "fixture_record_id": _independent_fixture_hash(bad_mask_pre)}
            ),
        )

    # OK with failing_op_index=-1 rejected
    bad_ok_pre: dict[str, object] = {
        "schema_version": "1.0.0",
        "fixture_variant": "replay_cursor",
        "fixture_only": True,
        "input_record_id": rep_id,
        "status": "OK",
        "step_outputs": [
            {
                "schema_version": "1.0.0",
                "op_index": 0,
                "value": {"schema_version": "1.0.0", "bits": [0, 1], "accepted": True},
                "cursor_before": 0,
                "cursor_after": 2,
            }
        ],
        "failing_op_index": -1,
        "final_counter": 2,
    }
    with pytest.raises(ValidationError):
        validate_paired_fixture_result(
            rep_in,
            canonical_research_json_bytes(
                {**bad_ok_pre, "fixture_record_id": _independent_fixture_hash(bad_ok_pre)}
            ),
        )


@pytest.mark.unit
def test_m1_05_m1_06_m1_07_and_m1_08_regressions(monkeypatch: pytest.MonkeyPatch) -> None:
    """M1-05 nested legacy bypass, M1-06 enum round-trip, M1-07 errors/classes, M1-08 streaming."""
    from safe_twin_research.oracle import ActionTrajectoryFixtureInput
    from safe_twin_research.oracle import fixtures as fx_mod

    # M1-05: model_copy(update=...) duplicate IDs rejected by OracleScenario
    params = ScaleServiceParams(target_replicas=2)
    digest = compute_action_digest(
        action_type=params.action_type,
        target_resource_id="svc-1",
        environment_id="env-1",
        parameters=params,
    )
    scenario = EngineScenario(
        scenario_id=_HEX_A,
        observable_environment=ObservableEnvironmentState(
            environment_id="env-1",
            snapshot_version=1,
            resources=(
                ObservableResource(
                    resource_id="svc-1",
                    resource_type="service",
                    state=ResourceState.RUNNING,
                    criticality=ResourceCriticality.MEDIUM,
                    capacity=100.0,
                    current_load=20.0,
                    redundancy_count=1,
                    features=(
                        PublicResourceFeature(key=PublicResourceFeatureKey.TIER, value="core"),
                    ),
                ),
            ),
            dependencies=(),
        ),
        proposed_action=CanonicalAction(
            action_type=params.action_type,
            target_resource_id="svc-1",
            environment_id="env-1",
            parameters=params,
            action_digest=digest,
        ),
        public_simulation_inputs=(
            PublicSimulationInput(
                key=PublicResourceFeatureKey.TIER
                if False
                else PublicSimulationInputKey.SIMULATION_HORIZON_STEPS,
                value=30,
            ),
        ),
    )
    good_conseq = OracleConsequence(c_true=0.5, affected_resource_ids=("svc-1",))
    dup_conseq = good_conseq.model_copy(update={"affected_resource_ids": ("svc-1", "svc-1")})
    with pytest.raises(ValidationError):
        OracleScenario(
            engine_scenario=scenario,
            ground_truth_consequence=dup_conseq,
            harm_label=True,
            sampling_stratum="s1",
            cohort="c1",
        )

    # M1-06: FixtureResourceSpec & ActionTrajectoryFixtureInput primitive round-trip
    traj_pre: dict[str, object] = {
        "schema_version": "1.0.0",
        "fixture_variant": "action_trajectory",
        "fixture_only": True,
        "resources": [
            {
                "schema_version": "1.0.0",
                "resource_id": "svc-1",
                "state": "running",
                "criticality": "low",
                "capacity": 100.0,
                "current_load": 50.0,
                "m_orig": 1,
                "initial_slots": ["USABLE"],
                "degradation_factor": 1.0,
                "start_delay_s": 1,
                "provision_delay_s": 1,
                "drain_delay_s": 0,
            }
        ],
        "edges": [],
        "proposed_action": {
            "schema_version": "1.0.0",
            "action_type": "SCALE_SERVICE",
            "target_resource_id": "svc-1",
            "environment_id": "env-1",
            "parameters": {
                "action_type": "SCALE_SERVICE",
                "target_replicas": 2,
            },
            "action_digest": digest,
        },
        "shocks": [[0.0] * 30],
        "include_intervention_trace_on_zero_exposure": False,
    }
    traj_in, _ = validate_fixture_input_record(
        canonical_research_json_bytes(
            {**traj_pre, "fixture_record_id": _independent_fixture_hash(traj_pre)}
        )
    )
    assert isinstance(traj_in, ActionTrajectoryFixtureInput)
    assert traj_in.resources[0].criticality == ResourceCriticality.LOW

    # M1-07: Runtime error identity, consequence UNIT_BOUND_SCC, affected_class consistency
    with pytest.raises(ValueError):
        OracleReplayError("REPLAY_MISMATCH", "bad", scenario_id="x", realization_index=0)
    with pytest.raises(ValueError):
        OracleReplayError("REPLAY_MISMATCH", "bad", scenario_id=_HEX_A, realization_index=-1)
    with pytest.raises(ValueError):
        OracleIngressError("INVALID_BYTES", "bad", stage=3)  # type: ignore[arg-type]

    with pytest.raises(ValidationError):
        OracleUnresolvedNumericalResult(
            schema_version="1.0.0",
            type_tag="oracle_unresolved_numerical_v1",
            status="UNRESOLVED_NUMERICAL",
            failure_stage="consequence",
            reason_code="UNIT_BOUND_SCC",
            release_binding=_binding(),
            replay_provenance=_prov(),
            baseline=_world("baseline"),
            intervention=_world("intervention"),
            partial_diagnostics=None,
            certificate_endpoints=None,
            harm_label=None,
            charged_f_rows=10,
            canonical_result_sha256=_HEX_A,
        )

    part = DiagnosticPartition(
        schema_version="1.0.0",
        weighted_target_loss=_iv(10.0, 10.0),
        weighted_non_target_loss=_iv(0.0, 0.0, z=True),
        unweighted_target_loss=_iv(5.0, 5.0),
        unweighted_non_target_loss=_iv(0.0, 0.0, z=True),
        signed_net_loss=_iv(10.0, 10.0),
        unweighted_signed_net_loss=_iv(5.0, 5.0),
    )
    diag_bad_class = PerResourceDiagnostic(
        schema_version="1.0.0",
        resource_id="svc-1",
        criticality=ResourceCriticality.CRITICAL,
        gross_loss=_iv(10.0, 10.0),
        baseline_completed_work=_iv(100.0, 100.0),
        affected_class="confirmed_unaffected",
    )
    cert_ok = DecisionCertificate(
        schema_version="1.0.0",
        n_lo=10.0,
        n_hi=10.0,
        e_lo=100.0,
        e_hi=100.0,
        threshold_rational="1/20",
        width_rational="1/10000",
        weights="1,2,4,8",
        display_consequence=_iv(0.1, 0.1),
        certified_label=True,
    )
    with pytest.raises(ValidationError):
        OracleCertifiedResult(
            schema_version="1.0.0",
            type_tag="oracle_certified_result_v1",
            status="CERTIFIED_HARMFUL",
            harm_label=True,
            release_binding=_binding(),
            replay_provenance=_prov(),
            baseline=_world("baseline"),
            intervention=_world("intervention"),
            diagnostics=part,
            per_resource_diagnostics=(diag_bad_class,),
            critical_service_diagnostics=(diag_bad_class,),
            definitely_affected_ids=("svc-1",),
            possibly_affected_ids=(),
            confirmed_unaffected_ids=(),
            certificate=cert_ok,
            charged_f_rows=1,
            canonical_result_sha256=_HEX_A,
        )

    # M1-08: Streaming early termination on 5,000 five-slot masks without materializing all 5,000
    calls = 0
    orig_measure = fx_mod._measure_single_reserved_step

    def _counting_measure(op_index: int, step: object) -> tuple[int, int, int, int]:
        nonlocal calls
        calls += 1
        return orig_measure(op_index, step)  # type: ignore[arg-type]

    monkeypatch.setattr(fx_mod, "_measure_single_reserved_step", _counting_measure)
    mask5_script = [
        {"schema_version": "1.0.0", "op": "degraded_mask_trial", "m_orig": 5} for _ in range(5000)
    ]
    mask5_pre: dict[str, object] = {
        "schema_version": "1.0.0",
        "fixture_variant": "replay_cursor",
        "fixture_only": True,
        "test_key_hex": _HEX_B,
        "pairing_key": "sc-1",
        "realization_index": 0,
        "domain": "mask",
        "entity_id": "svc-1",
        "sub_id": 0,
        "step_index": -1,
        "script": mask5_script,
    }
    mask5_raw = canonical_research_json_bytes(
        {**mask5_pre, "fixture_record_id": _independent_fixture_hash(mask5_pre)}
    )
    with pytest.raises(OracleIngressError, match="INVALID_BYTES"):
        reserve_replay_fixture_admission(mask5_raw)
    assert calls < 5000
