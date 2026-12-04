"""Phase 3C-M3-R5 immutable retained-identity binding error regression tests."""

from __future__ import annotations

import json
import runpy
from dataclasses import replace
from pathlib import Path

import pytest

from safe_twin_research.oracle import realization as rmod
from safe_twin_research.oracle.errors import (
    OracleIngressError,
    OracleInternalError,
    OracleReplayError,
)
from safe_twin_research.oracle.intake import (
    _TRUSTED_ADMISSIONS,
    _TRUSTED_ADMISSIONS_LOCK,
    admit_release_candidate_intake,
)
from safe_twin_research.oracle.realization import verify_trusted_replay_input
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


def test_m3_r5_malformed_empty_wrong_type_and_substituted_ids() -> None:
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    key = bytes.fromhex("35" * 32)
    root_ctx = RestrictedRootContext(
        restricted_root_key=key, restricted_root_id=compute_restricted_root_id(key)
    )
    sidecar0, valid_d = _build_valid_replayed_oracle_input(ctx, 0, key, realization_index=0)
    orig_scen_id = valid_d["release_binding"]["scenario_id"]
    adm0 = admit_release_candidate_intake(
        raw_public_sidecar=sidecar0,
        research_json_bytes=_j(valid_d),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=0,
    )

    # 1. Original audit witness + malformed/empty/wrong-type scenario_id
    for bad_scen_id in ("invalid", "", "AUDITOR_MARK_NOT_HEX", 12345, None):
        bad_scen = adm0.verified_scenario.model_construct(
            **{**adm0.verified_scenario.__dict__, "scenario_id": bad_scen_id}
        )
        altered = replace(adm0, verified_scenario=bad_scen)
        prov = _CountingProvider(result=root_ctx)
        with pytest.raises(OracleReplayError) as ei:
            verify_trusted_replay_input(admitted=altered, root_provider=prov)
        assert prov.calls == 1
        assert ei.value.code == "INVALID_AUXILIARY_LATENT"
        assert ei.value.scenario_id == orig_scen_id
        assert ei.value.realization_index == 0

    # 2. Malformed and wrong-type realization identifiers
    for bad_real_idx in (-1, 1000, "0", True):
        altered = replace(adm0, expected_realization_index=bad_real_idx)  # type: ignore[arg-type]
        prov = _CountingProvider(result=root_ctx)
        with pytest.raises(OracleReplayError) as ei:
            verify_trusted_replay_input(admitted=altered, root_provider=prov)
        assert prov.calls == 1
        assert ei.value.code == "INVALID_AUXILIARY_LATENT"
        assert ei.value.scenario_id == orig_scen_id
        assert ei.value.realization_index == 0

    # 3. Valid-format substitutions (scenario only, realization only, combined)
    fake_scen = adm0.verified_scenario.model_copy(update={"scenario_id": "f" * 64})
    for altered in (
        replace(adm0, verified_scenario=fake_scen),
        replace(adm0, expected_realization_index=1),
        replace(adm0, verified_scenario=fake_scen, expected_realization_index=2),
    ):
        prov = _CountingProvider(result=root_ctx)
        with pytest.raises(OracleReplayError) as ei:
            verify_trusted_replay_input(admitted=altered, root_provider=prov)
        assert prov.calls == 1
        assert ei.value.code == "INVALID_AUXILIARY_LATENT"
        assert ei.value.scenario_id == orig_scen_id
        assert ei.value.realization_index == 0


