"""Phase 3B-R4 targeted branch-coverage tests for intake.py."""

from __future__ import annotations

import pytest
from pydantic import BaseModel

from safe_twin.contracts.configuration import EffectiveConfig
from safe_twin_research.scenarios import (
    MAX_RECORD_BYTES,
    IntakeValidationError,
    parse_bounded_json_record,
    preflight_primitive_record,
    preflight_primitive_value,
)


@pytest.mark.unit
def test_r4_intake_json_bounds_escapes_and_numeric_edges() -> None:
    """R4: Cover JSON byte cap, escapes, float token/finiteness, int range, and top-level."""
    with pytest.raises(IntakeValidationError, match="exact bytes"):
        parse_bounded_json_record('{"a":1}')  # type: ignore[arg-type]
    with pytest.raises(IntakeValidationError, match="exact bytes"):
        parse_bounded_json_record(bytearray(b'{"a":1}'))  # type: ignore[arg-type]
    with pytest.raises(IntakeValidationError, match="exceeds limit"):
        parse_bounded_json_record(b"{" + b" " * MAX_RECORD_BYTES + b"}")
    with pytest.raises(IntakeValidationError, match="Malformed JSON"):
        parse_bounded_json_record(b'{"a":')
    with pytest.raises(IntakeValidationError, match="exact dict"):
        parse_bounded_json_record(b"[1, 2, 3]")

    # Escaped quotes and backslashes inside strings do not confuse depth scanner
    escaped_json = b'{"k":"val\\\\\\"nested{[}]","arr":[1,2]}'
    assert parse_bounded_json_record(escaped_json) == {
        "k": 'val\\"nested{[}]',
        "arr": [1, 2],
    }

    # Float token > 128 ASCII bytes and non-finite overflow (1e500)
    long_float = b'{"f":1.' + (b"0" * 128) + b"}"
    with pytest.raises(IntakeValidationError, match="128 ASCII bytes"):
        parse_bounded_json_record(long_float)
    with pytest.raises(IntakeValidationError, match="Non-finite float"):
        parse_bounded_json_record(b'{"f":1e500}')
    with pytest.raises(IntakeValidationError, match="allowed range"):
        parse_bounded_json_record(f'{{"i":{-(1 << 63) - 1}}}'.encode("ascii"))

    # Maximum accepted numeric token (128 ASCII bytes) and depth (32)
    max_float_token = b'{"f":1.' + (b"0" * 125) + b"1}"
    assert parse_bounded_json_record(max_float_token) == {"f": 1.0}
    depth_32 = (b'{"a":' * 31) + b"1" + (b"}" * 31)
    assert isinstance(parse_bounded_json_record(depth_32), dict)


@pytest.mark.unit
def test_r4_intake_primitive_containers_cycles_utf8_and_aggregate_strings() -> None:
    """R4: Cover primitive depth, list cycles, repeated refs, multibyte UTF-8, and aggregate."""
    with pytest.raises(IntakeValidationError, match="exact dict"):
        preflight_primitive_record([1, 2, 3])
    with pytest.raises(IntakeValidationError, match="Unchecked Pydantic BaseModel"):
        preflight_primitive_value(EffectiveConfig.model_construct())  # type: ignore[call-arg]

    # Primitive depth > 32 via dict and list
    deep_list: list[object] = [1]
    for _ in range(33):
        deep_list = [deep_list]
    with pytest.raises(IntakeValidationError, match="nesting depth"):
        preflight_primitive_record({"d": deep_list})

    deep_dict: dict[str, object] = {"leaf": 1}
    for _ in range(33):
        deep_dict = {"k": deep_dict}
    with pytest.raises(IntakeValidationError, match="nesting depth"):
        preflight_primitive_record(deep_dict)

    # List cycle vs repeated non-cyclic reference
    cyc_list: list[object] = []
    cyc_list.append(cyc_list)
    with pytest.raises(IntakeValidationError, match="Cyclic reference"):
        preflight_primitive_record({"c": cyc_list})

    shared = [1, 2]
    assert preflight_primitive_record({"a": shared, "b": shared}) == {
        "a": [1, 2],
        "b": [1, 2],
    }

    # Unsupported type, non-finite float, out-of-range int
    with pytest.raises(IntakeValidationError, match="Unsupported primitive"):
        preflight_primitive_record({"t": (1, 2)})
    with pytest.raises(IntakeValidationError, match="Non-finite float"):
        preflight_primitive_record({"f": float("inf")})
    with pytest.raises(IntakeValidationError, match="allowed range"):
        preflight_primitive_record({"i": -(1 << 63) - 1})

    # Multibyte UTF-8 (>1024 bytes with <=1024 chars) and accepted 1024-byte boundary
    with pytest.raises(IntakeValidationError, match="UTF-8 length"):
        preflight_primitive_record({"s": "é" * 513})  # 513 chars, 1026 UTF-8 bytes
    assert preflight_primitive_record({"s": "é" * 512}) == {"s": "é" * 512}  # exactly 1024 bytes

    # Aggregate string UTF-8 bytes > 1 MiB
    big_strings = {f"k{i:04d}": "a" * 1000 for i in range(1100)}
    with pytest.raises(IntakeValidationError, match="Aggregate string UTF-8"):
        preflight_primitive_record(big_strings)
    assert not isinstance(big_strings, BaseModel)
