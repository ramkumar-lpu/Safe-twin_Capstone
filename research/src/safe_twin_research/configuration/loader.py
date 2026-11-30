"""Restricted research configuration and amendment YAML loader."""

from __future__ import annotations

from pathlib import Path

from pydantic import ValidationError

from safe_twin.core.configuration.errors import ConfigurationValidationError
from safe_twin.core.configuration.loader import load_yaml_file
from safe_twin.core.configuration.validation import validate_finite_numbers
from safe_twin_research.configuration.schemas import AmendmentSpec, ResearchConfig

__all__ = ["load_amendment_file", "load_research_config"]


def load_research_config(config_path: Path, allowed_root: Path) -> ResearchConfig:
    """Safely load and validate a restricted ResearchConfig YAML file."""
    raw = load_yaml_file(config_path, allowed_root)
    validate_finite_numbers(raw)
    try:
        return ResearchConfig.model_validate(raw)
    except ValidationError as exc:
        raise ConfigurationValidationError(f"Invalid ResearchConfig: {exc}") from exc


def load_amendment_file(amendment_path: Path, allowed_root: Path) -> AmendmentSpec:
    """Safely load and validate an AmendmentSpec YAML file."""
    raw = load_yaml_file(amendment_path, allowed_root)
    validate_finite_numbers(raw)
    try:
        return AmendmentSpec.model_validate(raw)
    except ValidationError as exc:
        raise ConfigurationValidationError(f"Invalid AmendmentSpec: {exc}") from exc
