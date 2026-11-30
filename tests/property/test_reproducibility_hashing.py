"""Property-based and golden-fixture reproducibility/hashing tests (F06)."""

import hashlib
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from safe_twin.core.configuration.hashing import (
    compute_core_config_sha256,
    compute_final_config_sha256,
    compute_test_set_sha256,
)
from safe_twin.core.configuration.serialization import canonicalize_effective_config
from safe_twin.core.configuration.validation import validate_effective_config
from safe_twin_research.configuration import (
    AmendmentStatus,
    load_amendment_file,
    load_research_config,
    project_to_effective_config,
    resolve_amendments,
)


def _make_config(seed: int = 42, max_f0_ms: float = 500.0) -> dict[str, object]:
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
            "max_f0_ms": max_f0_ms,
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
        "reproducibility": {"random_seed": seed, "deterministic_mode": True},
    }


@pytest.mark.property
@given(
    seed1=st.integers(min_value=0, max_value=10_000),
    seed2=st.integers(min_value=0, max_value=10_000),
)
@settings(max_examples=50)
def test_hashing_determinism_and_sensitivity(seed1: int, seed2: int) -> None:
    """Identical configs produce identical hashes; distinct seeds produce distinct hashes."""
    c1_a = validate_effective_config(_make_config(seed=seed1))
    c1_b = validate_effective_config(_make_config(seed=seed1))
    assert canonicalize_effective_config(c1_a) == canonicalize_effective_config(c1_b)
    assert compute_core_config_sha256(c1_a) == compute_core_config_sha256(c1_b)

    if seed1 != seed2:
        c2 = validate_effective_config(_make_config(seed=seed2))
        assert compute_core_config_sha256(c1_a) != compute_core_config_sha256(c2)


@pytest.mark.unit
def test_golden_canonical_serialization_and_signed_zero_normalization() -> None:
    """F06: Golden canonical JSON bytes and signed-zero float normalization match SHA-256."""
    c_pos = validate_effective_config(_make_config(seed=42, max_f0_ms=500.0))
    expected_json = (
        b'{"computational_budgets":{"max_f0_ms":500.0,"max_f1_ms":5000.0,'
        b'"max_f2_ms":30000.0,"max_total_budget_units":100.0},"config_version":"0.2.2",'
        b'"environment_model":{"declared_support_enforced":true,"is_synthetic":true,'
        b'"model_type":"synthetic_structured"},"fidelity_settings":{"enabled_tiers":["F0","F1","F2"],'
        b'"f0_mode":"structural","f1_mode":"state_aware","f2_mode":"probabilistic"},'
        b'"is_production_eligible":false,"reproducibility":{"deterministic_mode":true,'
        b'"random_seed":42},"safety_policy":{"fail_closed_default":true,'
        b'"policy_bundle_id":"baseline","policy_version":"0.2.2"},"schema_version":"1.0.0",'
        b'"supported_action_categories":["SCALE_SERVICE"],"uncertainty_settings":{'
        b'"calibration_status":"pending_validation","candidate_method":"ensemble",'
        b'"estimator_interface":"IUncertaintyEstimator"},"unresolved_requirements":[]}'
    )
    actual_bytes = canonicalize_effective_config(c_pos)
    assert actual_bytes == expected_json
    assert compute_core_config_sha256(c_pos) == hashlib.sha256(expected_json).hexdigest()


@pytest.mark.unit
def test_amendment_resolution_is_order_independent_and_deterministic(repo_root: Path) -> None:
    """Amendment resolution produces identical EffectiveConfig hashes regardless of input order."""
    cfg_root = repo_root / "research" / "config"
    base = load_research_config(cfg_root / "ground_truth.yaml", cfg_root)
    a001 = load_amendment_file(cfg_root / "amendments" / "A001.yaml", cfg_root)
    a002 = a001.model_copy(
        update={
            "amendment_id": "A002",
            "status": AmendmentStatus.REJECTED,
        }
    )

    r_forward = resolve_amendments(base, [a001, a002])
    r_reverse = resolve_amendments(base, [a002, a001])

    e1 = project_to_effective_config(r_forward.effective_research_config)
    e2 = project_to_effective_config(r_reverse.effective_research_config)
    assert e1.hashes is not None and e2.hashes is not None
    assert e1.hashes.core_config_sha256 == e2.hashes.core_config_sha256


@pytest.mark.unit
def test_unavailable_benchmark_hashes_are_not_fabricated() -> None:
    """Phase 8 benchmark hashes must raise NotImplementedError rather than fabricating values."""
    with pytest.raises(NotImplementedError):
        compute_test_set_sha256()
    with pytest.raises(NotImplementedError):
        compute_final_config_sha256()
