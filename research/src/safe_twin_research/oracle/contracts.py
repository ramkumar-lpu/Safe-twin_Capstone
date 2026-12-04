"""Research-local strict contracts for the Phase 3C Ground-Truth Oracle (M1)."""

from __future__ import annotations

import math
import re
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, BeforeValidator, ConfigDict, Field, model_validator

from safe_twin.contracts._common import HEX64_PATTERN, SAFE_IDENTIFIER_PATTERN
from safe_twin.contracts.environment import ResourceCriticality
from safe_twin.contracts.scenarios import EngineScenario

__all__ = [
    "REPLAY_MODEL_VERSION",
    "REPLAY_PROTOCOL_VERSION",
    "SOLVER_POLICY_VERSION",
    "CompletedWorldSummary",
    "DecisionCertificate",
    "DiagnosticPartition",
    "FixtureEdgeRecord",
    "Hex64Str",
    "InitialReplicaSlotRecord",
    "LatentEdgeRecord",
    "LatentResourceRecord",
    "NumericalInterval",
    "OracleCertifiedResult",
    "OracleEvaluationResult",
    "OracleRefusedPolicyResult",
    "OracleUnresolvedDenominatorResult",
    "OracleUnresolvedNumericalResult",
    "OracleUnsupportedFixtureResult",
    "OracleZeroExposureResult",
    "PerResourceDiagnostic",
    "PublicReleaseIdentityBinding",
    "PublicReleaseMetadata",
    "ResearchVersionedContractModel",
    "RestrictedReplayProvenance",
    "RootIdStr",
    "SafeIdStr",
    "ShockTensor",
    "UnlabeledOracleInput",
    "coerce_json_tuple",
]

REPLAY_PROTOCOL_VERSION = "safe-twin-oracle-replay-v0.1"
REPLAY_MODEL_VERSION = "safe-twin-oracle-model-v0.1"
SOLVER_POLICY_VERSION = "safe-twin-oracle-solver-v0.1"
PHASE_3B_GENERATOR_VERSION = "safe-twin-phase-3b-generator-v0.3"

_HEX64_RE = re.compile(HEX64_PATTERN)
_SAFE_ID_RE = re.compile(SAFE_IDENTIFIER_PATTERN)
_ROOT_ID_RE = re.compile(r"^root-[0-9a-f]{16}$")

_ALLOWED_DEGRADATION_FACTORS = frozenset({0.40, 0.50, 0.60, 0.70, 0.80, 1.0})
_ALLOWED_LATENT_SENSITIVITIES = frozenset({0.25, 0.50, 0.75, 1.0})
_ALLOWED_SHOCK_VALUES = frozenset({0.0, 0.15, 0.30, 0.50})
_SOLVER_ARITHMETIC_REASONS = frozenset(
    {
        "UNIT_BOUND_SCC",
        "BUDGET_EXHAUSTED",
        "EMPTY_INTERVAL",
        "ARITHMETIC_OVERFLOW",
        "INVALID_DIVISION_DOMAIN",
    }
)
_CONSEQUENCE_ARITHMETIC_REASONS = frozenset(
    {
        "EMPTY_INTERVAL",
        "ARITHMETIC_OVERFLOW",
        "INVALID_DIVISION_DOMAIN",
    }
)
_CONSEQUENCE_WIDTH_THRESHOLD_REASONS = frozenset(
    {"WIDTH_AND_THRESHOLD_FAILED", "WIDTH_EXCEEDED", "THRESHOLD_STRADDLE"}
)
_CONSEQUENCE_ALLOWED_REASONS = (
    _CONSEQUENCE_ARITHMETIC_REASONS | _CONSEQUENCE_WIDTH_THRESHOLD_REASONS
)


def coerce_json_tuple(value: object) -> object:
    """Decode JSON lists or Python tuples to tuple while rejecting strings/bytes/dicts/sets."""
    if type(value) is list:
        return tuple(value)
    if type(value) is tuple:
        return value
    raise ValueError(f"Expected list or tuple, got {type(value).__name__}")


