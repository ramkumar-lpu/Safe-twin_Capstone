"""Tests for secure YAML loading (F02) and strict EffectiveConfig validation (F06)."""

from pathlib import Path

import pytest

from safe_twin.contracts.configuration import EffectiveConfig
from safe_twin.core.configuration import (
    ConfigurationValidationError,
    DuplicateKeyError,
    InputLimitError,
    PathTraversalError,
    ProductionEligibilityError,
    SchemaVersionError,
    UnsafeYamlError,
    assert_production_eligible,
    attach_core_config_hash,
    load_yaml_file,
    parse_yaml_safely,
    resolve_safe_config_path,
    validate_effective_config,
)


def _valid_effective_dict() -> dict[str, object]:
    return {
        "schema_version": "1.0.0",
        "config_version": "0.2.2",
        "environment_model": {
            "model_type": "synthetic_structured",
            "is_synthetic": True,
            "declared_support_enforced": True,
        },
        "supported_action_categories": ["SCALE_SERVICE"],
        "fidelity_settings": {
            "enabled_tiers": ["F0", "F1", "F2"],
            "f0_mode": "structural",
            "f1_mode": "state_aware",
            "f2_mode": "probabilistic",
        },
        "computational_budgets": {
            "max_f0_ms": 500.0,
            "max_f1_ms": 5000.0,
            "max_f2_ms": 30000.0,
            "max_total_budget_units": 100.0,
        },
        "safety_policy": {
            "policy_bundle_id": "baseline",
            "policy_version": "0.2.2",
            "fail_closed_default": True,
        },
        "uncertainty_settings": {
            "estimator_interface": "IUncertaintyEstimator",
            "candidate_method": "ensemble",
            "calibration_status": "pending_validation",
        },
        "reproducibility": {
            "random_seed": 42,
            "deterministic_mode": True,
        },
        "unresolved_requirements": [
            {
                "key": "uncertainty_math",
                "status": "pending_validation",
                "notes": "Pending validation",
            }
        ],
        "is_production_eligible": False,
    }


@pytest.mark.unit
def test_valid_effective_config_loads() -> None:
    """Valid EffectiveConfig dictionary passes strict validation."""
    cfg = validate_effective_config(_valid_effective_dict())
    assert isinstance(cfg, EffectiveConfig)
    assert cfg.config_version == "0.2.2"
    assert cfg.is_production_eligible is False
    with pytest.raises(ProductionEligibilityError):
        assert_production_eligible(cfg)


@pytest.mark.unit
def test_mismatched_core_config_digest_rejected() -> None:
    """Supplied hashes.core_config_sha256 that does not match canonical bytes is rejected."""
    cfg = attach_core_config_hash(validate_effective_config(_valid_effective_dict()))
    assert cfg.hashes is not None
    data = cfg.model_dump(mode="python")
    data["hashes"] = {
        "core_config_sha256": "0" * 64,
        "test_set_sha256": None,
        "final_config_sha256": None,
    }
    with pytest.raises(ConfigurationValidationError, match="does not match canonical"):
        validate_effective_config(data)


@pytest.mark.unit
def test_missing_required_field_rejected() -> None:
    """Missing required field raises ConfigurationValidationError."""
    data = _valid_effective_dict()
    del data["config_version"]
    with pytest.raises(ConfigurationValidationError):
        validate_effective_config(data)


@pytest.mark.unit
def test_unknown_field_rejected() -> None:
    """Unknown extra field raises ConfigurationValidationError."""
    data = _valid_effective_dict()
    data["unexpected_extra_field"] = "forbidden"
    with pytest.raises(ConfigurationValidationError):
        validate_effective_config(data)


@pytest.mark.unit
def test_invalid_type_rejected() -> None:
    """Non-strict coerced types (e.g., string for int seed) are rejected."""
    data = _valid_effective_dict()
    repro = dict(data["reproducibility"])  # type: ignore[call-overload]
    repro["random_seed"] = "42"
    data["reproducibility"] = repro
    with pytest.raises(ConfigurationValidationError):
        validate_effective_config(data)


