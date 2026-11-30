"""Auditable EngineTrace contract (strictly excludes restricted research fields)."""

from __future__ import annotations

import re
from typing import Annotated

from pydantic import BeforeValidator, Field, field_validator, model_validator

from safe_twin.contracts._common import (
    HEX64_PATTERN,
    SAFE_IDENTIFIER_PATTERN,
    StrictContractModel,
    VersionedContractModel,
    coerce_list_to_tuple,
)
from safe_twin.contracts.decisions import DecisionVerdict, SafetyDecision
from safe_twin.contracts.failures import FailureDetail
from safe_twin.contracts.simulation import (
    FidelityLevel,
    SimulationCost,
    SimulationResult,
    SimulationStatus,
)

__all__ = ["EngineTrace", "RefinementEvent"]


class RefinementEvent(StrictContractModel):
    """Record of an adaptive fidelity escalation event."""

    from_fidelity: FidelityLevel
    to_fidelity: FidelityLevel
    trigger_reason: str = Field(..., min_length=1, max_length=256)


class EngineTrace(VersionedContractModel):
    """Auditable online-engine evaluation trace (never carries Oracle/research internals)."""

    evaluation_id: str = Field(..., pattern=SAFE_IDENTIFIER_PATTERN)
    scenario_id: str = Field(..., pattern=HEX64_PATTERN)
    config_digest: str = Field(..., pattern=HEX64_PATTERN)
    action_digest: str = Field(..., pattern=HEX64_PATTERN)
    simulation_stages: Annotated[
        tuple[SimulationResult, ...], BeforeValidator(coerce_list_to_tuple)
    ] = Field(default=(), max_length=16)
    refinement_events: Annotated[
        tuple[RefinementEvent, ...], BeforeValidator(coerce_list_to_tuple)
    ] = Field(default=(), max_length=16)
    total_cost: SimulationCost
    decision: SafetyDecision
    failures: Annotated[tuple[FailureDetail, ...], BeforeValidator(coerce_list_to_tuple)] = Field(
        default=(), max_length=32
    )
    evidence_refs: Annotated[tuple[str, ...], BeforeValidator(coerce_list_to_tuple)] = Field(
        default=(), max_length=64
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
    def _enforce_trace_consistency(self) -> EngineTrace:
        for stage in self.simulation_stages:
            if stage.config_version != self.decision.config_version:
                raise ValueError(
                    f"Simulation stage config_version '{stage.config_version}' does not match "
                    f"decision.config_version '{self.decision.config_version}'"
                )
        if self.decision.verdict == DecisionVerdict.AUTHORIZE:
            if self.failures:
                raise ValueError("AUTHORIZE decision in EngineTrace must not carry trace failures")
            if not any(s.status == SimulationStatus.COMPLETED for s in self.simulation_stages):
                raise ValueError(
                    "AUTHORIZE decision in EngineTrace requires at least one COMPLETED stage"
                )
        return self
