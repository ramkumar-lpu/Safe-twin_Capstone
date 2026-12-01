"""Phase 3B-R4 configuration-preflight and config.py branch-coverage tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from safe_twin.contracts.configuration import (
    EffectiveConfig,
    ReproducibilityConfig,
    UnresolvedRequirementNotice,
)
from safe_twin_research.configuration import load_research_config, project_to_effective_config
from safe_twin_research.scenarios import (
    APPROVED_EFFECTIVE_CONFIG_SHA256,
    GeneratorProfileConfig,
    ReleaseBindingError,
    load_release_record,
    verify_release_bindings,
)


def _load_valid_inputs(
    repo_root: Path,
) -> tuple[object, GeneratorProfileConfig, EffectiveConfig, bytes, bytes]:
    cfg_root = repo_root / "research" / "config"
    release = load_release_record(cfg_root / "phase_3b_release_record.yaml", cfg_root)
    research_cfg = load_research_config(cfg_root / "ground_truth.yaml", cfg_root)
    effective = project_to_effective_config(research_cfg)
    profile = GeneratorProfileConfig(
        profile_sha256=release.profile_sha256,
        effective_config_sha256=release.effective_config_sha256,
        lock_sha256=release.lock_sha256,
    )
    profile_bytes = (repo_root / release.profile_path).read_bytes()
    lock_bytes = (repo_root / "uv.lock").read_bytes()
    return release, profile, effective, profile_bytes, lock_bytes


@pytest.mark.unit
@pytest.mark.parametrize(
    "case_name",
    ["invalid_req_status", "out_of_range_seed", "multibyte_note_over_1024_utf8"],
)
def test_r4_config_preflight_rejects_before_recursive_model_validate(
    repo_root: Path, monkeypatch: pytest.MonkeyPatch, case_name: str
) -> None:
    """R4: Invalid status, out-of-range seed, and >1024 UTF-8 byte note reject pre-validate."""
    release, profile, effective, profile_bytes, lock_bytes = _load_valid_inputs(repo_root)
    base_kwargs = {
        "schema_version": effective.schema_version,
        "config_version": effective.config_version,
        "environment_model": effective.environment_model,
        "supported_action_categories": effective.supported_action_categories,
        "fidelity_settings": effective.fidelity_settings,
        "computational_budgets": effective.computational_budgets,
        "safety_policy": effective.safety_policy,
        "uncertainty_settings": effective.uncertainty_settings,
        "reproducibility": effective.reproducibility,
        "unresolved_requirements": effective.unresolved_requirements,
        "is_production_eligible": effective.is_production_eligible,
        "hashes": effective.hashes,
    }

    def _make_bad_cfg(**overrides: object) -> EffectiveConfig:
        merged: dict[str, object] = {**base_kwargs, **overrides}
        return EffectiveConfig.model_construct(**merged)  # type: ignore[arg-type]

    if case_name == "invalid_req_status":
        bad_req = UnresolvedRequirementNotice.model_construct(
            key="k",
            status="invalid_status",  # type: ignore[arg-type]
            notes="n",
        )
        bad_cfg = _make_bad_cfg(unresolved_requirements=(bad_req,))
    elif case_name == "out_of_range_seed":
        bad_rp = ReproducibilityConfig.model_construct(random_seed=-1, deterministic_mode=True)
        bad_cfg = _make_bad_cfg(reproducibility=bad_rp)
    else:
        bad_req = UnresolvedRequirementNotice.model_construct(
            key="k",
            status="provisional",
            notes="é" * 600,  # 600 chars, 1200 UTF-8 bytes
        )
        bad_cfg = _make_bad_cfg(unresolved_requirements=(bad_req,))

    monkeypatch.setattr(
        EffectiveConfig,
        "model_validate",
        classmethod(
            lambda *_a, **_kw: (_ for _ in ()).throw(
                AssertionError("EffectiveConfig.model_validate must not run")
            )
        ),
    )
    with pytest.raises(ReleaseBindingError):
        verify_release_bindings(
            release_record=release,  # type: ignore[arg-type]
            profile=profile,
            effective_config=bad_cfg,
            profile_bytes=profile_bytes,
            lock_bytes=lock_bytes,
        )


@pytest.mark.unit
def test_r4_approved_config_validates_and_matches_canonical_digest(repo_root: Path) -> None:
    """R4: Approved EffectiveConfig 0.2.2 validates and matches canonical digest."""
    release, profile, effective, profile_bytes, lock_bytes = _load_valid_inputs(repo_root)
    snap = verify_release_bindings(
        release_record=release,  # type: ignore[arg-type]
        profile=profile,
        effective_config=effective,
        profile_bytes=profile_bytes,
        lock_bytes=lock_bytes,
    )
    assert snap.effective_config_sha256 == APPROVED_EFFECTIVE_CONFIG_SHA256


@pytest.mark.unit
def test_r4_config_projection_all_scalar_container_and_hash_branches(
    repo_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """R4: Cover every scalar, container, hash, and surrogate branch in config.py."""
    from safe_twin.contracts.configuration import (
        ComputeBudgetConfig,
        EnvironmentModelConfig,
        FidelitySettingsConfig,
        PolicyReferenceConfig,
        ReproducibilityHashes,
        UncertaintySettingsConfig,
    )
    from safe_twin_research.scenarios.config import (
        APPROVED_CHECKPOINT,
        APPROVED_LOCK_SHA256,
        APPROVED_PROFILE_SHA256,
        Phase3BReleaseRecord,
    )

    release, profile, effective, profile_bytes, lock_bytes = _load_valid_inputs(repo_root)
    assert isinstance(release, Phase3BReleaseRecord)
    base_kwargs: dict[str, object] = {
        "schema_version": effective.schema_version,
        "config_version": effective.config_version,
        "environment_model": effective.environment_model,
        "supported_action_categories": effective.supported_action_categories,
        "fidelity_settings": effective.fidelity_settings,
        "computational_budgets": effective.computational_budgets,
        "safety_policy": effective.safety_policy,
        "uncertainty_settings": effective.uncertainty_settings,
        "reproducibility": effective.reproducibility,
        "unresolved_requirements": effective.unresolved_requirements,
        "is_production_eligible": effective.is_production_eligible,
        "hashes": effective.hashes,
    }

    def _bad_cfg(**overrides: object) -> EffectiveConfig:
        merged: dict[str, object] = {**base_kwargs, **overrides}
        return EffectiveConfig.model_construct(**merged)  # type: ignore[arg-type]

    bad_configs: list[EffectiveConfig] = [
        _bad_cfg(schema_version="1" * 20),
        _bad_cfg(is_production_eligible="no"),
        _bad_cfg(supported_action_categories=("A",) * 17),
        _bad_cfg(
            environment_model=EnvironmentModelConfig.model_construct(
                model_type="",  # type: ignore[arg-type]
                is_synthetic=True,
                declared_support_enforced=True,
            )
        ),
        _bad_cfg(
            environment_model=EnvironmentModelConfig.model_construct(
                model_type="synthetic_structured",
                is_synthetic="yes",  # type: ignore[arg-type]
                declared_support_enforced=True,
            )
        ),
        _bad_cfg(
            fidelity_settings=FidelitySettingsConfig.model_construct(
                enabled_tiers=(),
                f0_mode="m",
                f1_mode="m",
                f2_mode="m",
            )
        ),
        _bad_cfg(
            fidelity_settings=FidelitySettingsConfig.model_construct(
                enabled_tiers=("",),  # type: ignore[arg-type]
                f0_mode="m",
                f1_mode="m",
                f2_mode="m",
            )
        ),
        _bad_cfg(
            fidelity_settings=FidelitySettingsConfig.model_construct(
                enabled_tiers=("F0",),
                f0_mode="",
                f1_mode="m",
                f2_mode="m",
            )
        ),
        _bad_cfg(
            safety_policy=PolicyReferenceConfig.model_construct(
                policy_bundle_id="p",
                policy_version="v",
                fail_closed_default="yes",  # type: ignore[arg-type]
            )
        ),
        _bad_cfg(
            uncertainty_settings=UncertaintySettingsConfig.model_construct(
                estimator_interface="",
                candidate_method="m",
                calibration_status="pending_validation",
            )
        ),
        _bad_cfg(
            computational_budgets=ComputeBudgetConfig.model_construct(
                max_f0_ms=float("nan"),
                max_f1_ms=5000.0,
                max_f2_ms=30000.0,
                max_total_budget_units=100.0,
            )
        ),
        _bad_cfg(supported_action_categories=("",)),
        _bad_cfg(unresolved_requirements=("not-a-notice",)),
        _bad_cfg(
            unresolved_requirements=(
                UnresolvedRequirementNotice.model_construct(
                    key="k", status="provisional", notes="\ud800"
                ),
            )
        ),
        _bad_cfg(hashes={"bad": 1}),
        _bad_cfg(
            hashes=ReproducibilityHashes.model_construct(
                core_config_sha256="short", test_set_sha256=None, final_config_sha256=None
            )
        ),
        _bad_cfg(
            hashes=ReproducibilityHashes.model_construct(
                core_config_sha256="a" * 64, test_set_sha256="short", final_config_sha256=None
            )
        ),
    ]

    monkeypatch.setattr(
        EffectiveConfig,
        "model_validate",
        classmethod(
            lambda *_a, **_kw: (_ for _ in ()).throw(
                AssertionError("EffectiveConfig.model_validate must not run")
            )
        ),
    )
    for bad_cfg in bad_configs:
        with pytest.raises(ReleaseBindingError):
            verify_release_bindings(
                release_record=release,
                profile=profile,
                effective_config=bad_cfg,
                profile_bytes=profile_bytes,
                lock_bytes=lock_bytes,
            )
    monkeypatch.undo()

    # Non-EffectiveConfig & verify_release_bindings type/mismatch branches
    with pytest.raises(ReleaseBindingError):
        verify_release_bindings(
            release_record="bad",  # type: ignore[arg-type]
            profile=profile,
            effective_config=effective,
            profile_bytes=profile_bytes,
            lock_bytes=lock_bytes,
        )
    with pytest.raises(ReleaseBindingError):
        verify_release_bindings(
            release_record=release,
            profile="bad",  # type: ignore[arg-type]
            effective_config=effective,
            profile_bytes=profile_bytes,
            lock_bytes=lock_bytes,
        )
    with pytest.raises(ReleaseBindingError):
        verify_release_bindings(
            release_record=release,
            profile=profile,
            effective_config=effective,
            profile_bytes="bad",  # type: ignore[arg-type]
            lock_bytes=lock_bytes,
        )
    with pytest.raises(ReleaseBindingError):
        verify_release_bindings(
            release_record=release,
            profile=profile,
            effective_config="bad",  # type: ignore[arg-type]
            profile_bytes=profile_bytes,
            lock_bytes=lock_bytes,
        )

    # Profile mismatch with valid release_record
    bad_prof = GeneratorProfileConfig(
        foundation_checkpoint=APPROVED_CHECKPOINT,
        public_seed=42,
        candidate_count=999,
        profile_sha256=APPROVED_PROFILE_SHA256,
        effective_config_sha256=APPROVED_EFFECTIVE_CONFIG_SHA256,
        lock_sha256=APPROVED_LOCK_SHA256,
    )
    with pytest.raises(ReleaseBindingError, match="approved release facts"):
        verify_release_bindings(
            release_record=release,
            profile=bad_prof,
            effective_config=effective,
            profile_bytes=profile_bytes,
            lock_bytes=lock_bytes,
        )

    # EffectiveConfig with is_production_eligible=True, deterministic_mode=False, wrong version
    for mod_kwargs in (
        {"config_version": "0.2.3", "hashes": None},
        {"reproducibility": {"random_seed": 42, "deterministic_mode": False}, "hashes": None},
    ):
        alt_cfg = EffectiveConfig.model_validate(
            {**effective.model_dump(mode="python"), **mod_kwargs}
        )
        with pytest.raises(ReleaseBindingError):
            verify_release_bindings(
                release_record=release,
                profile=profile,
                effective_config=alt_cfg,
                profile_bytes=profile_bytes,
                lock_bytes=lock_bytes,
            )


@pytest.mark.unit
def test_r4_config_contained_reads_load_record_and_context_stability(
    repo_root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """R4: Cover _read_contained_raw_bytes errors, load_release_record, and context stability."""
    import errno
    import os

    from safe_twin_research.scenarios import authorize_phase_3b_release, generate_public
    from safe_twin_research.scenarios.config import _read_contained_raw_bytes

    root = tmp_path / "ws"
    sub = root / "sub"
    sub.mkdir(parents=True)
    ok_file = sub / "ok.txt"
    ok_file.write_bytes(b"hello")
    assert _read_contained_raw_bytes(Path("sub/ok.txt"), root) == b"hello"

    # Invalid roots & paths
    with pytest.raises(ReleaseBindingError):
        _read_contained_raw_bytes(Path("sub/ok.txt"), Path("relative"))
    with pytest.raises(ReleaseBindingError):
        _read_contained_raw_bytes(Path("../ok.txt"), root)
    with pytest.raises(ReleaseBindingError):
        _read_contained_raw_bytes(Path("/abs/path"), root)

    # Symlinked root ancestor, symlinked subdir, missing file, directory, >4MiB
    outside = tmp_path / "outside"
    outside.mkdir()
    anc_link = tmp_path / "anc_link"
    anc_link.symlink_to(outside, target_is_directory=True)
    with pytest.raises(ReleaseBindingError, match="root ancestor"):
        _read_contained_raw_bytes(Path("x.txt"), anc_link / "child")

    dir_link = root / "dir_link"
    dir_link.symlink_to(outside, target_is_directory=True)
    with pytest.raises(ReleaseBindingError, match="Symlink or invalid directory"):
        _read_contained_raw_bytes(Path("dir_link/x.txt"), root)

    with pytest.raises(ReleaseBindingError, match="Cannot open release artifact"):
        _read_contained_raw_bytes(Path("sub/missing.txt"), root)
    with pytest.raises(ReleaseBindingError, match="not a regular file"):
        _read_contained_raw_bytes(Path("sub"), root)

    big_file = sub / "big.bin"
    big_file.write_bytes(b"x" * (4 * 1024 * 1024 + 1))
    with pytest.raises(ReleaseBindingError, match="exceeds 4 MiB"):
        _read_contained_raw_bytes(Path("sub/big.bin"), root)

    # fdopen OSError cleanup & missing dir_fd support
    captured: list[int] = []

    def _bad_fdopen(fd: int, *_a: object, **_kw: object) -> object:
        captured.append(fd)
        raise OSError(errno.ENOMEM, "boom")

    monkeypatch.setattr(os, "fdopen", _bad_fdopen)
    with pytest.raises(ReleaseBindingError, match="Failed to wrap"):
        _read_contained_raw_bytes(Path("sub/ok.txt"), root)
    monkeypatch.undo()
    assert len(captured) == 1

    monkeypatch.setattr(os, "supports_dir_fd", set())
    with pytest.raises(ReleaseBindingError, match="dir_fd"):
        _read_contained_raw_bytes(Path("sub/ok.txt"), root)
    monkeypatch.undo()

    # Invalid release record YAML schema
    bad_rel_yaml = root / "bad_rel.yaml"
    bad_rel_yaml.write_text("approval_status: 'NOPE'\n", encoding="utf-8")
    with pytest.raises(ReleaseBindingError, match="Invalid Phase 3B release record"):
        load_release_record(bad_rel_yaml, root)

    # authorize_phase_3b_release non-abs & explicit effective_config + stability
    with pytest.raises(ReleaseBindingError, match="absolute"):
        authorize_phase_3b_release(Path("relative_ws"))
    _, _, eff, _, _ = _load_valid_inputs(repo_root)
    ctx = authorize_phase_3b_release(repo_root.resolve(), effective_config=eff)
    del eff
    assert generate_public(ctx, 0).scenario_id == (
        "8404857ccc2ced832f03315a3932c4889bd9af5c3aba6dd22a82d5387d75b437"
    )
