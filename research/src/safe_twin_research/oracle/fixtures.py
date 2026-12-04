"""Sterile mathematical fixture contracts and §8 streaming replay reservation (M1)."""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, Field, model_validator

from safe_twin.contracts._common import SAFE_IDENTIFIER_PATTERN
from safe_twin.contracts.actions import CanonicalAction, InfraActionType
from safe_twin.contracts.environment import ResourceCriticality
from safe_twin_research.oracle.contracts import (
    CompletedWorldSummary,
    DecisionCertificate,
    DiagnosticPartition,
    FiniteFloat,
    FixtureEdgeRecord,
    Hex64Str,
    NumericalInterval,
    ResearchVersionedContractModel,
    SafeIdStr,
    _decode_criticality,
    coerce_json_tuple,
)
from safe_twin_research.oracle.errors import OracleIngressError
from safe_twin_research.oracle.serialization import (
    canonical_research_json_bytes,
    canonical_research_sha256,
    fixture_record_preimage_dict,
)
from safe_twin_research.scenarios.intake import (
    MAX_AGGREGATE_STRING_BYTES,
    MAX_NUMERIC_TOKEN_BYTES,
    MAX_RECORD_BYTES,
    MAX_RECORD_DEPTH,
    MAX_RECORD_VISITS,
    MAX_STRING_BYTES,
    MIN_JSON_INT,
)

__all__ = [
    "ActionTrajectoryFixtureInput",
    "ActionTrajectoryFixtureResult",
    "BernoulliStep",
    "BudgetCounterFixtureInput",
    "BudgetCounterFixtureResult",
    "ChargedRowIdentity",
    "ChooseStep",
    "DegradedMaskTrialStep",
    "DirectCertificateFixtureInput",
    "DirectCertificateFixtureResult",
    "DirectEquilibriumFixtureInput",
    "DirectEquilibriumFixtureResult",
    "ExternalProviderSpec",
    "FixtureResourceSpec",
    "MaskTrialOutput",
    "PrimitiveArithmeticFixtureInput",
    "PrimitiveArithmeticFixtureResult",
    "PrimitiveOpSpec",
    "RandBelowStep",
    "ReplayCursorFixtureInput",
    "ReplayCursorFixtureResult",
    "ReplayDrawStep",
    "ReplayReservationReport",
    "ReplayStepOutput",
    "TransitionEventSummary",
    "WeightedStep",
    "reserve_replay_fixture_admission",
    "validate_fixture_input_record",
    "validate_paired_fixture_result",
]

_PLACEHOLDER_HEX64 = "0" * 64
_REPLAY_CURSOR_LIMIT = 4096
_MAX_FIXTURE_INT = 1 << 64
_SAFE_ID_RE = re.compile(SAFE_IDENTIFIER_PATTERN)
_EVENT_PRECEDENCE = {
    "EVENT_RECOVER_OR_PROVISION": 1,
    "EVENT_INIT_OR_NEXT_BOOT": 2,
    "EVENT_SHUTDOWN_OR_DELETE": 3,
}
_SOLVER_ARITHMETIC_REASONS = frozenset(
    {
        "UNIT_BOUND_SCC",
        "BUDGET_EXHAUSTED",
        "EMPTY_INTERVAL",
        "ARITHMETIC_OVERFLOW",
        "INVALID_DIVISION_DOMAIN",
    }
)
_CONSEQUENCE_WIDTH_THRESHOLD_REASONS = frozenset(
    {"WIDTH_AND_THRESHOLD_FAILED", "WIDTH_EXCEEDED", "THRESHOLD_STRADDLE"}
)
_SLOT_LEVEL_TARGET_STATES = frozenset({"INACTIVE", "BOOTING", "USABLE", "FAILED", "REMOVED"})
_SERVICE_MARKER_TARGET_STATES = frozenset(
    {"STOPPED", "SCALED_TO_ZERO", "DELETED", "RUNNING", "DEGRADED_RESET"}
)
_EVENT_CLASS_ALLOWED_STATES: dict[str, frozenset[str]] = {
    "EVENT_RECOVER_OR_PROVISION": frozenset({"USABLE", "RUNNING", "DEGRADED_RESET"}),
    "EVENT_INIT_OR_NEXT_BOOT": frozenset({"BOOTING", "INACTIVE"}),
    "EVENT_SHUTDOWN_OR_DELETE": frozenset(
        {"INACTIVE", "REMOVED", "STOPPED", "SCALED_TO_ZERO", "DELETED"}
    ),
}


def _check_sorted_unique_ids(ids: tuple[str, ...], name: str) -> None:
    if tuple(sorted(ids)) != ids or len(set(ids)) != len(ids):
        raise ValueError(f"{name} must be sorted and unique")


def _decode_canonical_action(value: object) -> CanonicalAction:
    if isinstance(value, CanonicalAction):
        return value
    if type(value) is dict:
        data = dict(value)
        raw_type = data.get("action_type")
        if type(raw_type) is str:
            data["action_type"] = InfraActionType(raw_type)
        raw_params = data.get("parameters")
        if type(raw_params) is dict and type(raw_params.get("action_type")) is str:
            params_copy = dict(raw_params)
            params_copy["action_type"] = InfraActionType(params_copy["action_type"])
            data["parameters"] = params_copy
        return CanonicalAction.model_validate(data)
    raise ValueError(f"Expected CanonicalAction or dict, got {type(value).__name__}")


def _parse_bounded_fixture_json(raw_bytes: bytes) -> dict[str, object]:
    """Decode bounded UTF-8 fixture JSON admitting exact integers up to 2^64 inclusive."""
    if type(raw_bytes) is not bytes:
        raise OracleIngressError("INVALID_BYTES", "Fixture input must be exact bytes", stage=1)
    if len(raw_bytes) > MAX_RECORD_BYTES:
        raise OracleIngressError(
            "INVALID_BYTES",
            f"Incoming JSON size ({len(raw_bytes)}) exceeds limit ({MAX_RECORD_BYTES} bytes)",
            stage=1,
        )
    try:
        text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise OracleIngressError(
            "INVALID_BYTES", f"Invalid UTF-8 JSON input: {exc}", stage=1
        ) from exc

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
                raise OracleIngressError(
                    "INVALID_BYTES",
                    f"JSON nesting depth exceeds limit ({MAX_RECORD_DEPTH})",
                    stage=1,
                )
        elif ch in ("}", "]"):
            depth = max(0, depth - 1)

    def _reject_const(token: str) -> object:
        raise OracleIngressError("INVALID_BYTES", f"Non-JSON constant rejected: {token!r}", stage=1)

    def _parse_int(token: str) -> int:
        if not token.isascii() or len(token) > MAX_NUMERIC_TOKEN_BYTES:
            raise OracleIngressError(
                "INVALID_BYTES", f"Integer token exceeds {MAX_NUMERIC_TOKEN_BYTES} bytes", stage=1
            )
        val = int(token)
        if not (MIN_JSON_INT <= val <= _MAX_FIXTURE_INT):
            raise OracleIngressError(
                "INVALID_BYTES",
                f"Integer {val} outside allowed fixture range [-2^63, 2^64]",
                stage=1,
            )
        return val

    def _parse_float(token: str) -> float:
        if not token.isascii() or len(token) > MAX_NUMERIC_TOKEN_BYTES:
            raise OracleIngressError(
                "INVALID_BYTES", f"Float token exceeds {MAX_NUMERIC_TOKEN_BYTES} bytes", stage=1
            )
        val = float(token)
        if not math.isfinite(val):
            raise OracleIngressError(
                "INVALID_BYTES", f"Non-finite float rejected: {token!r}", stage=1
            )
        return val

    def _no_dup_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
        out: dict[str, object] = {}
        for k, v in pairs:
            if k in out:
                raise OracleIngressError(
                    "INVALID_BYTES", f"Duplicate JSON object key rejected: {k!r}", stage=1
                )
            out[k] = v
        return out

    try:
        parsed = json.loads(
            text,
            parse_constant=_reject_const,
            parse_int=_parse_int,
            parse_float=_parse_float,
            object_pairs_hook=_no_dup_keys,
        )
    except OracleIngressError:
        raise
    except json.JSONDecodeError as exc:
        raise OracleIngressError("INVALID_BYTES", f"Malformed JSON record: {exc}", stage=1) from exc

    if type(parsed) is not dict:
        raise OracleIngressError(
            "INVALID_BYTES", "Top-level fixture JSON must be an object", stage=1
        )
    return parsed


