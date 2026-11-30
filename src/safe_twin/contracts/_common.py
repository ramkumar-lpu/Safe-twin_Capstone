"""Shared strict immutability, finite-number, and boundary-scanning helpers for contracts."""

from __future__ import annotations

import math

from pydantic import BaseModel, ConfigDict, field_validator, model_validator

__all__ = [
    "FORBIDDEN_RESEARCH_KEYS",
    "HEX64_PATTERN",
    "MAX_SCAN_DEPTH",
    "SAFE_IDENTIFIER_PATTERN",
    "SUPPORTED_SCHEMA_VERSIONS",
    "StrictContractModel",
    "VersionedContractModel",
    "check_finite",
    "coerce_list_to_tuple",
    "normalize_json_value",
    "scan_forbidden_keys",
]

SUPPORTED_SCHEMA_VERSIONS: tuple[str, ...] = ("1.0.0",)
HEX64_PATTERN: str = r"^[a-f0-9]{64}$"
SAFE_IDENTIFIER_PATTERN: str = r"^[a-zA-Z0-9][a-zA-Z0-9._:-]{0,127}$"
MAX_SCAN_DEPTH: int = 32

# Intentional denylist validation constant used exclusively to reject restricted research
# fields at public trust boundaries (not a schema field declaration).
FORBIDDEN_RESEARCH_KEYS: frozenset[str] = frozenset(
    {
        "c_true",
        "harm_label",
        "latent_state",
        "cohort",
        "sampling_stratum",
        "rho",
        "hidden_labels",
        "hidden_benchmark_metadata",
        "raw_research_config",
        "oracle_internals",
        "oracle_outputs",
        "research_sampling",
        "benchmark_freeze",
    }
)


def check_finite(value: float, field_name: str = "value") -> float:
    """Reject NaN and +/-Infinity numeric values."""
    if not math.isfinite(value):
        raise ValueError(f"{field_name} must be a finite number, got {value!r}")
    return value


def normalize_json_value(value: object) -> object:
    """Normalize floats (-0.0 -> 0.0) and sequences for deterministic canonical JSON."""
    if isinstance(value, float):
        check_finite(value, "canonical_float")
        return 0.0 if value == 0.0 else value
    if isinstance(value, dict):
        return {
            str(k): normalize_json_value(v)
            for k, v in sorted(value.items(), key=lambda kv: str(kv[0]))
        }
    if isinstance(value, (list, tuple)):
        return [normalize_json_value(item) for item in value]
    return value


def coerce_list_to_tuple(value: object) -> object:
    """Convert JSON/YAML list inputs to immutable tuples while keeping strictness."""
    if isinstance(value, list):
        return tuple(value)
    return value


def scan_forbidden_keys(data: object, path: str = "$", depth: int = 0) -> None:
    """Recursively reject restricted research keys with bounded recursion depth."""
    if depth > MAX_SCAN_DEPTH:
        raise ValueError(
            f"Payload nesting depth exceeds maximum limit ({MAX_SCAN_DEPTH}) at {path}"
        )
    if isinstance(data, dict):
        for k, v in data.items():
            key_str = str(k)
            if key_str in FORBIDDEN_RESEARCH_KEYS:
                raise ValueError(
                    f"Restricted research field '{key_str}' is forbidden in public contract "
                    f"at {path}"
                )
            scan_forbidden_keys(v, f"{path}.{key_str}", depth + 1)
    elif isinstance(data, (list, tuple)):
        for idx, item in enumerate(data):
            scan_forbidden_keys(item, f"{path}[{idx}]", depth + 1)


class StrictContractModel(BaseModel):
    """Base immutable, strict, revalidating contract rejecting restricted research keys."""

    model_config = ConfigDict(
        strict=True,
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
    )

    @model_validator(mode="before")
    @classmethod
    def _reject_forbidden_research_keys(cls, data: object) -> object:
        scan_forbidden_keys(data)
        return data


class VersionedContractModel(StrictContractModel):
    """Strict immutable contract carrying an explicit validated schema_version."""

    schema_version: str = "1.0.0"

    @field_validator("schema_version")
    @classmethod
    def _validate_schema_version(cls, value: str) -> str:
        if value not in SUPPORTED_SCHEMA_VERSIONS:
            raise ValueError(
                f"Unsupported schema_version '{value}'; supported: {SUPPORTED_SCHEMA_VERSIONS}"
            )
        return value