def _require_exact_float(value: object) -> float:
    if type(value) is not float:
        raise ValueError(f"Expected exact float, got {type(value).__name__}")
    return value


def _check_finite_canonical_float(value: float) -> float:
    if not math.isfinite(value):
        raise ValueError(f"Float value must be finite, got {value!r}")
    return 0.0 if value == 0.0 else value


def _check_hex64(value: str) -> str:
    if not _HEX64_RE.fullmatch(value):
        raise ValueError(f"Expected 64-character lowercase hex digest, got {value!r}")
    return value


def _check_safe_id(value: str) -> str:
    if not _SAFE_ID_RE.fullmatch(value):
        raise ValueError(f"Invalid SAFE_ID identifier: {value!r}")
    return value


def _check_root_id(value: str) -> str:
    if not _ROOT_ID_RE.fullmatch(value):
        raise ValueError(f"Invalid restricted_root_id format: {value!r}")
    return value


def _decode_criticality(value: object) -> ResourceCriticality:
    if isinstance(value, ResourceCriticality):
        return value
    if type(value) is str:
        return ResourceCriticality(value)
    raise ValueError(f"Expected ResourceCriticality or str, got {type(value).__name__}")


FiniteFloat = Annotated[
    float, BeforeValidator(_require_exact_float), AfterValidator(_check_finite_canonical_float)
]
Hex64Str = Annotated[str, AfterValidator(_check_hex64)]
SafeIdStr = Annotated[str, AfterValidator(_check_safe_id)]
RootIdStr = Annotated[str, AfterValidator(_check_root_id)]


class ResearchVersionedContractModel(BaseModel):
    """Strict, frozen, extra-forbidding base for research-only contracts with required version."""

    model_config = ConfigDict(
        strict=True,
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
    )

    schema_version: Literal["1.0.0"]


class NumericalInterval(ResearchVersionedContractModel):
    """[IMPLEMENTED - M1 structural] Directed binary64 enclosure with exactness proof flags."""

    lo: FiniteFloat
    hi: FiniteFloat
    is_exact_zero: bool
    is_exact_one: bool

    @model_validator(mode="after")
    def _validate_interval_invariants(self) -> NumericalInterval:
        if self.lo > self.hi:
            raise ValueError(
                f"Interval endpoints must satisfy lo <= hi, got [{self.lo}, {self.hi}]"
            )
        if self.is_exact_zero and self.is_exact_one:
            raise ValueError("is_exact_zero and is_exact_one are mutually exclusive")
        if self.is_exact_zero and (self.lo != 0.0 or self.hi != 0.0):
            raise ValueError(f"is_exact_zero=True requires [0.0, 0.0], got [{self.lo}, {self.hi}]")
        if self.is_exact_one and (self.lo != 1.0 or self.hi != 1.0):
            raise ValueError(f"is_exact_one=True requires [1.0, 1.0], got [{self.lo}, {self.hi}]")
        return self


class PublicReleaseMetadata(ResearchVersionedContractModel):
    """[IMPLEMENTED] Detached public sidecar metadata for indexed release admission."""

    candidate_index: int = Field(..., ge=0, le=999)
    raw_public_sidecar_sha256: Hex64Str
    raw_public_sidecar_bytes_len: int = Field(..., ge=1, le=65_536)


class PublicReleaseIdentityBinding(ResearchVersionedContractModel):
    """[IMPLEMENTED] Phase 3B release identity and provenance binding."""

    candidate_index: int = Field(..., ge=0, le=999)
    scenario_id: Hex64Str
    environment_id: SafeIdStr
    action_digest: Hex64Str
    public_jsonl_sha256: Hex64Str
    generator_version: Literal["safe-twin-phase-3b-generator-v0.3"]
    effective_config_sha256: Hex64Str
    profile_sha256: Hex64Str
    lock_sha256: Hex64Str