@pytest.mark.unit
def test_invalid_range_rejected() -> None:
    """Out-of-range numeric values are rejected."""
    data = _valid_effective_dict()
    budgets = dict(data["computational_budgets"])  # type: ignore[call-overload]
    budgets["max_f0_ms"] = -10.0
    data["computational_budgets"] = budgets
    with pytest.raises(ConfigurationValidationError):
        validate_effective_config(data)


@pytest.mark.unit
def test_unsupported_schema_version_rejected() -> None:
    """Unsupported schema_version raises SchemaVersionError."""
    data = _valid_effective_dict()
    data["schema_version"] = "99.0.0"
    with pytest.raises(SchemaVersionError):
        validate_effective_config(data)


@pytest.mark.unit
def test_cross_field_constraints_enforced() -> None:
    """Cross-field invariants (tier ordering & production eligibility gate) are enforced."""
    data = _valid_effective_dict()
    budgets = dict(data["computational_budgets"])  # type: ignore[call-overload]
    budgets["max_f0_ms"] = 10000.0
    data["computational_budgets"] = budgets
    with pytest.raises(ConfigurationValidationError):
        validate_effective_config(data)

    eligible_data = _valid_effective_dict()
    eligible_data["is_production_eligible"] = True
    with pytest.raises(ConfigurationValidationError):
        validate_effective_config(eligible_data)

    empty_tiers = _valid_effective_dict()
    empty_tiers["fidelity_settings"] = {
        "enabled_tiers": [],
        "f0_mode": "s",
        "f1_mode": "s",
        "f2_mode": "p",
    }
    with pytest.raises(ConfigurationValidationError, match="must not be empty"):
        validate_effective_config(empty_tiers)

    dup_tiers = _valid_effective_dict()
    dup_tiers["fidelity_settings"] = {
        "enabled_tiers": ["F0", "F0"],
        "f0_mode": "s",
        "f1_mode": "s",
        "f2_mode": "p",
    }
    with pytest.raises(ConfigurationValidationError, match="must not contain duplicates"):
        validate_effective_config(dup_tiers)

    bad_policy = _valid_effective_dict()
    bad_policy["safety_policy"] = {
        "policy_bundle_id": "b",
        "policy_version": "0.2.2",
        "fail_closed_default": False,
    }
    with pytest.raises(ConfigurationValidationError, match="fail_closed_default must be True"):
        validate_effective_config(bad_policy)

    dup_cats = _valid_effective_dict()
    dup_cats["supported_action_categories"] = ["SCALE_SERVICE", "SCALE_SERVICE"]
    with pytest.raises(ConfigurationValidationError, match="must not contain duplicates"):
        validate_effective_config(dup_cats)


@pytest.mark.unit
def test_duplicate_and_non_string_yaml_keys_rejected() -> None:
    """Duplicate YAML keys and non-string mapping keys (conflation risk) are rejected."""
    with pytest.raises(DuplicateKeyError):
        parse_yaml_safely("schema_version: '1.0.0'\nschema_version: '1.0.0'\n")
    with pytest.raises(ConfigurationValidationError, match="must be strings"):
        parse_yaml_safely("1: 'one'\n'1': 'str_one'\n")


@pytest.mark.unit
def test_unsafe_yaml_tags_and_aliases_rejected() -> None:
    """Unsafe YAML tags, anchors, recursive aliases, and alias expansion are rejected."""
    with pytest.raises(UnsafeYamlError):
        parse_yaml_safely("exploit: !!python/object/apply:os.system ['echo pwned']\n")
    with pytest.raises(UnsafeYamlError, match="anchors are forbidden"):
        parse_yaml_safely("a: &x [1, 2]\nb: *x\n")
    with pytest.raises(UnsafeYamlError, match="anchors are forbidden"):
        parse_yaml_safely("a: &self\n  child: *self\n")


