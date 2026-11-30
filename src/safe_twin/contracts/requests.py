"""DecisionRequest and computational budget contracts with cross-contract bindings."""

from __future__ import annotations

from typing import Literal

from pydantic import Field, field_validator, model_validator

from safe_twin.contracts._common import (
    SAFE_IDENTIFIER_PATTERN,
    StrictContractModel,
    VersionedContractModel,
    check_finite,
)
from safe_twin.contracts.configuration import EffectiveConfig
from safe_twin.contracts.scenarios import EngineScenario

__all__ = ["ComputeBudget", "DecisionRequest", "EvaluationContext"]


class ComputeBudget(StrictContractModel):
    """Strictly positive, finite computational budget (unit semantics provisional)."""

    amount: float = Field(..., gt=0.0, le=1_000_000.0)
    unit: Literal["provisional_compute_units"] = "provisional_compute_units"

    @field_validator("amount")
    @classmethod
    def _finite_positive(cls, value: float) -> float:
        return check_finite(value, "compute_budget.amount")


class EvaluationContext(StrictContractModel):
    """Tenant and principal context for an evaluation request."""

    tenant_id: str = Field(..., pattern=SAFE_IDENTIFIER_PATTERN)
    principal_id: str = Field(..., pattern=SAFE_IDENTIFIER_PATTERN)
    request_source: Literal["api", "cli", "sdk", "research_public_intake"]


class DecisionRequest(VersionedContractModel):
    """Strictly typed online evaluation request enforcing budget and action bindings."""

    request_id: str = Field(..., pattern=SAFE_IDENTIFIER_PATTERN)
    scenario: EngineScenario
    effective_config: EffectiveConfig
    compute_budget: ComputeBudget
    context: EvaluationContext

    @model_validator(mode="after")
    def _validate_request_bindings(self) -> DecisionRequest:
        max_units = self.effective_config.computational_budgets.max_total_budget_units
        if self.compute_budget.amount > max_units:
            raise ValueError(
                f"compute_budget.amount ({self.compute_budget.amount}) exceeds "
                f"effective_config max_total_budget_units ({max_units})"
            )
        action_cat = self.scenario.proposed_action.action_type.value
        if action_cat not in self.effective_config.supported_action_categories:
            raise ValueError(
                f"Action category '{action_cat}' is not in "
                "effective_config.supported_action_categories"
            )
        return self