class RestrictedReplayProvenance(ResearchVersionedContractModel):
    """[IMPLEMENTED] Restricted replay protocol, version, root ID, and digest provenance."""

    replay_protocol_version: Literal["safe-twin-oracle-replay-v0.1"]
    oracle_model_version: Literal["safe-twin-oracle-model-v0.1"]
    solver_policy_version: Literal["safe-twin-oracle-solver-v0.1"]
    realization_index: int = Field(..., ge=0, le=999)
    restricted_root_id: RootIdStr
    canonical_latent_sha256: Hex64Str
    exogenous_shocks_digest: Hex64Str


class InitialReplicaSlotRecord(ResearchVersionedContractModel):
    """[IMPLEMENTED] Initial slot state record for a latent resource."""

    slot_index: int = Field(..., ge=0, le=4)
    initial_state: Literal["INACTIVE", "BOOTING", "USABLE", "FAILED"]


class LatentResourceRecord(ResearchVersionedContractModel):
    """[IMPLEMENTED] Restricted latent resource record (delays, slots, degradation)."""

    resource_id: SafeIdStr
    m_orig: int = Field(..., ge=1, le=5)
    initial_slots: Annotated[
        tuple[InitialReplicaSlotRecord, ...], BeforeValidator(coerce_json_tuple)
    ]
    degradation_factor: FiniteFloat
    start_delay_s: int = Field(..., ge=1, le=12)
    provision_delay_s: int = Field(..., ge=2, le=18)
    drain_delay_s: int = Field(..., ge=1, le=10)

    @model_validator(mode="after")
    def _validate_resource_record(self) -> LatentResourceRecord:
        if len(self.initial_slots) != self.m_orig:
            raise ValueError(
                f"initial_slots length ({len(self.initial_slots)}) != m_orig ({self.m_orig})"
            )
        expected_indices = tuple(range(self.m_orig))
        actual_indices = tuple(slot.slot_index for slot in self.initial_slots)
        if actual_indices != expected_indices:
            raise ValueError(
                f"initial_slots indices must be {expected_indices}, got {actual_indices}"
            )
        if self.degradation_factor not in _ALLOWED_DEGRADATION_FACTORS:
            raise ValueError(
                f"degradation_factor {self.degradation_factor} not in "
                f"{sorted(_ALLOWED_DEGRADATION_FACTORS)}"
            )
        return self


class LatentEdgeRecord(ResearchVersionedContractModel):
    """[IMPLEMENTED] Restricted latent dependency sensitivity record for normal releases."""

    source_id: SafeIdStr
    target_id: SafeIdStr
    sensitivity: FiniteFloat

    @model_validator(mode="after")
    def _validate_edge(self) -> LatentEdgeRecord:
        if self.source_id == self.target_id:
            raise ValueError(f"Self-loop edge rejected: {self.source_id}")
        if self.sensitivity not in _ALLOWED_LATENT_SENSITIVITIES:
            raise ValueError(
                f"Latent sensitivity {self.sensitivity} not in "
                f"{sorted(_ALLOWED_LATENT_SENSITIVITIES)}"
            )
        return self


class FixtureEdgeRecord(ResearchVersionedContractModel):
    """[IMPLEMENTED] Sterile fixture edge record admitting finite binary64 sensitivity in [0, 1]."""

    source_id: SafeIdStr
    target_id: SafeIdStr
    sensitivity: FiniteFloat = Field(..., ge=0.0, le=1.0)

    @model_validator(mode="after")
    def _validate_fixture_edge(self) -> FixtureEdgeRecord:
        if self.source_id == self.target_id:
            raise ValueError(f"Self-loop edge rejected in fixture: {self.source_id}")
        return self


