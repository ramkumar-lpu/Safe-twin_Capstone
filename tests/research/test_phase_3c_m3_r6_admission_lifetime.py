"""Phase 3C-M3-R6 admission lifetime and single-lookup identity closure tests."""

from __future__ import annotations

import json
import runpy
from dataclasses import replace
from pathlib import Path

import pytest

from safe_twin_research.oracle import intake as it
from safe_twin_research.oracle import realization as rmod
from safe_twin_research.oracle.errors import (
    OracleIngressError,
    OracleInternalError,
    OracleReplayError,
)
from safe_twin_research.oracle.replay import RestrictedRootContext, compute_restricted_root_id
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
    def __init__(
        self,
        result: RestrictedRootContext | None = None,
        exc: BaseException | None = None,
    ) -> None:
        self._result = result
        self._exc = exc
        self.calls = 0

    def get_restricted_root(self) -> RestrictedRootContext:
        self.calls += 1
        if self._exc is not None:
            raise self._exc
        assert self._result is not None
        return self._result


@pytest.mark.parametrize("real_idx", [0, 1, 7, 999])
def test_m3_r6_post_verification_eviction_succeeds_across_indices(
    monkeypatch: pytest.MonkeyPatch,
    real_idx: int,
) -> None:
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    key = bytes.fromhex("38" * 32)
    root_ctx = RestrictedRootContext(
        restricted_root_key=key, restricted_root_id=compute_restricted_root_id(key)
    )
    sidecar, valid_d = _build_valid_replayed_oracle_input(ctx, 0, key, realization_index=real_idx)
    orig_scen_id = valid_d["release_binding"]["scenario_id"]
    adm = it.admit_release_candidate_intake(
        raw_public_sidecar=sidecar,
        research_json_bytes=_j(valid_d),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=real_idx,
    )

    orig_verify = it._verify_trusted_admission_binding

    def _evict_after_full_verify(rec: it.AdmittedReleaseIntake) -> it.RetainedAdmissionIdentity:
        identity = orig_verify(rec)
        with it._TRUSTED_ADMISSIONS_LOCK:
            it._TRUSTED_ADMISSIONS.pop(rec.admission_token, None)
        return identity

    monkeypatch.setattr(it, "_verify_trusted_admission_binding", _evict_after_full_verify)
    prov = _CountingProvider(result=root_ctx)
    verified = rmod.verify_trusted_replay_input(admitted=adm, root_provider=prov)
    assert prov.calls == 1
    assert verified is not None
    assert verified.engine_scenario.scenario_id == orig_scen_id
    assert verified.replay_provenance.realization_index == real_idx