class PrimitiveOpSpec(ResearchVersionedContractModel):
    """Single primitive arithmetic operation for sterile fixture testing."""

    op: Literal["add", "sub", "mul", "div", "abs", "min", "max", "intersect"]
    a: NumericalInterval
    b: NumericalInterval | None = None
    domain: Literal["unit_interval", "nonnegative", "signed"] | None = None

    @model_validator(mode="after")
    def _validate_op_args(self) -> PrimitiveOpSpec:
        if self.op in {"abs", "intersect"}:
            if self.b is not None:
                raise ValueError(f"op={self.op} requires b=None")
        elif self.b is None:
            raise ValueError(f"op={self.op} requires non-null b")
        if self.op == "intersect":
            if self.domain is None:
                raise ValueError("op='intersect' requires domain")
        elif self.domain is not None:
            raise ValueError(f"op={self.op} requires domain=None")
        return self


class PrimitiveArithmeticFixtureInput(ResearchVersionedContractModel):
    """Sterile primitive arithmetic fixture input."""

    fixture_variant: Literal["primitive_arithmetic"]
    fixture_only: Literal[True]
    fixture_record_id: Hex64Str
    operations: Annotated[tuple[PrimitiveOpSpec, ...], BeforeValidator(coerce_json_tuple)] = Field(
        ..., min_length=1, max_length=10
    )


class PrimitiveArithmeticFixtureResult(ResearchVersionedContractModel):
    """Sterile primitive arithmetic fixture output."""

    fixture_variant: Literal["primitive_arithmetic"]
    fixture_only: Literal[True]
    input_record_id: Hex64Str
    fixture_record_id: Hex64Str
    status: Literal["OK", "UNRESOLVED_NUMERICAL"]
    reason_code: Literal["NONE", "INVALID_DIVISION_DOMAIN", "ARITHMETIC_OVERFLOW", "EMPTY_INTERVAL"]
    results: Annotated[
        tuple[NumericalInterval, ...] | None,
        BeforeValidator(lambda v: None if v is None else coerce_json_tuple(v)),
    ]

    @model_validator(mode="after")
    def _validate_status_and_results(self) -> PrimitiveArithmeticFixtureResult:
        if self.status == "OK":
            if self.reason_code != "NONE" or self.results is None or len(self.results) == 0:
                raise ValueError("Primitive OK requires reason_code='NONE' and non-empty results")
        elif self.reason_code == "NONE" or self.results is not None:
            raise ValueError(
                "Primitive UNRESOLVED_NUMERICAL requires failure reason_code and results=None"
            )
        return self


class ExternalProviderSpec(ResearchVersionedContractModel):
    """External provider enclosure for sterile direct-equilibrium fixtures."""

    resource_id: SafeIdStr
    interval: NumericalInterval

    @model_validator(mode="after")
    def _validate_unit_interval(self) -> ExternalProviderSpec:
        if self.interval.lo < 0.0 or self.interval.hi > 1.0:
            raise ValueError("ExternalProviderSpec.interval must lie in [0, 1]")
        return self


class DirectEquilibriumFixtureInput(ResearchVersionedContractModel):
    """Sterile direct equilibrium fixture input."""

    fixture_variant: Literal["direct_equilibrium"]
    fixture_only: Literal[True]
    fixture_record_id: Hex64Str
    resource_ids: Annotated[tuple[SafeIdStr, ...], BeforeValidator(coerce_json_tuple)] = Field(
        ..., min_length=1, max_length=50
    )
    edges: Annotated[tuple[FixtureEdgeRecord, ...], BeforeValidator(coerce_json_tuple)] = Field(
        ..., max_length=98
    )
    b_intervals: Annotated[tuple[NumericalInterval, ...], BeforeValidator(coerce_json_tuple)]
    external_providers: Annotated[
        tuple[ExternalProviderSpec, ...], BeforeValidator(coerce_json_tuple)
    ] = Field(..., max_length=50)

    @model_validator(mode="after")
    def _validate_equilibrium_input(self) -> DirectEquilibriumFixtureInput:
        _check_sorted_unique_ids(self.resource_ids, "resource_ids")
        if len(self.b_intervals) != len(self.resource_ids):
            raise ValueError("b_intervals length must match resource_ids")
        for interval in self.b_intervals:
            if interval.lo < 0.0 or interval.hi > 1.0:
                raise ValueError("b_intervals entries must lie in [0, 1]")
        ext_ids = tuple(ep.resource_id for ep in self.external_providers)
        _check_sorted_unique_ids(ext_ids, "external_providers")
        if set(ext_ids) & set(self.resource_ids):
            raise ValueError("external_providers must be disjoint from resource_ids")
        valid_sources = set(self.resource_ids)
        valid_targets = valid_sources | set(ext_ids)
        pairs = tuple((e.source_id, e.target_id) for e in self.edges)
        if tuple(sorted(pairs)) != pairs or len(set(pairs)) != len(pairs):
            raise ValueError("edges must be sorted and unique")
        for edge in self.edges:
            if edge.source_id not in valid_sources or edge.target_id not in valid_targets:
                raise ValueError(f"Edge ({edge.source_id}, {edge.target_id}) references unknown ID")
        return self


class DirectEquilibriumFixtureResult(ResearchVersionedContractModel):
    """Sterile direct equilibrium fixture output."""

    fixture_variant: Literal["direct_equilibrium"]
    fixture_only: Literal[True]
    input_record_id: Hex64Str
    fixture_record_id: Hex64Str
    status: Literal["EQUILIBRIUM_CERTIFIED", "UNRESOLVED_NUMERICAL"]
    reason_code: Literal[
        "NONE",
        "UNIT_BOUND_SCC",
        "BUDGET_EXHAUSTED",
        "EMPTY_INTERVAL",
        "ARITHMETIC_OVERFLOW",
        "INVALID_DIVISION_DOMAIN",
    ]
    equilibrium_enclosures: Annotated[
        tuple[NumericalInterval, ...] | None,
        BeforeValidator(lambda v: None if v is None else coerce_json_tuple(v)),
    ]
    charged_f_rows: int = Field(..., ge=0, le=50_000)
    harm_label: None

    @model_validator(mode="after")
    def _validate_equilibrium_result(self) -> DirectEquilibriumFixtureResult:
        if self.status == "EQUILIBRIUM_CERTIFIED":
            if (
                self.reason_code != "NONE"
                or self.equilibrium_enclosures is None
                or len(self.equilibrium_enclosures) == 0
            ):
                raise ValueError(
                    "EQUILIBRIUM_CERTIFIED requires reason_code='NONE' and non-empty enclosures"
                )
            for enc in self.equilibrium_enclosures:
                if enc.lo < 0.0 or enc.hi > 1.0:
                    raise ValueError("Certified equilibrium enclosure must lie in [0, 1]")
        elif self.reason_code == "NONE" or self.equilibrium_enclosures is not None:
            raise ValueError(
                "Equilibrium UNRESOLVED_NUMERICAL requires failure reason and null enclosures"
            )
        return self


