"""Phase 3C-M3-R3 complete Stage 4 authenticated identity attribution tests."""

from __future__ import annotations

import json
import runpy
import traceback
from dataclasses import replace
from pathlib import Path
from typing import Any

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
    def __init__(self, result: Any = None, exc: BaseException | None = None) -> None:
        self._result = result
        self._exc = exc
        self.calls = 0

    def get_restricted_root(self) -> RestrictedRootContext:
        self.calls += 1
        if self._exc is not None:
            raise self._exc
        return self._result  # type: ignore[no-any-return]


def test_m3_r3_complete_stage4_authenticated_identity_attribution(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    key = bytes.fromhex("34" * 32)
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
    fake_scen = adm0.verified_scenario.model_copy(update={"scenario_id": "f" * 64})

    # 1. Valid provider + scenario/realization/combined substitution -> RETAINED identity
    for altered in (
        replace(adm0, verified_scenario=fake_scen),
        replace(adm0, expected_realization_index=7),
        replace(adm0, verified_scenario=fake_scen, expected_realization_index=7),
    ):
        prov = _CountingProvider(root_ctx)
        with pytest.raises(OracleReplayError) as exc_sub:
            verify_trusted_replay_input(admitted=altered, root_provider=prov)
        err = exc_sub.value
        assert err.code == "INVALID_AUXILIARY_LATENT"
        assert err.scenario_id == orig_scen_id
        assert err.realization_index == 0
        assert err.__cause__ is None and err.__context__ is None
        assert err.scenario_id != "f" * 64
        assert prov.calls == 1

    # 2. Invalid provider + combined substitution -> UNTRUSTED_ROOT with RETAINED identity
    p_bad = _CountingProvider(exc=RuntimeError("SECRET_DIAG_TEXT"))
    with pytest.raises(OracleReplayError) as exc_bad:
        verify_trusted_replay_input(
            admitted=replace(adm0, verified_scenario=fake_scen, expected_realization_index=7),
            root_provider=p_bad,
        )
    assert exc_bad.value.code == "UNTRUSTED_ROOT"
    assert exc_bad.value.scenario_id == orig_scen_id
    assert exc_bad.value.realization_index == 0
    assert "SECRET_DIAG_TEXT" not in "".join(traceback.format_exception(exc_bad.value))
    assert p_bad.calls == 1

    # 3. Deterministic eviction between identity capture and full receipt verification
    orig_construct = rmod.construct_unlabeled_oracle_input
    latent_calls = 0

    def _evict_before_full_check(rec: Any) -> Any:
        nonlocal latent_calls
        latent_calls += 1
        with _TRUSTED_ADMISSIONS_LOCK:
            _TRUSTED_ADMISSIONS.pop(rec.admission_token, None)
        return orig_construct(rec)

    monkeypatch.setattr(rmod, "construct_unlabeled_oracle_input", _evict_before_full_check)
    p_evict = _CountingProvider(root_ctx)
    with pytest.raises(OracleReplayError) as exc_evict:
        verify_trusted_replay_input(
            admitted=replace(adm0, verified_scenario=fake_scen, expected_realization_index=7),
            root_provider=p_evict,
        )
    monkeypatch.undo()
    assert exc_evict.value.code == "INVALID_AUXILIARY_LATENT"
    assert exc_evict.value.scenario_id == orig_scen_id
    assert exc_evict.value.realization_index == 0
    assert (p_evict.calls, latent_calls) == (1, 1)

    # 4. Initial expired token -> OracleIngressError(INDEX_MISMATCH, stage=1), 0 calls
    p_exp = _CountingProvider(root_ctx)
    with pytest.raises(OracleIngressError) as exc_exp:
        verify_trusted_replay_input(admitted=adm0, root_provider=p_exp)
    assert exc_exp.value.code == "INDEX_MISMATCH" and exc_exp.value.stage == 1
    assert p_exp.calls == 0

    # 5. Unexpected non-OracleReplayError during latent construction or regeneration is normalized
    adm_fresh = admit_release_candidate_intake(
        raw_public_sidecar=sidecar0,
        research_json_bytes=_j(valid_d),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=0,
    )
    monkeypatch.setattr(
        rmod,
        "construct_unlabeled_oracle_input",
        lambda _r: (_ for _ in ()).throw(RuntimeError("BOOM_LATENT_SECRET")),
    )
    with pytest.raises(OracleInternalError) as exc_norm1:
        verify_trusted_replay_input(admitted=adm_fresh, root_provider=_CountingProvider(root_ctx))
    assert (
        exc_norm1.value.scenario_id,
        exc_norm1.value.realization_index,
    ) == (
        orig_scen_id,
        0,
    )
    assert "BOOM_LATENT_SECRET" not in str(exc_norm1.value)
    monkeypatch.undo()

    monkeypatch.setattr(
        rmod,
        "generate_latent_realization",
        lambda **_kw: (_ for _ in ()).throw(RuntimeError("BOOM_REGEN_SECRET")),
    )
    with pytest.raises(OracleInternalError) as exc_norm2:
        verify_trusted_replay_input(admitted=adm_fresh, root_provider=_CountingProvider(root_ctx))
    assert (
        exc_norm2.value.scenario_id,
        exc_norm2.value.realization_index,
    ) == (
        orig_scen_id,
        0,
    )
    assert "BOOM_REGEN_SECRET" not in str(exc_norm2.value)
    monkeypatch.undo()

    # 6. Valid replay succeeds
    assert verify_trusted_replay_input(
        admitted=adm_fresh, root_provider=_CountingProvider(root_ctx)
    )


def test_r4_auxiliary_diagnostic_boundary() -> None:
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    key = bytes(32)
    provider = _CountingProvider(RestrictedRootContext(key, compute_restricted_root_id(key)))
    sidecar, data = _build_valid_replayed_oracle_input(ctx, 0, key)
    marker = "STERILE_VALIDATOR_MARKER"
    data["latent_resources"][0]["start_delay_s"] = marker
    admitted = admit_release_candidate_intake(
        raw_public_sidecar=sidecar,
        research_json_bytes=_j(data),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=0,
    )
    with pytest.raises(OracleReplayError) as failure:
        verify_trusted_replay_input(admitted=admitted, root_provider=provider)
    err = failure.value
    assert err.code == "INVALID_AUXILIARY_LATENT"
    assert err.scenario_id == admitted.verified_scenario.scenario_id
    assert marker not in str(err) + repr(err.args) + "".join(traceback.format_exception(err))
    assert err.__cause__ is None and err.__context__ is None


@pytest.mark.parametrize("target", ["compute_restricted_root_id", "canonical_research_json_bytes"])
def test_r4_internal_fault_aborts_replay(target: str, monkeypatch: pytest.MonkeyPatch) -> None:
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    key = bytes(32)
    provider = _CountingProvider(RestrictedRootContext(key, compute_restricted_root_id(key)))
    sidecar, data = _build_valid_replayed_oracle_input(ctx, 0, key)
    admitted = admit_release_candidate_intake(
        raw_public_sidecar=sidecar,
        research_json_bytes=_j(data),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=0,
    )
    marker = "STERILE_INTERNAL_MARKER"

    def fail(*args: object) -> None:
        raise RuntimeError(marker)

    monkeypatch.setattr(rmod, target, fail)
    with pytest.raises(OracleInternalError) as failure:
        verify_trusted_replay_input(admitted=admitted, root_provider=provider)
    err = failure.value
    assert err.scenario_id == admitted.verified_scenario.scenario_id and err.realization_index == 0
    assert marker not in str(err) + repr(err.args) + "".join(traceback.format_exception(err))
    assert err.__cause__ is None and err.__context__ is None
