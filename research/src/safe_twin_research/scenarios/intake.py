"""Bounded JSON and primitive record preflight intake per v0.3 §9.1."""

from __future__ import annotations

import json
import math
from dataclasses import dataclass

from pydantic import BaseModel

from safe_twin_research.scenarios.errors import IntakeValidationError

__all__ = [
    "MAX_AGGREGATE_STRING_BYTES",
    "MAX_JSON_INT",
    "MAX_NUMERIC_TOKEN_BYTES",
    "MAX_RECORD_BYTES",
    "MAX_RECORD_DEPTH",
    "MAX_RECORD_VISITS",
    "MAX_STRING_BYTES",
    "MIN_JSON_INT",
    "parse_bounded_json_record",
    "preflight_primitive_record",
    "preflight_primitive_value",
]

MAX_RECORD_BYTES: int = 1_048_576  # 1 MiB
MAX_RECORD_DEPTH: int = 32
MAX_RECORD_VISITS: int = 100_000
MAX_STRING_BYTES: int = 1_024
MAX_AGGREGATE_STRING_BYTES: int = 1_048_576  # 1 MiB
MAX_NUMERIC_TOKEN_BYTES: int = 128
MIN_JSON_INT: int = -(1 << 63)
MAX_JSON_INT: int = (1 << 64) - 1


@dataclass(slots=True)
class _VisitBudget:
    visits: int = 0
    string_bytes: int = 0

    def add_visit(self) -> None:
        self.visits += 1
        if self.visits > MAX_RECORD_VISITS:
            raise IntakeValidationError(
                f"Primitive record visit count exceeds limit ({MAX_RECORD_VISITS})"
            )

    def check_string(self, text: str) -> None:
        if len(text) > MAX_STRING_BYTES:
            raise IntakeValidationError(
                f"String length exceeds UTF-8 byte limit ({MAX_STRING_BYTES})"
            )
        try:
            encoded_len = len(text.encode("utf-8"))
        except UnicodeEncodeError as exc:
            raise IntakeValidationError(
                f"Invalid Unicode string (e.g. lone surrogate): {exc}"
            ) from exc
        if encoded_len > MAX_STRING_BYTES:
            raise IntakeValidationError(
                f"String UTF-8 length ({encoded_len}) exceeds limit ({MAX_STRING_BYTES})"
            )
        self.string_bytes += encoded_len
        if self.string_bytes > MAX_AGGREGATE_STRING_BYTES:
            raise IntakeValidationError(
                f"Aggregate string UTF-8 bytes exceed limit ({MAX_AGGREGATE_STRING_BYTES})"
            )


def _preflight_json_depth_and_numbers(text: str) -> None:
    """Enforce JSON nesting depth <= 32 before tree construction."""
    depth = 0
    in_string = False
    escaped = False
    for ch in text:
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            continue

        if ch == '"':
            in_string = True
        elif ch in ("{", "["):
            depth += 1
            if depth > MAX_RECORD_DEPTH:
                raise IntakeValidationError(
                    f"JSON nesting depth exceeds limit ({MAX_RECORD_DEPTH})"
                )
        elif ch in ("}", "]"):
            depth = max(0, depth - 1)


def _reject_non_json_constant(token: str) -> object:
    raise IntakeValidationError(f"Non-JSON numeric constant rejected: {token!r}")


def _parse_bounded_int(token: str) -> int:
    if not token.isascii() or len(token) > MAX_NUMERIC_TOKEN_BYTES:
        raise IntakeValidationError(
            f"Integer token exceeds {MAX_NUMERIC_TOKEN_BYTES} ASCII bytes or is non-ASCII"
        )
    val = int(token)
    if not (MIN_JSON_INT <= val <= MAX_JSON_INT):
        raise IntakeValidationError(f"Integer {val} outside allowed range [-2^63, 2^64-1]")
    return val


def _parse_bounded_float(token: str) -> float:
    if not token.isascii() or len(token) > MAX_NUMERIC_TOKEN_BYTES:
        raise IntakeValidationError(
            f"Float token exceeds {MAX_NUMERIC_TOKEN_BYTES} ASCII bytes or is non-ASCII"
        )
    val = float(token)
    if not math.isfinite(val):
        raise IntakeValidationError(f"Non-finite float constant rejected: {token!r}")
    return val


def _reject_duplicate_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out: dict[str, object] = {}
    for k, v in pairs:
        if k in out:
            raise IntakeValidationError(f"Duplicate JSON object key rejected: {k!r}")
        out[k] = v
    return out