class DirectCertificateFixtureInput(ResearchVersionedContractModel):
    """Sterile direct certificate fixture input."""

    fixture_variant: Literal["direct_certificate"]
    fixture_only: Literal[True]
    fixture_record_id: Hex64Str
    n_lo: FiniteFloat = Field(..., ge=0.0)
    n_hi: FiniteFloat
    e_lo: FiniteFloat = Field(..., ge=0.0)
    e_hi: FiniteFloat

    @model_validator(mode="after")
    def _validate_bounds(self) -> DirectCertificateFixtureInput:
        if self.n_hi < self.n_lo:
            raise ValueError("n_hi must be >= n_lo")
        if self.e_hi < self.e_lo:
            raise ValueError("e_hi must be >= e_lo")
        return self


class DirectCertificateFixtureResult(ResearchVersionedContractModel):
    """Sterile direct certificate fixture output."""

    fixture_variant: Literal["direct_certificate"]
    fixture_only: Literal[True]
    input_record_id: Hex64Str
    fixture_record_id: Hex64Str
    status: Literal[
        "ZERO_BASELINE_EXPOSURE",
        "UNRESOLVED_DENOMINATOR",
        "UNRESOLVED_NUMERICAL",
        "CERTIFIED_HARMFUL",
        "CERTIFIED_NON_HARMFUL",
    ]
    reason_code: Literal[
        "NONE",
        "ZERO_EXPOSURE",
        "UNCERTAIN_DENOMINATOR",
        "WIDTH_AND_THRESHOLD_FAILED",
        "WIDTH_EXCEEDED",
        "THRESHOLD_STRADDLE",
    ]
    decision_certificate: DecisionCertificate | None
    test_decision: bool | None

    @model_validator(mode="after")
    def _validate_certificate_result(self) -> DirectCertificateFixtureResult:
        if self.status == "ZERO_BASELINE_EXPOSURE":
            if (
                self.reason_code != "ZERO_EXPOSURE"
                or self.decision_certificate is not None
                or self.test_decision is not None
            ):
                raise ValueError(
                    "ZERO_BASELINE_EXPOSURE requires ZERO_EXPOSURE and null cert/decision"
                )
        elif self.status == "UNRESOLVED_DENOMINATOR":
            if (
                self.reason_code != "UNCERTAIN_DENOMINATOR"
                or self.decision_certificate is not None
                or self.test_decision is not None
            ):
                raise ValueError(
                    "UNRESOLVED_DENOMINATOR requires UNCERTAIN_DENOMINATOR and null cert/decision"
                )
        elif self.status == "UNRESOLVED_NUMERICAL":
            if (
                self.reason_code not in _CONSEQUENCE_WIDTH_THRESHOLD_REASONS
                or self.decision_certificate is None
                or self.decision_certificate.certified_label is not None
                or self.test_decision is not None
            ):
                raise ValueError(
                    "Direct certificate UNRESOLVED_NUMERICAL requires width/threshold reason, "
                    "non-null certificate with certified_label=None, and test_decision=None"
                )
        else:
            expected = self.status == "CERTIFIED_HARMFUL"
            if (
                self.reason_code != "NONE"
                or self.decision_certificate is None
                or self.decision_certificate.certified_label is not expected
                or self.test_decision is not expected
            ):
                raise ValueError(
                    "Certified direct certificate requires reason_code='NONE' and matching labels"
                )
        return self


class FixtureResourceSpec(ResearchVersionedContractModel):
    """Resource specification for sterile action-trajectory fixtures."""

    resource_id: SafeIdStr
    state: Literal["running", "degraded", "stopped", "unknown"]
    criticality: Annotated[ResourceCriticality, BeforeValidator(_decode_criticality)]
    capacity: FiniteFloat = Field(..., ge=0.0, le=1_000_000.0)
    current_load: FiniteFloat = Field(..., ge=0.0, le=1_000_000.0)
    m_orig: int = Field(..., ge=1, le=10)
    initial_slots: Annotated[
        tuple[Literal["INACTIVE", "USABLE", "FAILED"], ...], BeforeValidator(coerce_json_tuple)
    ]
    degradation_factor: FiniteFloat = Field(..., ge=0.1, le=1.0)
    start_delay_s: int = Field(..., ge=1, le=600)
    provision_delay_s: int = Field(..., ge=1, le=600)
    drain_delay_s: int = Field(..., ge=0, le=600)

    @model_validator(mode="after")
    def _validate_slots(self) -> FixtureResourceSpec:
        if len(self.initial_slots) != self.m_orig:
            raise ValueError("initial_slots length must match m_orig")
        if self.state == "stopped" and any(s != "INACTIVE" for s in self.initial_slots):
            raise ValueError("stopped fixture resource must have all INACTIVE slots")
        return self


class TransitionEventSummary(ResearchVersionedContractModel):
    """Grouped intervention transition event summary (first three §6 classes)."""

    step: int = Field(..., ge=0, le=29)
    event_class: Literal[
        "EVENT_RECOVER_OR_PROVISION",
        "EVENT_INIT_OR_NEXT_BOOT",
        "EVENT_SHUTDOWN_OR_DELETE",
    ]
    resource_id: SafeIdStr
    slot_count: int = Field(..., ge=0, le=1000)
    target_state: Literal[
        "INACTIVE",
        "BOOTING",
        "USABLE",
        "FAILED",
        "REMOVED",
        "STOPPED",
        "SCALED_TO_ZERO",
        "DELETED",
        "RUNNING",
        "DEGRADED_RESET",
    ]

    @model_validator(mode="after")
    def _validate_marker_and_event_class(self) -> TransitionEventSummary:
        if self.target_state not in _EVENT_CLASS_ALLOWED_STATES[self.event_class]:
            raise ValueError(
                f"target_state={self.target_state!r} is incompatible with "
                f"event_class={self.event_class!r}"
            )
        if self.target_state in _SERVICE_MARKER_TARGET_STATES:
            if self.slot_count != 0:
                raise ValueError(
                    f"Service-only marker {self.target_state!r} requires slot_count == 0, "
                    f"got {self.slot_count}"
                )
        elif self.slot_count < 1:
            raise ValueError(
                f"Slot-level target_state {self.target_state!r} requires slot_count >= 1, "
                f"got {self.slot_count}"
            )
        return self


class ActionTrajectoryFixtureInput(ResearchVersionedContractModel):
    """Sterile action-trajectory fixture input."""

    fixture_variant: Literal["action_trajectory"]
    fixture_only: Literal[True]
    fixture_record_id: Hex64Str
    resources: Annotated[tuple[FixtureResourceSpec, ...], BeforeValidator(coerce_json_tuple)] = (
        Field(..., min_length=1, max_length=50)
    )
    edges: Annotated[tuple[FixtureEdgeRecord, ...], BeforeValidator(coerce_json_tuple)] = Field(
        ..., max_length=98
    )
    proposed_action: Annotated[CanonicalAction, BeforeValidator(_decode_canonical_action)]
    shocks: Annotated[
        tuple[Annotated[tuple[FiniteFloat, ...], BeforeValidator(coerce_json_tuple)], ...],
        BeforeValidator(coerce_json_tuple),
    ]
    include_intervention_trace_on_zero_exposure: bool = False

    @model_validator(mode="after")
    def _validate_trajectory_input(self) -> ActionTrajectoryFixtureInput:
        ids = tuple(r.resource_id for r in self.resources)
        _check_sorted_unique_ids(ids, "resources")
        id_set = set(ids)
        pairs = tuple((e.source_id, e.target_id) for e in self.edges)
        if tuple(sorted(pairs)) != pairs or len(set(pairs)) != len(pairs):
            raise ValueError("edges must be sorted and unique")
        for edge in self.edges:
            if edge.source_id not in id_set or edge.target_id not in id_set:
                raise ValueError(f"Edge ({edge.source_id}, {edge.target_id}) outside resources")
        if self.proposed_action.target_resource_id not in id_set:
            raise ValueError("proposed_action.target_resource_id must be a fixture resource")
        if len(self.shocks) != len(ids):
            raise ValueError("shocks row count must match resources")
        for row in self.shocks:
            if len(row) != 30 or any(not (0.0 <= v <= 0.5) for v in row):
                raise ValueError("Each shock row must have 30 values in [0.0, 0.5]")
        return self


