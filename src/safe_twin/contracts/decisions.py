"""SafetyDecision contract enforcing fail-closed and non-executable invariants."""

from __future__ import annotations

import re
from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BeforeValidator, Field, field_validator, model_validator

from safe_twin.contracts._common import (
    SAFE_IDENTIFIER_PATTERN,
    VersionedContractModel,
    coerce_list_to_tuple,
)
from safe_twin.contracts.failures import FailureDetail, FailureReason

__all__ = ["DecisionVerdict", "SafetyDecision"]


class DecisionVerdict(StrEnum):
    """Supported SAFE-TWIN safety evaluation verdicts."""

    AUTHORIZE = "AUTHORIZE"
    REVIEW = "REVIEW"
    BLOCK = "BLOCK"


class SafetyDecision(VersionedContractModel):
    """Evidence-based safety decision (never an executable authorization token)."""

    decision_id: str = Field(..., pattern=SAFE_IDENTIFIER_PATTERN)
    verdict: DecisionVerdict
    failure_reasons: Annotated[tuple[FailureReason, ...], BeforeValidator(coerce_list_to_tuple)] = (
        Field(default=(), max_length=16)
    )
    failure_details: Annotated[tuple[FailureDetail, ...], BeforeValidator(coerce_list_to_tuple)] = (
        Field(default=(), max_length=16)
    )
    evidence_refs: Annotated[tuple[str, ...], BeforeValidator(coerce_list_to_tuple)] = Field(
        default=(), max_length=64
    )
    config_version: str = Field(..., min_length=1, max_length=64)
    is_executable_token: Literal[False] = False
    allows_automatic_execution: Literal[False] = False
    safety_disclaimer: str = (
        "Authorization is an evidence-based risk assessment and does not guarantee absolute "
        "safety. REVIEW decisions never permit automatic execution."
    )

    @field_validator("evidence_refs")
    @classmethod
    def _validate_evidence_refs(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        pat = re.compile(SAFE_IDENTIFIER_PATTERN)
        for item in value:
            if pat.match(item) is None:
                raise ValueError(f"Invalid evidence_ref: '{item}'")
        return value

    @model_validator(mode="after")
    def _enforce_decision_consistency(self) -> SafetyDecision:
        if (self.failure_reasons or self.failure_details) and (
            self.verdict == DecisionVerdict.AUTHORIZE
        ):
            raise ValueError("Failed or incomplete evaluation cannot produce AUTHORIZE verdict")
        if self.verdict == DecisionVerdict.AUTHORIZE and not self.evidence_refs:
            raise ValueError("AUTHORIZE verdict requires at least one validated evidence reference")
        return self
