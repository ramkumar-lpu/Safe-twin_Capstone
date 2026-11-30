"""Typed UncertaintyEstimate contract (distinguishes available vs unknown/failed)."""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated

from pydantic import BeforeValidator, Field, field_validator, model_validator

from safe_twin.contracts._common import (
    VersionedContractModel,
    check_finite,
    coerce_list_to_tuple,
)
from safe_twin.contracts.failures import FailureDetail

__all__ = ["UncertaintyEstimate", "UncertaintyScale", "UncertaintyStatus"]


class UncertaintyStatus(StrEnum):
    """Explicit epistemic status of an uncertainty estimate."""

    AVAILABLE = "available"
    UNAVAILABLE = "unavailable"
    ESTIMATION_FAILED = "estimation_failed"
    UNSUPPORTED_METHOD = "unsupported_method"


class UncertaintyScale(StrEnum):
    """Declared numerical scale for uncertainty values (not assumed 0-1)."""

    BOUNDED_0_1 = "bounded_0_1"
    UNBOUNDED_NON_NEGATIVE = "unbounded_non_negative"
    NOT_APPLICABLE = "not_applicable"


class UncertaintyEstimate(VersionedContractModel):
    """Typed uncertainty representation; unknown uncertainty is never represented as 0.0."""

    status: UncertaintyStatus
    method_name: str = Field(..., min_length=1, max_length=128)
    scale: UncertaintyScale
    total_uncertainty: float | None = None
    epistemic_uncertainty: float | None = None
    aleatoric_uncertainty: float | None = None
    failure: FailureDetail | None = None
    limitations: Annotated[tuple[str, ...], BeforeValidator(coerce_list_to_tuple)] = Field(
        default=(), max_length=32
    )

    @field_validator("total_uncertainty", "epistemic_uncertainty", "aleatoric_uncertainty")
    @classmethod
    def _finite_if_present(cls, value: float | None) -> float | None:
        if value is not None:
            check_finite(value, "uncertainty_value")
        return value

    @model_validator(mode="after")
    def _validate_status_and_scale(self) -> UncertaintyEstimate:
        numeric_fields = (
            self.total_uncertainty,
            self.epistemic_uncertainty,
            self.aleatoric_uncertainty,
        )
        if self.status != UncertaintyStatus.AVAILABLE:
            if any(v is not None for v in numeric_fields):
                raise ValueError(
                    "Non-available UncertaintyEstimate must keep numeric fields as None "
                    "(unknown uncertainty must never be represented as zero)"
                )
            if self.status == UncertaintyStatus.ESTIMATION_FAILED and self.failure is None:
                raise ValueError("ESTIMATION_FAILED UncertaintyEstimate must include failure")
            return self

        if self.failure is not None:
            raise ValueError("AVAILABLE UncertaintyEstimate must not include a failure record")
        if self.total_uncertainty is None:
            raise ValueError("Available UncertaintyEstimate must specify total_uncertainty")
        if self.scale == UncertaintyScale.NOT_APPLICABLE:
            raise ValueError("Available UncertaintyEstimate cannot use NOT_APPLICABLE scale")

        for val in numeric_fields:
            if val is None:
                continue
            if self.scale == UncertaintyScale.BOUNDED_0_1 and not (0.0 <= val <= 1.0):
                raise ValueError(f"bounded_0_1 uncertainty value must be in [0, 1], got {val}")
            if self.scale == UncertaintyScale.UNBOUNDED_NON_NEGATIVE and val < 0.0:
                raise ValueError(f"unbounded_non_negative uncertainty must be >= 0, got {val}")
        return self
