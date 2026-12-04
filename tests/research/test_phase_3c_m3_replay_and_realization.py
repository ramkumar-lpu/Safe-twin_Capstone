"""Phase 3C-M3 restricted deterministic replay, latent realization, and verification tests."""

from __future__ import annotations

import copy
import hashlib
import hmac
import json
import runpy
from pathlib import Path
from typing import Any

import pytest

from safe_twin_research.oracle.errors import OracleReplayError
from safe_twin_research.oracle.fixtures import validate_fixture_input_record
from safe_twin_research.oracle.intake import admit_release_candidate_intake
from safe_twin_research.oracle.realization import (
    generate_latent_realization,
    generate_shock_tensor,
    verify_trusted_replay_input,
)
from safe_twin_research.oracle.replay import (
    REPLAY_COUNTER_LIMIT,
    RestrictedReplayStream,
    RestrictedRootContext,
    compute_restricted_root_id,
    run_replay_fixture_script,
)
from safe_twin_research.oracle.serialization import (
    canonical_research_sha256,
    restricted_latent_record_preimage_dict,
    shock_tensor_preimage_dict,
)
from safe_twin_research.scenarios.config import authorize_phase_3b_release

_V = {"schema_version": "1.0.0"}
_REPO_ROOT = Path(__file__).resolve().parents[2]
_m1_mod = runpy.run_path(
    str(_REPO_ROOT / "tests/research/test_phase_3c_m1_contracts_and_intake.py")
)
_make_oracle_input_dict = _m1_mod["_make_oracle_input_dict"]


def _j(obj: object) -> bytes:
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")


def _stamp_fixture(obj: dict[str, Any]) -> dict[str, Any]:
    preimage = {k: v for k, v in obj.items() if k != "fixture_record_id"}
    return {**obj, "fixture_record_id": hashlib.sha256(_j(preimage)).hexdigest()}


def _ind_hmac_word(
    key: bytes,
    pairing_key: str,
    realization_index: int,
    domain: str,
    entity_id: str,
    sub_id: int,
    step_index: int,
    counter: int,
) -> int:
    msg = json.dumps(
        [
            "safe-twin-oracle-replay-v0.1",
            pairing_key,
            realization_index,
            domain,
            entity_id,
            sub_id,
            step_index,
            counter,
        ],
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    ).encode("ascii")
    return int.from_bytes(hmac.new(key, msg, hashlib.sha256).digest()[0:8], "big", signed=False)


class _StaticRootProvider:
    def __init__(self, key: bytes) -> None:
        self._ctx = RestrictedRootContext(
            restricted_root_key=key,
            restricted_root_id=compute_restricted_root_id(key),
        )
        self.calls = 0

    def get_restricted_root(self) -> RestrictedRootContext:
        self.calls += 1
        return self._ctx


class _FailingRootProvider:
    def get_restricted_root(self) -> RestrictedRootContext:
        raise RuntimeError("restricted HSM offline")


