"""Phase 3C-M3-R2 targeted trust-boundary, provider-snapshot, and identity-lookup closure tests."""

from __future__ import annotations

import copy
import json
import runpy
import traceback
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from safe_twin_research.oracle import realization as rmod
from safe_twin_research.oracle.errors import OracleIngressError, OracleReplayError
from safe_twin_research.oracle.intake import (
    _TRUSTED_ADMISSIONS,
    _TRUSTED_ADMISSIONS_LOCK,
    RetainedAdmissionIdentity,
    admit_release_candidate_intake,
    resolve_trusted_admission_identity,
)
from safe_twin_research.oracle.realization import verify_trusted_replay_input
from safe_twin_research.oracle.replay import RestrictedRootContext, compute_restricted_root_id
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


class _ProviderStub:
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
# M3-02: Provider attribute capture, immutable snapshot & malformed contexts
# ---------------------------------------------------------------------------


def test_m3_r2_provider_snapshot_and_malformed_contexts(monkeypatch: pytest.MonkeyPatch) -> None:
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    key = bytes.fromhex("34" * 32)
    root_ctx = RestrictedRootContext(
        restricted_root_key=key, restricted_root_id=compute_restricted_root_id(key)
    )
    sidecar0, valid_d = _build_valid_replayed_oracle_input(ctx, 0, key, realization_index=0)
    adm_valid = admit_release_candidate_intake(
        raw_public_sidecar=sidecar0,
        research_json_bytes=_j(valid_d),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=0,
    )
    bad_aux_d = copy.deepcopy(valid_d)
    bad_aux_d["latent_resources"][0]["start_delay_s"] = 0
    adm_bad_aux = admit_release_candidate_intake(
        raw_public_sidecar=sidecar0,
        research_json_bytes=_j(bad_aux_d),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=0,
    )

    uninit = RestrictedRootContext.__new__(RestrictedRootContext)
    missing_key = RestrictedRootContext.__new__(RestrictedRootContext)
    object.__setattr__(missing_key, "restricted_root_id", root_ctx.restricted_root_id)
    missing_id = RestrictedRootContext.__new__(RestrictedRootContext)
    object.__setattr__(missing_id, "restricted_root_key", key)

    class _AttrFailCtx(RestrictedRootContext):
        @property
        def restricted_root_key(self) -> bytes:  # type: ignore[override]
            raise RuntimeError("ATTR_ACCESS_MARKER_SECRET")

    attr_fail = RestrictedRootContext.__new__(_AttrFailCtx)

    bad_key_type = copy.copy(root_ctx)
    object.__setattr__(bad_key_type, "restricted_root_key", "x" * 32)
    bad_key_len = copy.copy(root_ctx)
    object.__setattr__(bad_key_len, "restricted_root_key", b"short")
    bad_id_type = copy.copy(root_ctx)
    object.__setattr__(bad_id_type, "restricted_root_id", 12345)
    inconsistent_id = copy.copy(root_ctx)
    object.__setattr__(inconsistent_id, "restricted_root_id", "root-" + "0" * 16)

    for bad_obj in (
        None,
        "unrelated",
        SimpleNamespace(restricted_root_key=key, restricted_root_id=root_ctx.restricted_root_id),
        uninit,
        missing_key,
        missing_id,
        attr_fail,
        bad_key_type,
        bad_key_len,
        bad_id_type,
        inconsistent_id,
    ):
        for rec in (adm_valid, adm_bad_aux):
            prov = _ProviderStub(result=bad_obj)
            with pytest.raises(OracleReplayError) as exc_u:
                verify_trusted_replay_input(admitted=rec, root_provider=prov)
            err = exc_u.value
            assert err.code == "UNTRUSTED_ROOT"
            assert err.scenario_id == adm_valid.verified_scenario.scenario_id
            assert err.realization_index == 0
            assert prov.calls == 1
            assert "ATTR_ACCESS_MARKER_SECRET" not in str(err)
            assert "ATTR_ACCESS_MARKER_SECRET" not in "".join(traceback.format_exception(err))

    # Process-control BaseException is preserved
    with pytest.raises(KeyboardInterrupt):
        verify_trusted_replay_input(
            admitted=adm_valid, root_provider=_ProviderStub(exc=KeyboardInterrupt())
        )

    # Valid context passes an internally constructed immutable snapshot to regeneration
    seen_contexts: list[RestrictedRootContext] = []
    orig_stream_cls = rmod.RestrictedReplayStream

    def _capture_stream(*, root_context: RestrictedRootContext, **kw: Any) -> Any:
        seen_contexts.append(root_context)
        return orig_stream_cls(root_context=root_context, **kw)

    monkeypatch.setattr(rmod, "RestrictedReplayStream", _capture_stream)
    assert verify_trusted_replay_input(admitted=adm_valid, root_provider=_ProviderStub(root_ctx))
    assert len(seen_contexts) == 1
    assert seen_contexts[0] is not root_ctx
    assert seen_contexts[0] == root_ctx


# ---------------------------------------------------------------------------
# M3-03: Retained identity resolution, substitution, concurrency & precedence
# ---------------------------------------------------------------------------