class ShockTensor(ResearchVersionedContractModel):
    """[IMPLEMENTED] Exogenous shock tensor (n x 30) with self-excluding digest."""

    resource_ids: Annotated[tuple[SafeIdStr, ...], BeforeValidator(coerce_json_tuple)] = Field(
        ..., min_length=5, max_length=50
    )
    steps: Literal[30]
    values: Annotated[
        tuple[Annotated[tuple[FiniteFloat, ...], BeforeValidator(coerce_json_tuple)], ...],
        BeforeValidator(coerce_json_tuple),
    ]
    exogenous_shocks_digest: Hex64Str

    @model_validator(mode="after")
    def _validate_tensor(self) -> ShockTensor:
        if tuple(sorted(self.resource_ids)) != self.resource_ids or len(
            set(self.resource_ids)
        ) != len(self.resource_ids):
            raise ValueError("ShockTensor.resource_ids must be strictly sorted and unique")
        if len(self.values) != len(self.resource_ids):
            raise ValueError(
                f"ShockTensor row count ({len(self.values)}) must match "
                f"resource_ids ({len(self.resource_ids)})"
            )
        for row_idx, row in enumerate(self.values):
            if len(row) != 30:
                raise ValueError(f"ShockTensor row {row_idx} must have 30 steps, got {len(row)}")
            for val in row:
                if val not in _ALLOWED_SHOCK_VALUES:
                    raise ValueError(
                        f"Shock value {val} at row {row_idx} not in {sorted(_ALLOWED_SHOCK_VALUES)}"
                    )
        return self


class UnlabeledOracleInput(ResearchVersionedContractModel):
    """[IMPLEMENTED - M1 structural] Unlabeled Oracle input (no replay authenticity)."""

    type_tag: Literal["unlabeled_oracle_input_v1"]
    public_meta: PublicReleaseMetadata
    release_binding: PublicReleaseIdentityBinding
    engine_scenario: EngineScenario
    latent_resources: Annotated[
        tuple[LatentResourceRecord, ...], BeforeValidator(coerce_json_tuple)
    ] = Field(..., min_length=5, max_length=50)
    latent_edges: Annotated[tuple[LatentEdgeRecord, ...], BeforeValidator(coerce_json_tuple)] = (
        Field(..., max_length=98)
    )
    shock_tensor: ShockTensor
    replay_provenance: RestrictedReplayProvenance

    @model_validator(mode="after")
    def _validate_structural_alignment(self) -> UnlabeledOracleInput:
        # Revalidate nested public EngineScenario strictly
        EngineScenario.model_validate(
            self.engine_scenario.model_dump(
                mode="python",
                by_alias=False,
                exclude_unset=False,
                exclude_defaults=False,
                exclude_none=False,
            )
        )
        res_ids = tuple(r.resource_id for r in self.latent_resources)
        if tuple(sorted(res_ids)) != res_ids or len(set(res_ids)) != len(res_ids):
            raise ValueError("latent_resources must be strictly sorted by unique resource_id")

        pub_res = {r.resource_id: r for r in self.engine_scenario.observable_environment.resources}
        if set(res_ids) != set(pub_res.keys()):
            raise ValueError("latent_resources IDs must match observable_environment.resources")
        for lat_r in self.latent_resources:
            expected_m = pub_res[lat_r.resource_id].redundancy_count + 1
            if lat_r.m_orig != expected_m:
                raise ValueError(
                    f"Resource {lat_r.resource_id} m_orig={lat_r.m_orig} != "
                    f"redundancy_count+1 ({expected_m})"
                )

        edge_pairs = tuple((e.source_id, e.target_id) for e in self.latent_edges)
        if tuple(sorted(edge_pairs)) != edge_pairs or len(set(edge_pairs)) != len(edge_pairs):
            raise ValueError(
                "latent_edges must be strictly sorted and unique by (source_id, target_id)"
            )
        pub_pairs = {
            (d.source_id, d.target_id)
            for d in self.engine_scenario.observable_environment.dependencies
        }
        if set(edge_pairs) != pub_pairs:
            raise ValueError("latent_edges must match observable_environment.dependencies")

        if self.shock_tensor.resource_ids != res_ids:
            raise ValueError("shock_tensor.resource_ids must match sorted latent_resources IDs")
        if (
            self.shock_tensor.exogenous_shocks_digest
            != self.replay_provenance.exogenous_shocks_digest
        ):
            raise ValueError(
                "shock_tensor.exogenous_shocks_digest must equal "
                "replay_provenance.exogenous_shocks_digest"
            )
        return self


