"""Restricted HMAC-SHA256 deterministic replay stream and primitives (Phase 3C-M3)."""

from __future__ import annotations

import hashlib
import hmac
import json
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from typing import Protocol, TypeVar

from safe_twin.contracts._common import HEX64_PATTERN, SAFE_IDENTIFIER_PATTERN
from safe_twin_research.oracle.errors import OracleReplayError
from safe_twin_research.oracle.fixtures import (
    BernoulliStep,
    ChooseStep,
    DegradedMaskTrialStep,
    MaskTrialOutput,
    RandBelowStep,
    ReplayCursorFixtureInput,
    ReplayCursorFixtureResult,
    ReplayStepOutput,
    WeightedStep,
)
from safe_twin_research.oracle.serialization import (
    canonical_research_sha256,
    fixture_record_preimage_dict,
)

__all__ = [
    "ALLOWED_REPLAY_DOMAINS",
    "ORACLE_MODEL_VERSION",
    "REPLAY_COUNTER_LIMIT",
    "REPLAY_PROTOCOL_VERSION",
    "SOLVER_POLICY_VERSION",
    "PrefixCursor",
    "RestrictedReplayStream",
    "RestrictedRootContext",
    "RestrictedRootProvider",
    "build_replay_message",
    "compute_restricted_root_id",
    "run_replay_fixture_script",
]

_T = TypeVar("_T")

REPLAY_PROTOCOL_VERSION = "safe-twin-oracle-replay-v0.1"
ORACLE_MODEL_VERSION = "safe-twin-oracle-model-v0.1"
SOLVER_POLICY_VERSION = "safe-twin-oracle-solver-v0.1"
REPLAY_COUNTER_LIMIT = 4096
_UINT64_SPACE = 1 << 64

ALLOWED_REPLAY_DOMAINS = frozenset(
    {
        "mask",
        "degradation",
        "delay_start",
        "delay_prov",
        "delay_drain",
        "edge_sensitivity",
        "exogenous_shock",
    }
)

_SAFE_ID_RE = re.compile(SAFE_IDENTIFIER_PATTERN)
_HEX64_RE = re.compile(HEX64_PATTERN)


@dataclass(frozen=True, slots=True)
class RestrictedRootContext:
    """Trusted restricted 32-byte root material; key is omitted from repr."""

    restricted_root_key: bytes = field(repr=False)
    restricted_root_id: str

    def __post_init__(self) -> None:
        expected_id = compute_restricted_root_id(self.restricted_root_key)
        if self.restricted_root_id != expected_id:
            raise OracleReplayError(
                "UNTRUSTED_ROOT",
                "restricted_root_id does not match restricted root material",
                scenario_id=None,
                realization_index=None,
            )


class RestrictedRootProvider(Protocol):
    """Stage-4-only restricted root provider boundary."""

    def get_restricted_root(self) -> RestrictedRootContext:
        """Return validated RestrictedRootContext or raise OracleReplayError('UNTRUSTED_ROOT')."""


def compute_restricted_root_id(root_key: bytes) -> str:
    """Compute 'root-' + sha256(prefix + 32-byte root)[:16] per Spec v0.8 §3."""
    if type(root_key) is not bytes or len(root_key) != 32:
        raise OracleReplayError(
            "UNTRUSTED_ROOT",
            "Restricted root key must be exactly 32 bytes",
            scenario_id=None,
            realization_index=None,
        )
    digest = hashlib.sha256(b"safe-twin-oracle-root-id-v0.1:" + root_key).hexdigest()
    return f"root-{digest[:16]}"


def _validate_entity_id(domain: str, entity_id: str) -> None:
    if type(entity_id) is not str:
        raise ValueError(f"entity_id must be str, got {type(entity_id).__name__}")
    if domain == "edge_sensitivity":
        parts = entity_id.split("->")
        if (
            len(parts) != 2
            or not _SAFE_ID_RE.fullmatch(parts[0])
            or not _SAFE_ID_RE.fullmatch(parts[1])
            or parts[0] == parts[1]
        ):
            raise ValueError(f"Invalid edge_sensitivity entity_id: {entity_id!r}")
    elif not _SAFE_ID_RE.fullmatch(entity_id):
        raise ValueError(f"Invalid entity_id: {entity_id!r}")