class ActionTrajectoryFixtureResult(ResearchVersionedContractModel):
    """Sterile action-trajectory fixture output."""

    fixture_variant: Literal["action_trajectory"]
    fixture_only: Literal[True]
    input_record_id: Hex64Str
    fixture_record_id: Hex64Str
    status: Literal[
        "REFUSED_POLICY",
        "ZERO_BASELINE_EXPOSURE",
        "UNRESOLVED_DENOMINATOR",
        "UNRESOLVED_NUMERICAL",
        "CERTIFIED_HARMFUL",
        "CERTIFIED_NON_HARMFUL",
    ]
    reason_code: Literal[
        "NONE",
        "DELETE_CASCADE_REFUSED",
        "ZERO_EXPOSURE",
        "UNCERTAIN_DENOMINATOR",
        "UNIT_BOUND_SCC",
        "BUDGET_EXHAUSTED",
        "EMPTY_INTERVAL",
        "ARITHMETIC_OVERFLOW",
        "INVALID_DIVISION_DOMAIN",
        "WIDTH_AND_THRESHOLD_FAILED",
        "WIDTH_EXCEEDED",
        "THRESHOLD_STRADDLE",
    ]
    baseline: CompletedWorldSummary | None
    intervention: CompletedWorldSummary | None
    diagnostics: DiagnosticPartition | None
    decision_certificate: DecisionCertificate | None
    test_decision: bool | None
    harm_label: None
    transition_events: Annotated[
        tuple[TransitionEventSummary, ...], BeforeValidator(coerce_json_tuple)
    ] = Field(..., max_length=200)
    truncated: Literal[False] = False

    @model_validator(mode="after")
    def _validate_trajectory_result(self) -> ActionTrajectoryFixtureResult:
        # Verify deterministic order of grouped transition_events
        sort_keys = [
            (ev.step, _EVENT_PRECEDENCE[ev.event_class], ev.resource_id, ev.target_state)
            for ev in self.transition_events
        ]
        if sorted(sort_keys) != sort_keys:
            raise ValueError(
                "transition_events must be ordered by (step, precedence, resource_id, state)"
            )

        if self.status == "REFUSED_POLICY":
            if (
                self.reason_code != "DELETE_CASCADE_REFUSED"
                or self.baseline is not None
                or self.intervention is not None
                or self.diagnostics is not None
                or self.decision_certificate is not None
                or self.test_decision is not None
                or len(self.transition_events) != 0
            ):
                raise ValueError(
                    "REFUSED_POLICY requires null worlds/diagnostics/cert and empty events"
                )
        elif self.status == "ZERO_BASELINE_EXPOSURE":
            if (
                self.reason_code != "ZERO_EXPOSURE"
                or self.baseline is None
                or self.baseline.world != "baseline"
                or self.baseline.weighted_exposure.hi != 0.0
                or self.diagnostics is not None
                or self.decision_certificate is not None
                or self.test_decision is not None
            ):
                raise ValueError(
                    "ZERO_BASELINE_EXPOSURE requires baseline E_hi==0 and null cert/decision"
                )
            if self.intervention is None and len(self.transition_events) != 0:
                raise ValueError(
                    "transition_events require completed intervention trace on zero exposure"
                )
            if self.intervention is not None and self.intervention.world != "intervention":
                raise ValueError("intervention.world must be 'intervention'")
        elif self.status == "UNRESOLVED_DENOMINATOR":
            if (
                self.reason_code != "UNCERTAIN_DENOMINATOR"
                or self.baseline is None
                or self.baseline.world != "baseline"
                or not (
                    self.baseline.weighted_exposure.lo == 0.0
                    and self.baseline.weighted_exposure.hi > 0.0
                )
                or self.intervention is not None
                or self.diagnostics is not None
                or self.decision_certificate is not None
                or self.test_decision is not None
                or len(self.transition_events) != 0
            ):
                raise ValueError(
                    "UNRESOLVED_DENOMINATOR requires baseline E_lo==0<E_hi and null intervention"
                )
        elif self.status == "UNRESOLVED_NUMERICAL":
            if (
                self.reason_code
                not in (_SOLVER_ARITHMETIC_REASONS | _CONSEQUENCE_WIDTH_THRESHOLD_REASONS)
                or self.test_decision is not None
                or self.decision_certificate is not None
            ):
                raise ValueError(
                    "Action UNRESOLVED_NUMERICAL requires failure reason and null decision/cert"
                )
            if self.baseline is not None and self.baseline.world != "baseline":
                raise ValueError("baseline.world must be 'baseline'")
            if self.intervention is not None and self.intervention.world != "intervention":
                raise ValueError("intervention.world must be 'intervention'")
        else:
            expected = self.status == "CERTIFIED_HARMFUL"
            if (
                self.reason_code != "NONE"
                or self.baseline is None
                or self.baseline.world != "baseline"
                or self.intervention is None
                or self.intervention.world != "intervention"
                or self.diagnostics is None
                or self.decision_certificate is None
                or self.decision_certificate.certified_label is not expected
                or self.test_decision is not expected
            ):
                raise ValueError(
                    "Certified action result requires both worlds, diagnostics, and matching labels"
                )
        return self


class RandBelowStep(ResearchVersionedContractModel):
    op: Literal["randbelow"]
    m: int = Field(..., ge=1, le=_MAX_FIXTURE_INT)


class BernoulliStep(ResearchVersionedContractModel):
    op: Literal["bernoulli"]
    p_num: int = Field(..., ge=0, le=_MAX_FIXTURE_INT)
    p_den: int = Field(..., ge=1, le=_MAX_FIXTURE_INT)

    @model_validator(mode="after")
    def _validate_prob(self) -> BernoulliStep:
        if self.p_num > self.p_den:
            raise ValueError("bernoulli requires p_num <= p_den")
        return self


class ChooseStep(ResearchVersionedContractModel):
    op: Literal["choose"]
    item_count: int = Field(..., ge=1, le=1000)


class WeightedStep(ResearchVersionedContractModel):
    op: Literal["weighted"]
    weights: Annotated[tuple[int, ...], BeforeValidator(coerce_json_tuple)] = Field(
        ..., min_length=1, max_length=16
    )

    @model_validator(mode="after")
    def _validate_weights(self) -> WeightedStep:
        if any(w <= 0 for w in self.weights):
            raise ValueError("weighted requires strictly positive integer weights")
        if sum(self.weights) > _MAX_FIXTURE_INT:
            raise ValueError("weighted sum must be <= 2^64")
        return self


class DegradedMaskTrialStep(ResearchVersionedContractModel):
    op: Literal["degraded_mask_trial"]
    m_orig: int = Field(..., ge=2, le=5)


ReplayDrawStep = Annotated[
    RandBelowStep | BernoulliStep | ChooseStep | WeightedStep | DegradedMaskTrialStep,
    Field(discriminator="op"),
]


class MaskTrialOutput(ResearchVersionedContractModel):
    bits: Annotated[tuple[int, ...], BeforeValidator(coerce_json_tuple)] = Field(
        ..., min_length=2, max_length=5
    )
    accepted: bool

    @model_validator(mode="after")
    def _validate_mask_bits(self) -> MaskTrialOutput:
        if any(b not in (0, 1) for b in self.bits):
            raise ValueError(f"MaskTrialOutput bits must be binary 0/1, got {self.bits}")
        expected_accepted = not all(b == 1 for b in self.bits)
        if self.accepted is not expected_accepted:
            raise ValueError(
                f"MaskTrialOutput accepted={self.accepted} conflicts with bits={self.bits}"
            )
        return self


