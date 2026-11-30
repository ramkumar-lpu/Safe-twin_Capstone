"""Public configuration contracts for SAFE-TWIN (Phase 1).

These contracts define the strict allowlisted public configuration boundary
(`EffectiveConfig`) consumed by the production engine. Restricted research fields
(e.g., `c_true`, `harm_label`, `latent_state`, `cohort`, `sampling_stratum`, `rho`)
are explicitly prohibited at both top-level and nested levels.
"""

from __future__ import annotations

import hashlib
import json
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, field_validator, model_validator

from safe_twin.contracts._common import (
    FORBIDDEN_RESEARCH_KEYS,
    SUPPORTED_SCHEMA_VERSIONS,
    check_finite,
    coerce_list_to_tuple,
    normalize_json_value,
    scan_forbidden_keys,
)

__all__ = [
    "FORBIDDEN_PUBLIC_KEYS",
    "SUPPORTED_SCHEMA_VERSIONS",
    "ComputeBudgetConfig",
    "EffectiveConfig",
    "EnvironmentModelConfig",
    "FidelitySettingsConfig",
    "PolicyReferenceConfig",
    "ReproducibilityConfig",
    "ReproducibilityHashes",
    "UncertaintySettingsConfig",
    "UnresolvedRequirementNotice",
]

FORBIDDEN_PUBLIC_KEYS: frozenset[str] = FORBIDDEN_RESEARCH_KEYS


class UnresolvedRequirementNotice(BaseModel):
    """Explicit notice for provisional or unresolved safety-critical requirements."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    key: str = Field(..., min_length=1, max_length=128)
    status: Literal["provisional", "pending_validation", "unavailable"]
    notes: str = Field(..., min_length=1, max_length=512)


class EnvironmentModelConfig(BaseModel):
    """Public environment model metadata (without latent research state)."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    model_type: Literal["synthetic_structured", "twin_snapshot"]
    is_synthetic: bool
    declared_support_enforced: bool = True


class FidelitySettingsConfig(BaseModel):
    """Provisional multi-fidelity simulation settings (independent of SandboxEngine)."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    enabled_tiers: Annotated[
        tuple[Literal["F0", "F1", "F2"], ...], BeforeValidator(coerce_list_to_tuple)
    ] = ("F0", "F1", "F2")
    f0_mode: str = Field(..., min_length=1, max_length=64)
    f1_mode: str = Field(..., min_length=1, max_length=64)
    f2_mode: str = Field(..., min_length=1, max_length=64)

    @field_validator("enabled_tiers")
    @classmethod
    def _non_empty_unique_tiers(
        cls, value: tuple[Literal["F0", "F1", "F2"], ...]
    ) -> tuple[Literal["F0", "F1", "F2"], ...]:
        if not value:
            raise ValueError("enabled_tiers must not be empty")
        if len(set(value)) != len(value):
            raise ValueError("enabled_tiers must not contain duplicates")
        return value


class ComputeBudgetConfig(BaseModel):
    """Computational budget bounds for simulation tiers."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    max_f0_ms: float = Field(..., gt=0.0, le=60_000.0)
    max_f1_ms: float = Field(..., gt=0.0, le=300_000.0)
    max_f2_ms: float = Field(..., gt=0.0, le=600_000.0)
    max_total_budget_units: float = Field(..., gt=0.0, le=10_000.0)

    @field_validator("max_f0_ms", "max_f1_ms", "max_f2_ms", "max_total_budget_units")
    @classmethod
    def _validate_finite(cls, value: float) -> float:
        return check_finite(value, "compute_budget")

    @model_validator(mode="after")
    def _validate_tier_ordering(self) -> ComputeBudgetConfig:
        if self.max_f0_ms > self.max_f1_ms:
            raise ValueError("max_f0_ms must be <= max_f1_ms")
        if self.max_f1_ms > self.max_f2_ms:
            raise ValueError("max_f1_ms must be <= max_f2_ms")
        return self