def build_replay_message(
    *,
    pairing_key: str,
    realization_index: int,
    domain: str,
    entity_id: str,
    sub_id: int,
    step_index: int,
    counter: int,
) -> bytes:
    """Encode the exact 8-field canonical ASCII JSON HMAC message per Spec v0.8 §3."""
    if type(pairing_key) is not str or not (
        _HEX64_RE.fullmatch(pairing_key) or _SAFE_ID_RE.fullmatch(pairing_key)
    ):
        raise ValueError(f"Invalid pairing_key: {pairing_key!r}")
    if type(realization_index) is not int or not (0 <= realization_index <= 999):
        raise ValueError(f"realization_index must be int in [0, 999], got {realization_index!r}")
    if domain not in ALLOWED_REPLAY_DOMAINS:
        raise ValueError(f"Unsupported replay domain: {domain!r}")
    _validate_entity_id(domain, entity_id)
    if type(sub_id) is not int:
        raise ValueError(f"sub_id must be int, got {sub_id!r}")
    if type(step_index) is not int:
        raise ValueError(f"step_index must be int, got {step_index!r}")

    if domain == "mask":
        if not (0 <= sub_id <= 4) or step_index != -1:
            raise ValueError("mask domain requires sub_id in [0, 4] and step_index == -1")
    elif domain == "exogenous_shock":
        if sub_id != 0 or not (0 <= step_index <= 29):
            raise ValueError(
                "exogenous_shock domain requires sub_id == 0 and step_index in [0, 29]"
            )
    elif sub_id != 0 or step_index != -1:
        raise ValueError(f"{domain} domain requires sub_id == 0 and step_index == -1")

    if type(counter) is not int or not (0 <= counter < REPLAY_COUNTER_LIMIT):
        raise ValueError(f"counter must be int in [0, {REPLAY_COUNTER_LIMIT - 1}], got {counter!r}")

    payload = [
        REPLAY_PROTOCOL_VERSION,
        pairing_key,
        realization_index,
        domain,
        entity_id,
        sub_id,
        step_index,
        counter,
    ]
    return json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    ).encode("ascii")


@dataclass(slots=True)
class PrefixCursor:
    """Monotonic cursor for one 7-tuple replay prefix."""

    pairing_key: str
    realization_index: int
    domain: str
    entity_id: str
    sub_id: int
    step_index: int
    counter: int = 0

    def next_word(
        self,
        root_key: bytes,
        *,
        scenario_id: str | None = None,
        word_override: Callable[[int], int] | None = None,
    ) -> int:
        """Draw next 64-bit big-endian HMAC word or raise REPLAY_EXHAUSTED before hashing."""
        if self.counter >= REPLAY_COUNTER_LIMIT:
            raise OracleReplayError(
                "REPLAY_EXHAUSTED",
                f"Replay cursor exhausted at counter {self.counter}",
                scenario_id=scenario_id,
                realization_index=self.realization_index if scenario_id is not None else None,
            )
        idx = self.counter
        if word_override is not None:
            word = word_override(idx)
            self.counter += 1
            return word
        msg = build_replay_message(
            pairing_key=self.pairing_key,
            realization_index=self.realization_index,
            domain=self.domain,
            entity_id=self.entity_id,
            sub_id=self.sub_id,
            step_index=self.step_index,
            counter=idx,
        )
        self.counter += 1
        digest = hmac.new(root_key, msg, hashlib.sha256).digest()
        return int.from_bytes(digest[0:8], "big", signed=False)


