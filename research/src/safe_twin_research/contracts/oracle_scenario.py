"""Restricted OracleScenario contract (exclusively within safe_twin_research)."""

from __future__ import annotations

from typing import Annotated

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, field_validator

from safe_twin.contracts._common import check_finite, coerce_list_to_tuple
from safe_twin.contracts.scenarios import EngineScenario

__all__ = ["OracleConsequence", "OracleScenario", "ResearchAttribute"]


class ResearchAttribute(BaseModel):
    """Research-only attribute entry (never exposed in public EngineScenario)."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    key: str = Field(..., min_length=1, max_length=128)
    value: str | int | float | bool

    @field_validator("value")
    @classmethod
    def _finite_if_float(cls, val: str | int | float | bool) -> str | int | float | bool:
        if isinstance(val, float):
            check_finite(val, "research_attribute.value")
        return val


class OracleConsequence(BaseModel):
    """Provisional ground-truth consequence representation (exact units pending approval)."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    c_true: float = Field(..., ge=0.0)
    unit_note: str = Field(default="provisional_unverified_ground_truth", min_length=1)
    affected_resource_ids: Annotated[tuple[str, ...], BeforeValidator(coerce_list_to_tuple)] = ()

    @field_validator("c_true")
    @classmethod
    def _finite_c_true(cls, value: float) -> float:
        return check_finite(value, "c_true")


class OracleScenario(BaseModel):
    """Restricted research scenario pairing public EngineScenario with hidden ground truth."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    engine_scenario: EngineScenario
    latent_state: Annotated[
        tuple[ResearchAttribute, ...], BeforeValidator(coerce_list_to_tuple)
    ] = ()
    ground_truth_consequence: OracleConsequence
    harm_label: bool
    sampling_stratum: str = Field(..., min_length=1, max_length=128)
    cohort: str = Field(..., min_length=1, max_length=128)
    rho: float | None = Field(default=None, ge=-1.0, le=1.0)
    research_only_parameters: Annotated[
        tuple[ResearchAttribute, ...], BeforeValidator(coerce_list_to_tuple)
    ] = ()

    @field_validator("rho")
    @classmethod
    def _finite_rho(cls, value: float | None) -> float | None:
        if value is not None:
            check_finite(value, "rho")
        return value
