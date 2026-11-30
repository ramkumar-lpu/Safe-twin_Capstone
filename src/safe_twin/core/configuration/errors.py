"""Typed configuration exception hierarchy for SAFE-TWIN."""

from __future__ import annotations

__all__ = [
    "ConfigurationError",
    "ConfigurationValidationError",
    "DuplicateKeyError",
    "InputLimitError",
    "PathTraversalError",
    "ProductionEligibilityError",
    "SchemaVersionError",
    "UnsafeYamlError",
]


class ConfigurationError(Exception):
    """Base exception for all configuration loading and validation errors."""


class UnsafeYamlError(ConfigurationError):
    """Raised when YAML contains unsafe tags or non-standard object constructors."""


class DuplicateKeyError(ConfigurationError):
    """Raised when a YAML mapping contains duplicate keys."""


class PathTraversalError(ConfigurationError):
    """Raised when a configuration path escapes the allowed base directory."""


class InputLimitError(ConfigurationError):
    """Raised when configuration input exceeds byte size or nesting depth limits."""


class SchemaVersionError(ConfigurationError):
    """Raised when a configuration specifies an unsupported schema version."""


class ConfigurationValidationError(ConfigurationError):
    """Raised when structured configuration validation fails."""


class ProductionEligibilityError(ConfigurationError):
    """Raised when a non-eligible configuration is submitted for production use."""