class RestrictedReplayStream:
    """[IMPLEMENTED - M3] Deterministic HMAC-SHA256 replay stream per Spec v0.8 §3."""

    def __init__(
        self,
        *,
        root_context: RestrictedRootContext,
        pairing_key: str,
        realization_index: int,
        scenario_id: str | None = None,
        word_override: Callable[[int], int] | None = None,
    ) -> None:
        if not isinstance(root_context, RestrictedRootContext):
            raise OracleReplayError(
                "UNTRUSTED_ROOT",
                "Expected validated RestrictedRootContext",
                scenario_id=None,
                realization_index=None,
            )
        self._root_key = root_context.restricted_root_key
        self._root_id = root_context.restricted_root_id
        self._pairing_key = pairing_key
        self._realization_index = realization_index
        self._scenario_id: str | None = scenario_id
        self._word_override = word_override
        self._cursors: dict[tuple[str, str, int, int], PrefixCursor] = {}

    @property
    def restricted_root_id(self) -> str:
        """Return non-secret restricted root identifier."""
        return self._root_id

    def cursor(
        self, domain: str, entity_id: str, *, sub_id: int = 0, step_index: int = -1
    ) -> PrefixCursor:
        """Return the single continuous PrefixCursor for this 7-tuple prefix."""
        # Validate strict prefix types and ranges before every cache lookup (no bool/float aliasing)
        build_replay_message(
            pairing_key=self._pairing_key,
            realization_index=self._realization_index,
            domain=domain,
            entity_id=entity_id,
            sub_id=sub_id,
            step_index=step_index,
            counter=0,
        )
        key = (domain, entity_id, sub_id, step_index)
        cur = self._cursors.get(key)
        if cur is None:
            cur = PrefixCursor(
                pairing_key=self._pairing_key,
                realization_index=self._realization_index,
                domain=domain,
                entity_id=entity_id,
                sub_id=sub_id,
                step_index=step_index,
                counter=0,
            )
            self._cursors[key] = cur
        return cur

    def randbelow(self, cursor: PrefixCursor, m: int) -> int:
        """Unbiased integer in [0, m) via rejection sampling on uint64 words."""
        if type(m) is not int or not (1 <= m <= _UINT64_SPACE):
            raise ValueError(f"randbelow m must be non-bool int in [1, 2^64], got {m!r}")
        limit = _UINT64_SPACE - (_UINT64_SPACE % m)
        while True:
            word = cursor.next_word(
                self._root_key,
                scenario_id=self._scenario_id,
                word_override=self._word_override,
            )
            if word < limit:
                return word % m

    def bernoulli(self, cursor: PrefixCursor, p_num: int, p_den: int) -> bool:
        """Exact rational Bernoulli(p_num / p_den); deterministic endpoints consume 0 words."""
        if type(p_num) is not int or type(p_den) is not int:
            raise ValueError("bernoulli requires non-bool int p_num and p_den")
        if not (0 <= p_num <= p_den) or p_den <= 0 or p_den > _UINT64_SPACE:
            raise ValueError(f"Invalid bernoulli parameters {p_num}/{p_den}")
        if p_num == 0:
            return False
        if p_num == p_den:
            return True
        return self.randbelow(cursor, p_den) < p_num

    def choose(self, cursor: PrefixCursor, seq: Sequence[_T]) -> _T:
        """Choose uniformly from non-empty sequence (consumes 1 word even for singleton)."""
        if len(seq) < 1:
            raise ValueError("choose requires non-empty sequence")
        return seq[self.randbelow(cursor, len(seq))]

    def weighted(self, cursor: PrefixCursor, items: Sequence[_T], weights: Sequence[int]) -> _T:
        """Weighted selection using strict cumulative weight > draw (§3)."""
        if len(items) < 1 or len(items) != len(weights):
            raise ValueError("weighted requires non-empty equal-length items and weights")
        if any(type(w) is not int or w <= 0 for w in weights):
            raise ValueError("weighted requires strictly positive non-bool integer weights")
        total = sum(weights)
        if total > _UINT64_SPACE:
            raise ValueError("weighted sum must be <= 2^64")
        draw = self.randbelow(cursor, total)
        cumulative = 0
        for item, weight in zip(items, weights, strict=True):
            cumulative += weight
            if cumulative > draw:
                return item
        raise AssertionError("unreachable")  # pragma: no cover

    def degraded_mask_trial(
        self, cursor: PrefixCursor, m_orig: int
    ) -> tuple[tuple[int, ...], bool]:
        """Execute one degraded_mask_trial(m_orig): m slot draws of bernoulli(60, 100)."""
        if type(m_orig) is not int or not (2 <= m_orig <= 5):
            raise ValueError(f"degraded_mask_trial requires m_orig in [2, 5], got {m_orig!r}")
        bits = tuple(1 if self.bernoulli(cursor, 60, 100) else 0 for _ in range(m_orig))
        accepted = not all(b == 1 for b in bits)
        return bits, accepted


