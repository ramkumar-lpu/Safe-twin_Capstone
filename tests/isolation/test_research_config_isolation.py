"""Tests enforcing strict separation between ResearchConfig and public EffectiveConfig."""

from pathlib import Path

import pytest

from safe_twin.contracts.configuration import FORBIDDEN_PUBLIC_KEYS, EffectiveConfig
from safe_twin.core.configuration.errors import PathTraversalError
from safe_twin_research.configuration import (
    load_amendment_file,
    load_research_config,
    project_to_effective_config,
)


@pytest.mark.isolation
@pytest.mark.parametrize("forbidden_key", sorted(FORBIDDEN_PUBLIC_KEYS))
def test_effective_config_rejects_hidden_fields_top_level_and_nested(forbidden_key: str) -> None:
    """EffectiveConfig must reject restricted keys both at top level and nested."""
    base_payload: dict[str, object] = {
        "schema_version": "1.0.0",
        "config_version": "0.2.2",
        "environment_model": {
            "model_type": "synthetic_structured",
            "is_synthetic": True,
            "declared_support_enforced": True,
        },
        "supported_action_categories": ["infrastructure_change"],
        "fidelity_settings": {
            "enabled_tiers": ["F0"],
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
        "reproducibility": {"random_seed": 42, "deterministic_mode": True},
    }

    top_level = dict(base_payload)
    top_level[forbidden_key] = "leaked"
    with pytest.raises(ValueError):
        EffectiveConfig.model_validate(top_level)

    nested = dict(base_payload)
    nested["unresolved_requirements"] = [
        {"key": "k", "status": "provisional", "notes": "n", forbidden_key: "leaked"}
    ]
    with pytest.raises(ValueError):
        EffectiveConfig.model_validate(nested)


@pytest.mark.isolation
def test_projection_from_ground_truth_excludes_research_metadata(repo_root: Path) -> None:
    """project_to_effective_config produces EffectiveConfig 0.2.2 with zero restricted fields."""
    cfg_root = repo_root / "research" / "config"
    research_cfg = load_research_config(cfg_root / "ground_truth.yaml", cfg_root)
    effective = project_to_effective_config(research_cfg)

    assert effective.config_version == "0.2.2"
    assert effective.is_production_eligible is False
    assert effective.hashes is not None
    assert len(effective.hashes.core_config_sha256) == 64
    assert effective.hashes.test_set_sha256 is None
    assert effective.hashes.final_config_sha256 is None

    serialized = effective.model_dump(mode="json")
    serialized_text = str(serialized)
    for forbidden in FORBIDDEN_PUBLIC_KEYS:
        assert forbidden not in serialized_text
    assert "research_sampling" not in serialized
    assert "benchmark_freeze" not in serialized


@pytest.mark.isolation
def test_research_loaders_enforce_root_trust_policy(repo_root: Path, tmp_path: Path) -> None:
    """F02: Research loaders reject symlinked root ancestors and relative roots."""
    cfg_root = repo_root / "research" / "config"
    ancestor_link = tmp_path / "research_ancestor_link"
    ancestor_link.symlink_to(repo_root / "research", target_is_directory=True)
    untrusted_root = ancestor_link / "config"

    with pytest.raises(PathTraversalError, match="rejected at 'research_ancestor_link'"):
        load_research_config(Path("ground_truth.yaml"), untrusted_root)
    with pytest.raises(PathTraversalError, match="rejected at 'research_ancestor_link'"):
        load_amendment_file(Path("amendments/A001.yaml"), untrusted_root)
    with pytest.raises(PathTraversalError, match="must be absolute"):
        load_research_config(Path("ground_truth.yaml"), Path("research/config"))
    with pytest.raises(PathTraversalError, match="must be absolute"):
        load_amendment_file(Path("amendments/A001.yaml"), Path("research/config"))
    assert cfg_root.is_absolute()
