"""Restricted research configuration schemas and amendment models."""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, model_validator

from safe_twin.contracts._common import HEX64_PATTERN
from safe_twin.contracts.configuration import (
    SUPPORTED_SCHEMA_VERSIONS,
    ComputeBudgetConfig,
    EnvironmentModelConfig,
    FidelitySettingsConfig,
    PolicyReferenceConfig,
    ReproducibilityConfig,
    UncertaintySettingsConfig,
    UnresolvedRequirementNotice,
)

__all__ = [
    "AmendmentChange",
    "AmendmentResolutionAudit",
    "AmendmentSpec",
    "AmendmentStatus",
    "ApprovalEvidence",
    "BenchmarkFreezeMetadata",
    "HypotheticalAmendmentAssessment",
    "ResearchAmendmentMetadata",
    "ResearchConfig",
    "ResearchSamplingConfig",
    "ResolvedResearchState",
]


def _coerce_list_to_tuple(value: object) -> object:
    if isinstance(value, list):
        return tuple(value)
    return value


def _coerce_amendment_status(value: object) -> object:
    if isinstance(value, str) and not isinstance(value, AmendmentStatus):
        return AmendmentStatus(value)
    return value


class AmendmentStatus(StrEnum):
    """Explicit lifecycle states for research configuration amendments."""

    PROPOSED = "proposed"
    PROPOSED_NOT_ACCEPTED = "proposed_not_accepted"
    ACCEPTED = "accepted"
    REJECTED = "rejected"


class AmendmentChange(BaseModel):
    """Single atomic field modification proposed by an amendment."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    path: str = Field(..., min_length=1, max_length=128)
    new_value: float | int | str | bool


class AmendmentSpec(BaseModel):
    """Versioned amendment specification."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    amendment_id: str = Field(..., pattern=r"^A\d{3,}$")
    status: Annotated[AmendmentStatus, BeforeValidator(_coerce_amendment_status)]
    target_base_version: str = Field(..., min_length=1, max_length=64)
    resulting_version: str = Field(..., min_length=1, max_length=64)
    required_validation_gate: str = Field(..., min_length=1, max_length=128)
    rationale: str = Field(..., min_length=1, max_length=512)
    changes: Annotated[tuple[AmendmentChange, ...], BeforeValidator(_coerce_list_to_tuple)] = Field(
        ..., min_length=1
    )


class ResearchSamplingConfig(BaseModel):
    """Restricted research sampling parameters (never exposed in EffectiveConfig)."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    natural_harmful_prevalence_min: float = Field(..., ge=0.0, le=1.0)
    natural_harmful_prevalence_max: float = Field(..., ge=0.0, le=1.0)
    targeted_borderline_min: float = Field(..., ge=0.0, le=1.0)
    targeted_borderline_max: float = Field(..., ge=0.0, le=1.0)
    structural_subgroup_tags: int = Field(..., ge=1)
    correlated_subgroup_tags: int = Field(..., ge=1)
    balanced_rho_required: bool = True
    rho_target: float | None = Field(default=None, ge=-1.0, le=1.0)
    service_outputs_within_declared_support: bool = True
    restricted_oracle_fields: Annotated[tuple[str, ...], BeforeValidator(_coerce_list_to_tuple)]

    @model_validator(mode="after")
    def _validate_ranges(self) -> ResearchSamplingConfig:
        if self.natural_harmful_prevalence_min > self.natural_harmful_prevalence_max:
            raise ValueError(
                "natural_harmful_prevalence_min must be <= natural_harmful_prevalence_max"
            )
        if self.targeted_borderline_min > self.targeted_borderline_max:
            raise ValueError("targeted_borderline_min must be <= targeted_borderline_max")
        if not self.service_outputs_within_declared_support:
            raise ValueError("service_outputs_within_declared_support must be True")
        return self


class ResearchAmendmentMetadata(BaseModel):
    """Tracking metadata for base config amendments."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    active_amendment_ids: Annotated[tuple[str, ...], BeforeValidator(_coerce_list_to_tuple)] = ()
    pending_amendments: Annotated[tuple[str, ...], BeforeValidator(_coerce_list_to_tuple)] = ()
    amendment_approval_gate: str = Field(..., min_length=1, max_length=128)