def run_replay_fixture_script(
    fixture_input: ReplayCursorFixtureInput,
    *,
    word_override: Callable[[int], int] | None = None,
) -> ReplayCursorFixtureResult:
    """[IMPLEMENTED - M3] Execute sterile ReplayCursorFixtureInput without normal replay."""
    root_bytes = bytes.fromhex(fixture_input.test_key_hex)
    root_ctx = RestrictedRootContext(
        restricted_root_key=root_bytes,
        restricted_root_id=compute_restricted_root_id(root_bytes),
    )
    stream = RestrictedReplayStream(
        root_context=root_ctx,
        pairing_key=fixture_input.pairing_key,
        realization_index=fixture_input.realization_index,
        scenario_id=None,
        word_override=word_override,
    )
    cur = stream.cursor(
        fixture_input.domain,
        fixture_input.entity_id,
        sub_id=fixture_input.sub_id,
        step_index=fixture_input.step_index,
    )

    outputs: list[ReplayStepOutput] = []
    failing_op_index: int | None = None
    status = "OK"

    for op_index, step in enumerate(fixture_input.script):
        before = cur.counter
        try:
            value: int | bool | MaskTrialOutput
            if isinstance(step, RandBelowStep):
                value = stream.randbelow(cur, step.m)
            elif isinstance(step, BernoulliStep):
                value = stream.bernoulli(cur, step.p_num, step.p_den)
            elif isinstance(step, ChooseStep):
                value = stream.choose(cur, tuple(range(step.item_count)))
            elif isinstance(step, WeightedStep):
                value = stream.weighted(cur, tuple(range(len(step.weights))), step.weights)
            elif isinstance(step, DegradedMaskTrialStep):
                bits, accepted = stream.degraded_mask_trial(cur, step.m_orig)
                value = MaskTrialOutput(schema_version="1.0.0", bits=bits, accepted=accepted)
            else:  # pragma: no cover
                raise TypeError(f"Unsupported ReplayDrawStep: {type(step).__name__}")
        except OracleReplayError as exc:
            if exc.code == "REPLAY_EXHAUSTED":
                status = "REPLAY_EXHAUSTED"
                failing_op_index = op_index
                break
            raise
        outputs.append(
            ReplayStepOutput(
                schema_version="1.0.0",
                op_index=op_index,
                value=value,
                cursor_before=before,
                cursor_after=cur.counter,
            )
        )

    provisional = ReplayCursorFixtureResult(
        schema_version="1.0.0",
        fixture_variant="replay_cursor",
        fixture_only=True,
        input_record_id=fixture_input.fixture_record_id,
        fixture_record_id="0" * 64,
        status=status,  # type: ignore[arg-type]
        step_outputs=tuple(outputs),
        failing_op_index=failing_op_index,
        final_counter=cur.counter,
    )
    record_id = canonical_research_sha256(fixture_record_preimage_dict(provisional))
    return provisional.model_copy(update={"fixture_record_id": record_id})
