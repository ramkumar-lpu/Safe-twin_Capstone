"""Minimal typed SandboxEvidence contract (Phase 10+ execution; NOT ground truth)."""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BeforeValidator, Field, field_validator

from safe_twin.contracts._common import (
    SAFE_IDENTIFIER_PATTERN,
    StrictContractModel,
    VersionedContractModel,
    check_finite,
    coerce_list_to_tuple,
)

__all__ = [
    "BehaviorCategory",
    "SandboxEvidence",
    "SandboxExecutionStatus",
    "SandboxResourceUsage",
]


class SandboxExecutionStatus(StrEnum):
    """Execution status of a future isolated SandboxEngine run."""

    SUCCEEDED = "succeeded"
    FAILED = "failed"
    TIMED_OUT = "timed_out"
    BLOCKED_BY_POLICY = "blocked_by_policy"
    NOT_RUN = "not_run"


class BehaviorCategory(StrEnum):
    """Categorized runtime observations (raw untrusted output is never trusted instructions)."""

    FILESYSTEM_WRITE = "filesystem_write"
    PROCESS_SPAWN = "process_spawn"
    NETWORK_EGRESS_ATTEMPT = "network_egress_attempt"
    PRIVILEGE_ESCALATION_ATTEMPT = "privilege_escalation_attempt"
    NONE_OBSERVED = "none_observed"


class SandboxResourceUsage(StrictContractModel):
    """Measured sandbox resource consumption."""

    cpu_ms: float = Field(..., ge=0.0, le=3_600_000.0)
    peak_memory_mb: float = Field(..., ge=0.0, le=65_536.0)
    wall_clock_ms: float = Field(..., ge=0.0, le=3_600_000.0)

    @field_validator("cpu_ms", "peak_memory_mb", "wall_clock_ms")
    @classmethod
    def _finite_usage(cls, value: float) -> float:
        return check_finite(value, "sandbox_resource_usage")


class SandboxEvidence(VersionedContractModel):
    """Typed runtime evidence from SandboxEngine (never equated with ground truth)."""

    evidence_id: str = Field(..., pattern=SAFE_IDENTIFIER_PATTERN)
    status: SandboxExecutionStatus
    observed_behaviors: Annotated[
        tuple[BehaviorCategory, ...], BeforeValidator(coerce_list_to_tuple)
    ] = ()
    resource_usage: SandboxResourceUsage
    timed_out: bool = False
    isolation_mode: Literal["none", "docker_hardened", "firecracker_candidate", "gvisor_candidate"]
    is_ground_truth: Literal[False] = False