class CompletedWorldSummary(ResearchVersionedContractModel):
    """[IMPLEMENTED - M1 structural] Completed baseline or intervention world totals."""

    world: Literal["baseline", "intervention"]
    total_offered_work: NumericalInterval
    total_completed_work: NumericalInterval
    weighted_exposure: NumericalInterval
    total_shortfall: NumericalInterval

    @model_validator(mode="after")
    def _validate_nonnegative_totals(self) -> CompletedWorldSummary:
        for name, interval in (
            ("total_offered_work", self.total_offered_work),
            ("total_completed_work", self.total_completed_work),
            ("weighted_exposure", self.weighted_exposure),
            ("total_shortfall", self.total_shortfall),
        ):
            if interval.lo < 0.0:
                raise ValueError(f"{name}.lo must be >= 0.0, got {interval.lo}")
        return self


class DiagnosticPartition(ResearchVersionedContractModel):
    """[IMPLEMENTED - M1 structural] Target vs. non-target gross/net diagnostic partition."""

    weighted_target_loss: NumericalInterval
    weighted_non_target_loss: NumericalInterval
    unweighted_target_loss: NumericalInterval
    unweighted_non_target_loss: NumericalInterval
    signed_net_loss: NumericalInterval
    unweighted_signed_net_loss: NumericalInterval

    @model_validator(mode="after")
    def _validate_nonnegative_gross(self) -> DiagnosticPartition:
        for name, interval in (
            ("weighted_target_loss", self.weighted_target_loss),
            ("weighted_non_target_loss", self.weighted_non_target_loss),
            ("unweighted_target_loss", self.unweighted_target_loss),
            ("unweighted_non_target_loss", self.unweighted_non_target_loss),
        ):
            if interval.lo < 0.0:
                raise ValueError(f"{name}.lo must be >= 0.0, got {interval.lo}")
        return self


class PerResourceDiagnostic(ResearchVersionedContractModel):
    """[IMPLEMENTED - M1 structural] Per-resource gross loss and affected classification."""

    resource_id: SafeIdStr
    criticality: Annotated[ResourceCriticality, BeforeValidator(_decode_criticality)]
    gross_loss: NumericalInterval
    baseline_completed_work: NumericalInterval
    affected_class: Literal["definitely_affected", "possibly_affected", "confirmed_unaffected"]

    @model_validator(mode="after")
    def _validate_nonnegative(self) -> PerResourceDiagnostic:
        if self.gross_loss.lo < 0.0:
            raise ValueError(f"gross_loss.lo must be >= 0.0, got {self.gross_loss.lo}")
        if self.baseline_completed_work.lo < 0.0:
            raise ValueError(
                f"baseline_completed_work.lo must be >= 0.0, got {self.baseline_completed_work.lo}"
            )
        return self


class DecisionCertificate(ResearchVersionedContractModel):
    """[PARTIAL - M1 structural; exact Fraction cross-validation deferred to M5]."""

    n_lo: FiniteFloat = Field(..., ge=0.0)
    n_hi: FiniteFloat
    e_lo: FiniteFloat = Field(..., gt=0.0)
    e_hi: FiniteFloat
    threshold_rational: Literal["1/20"]
    width_rational: Literal["1/10000"]
    weights: Literal["1,2,4,8"]
    display_consequence: NumericalInterval
    certified_label: bool | None

    @model_validator(mode="after")
    def _validate_endpoints(self) -> DecisionCertificate:
        if self.n_hi < self.n_lo:
            raise ValueError(f"n_hi ({self.n_hi}) must be >= n_lo ({self.n_lo})")
        if self.e_hi < self.e_lo:
            raise ValueError(f"e_hi ({self.e_hi}) must be >= e_lo ({self.e_lo})")
        if self.display_consequence.lo < 0.0 or self.display_consequence.hi > 1.0:
            raise ValueError("display_consequence must lie within [0.0, 1.0]")
        return self


