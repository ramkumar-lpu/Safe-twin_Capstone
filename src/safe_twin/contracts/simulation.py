"""Provisional SimulationResult contracts (decoupled from SandboxEngine)."""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated

from pydantic import BeforeValidator, Field, field_validator, model_validator

from safe_twin.contracts._common import (
    SAFE_IDENTIFIER_PATTERN,
    StrictContractModel,
    VersionedContractModel,
    check_finite,
    coerce_list_to_tuple,
)
from safe_twin.contracts.failures import FailureDetail

__all__ = [
    "ConsequenceSummary",
    "FidelityLevel",
    "SimulationCost",
    "SimulationResult",
    "SimulationStatus",
]


class FidelityLevel(StrEnum):
    """Provisional simulation fidelity tiers (independent of SandboxEngine)."""

    F0 = "F0"
    F1 = "F1"
    F2 = "F2"


class SimulationStatus(StrEnum):
    """Execution status of a simulation stage."""

    COMPLETED = "completed"
    FAILED = "failed"
    ABORTED_BUDGET = "aborted_budget"
    NOT_EXECUTED = "not_executed"


class ConsequenceSummary(StrictContractModel):
    """Provisional predicted consequence summary (mathematical units pending approval)."""

    provisional_severity: float | None = Field(default=None, ge=0.0, le=1.0)
    affected_resource_ids: Annotated[tuple[str, ...], BeforeValidator(coerce_list_to_tuple)] = (
        Field(default=(), max_length=500)
    )
    unit_note: str = Field(default="provisional_unverified_unit", min_length=1, max_length=128)

    @field_validator("provisional_severity")
    @classmethod
    def _finite_severity(cls, value: float | None) -> float | None:
        if value is not None:
            check_finite(value, "provisional_severity")
        return value

    @field_validator("affected_resource_ids")
    @classmethod
    def _validate_resource_ids(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        import re

        pat = re.compile(SAFE_IDENTIFIER_PATTERN)
        for item in value:
            if pat.match(item) is None:
                raise ValueError(f"Invalid affected_resource_id: '{item}'")
        return value


class SimulationCost(StrictContractModel):
    """Provisional computational cost record."""

    budget_units_used: float = Field(..., ge=0.0, le=1_000_000.0)
    wall_clock_ms: float = Field(..., ge=0.0, le=3_600_000.0)

    @field_validator("budget_units_used", "wall_clock_ms")
    @classmethod
    def _finite_costs(cls, value: float) -> float:
        return check_finite(value, "simulation_cost")


class SimulationResult(VersionedContractModel):
    """Typed output contract for a single simulation fidelity stage."""

    fidelity: FidelityLevel
    status: SimulationStatus
    consequence: ConsequenceSummary | None = None
    cost: SimulationCost
    evidence_refs: Annotated[tuple[str, ...], BeforeValidator(coerce_list_to_tuple)] = Field(
        default=(), max_length=64
    )
    failure: FailureDetail | None = None
    model_version: str = Field(..., min_length=1, max_length=64)
    config_version: str = Field(..., min_length=1, max_length=64)

    @field_validator("evidence_refs")
    @classmethod
    def _validate_evidence_refs(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        import re

        pat = re.compile(SAFE_IDENTIFIER_PATTERN)
        for item in value:
            if pat.match(item) is None:
                raise ValueError(f"Invalid evidence_ref: '{item}'")
        return value

    @model_validator(mode="after")
    def _enforce_status_consistency(self) -> SimulationResult:
        if self.status != SimulationStatus.COMPLETED and self.failure is None:
            raise ValueError(f"SimulationResult with status '{self.status}' must include failure")
        if self.status == SimulationStatus.COMPLETED and self.failure is not None:
            raise ValueError("Completed SimulationResult must not include a failure record")
        if self.status == SimulationStatus.FAILED and self.consequence is not None:
            raise ValueError("Failed SimulationResult must not report a consequence summary")
        return self