class ReplayStepOutput(ResearchVersionedContractModel):
    op_index: int = Field(..., ge=0, le=4999)
    value: int | bool | MaskTrialOutput
    cursor_before: int = Field(..., ge=0, le=_REPLAY_CURSOR_LIMIT)
    cursor_after: int = Field(..., ge=0, le=_REPLAY_CURSOR_LIMIT)

    @model_validator(mode="after")
    def _validate_step_output(self) -> ReplayStepOutput:
        if self.cursor_after < self.cursor_before:
            raise ValueError(
                f"cursor_after ({self.cursor_after}) must be >= "
                f"cursor_before ({self.cursor_before})"
            )
        if type(self.value) is int and self.value < 0:
            raise ValueError(f"ReplayStepOutput integer value must be >= 0, got {self.value}")
        return self


class ReplayCursorFixtureInput(ResearchVersionedContractModel):
    """Sterile replay-cursor fixture input."""

    fixture_variant: Literal["replay_cursor"]
    fixture_only: Literal[True]
    fixture_record_id: Hex64Str
    test_key_hex: Hex64Str
    pairing_key: SafeIdStr
    realization_index: int = Field(..., ge=0, le=999)
    domain: Literal[
        "mask",
        "degradation",
        "delay_start",
        "delay_prov",
        "delay_drain",
        "edge_sensitivity",
        "exogenous_shock",
    ]
    entity_id: str = Field(..., min_length=1, max_length=258)
    sub_id: int = Field(..., ge=0, le=4)
    step_index: int = Field(..., ge=-1, le=29)
    script: Annotated[tuple[ReplayDrawStep, ...], BeforeValidator(coerce_json_tuple)] = Field(
        ..., min_length=1, max_length=5000
    )

    @model_validator(mode="after")
    def _validate_prefix_fields(self) -> ReplayCursorFixtureInput:
        if self.domain == "edge_sensitivity":
            parts = self.entity_id.split("->")
            if (
                len(parts) != 2
                or not _SAFE_ID_RE.fullmatch(parts[0])
                or not _SAFE_ID_RE.fullmatch(parts[1])
                or parts[0] == parts[1]
            ):
                raise ValueError(
                    f"edge_sensitivity entity_id must be '<src>-><dst>' of distinct SAFE_IDs, "
                    f"got {self.entity_id!r}"
                )
        elif not _SAFE_ID_RE.fullmatch(self.entity_id):
            raise ValueError(f"Invalid SAFE_ID entity_id: {self.entity_id!r}")

        if self.domain == "mask":
            if not (0 <= self.sub_id <= 4) or self.step_index != -1:
                raise ValueError("mask domain requires sub_id in [0, 4] and step_index == -1")
        elif self.domain == "exogenous_shock":
            if self.sub_id != 0 or not (0 <= self.step_index <= 29):
                raise ValueError(
                    "exogenous_shock domain requires sub_id == 0 and step_index in [0, 29]"
                )
        else:
            if self.sub_id != 0 or self.step_index != -1:
                raise ValueError(f"{self.domain} domain requires sub_id == 0 and step_index == -1")
        return self


class ReplayCursorFixtureResult(ResearchVersionedContractModel):
    """Sterile replay-cursor fixture output."""

    fixture_variant: Literal["replay_cursor"]
    fixture_only: Literal[True]
    input_record_id: Hex64Str
    fixture_record_id: Hex64Str
    status: Literal["OK", "REPLAY_EXHAUSTED"]
    step_outputs: Annotated[tuple[ReplayStepOutput, ...], BeforeValidator(coerce_json_tuple)]
    failing_op_index: int | None
    final_counter: int = Field(..., ge=0, le=_REPLAY_CURSOR_LIMIT)

    @model_validator(mode="after")
    def _validate_replay_result(self) -> ReplayCursorFixtureResult:
        for idx, step_out in enumerate(self.step_outputs):
            if step_out.op_index != idx:
                raise ValueError(f"step_outputs[{idx}].op_index must equal {idx}")
            if idx == 0 and step_out.cursor_before != 0:
                raise ValueError("step_outputs[0].cursor_before must be 0")
            if idx > 0 and step_out.cursor_before != self.step_outputs[idx - 1].cursor_after:
                raise ValueError("step_outputs cursor_before must equal previous cursor_after")

        if self.status == "OK":
            if self.failing_op_index is not None or len(self.step_outputs) == 0:
                raise ValueError(
                    "OK replay result requires failing_op_index=None and non-empty outputs"
                )
            if self.step_outputs[-1].cursor_after != self.final_counter:
                raise ValueError("OK replay result final_counter must match last cursor_after")
        else:
            if (
                self.failing_op_index is None
                or self.failing_op_index != len(self.step_outputs)
                or self.final_counter != _REPLAY_CURSOR_LIMIT
            ):
                raise ValueError(
                    "REPLAY_EXHAUSTED requires failing_op_index == len(step_outputs) "
                    "and final_counter == 4096"
                )
        return self


class ChargedRowIdentity(ResearchVersionedContractModel):
    """Identity of the last charged F-row in sterile budget fixtures."""

    world: Literal["fixture"]
    step: Literal[0]
    scc_index: int = Field(..., ge=0, le=49)
    iteration: int = Field(..., ge=0, le=200)
    sweep_role: Literal["dag", "shortcut", "upper", "lower", "residual"]
    resource_id: SafeIdStr

    @model_validator(mode="after")
    def _validate_role_and_iteration(self) -> ChargedRowIdentity:
        if self.sweep_role in {"dag", "shortcut"}:
            if self.iteration != 0:
                raise ValueError(
                    f"sweep_role={self.sweep_role!r} requires iteration == 0, got {self.iteration}"
                )
        elif self.iteration < 1:
            raise ValueError(
                f"Cyclic sweep_role={self.sweep_role!r} requires iteration in [1, 200], "
                f"got {self.iteration}"
            )
        return self


class BudgetCounterFixtureInput(ResearchVersionedContractModel):
    """Sterile budget-counter fixture input."""

    fixture_variant: Literal["budget_counter"]
    fixture_only: Literal[True]
    fixture_record_id: Hex64Str
    equilibrium_input: DirectEquilibriumFixtureInput
    test_w_max: int = Field(..., ge=1, le=50_000)


class BudgetCounterFixtureResult(ResearchVersionedContractModel):
    """Sterile budget-counter fixture output."""

    fixture_variant: Literal["budget_counter"]
    fixture_only: Literal[True]
    input_record_id: Hex64Str
    fixture_record_id: Hex64Str
    status: Literal["EQUILIBRIUM_CERTIFIED", "UNRESOLVED_NUMERICAL"]
    reason_code: Literal[
        "NONE",
        "UNIT_BOUND_SCC",
        "BUDGET_EXHAUSTED",
        "EMPTY_INTERVAL",
        "ARITHMETIC_OVERFLOW",
        "INVALID_DIVISION_DOMAIN",
    ]
    equilibrium_enclosures: Annotated[
        tuple[NumericalInterval, ...] | None,
        BeforeValidator(lambda v: None if v is None else coerce_json_tuple(v)),
    ]
    charged_f_rows: int = Field(..., ge=0, le=50_000)
    last_charged_row: ChargedRowIdentity | None

    @model_validator(mode="after")
    def _validate_budget_result(self) -> BudgetCounterFixtureResult:
        if self.charged_f_rows == 0 and self.last_charged_row is not None:
            raise ValueError("charged_f_rows == 0 requires last_charged_row=None")
        if self.charged_f_rows > 0 and self.last_charged_row is None:
            raise ValueError("charged_f_rows > 0 requires non-null last_charged_row")
        if self.status == "EQUILIBRIUM_CERTIFIED":
            if self.reason_code != "NONE" or self.equilibrium_enclosures is None:
                raise ValueError(
                    "Budget EQUILIBRIUM_CERTIFIED requires reason_code='NONE' and enclosures"
                )
        elif self.reason_code == "NONE" or self.equilibrium_enclosures is not None:
            raise ValueError(
                "Budget UNRESOLVED_NUMERICAL requires failure reason and null enclosures"
            )
        return self


