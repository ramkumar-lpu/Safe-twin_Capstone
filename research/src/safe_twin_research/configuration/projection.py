"""Explicit allowlist projection from restricted ResearchConfig to public EffectiveConfig."""

from __future__ import annotations

from safe_twin.contracts.configuration import EffectiveConfig
from safe_twin.core.configuration.hashing import attach_core_config_hash
from safe_twin_research.configuration.schemas import ResearchConfig

__all__ = ["project_to_effective_config"]


def project_to_effective_config(research_config: ResearchConfig) -> EffectiveConfig:
    """Explicitly project only allowlisted public fields into EffectiveConfig.

    Never uses generic model_dump() + pop/delete of restricted keys.
    Restricted fields (c_true, harm_label, latent_state, cohort, sampling_stratum,
    rho, research_sampling, benchmark_freeze internals) are never copied.
    """
    public_config = EffectiveConfig(
        schema_version=research_config.schema_version,
        config_version=research_config.effective_version,
        environment_model=research_config.environment_model,
        supported_action_categories=research_config.supported_action_categories,
        fidelity_settings=research_config.fidelity_settings,
        computational_budgets=research_config.computational_budgets,
        safety_policy=research_config.safety_policy,
        uncertainty_settings=research_config.uncertainty_settings,
        reproducibility=research_config.reproducibility,
        unresolved_requirements=research_config.unresolved_requirements,
        is_production_eligible=False,
        hashes=None,
    )
    return attach_core_config_hash(public_config)