def test_m3_r5_post_capture_eviction_provider_precedence_and_expiry() -> None:
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    key = bytes.fromhex("36" * 32)
    root_ctx = RestrictedRootContext(
        restricted_root_key=key, restricted_root_id=compute_restricted_root_id(key)
    )
    sidecar0, valid_d = _build_valid_replayed_oracle_input(ctx, 0, key, realization_index=0)
    orig_scen_id = valid_d["release_binding"]["scenario_id"]
    adm0 = admit_release_candidate_intake(
        raw_public_sidecar=sidecar0,
        research_json_bytes=_j(valid_d),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=0,
    )

    # Provider-check precedence: UNTRUSTED_ROOT before INVALID_AUXILIARY_LATENT
    bad_scen = adm0.verified_scenario.model_construct(
        **{**adm0.verified_scenario.__dict__, "scenario_id": "invalid"}
    )
    altered = replace(adm0, verified_scenario=bad_scen)
    bad_prov = _CountingProvider(exc=RuntimeError("provider offline"))
    with pytest.raises(OracleReplayError) as ei_prov:
        verify_trusted_replay_input(admitted=altered, root_provider=bad_prov)
    assert bad_prov.calls == 1
    assert ei_prov.value.code == "UNTRUSTED_ROOT"
    assert ei_prov.value.scenario_id == orig_scen_id
    assert ei_prov.value.realization_index == 0

    # Post-capture eviction: preserves captured authenticated identity
    class _EvictingProvider:
        def __init__(self, token: str, result: RestrictedRootContext) -> None:
            self._token = token
            self._result = result
            self.calls = 0

        def get_restricted_root(self) -> RestrictedRootContext:
            self.calls += 1
            with _TRUSTED_ADMISSIONS_LOCK:
                _TRUSTED_ADMISSIONS.pop(self._token, None)
            return self._result

    evict_prov = _EvictingProvider(adm0.admission_token, root_ctx)
    with pytest.raises(OracleReplayError) as ei_evict:
        verify_trusted_replay_input(admitted=altered, root_provider=evict_prov)
    assert evict_prov.calls == 1
    assert ei_evict.value.code == "INVALID_AUXILIARY_LATENT"
    assert ei_evict.value.scenario_id == orig_scen_id
    assert ei_evict.value.realization_index == 0

    # Subsequent call after eviction fails Stage 1 INDEX_MISMATCH with 0 provider calls
    reuse_prov = _CountingProvider(result=root_ctx)
    with pytest.raises(OracleIngressError) as ei_expired:
        verify_trusted_replay_input(admitted=adm0, root_provider=reuse_prov)
    assert reuse_prov.calls == 0
    assert ei_expired.value.code == "INDEX_MISMATCH"


def test_m3_r5_internal_faults_preserve_oracle_internal_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    key = bytes.fromhex("37" * 32)
    root_ctx = RestrictedRootContext(
        restricted_root_key=key, restricted_root_id=compute_restricted_root_id(key)
    )
    sidecar0, valid_d = _build_valid_replayed_oracle_input(ctx, 0, key, realization_index=0)
    orig_scen_id = valid_d["release_binding"]["scenario_id"]
    adm0 = admit_release_candidate_intake(
        raw_public_sidecar=sidecar0,
        research_json_bytes=_j(valid_d),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=0,
    )

    # 1. Unexpected construction fault -> OracleInternalError
    def _boom_construct(*_a: object, **_kw: object) -> object:
        raise ValueError("unexpected construction bug")

    monkeypatch.setattr(rmod, "construct_unlabeled_oracle_input", _boom_construct)
    prov1 = _CountingProvider(result=root_ctx)
    with pytest.raises(OracleInternalError) as ei1:
        verify_trusted_replay_input(admitted=adm0, root_provider=prov1)
    assert ei1.value.scenario_id == orig_scen_id
    assert ei1.value.realization_index == 0
    monkeypatch.undo()

    # 2. Unexpected serialization fault -> OracleInternalError
    def _boom_serialize(*_a: object, **_kw: object) -> bytes:
        raise ValueError("unexpected serialization bug")

    monkeypatch.setattr(rmod, "canonical_research_json_bytes", _boom_serialize)
    prov2 = _CountingProvider(result=root_ctx)
    with pytest.raises(OracleInternalError) as ei2:
        verify_trusted_replay_input(admitted=adm0, root_provider=prov2)
    assert ei2.value.scenario_id == orig_scen_id
    assert ei2.value.realization_index == 0
    monkeypatch.undo()

    # 3. Unexpected regeneration fault -> OracleInternalError
    def _boom_regen(*_a: object, **_kw: object) -> object:
        raise RuntimeError("unexpected regeneration bug")

    monkeypatch.setattr(rmod, "generate_latent_realization", _boom_regen)
    prov3 = _CountingProvider(result=root_ctx)
    with pytest.raises(OracleInternalError) as ei3:
        verify_trusted_replay_input(admitted=adm0, root_provider=prov3)
    assert ei3.value.scenario_id == orig_scen_id
    assert ei3.value.realization_index == 0