def _build_valid_replayed_oracle_input(
    ctx: Any, idx: int, root_key: bytes, *, realization_index: int = 0
) -> tuple[bytes, dict[str, Any]]:
    sidecar, _, base_dict = _make_oracle_input_dict(ctx, idx)
    scenario = _m1_mod["generate_public"](ctx, idx)
    root_ctx = RestrictedRootContext(
        restricted_root_key=root_key,
        restricted_root_id=compute_restricted_root_id(root_key),
    )
    stream = RestrictedReplayStream(
        root_context=root_ctx,
        pairing_key=scenario.scenario_id,
        realization_index=realization_index,
        scenario_id=scenario.scenario_id,
    )
    lat_res, lat_edges = generate_latent_realization(scenario=scenario, stream=stream)
    shocks = generate_shock_tensor(
        resource_ids=tuple(r.resource_id for r in lat_res),
        stream=stream,
    )
    lat_res_dump = [r.model_dump(mode="json") for r in lat_res]
    lat_edges_dump = [e.model_dump(mode="json") for e in lat_edges]
    shocks_dump = shocks.model_dump(mode="json")

    preimage = restricted_latent_record_preimage_dict(
        release_binding=base_dict["release_binding"],
        replay_protocol_version="safe-twin-oracle-replay-v0.1",
        oracle_model_version="safe-twin-oracle-model-v0.1",
        solver_policy_version="safe-twin-oracle-solver-v0.1",
        realization_index=realization_index,
        restricted_root_id=root_ctx.restricted_root_id,
        latent_resources=lat_res_dump,
        latent_edges=lat_edges_dump,
        shock_resource_ids=shocks.resource_ids,
        shock_values=shocks.values,
    )
    oracle_dict = copy.deepcopy(base_dict)
    oracle_dict["latent_resources"] = lat_res_dump
    oracle_dict["latent_edges"] = lat_edges_dump
    oracle_dict["shock_tensor"] = shocks_dump
    oracle_dict["replay_provenance"]["realization_index"] = realization_index
    oracle_dict["replay_provenance"]["restricted_root_id"] = root_ctx.restricted_root_id
    oracle_dict["replay_provenance"]["canonical_latent_sha256"] = canonical_research_sha256(
        preimage
    )
    oracle_dict["replay_provenance"]["exogenous_shocks_digest"] = shocks.exogenous_shocks_digest
    return sidecar, oracle_dict


# ---------------------------------------------------------------------------
# OT-03: Deterministic HMAC stream, primitives & boundaries
# ---------------------------------------------------------------------------


def test_m3_hmac_stream_independent_vectors_and_boundaries() -> None:
    test_key = bytes.fromhex("ab" * 32)
    root_id = compute_restricted_root_id(test_key)
    expected_root_id = (
        "root-" + hashlib.sha256(b"safe-twin-oracle-root-id-v0.1:" + test_key).hexdigest()[:16]
    )
    assert root_id == expected_root_id
    ctx = RestrictedRootContext(restricted_root_key=test_key, restricted_root_id=root_id)
    assert "ab" * 8 not in repr(ctx)

    stream = RestrictedReplayStream(root_context=ctx, pairing_key="sc-1", realization_index=3)
    c_mask = stream.cursor("mask", "svc-1", sub_id=0, step_index=-1)
    assert c_mask.counter == 0

    # Independent HMAC reference check for randbelow(100)
    w0 = _ind_hmac_word(test_key, "sc-1", 3, "mask", "svc-1", 0, -1, 0)
    assert stream.randbelow(c_mask, 100) == w0 % 100
    assert c_mask.counter == 1

    # Domain & index separation
    stream2 = RestrictedReplayStream(root_context=ctx, pairing_key="sc-1", realization_index=4)
    w0_other = _ind_hmac_word(test_key, "sc-1", 4, "mask", "svc-1", 0, -1, 0)
    assert w0 != w0_other
    assert stream2.randbelow(stream2.cursor("mask", "svc-1"), 1 << 64) == w0_other

    # Singleton choose consumes 1 word; deterministic bernoulli consumes 0 words
    c_det = stream.cursor("degradation", "svc-1")
    assert stream.bernoulli(c_det, 0, 100) is False
    assert stream.bernoulli(c_det, 100, 100) is True
    assert c_det.counter == 0
    assert stream.choose(c_det, ("only",)) == "only"
    assert c_det.counter == 1

    # Weighted cumulative boundary: draw == 15 selects 0.50 (second item)
    w_words = [15]
    w_stream = RestrictedReplayStream(
        root_context=ctx,
        pairing_key="sc-1",
        realization_index=0,
        word_override=lambda i: w_words[i],
    )
    assert (
        w_stream.weighted(
            w_stream.cursor("edge_sensitivity", "a->b"),
            (0.25, 0.50, 0.75, 1.0),
            (15, 25, 30, 30),
        )
        == 0.50
    )

    # Rejection sampling boundary & uint64 max
    m_rej = (1 << 64) - 10
    limit = (1 << 64) - ((1 << 64) % m_rej)
    rej_words = [limit, 7]
    r_stream = RestrictedReplayStream(
        root_context=ctx,
        pairing_key="sc-1",
        realization_index=0,
        word_override=lambda i: rej_words[i],
    )
    r_cur = r_stream.cursor("delay_start", "svc-1")
    assert r_stream.randbelow(r_cur, m_rej) == 7
    assert r_cur.counter == 2

    # Counter boundaries 4095, 4096, and attempted draw 4097 without hashing
    calls = 0

    def _bound_word(idx: int) -> int:
        nonlocal calls
        calls += 1
        return 0

    b_stream = RestrictedReplayStream(
        root_context=ctx,
        pairing_key="sc-1",
        realization_index=0,
        word_override=_bound_word,
    )
    b_cur = b_stream.cursor("delay_start", "svc-1")
    b_cur.counter = 4095
    assert b_stream.randbelow(b_cur, 1) == 0
    assert b_cur.counter == REPLAY_COUNTER_LIMIT == 4096
    assert calls == 1
    with pytest.raises(OracleReplayError) as exc_ex:
        b_stream.randbelow(b_cur, 1)
    assert exc_ex.value.code == "REPLAY_EXHAUSTED"
    assert calls == 1


