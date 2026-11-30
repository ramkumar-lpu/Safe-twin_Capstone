"""Deterministic canonical serialization for configuration hashing."""

from __future__ import annotations

import json
import math

from safe_twin.contracts.configuration import EffectiveConfig

__all__ = ["canonicalize_effective_config"]


def _normalize_value(value: object) -> object:
    """Normalize floats (-0.0 -> 0.0) and sequences for deterministic JSON output."""
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(f"Cannot canonically serialize non-finite float: {value!r}")
        return 0.0 if value == 0.0 else value
    if isinstance(value, dict):
        return {
            str(k): _normalize_value(v) for k, v in sorted(value.items(), key=lambda kv: str(kv[0]))
        }
    if isinstance(value, (list, tuple)):
        return [_normalize_value(item) for item in value]
    return value


def canonicalize_effective_config(config: EffectiveConfig) -> bytes:
    """Serialize EffectiveConfig canonically (UTF-8 JSON, sorted keys, hashes excluded)."""
    payload = config.model_dump(mode="json", exclude={"hashes"})
    normalized = _normalize_value(payload)
    canonical_str = json.dumps(
        normalized,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    )
    return canonical_str.encode("utf-8")
