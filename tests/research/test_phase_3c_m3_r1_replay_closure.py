"""Phase 3C-M3-R1 targeted security, precedence, and cursor-validation closure tests."""

from __future__ import annotations

import copy
import json
import runpy
import traceback
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from safe_twin_research.oracle import realization as rmod
from safe_twin_research.oracle.errors import OracleReplayError
from safe_twin_research.oracle.intake import admit_release_candidate_intake
from safe_twin_research.oracle.realization import (
    generate_shock_tensor,
    verify_trusted_replay_input,
)
from safe_twin_research.oracle.replay import (
    RestrictedReplayStream,
    RestrictedRootContext,
    compute_restricted_root_id,
)
from safe_twin_research.oracle.serialization import (
    canonical_research_sha256,
    restricted_latent_record_preimage_dict,
)
from safe_twin_research.scenarios.config import authorize_phase_3b_release

_REPO_ROOT = Path(__file__).resolve().parents[2]
_m1_mod = runpy.run_path(
    str(_REPO_ROOT / "tests/research/test_phase_3c_m1_contracts_and_intake.py")
)
_m3_mod = runpy.run_path(
    str(_REPO_ROOT / "tests/research/test_phase_3c_m3_replay_and_realization.py")
)
_make_oracle_input_dict = _m1_mod["_make_oracle_input_dict"]
_build_valid_replayed_oracle_input = _m3_mod["_build_valid_replayed_oracle_input"]


def _j(obj: object) -> bytes:
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")


class _CountingProvider:
    def __init__(self, result: Any = None, exc: BaseException | None = None) -> None:
        self._result = result
        self._exc = exc
        self.calls = 0

    def get_restricted_root(self) -> RestrictedRootContext:
        self.calls += 1
        if self._exc is not None:
            raise self._exc
        return self._result  # type: ignore[no-any-return]


# ---------------------------------------------------------------------------
# M3-01: Simultaneous failure precedence & regeneration instrumentation
# ---------------------------------------------------------------------------