class OracleUnsupportedFixtureResult(ResearchVersionedContractModel):
    """[IMPLEMENTED] Sterile unsupported fixture output bound by input_variant and digest."""

    type_tag: Literal["oracle_unsupported_fixture_v1"]
    status: Literal["UNSUPPORTED_INPUT"]
    fixture_only: Literal[True]
    input_variant: Literal[
        "primitive_arithmetic",
        "direct_equilibrium",
        "direct_certificate",
        "action_trajectory",
        "replay_cursor",
        "budget_counter",
    ]
    input_record_id: Hex64Str
    reason_code: Literal["UNKNOWN_STATE", "UNSUPPORTED_CONFIG_KEY", "UNSUPPORTED_CONFIG_VALUE"]
    harm_label: None
    baseline: None
    intervention: None
    diagnostics: None
    certificate: None
    fixture_record_id: Hex64Str


class OracleRefusedPolicyResult(ResearchVersionedContractModel):
    """[IMPLEMENTED] Stage 3 public-only DELETE_CASCADE_REFUSED result."""

    type_tag: Literal["oracle_refused_policy_v1"]
    status: Literal["REFUSED_POLICY"]
    release_binding: PublicReleaseIdentityBinding
    reason_code: Literal["DELETE_CASCADE_REFUSED"]
    replay_provenance: None
    baseline: None
    intervention: None
    diagnostics: None
    certificate: None
    harm_label: None
    charged_f_rows: Literal[0]
    canonical_result_sha256: None


class OracleZeroExposureResult(ResearchVersionedContractModel):
    """[PARTIAL - M1 structural; digest/numerical validation deferred to M5]."""

    type_tag: Literal["oracle_zero_exposure_v1"]
    status: Literal["ZERO_BASELINE_EXPOSURE"]
    release_binding: PublicReleaseIdentityBinding
    replay_provenance: RestrictedReplayProvenance
    reason_code: Literal["ZERO_EXPOSURE"]
    baseline: CompletedWorldSummary
    intervention: None
    diagnostics: None
    certificate: None
    harm_label: None
    charged_f_rows: int = Field(..., ge=0, le=50_000)
    canonical_result_sha256: Hex64Str

    @model_validator(mode="after")
    def _validate_zero_exposure(self) -> OracleZeroExposureResult:
        if self.baseline.world != "baseline":
            raise ValueError("baseline.world must be 'baseline'")
        if self.baseline.weighted_exposure.hi != 0.0:
            raise ValueError("ZERO_BASELINE_EXPOSURE requires baseline.weighted_exposure.hi == 0.0")
        return self


class OracleUnresolvedDenominatorResult(ResearchVersionedContractModel):
    """[PARTIAL - M1 structural; digest/numerical validation deferred to M5]."""

    type_tag: Literal["oracle_unresolved_denominator_v1"]
    status: Literal["UNRESOLVED_DENOMINATOR"]
    release_binding: PublicReleaseIdentityBinding
    replay_provenance: RestrictedReplayProvenance
    reason_code: Literal["UNCERTAIN_DENOMINATOR"]
    baseline: CompletedWorldSummary
    intervention: None
    diagnostics: None
    certificate: None
    harm_label: None
    charged_f_rows: int = Field(..., ge=0, le=50_000)
    canonical_result_sha256: Hex64Str

    @model_validator(mode="after")
    def _validate_unresolved_denominator(self) -> OracleUnresolvedDenominatorResult:
        if self.baseline.world != "baseline":
            raise ValueError("baseline.world must be 'baseline'")
        exp = self.baseline.weighted_exposure
        if not (exp.lo == 0.0 and exp.hi > 0.0):
            raise ValueError(
                f"UNRESOLVED_DENOMINATOR requires E_lo == 0.0 < E_hi, got [{exp.lo}, {exp.hi}]"
            )
        return self