def _walk_primitive(
    node: object,
    *,
    depth: int,
    budget: _VisitBudget,
    ancestry: set[int],
) -> None:
    if depth > MAX_RECORD_DEPTH:
        raise IntakeValidationError(f"Primitive nesting depth exceeds limit ({MAX_RECORD_DEPTH})")
    if isinstance(node, BaseModel):
        raise IntakeValidationError("Unchecked Pydantic BaseModel instances are rejected at intake")

    node_type = type(node)
    budget.add_visit()

    if node is None or type(node) is bool:
        return
    if isinstance(node, int) and type(node) is int:
        if not (MIN_JSON_INT <= node <= MAX_JSON_INT):
            raise IntakeValidationError(f"Integer {node} outside allowed range [-2^63, 2^64-1]")
        return
    if isinstance(node, float) and type(node) is float:
        if not math.isfinite(node):
            raise IntakeValidationError(f"Non-finite float rejected: {node!r}")
        return
    if isinstance(node, str) and type(node) is str:
        budget.check_string(node)
        return
    if isinstance(node, dict) and type(node) is dict:
        obj_id = id(node)
        if obj_id in ancestry:
            raise IntakeValidationError("Cyclic reference detected in primitive dict")
        ancestry.add(obj_id)
        try:
            for k, v in node.items():
                if type(k) is not str:
                    raise IntakeValidationError(
                        f"Object keys must be exact str, got {type(k).__name__}"
                    )
                if depth + 1 > MAX_RECORD_DEPTH:
                    raise IntakeValidationError(
                        f"Primitive nesting depth exceeds limit ({MAX_RECORD_DEPTH})"
                    )
                budget.add_visit()
                budget.check_string(k)
                _walk_primitive(v, depth=depth + 1, budget=budget, ancestry=ancestry)
        finally:
            ancestry.remove(obj_id)
        return
    if isinstance(node, list) and type(node) is list:
        obj_id = id(node)
        if obj_id in ancestry:
            raise IntakeValidationError("Cyclic reference detected in primitive list")
        ancestry.add(obj_id)
        try:
            for item in node:
                _walk_primitive(item, depth=depth + 1, budget=budget, ancestry=ancestry)
        finally:
            ancestry.remove(obj_id)
        return

    raise IntakeValidationError(
        f"Unsupported primitive container or scalar type: {node_type.__name__}"
    )


def preflight_primitive_value(value: object) -> object:
    """Validate any exact primitive value/tree against v0.3 §9.1 bounds before normalization."""
    if isinstance(value, BaseModel):
        raise IntakeValidationError("Unchecked Pydantic BaseModel instances are rejected at intake")
    budget = _VisitBudget()
    _walk_primitive(value, depth=0, budget=budget, ancestry=set())
    return value


def preflight_primitive_record(record: object) -> dict[str, object]:
    """Validate an exact primitive dict tree against v0.3 §9.1 bounds."""
    if isinstance(record, BaseModel):
        raise IntakeValidationError("Unchecked Pydantic BaseModel instances are rejected at intake")
    if type(record) is not dict:
        raise IntakeValidationError(
            f"Top-level primitive record must be an exact dict, got {type(record).__name__}"
        )
    budget = _VisitBudget()
    _walk_primitive(record, depth=0, budget=budget, ancestry=set())
    return record


def parse_bounded_json_record(raw_bytes: bytes) -> dict[str, object]:
    """Decode and validate bounded UTF-8 JSON bytes into a preflighted primitive dict."""
    if type(raw_bytes) is not bytes:
        raise IntakeValidationError("JSON input must be exact bytes")
    if len(raw_bytes) > MAX_RECORD_BYTES:
        raise IntakeValidationError(
            f"Incoming JSON size ({len(raw_bytes)}) exceeds limit ({MAX_RECORD_BYTES} bytes)"
        )
    try:
        text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise IntakeValidationError(f"Invalid UTF-8 JSON input: {exc}") from exc

    _preflight_json_depth_and_numbers(text)

    try:
        parsed = json.loads(
            text,
            parse_constant=_reject_non_json_constant,
            parse_int=_parse_bounded_int,
            parse_float=_parse_bounded_float,
            object_pairs_hook=_reject_duplicate_keys,
        )
    except IntakeValidationError:
        raise
    except json.JSONDecodeError as exc:
        raise IntakeValidationError(f"Malformed JSON record: {exc}") from exc

    return preflight_primitive_record(parsed)
