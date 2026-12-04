"""Phase 3C M1-R2 targeted closure and independent-reference regression tests."""

from __future__ import annotations

import copy
import hashlib
import json
import runpy
import sys
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

from safe_twin_research.oracle.contracts import (
    PublicReleaseIdentityBinding,
    PublicReleaseMetadata,
)
from safe_twin_research.oracle.errors import OracleIngressError, OracleReplayError
from safe_twin_research.oracle.fixtures import (
    BudgetCounterFixtureInput,
    ChargedRowIdentity,
    ChooseStep,
    ReplayCursorFixtureInput,
    TransitionEventSummary,
    _StreamingEnvelopeStats,
    reserve_replay_fixture_admission,
    validate_fixture_input_record,
    validate_paired_fixture_result,
)
from safe_twin_research.oracle.intake import (
    AdmittedReleaseIntake,
    admit_release_candidate_intake,
    check_public_delete_cascade_refusal,
    construct_unlabeled_oracle_input,
)
from safe_twin_research.scenarios.config import authorize_phase_3b_release

_V = {"schema_version": "1.0.0"}
_REPO_ROOT = Path(__file__).resolve().parents[2]
_m1_mod = runpy.run_path(
    str(_REPO_ROOT / "tests/research/test_phase_3c_m1_contracts_and_intake.py")
)
_make_oracle_input_dict = _m1_mod["_make_oracle_input_dict"]
generate_public_scenario_record = _m1_mod["generate_public"]


def _j(obj: object) -> bytes:
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")