class OracleUnresolvedNumericalResult(ResearchVersionedContractModel):
    """[PARTIAL - M1 structural; full numerical/digest cross-validation deferred to M5]."""

    type_tag: Literal["oracle_unresolved_numerical_v1"]
    status: Literal["UNRESOLVED_NUMERICAL"]
    failure_stage: Literal["baseline", "intervention", "consequence"]
    reason_code: Literal[
        "UNIT_BOUND_SCC",
        "BUDGET_EXHAUSTED",
        "EMPTY_INTERVAL",
        "ARITHMETIC_OVERFLOW",
        "INVALID_DIVISION_DOMAIN",
        "WIDTH_AND_THRESHOLD_FAILED",
        "WIDTH_EXCEEDED",
        "THRESHOLD_STRADDLE",
    ]
    release_binding: PublicReleaseIdentityBinding
    replay_provenance: RestrictedReplayProvenance
    baseline: CompletedWorldSummary | None
    intervention: CompletedWorldSummary | None
    partial_diagnostics: DiagnosticPartition | None
    certificate_endpoints: Annotated[
        tuple[FiniteFloat, FiniteFloat, FiniteFloat, FiniteFloat] | None,
        BeforeValidator(lambda v: None if v is None else coerce_json_tuple(v)),
    ]
    harm_label: None
    charged_f_rows: int = Field(..., ge=0, le=50_000)
    canonical_result_sha256: Hex64Str

    @model_validator(mode="after")
    def _validate_stage_and_evidence(self) -> OracleUnresolvedNumericalResult:
        if self.failure_stage == "baseline":
            if self.baseline is not None or self.intervention is not None:
                raise ValueError("Baseline failure must have baseline=None and intervention=None")
            if self.reason_code not in _SOLVER_ARITHMETIC_REASONS:
                raise ValueError(f"Baseline failure rejects consequence reason {self.reason_code}")
        elif self.failure_stage == "intervention":
            if self.baseline is None or self.baseline.world != "baseline":
                raise ValueError("Intervention failure requires completed baseline world")
            if self.intervention is not None:
                raise ValueError("Intervention failure must have intervention=None")
            if self.reason_code not in _SOLVER_ARITHMETIC_REASONS:
                raise ValueError(
                    f"Intervention failure rejects consequence reason {self.reason_code}"
                )
        else:
            if self.baseline is None or self.baseline.world != "baseline":
                raise ValueError("Consequence failure requires completed baseline world")
            if self.intervention is None or self.intervention.world != "intervention":
                raise ValueError("Consequence failure requires completed intervention world")
            if self.reason_code not in _CONSEQUENCE_ALLOWED_REASONS:
                raise ValueError(
                    f"Consequence failure rejects solver/budget reason {self.reason_code}"
                )

        if (
            self.failure_stage == "consequence"
            and self.reason_code in _CONSEQUENCE_WIDTH_THRESHOLD_REASONS
        ):
            if self.partial_diagnostics is None or self.certificate_endpoints is None:
                raise ValueError(
                    f"{self.reason_code} at consequence stage requires non-null "
                    "partial_diagnostics and certificate_endpoints"
                )
            n_lo, n_hi, e_lo, e_hi = self.certificate_endpoints
            if n_lo < 0.0 or n_hi < n_lo or e_lo <= 0.0 or e_hi < e_lo:
                raise ValueError(
                    f"Invalid certificate_endpoints ordering/domain: {self.certificate_endpoints}"
                )
        else:
            if self.partial_diagnostics is not None or self.certificate_endpoints is not None:
                raise ValueError(
                    "partial_diagnostics and certificate_endpoints must both be null "
                    "outside consequence width/threshold failures"
                )
        return self


