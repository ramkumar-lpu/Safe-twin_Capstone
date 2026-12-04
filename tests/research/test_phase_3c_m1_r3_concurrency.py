"""Phase 3C M1-R3 deterministic concurrency and FIFO registry capacity tests."""

from __future__ import annotations

import json
import runpy
from pathlib import Path
from threading import Barrier, Event, Thread
from typing import Any

import pytest

from safe_twin_research.oracle import intake as it
from safe_twin_research.oracle.errors import OracleReplayError
from safe_twin_research.scenarios.config import authorize_phase_3b_release

_REPO_ROOT = Path(__file__).resolve().parents[2]
_m1_mod = runpy.run_path(
    str(_REPO_ROOT / "tests/research/test_phase_3c_m1_contracts_and_intake.py")
)
_make_oracle_input_dict = _m1_mod["_make_oracle_input_dict"]


def _j(obj: object) -> bytes:
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")


def _seed_registry(
    record: it._TrustedAdmissionRecord, count: int, *, first_token: str | None = None
) -> list[str]:
    tokens: list[str] = []
    with it._TRUSTED_ADMISSIONS_LOCK:
        it._TRUSTED_ADMISSIONS.clear()
        for idx in range(count):
            tok = first_token if (idx == 0 and first_token is not None) else f"seed-{idx:04d}"
            it._TRUSTED_ADMISSIONS[tok] = record
            tokens.append(tok)
    return tokens


def test_m1_r3_sequential_capacity_fifo_and_eviction() -> None:
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    sidecar, _, oracle_dict = _make_oracle_input_dict(ctx, 48)
    raw_research = _j(oracle_dict)

    def _admit() -> it.AdmittedReleaseIntake:
        return it.admit_release_candidate_intake(
            raw_public_sidecar=sidecar,
            research_json_bytes=raw_research,
            trusted_release_ctx=ctx,
            expected_index=48,
            expected_realization_index=0,
        )

    oldest = _admit()
    with it._TRUSTED_ADMISSIONS_LOCK:
        saved_state = list(it._TRUSTED_ADMISSIONS.items())
        record = it._TRUSTED_ADMISSIONS[oldest.admission_token]

    try:
        # 4094 seeded + oldest = 4095 (capacity - 1)
        _seed_registry(record, 4095, first_token=oldest.admission_token)
        assert len(it._TRUSTED_ADMISSIONS) == 4095

        # 4096th admission reaches exact capacity without evicting oldest
        at_cap = _admit()
        assert len(it._TRUSTED_ADMISSIONS) == it._MAX_RETAINED_ADMISSIONS == 4096
        assert it.construct_unlabeled_oracle_input(oldest).release_binding.candidate_index == 48

        # 4097th admission evicts oldest FIFO and retains cap at 4096
        plus_one = _admit()
        assert len(it._TRUSTED_ADMISSIONS) == 4096
        with pytest.raises(OracleReplayError) as exc_evicted:
            it.construct_unlabeled_oracle_input(oldest)
        assert exc_evicted.value.code == "INVALID_AUXILIARY_LATENT"
        assert it.construct_unlabeled_oracle_input(at_cap).release_binding.candidate_index == 48
        assert it.construct_unlabeled_oracle_input(plus_one).release_binding.candidate_index == 48
    finally:
        with it._TRUSTED_ADMISSIONS_LOCK:
            it._TRUSTED_ADMISSIONS.clear()
            it._TRUSTED_ADMISSIONS.update(saved_state)