def _h(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _stamp(obj: dict[str, Any]) -> dict[str, Any]:
    preimage = {k: v for k, v in obj.items() if k != "fixture_record_id"}
    return {**obj, "fixture_record_id": _h(_j(preimage))}


def _iv(lo: float, hi: float) -> dict[str, Any]:
    return {
        **_V,
        "lo": lo,
        "hi": hi,
        "is_exact_zero": lo == 0.0 and hi == 0.0,
        "is_exact_one": lo == 1.0 and hi == 1.0,
    }


def _world(world: str, *, e_lo: float = 1.0, e_hi: float = 1.0) -> dict[str, Any]:
    return {
        **_V,
        "world": world,
        "total_offered_work": _iv(10.0, 10.0),
        "total_completed_work": _iv(9.0, 9.0),
        "weighted_exposure": _iv(e_lo, e_hi),
        "total_shortfall": _iv(1.0, 1.0),
    }


def _tree_depth(node: object) -> int:
    if isinstance(node, dict) and node:
        return 1 + max(_tree_depth(v) for v in node.values())
    if isinstance(node, list) and node:
        return 1 + max(_tree_depth(v) for v in node)
    return 0


def _tree_string_bytes(node: object) -> int:
    if isinstance(node, dict):
        return sum(len(k.encode("utf-8")) + _tree_string_bytes(v) for k, v in node.items())
    if isinstance(node, list):
        return sum(_tree_string_bytes(v) for v in node)
    if isinstance(node, str):
        return len(node.encode("utf-8"))
    return 0


def _tree_visits(node: object) -> int:
    if isinstance(node, dict):
        return 1 + sum(1 + _tree_visits(v) for v in node.values())
    if isinstance(node, list):
        return 1 + sum(_tree_visits(v) for v in node)
    return 1


# ---------------------------------------------------------------------------
# M1-01: Trusted admission binding across Stage 1 -> Stage 4
# ---------------------------------------------------------------------------


def test_m1_01_trusted_admission_binding_rejects_all_tampering_and_preserves_refusal() -> None:
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    sidecar48, _, oracle48 = _make_oracle_input_dict(ctx, 48)
    admitted48 = admit_release_candidate_intake(
        raw_public_sidecar=sidecar48,
        research_json_bytes=_j(oracle48),
        trusted_release_ctx=ctx,
        expected_index=48,
        expected_realization_index=0,
    )
    assert check_public_delete_cascade_refusal(admitted48.verified_scenario) is True

    # Candidate 48 with invalid auxiliary start_delay_s=0 reaches public refusal before Stage 4
    bad_aux = copy.deepcopy(oracle48)
    bad_aux["latent_resources"][0]["start_delay_s"] = 0
    admitted_bad_aux = admit_release_candidate_intake(
        raw_public_sidecar=sidecar48,
        research_json_bytes=_j(bad_aux),
        trusted_release_ctx=ctx,
        expected_index=48,
        expected_realization_index=0,
    )
    assert check_public_delete_cascade_refusal(admitted_bad_aux.verified_scenario) is True
    with pytest.raises(OracleReplayError) as exc_bad_aux:
        construct_unlabeled_oracle_input(admitted_bad_aux)
    assert exc_bad_aux.value.code == "INVALID_AUXILIARY_LATENT"

    # 1. Changed bytes with original digest
    with pytest.raises(OracleReplayError):
        construct_unlabeled_oracle_input(replace(admitted48, auxiliary_payload_bytes=b"{}"))

    # 2. Changed bytes with replacement matching digest AND changed expected_index (Codex witness)
    mutated = json.loads(admitted48.auxiliary_payload_bytes)
    mutated["latent_resources"][0]["start_delay_s"] = 2
    mutated_bytes = _j(mutated)
    forged_receipt = replace(
        admitted48,
        auxiliary_payload_bytes=mutated_bytes,
        auxiliary_sha256=_h(mutated_bytes),
        expected_index=100,
    )
    with pytest.raises(OracleReplayError) as exc_forged:
        construct_unlabeled_oracle_input(forged_receipt)
    assert exc_forged.value.code == "INVALID_AUXILIARY_LATENT"

    # 3. Changed expected_index only / changed expected_realization_index only
    with pytest.raises(OracleReplayError):
        construct_unlabeled_oracle_input(replace(admitted48, expected_index=49))
    with pytest.raises(OracleReplayError):
        construct_unlabeled_oracle_input(replace(admitted48, expected_realization_index=1))

    # 4. Unbound / manually constructed receipt
    unbound = AdmittedReleaseIntake(
        public_meta=admitted48.public_meta,
        release_binding=admitted48.release_binding,
        verified_scenario=admitted48.verified_scenario,
        expected_index=48,
        expected_realization_index=0,
        joint_visits=admitted48.joint_visits,
        joint_string_bytes=admitted48.joint_string_bytes,
        auxiliary_payload_bytes=admitted48.auxiliary_payload_bytes,
        auxiliary_sha256=admitted48.auxiliary_sha256,
    )
    with pytest.raises(OracleReplayError):
        construct_unlabeled_oracle_input(unbound)

    # 5. Copied/unchecked public_meta or release_binding
    bad_meta = PublicReleaseMetadata.model_construct(
        **{**admitted48.public_meta.model_dump(mode="json"), "candidate_index": 99}
    )
    with pytest.raises(OracleReplayError):
        construct_unlabeled_oracle_input(replace(admitted48, public_meta=bad_meta))

    bad_binding = PublicReleaseIdentityBinding.model_construct(
        **{**admitted48.release_binding.model_dump(mode="json"), "candidate_index": 99}
    )
    with pytest.raises(OracleReplayError):
        construct_unlabeled_oracle_input(replace(admitted48, release_binding=bad_binding))

    # 6. Substitution between two independently admitted candidates
    sidecar0, _, oracle0 = _make_oracle_input_dict(ctx, 0)
    admitted0 = admit_release_candidate_intake(
        raw_public_sidecar=sidecar0,
        research_json_bytes=_j(oracle0),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=0,
    )
    cross_substituted = replace(admitted0, admission_token=admitted48.admission_token)
    with pytest.raises(OracleReplayError):
        construct_unlabeled_oracle_input(cross_substituted)

    # 7. Valid unchanged admission succeeds
    constructed = construct_unlabeled_oracle_input(admitted0)
    assert constructed.release_binding.candidate_index == 0

    # 8. Permitted DELETE_SERVICE reaches Stage 4 construction
    permitted_del_idx = next(
        idx
        for idx in range(85)
        if (sc := generate_public_scenario_record(ctx, idx)).proposed_action.action_type.value
        == "DELETE_SERVICE"
        and not check_public_delete_cascade_refusal(sc)
    )
    s_del, _, o_del = _make_oracle_input_dict(ctx, permitted_del_idx)
    admitted_del = admit_release_candidate_intake(
        raw_public_sidecar=s_del,
        research_json_bytes=_j(o_del),
        trusted_release_ctx=ctx,
        expected_index=permitted_del_idx,
        expected_realization_index=0,
    )
    assert check_public_delete_cascade_refusal(admitted_del.verified_scenario) is False
    assert construct_unlabeled_oracle_input(admitted_del).release_binding.candidate_index == (
        permitted_del_idx
    )


# ---------------------------------------------------------------------------
# M1-03: Paired fixture input revalidation & nested digest verification
# ---------------------------------------------------------------------------


def test_m1_03_paired_input_revalidation_and_nested_digests() -> None:
    choose1 = {**_V, "op": "choose", "item_count": 1}
    replay_in = {
        **_V,
        "fixture_variant": "replay_cursor",
        "fixture_only": True,
        "test_key_hex": "b" * 64,
        "pairing_key": "sc-1",
        "realization_index": 0,
        "domain": "mask",
        "entity_id": "svc-1",
        "sub_id": 0,
        "step_index": -1,
        "script": [choose1],
    }
    valid_in, _ = validate_fixture_input_record(_j(_stamp(replay_in)))
    assert isinstance(valid_in, ReplayCursorFixtureInput)

    # Codex witness 1: copied choose(1) -> choose(2) with original fixture_record_id
    copied_in = valid_in.model_copy(
        update={"script": (ChooseStep(**_V, op="choose", item_count=2),)}
    )
    out_val1 = {
        **_V,
        "fixture_variant": "replay_cursor",
        "fixture_only": True,
        "input_record_id": valid_in.fixture_record_id,
        "status": "OK",
        "failing_op_index": None,
        "final_counter": 1,
        "step_outputs": [{**_V, "op_index": 0, "value": 1, "cursor_before": 0, "cursor_after": 1}],
    }
    with pytest.raises(OracleIngressError) as exc_copied:
        validate_paired_fixture_result(copied_in, _j(_stamp(out_val1)))
    assert exc_copied.value.code == "INVALID_ENVELOPE"

    # Codex witness 2: unchecked model_construct
    unchecked_in = ReplayCursorFixtureInput.model_construct(
        **{name: getattr(copied_in, name) for name in type(copied_in).model_fields}
    )
    with pytest.raises(OracleIngressError) as exc_unchecked:
        validate_paired_fixture_result(unchecked_in, _j(_stamp(out_val1)))
    assert exc_unchecked.value.code == "INVALID_ENVELOPE"

    # Codex witness 3: valid outer budget digest with stale nested equilibrium_input digest
    eq_dict = {
        **_V,
        "fixture_variant": "direct_equilibrium",
        "fixture_only": True,
        "resource_ids": ["x"],
        "edges": [],
        "b_intervals": [_iv(1.0, 1.0)],
        "external_providers": [],
    }
    stale_eq = {**_stamp(eq_dict), "fixture_record_id": "0" * 64}
    bad_budget = _stamp(
        {
            **_V,
            "fixture_variant": "budget_counter",
            "fixture_only": True,
            "test_w_max": 1,
            "equilibrium_input": stale_eq,
        }
    )
    with pytest.raises(OracleIngressError) as exc_nested:
        validate_fixture_input_record(_j(bad_budget))
    assert exc_nested.value.code == "INVALID_ENVELOPE"

    # Also rejected at paired boundary if constructed in memory
    good_budget, _ = validate_fixture_input_record(
        _j(
            _stamp(
                {
                    **_V,
                    "fixture_variant": "budget_counter",
                    "fixture_only": True,
                    "test_w_max": 1,
                    "equilibrium_input": _stamp(eq_dict),
                }
            )
        )
    )
    assert isinstance(good_budget, BudgetCounterFixtureInput)
    mutated_budget = good_budget.model_copy(
        update={
            "equilibrium_input": good_budget.equilibrium_input.model_copy(
                update={"fixture_record_id": "0" * 64}
            )
        }
    )
    valid_budget_res = _stamp(
        {
            **_V,
            "fixture_variant": "budget_counter",
            "fixture_only": True,
            "input_record_id": good_budget.fixture_record_id,
            "status": "EQUILIBRIUM_CERTIFIED",
            "reason_code": "NONE",
            "equilibrium_enclosures": [_iv(1.0, 1.0)],
            "charged_f_rows": 1,
            "last_charged_row": {
                **_V,
                "world": "fixture",
                "step": 0,
                "scc_index": 0,
                "iteration": 0,
                "sweep_role": "dag",
                "resource_id": "x",
            },
        }
    )
    with pytest.raises(OracleIngressError):
        validate_paired_fixture_result(mutated_budget, _j(valid_budget_res))

    # Valid paired budget passes
    assert validate_paired_fixture_result(good_budget, _j(valid_budget_res)).charged_f_rows == 1  # type: ignore[attr-defined]

    # UNSUPPORTED_INPUT binds against revalidated input_record_id and input_variant
    unsupported_res = _stamp(
        {
            **_V,
            "type_tag": "oracle_unsupported_fixture_v1",
            "status": "UNSUPPORTED_INPUT",
            "fixture_only": True,
            "input_variant": "replay_cursor",
            "input_record_id": valid_in.fixture_record_id,
            "reason_code": "UNKNOWN_STATE",
            "harm_label": None,
            "baseline": None,
            "intervention": None,
            "diagnostics": None,
            "certificate": None,
        }
    )
    assert (
        validate_paired_fixture_result(valid_in, _j(unsupported_res)).status == "UNSUPPORTED_INPUT"
    )  # type: ignore[attr-defined]
    with pytest.raises(OracleIngressError):
        validate_paired_fixture_result(copied_in, _j(unsupported_res))


# ---------------------------------------------------------------------------
# M1-04: Structural result consistency (all 6 cases + related branches)
# ---------------------------------------------------------------------------


def _pair(fixture_input: Any, **kwargs: Any) -> Any:
    payload = _stamp(
        {
            **_V,
            "fixture_variant": fixture_input.fixture_variant,
            "fixture_only": True,
            "input_record_id": fixture_input.fixture_record_id,
            **kwargs,
        }
    )
    return validate_paired_fixture_result(fixture_input, _j(payload))


def test_m1_04_case1_replay_cursor_consumption_rules() -> None:
    def mk_replay(ops: list[dict[str, Any]]) -> ReplayCursorFixtureInput:
        rec, _ = validate_fixture_input_record(
            _j(
                _stamp(
                    {
                        **_V,
                        "fixture_variant": "replay_cursor",
                        "fixture_only": True,
                        "test_key_hex": "b" * 64,
                        "pairing_key": "sc-1",
                        "realization_index": 0,
                        "domain": "mask",
                        "entity_id": "svc-1",
                        "sub_id": 0,
                        "step_index": -1,
                        "script": ops,
                    }
                )
            )
        )
        assert isinstance(rec, ReplayCursorFixtureInput)
        return rec

    # Singleton choose(1): 0 words rejected, 1 word accepted, 2 words rejected
    c1 = mk_replay([{**_V, "op": "choose", "item_count": 1}])
    with pytest.raises(ValueError):
        _pair(
            c1,
            status="OK",
            failing_op_index=None,
            final_counter=0,
            step_outputs=[{**_V, "op_index": 0, "value": 0, "cursor_before": 0, "cursor_after": 0}],
        )
    with pytest.raises(ValueError):
        _pair(
            c1,
            status="OK",
            failing_op_index=None,
            final_counter=2,
            step_outputs=[{**_V, "op_index": 0, "value": 0, "cursor_before": 0, "cursor_after": 2}],
        )
    assert (
        _pair(
            c1,
            status="OK",
            failing_op_index=None,
            final_counter=1,
            step_outputs=[{**_V, "op_index": 0, "value": 0, "cursor_before": 0, "cursor_after": 1}],
        ).final_counter
        == 1
    )

    # Deterministic bernoulli(0, 10) and bernoulli(10, 10): 0 words + matching bool
    b0 = mk_replay([{**_V, "op": "bernoulli", "p_num": 0, "p_den": 10}])
    with pytest.raises(ValueError):
        _pair(
            b0,
            status="OK",
            failing_op_index=None,
            final_counter=1,
            step_outputs=[
                {**_V, "op_index": 0, "value": False, "cursor_before": 0, "cursor_after": 1}
            ],
        )
    with pytest.raises(ValueError):
        _pair(
            b0,
            status="OK",
            failing_op_index=None,
            final_counter=0,
            step_outputs=[
                {**_V, "op_index": 0, "value": True, "cursor_before": 0, "cursor_after": 0}
            ],
        )
    assert (
        _pair(
            b0,
            status="OK",
            failing_op_index=None,
            final_counter=0,
            step_outputs=[
                {**_V, "op_index": 0, "value": False, "cursor_before": 0, "cursor_after": 0}
            ],
        ).final_counter
        == 0
    )

    b1 = mk_replay([{**_V, "op": "bernoulli", "p_num": 10, "p_den": 10}])
    with pytest.raises(ValueError):
        _pair(
            b1,
            status="OK",
            failing_op_index=None,
            final_counter=1,
            step_outputs=[
                {**_V, "op_index": 0, "value": True, "cursor_before": 0, "cursor_after": 1}
            ],
        )
    assert (
        _pair(
            b1,
            status="OK",
            failing_op_index=None,
            final_counter=0,
            step_outputs=[
                {**_V, "op_index": 0, "value": True, "cursor_before": 0, "cursor_after": 0}
            ],
        ).final_counter
        == 0
    )

    # Nondeterministic bernoulli(1, 2), randbelow(10), weighted([1, 2]), degraded_mask_trial(2)
    bn = mk_replay([{**_V, "op": "bernoulli", "p_num": 1, "p_den": 2}])
    with pytest.raises(ValueError):
        _pair(
            bn,
            status="OK",
            failing_op_index=None,
            final_counter=0,
            step_outputs=[
                {**_V, "op_index": 0, "value": False, "cursor_before": 0, "cursor_after": 0}
            ],
        )

    w1 = mk_replay([{**_V, "op": "weighted", "weights": [1]}])
    with pytest.raises(ValueError):
        _pair(
            w1,
            status="OK",
            failing_op_index=None,
            final_counter=0,
            step_outputs=[{**_V, "op_index": 0, "value": 0, "cursor_before": 0, "cursor_after": 0}],
        )
    assert (
        _pair(
            w1,
            status="OK",
            failing_op_index=None,
            final_counter=1,
            step_outputs=[{**_V, "op_index": 0, "value": 0, "cursor_before": 0, "cursor_after": 1}],
        ).final_counter
        == 1
    )

    rb1 = mk_replay([{**_V, "op": "randbelow", "m": 1}])
    with pytest.raises(ValueError):
        _pair(
            rb1,
            status="OK",
            failing_op_index=None,
            final_counter=0,
            step_outputs=[{**_V, "op_index": 0, "value": 0, "cursor_before": 0, "cursor_after": 0}],
        )

    dm2 = mk_replay([{**_V, "op": "degraded_mask_trial", "m_orig": 2}])
    with pytest.raises(ValueError):
        _pair(
            dm2,
            status="OK",
            failing_op_index=None,
            final_counter=1,
            step_outputs=[
                {
                    **_V,
                    "op_index": 0,
                    "value": {**_V, "bits": [0, 1], "accepted": True},
                    "cursor_before": 0,
                    "cursor_after": 1,
                }
            ],
        )
    assert (
        _pair(
            dm2,
            status="OK",
            failing_op_index=None,
            final_counter=2,
            step_outputs=[
                {
                    **_V,
                    "op_index": 0,
                    "value": {**_V, "bits": [0, 1], "accepted": True},
                    "cursor_before": 0,
                    "cursor_after": 2,
                }
            ],
        ).final_counter
        == 2
    )


def test_m1_04_case2_and_case5_action_zero_exposure_and_event_markers() -> None:
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    ac = generate_public_scenario_record(ctx, 0).proposed_action
    resource = {
        **_V,
        "resource_id": ac.target_resource_id,
        "state": "running",
        "criticality": "low",
        "capacity": 1.0,
        "current_load": 1.0,
        "m_orig": 1,
        "initial_slots": ["USABLE"],
        "degradation_factor": 1.0,
        "start_delay_s": 1,
        "provision_delay_s": 1,
        "drain_delay_s": 0,
    }
    traj_base = {
        **_V,
        "fixture_variant": "action_trajectory",
        "fixture_only": True,
        "resources": [resource],
        "edges": [],
        "shocks": [[0.0] * 30],
        "proposed_action": ac.model_dump(mode="json"),
    }
    in_no_opt, _ = validate_fixture_input_record(
        _j(_stamp({**traj_base, "include_intervention_trace_on_zero_exposure": False}))
    )
    in_opt, _ = validate_fixture_input_record(
        _j(_stamp({**traj_base, "include_intervention_trace_on_zero_exposure": True}))
    )

    w0 = _world("baseline", e_lo=0.0, e_hi=0.0)
    w1 = _world("intervention")
    ev_running_0 = {
        **_V,
        "step": 1,
        "event_class": "EVENT_RECOVER_OR_PROVISION",
        "resource_id": ac.target_resource_id,
        "slot_count": 0,
        "target_state": "RUNNING",
    }

    # Case 2: opt-in false rejects intervention and rejects transition_events
    with pytest.raises(ValueError):
        _pair(
            in_no_opt,
            status="ZERO_BASELINE_EXPOSURE",
            reason_code="ZERO_EXPOSURE",
            baseline=w0,
            intervention=w1,
            diagnostics=None,
            decision_certificate=None,
            test_decision=None,
            harm_label=None,
            transition_events=[],
            truncated=False,
        )
    with pytest.raises(ValueError):
        _pair(
            in_no_opt,
            status="ZERO_BASELINE_EXPOSURE",
            reason_code="ZERO_EXPOSURE",
            baseline=w0,
            intervention=None,
            diagnostics=None,
            decision_certificate=None,
            test_decision=None,
            harm_label=None,
            transition_events=[ev_running_0],
            truncated=False,
        )
    assert (
        _pair(
            in_no_opt,
            status="ZERO_BASELINE_EXPOSURE",
            reason_code="ZERO_EXPOSURE",
            baseline=w0,
            intervention=None,
            diagnostics=None,
            decision_certificate=None,
            test_decision=None,
            harm_label=None,
            transition_events=[],
            truncated=False,
        ).intervention
        is None
    )

    # Case 2 positive: opt-in true permits intervention & service marker
    assert (
        _pair(
            in_opt,
            status="ZERO_BASELINE_EXPOSURE",
            reason_code="ZERO_EXPOSURE",
            baseline=w0,
            intervention=w1,
            diagnostics=None,
            decision_certificate=None,
            test_decision=None,
            harm_label=None,
            transition_events=[ev_running_0],
            truncated=False,
        ).intervention
        is not None
    )

    # Case 5: service-only markers must have slot_count=0; slot states must have slot_count>=1
    for marker in ("RUNNING", "DEGRADED_RESET"):
        with pytest.raises(ValueError):
            TransitionEventSummary(
                **_V,
                step=1,
                event_class="EVENT_RECOVER_OR_PROVISION",
                resource_id="res-0000",
                slot_count=1,
                target_state=marker,  # type: ignore[arg-type]
            )
    for marker in ("STOPPED", "SCALED_TO_ZERO", "DELETED"):
        with pytest.raises(ValueError):
            TransitionEventSummary(
                **_V,
                step=0,
                event_class="EVENT_SHUTDOWN_OR_DELETE",
                resource_id="res-0000",
                slot_count=1,
                target_state=marker,  # type: ignore[arg-type]
            )
    with pytest.raises(ValueError):
        TransitionEventSummary(
            **_V,
            step=0,
            event_class="EVENT_INIT_OR_NEXT_BOOT",
            resource_id="res-0000",
            slot_count=0,
            target_state="BOOTING",
        )
    with pytest.raises(ValueError):
        TransitionEventSummary(
            **_V,
            step=0,
            event_class="EVENT_RECOVER_OR_PROVISION",
            resource_id="res-0000",
            slot_count=1,
            target_state="BOOTING",
        )
    assert (
        TransitionEventSummary(
            **_V,
            step=0,
            event_class="EVENT_INIT_OR_NEXT_BOOT",
            resource_id="res-0000",
            slot_count=2,
            target_state="BOOTING",
        ).slot_count
        == 2
    )


def test_m1_04_case3_case4_and_case6_budget_and_direct_certificate() -> None:
    eq = {
        **_V,
        "fixture_variant": "direct_equilibrium",
        "fixture_only": True,
        "resource_ids": ["x"],
        "edges": [],
        "b_intervals": [_iv(1.0, 1.0)],
        "external_providers": [],
    }
    bud, _ = validate_fixture_input_record(
        _j(
            _stamp(
                {
                    **_V,
                    "fixture_variant": "budget_counter",
                    "fixture_only": True,
                    "test_w_max": 2,
                    "equilibrium_input": _stamp(eq),
                }
            )
        )
    )

    # Case 3: charged_f_rows > 0 with null last_charged_row rejected
    with pytest.raises(ValueError):
        _pair(
            bud,
            status="UNRESOLVED_NUMERICAL",
            reason_code="BUDGET_EXHAUSTED",
            charged_f_rows=1,
            last_charged_row=None,
            equilibrium_enclosures=None,
        )
    # Zero charged rows with null row accepted
    assert (
        _pair(
            bud,
            status="UNRESOLVED_NUMERICAL",
            reason_code="UNIT_BOUND_SCC",
            charged_f_rows=0,
            last_charged_row=None,
            equilibrium_enclosures=None,
        ).charged_f_rows
        == 0
    )

    # Case 6: role/iteration compatibility
    for bad_role, bad_iter in [
        ("upper", 0),
        ("lower", 0),
        ("residual", 0),
        ("dag", 1),
        ("shortcut", 1),
    ]:
        with pytest.raises(ValueError):
            ChargedRowIdentity(
                **_V,
                world="fixture",
                step=0,
                scc_index=0,
                iteration=bad_iter,
                sweep_role=bad_role,  # type: ignore[arg-type]
                resource_id="x",
            )
    valid_upper = {
        **_V,
        "world": "fixture",
        "step": 0,
        "scc_index": 0,
        "iteration": 1,
        "sweep_role": "upper",
        "resource_id": "x",
    }
    assert (
        _pair(
            bud,
            status="UNRESOLVED_NUMERICAL",
            reason_code="BUDGET_EXHAUSTED",
            charged_f_rows=1,
            last_charged_row=valid_upper,
            equilibrium_enclosures=None,
        ).last_charged_row.iteration  # type: ignore[attr-defined]
        == 1
    )

    # Case 4: Direct-certificate input-conditioned availability
    dc_pos, _ = validate_fixture_input_record(
        _j(
            _stamp(
                {
                    **_V,
                    "fixture_variant": "direct_certificate",
                    "fixture_only": True,
                    "n_lo": 0.0,
                    "n_hi": 0.0,
                    "e_lo": 1.0,
                    "e_hi": 1.0,
                }
            )
        )
    )
    with pytest.raises(ValueError):
        _pair(
            dc_pos,
            status="ZERO_BASELINE_EXPOSURE",
            reason_code="ZERO_EXPOSURE",
            decision_certificate=None,
            test_decision=None,
        )
    with pytest.raises(ValueError):
        _pair(
            dc_pos,
            status="UNRESOLVED_DENOMINATOR",
            reason_code="UNCERTAIN_DENOMINATOR",
            decision_certificate=None,
            test_decision=None,
        )
    cert_pos = {
        **_V,
        "n_lo": 0.0,
        "n_hi": 0.0,
        "e_lo": 1.0,
        "e_hi": 1.0,
        "threshold_rational": "1/20",
        "width_rational": "1/10000",
        "weights": "1,2,4,8",
        "display_consequence": _iv(0.0, 0.0),
        "certified_label": False,
    }
    assert (
        _pair(
            dc_pos,
            status="CERTIFIED_NON_HARMFUL",
            reason_code="NONE",
            decision_certificate=cert_pos,
            test_decision=False,
        ).test_decision
        is False
    )

    dc_zero, _ = validate_fixture_input_record(
        _j(
            _stamp(
                {
                    **_V,
                    "fixture_variant": "direct_certificate",
                    "fixture_only": True,
                    "n_lo": 0.0,
                    "n_hi": 0.0,
                    "e_lo": 0.0,
                    "e_hi": 0.0,
                }
            )
        )
    )
    assert (
        _pair(
            dc_zero,
            status="ZERO_BASELINE_EXPOSURE",
            reason_code="ZERO_EXPOSURE",
            decision_certificate=None,
            test_decision=None,
        ).status
        == "ZERO_BASELINE_EXPOSURE"
    )

    dc_unres, _ = validate_fixture_input_record(
        _j(
            _stamp(
                {
                    **_V,
                    "fixture_variant": "direct_certificate",
                    "fixture_only": True,
                    "n_lo": 0.0,
                    "n_hi": 0.0,
                    "e_lo": 0.0,
                    "e_hi": 1.0,
                }
            )
        )
    )
    assert (
        _pair(
            dc_unres,
            status="UNRESOLVED_DENOMINATOR",
            reason_code="UNCERTAIN_DENOMINATOR",
            decision_certificate=None,
            test_decision=None,
        ).status
        == "UNRESOLVED_DENOMINATOR"
    )


# ---------------------------------------------------------------------------
# M1-08: Exact streaming reservation depth & independent envelope witnesses
# ---------------------------------------------------------------------------


def _independent_compare(script: list[dict[str, Any]]) -> tuple[tuple[int, int, int, int], int]:
    choose_in = {
        **_V,
        "fixture_variant": "replay_cursor",
        "fixture_only": True,
        "test_key_hex": "b" * 64,
        "pairing_key": "sc-1",
        "realization_index": 0,
        "domain": "mask",
        "entity_id": "svc-1",
        "sub_id": 0,
        "step_index": -1,
        "script": script,
    }
    raw = _j(_stamp(choose_in))
    report = reserve_replay_fixture_admission(raw)

    steps_out: list[dict[str, Any]] = []
    for i, op in enumerate(script):
        kind = op["op"]
        if kind == "choose":
            val: Any = op["item_count"] - 1
        elif kind == "randbelow":
            val = op["m"] - 1
        elif kind == "bernoulli":
            val = False
        elif kind == "weighted":
            val = len(op["weights"]) - 1
        else:
            val = {**_V, "bits": [1] * op["m_orig"], "accepted": False}
        steps_out.append(
            {
                **_V,
                "op_index": i,
                "value": val,
                "cursor_before": 4096,
                "cursor_after": 4096,
            }
        )

    templates = [
        {
            **_V,
            "fixture_variant": "replay_cursor",
            "fixture_only": True,
            "input_record_id": "0" * 64,
            "fixture_record_id": "0" * 64,
            "status": "OK",
            "step_outputs": steps_out,
            "failing_op_index": None,
            "final_counter": 4096,
        },
        {
            **_V,
            "fixture_variant": "replay_cursor",
            "fixture_only": True,
            "input_record_id": "0" * 64,
            "fixture_record_id": "0" * 64,
            "status": "REPLAY_EXHAUSTED",
            "step_outputs": steps_out,
            "failing_op_index": len(script) - 1,
            "final_counter": 4096,
        },
    ]
    in_tree = json.loads(raw)
    actual_tuple = (
        report.input_visits,
        report.input_canonical_bytes,
        report.reserved_output_visits,
        report.reserved_output_canonical_bytes,
    )
    expected_tuple = (
        _tree_visits(in_tree),
        len(raw),
        max(_tree_visits(t) for t in templates),
        max(len(_j(t)) for t in templates),
    )
    assert actual_tuple == expected_tuple
    assert report.reserved_output_string_bytes == max(_tree_string_bytes(t) for t in templates)
    assert report.reserved_output_depth == max(_tree_depth(t) for t in templates)
    return actual_tuple, report.reserved_output_depth


def test_m1_08_exact_streaming_reservation_depths_and_early_rejection() -> None:
    choose = {**_V, "op": "choose", "item_count": 1}
    mask2 = {**_V, "op": "degraded_mask_trial", "m_orig": 2}

    assert _independent_compare([choose] * 4097) == ((28704, 229798, 45086, 384350), 3)
    assert _independent_compare([choose] * 4095) == ((28690, 229686, 45064, 384162), 3)
    assert _independent_compare([mask2, mask2] + [choose] * 4093) == (
        (28690, 229704, 45080, 384272),
        5,
    )
    five_op = [
        choose,
        mask2,
        {**_V, "op": "randbelow", "m": (1 << 64) - 1},
        {**_V, "op": "bernoulli", "p_num": 1, "p_den": 2},
        {**_V, "op": "weighted", "weights": [1, 2]},
    ]
    assert _independent_compare(five_op) == ((64, 679, 82, 872), 5)

    # Exact depth limit (32) vs limit+1 (33)
    acc = _StreamingEnvelopeStats(visits=10, string_bytes=10, canonical_bytes=100, base_depth=2)
    acc.add_step(
        step_visits=10, step_string_bytes=10, step_canonical_bytes=50, step_depth=30, is_first=True
    )
    with pytest.raises(OracleIngressError) as exc_depth:
        acc.add_step(
            step_visits=10,
            step_string_bytes=10,
            step_canonical_bytes=50,
            step_depth=31,
            is_first=False,
        )
    assert exc_depth.value.code == "INVALID_BYTES"

    # Early profiler-verified rejection on 5000 five-slot masks
    calls = 0

    def _profiler(frame: Any, event: str, arg: Any) -> None:
        nonlocal calls
        if event == "call" and frame.f_code.co_name == "_measure_single_reserved_step":
            calls += 1

    five_slot = _j(
        _stamp(
            {
                **_V,
                "fixture_variant": "replay_cursor",
                "fixture_only": True,
                "test_key_hex": "b" * 64,
                "pairing_key": "sc-1",
                "realization_index": 0,
                "domain": "mask",
                "entity_id": "svc-1",
                "sub_id": 0,
                "step_index": -1,
                "script": [{**_V, "op": "degraded_mask_trial", "m_orig": 5}] * 5000,
            }
        )
    )
    sys.setprofile(_profiler)
    try:
        with pytest.raises(OracleIngressError):
            reserve_replay_fixture_admission(five_slot)
    finally:
        sys.setprofile(None)
    assert 0 < calls < 5000
