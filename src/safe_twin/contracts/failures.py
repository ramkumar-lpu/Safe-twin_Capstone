"""Failure taxonomy contracts for SAFE-TWIN (nine approved failure classes)."""

from __future__ import annotations

from enum import StrEnum

from pydantic import Field

from safe_twin.contracts._common import StrictContractModel

__all__ = ["FailureDetail", "FailureReason"]


class FailureReason(StrEnum):
    """Approved nine-class failure taxonomy; no failure may yield AUTHORIZE."""

    POLICY_VIOLATION = "policy_violation"
    UNSUPPORTED_ACTION = "unsupported_action"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"
    UNCERTAINTY_THRESHOLD_EXCEEDED = "uncertainty_threshold_exceeded"
    COMPUTE_BUDGET_EXHAUSTED = "compute_budget_exhausted"
    SIMULATION_FAILURE = "simulation_failure"
    SANDBOX_FAILURE = "sandbox_failure"
    INFRASTRUCTURE_UNAVAILABLE = "infrastructure_unavailable"
    STALE_ENVIRONMENT_SNAPSHOT = "stale_environment_snapshot"


class FailureDetail(StrictContractModel):
    """Structured failure record attached to simulation, uncertainty, decision, or trace."""

    reason: FailureReason
    message: str = Field(..., min_length=1, max_length=512)
    stage: str | None = Field(default=None, min_length=1, max_length=64)
