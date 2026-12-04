"""Phase 3C-M3-R7 final admission dataflow and identity provenance tests."""

from __future__ import annotations

import json
import runpy
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

import pytest

from safe_twin_research.oracle import intake as it
from safe_twin_research.oracle import realization as rmod
from safe_twin_research.oracle.errors import (
    OracleIngressError,
    OracleReplayError,
)
from safe_twin_research.oracle.replay import (
    REPLAY_COUNTER_LIMIT,
    PrefixCursor,
    RestrictedReplayStream,
    RestrictedRootContext,
    compute_restricted_root_id,
)
from safe_twin_research.scenarios.config import authorize_phase_3b_release

_REPO_ROOT = Path(__file__).resolve().parents[2]
_m3_mod = runpy.run_path(
    str(_REPO_ROOT / "tests/research/test_phase_3c_m3_replay_and_realization.py")
)
_build_valid_replayed_oracle_input = _m3_mod["_build_valid_replayed_oracle_input"]


def _j(obj: object) -> bytes:
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")


class _CountingProvider:
    def __init__(self, result: RestrictedRootContext) -> None:
        self._result = result
        self.calls = 0

    def get_restricted_root(self) -> RestrictedRootContext:
        self.calls += 1
        return self._result


def test_m3_r7_no_thread_local_state_and_direct_return() -> None:
    assert not hasattr(it, "_VERIFIED_ADMISSION_STATE")
    intake_src = (_REPO_ROOT / "research/src/safe_twin_research/oracle/intake.py").read_text(
        encoding="utf-8"
    )
    assert "threading.local" not in intake_src
    assert "_VERIFIED_ADMISSION_STATE" not in intake_src