@pytest.mark.unit
@pytest.mark.parametrize("bad_val", [float("nan"), float("inf"), float("-inf")])
def test_non_finite_values_rejected(bad_val: float) -> None:
    """NaN and Infinity values are rejected."""
    data = _valid_effective_dict()
    budgets = dict(data["computational_budgets"])  # type: ignore[call-overload]
    budgets["max_f0_ms"] = bad_val
    data["computational_budgets"] = budgets
    with pytest.raises(ConfigurationValidationError):
        validate_effective_config(data)


@pytest.mark.unit
def test_input_limits_encoding_and_path_traversal_rejected(tmp_path: Path) -> None:
    """Oversized inputs, node limits, nesting, bad UTF-8, and path traversal are rejected."""
    with pytest.raises(InputLimitError):
        parse_yaml_safely("a: 1\n", max_bytes=2)

    deep_yaml = "".join(f"{'  ' * i}k{i}:\n" for i in range(15)) + f"{'  ' * 15}leaf: 1\n"
    with pytest.raises(InputLimitError, match="nesting depth"):
        parse_yaml_safely(deep_yaml, max_depth=10)

    many_nodes = "\n".join(f"k{i}: {i}" for i in range(30))
    with pytest.raises(InputLimitError, match="node count"):
        parse_yaml_safely(many_nodes, max_nodes=20)

    root = tmp_path / "allowed"
    root.mkdir()
    outside = tmp_path / "secret.yaml"
    outside.write_text("schema_version: '1.0.0'\n", encoding="utf-8")
    with pytest.raises(PathTraversalError):
        load_yaml_file(Path("../secret.yaml"), root)

    big_file = root / "big.yaml"
    big_file.write_text("k: " + ("x" * 200) + "\n", encoding="utf-8")
    with pytest.raises(InputLimitError, match="maximum read limit"):
        load_yaml_file(Path("big.yaml"), root, max_bytes=64)

    bad_utf8 = root / "bad_encoding.yaml"
    bad_utf8.write_bytes(b"\xff\xfe\x00\x00")
    with pytest.raises(ConfigurationValidationError, match="valid UTF-8"):
        load_yaml_file(Path("bad_encoding.yaml"), root)

    with pytest.raises(ConfigurationValidationError, match="does not exist"):
        load_yaml_file(Path("missing.yaml"), root)

    with pytest.raises(
        ConfigurationValidationError, match="Top-level configuration must be a mapping"
    ):
        parse_yaml_safely("- item1\n- item2\n")


@pytest.mark.unit
def test_filesystem_containment_symlinks_non_regular_and_fd_cleanup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """F02: Reject parent/final/root symlinks, non-regular files, and clean up fds on error."""
    import errno
    import os

    root = tmp_path / "trusted_root"
    root.mkdir()
    sub = root / "sub"
    sub.mkdir()
    valid_file = sub / "ok.yaml"
    valid_file.write_text("schema_version: '1.0.0'\n", encoding="utf-8")
    assert load_yaml_file(Path("sub/ok.yaml"), root) == {"schema_version": "1.0.0"}
    assert load_yaml_file(valid_file, root) == {"schema_version": "1.0.0"}

    outside_dir = tmp_path / "outside"
    outside_dir.mkdir()
    outside_file = outside_dir / "secret.yaml"
    outside_file.write_text("schema_version: '1.0.0'\n", encoding="utf-8")

    # Parent directory symlink
    parent_link = root / "link_dir"
    parent_link.symlink_to(outside_dir, target_is_directory=True)
    with pytest.raises(PathTraversalError, match="parent directory"):
        load_yaml_file(Path("link_dir/secret.yaml"), root)

    # Final component symlink
    final_link = root / "final_link.yaml"
    final_link.symlink_to(outside_file)
    with pytest.raises(PathTraversalError, match="final component"):
        load_yaml_file(Path("final_link.yaml"), root)

    # Allowed root itself is a symlink
    root_link = tmp_path / "root_link"
    root_link.symlink_to(root, target_is_directory=True)
    with pytest.raises(PathTraversalError, match="must not be a symbolic link"):
        load_yaml_file(Path("sub/ok.yaml"), root_link)

    # Absolute path outside root
    with pytest.raises(PathTraversalError, match="escapes allowed root"):
        load_yaml_file(outside_file, root)

    # Non-regular file (directory and FIFO)
    with pytest.raises(ConfigurationValidationError, match="not a regular file"):
        load_yaml_file(Path("sub"), root)

    fifo_path = root / "pipe.yaml"
    os.mkfifo(fifo_path)
    with pytest.raises(ConfigurationValidationError, match="not a regular file"):
        load_yaml_file(Path("pipe.yaml"), root)

    # Error-path descriptor cleanup when os.fdopen fails
    captured_fds: list[int] = []
    real_fdopen = os.fdopen

    def _failing_fdopen(fd: int, *args: object, **kwargs: object) -> object:
        captured_fds.append(fd)
        raise OSError(errno.ENOMEM, "simulated fdopen failure")

    monkeypatch.setattr(os, "fdopen", _failing_fdopen)
    with pytest.raises(ConfigurationValidationError, match="Failed to wrap"):
        load_yaml_file(Path("sub/ok.yaml"), root)
    monkeypatch.setattr(os, "fdopen", real_fdopen)
    assert len(captured_fds) == 1
    with pytest.raises(OSError) as exc_info:
        os.fstat(captured_fds[0])
    assert exc_info.value.errno == errno.EBADF