# ---------------------------------------------------------------------------
# OT-04: Conditional masks, latent generation, and Fixture 23
# ---------------------------------------------------------------------------


def test_m3_degraded_mask_m2_distribution_and_fixture_23() -> None:
    test_key = bytes.fromhex("cd" * 32)
    ctx = RestrictedRootContext(
        restricted_root_key=test_key, restricted_root_id=compute_restricted_root_id(test_key)
    )
    # Exact m=2 conditional law over exhaustive 100x100 word pairs (mod 100)
    counts: dict[tuple[int, int], int] = {(0, 0): 0, (0, 1): 0, (1, 0): 0, (1, 1): 0}
    for w0 in range(100):
        for w1 in range(100):
            pair_words = (w0, w1)
            s = RestrictedReplayStream(
                root_context=ctx,
                pairing_key="sc-1",
                realization_index=0,
                word_override=lambda i, pw=pair_words: pw[i],
            )
            bits, accepted = s.degraded_mask_trial(s.cursor("mask", "svc-1"), 2)
            assert accepted is (bits != (1, 1))
            if accepted:
                counts[(bits[0], bits[1])] += 1
    total_acc = sum(counts.values())
    assert total_acc == 6400
    assert counts == {(0, 0): 1600, (0, 1): 2400, (1, 0): 2400, (1, 1): 0}

    # Literal Fixture 23 reference: 0, 0, 60, 0 + 4092 zeros
    fix23_in, _ = validate_fixture_input_record(
        _j(
            _stamp_fixture(
                {
                    **_V,
                    "fixture_variant": "replay_cursor",
                    "fixture_only": True,
                    "test_key_hex": "ef" * 32,
                    "pairing_key": "sc-23",
                    "realization_index": 0,
                    "domain": "mask",
                    "entity_id": "svc-1",
                    "sub_id": 0,
                    "step_index": -1,
                    "script": [
                        {**_V, "op": "degraded_mask_trial", "m_orig": 2},
                        {**_V, "op": "degraded_mask_trial", "m_orig": 2},
                        *([{**_V, "op": "choose", "item_count": 1}] * 4093),
                    ],
                }
            )
        )
    )
    word_calls = 0

    def _fix23_word(idx: int) -> int:
        nonlocal word_calls
        word_calls += 1
        if idx == 2:
            return 60
        return 0

    fix23_res = run_replay_fixture_script(fix23_in, word_override=_fix23_word)  # type: ignore[arg-type]
    assert fix23_res.status == "REPLAY_EXHAUSTED"
    assert len(fix23_res.step_outputs) == 4094
    assert fix23_res.failing_op_index == 4094
    assert fix23_res.final_counter == 4096
    assert word_calls == 4096
    assert fix23_res.step_outputs[0].cursor_before == 0
    assert fix23_res.step_outputs[0].cursor_after == 2
    assert fix23_res.step_outputs[0].value.bits == (1, 1)  # type: ignore[union-attr]
    assert fix23_res.step_outputs[0].value.accepted is False  # type: ignore[union-attr]
    assert fix23_res.step_outputs[1].cursor_before == 2
    assert fix23_res.step_outputs[1].cursor_after == 4
    assert fix23_res.step_outputs[1].value.bits == (0, 1)  # type: ignore[union-attr]
    assert fix23_res.step_outputs[1].value.accepted is True  # type: ignore[union-attr]
    assert all(out.value == 0 for out in fix23_res.step_outputs[2:])