class OracleCertifiedResult(ResearchVersionedContractModel):
    """[PARTIAL - M1 structural; numerical Fraction & digest cross-validation deferred to M5]."""

    type_tag: Literal["oracle_certified_result_v1"]
    status: Literal["CERTIFIED_HARMFUL", "CERTIFIED_NON_HARMFUL"]
    harm_label: bool
    release_binding: PublicReleaseIdentityBinding
    replay_provenance: RestrictedReplayProvenance
    baseline: CompletedWorldSummary
    intervention: CompletedWorldSummary
    diagnostics: DiagnosticPartition
    per_resource_diagnostics: Annotated[
        tuple[PerResourceDiagnostic, ...], BeforeValidator(coerce_json_tuple)
    ]
    critical_service_diagnostics: Annotated[
        tuple[PerResourceDiagnostic, ...], BeforeValidator(coerce_json_tuple)
    ]
    definitely_affected_ids: Annotated[tuple[SafeIdStr, ...], BeforeValidator(coerce_json_tuple)]
    possibly_affected_ids: Annotated[tuple[SafeIdStr, ...], BeforeValidator(coerce_json_tuple)]
    confirmed_unaffected_ids: Annotated[tuple[SafeIdStr, ...], BeforeValidator(coerce_json_tuple)]
    certificate: DecisionCertificate
    charged_f_rows: int = Field(..., ge=0, le=50_000)
    canonical_result_sha256: Hex64Str

    @model_validator(mode="after")
    def _validate_certified_structure(self) -> OracleCertifiedResult:
        if self.baseline.world != "baseline":
            raise ValueError("baseline.world must be 'baseline'")
        if self.intervention.world != "intervention":
            raise ValueError("intervention.world must be 'intervention'")
        expected_label = self.status == "CERTIFIED_HARMFUL"
        if self.harm_label is not expected_label:
            raise ValueError(f"harm_label={self.harm_label} conflicts with status={self.status}")
        if self.certificate.certified_label is not expected_label:
            raise ValueError(
                f"certificate.certified_label={self.certificate.certified_label} "
                f"conflicts with status={self.status}"
            )
        diag_ids = tuple(d.resource_id for d in self.per_resource_diagnostics)
        if tuple(sorted(diag_ids)) != diag_ids or len(set(diag_ids)) != len(diag_ids):
            raise ValueError("per_resource_diagnostics must be sorted and unique by resource_id")
        expected_critical = tuple(
            d
            for d in self.per_resource_diagnostics
            if d.criticality == ResourceCriticality.CRITICAL
        )
        if self.critical_service_diagnostics != expected_critical:
            raise ValueError("critical_service_diagnostics must equal the exact critical subset")
        for name, group in (
            ("definitely_affected_ids", self.definitely_affected_ids),
            ("possibly_affected_ids", self.possibly_affected_ids),
            ("confirmed_unaffected_ids", self.confirmed_unaffected_ids),
        ):
            if tuple(sorted(group)) != group or len(set(group)) != len(group):
                raise ValueError(f"{name} must be sorted and unique")
        union_ids = (
            set(self.definitely_affected_ids)
            | set(self.possibly_affected_ids)
            | set(self.confirmed_unaffected_ids)
        )
        total_len = (
            len(self.definitely_affected_ids)
            + len(self.possibly_affected_ids)
            + len(self.confirmed_unaffected_ids)
        )
        if total_len != len(diag_ids) or union_ids != set(diag_ids):
            raise ValueError(
                "Affected ID lists must form a disjoint partition of per_resource_diagnostics"
            )
        def_set = set(self.definitely_affected_ids)
        pos_set = set(self.possibly_affected_ids)
        unaff_set = set(self.confirmed_unaffected_ids)
        for d in self.per_resource_diagnostics:
            if d.affected_class == "definitely_affected" and d.resource_id not in def_set:
                raise ValueError(
                    f"{d.resource_id} has affected_class='definitely_affected' "
                    "but is not in definitely_affected_ids"
                )
            if d.affected_class == "possibly_affected" and d.resource_id not in pos_set:
                raise ValueError(
                    f"{d.resource_id} has affected_class='possibly_affected' "
                    "but is not in possibly_affected_ids"
                )
            if d.affected_class == "confirmed_unaffected" and d.resource_id not in unaff_set:
                raise ValueError(
                    f"{d.resource_id} has affected_class='confirmed_unaffected' "
                    "but is not in confirmed_unaffected_ids"
                )
        return self


OracleEvaluationResult = Annotated[
    OracleRefusedPolicyResult
    | OracleZeroExposureResult
    | OracleUnresolvedDenominatorResult
    | OracleUnresolvedNumericalResult
    | OracleCertifiedResult,
    Field(discriminator="status"),
]