class PolicyReferenceConfig(BaseModel):
    """Safety policy bundle reference."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    policy_bundle_id: str = Field(..., min_length=1, max_length=128)
    policy_version: str = Field(..., min_length=1, max_length=64)
    fail_closed_default: bool = True

    @model_validator(mode="after")
    def _require_fail_closed(self) -> PolicyReferenceConfig:
        if not self.fail_closed_default:
            raise ValueError("fail_closed_default must be True")
        return self


class UncertaintySettingsConfig(BaseModel):
    """Pluggable uncertainty estimation configuration (formulas remain pending validation)."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    estimator_interface: str = Field(..., min_length=1, max_length=128)
    candidate_method: str = Field(..., min_length=1, max_length=128)
    calibration_status: Literal["pending_validation", "validated"] = "pending_validation"


class ReproducibilityConfig(BaseModel):
    """Deterministic seed and reproducibility mode."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    random_seed: int = Field(..., ge=0, le=2**31 - 1)
    deterministic_mode: bool = True


class ReproducibilityHashes(BaseModel):
    """Three-stage reproducibility hashes; unavailable hashes remain None (never fabricated)."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    core_config_sha256: str = Field(..., pattern=r"^[a-f0-9]{64}$")
    test_set_sha256: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")
    final_config_sha256: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")


class EffectiveConfig(BaseModel):
    """Public engine configuration projected via explicit allowlist from research/control config.

    Any configuration with unresolved safety-critical requirements is ineligible for
    production authorization (`is_production_eligible` must be False).
    """

    model_config = ConfigDict(
        strict=True, extra="forbid", frozen=True, revalidate_instances="always"
    )

    schema_version: str = Field(..., min_length=1, max_length=32)
    config_version: str = Field(..., min_length=1, max_length=64)
    environment_model: EnvironmentModelConfig
    supported_action_categories: Annotated[
        tuple[str, ...], BeforeValidator(coerce_list_to_tuple)
    ] = Field(..., min_length=1)
    fidelity_settings: FidelitySettingsConfig
    computational_budgets: ComputeBudgetConfig
    safety_policy: PolicyReferenceConfig
    uncertainty_settings: UncertaintySettingsConfig
    reproducibility: ReproducibilityConfig
    unresolved_requirements: Annotated[
        tuple[UnresolvedRequirementNotice, ...], BeforeValidator(coerce_list_to_tuple)
    ] = ()
    is_production_eligible: bool = False
    hashes: ReproducibilityHashes | None = None

    @model_validator(mode="before")
    @classmethod
    def _reject_forbidden_nested_keys(cls, data: object) -> object:
        scan_forbidden_keys(data)
        return data

    @field_validator("schema_version")
    @classmethod
    def _validate_schema_version(cls, value: str) -> str:
        if value not in SUPPORTED_SCHEMA_VERSIONS:
            raise ValueError(
                f"Unsupported schema_version '{value}'; supported: {SUPPORTED_SCHEMA_VERSIONS}"
            )
        return value

    @field_validator("supported_action_categories")
    @classmethod
    def _validate_action_categories(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        if len(set(value)) != len(value):
            raise ValueError("supported_action_categories must not contain duplicates")
        for item in value:
            if not item.strip():
                raise ValueError("Action category must not be blank")
        return value

    @model_validator(mode="after")
    def _enforce_production_eligibility_gate(self) -> EffectiveConfig:
        if self.is_production_eligible and (
            self.unresolved_requirements
            or self.environment_model.is_synthetic
            or self.uncertainty_settings.calibration_status != "validated"
        ):
            raise ValueError(
                "Configuration with unresolved safety-critical requirements, synthetic "
                "environment, or unvalidated uncertainty calibration cannot be production eligible"
            )
        if self.hashes is not None:
            payload = self.model_dump(mode="json", exclude={"hashes"})
            canonical_str = json.dumps(
                normalize_json_value(payload),
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=False,
                allow_nan=False,
            )
            expected_sha = hashlib.sha256(canonical_str.encode("utf-8")).hexdigest()
            if self.hashes.core_config_sha256 != expected_sha:
                raise ValueError(
                    "hashes.core_config_sha256 does not match canonical configuration digest"
                )
        return self
