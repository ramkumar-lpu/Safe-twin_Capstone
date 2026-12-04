"""Canonical research JSON serialization and acyclic digest preimage helpers."""

from __future__ import annotations

import hashlib
import json
import math
from enum import StrEnum

from pydantic import BaseModel

__all__ = [
    "canonical_research_json_bytes",
    "canonical_research_sha256",
    "fixture_record_preimage_dict",
    "oracle_result_preimage_dict",
    "restricted_latent_record_preimage_dict",
    "shock_tensor_preimage_dict",
]


def _normalize_research_json_value(value: object) -> object:
    """Normalize research primitives (-0.0 -> +0.0, tuples -> lists, StrEnum -> str)."""
    if isinstance(value, BaseModel):
        return _normalize_research_json_value(
            value.model_dump(
                mode="python",
                by_alias=False,
                exclude_unset=False,
                exclude_defaults=False,
                exclude_none=False,
            )
        )
    if isinstance(value, StrEnum):
        return str(value)
    if type(value) is bool:
        return value
    if type(value) is int:
        return value
    if type(value) is float:
        if not math.isfinite(value):
            raise ValueError(f"Non-finite float cannot be canonically serialized: {value!r}")
        return 0.0 if value == 0.0 else value
    if value is None or type(value) is str:
        return value
    if isinstance(value, dict):
        normalized: dict[str, object] = {}
        for key, item in sorted(value.items(), key=lambda kv: str(kv[0])):
            if type(key) is not str:
                raise ValueError(f"Canonical JSON keys must be str, got {type(key).__name__}")
            normalized[key] = _normalize_research_json_value(item)
        return normalized
    if isinstance(value, (list, tuple)):
        return [_normalize_research_json_value(item) for item in value]
    raise TypeError(f"Unsupported value type for canonical research JSON: {type(value).__name__}")


def canonical_research_json_bytes(value: object) -> bytes:
    """Encode value as canonical UTF-8 research JSON with no trailing LF."""
    normalized = _normalize_research_json_value(value)
    encoded_str = json.dumps(
        normalized,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    )
    return encoded_str.encode("utf-8")


def canonical_research_sha256(value: object) -> str:
    """Return lowercase hex SHA-256 of canonical research JSON bytes."""
    return hashlib.sha256(canonical_research_json_bytes(value)).hexdigest()


def shock_tensor_preimage_dict(
    *,
    resource_ids: tuple[str, ...],
    values: tuple[tuple[float, ...], ...],
    schema_version: str = "1.0.0",
) -> dict[str, object]:
    """Build canonical ShockTensor preimage excluding exogenous_shocks_digest."""
    return {
        "type_tag": "shock_tensor_v1",
        "schema_version": schema_version,
        "resource_ids": list(resource_ids),
        "steps": 30,
        "values": [list(row) for row in values],
    }


def restricted_latent_record_preimage_dict(
    *,
    release_binding: object,
    replay_protocol_version: str,
    oracle_model_version: str,
    solver_policy_version: str,
    realization_index: int,
    restricted_root_id: str,
    latent_resources: object,
    latent_edges: object,
    shock_resource_ids: tuple[str, ...],
    shock_values: tuple[tuple[float, ...], ...],
    schema_version: str = "1.0.0",
) -> dict[str, object]:
    """Build RestrictedLatentRecord preimage excluding canonical_latent_sha256 and shock digest."""
    return {
        "type_tag": "restricted_latent_record_v1",
        "schema_version": schema_version,
        "release_binding": release_binding,
        "replay_context": {
            "replay_protocol_version": replay_protocol_version,
            "oracle_model_version": oracle_model_version,
            "solver_policy_version": solver_policy_version,
            "realization_index": realization_index,
            "restricted_root_id": restricted_root_id,
        },
        "latent_resources": latent_resources,
        "latent_edges": latent_edges,
        "shock_tensor": shock_tensor_preimage_dict(
            resource_ids=shock_resource_ids,
            values=shock_values,
            schema_version=schema_version,
        ),
    }


def oracle_result_preimage_dict(result: BaseModel) -> dict[str, object]:
    """Build whole-variant OracleEvaluationResult preimage excluding canonical_result_sha256."""
    dumped = result.model_dump(
        mode="python",
        by_alias=False,
        exclude_unset=False,
        exclude_defaults=False,
        exclude_none=False,
    )
    if not isinstance(dumped, dict):
        raise TypeError("Oracle result preimage requires a model dict dump")
    dumped.pop("canonical_result_sha256", None)
    return dumped


def fixture_record_preimage_dict(fixture: BaseModel) -> dict[str, object]:
    """Build whole-variant fixture preimage excluding top-level fixture_record_id."""
    dumped = fixture.model_dump(
        mode="python",
        by_alias=False,
        exclude_unset=False,
        exclude_defaults=False,
        exclude_none=False,
    )
    if not isinstance(dumped, dict):
        raise TypeError("Fixture record preimage requires a model dict dump")
    dumped.pop("fixture_record_id", None)
    return dumped