def test_m3_r1_failure_precedence_and_call_counts(monkeypatch: pytest.MonkeyPatch) -> None:
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    key = bytes.fromhex("34" * 32)
    other_key = bytes.fromhex("56" * 32)
    root_ctx = RestrictedRootContext(
        restricted_root_key=key, restricted_root_id=compute_restricted_root_id(key)
    )
    sidecar0, valid_d = _build_valid_replayed_oracle_input(ctx, 0, key, realization_index=2)
    scenario_id = valid_d["release_binding"]["scenario_id"]

    adm_valid = admit_release_candidate_intake(
        raw_public_sidecar=sidecar0,
        research_json_bytes=_j(valid_d),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=2,
    )

    # Wrong supplied root ID with self-rehashed latent digest
    wrong_root_d = copy.deepcopy(valid_d)
    other_rid = compute_restricted_root_id(other_key)
    wrong_root_d["replay_provenance"]["restricted_root_id"] = other_rid
    pre = restricted_latent_record_preimage_dict(
        release_binding=wrong_root_d["release_binding"],
        replay_protocol_version="safe-twin-oracle-replay-v0.1",
        oracle_model_version="safe-twin-oracle-model-v0.1",
        solver_policy_version="safe-twin-oracle-solver-v0.1",
        realization_index=2,
        restricted_root_id=other_rid,
        latent_resources=wrong_root_d["latent_resources"],
        latent_edges=wrong_root_d["latent_edges"],
        shock_resource_ids=tuple(wrong_root_d["shock_tensor"]["resource_ids"]),
        shock_values=tuple(tuple(r) for r in wrong_root_d["shock_tensor"]["values"]),
    )
    wrong_root_d["replay_provenance"]["canonical_latent_sha256"] = canonical_research_sha256(pre)
    adm_wrong_root = admit_release_candidate_intake(
        raw_public_sidecar=sidecar0,
        research_json_bytes=_j(wrong_root_d),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=2,
    )

    bad_aux_d = copy.deepcopy(valid_d)
    bad_aux_d["latent_resources"][0]["start_delay_s"] = 0
    adm_bad_aux = admit_release_candidate_intake(
        raw_public_sidecar=sidecar0,
        research_json_bytes=_j(bad_aux_d),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=2,
    )

    regen_calls = 0
    orig_gen = rmod.generate_latent_realization

    def _counting_exhaust(**kw: Any) -> Any:
        nonlocal regen_calls
        regen_calls += 1
        raise OracleReplayError(
            "REPLAY_EXHAUSTED",
            "injected exhaustion",
            scenario_id=kw["scenario"].scenario_id,
            realization_index=2,
        )

    def _counting_real(**kw: Any) -> Any:
        nonlocal regen_calls
        regen_calls += 1
        return orig_gen(**kw)

    # 1. Wrong root ID + regeneration exhaustion -> REPLAY_EXHAUSTED (regen_calls == 1)
    monkeypatch.setattr(rmod, "generate_latent_realization", _counting_exhaust)
    p1 = _CountingProvider(root_ctx)
    with pytest.raises(OracleReplayError) as exc1:
        verify_trusted_replay_input(admitted=adm_wrong_root, root_provider=p1)
    assert exc1.value.code == "REPLAY_EXHAUSTED"
    assert p1.calls == 1 and regen_calls == 1

    # 2. Matching root ID + regeneration exhaustion -> REPLAY_EXHAUSTED
    regen_calls = 0
    p2 = _CountingProvider(root_ctx)
    with pytest.raises(OracleReplayError) as exc2:
        verify_trusted_replay_input(admitted=adm_valid, root_provider=p2)
    assert exc2.value.code == "REPLAY_EXHAUSTED"
    assert p2.calls == 1 and regen_calls == 1

    # 3. Invalid auxiliary + injected exhaustion -> INVALID_AUXILIARY_LATENT (regen_calls == 0)
    regen_calls = 0
    p3 = _CountingProvider(root_ctx)
    with pytest.raises(OracleReplayError) as exc3:
        verify_trusted_replay_input(admitted=adm_bad_aux, root_provider=p3)
    assert exc3.value.code == "INVALID_AUXILIARY_LATENT"
    assert p3.calls == 1 and regen_calls == 0

    # 4. Invalid provider + malformed auxiliary -> UNTRUSTED_ROOT (regen_calls == 0)
    regen_calls = 0
    p4 = _CountingProvider(result=None)
    with pytest.raises(OracleReplayError) as exc4:
        verify_trusted_replay_input(admitted=adm_bad_aux, root_provider=p4)
    assert exc4.value.code == "UNTRUSTED_ROOT"
    assert exc4.value.scenario_id == scenario_id
    assert exc4.value.realization_index == 2
    assert p4.calls == 1 and regen_calls == 0

    # 5. Wrong root ID without exhaustion -> REPLAY_MISMATCH (regen_calls == 1)
    monkeypatch.setattr(rmod, "generate_latent_realization", _counting_real)
    regen_calls = 0
    p5 = _CountingProvider(root_ctx)
    with pytest.raises(OracleReplayError) as exc5:
        verify_trusted_replay_input(admitted=adm_wrong_root, root_provider=p5)
    assert exc5.value.code == "REPLAY_MISMATCH"
    assert p5.calls == 1 and regen_calls == 1

    # 6. Valid trusted replay -> succeeds (regen_calls == 1, provider.calls == 1)
    regen_calls = 0
    p6 = _CountingProvider(root_ctx)
    assert verify_trusted_replay_input(admitted=adm_valid, root_provider=p6) is not None
    assert p6.calls == 1 and regen_calls == 1

    # 7. Public refusal (candidate 48) -> None with zero provider/regen calls
    s48, _, o48 = _make_oracle_input_dict(ctx, 48)
    adm48 = admit_release_candidate_intake(
        raw_public_sidecar=s48,
        research_json_bytes=_j(o48),
        trusted_release_ctx=ctx,
        expected_index=48,
        expected_realization_index=0,
    )
    regen_calls = 0
    p7 = _CountingProvider(root_ctx)
    assert verify_trusted_replay_input(admitted=adm48, root_provider=p7) is None
    assert p7.calls == 0 and regen_calls == 0