def test_m3_latent_generation_determinism_under_permutation() -> None:
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    scenario0 = _m1_mod["generate_public"](ctx, 0)
    key = bytes.fromhex("12" * 32)
    root_ctx = RestrictedRootContext(
        restricted_root_key=key, restricted_root_id=compute_restricted_root_id(key)
    )
    s1 = RestrictedReplayStream(
        root_context=root_ctx, pairing_key=scenario0.scenario_id, realization_index=0
    )
    res1, edges1 = generate_latent_realization(scenario=scenario0, stream=s1)
    shocks1 = generate_shock_tensor(
        resource_ids=tuple(r.resource_id for r in res1),
        stream=s1,
    )

    # Permute observable resources and dependencies
    perm_env = scenario0.observable_environment.model_copy(
        update={
            "resources": list(reversed(scenario0.observable_environment.resources)),
            "dependencies": list(reversed(scenario0.observable_environment.dependencies)),
        }
    )
    perm_scenario = scenario0.model_copy(update={"observable_environment": perm_env})
    s2 = RestrictedReplayStream(
        root_context=root_ctx, pairing_key=perm_scenario.scenario_id, realization_index=0
    )
    res2, edges2 = generate_latent_realization(scenario=perm_scenario, stream=s2)
    shocks2 = generate_shock_tensor(
        resource_ids=tuple(r.resource_id for r in res2),
        stream=s2,
    )
    assert res1 == res2
    assert edges1 == edges2
    assert shocks1 == shocks2


# ---------------------------------------------------------------------------
# OT-03: Stage-3 refusal precedence, tampering & failure precedence
# ---------------------------------------------------------------------------