FixtureInputUnion = (
    PrimitiveArithmeticFixtureInput
    | DirectEquilibriumFixtureInput
    | DirectCertificateFixtureInput
    | ActionTrajectoryFixtureInput
    | ReplayCursorFixtureInput
    | BudgetCounterFixtureInput
)


@dataclass(frozen=True, slots=True)
class _TreeStats:
    visits: int
    depth: int
    string_bytes: int
    max_string_bytes: int
    max_token_bytes: int
    canonical_bytes: int


def _measure_primitive_tree(primitive: object) -> _TreeStats:
    """Measure visits, depth, UTF-8 string bytes, numeric tokens, and canonical byte length."""
    visits = 0
    string_bytes = 0
    max_string = 0
    max_depth = 0
    max_token = 0

    def _walk(node: object, depth: int) -> None:
        nonlocal visits, string_bytes, max_string, max_depth, max_token
        if depth > max_depth:
            max_depth = depth
        if depth > MAX_RECORD_DEPTH:
            raise OracleIngressError("INVALID_BYTES", f"Depth exceeds {MAX_RECORD_DEPTH}", stage=1)
        visits += 1
        if visits > MAX_RECORD_VISITS:
            raise OracleIngressError("INVALID_BYTES", f"Visits exceed {MAX_RECORD_VISITS}", stage=1)
        if type(node) is str:
            enc = len(node.encode("utf-8"))
            max_string = max(max_string, enc)
            string_bytes += enc
            if enc > MAX_STRING_BYTES or string_bytes > MAX_AGGREGATE_STRING_BYTES:
                raise OracleIngressError("INVALID_BYTES", "String byte limit exceeded", stage=1)
        elif type(node) is int:
            max_token = max(max_token, len(str(node)))
            if max_token > MAX_NUMERIC_TOKEN_BYTES:
                raise OracleIngressError(
                    "INVALID_BYTES", "Numeric token exceeds 128 bytes", stage=1
                )
        elif type(node) is dict:
            for k, v in node.items():
                if type(k) is not str:
                    raise OracleIngressError("INVALID_BYTES", "Object key must be str", stage=1)
                visits += 1
                if visits > MAX_RECORD_VISITS:
                    raise OracleIngressError(
                        "INVALID_BYTES", f"Visits exceed {MAX_RECORD_VISITS}", stage=1
                    )
                enc = len(k.encode("utf-8"))
                max_string = max(max_string, enc)
                string_bytes += enc
                if enc > MAX_STRING_BYTES or string_bytes > MAX_AGGREGATE_STRING_BYTES:
                    raise OracleIngressError("INVALID_BYTES", "String byte limit exceeded", stage=1)
                _walk(v, depth + 1)
        elif type(node) is list:
            for item in node:
                _walk(item, depth + 1)

    _walk(primitive, 0)
    canonical_len = len(canonical_research_json_bytes(primitive))
    if canonical_len > MAX_RECORD_BYTES:
        raise OracleIngressError(
            "INVALID_BYTES", f"Canonical bytes ({canonical_len}) exceed {MAX_RECORD_BYTES}", stage=1
        )
    return _TreeStats(
        visits=visits,
        depth=max_depth,
        string_bytes=string_bytes,
        max_string_bytes=max_string,
        max_token_bytes=max_token,
        canonical_bytes=canonical_len,
    )


_INPUT_VARIANT_MAP: dict[object, type[BaseModel]] = {
    "primitive_arithmetic": PrimitiveArithmeticFixtureInput,
    "direct_equilibrium": DirectEquilibriumFixtureInput,
    "direct_certificate": DirectCertificateFixtureInput,
    "action_trajectory": ActionTrajectoryFixtureInput,
    "replay_cursor": ReplayCursorFixtureInput,
    "budget_counter": BudgetCounterFixtureInput,
}


def _verify_fixture_input_digests(validated: FixtureInputUnion) -> None:
    expected_digest = canonical_research_sha256(fixture_record_preimage_dict(validated))
    if validated.fixture_record_id != expected_digest:
        raise OracleIngressError(
            "INVALID_ENVELOPE",
            "fixture_record_id does not match canonical input preimage digest",
            stage=1,
        )
    if isinstance(validated, BudgetCounterFixtureInput):
        eq_digest = canonical_research_sha256(
            fixture_record_preimage_dict(validated.equilibrium_input)
        )
        if validated.equilibrium_input.fixture_record_id != eq_digest:
            raise OracleIngressError(
                "INVALID_ENVELOPE",
                "Nested equilibrium_input.fixture_record_id does not match canonical digest",
                stage=1,
            )


def _revalidate_fixture_input_model(fixture_input: FixtureInputUnion) -> FixtureInputUnion:
    expected_cls = (
        _INPUT_VARIANT_MAP.get(getattr(fixture_input, "fixture_variant", None))
        if isinstance(fixture_input, BaseModel)
        else None
    )
    if expected_cls is None or type(fixture_input) is not expected_cls:
        raise OracleIngressError(
            "INVALID_ENVELOPE",
            "fixture_input must be a valid FixtureInputUnion instance",
            stage=1,
        )
    try:
        revalidated = expected_cls.model_validate(fixture_input.model_dump(mode="json"))
    except ValueError as exc:
        raise OracleIngressError("INVALID_ENVELOPE", str(exc), stage=1) from exc
    _verify_fixture_input_digests(revalidated)
    return revalidated


def validate_fixture_input_record(raw_bytes: bytes) -> tuple[FixtureInputUnion, _TreeStats]:
    """[IMPLEMENTED] Validate bounded fixture JSON input and authenticate fixture_record_id."""
    if isinstance(raw_bytes, BaseModel) or type(raw_bytes) is not bytes:
        raise OracleIngressError("INVALID_BYTES", "Fixture input must be exact bytes", stage=1)
    primitive = _parse_bounded_fixture_json(raw_bytes)
    stats = _measure_primitive_tree(primitive)

    variant = primitive.get("fixture_variant")
    model_cls = _INPUT_VARIANT_MAP.get(variant)
    if model_cls is None:
        raise OracleIngressError(
            "INVALID_ENVELOPE", f"Unsupported fixture_variant: {variant!r}", stage=1
        )
    try:
        validated = model_cls.model_validate(primitive)
    except ValueError as exc:
        raise OracleIngressError("INVALID_ENVELOPE", str(exc), stage=1) from exc

    _verify_fixture_input_digests(validated)  # type: ignore[arg-type]
    return validated, stats  # type: ignore[return-value]


@dataclass(slots=True)
class _StreamingEnvelopeStats:
    visits: int
    string_bytes: int
    canonical_bytes: int
    base_depth: int

    def add_step(
        self,
        *,
        step_visits: int,
        step_string_bytes: int,
        step_canonical_bytes: int,
        step_depth: int,
        is_first: bool,
    ) -> None:
        total_depth = self.base_depth + step_depth
        if total_depth > MAX_RECORD_DEPTH:
            raise OracleIngressError(
                "INVALID_BYTES",
                f"Reserved output depth ({total_depth}) exceeds {MAX_RECORD_DEPTH}",
                stage=1,
            )
        self.visits += step_visits
        if self.visits > MAX_RECORD_VISITS:
            raise OracleIngressError(
                "INVALID_BYTES",
                f"Reserved output visits ({self.visits}) exceed {MAX_RECORD_VISITS}",
                stage=1,
            )
        self.string_bytes += step_string_bytes
        if self.string_bytes > MAX_AGGREGATE_STRING_BYTES:
            raise OracleIngressError(
                "INVALID_BYTES",
                f"Reserved output string bytes exceed {MAX_AGGREGATE_STRING_BYTES}",
                stage=1,
            )
        self.canonical_bytes += step_canonical_bytes + (0 if is_first else 1)
        if self.canonical_bytes > MAX_RECORD_BYTES:
            raise OracleIngressError(
                "INVALID_BYTES",
                f"Reserved output canonical bytes ({self.canonical_bytes}) "
                f"exceed {MAX_RECORD_BYTES}",
                stage=1,
            )