def test_m3_r2_authenticated_identity_substitution_and_precedence(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    key = bytes.fromhex("34" * 32)
    other_key = bytes.fromhex("56" * 32)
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

    # Identity lookup returns retained identity even when receipt fields are replaced
    ident_ok = resolve_trusted_admission_identity(adm0)
    assert isinstance(ident_ok, RetainedAdmissionIdentity)
    assert (
        ident_ok.candidate_index,
        ident_ok.scenario_id,
        ident_ok.expected_realization_index,
    ) == (
        0,
        orig_scen_id,
        0,
    )

    fake_scen = adm0.verified_scenario.model_copy(update={"scenario_id": "f" * 64})
    for altered in (
        replace(adm0, verified_scenario=fake_scen),
        replace(adm0, expected_realization_index=7),
        replace(adm0, verified_scenario=fake_scen, expected_realization_index=7),
    ):
        ident_alt = resolve_trusted_admission_identity(altered)
        assert ident_alt == ident_ok
        # On provider failure, outward UNTRUSTED_ROOT uses retained identity, NOT substituted
        prov_fail = _ProviderStub(exc=RuntimeError("PROVIDER_SECRET_MARKER"))
        with pytest.raises(OracleReplayError) as exc_alt:
            verify_trusted_replay_input(admitted=altered, root_provider=prov_fail)
        assert exc_alt.value.code == "UNTRUSTED_ROOT"
        assert exc_alt.value.scenario_id == orig_scen_id
        assert exc_alt.value.realization_index == 0
        assert "PROVIDER_SECRET_MARKER" not in str(exc_alt.value)
        assert exc_alt.value.__cause__ is None and exc_alt.value.__context__ is None
        # With valid provider, full binding check still rejects the altered receipt
        with pytest.raises(OracleReplayError) as exc_full:
            verify_trusted_replay_input(admitted=altered, root_provider=_ProviderStub(root_ctx))
        assert exc_full.value.code == "INVALID_AUXILIARY_LATENT"

    # Unknown, empty, invalid-type, and expired tokens fail closed with zero provider calls
    for bad_token_rec in (
        replace(adm0, admission_token="0" * 64),
        replace(adm0, admission_token=""),
        replace(adm0, admission_token=123),  # type: ignore[arg-type]
    ):
        p_unused = _ProviderStub(root_ctx)
        with pytest.raises(OracleIngressError) as exc_tok:
            verify_trusted_replay_input(admitted=bad_token_rec, root_provider=p_unused)
        assert exc_tok.value.code == "INDEX_MISMATCH"
        assert p_unused.calls == 0

    adm_exp = admit_release_candidate_intake(
        raw_public_sidecar=sidecar0,
        research_json_bytes=_j(valid_d),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=0,
    )
    with _TRUSTED_ADMISSIONS_LOCK:
        _TRUSTED_ADMISSIONS.pop(adm_exp.admission_token, None)
    p_exp = _ProviderStub(root_ctx)
    with pytest.raises(OracleIngressError):
        verify_trusted_replay_input(admitted=adm_exp, root_provider=p_exp)
    assert p_exp.calls == 0

    # Concurrent identity lookups
    with ThreadPoolExecutor(max_workers=4) as pool:
        idents = list(pool.map(resolve_trusted_admission_identity, [adm0] * 8))
    assert all(it == ident_ok for it in idents)

    # Combined precedence call-count matrix (provider, latent, regen)
    latent_calls = 0
    regen_calls = 0
    orig_construct = rmod.construct_unlabeled_oracle_input
    orig_gen = rmod.generate_latent_realization

    def _cnt_construct(rec: Any) -> Any:
        nonlocal latent_calls
        latent_calls += 1
        return orig_construct(rec)

    def _cnt_gen(**kw: Any) -> Any:
        nonlocal regen_calls
        regen_calls += 1
        return orig_gen(**kw)

    monkeypatch.setattr(rmod, "construct_unlabeled_oracle_input", _cnt_construct)
    monkeypatch.setattr(rmod, "generate_latent_realization", _cnt_gen)

    # Wrong root ID without exhaustion -> REPLAY_MISMATCH (1, 1, 1)
    wrong_d = copy.deepcopy(valid_d)
    other_rid = compute_restricted_root_id(other_key)
    wrong_d["replay_provenance"]["restricted_root_id"] = other_rid
    wrong_d["replay_provenance"]["canonical_latent_sha256"] = canonical_research_sha256(
        restricted_latent_record_preimage_dict(
            release_binding=wrong_d["release_binding"],
            replay_protocol_version="safe-twin-oracle-replay-v0.1",
            oracle_model_version="safe-twin-oracle-model-v0.1",
            solver_policy_version="safe-twin-oracle-solver-v0.1",
            realization_index=0,
            restricted_root_id=other_rid,
            latent_resources=wrong_d["latent_resources"],
            latent_edges=wrong_d["latent_edges"],
            shock_resource_ids=tuple(wrong_d["shock_tensor"]["resource_ids"]),
            shock_values=tuple(tuple(r) for r in wrong_d["shock_tensor"]["values"]),
        )
    )
    adm_wrong = admit_release_candidate_intake(
        raw_public_sidecar=sidecar0,
        research_json_bytes=_j(wrong_d),
        trusted_release_ctx=ctx,
        expected_index=0,
        expected_realization_index=0,
    )
    p_w = _ProviderStub(root_ctx)
    with pytest.raises(OracleReplayError) as exc_w:
        verify_trusted_replay_input(admitted=adm_wrong, root_provider=p_w)
    assert exc_w.value.code == "REPLAY_MISMATCH"
    assert (p_w.calls, latent_calls, regen_calls) == (1, 1, 1)
