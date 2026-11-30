"""Configuration validation helpers for SAFE-TWIN."""

from __future__ import annotations

import math
from collections.abc import Mapping

from pydantic import ValidationError

from safe_twin.contracts.configuration import EffectiveConfig
from safe_twin.core.configuration.errors import (
    ConfigurationValidationError,
    ProductionEligibilityError,
    SchemaVersionError,
)

__all__ = [
    "assert_production_eligible",
    "validate_effective_config",
    "validate_finite_numbers",
]


def validate_finite_numbers(value: object, path: str = "$") -> None:
    """Recursively reject NaN and +/-Infinity in numeric configuration values."""
    if isinstance(value, float) and not math.isfinite(value):
        raise ConfigurationValidationError(f"Non-finite floating point value {value!r} at {path}")
    if isinstance(value, Mapping):
        for k, v in value.items():
            validate_finite_numbers(v, f"{path}.{k}")
    elif isinstance(value, (list, tuple)):
        for idx, item in enumerate(value):
            validate_finite_numbers(item, f"{path}[{idx}]")


def validate_effective_config(raw_data: Mapping[str, object]) -> EffectiveConfig:
    """Validate raw mapping into an immutable EffectiveConfig."""
    validate_finite_numbers(raw_data)
    try:
        return EffectiveConfig.model_validate(raw_data)
    except ValidationError as exc:
        msg = str(exc)
        if "Unsupported schema_version" in msg:
            raise SchemaVersionError(msg) from exc
        raise ConfigurationValidationError(msg) from exc


def assert_production_eligible(config: EffectiveConfig) -> None:
    """Verify an EffectiveConfig is eligible for production authorization."""
    if not config.is_production_eligible or config.unresolved_requirements:
        raise ProductionEligibilityError(
            "Configuration is not eligible for production authorization due to unresolved "
            "safety-critical requirements or synthetic/unvalidated status."
        )