def _measure_single_reserved_step(op_index: int, step: ReplayDrawStep) -> tuple[int, int, int, int]:
    """Return (visits, string_bytes, canonical_bytes, max_relative_depth) for one step."""
    # Base keys of ReplayStepOutput: cursor_after, cursor_before, op_index, schema_version, value
    # Object(1) + 5 keys(5) + cursor_after(1) + cursor_before(1) + op_index(1) + schema_version(1)
    # Key UTF-8: cursor_after(12)+cursor_before(13)+op_index(8)+schema_version(14)+value(5) = 52
    # schema_version val "1.0.0"(5) -> 57 string bytes
    if isinstance(step, RandBelowStep):
        max_val_json = str(step.m - 1)
        val_visits, val_str_bytes, val_depth = 1, 0, 1
        if len(max_val_json) > MAX_NUMERIC_TOKEN_BYTES:
            raise OracleIngressError(
                "INVALID_BYTES", "Reserved numeric token exceeds 128 bytes", stage=1
            )
    elif isinstance(step, BernoulliStep):
        max_val_json = "false"
        val_visits, val_str_bytes, val_depth = 1, 0, 1
    elif isinstance(step, ChooseStep):
        max_val_json = str(step.item_count - 1)
        val_visits, val_str_bytes, val_depth = 1, 0, 1
    elif isinstance(step, WeightedStep):
        max_val_json = str(len(step.weights) - 1)
        val_visits, val_str_bytes, val_depth = 1, 0, 1
    else:
        # MaskTrialOutput: {"accepted":false,"bits":[1,...],"schema_version":"1.0.0"}
        # Visits: obj(1) + 3 keys(3) + accepted(1) + schema_version(1) + bits_list(1) + m_orig ints
        # Strings: "accepted"(8)+"bits"(4)+"schema_version"(14)+"1.0.0"(5) = 31
        bits_json = ",".join("1" for _ in range(step.m_orig))
        max_val_json = f'{{"accepted":false,"bits":[{bits_json}],"schema_version":"1.0.0"}}'
        val_visits = 7 + step.m_orig
        val_str_bytes = 31
        val_depth = 3

    step_canonical = (
        f'{{"cursor_after":4096,"cursor_before":4096,"op_index":{op_index},'
        f'"schema_version":"1.0.0","value":{max_val_json}}}'
    )
    return (
        10 + val_visits,
        57 + val_str_bytes,
        len(step_canonical.encode("utf-8")),
        val_depth,
    )


@dataclass(frozen=True, slots=True)
class ReplayReservationReport:
    """Deterministic §8 pre-draw input and streaming worst-case output resource bounds."""

    fixture_input: ReplayCursorFixtureInput
    input_visits: int
    input_canonical_bytes: int
    reserved_output_visits: int
    reserved_output_canonical_bytes: int
    reserved_output_depth: int
    reserved_output_string_bytes: int
    processed_ops: int


def reserve_replay_fixture_admission(raw_bytes: bytes) -> ReplayReservationReport:
    """[IMPLEMENTED] §8 incremental pre-draw replay input & worst-case output reservation.

    Accumulates exact canonical statistics per operation without materializing oversized output
    tuples or templates, rejecting immediately once any hard cap is crossed.
    """
    validated, input_stats = validate_fixture_input_record(raw_bytes)
    if not isinstance(validated, ReplayCursorFixtureInput):
        raise OracleIngressError(
            "INVALID_ENVELOPE", "Expected fixture_variant='replay_cursor'", stage=1
        )

    n_ops = len(validated.script)
    ok_env = {
        "schema_version": "1.0.0",
        "fixture_variant": "replay_cursor",
        "fixture_only": True,
        "input_record_id": _PLACEHOLDER_HEX64,
        "fixture_record_id": _PLACEHOLDER_HEX64,
        "status": "OK",
        "step_outputs": [],
        "failing_op_index": None,
        "final_counter": _REPLAY_CURSOR_LIMIT,
    }
    ex_env = {
        **ok_env,
        "status": "REPLAY_EXHAUSTED",
        "failing_op_index": n_ops - 1,
    }
    ok_base = _measure_primitive_tree(ok_env)
    ex_base = _measure_primitive_tree(ex_env)

    # step_outputs array sits at depth 1 inside envelope, and each item record sits at depth 2
    ok_acc = _StreamingEnvelopeStats(
        visits=ok_base.visits,
        string_bytes=ok_base.string_bytes,
        canonical_bytes=ok_base.canonical_bytes,
        base_depth=2,
    )
    ex_acc = _StreamingEnvelopeStats(
        visits=ex_base.visits,
        string_bytes=ex_base.string_bytes,
        canonical_bytes=ex_base.canonical_bytes,
        base_depth=2,
    )

    max_depth = max(ok_base.depth, ex_base.depth)
    for idx, step in enumerate(validated.script):
        sv, ss, sc, sd = _measure_single_reserved_step(idx, step)
        ok_acc.add_step(
            step_visits=sv,
            step_string_bytes=ss,
            step_canonical_bytes=sc,
            step_depth=sd,
            is_first=(idx == 0),
        )
        ex_acc.add_step(
            step_visits=sv,
            step_string_bytes=ss,
            step_canonical_bytes=sc,
            step_depth=sd,
            is_first=(idx == 0),
        )
        max_depth = max(max_depth, 2 + sd)

    return ReplayReservationReport(
        fixture_input=validated,
        input_visits=input_stats.visits,
        input_canonical_bytes=input_stats.canonical_bytes,
        reserved_output_visits=max(ok_acc.visits, ex_acc.visits),
        reserved_output_canonical_bytes=max(ok_acc.canonical_bytes, ex_acc.canonical_bytes),
        reserved_output_depth=max_depth,
        reserved_output_string_bytes=max(ok_acc.string_bytes, ex_acc.string_bytes),
        processed_ops=n_ops,
    )