@pytest.mark.unit
def test_root_trust_policy_rejects_symlink_ancestors_and_untrusted_roots(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """F02: Reject symlinked root ancestors, relative roots, '..', and unsupported dir_fd."""
    import errno
    import os

    outside_dir = tmp_path / "outside_root_target"
    outside_sub = outside_dir / "nested_root"
    outside_sub.mkdir(parents=True)
    target_yaml = outside_sub / "cfg.yaml"
    target_yaml.write_text("schema_version: '1.0.0'\n", encoding="utf-8")

    # Root ancestor symlink: ancestor_link -> outside_dir; allowed_root = ancestor_link/nested_root
    ancestor_link = tmp_path / "ancestor_link"
    ancestor_link.symlink_to(outside_dir, target_is_directory=True)
    untrusted_root = ancestor_link / "nested_root"

    with pytest.raises(PathTraversalError, match="rejected at 'ancestor_link'"):
        load_yaml_file(Path("cfg.yaml"), untrusted_root)
    with pytest.raises(PathTraversalError, match="rejected at 'ancestor_link'"):
        resolve_safe_config_path(Path("cfg.yaml"), untrusted_root)

    # Relative allowed_root rejected
    with pytest.raises(PathTraversalError, match="must be an absolute path"):
        load_yaml_file(Path("cfg.yaml"), Path("relative/root"))

    # '..' in allowed_root rejected
    with pytest.raises(PathTraversalError, match="traversal segments"):
        load_yaml_file(Path("cfg.yaml"), outside_sub / ".." / "nested_root")

    # Non-OSError from os.fdopen still closes descriptor cleanly
    real_root = tmp_path / "real_root"
    real_root.mkdir()
    (real_root / "ok.yaml").write_text("schema_version: '1.0.0'\n", encoding="utf-8")
    captured_fds: list[int] = []

    def _runtime_err_fdopen(fd: int, *args: object, **kwargs: object) -> object:
        captured_fds.append(fd)
        raise RuntimeError("unexpected fdopen runtime error")

    monkeypatch.setattr(os, "fdopen", _runtime_err_fdopen)
    with pytest.raises(ConfigurationValidationError, match="Failed to wrap"):
        load_yaml_file(Path("ok.yaml"), real_root)
    monkeypatch.undo()
    assert len(captured_fds) == 1
    with pytest.raises(OSError) as exc_info:
        os.fstat(captured_fds[0])
    assert exc_info.value.errno == errno.EBADF

    # Missing os.open in os.supports_dir_fd fails closed
    monkeypatch.setattr(os, "supports_dir_fd", set())
    with pytest.raises(ConfigurationValidationError, match="dir_fd containment"):
        load_yaml_file(Path("ok.yaml"), real_root)