@pytest.mark.parametrize("real_idx", [0, 7])
def test_m3_r6_eviction_boundaries_and_provenance_failure_preserve_identity(
    monkeypatch: pytest.MonkeyPatch,
    real_idx: int,
) -> None:
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    key = bytes.fromhex("39" * 32)
    root_ctx = RestrictedRootContext(
        restricted_root_key=key, restricted_root_id=compute_restricted_root_id(key)
    )
    sidecar, valid_d = _build_valid_replayed_oracle_input(ctx, 0, key, realization_index=real_idx)
    orig_scen_id = valid_d["release_binding"]["scenario_id"]

    # 1. Eviction before initial identity capture -> Stage 1 INDEX_MISMATCH, 0 provider calls
    adm_before = it.admit_release_candidate_intake(
        raw_public_sidecar=sidecar,
        research_json_bytes=_j(valid_d),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=real_idx,
    )
    with it._TRUSTED_ADMISSIONS_LOCK:
        it._TRUSTED_ADMISSIONS.pop(adm_before.admission_token, None)
    prov0 = _CountingProvider(result=root_ctx)
    with pytest.raises(OracleIngressError) as ei0:
        rmod.verify_trusted_replay_input(admitted=adm_before, root_provider=prov0)
    assert prov0.calls == 0
    assert ei0.value.code == "INDEX_MISMATCH"

    # 2. Eviction during provider access / before full binding -> INVALID_AUXILIARY_LATENT
    adm_during = it.admit_release_candidate_intake(
        raw_public_sidecar=sidecar,
        research_json_bytes=_j(valid_d),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=real_idx,
    )

    class _EvictDuringProvider:
        def __init__(self) -> None:
            self.calls = 0

        def get_restricted_root(self) -> RestrictedRootContext:
            self.calls += 1
            with it._TRUSTED_ADMISSIONS_LOCK:
                it._TRUSTED_ADMISSIONS.pop(adm_during.admission_token, None)
            return root_ctx

    ev_prov = _EvictDuringProvider()
    with pytest.raises(OracleReplayError) as ei_dur:
        rmod.verify_trusted_replay_input(admitted=adm_during, root_provider=ev_prov)
    assert ev_prov.calls == 1
    assert ei_dur.value.code == "INVALID_AUXILIARY_LATENT"
    assert ei_dur.value.scenario_id == orig_scen_id
    assert ei_dur.value.realization_index == real_idx

    # 3. Eviction after full binding verification + auxiliary/provenance mismatch -> true identity
    bad_prov_d = json.loads(json.dumps(valid_d))
    bad_prov_d["replay_provenance"]["realization_index"] = 998
    adm_bad_aux = it.admit_release_candidate_intake(
        raw_public_sidecar=sidecar,
        research_json_bytes=_j(bad_prov_d),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=real_idx,
    )
    orig_verify = it._verify_trusted_admission_binding

    def _evict_after_verify(rec: it.AdmittedReleaseIntake) -> it.RetainedAdmissionIdentity:
        identity = orig_verify(rec)
        with it._TRUSTED_ADMISSIONS_LOCK:
            it._TRUSTED_ADMISSIONS.pop(rec.admission_token, None)
        return identity

    monkeypatch.setattr(it, "_verify_trusted_admission_binding", _evict_after_verify)
    prov_aux = _CountingProvider(result=root_ctx)
    with pytest.raises(OracleReplayError) as ei_aux:
        rmod.verify_trusted_replay_input(admitted=adm_bad_aux, root_provider=prov_aux)
    assert prov_aux.calls == 1
    assert ei_aux.value.code == "INVALID_AUXILIARY_LATENT"
    assert ei_aux.value.scenario_id == orig_scen_id
    assert ei_aux.value.realization_index == real_idx


def test_m3_r6_unavailable_authenticated_identity_never_fabricated(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    key = bytes.fromhex("3a" * 32)
    root_ctx = RestrictedRootContext(
        restricted_root_key=key, restricted_root_id=compute_restricted_root_id(key)
    )
    sidecar, valid_d = _build_valid_replayed_oracle_input(ctx, 0, key, realization_index=7)
    orig_scen_id = valid_d["release_binding"]["scenario_id"]
    adm = it.admit_release_candidate_intake(
        raw_public_sidecar=sidecar,
        research_json_bytes=_j(valid_d),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=7,
    )

    # Lower-level helper on unbound receipt represents unavailable identity as None, never 0*64/0
    unbound = replace(adm, admission_token="f" * 64)
    with pytest.raises(OracleReplayError) as ei_unbound:
        it.construct_unlabeled_oracle_input(unbound)
    assert ei_unbound.value.code == "INVALID_AUXILIARY_LATENT"
    assert ei_unbound.value.scenario_id is None
    assert ei_unbound.value.realization_index is None
    assert ei_unbound.value.identity_authenticated is False

    # Mixed None/non-None OracleReplayError rejected
    with pytest.raises(ValueError):
        OracleReplayError(
            "INVALID_AUXILIARY_LATENT",
            "bad mixed identity",
            scenario_id=orig_scen_id,
            realization_index=None,
        )

    # Genuine internal fault still raises OracleInternalError with retained identity
    def _boom(*_a: object, **_kw: object) -> bytes:
        raise RuntimeError("boom")

    monkeypatch.setattr(rmod, "canonical_research_json_bytes", _boom)
    prov = _CountingProvider(result=root_ctx)
    with pytest.raises(OracleInternalError) as ei_int:
        rmod.verify_trusted_replay_input(admitted=adm, root_provider=prov)
    assert ei_int.value.scenario_id == orig_scen_id
    assert ei_int.value.realization_index == 7