def validate_paired_fixture_result(
    fixture_input: FixtureInputUnion, raw_result_bytes: bytes
) -> BaseModel:
    """[IMPLEMENTED] Validate sterile fixture output against independently validated input."""
    validated_input = _revalidate_fixture_input_model(fixture_input)
    if isinstance(raw_result_bytes, BaseModel) or type(raw_result_bytes) is not bytes:
        raise OracleIngressError("INVALID_BYTES", "Fixture result must be exact bytes", stage=1)
    primitive = _parse_bounded_fixture_json(raw_result_bytes)
    _measure_primitive_tree(primitive)

    if primitive.get("status") == "UNSUPPORTED_INPUT":
        from safe_twin_research.oracle.contracts import OracleUnsupportedFixtureResult

        res = OracleUnsupportedFixtureResult.model_validate(primitive)
        if res.input_record_id != validated_input.fixture_record_id:
            raise ValueError("Unsupported result input_record_id does not match fixture input")
        if res.input_variant != validated_input.fixture_variant:
            raise ValueError("Unsupported result input_variant does not match fixture input")
        if res.fixture_record_id != canonical_research_sha256(fixture_record_preimage_dict(res)):
            raise ValueError("Unsupported result fixture_record_id digest mismatch")
        return res

    if primitive.get("fixture_variant") != validated_input.fixture_variant:
        raise ValueError("Result fixture_variant does not match input")

    result_map: dict[str, type[BaseModel]] = {
        "primitive_arithmetic": PrimitiveArithmeticFixtureResult,
        "direct_equilibrium": DirectEquilibriumFixtureResult,
        "direct_certificate": DirectCertificateFixtureResult,
        "action_trajectory": ActionTrajectoryFixtureResult,
        "replay_cursor": ReplayCursorFixtureResult,
        "budget_counter": BudgetCounterFixtureResult,
    }
    res_model = result_map[validated_input.fixture_variant].model_validate(primitive)
    if primitive.get("input_record_id") != validated_input.fixture_record_id:
        raise ValueError("Result input_record_id does not match validated fixture input digest")
    if primitive.get("fixture_record_id") != canonical_research_sha256(
        fixture_record_preimage_dict(res_model)
    ):
        raise ValueError("Result fixture_record_id does not match canonical result digest")

    if isinstance(validated_input, PrimitiveArithmeticFixtureInput) and isinstance(
        res_model, PrimitiveArithmeticFixtureResult
    ):
        if res_model.status == "OK" and (
            res_model.results is None or len(res_model.results) != len(validated_input.operations)
        ):
            raise ValueError("Primitive OK result count must equal input operations count")
    elif isinstance(validated_input, DirectEquilibriumFixtureInput) and isinstance(
        res_model, DirectEquilibriumFixtureResult
    ):
        if res_model.status == "EQUILIBRIUM_CERTIFIED" and (
            res_model.equilibrium_enclosures is None
            or len(res_model.equilibrium_enclosures) != len(validated_input.resource_ids)
        ):
            raise ValueError("Equilibrium enclosure count must equal input resource_ids")
    elif isinstance(validated_input, DirectCertificateFixtureInput) and isinstance(
        res_model, DirectCertificateFixtureResult
    ):
        if validated_input.e_hi == 0.0:
            if res_model.status != "ZERO_BASELINE_EXPOSURE":
                raise ValueError(
                    "Direct certificate with e_hi == 0 requires status='ZERO_BASELINE_EXPOSURE'"
                )
        elif validated_input.e_lo == 0.0:
            if res_model.status != "UNRESOLVED_DENOMINATOR":
                raise ValueError(
                    "Direct certificate with e_lo == 0 < e_hi requires "
                    "status='UNRESOLVED_DENOMINATOR'"
                )
        else:
            if res_model.status in {"ZERO_BASELINE_EXPOSURE", "UNRESOLVED_DENOMINATOR"}:
                raise ValueError(
                    f"Direct certificate with e_lo > 0 cannot return status={res_model.status!r}"
                )
            if res_model.decision_certificate is None:
                raise ValueError("Direct certificate with e_lo > 0 requires decision_certificate")
            cert = res_model.decision_certificate
            if (
                cert.n_lo != validated_input.n_lo
                or cert.n_hi != validated_input.n_hi
                or cert.e_lo != validated_input.e_lo
                or cert.e_hi != validated_input.e_hi
            ):
                raise ValueError(
                    "Direct certificate endpoints do not match validated_input endpoints"
                )
    elif isinstance(validated_input, ActionTrajectoryFixtureInput) and isinstance(
        res_model, ActionTrajectoryFixtureResult
    ):
        valid_ids = {r.resource_id for r in validated_input.resources}
        for ev in res_model.transition_events:
            if ev.resource_id not in valid_ids:
                raise ValueError(
                    f"TransitionEventSummary resource_id {ev.resource_id!r} not in input"
                )
        if (
            res_model.status == "ZERO_BASELINE_EXPOSURE"
            and not validated_input.include_intervention_trace_on_zero_exposure
            and (res_model.intervention is not None or len(res_model.transition_events) != 0)
        ):
            raise ValueError(
                "Zero-exposure action result forbids intervention trace and transition_events "
                "when include_intervention_trace_on_zero_exposure is False"
            )
    elif isinstance(validated_input, ReplayCursorFixtureInput) and isinstance(
        res_model, ReplayCursorFixtureResult
    ):
        if res_model.status == "OK" and len(res_model.step_outputs) != len(validated_input.script):
            raise ValueError("OK replay result must have one output per scripted operation")
        if res_model.status == "REPLAY_EXHAUSTED" and (
            res_model.failing_op_index is None
            or res_model.failing_op_index >= len(validated_input.script)
        ):
            raise ValueError("REPLAY_EXHAUSTED failing_op_index out of script bounds")
        for idx, step_out in enumerate(res_model.step_outputs):
            step_in = validated_input.script[idx]
            consumed = step_out.cursor_after - step_out.cursor_before
            if isinstance(step_in, RandBelowStep):
                if type(step_out.value) is not int or not (0 <= step_out.value < step_in.m):
                    raise ValueError(f"randbelow output {step_out.value!r} out of [0, {step_in.m})")
                if consumed < 1:
                    raise ValueError("randbelow step must consume at least 1 word")
                if step_in.m == 1 and consumed != 1:
                    raise ValueError("randbelow(1) must consume exactly 1 word")
            elif isinstance(step_in, BernoulliStep):
                if type(step_out.value) is not bool:
                    raise ValueError(f"bernoulli output must be bool, got {step_out.value!r}")
                if step_in.p_num == 0:
                    if consumed != 0 or step_out.value is not False:
                        raise ValueError(
                            "bernoulli(0, p_den) must consume 0 words and return False"
                        )
                elif step_in.p_num == step_in.p_den:
                    if consumed != 0 or step_out.value is not True:
                        raise ValueError(
                            "bernoulli(p_den, p_den) must consume 0 words and return True"
                        )
                elif consumed < 1:
                    raise ValueError("nondeterministic bernoulli must consume at least 1 word")
            elif isinstance(step_in, ChooseStep):
                if type(step_out.value) is not int or not (
                    0 <= step_out.value < step_in.item_count
                ):
                    raise ValueError(
                        f"choose output {step_out.value!r} out of [0, {step_in.item_count})"
                    )
                if consumed < 1:
                    raise ValueError("choose step must consume at least 1 word")
                if step_in.item_count == 1 and consumed != 1:
                    raise ValueError("singleton choose(1) must consume exactly 1 word")
            elif isinstance(step_in, WeightedStep):
                if type(step_out.value) is not int or not (
                    0 <= step_out.value < len(step_in.weights)
                ):
                    raise ValueError(f"weighted output {step_out.value!r} out of bounds")
                if consumed < 1:
                    raise ValueError("weighted step must consume at least 1 word")
                if sum(step_in.weights) == 1 and consumed != 1:
                    raise ValueError("weighted([1]) must consume exactly 1 word")
            else:
                if (
                    not isinstance(step_out.value, MaskTrialOutput)
                    or len(step_out.value.bits) != step_in.m_orig
                ):
                    raise ValueError(
                        "degraded_mask_trial output must be MaskTrialOutput matching m_orig"
                    )
                if consumed < step_in.m_orig:
                    raise ValueError(
                        f"degraded_mask_trial({step_in.m_orig}) must consume at least "
                        f"{step_in.m_orig} words, got {consumed}"
                    )
    elif isinstance(validated_input, BudgetCounterFixtureInput) and isinstance(
        res_model, BudgetCounterFixtureResult
    ):
        if res_model.charged_f_rows > validated_input.test_w_max:
            raise ValueError("charged_f_rows exceeds test_w_max")
        if res_model.status == "EQUILIBRIUM_CERTIFIED" and (
            res_model.equilibrium_enclosures is None
            or len(res_model.equilibrium_enclosures)
            != len(validated_input.equilibrium_input.resource_ids)
        ):
            raise ValueError("Budget certified enclosure count must equal resource_ids")
        if res_model.last_charged_row is not None:
            if res_model.last_charged_row.resource_id not in set(
                validated_input.equilibrium_input.resource_ids
            ):
                raise ValueError(
                    "last_charged_row.resource_id not in equilibrium_input.resource_ids"
                )
            if res_model.last_charged_row.scc_index >= len(
                validated_input.equilibrium_input.resource_ids
            ):
                raise ValueError("last_charged_row.scc_index out of equilibrium_input bounds")

    return res_model