def test_m3_r7_nested_same_thread_reentry_r6_witness(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Reproduce exact R6 nested-construction witness (1 -> 7) and verify both succeed."""
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    key = bytes.fromhex("41" * 32)
    root_ctx = RestrictedRootContext(
        restricted_root_key=key, restricted_root_id=compute_restricted_root_id(key)
    )
    sidecar1, valid1 = _build_valid_replayed_oracle_input(ctx, 0, key, realization_index=1)
    sidecar7, valid7 = _build_valid_replayed_oracle_input(ctx, 0, key, realization_index=7)

    adm1 = it.admit_release_candidate_intake(
        raw_public_sidecar=sidecar1,
        research_json_bytes=_j(valid1),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=1,
    )
    adm7 = it.admit_release_candidate_intake(
        raw_public_sidecar=sidecar7,
        research_json_bytes=_j(valid7),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=7,
    )

    inner_results: list[int] = []
    orig_verify = it._verify_trusted_admission_binding

    def _nested_verify(rec: it.AdmittedReleaseIntake) -> it.RetainedAdmissionIdentity:
        identity = orig_verify(rec)
        if rec.admission_token == adm1.admission_token:
            inner_out = it.construct_unlabeled_oracle_input(adm7)
            inner_results.append(inner_out.replay_provenance.realization_index)
        return identity

    monkeypatch.setattr(it, "_verify_trusted_admission_binding", _nested_verify)
    prov = _CountingProvider(root_ctx)
    outer_out = rmod.verify_trusted_replay_input(admitted=adm1, root_provider=prov)
    assert outer_out is not None
    assert inner_results == [7]
    assert outer_out.replay_provenance.realization_index == 1
    assert outer_out.engine_scenario.scenario_id == valid1["release_binding"]["scenario_id"]


def test_m3_r7_multi_level_nested_and_inner_outer_failures(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    key = bytes.fromhex("42" * 32)
    root_ctx = RestrictedRootContext(
        restricted_root_key=key, restricted_root_id=compute_restricted_root_id(key)
    )

    # 3-level nesting: 0 -> 7 -> 999
    s0, d0 = _build_valid_replayed_oracle_input(ctx, 0, key, realization_index=0)
    s7, d7 = _build_valid_replayed_oracle_input(ctx, 0, key, realization_index=7)
    s999, d999 = _build_valid_replayed_oracle_input(ctx, 0, key, realization_index=999)

    adm0 = it.admit_release_candidate_intake(
        raw_public_sidecar=s0,
        research_json_bytes=_j(d0),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=0,
    )
    adm7 = it.admit_release_candidate_intake(
        raw_public_sidecar=s7,
        research_json_bytes=_j(d7),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=7,
    )
    adm999 = it.admit_release_candidate_intake(
        raw_public_sidecar=s999,
        research_json_bytes=_j(d999),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=999,
    )

    orig_verify = it._verify_trusted_admission_binding
    trace: list[int] = []

    def _three_level_verify(rec: it.AdmittedReleaseIntake) -> it.RetainedAdmissionIdentity:
        identity = orig_verify(rec)
        if rec.admission_token == adm0.admission_token:
            out7 = it.construct_unlabeled_oracle_input(adm7)
            trace.append(out7.replay_provenance.realization_index)
        elif rec.admission_token == adm7.admission_token:
            out999 = it.construct_unlabeled_oracle_input(adm999)
            trace.append(out999.replay_provenance.realization_index)
        return identity

    monkeypatch.setattr(it, "_verify_trusted_admission_binding", _three_level_verify)
    out0 = it.construct_unlabeled_oracle_input(adm0)
    assert trace == [999, 7]
    assert out0.replay_provenance.realization_index == 0

    # Inner failure does not corrupt outer frame
    bad_inner_d = json.loads(json.dumps(d7))
    bad_inner_d["replay_provenance"]["realization_index"] = 123
    adm_bad_inner = it.admit_release_candidate_intake(
        raw_public_sidecar=s7,
        research_json_bytes=_j(bad_inner_d),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=7,
    )
    inner_err: list[OracleReplayError] = []

    def _inner_fails_verify(rec: it.AdmittedReleaseIntake) -> it.RetainedAdmissionIdentity:
        identity = orig_verify(rec)
        if rec.admission_token == adm0.admission_token:
            try:
                it.construct_unlabeled_oracle_input(adm_bad_inner)
            except OracleReplayError as exc:
                inner_err.append(exc)
        return identity

    monkeypatch.setattr(it, "_verify_trusted_admission_binding", _inner_fails_verify)
    out0_after = rmod.verify_trusted_replay_input(
        admitted=adm0, root_provider=_CountingProvider(root_ctx)
    )
    assert out0_after is not None
    assert out0_after.replay_provenance.realization_index == 0
    assert len(inner_err) == 1
    assert inner_err[0].code == "INVALID_AUXILIARY_LATENT"
    assert inner_err[0].realization_index == 7
    assert inner_err[0].identity_authenticated is True

    # Outer failure after inner success attributes to OUTER identity, not inner
    bad_outer_d = json.loads(json.dumps(d0))
    bad_outer_d["replay_provenance"]["realization_index"] = 456
    adm_bad_outer = it.admit_release_candidate_intake(
        raw_public_sidecar=s0,
        research_json_bytes=_j(bad_outer_d),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=0,
    )
    inner_ok: list[int] = []

    def _outer_fails_verify(rec: it.AdmittedReleaseIntake) -> it.RetainedAdmissionIdentity:
        identity = orig_verify(rec)
        if rec.admission_token == adm_bad_outer.admission_token:
            ok999 = it.construct_unlabeled_oracle_input(adm999)
            inner_ok.append(ok999.replay_provenance.realization_index)
        return identity

    monkeypatch.setattr(it, "_verify_trusted_admission_binding", _outer_fails_verify)
    with pytest.raises(OracleReplayError) as ei_outer:
        rmod.verify_trusted_replay_input(
            admitted=adm_bad_outer, root_provider=_CountingProvider(root_ctx)
        )
    assert inner_ok == [999]
    assert ei_outer.value.code == "INVALID_AUXILIARY_LATENT"
    assert ei_outer.value.scenario_id == d0["release_binding"]["scenario_id"]
    assert ei_outer.value.realization_index == 0
    assert ei_outer.value.identity_authenticated is True


def test_m3_r7_separate_threads_across_indices() -> None:
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    key = bytes.fromhex("43" * 32)
    root_ctx = RestrictedRootContext(
        restricted_root_key=key, restricted_root_id=compute_restricted_root_id(key)
    )
    indices = [0, 1, 7, 999]
    adms = []
    for idx in indices:
        sidecar, valid_d = _build_valid_replayed_oracle_input(ctx, 0, key, realization_index=idx)
        adm = it.admit_release_candidate_intake(
            raw_public_sidecar=sidecar,
            research_json_bytes=_j(valid_d),
            trusted_release_ctx=ctx,
            expected_index=0,
            expected_realization_index=idx,
        )
        adms.append((idx, valid_d["release_binding"]["scenario_id"], adm))

    def _run_one(item: tuple[int, str, it.AdmittedReleaseIntake]) -> tuple[int, str]:
        _, _, adm = item
        out = rmod.verify_trusted_replay_input(
            admitted=adm, root_provider=_CountingProvider(root_ctx)
        )
        assert out is not None
        return out.replay_provenance.realization_index, out.engine_scenario.scenario_id

    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(_run_one, adms))
    assert results == [(idx, sid) for idx, sid, _ in adms]


@pytest.mark.parametrize("real_idx", [0, 1, 7, 999])
def test_m3_r7_eviction_boundaries_all_indices(
    monkeypatch: pytest.MonkeyPatch,
    real_idx: int,
) -> None:
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    key = bytes.fromhex("44" * 32)
    root_ctx = RestrictedRootContext(
        restricted_root_key=key, restricted_root_id=compute_restricted_root_id(key)
    )
    sidecar, valid_d = _build_valid_replayed_oracle_input(ctx, 0, key, realization_index=real_idx)
    orig_scen_id = valid_d["release_binding"]["scenario_id"]

    # 1. Eviction before initial lookup -> INDEX_MISMATCH
    adm_before = it.admit_release_candidate_intake(
        raw_public_sidecar=sidecar,
        research_json_bytes=_j(valid_d),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=real_idx,
    )
    with it._TRUSTED_ADMISSIONS_LOCK:
        it._TRUSTED_ADMISSIONS.pop(adm_before.admission_token, None)
    with pytest.raises(OracleIngressError) as ei0:
        rmod.verify_trusted_replay_input(
            admitted=adm_before, root_provider=_CountingProvider(root_ctx)
        )
    assert ei0.value.code == "INDEX_MISMATCH"

    # 2. Eviction during provider -> INVALID_AUXILIARY_LATENT with authenticated identity
    adm_during = it.admit_release_candidate_intake(
        raw_public_sidecar=sidecar,
        research_json_bytes=_j(valid_d),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=real_idx,
    )

    class _EvictProv:
        def get_restricted_root(self) -> RestrictedRootContext:
            with it._TRUSTED_ADMISSIONS_LOCK:
                it._TRUSTED_ADMISSIONS.pop(adm_during.admission_token, None)
            return root_ctx

    with pytest.raises(OracleReplayError) as ei_dur:
        rmod.verify_trusted_replay_input(admitted=adm_during, root_provider=_EvictProv())
    assert ei_dur.value.code == "INVALID_AUXILIARY_LATENT"
    assert ei_dur.value.scenario_id == orig_scen_id
    assert ei_dur.value.realization_index == real_idx
    assert ei_dur.value.identity_authenticated is True

    # 3. Eviction after _verify_trusted_admission_binding -> valid replay succeeds
    adm_after = it.admit_release_candidate_intake(
        raw_public_sidecar=sidecar,
        research_json_bytes=_j(valid_d),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=real_idx,
    )
    orig_verify = it._verify_trusted_admission_binding

    def _evict_after(rec: it.AdmittedReleaseIntake) -> it.RetainedAdmissionIdentity:
        identity = orig_verify(rec)
        with it._TRUSTED_ADMISSIONS_LOCK:
            it._TRUSTED_ADMISSIONS.pop(rec.admission_token, None)
        return identity

    monkeypatch.setattr(it, "_verify_trusted_admission_binding", _evict_after)
    ok_out = rmod.verify_trusted_replay_input(
        admitted=adm_after, root_provider=_CountingProvider(root_ctx)
    )
    assert ok_out is not None
    assert ok_out.replay_provenance.realization_index == real_idx


def test_m3_r7_lower_level_replay_utilities_report_absent_identity() -> None:
    # 1. compute_restricted_root_id on invalid key -> absent identity, unauthenticated
    with pytest.raises(OracleReplayError) as ei_key:
        compute_restricted_root_id(b"short")
    assert ei_key.value.code == "UNTRUSTED_ROOT"
    assert ei_key.value.scenario_id is None
    assert ei_key.value.realization_index is None
    assert ei_key.value.identity_authenticated is False

    # 2. RestrictedRootContext mismatch -> absent identity, unauthenticated
    with pytest.raises(OracleReplayError) as ei_ctx:
        RestrictedRootContext(b"\x01" * 32, "root-0000000000000000")
    assert ei_ctx.value.code == "UNTRUSTED_ROOT"
    assert ei_ctx.value.scenario_id is None
    assert ei_ctx.value.realization_index is None
    assert ei_ctx.value.identity_authenticated is False

    # 3. RestrictedReplayStream with invalid root_context -> absent identity, unauthenticated
    with pytest.raises(OracleReplayError) as ei_stream:
        RestrictedReplayStream(
            root_context="not-a-context",  # type: ignore[arg-type]
            pairing_key="fixture-key",
            realization_index=0,
        )
    assert ei_stream.value.code == "UNTRUSTED_ROOT"
    assert ei_stream.value.scenario_id is None
    assert ei_stream.value.realization_index is None
    assert ei_stream.value.identity_authenticated is False

    # 4. PrefixCursor exhaustion without authenticated admission -> absent identity, unauthenticated
    cur = PrefixCursor(
        pairing_key="fixture-key",
        realization_index=7,
        domain="resource_latent",
        entity_id="res-01",
        sub_id=0,
        step_index=-1,
        counter=REPLAY_COUNTER_LIMIT,
    )
    with pytest.raises(OracleReplayError) as ei_exh:
        cur.next_word(b"\x01" * 32)
    assert ei_exh.value.code == "REPLAY_EXHAUSTED"
    assert ei_exh.value.scenario_id is None
    assert ei_exh.value.realization_index is None
    assert ei_exh.value.identity_authenticated is False

    # 5. Direct OracleReplayError without verified provenance -> identity_authenticated is False
    direct_err = OracleReplayError(
        "REPLAY_MISMATCH",
        "unprovenanced error",
        scenario_id="a" * 64,
        realization_index=0,
    )
    assert direct_err.identity_authenticated is False

    # 6. Cannot set identity_authenticated=True with absent identity
    with pytest.raises(ValueError):
        OracleReplayError(
            "UNTRUSTED_ROOT",
            "invalid",
            scenario_id=None,
            realization_index=None,
            identity_authenticated=True,
        )

    # 7. Unbound receipt in lower-level construct_unlabeled_oracle_input -> absent identity
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    key = bytes.fromhex("45" * 32)
    sidecar, valid_d = _build_valid_replayed_oracle_input(ctx, 0, key, realization_index=1)
    adm = it.admit_release_candidate_intake(
        raw_public_sidecar=sidecar,
        research_json_bytes=_j(valid_d),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=1,
    )
    with pytest.raises(OracleReplayError) as ei_unbound:
        it.construct_unlabeled_oracle_input(replace(adm, admission_token="f" * 64))
    assert ei_unbound.value.scenario_id is None
    assert ei_unbound.value.realization_index is None
    assert ei_unbound.value.identity_authenticated is False