def test_m1_r3_concurrent_admissions_at_4095_and_4096(monkeypatch: pytest.MonkeyPatch) -> None:
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    sidecar, _, oracle_dict = _make_oracle_input_dict(ctx, 0)
    raw_research = _j(oracle_dict)

    def _admit() -> it.AdmittedReleaseIntake:
        return it.admit_release_candidate_intake(
            raw_public_sidecar=sidecar,
            research_json_bytes=raw_research,
            trusted_release_ctx=ctx,
            expected_index=0,
            expected_realization_index=0,
        )

    base_receipt = _admit()
    with it._TRUSTED_ADMISSIONS_LOCK:
        saved_state = list(it._TRUSTED_ADMISSIONS.items())
        record = it._TRUSTED_ADMISSIONS[base_receipt.admission_token]

    try:

        def _run_concurrent_pair(initial_count: int) -> None:
            _seed_registry(record, initial_count)
            assert len(it._TRUSTED_ADMISSIONS) == initial_count

            # Deterministic barrier BEFORE acquiring _TRUSTED_ADMISSIONS_LOCK
            barrier = Barrier(2, timeout=15)
            orig_token_hex = it.secrets.token_hex

            def _synchronized_token_hex(nbytes: int = 32) -> str:
                tok = orig_token_hex(nbytes)
                barrier.wait()
                return tok

            monkeypatch.setattr(it.secrets, "token_hex", _synchronized_token_hex)

            results: list[it.AdmittedReleaseIntake] = []
            errors: list[BaseException] = []

            def _worker() -> None:
                try:
                    results.append(_admit())
                except BaseException as exc:  # pragma: no cover - defensive failure capture
                    errors.append(exc)

            threads = [Thread(target=_worker) for _ in range(2)]
            for th in threads:
                th.start()
            for th in threads:
                th.join(timeout=15)
                if th.is_alive():
                    pytest.fail("Concurrent admission worker timed out")

            monkeypatch.undo()
            assert not errors
            assert len(results) == 2
            assert len(it._TRUSTED_ADMISSIONS) == 4096
            assert "seed-0000" not in it._TRUSTED_ADMISSIONS
            for receipt in results:
                assert (
                    it.construct_unlabeled_oracle_input(receipt).release_binding.candidate_index
                    == 0
                )

        for initial_count in (4095, 4096):
            _run_concurrent_pair(initial_count)
    finally:
        with it._TRUSTED_ADMISSIONS_LOCK:
            it._TRUSTED_ADMISSIONS.clear()
            it._TRUSTED_ADMISSIONS.update(saved_state)


def test_m1_r3_concurrent_lookup_linearization_and_eviction(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    ctx = authorize_phase_3b_release(_REPO_ROOT)
    sidecar, _, oracle_dict = _make_oracle_input_dict(ctx, 0)
    raw_research = _j(oracle_dict)

    def _admit() -> it.AdmittedReleaseIntake:
        return it.admit_release_candidate_intake(
            raw_public_sidecar=sidecar,
            research_json_bytes=raw_research,
            trusted_release_ctx=ctx,
            expected_index=0,
            expected_realization_index=0,
        )

    target = _admit()
    with it._TRUSTED_ADMISSIONS_LOCK:
        saved_state = list(it._TRUSTED_ADMISSIONS.items())
        record = it._TRUSTED_ADMISSIONS[target.admission_token]

    try:
        # Target is the oldest entry in a full 4096-entry registry
        _seed_registry(record, 4096, first_token=target.admission_token)

        lookup_acquired = Event()
        eviction_done = Event()
        orig_verify = it._verify_trusted_admission_binding

        def _paused_verify(admitted: it.AdmittedReleaseIntake) -> it.RetainedAdmissionIdentity:
            identity = orig_verify(admitted)
            if admitted.admission_token == target.admission_token:
                lookup_acquired.set()
                if not eviction_done.wait(timeout=15):
                    raise TimeoutError("Timed out waiting for concurrent eviction")
            return identity

        monkeypatch.setattr(it, "_verify_trusted_admission_binding", _paused_verify)

        reader_out: list[Any] = []
        reader_err: list[BaseException] = []

        def _reader() -> None:
            try:
                reader_out.append(it.construct_unlabeled_oracle_input(target))
            except BaseException as exc:  # pragma: no cover - defensive failure capture
                reader_err.append(exc)

        th = Thread(target=_reader)
        th.start()
        if not lookup_acquired.wait(timeout=15):
            pytest.fail("Reader did not reach post-lookup pause in time")

        # Evict target while reader is paused after acquiring immutable _TrustedAdmissionRecord
        newer = _admit()
        assert target.admission_token not in it._TRUSTED_ADMISSIONS
        assert newer.admission_token in it._TRUSTED_ADMISSIONS
        eviction_done.set()

        th.join(timeout=15)
        if th.is_alive():
            pytest.fail("Reader thread timed out")
        monkeypatch.undo()

        assert not reader_err
        assert len(reader_out) == 1
        assert reader_out[0].release_binding.candidate_index == 0

        # Subsequent lookup after eviction fails cleanly with INVALID_AUXILIARY_LATENT
        with pytest.raises(OracleReplayError) as exc_after:
            it.construct_unlabeled_oracle_input(target)
        assert exc_after.value.code == "INVALID_AUXILIARY_LATENT"
    finally:
        with it._TRUSTED_ADMISSIONS_LOCK:
            it._TRUSTED_ADMISSIONS.clear()
            it._TRUSTED_ADMISSIONS.update(saved_state)