class BenchmarkFreezeMetadata(BaseModel):
    """Benchmark freeze & statistical sufficiency status (never fabricated)."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    freeze_status: Literal["design_frozen_pending_validation", "frozen"]
    statistical_sufficiency: str = Field(..., min_length=1, max_length=128)
    test_set_sha256: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")
    final_config_sha256: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")


class ResearchConfig(BaseModel):
    """Restricted canonical research configuration (`ground_truth.yaml`)."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    schema_version: str = Field(..., min_length=1, max_length=32)
    effective_version: str = Field(..., min_length=1, max_length=64)
    proposed_version: str = Field(..., min_length=1, max_length=64)
    environment_model: EnvironmentModelConfig
    supported_action_categories: Annotated[
        tuple[str, ...], BeforeValidator(_coerce_list_to_tuple)
    ] = Field(..., min_length=1)
    fidelity_settings: FidelitySettingsConfig
    computational_budgets: ComputeBudgetConfig
    safety_policy: PolicyReferenceConfig
    uncertainty_settings: UncertaintySettingsConfig
    reproducibility: ReproducibilityConfig
    research_sampling: ResearchSamplingConfig
    amendment_metadata: ResearchAmendmentMetadata
    benchmark_freeze: BenchmarkFreezeMetadata
    unresolved_requirements: Annotated[
        tuple[UnresolvedRequirementNotice, ...], BeforeValidator(_coerce_list_to_tuple)
    ] = ()

    @model_validator(mode="after")
    def _validate_schema(self) -> ResearchConfig:
        if self.schema_version not in SUPPORTED_SCHEMA_VERSIONS:
            raise ValueError(f"Unsupported schema_version: {self.schema_version}")
        return self


class ApprovalEvidence(BaseModel):
    """External approval evidence bound to exact amendment and base configuration digests."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    amendment_id: str = Field(..., pattern=r"^A\d{3,}$")
    amendment_digest: str = Field(..., pattern=HEX64_PATTERN)
    base_version: str = Field(..., min_length=1, max_length=64)
    base_config_digest: str = Field(..., pattern=HEX64_PATTERN)
    satisfied_gate: str = Field(..., min_length=1, max_length=128)
    approved_by: str = Field(..., min_length=1, max_length=128)


class AmendmentResolutionAudit(BaseModel):
    """Audit record produced by deterministic amendment resolution."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    base_version: str
    base_config_digest: str = Field(..., pattern=HEX64_PATTERN)
    effective_version: str
    effective_config_digest: str = Field(..., pattern=HEX64_PATTERN)
    applied_amendment_ids: tuple[str, ...]
    unapplied_amendment_ids: tuple[str, ...]
    reasons: tuple[tuple[str, str], ...]


class ResolvedResearchState(BaseModel):
    """Immutable resolved research configuration paired with its amendment audit trail."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    base_config: ResearchConfig
    effective_research_config: ResearchConfig
    audit: AmendmentResolutionAudit


class HypotheticalAmendmentAssessment(BaseModel):
    """Explicitly non-authoritative assessment of a proposed amendment (never applies changes)."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    amendment_id: str
    amendment_digest: str = Field(..., pattern=HEX64_PATTERN)
    base_version: str
    base_config_digest: str = Field(..., pattern=HEX64_PATTERN)
    would_target_version: str
    target_paths: tuple[str, ...]
    compatible_with_base: bool
    is_authoritative: Literal[False] = False
    authorizes_effective_config: Literal[False] = False
    blocker: str = "no_trusted_approval_authority"