def test_m3_trusted_replay_tampering_refusal_sentinel_and_precedence() -> None:
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    root_key = bytes.fromhex("34" * 32)
    provider = _StaticRootProvider(root_key)

    # 1. Valid trusted replay succeeds
    sidecar0, valid_dict = _build_valid_replayed_oracle_input(ctx, 0, root_key)
    admitted0 = admit_release_candidate_intake(
        raw_public_sidecar=sidecar0,
        research_json_bytes=_j(valid_dict),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=0,
    )
    verified = verify_trusted_replay_input(admitted=admitted0, root_provider=provider)
    assert verified is not None
    assert provider.calls == 1

    # 2. Modified latent content WITH recomputed self-digests still fails REPLAY_MISMATCH
    tampered_lat = copy.deepcopy(valid_dict)
    tampered_lat["latent_resources"][0]["start_delay_s"] = (
        1 if tampered_lat["latent_resources"][0]["start_delay_s"] != 1 else 2
    )
    tampered_pre = restricted_latent_record_preimage_dict(
        release_binding=tampered_lat["release_binding"],
        replay_protocol_version="safe-twin-oracle-replay-v0.1",
        oracle_model_version="safe-twin-oracle-model-v0.1",
        solver_policy_version="safe-twin-oracle-solver-v0.1",
        realization_index=0,
        restricted_root_id=provider.get_restricted_root().restricted_root_id,
        latent_resources=tampered_lat["latent_resources"],
        latent_edges=tampered_lat["latent_edges"],
        shock_resource_ids=tampered_lat["shock_tensor"]["resource_ids"],
        shock_values=tampered_lat["shock_tensor"]["values"],
    )
    tampered_lat["replay_provenance"]["canonical_latent_sha256"] = canonical_research_sha256(
        tampered_pre
    )
    admitted_tampered = admit_release_candidate_intake(
        raw_public_sidecar=sidecar0,
        research_json_bytes=_j(tampered_lat),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=0,
    )
    with pytest.raises(OracleReplayError) as exc_lat:
        verify_trusted_replay_input(admitted=admitted_tampered, root_provider=provider)
    assert exc_lat.value.code == "REPLAY_MISMATCH"

    # 3. Modified shock schedule WITH recomputed hashes still fails REPLAY_MISMATCH
    tampered_shk = copy.deepcopy(valid_dict)
    tampered_shk["shock_tensor"]["values"][0][0] = (
        0.5 if tampered_shk["shock_tensor"]["values"][0][0] != 0.5 else 0.15
    )
    new_shk_digest = canonical_research_sha256(
        shock_tensor_preimage_dict(
            resource_ids=tuple(tampered_shk["shock_tensor"]["resource_ids"]),
            values=tuple(tuple(r) for r in tampered_shk["shock_tensor"]["values"]),
        )
    )
    tampered_shk["shock_tensor"]["exogenous_shocks_digest"] = new_shk_digest
    tampered_shk["replay_provenance"]["exogenous_shocks_digest"] = new_shk_digest
    admitted_shk = admit_release_candidate_intake(
        raw_public_sidecar=sidecar0,
        research_json_bytes=_j(tampered_shk),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=0,
    )
    with pytest.raises(OracleReplayError) as exc_shk:
        verify_trusted_replay_input(admitted=admitted_shk, root_provider=provider)
    assert exc_shk.value.code == "REPLAY_MISMATCH"

    # 4. Wrong root identity -> REPLAY_MISMATCH
    wrong_provider = _StaticRootProvider(bytes.fromhex("56" * 32))
    with pytest.raises(OracleReplayError) as exc_root:
        verify_trusted_replay_input(admitted=admitted0, root_provider=wrong_provider)
    assert exc_root.value.code == "REPLAY_MISMATCH"

    # 5. Failure precedence: UNTRUSTED_ROOT beats INVALID_AUXILIARY_LATENT
    bad_aux = copy.deepcopy(valid_dict)
    bad_aux["latent_resources"][0]["start_delay_s"] = 0
    admitted_bad_aux = admit_release_candidate_intake(
        raw_public_sidecar=sidecar0,
        research_json_bytes=_j(bad_aux),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=0,
    )
    with pytest.raises(OracleReplayError) as exc_prec1:
        verify_trusted_replay_input(admitted=admitted_bad_aux, root_provider=_FailingRootProvider())
    assert exc_prec1.value.code == "UNTRUSTED_ROOT"

    with pytest.raises(OracleReplayError) as exc_prec2:
        verify_trusted_replay_input(admitted=admitted_bad_aux, root_provider=provider)
    assert exc_prec2.value.code == "INVALID_AUXILIARY_LATENT"

    # 6. Public refusal (candidate 48) NEVER opens restricted provider
    sidecar48, _, oracle48 = _make_oracle_input_dict(ctx, 48)
    admitted48 = admit_release_candidate_intake(
        raw_public_sidecar=sidecar48,
        research_json_bytes=_j(oracle48),
        trusted_release_ctx=ctx,
        expected_index=48,
        expected_realization_index=0,
    )
    sentinel_provider = _StaticRootProvider(root_key)
    assert verify_trusted_replay_input(admitted=admitted48, root_provider=sentinel_provider) is None
    assert sentinel_provider.calls == 0
