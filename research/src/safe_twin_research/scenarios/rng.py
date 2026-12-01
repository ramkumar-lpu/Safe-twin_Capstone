"""Deterministic SHA-256 counter-stream PRNG per v0.3 §3."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from typing import TypeVar

from safe_twin_research.scenarios.errors import ScenarioGenerationError, StreamExhaustionError

__all__ = [
    "ENV_NAMESPACE",
    "MAX_COUNTER_WORDS",
    "SEED_NAMESPACE",
    "UINT64_MOD",
    "CounterStream",
    "canonical_seed_json",
]

SEED_NAMESPACE: str = "safe-twin-public-v0.2"
ENV_NAMESPACE: str = "safe-twin-env-v0.2"
MAX_COUNTER_WORDS: int = 4096
UINT64_MOD: int = 1 << 64

_T = TypeVar("_T")


def _require_exact_int(value: object, name: str) -> int:
    if type(value) is not int:
        raise ScenarioGenerationError(f"{name} must be an exact int, got {type(value).__name__}")
    return value


def canonical_seed_json(obj: object) -> bytes:
    """Encode seed/environment identity message as UTF-8 ASCII JSON J(x)."""
    return json.dumps(
        obj,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    ).encode("utf-8")


class CounterStream:
    """Domain-separated SHA-256 counter stream with exact integer rejection sampling."""

    def __init__(self, *, seed: int, index: int, domain: str) -> None:
        checked_seed = _require_exact_int(seed, "seed")
        if not (0 <= checked_seed < UINT64_MOD):
            raise ScenarioGenerationError(f"seed must be in [0, 2^64 - 1], got {checked_seed}")

        checked_index = _require_exact_int(index, "index")
        if not (0 <= checked_index <= 999):
            raise ScenarioGenerationError(f"index must be in [0, 999], got {checked_index}")

        if not isinstance(domain, str) or not domain or not domain.isascii():
            raise ScenarioGenerationError("domain must be a non-empty ASCII string")

        self._seed: int = checked_seed
        self._index: int = checked_index
        self._domain: str = domain
        self._counter: int = 0

    @property
    def counter(self) -> int:
        """Return number of 64-bit words consumed so far."""
        return self._counter

    def next_word(self) -> int:
        """Draw next 64-bit big-endian unsigned integer word, failing before word 4097."""
        if self._counter >= MAX_COUNTER_WORDS:
            raise StreamExhaustionError(
                f"Counter stream '{self._domain}' exhausted at limit {MAX_COUNTER_WORDS}"
            )
        msg = canonical_seed_json(
            [SEED_NAMESPACE, self._seed, self._index, self._domain, self._counter]
        )
        self._counter += 1
        digest = hashlib.sha256(msg).digest()
        return int.from_bytes(digest[:8], byteorder="big", signed=False)

    def randbelow(self, m: int) -> int:
        """Unbiased integer in [0, m - 1] for 1 <= m <= 2^64."""
        upper = _require_exact_int(m, "m")
        if not (1 <= upper <= UINT64_MOD):
            raise ScenarioGenerationError(f"m must be in [1, 2^64], got {upper}")
        limit = UINT64_MOD - (UINT64_MOD % upper)
        while True:
            word = self.next_word()
            if word < limit:
                return word % upper

    def integer(self, a: int, b: int) -> int:
        """Unbiased integer in [a, b] with span in [1, 2^64]."""
        low = _require_exact_int(a, "a")
        high = _require_exact_int(b, "b")
        if low > high:
            raise ScenarioGenerationError(f"Invalid integer bounds: a={low} > b={high}")
        span = high - low + 1
        if span > UINT64_MOD:
            raise ScenarioGenerationError(f"Integer span {span} exceeds 2^64")
        return low + self.randbelow(span)

    def choose(self, items: Sequence[_T]) -> _T:
        """Choose uniformly from a non-empty ordered sequence (consumes 1 draw even if len==1)."""
        if not isinstance(items, Sequence) or isinstance(items, (str, bytes, bytearray)):
            raise ScenarioGenerationError("items must be a non-string Sequence")
        length = len(items)
        if length == 0 or length > UINT64_MOD:
            raise ScenarioGenerationError(f"items length must be in [1, 2^64], got {length}")
        idx = self.randbelow(length)
        return items[idx]

    def weighted(self, items: Sequence[_T], weights: Sequence[int]) -> _T:
        """Choose from ordered items proportional to strictly positive integer weights."""
        if not isinstance(items, Sequence) or isinstance(items, (str, bytes, bytearray)):
            raise ScenarioGenerationError("items must be a non-string Sequence")
        if not isinstance(weights, Sequence) or isinstance(weights, (str, bytes, bytearray)):
            raise ScenarioGenerationError("weights must be a non-string Sequence")
        if len(items) == 0 or len(items) != len(weights):
            raise ScenarioGenerationError("items and weights must be non-empty of equal length")

        total = 0
        for idx, raw_w in enumerate(weights):
            w = _require_exact_int(raw_w, f"weights[{idx}]")
            if w <= 0:
                raise ScenarioGenerationError(f"weights[{idx}] must be > 0, got {w}")
            total += w
        if total > UINT64_MOD:
            raise ScenarioGenerationError(f"Sum of weights {total} exceeds 2^64")

        draw = self.randbelow(total)
        cumulative = 0
        for item, w in zip(items, weights, strict=True):
            cumulative += w
            if cumulative > draw:
                return item
        raise AssertionError("Unreachable weighted selection fallback")  # pragma: no cover

    def shuffle(self, items: Sequence[_T]) -> list[_T]:
        """Return a new list shuffled via descending Fisher-Yates."""
        if not isinstance(items, Sequence) or isinstance(items, (str, bytes, bytearray)):
            raise ScenarioGenerationError("items must be a non-string Sequence")
        out = list(items)
        for i in range(len(out) - 1, 0, -1):
            j = self.randbelow(i + 1)
            out[i], out[j] = out[j], out[i]
        return out