# ---------------------------------------------------------------------------
# M3-02 & M3-03: Provider return validation & diagnostic sanitization
# ---------------------------------------------------------------------------


def test_m3_r1_provider_contract_and_diagnostic_sanitization() -> None:
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    key = bytes.fromhex("34" * 32)
    root_ctx = RestrictedRootContext(
        restricted_root_key=key, restricted_root_id=compute_restricted_root_id(key)
    )
    sidecar0, valid_d = _build_valid_replayed_oracle_input(ctx, 0, key, realization_index=5)
    scenario_id = valid_d["release_binding"]["scenario_id"]
    adm_valid = admit_release_candidate_intake(
        raw_public_sidecar=sidecar0,
        research_json_bytes=_j(valid_d),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=5,
    )

    # M3-02: None (with valid & altered receipt), wrong types, bypassed context fields
    for rec in (adm_valid, replace(adm_valid, expected_index=99)):
        with pytest.raises(OracleReplayError) as exc_none:
            verify_trusted_replay_input(admitted=rec, root_provider=_CountingProvider(None))
        assert exc_none.value.code == "UNTRUSTED_ROOT"
        assert exc_none.value.scenario_id == scenario_id
        assert exc_none.value.realization_index == 5

    bypassed_key_type = copy.copy(root_ctx)
    object.__setattr__(bypassed_key_type, "restricted_root_key", "not-bytes")
    bypassed_key_len = copy.copy(root_ctx)
    object.__setattr__(bypassed_key_len, "restricted_root_key", b"short")
    bypassed_bad_id = copy.copy(root_ctx)
    object.__setattr__(bypassed_bad_id, "restricted_root_id", "root-" + "0" * 16)

    for bad_obj in (
        "wrong-type",
        SimpleNamespace(restricted_root_key=key, restricted_root_id=root_ctx.restricted_root_id),
        bypassed_key_type,
        bypassed_key_len,
        bypassed_bad_id,
    ):
        with pytest.raises(OracleReplayError) as exc_obj:
            verify_trusted_replay_input(
                admitted=adm_valid, root_provider=_CountingProvider(bad_obj)
            )
        assert exc_obj.value.code == "UNTRUSTED_ROOT"
        assert exc_obj.value.scenario_id == scenario_id
        assert exc_obj.value.realization_index == 5

    # M3-03: Diagnostic marker, exception chain, and provider-controlled IDs stripped
    marker = "STERILE_DIAG_MARKER_XYZ"
    nested = RuntimeError(marker)
    chained = ValueError("OUTER_MARKER_ABC")
    chained.__cause__ = nested
    provider_replay_err = OracleReplayError(
        "REPLAY_MISMATCH",
        f"PROVIDER_REASON_{marker}",
        scenario_id="0" * 64,
        realization_index=999,
    )

    class _CtorFailProv:
        def get_restricted_root(self) -> RestrictedRootContext:
            return RestrictedRootContext(
                restricted_root_key=b"bad", restricted_root_id="root-" + "0" * 16
            )

    for prov in (
        _CountingProvider(exc=RuntimeError(marker)),
        _CountingProvider(exc=chained),
        _CountingProvider(exc=provider_replay_err),
        _CtorFailProv(),
    ):
        with pytest.raises(OracleReplayError) as exc_san:
            verify_trusted_replay_input(admitted=adm_valid, root_provider=prov)
        err = exc_san.value
        assert err.code == "UNTRUSTED_ROOT"
        assert err.scenario_id == scenario_id
        assert err.realization_index == 5
        assert err.__cause__ is None
        assert err.__context__ is None
        tb_text = "".join(traceback.format_exception(err))
        for text in (str(err), repr(err), tb_text):
            assert marker not in text
            assert "OUTER_MARKER_ABC" not in text
            assert "PROVIDER_REASON" not in text
            assert "0" * 64 not in text


# ---------------------------------------------------------------------------
# M3-04: Strict cursor prefix validation before cache lookup & shock witness
# ---------------------------------------------------------------------------


def test_m3_r1_cursor_strict_validation_before_cache_and_shock_rejection() -> None:
    key = bytes.fromhex("ab" * 32)
    root_ctx = RestrictedRootContext(
        restricted_root_key=key, restricted_root_id=compute_restricted_root_id(key)
    )
    stream = RestrictedReplayStream(root_context=root_ctx, pairing_key="sc-1", realization_index=0)

    # Cold boolean & float aliases rejected
    for bad_call in (
        lambda: stream.cursor("mask", "a", sub_id=False),  # type: ignore[arg-type]
        lambda: stream.cursor("mask", "a", sub_id=True),  # type: ignore[arg-type]
        lambda: stream.cursor("mask", "a", sub_id=0.0),  # type: ignore[arg-type]
        lambda: stream.cursor("exogenous_shock", "a", step_index=False),  # type: ignore[arg-type]
        lambda: stream.cursor("exogenous_shock", "a", step_index=True),  # type: ignore[arg-type]
        lambda: stream.cursor("exogenous_shock", "a", step_index=0.0),  # type: ignore[arg-type]
        lambda: stream.cursor("delay_start", "a", step_index=-1.0),  # type: ignore[arg-type]
    ):
        with pytest.raises(ValueError):
            bad_call()

    # Warm integer cache entries cannot be aliased by bool or float
    c0 = stream.cursor("mask", "a", sub_id=0)
    c1 = stream.cursor("mask", "a", sub_id=1)
    cs0 = stream.cursor("exogenous_shock", "a", step_index=0)
    cs1 = stream.cursor("exogenous_shock", "a", step_index=1)
    assert stream.randbelow(c0, 10) >= 0
    assert stream.randbelow(c1, 10) >= 0
    assert stream.randbelow(cs0, 10) >= 0
    assert stream.randbelow(cs1, 10) >= 0

    for warm_alias in (
        lambda: stream.cursor("mask", "a", sub_id=False),  # type: ignore[arg-type]
        lambda: stream.cursor("mask", "a", sub_id=True),  # type: ignore[arg-type]
        lambda: stream.cursor("mask", "a", sub_id=0.0),  # type: ignore[arg-type]
        lambda: stream.cursor("exogenous_shock", "a", step_index=False),  # type: ignore[arg-type]
        lambda: stream.cursor("exogenous_shock", "a", step_index=True),  # type: ignore[arg-type]
        lambda: stream.cursor("exogenous_shock", "a", step_index=1.0),  # type: ignore[arg-type]
    ):
        with pytest.raises(ValueError):
            warm_alias()

    assert stream.cursor("mask", "a", sub_id=0) is c0 and c0.counter == 1
    assert stream.cursor("mask", "a", sub_id=1) is c1 and c1.counter == 1
    assert stream.cursor("exogenous_shock", "a", step_index=0) is cs0 and cs0.counter == 1
    assert stream.cursor("exogenous_shock", "a", step_index=1) is cs1 and cs1.counter == 1

    # Section 8 Shock rejection-sampling witness:
    # False occurrence with rejection -> 2 words; True occurrence with both rejected -> 4 words
    limit_100 = (1 << 64) - ((1 << 64) % 100)
    limit_3 = (1 << 64) - ((1 << 64) % 3)

    s_false_rej = RestrictedReplayStream(
        root_context=root_ctx,
        pairing_key="sc-1",
        realization_index=0,
        word_override=lambda i: limit_100 if i == 0 else 50,
    )
    shk_false = generate_shock_tensor(resource_ids=("a", "b", "c", "d", "e"), stream=s_false_rej)
    assert shk_false.values[0][0] == 0.0
    assert s_false_rej.cursor("exogenous_shock", "a", step_index=0).counter == 2

    true_words = [limit_100, 0, limit_3, 1]
    s_true_rej = RestrictedReplayStream(
        root_context=root_ctx,
        pairing_key="sc-1",
        realization_index=0,
        word_override=lambda i: true_words[i] if i < len(true_words) else 50,
    )
    shk_true = generate_shock_tensor(resource_ids=("a", "b", "c", "d", "e"), stream=s_true_rej)
    assert shk_true.values[0][0] == 0.30
    assert s_true_rej.cursor("exogenous_shock", "a", step_index=0).counter == 4
