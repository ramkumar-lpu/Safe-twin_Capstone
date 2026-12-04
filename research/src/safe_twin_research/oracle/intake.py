"""Bounded external intake and caller-bound public admission for Phase 3C Oracle (M1)."""

from __future__ import annotations

import hashlib
import secrets
import threading
from collections import OrderedDict
from dataclasses import dataclass

from pydantic import BaseModel, ValidationError

from safe_twin.contracts.actions import (
    DeleteServiceParams,
    InfraActionType,
    UpdateConfigurationParams,
)
from safe_twin.contracts.environment import ResourceCriticality, ResourceState
from safe_twin.contracts.scenarios import EngineScenario, PublicSimulationInputKey
from safe_twin_research.oracle.contracts import (
    PublicReleaseIdentityBinding,
    PublicReleaseMetadata,
    UnlabeledOracleInput,
)
from safe_twin_research.oracle.errors import OracleIngressError, OracleReplayError
from safe_twin_research.oracle.serialization import canonical_research_json_bytes
from safe_twin_research.scenarios.config import (
    TrustedReleaseContext,
    verify_checked_release_context,
)
from safe_twin_research.scenarios.errors import IntakeValidationError, ScenarioGenerationError
from safe_twin_research.scenarios.intake import (
    MAX_AGGREGATE_STRING_BYTES,
    MAX_RECORD_BYTES,
    MAX_RECORD_DEPTH,
    MAX_RECORD_VISITS,
    MAX_STRING_BYTES,
    parse_bounded_json_record,
)
from safe_twin_research.scenarios.serialization import (
    serialize_scenario_record,
    validate_v03_profile_conformance,
    verify_external_scenario_record,
)

__all__ = [
    "APPROVED_PUBLIC_DATASET_SHA256",
    "MAX_PUBLIC_SIDECAR_BYTES",
    "AdmittedReleaseIntake",
    "RetainedAdmissionIdentity",
    "admit_release_candidate_intake",
    "check_public_delete_cascade_refusal",
    "construct_unlabeled_oracle_input",
    "resolve_trusted_admission_identity",
]

MAX_PUBLIC_SIDECAR_BYTES: int = 65_536
APPROVED_PUBLIC_DATASET_SHA256: str = (
    "3ac1cd9ffc6459566d5a73cf9aadcfa1f243c24037e448147bc4eb8a6d5875dc"
)
_ALLOWED_STATES = frozenset({ResourceState.RUNNING, ResourceState.DEGRADED, ResourceState.STOPPED})
_ALLOWED_CAPACITY_FACTORS = frozenset({0.5, 0.75, 1.0, 1.25})
_REQUIRED_ENVELOPE_KEYS = frozenset(
    {
        "schema_version",
        "type_tag",
        "public_meta",
        "release_binding",
        "engine_scenario",
        "latent_resources",
        "latent_edges",
        "shock_tensor",
        "replay_provenance",
    }
)


@dataclass(frozen=True, slots=True)
class AdmittedReleaseIntake:
    """[IMPLEMENTED - M1 Stage 1/2] Authenticated public admission with deferred auxiliary bytes.

    Auxiliary latent sections remain unparsed semantically until Stage 4 so Stage 3 public
    refusal is never blocked by invalid auxiliary latent fields.
    """

    public_meta: PublicReleaseMetadata
    release_binding: PublicReleaseIdentityBinding
    verified_scenario: EngineScenario
    expected_index: int
    expected_realization_index: int
    joint_visits: int
    joint_string_bytes: int
    auxiliary_payload_bytes: bytes
    auxiliary_sha256: str
    latent_replay_verified: bool = False
    admission_token: str = ""


@dataclass(frozen=True, slots=True)
class RetainedAdmissionIdentity:
    """[IMPLEMENTED - M3-R2] Immutable retained Stage 1 identity snapshot."""

    candidate_index: int
    scenario_id: str
    expected_realization_index: int


@dataclass(frozen=True, slots=True)
class _TrustedAdmissionRecord:
    """Independently retained Stage 1 admission state for Stage 4 binding verification."""

    public_meta_bytes: bytes
    release_binding_bytes: bytes
    scenario_bytes: bytes
    scenario_id: str
    expected_index: int
    expected_realization_index: int
    joint_visits: int
    joint_string_bytes: int
    auxiliary_sha256: str


_MAX_RETAINED_ADMISSIONS: int = 4096
_TRUSTED_ADMISSIONS: OrderedDict[str, _TrustedAdmissionRecord] = OrderedDict()
_TRUSTED_ADMISSIONS_LOCK: threading.Lock = threading.Lock()


@dataclass(slots=True)
class _SharedPrimitiveBudget:
    visits: int = 0
    string_bytes: int = 0
    max_depth: int = 0

    def record_visit(self, depth: int) -> None:
        if depth > MAX_RECORD_DEPTH:
            raise OracleIngressError(
                "INVALID_BYTES",
                f"Joint primitive nesting depth exceeds limit ({MAX_RECORD_DEPTH})",
                stage=1,
            )
        if depth > self.max_depth:
            self.max_depth = depth
        self.visits += 1
        if self.visits > MAX_RECORD_VISITS:
            raise OracleIngressError(
                "INVALID_BYTES",
                f"Joint primitive visit count exceeds limit ({MAX_RECORD_VISITS})",
                stage=1,
            )

    def record_string(self, text: str) -> None:
        encoded = len(text.encode("utf-8"))
        if encoded > MAX_STRING_BYTES:
            raise OracleIngressError(
                "INVALID_BYTES",
                f"String UTF-8 length ({encoded}) exceeds limit ({MAX_STRING_BYTES})",
                stage=1,
            )
        self.string_bytes += encoded
        if self.string_bytes > MAX_AGGREGATE_STRING_BYTES:
            raise OracleIngressError(
                "INVALID_BYTES",
                f"Joint aggregate string bytes exceed limit ({MAX_AGGREGATE_STRING_BYTES})",
                stage=1,
            )


def _walk_shared_budget(node: object, *, depth: int, budget: _SharedPrimitiveBudget) -> None:
    if isinstance(node, BaseModel):
        raise OracleIngressError(
            "UNCHECKED_MODEL",
            "Unchecked Pydantic BaseModel instances are rejected at intake",
            stage=1,
        )
    budget.record_visit(depth)
    if type(node) is str:
        budget.record_string(node)
        return
    if type(node) is dict:
        for k, v in node.items():
            if type(k) is not str:
                raise OracleIngressError(
                    "INVALID_BYTES",
                    f"Object key must be str, got {type(k).__name__}",
                    stage=1,
                )
            budget.record_visit(depth + 1)
            budget.record_string(k)
            _walk_shared_budget(v, depth=depth + 1, budget=budget)
        return
    if type(node) is list:
        for item in node:
            _walk_shared_budget(item, depth=depth + 1, budget=budget)


def _check_caller_index(value: object, name: str) -> int:
    if type(value) is not int or not (0 <= value <= 999):
        raise OracleIngressError(
            "INDEX_MISMATCH",
            f"{name} must be an exact non-bool int in [0, 999], got {value!r}",
            stage=1,
        )
    return value


def _check_admitted_profile(scenario: EngineScenario) -> None:
    try:
        validate_v03_profile_conformance(scenario)
    except (IntakeValidationError, ScenarioGenerationError, ValueError) as exc:
        raise OracleIngressError("OUT_OF_PROFILE", str(exc), stage=2) from exc

    env = scenario.observable_environment
    n = len(env.resources)
    if not (5 <= n <= 50):
        raise OracleIngressError("OUT_OF_PROFILE", f"Resource count {n} outside [5, 50]", stage=2)
    if len(env.dependencies) > min(98, 2 * n - 2):
        raise OracleIngressError(
            "OUT_OF_PROFILE", "Dependency count exceeds min(98, 2n-2)", stage=2
        )
    for res in env.resources:
        if res.resource_type != "service":
            raise OracleIngressError(
                "OUT_OF_PROFILE", f"Unsupported resource_type {res.resource_type!r}", stage=2
            )
        if res.state not in _ALLOWED_STATES:
            raise OracleIngressError(
                "OUT_OF_PROFILE", f"Unsupported resource state {res.state!r}", stage=2
            )
        if not (0 <= res.redundancy_count <= 4):
            raise OracleIngressError(
                "OUT_OF_PROFILE", f"redundancy_count {res.redundancy_count} outside [0, 4]", stage=2
            )

    sim_inputs = {item.key: item.value for item in scenario.public_simulation_inputs}
    if sim_inputs.get(PublicSimulationInputKey.SIMULATION_HORIZON_STEPS) != 30:
        raise OracleIngressError("OUT_OF_PROFILE", "simulation_horizon_steps must be 30", stage=2)
    if sim_inputs.get(PublicSimulationInputKey.ENABLE_CASCADING_CHECK) is not True:
        raise OracleIngressError("OUT_OF_PROFILE", "enable_cascading_check must be True", stage=2)
    if sim_inputs.get(PublicSimulationInputKey.TRAFFIC_PROFILE) != "nominal":
        raise OracleIngressError("OUT_OF_PROFILE", "traffic_profile must be 'nominal'", stage=2)

    action = scenario.proposed_action
    if action.action_type == InfraActionType.UPDATE_CONFIGURATION and isinstance(
        action.parameters, UpdateConfigurationParams
    ):
        val = action.parameters.config_value
        if action.parameters.config_key != "capacity_factor":
            raise OracleIngressError("OUT_OF_PROFILE", "Unsupported UPDATE config_key", stage=2)
        if type(val) is not float or val not in _ALLOWED_CAPACITY_FACTORS:
            raise OracleIngressError(
                "OUT_OF_PROFILE",
                f"capacity_factor must be exact float in {sorted(_ALLOWED_CAPACITY_FACTORS)}",
                stage=2,
            )


def check_public_delete_cascade_refusal(scenario: EngineScenario) -> bool:
    """[IMPLEMENTED] Stage 3 public-only DELETE_CASCADE_REFUSED predicate (Spec v0.8 §6)."""
    action = scenario.proposed_action
    if action.action_type != InfraActionType.DELETE_SERVICE:
        return False
    params = action.parameters
    if not isinstance(params, DeleteServiceParams) or params.confirm_cascade:
        return False
    target_id = action.target_resource_id
    env = scenario.observable_environment
    target_res = next((r for r in env.resources if r.resource_id == target_id), None)
    if target_res is not None and target_res.criticality in {
        ResourceCriticality.HIGH,
        ResourceCriticality.CRITICAL,
    }:
        return True
    return any(dep.target_id == target_id for dep in env.dependencies)


def admit_release_candidate_intake(
    *,
    raw_public_sidecar: bytes,
    research_json_bytes: bytes,
    trusted_release_ctx: TrustedReleaseContext,
    expected_index: int,
    expected_realization_index: int,
) -> AdmittedReleaseIntake:
    """[IMPLEMENTED - M1] Bounded Stage 1/2 external intake & caller-bound public admission.

    Deferring latent semantic construction preserves Stage 3 public refusal precedence and
    never opens any restricted-context provider.
    """
    if isinstance(raw_public_sidecar, BaseModel) or isinstance(research_json_bytes, BaseModel):
        raise OracleIngressError(
            "UNCHECKED_MODEL",
            "Unchecked Pydantic BaseModel instances are rejected at external intake",
            stage=1,
        )
    if type(raw_public_sidecar) is not bytes or type(research_json_bytes) is not bytes:
        raise OracleIngressError(
            "INVALID_BYTES",
            "raw_public_sidecar and research_json_bytes must be exact bytes",
            stage=1,
        )
    if not (1 <= len(raw_public_sidecar) <= MAX_PUBLIC_SIDECAR_BYTES):
        raise OracleIngressError(
            "INVALID_BYTES",
            f"raw_public_sidecar length ({len(raw_public_sidecar)}) outside "
            f"[1, {MAX_PUBLIC_SIDECAR_BYTES}]",
            stage=1,
        )
    if len(raw_public_sidecar) + len(research_json_bytes) > MAX_RECORD_BYTES:
        raise OracleIngressError(
            "INVALID_BYTES",
            f"Combined external byte length exceeds {MAX_RECORD_BYTES} bytes",
            stage=1,
        )

    idx = _check_caller_index(expected_index, "expected_index")
    real_idx = _check_caller_index(expected_realization_index, "expected_realization_index")

    try:
        public_primitive = parse_bounded_json_record(raw_public_sidecar)
        research_primitive = parse_bounded_json_record(research_json_bytes)
    except IntakeValidationError as exc:
        raise OracleIngressError("INVALID_BYTES", str(exc), stage=1) from exc

    budget = _SharedPrimitiveBudget()
    _walk_shared_budget(public_primitive, depth=0, budget=budget)
    _walk_shared_budget(research_primitive, depth=0, budget=budget)

    if set(research_primitive.keys()) != _REQUIRED_ENVELOPE_KEYS:
        raise OracleIngressError(
            "INVALID_ENVELOPE",
            "Research envelope keys do not match required UnlabeledOracleInput fields",
            stage=1,
        )
    if research_primitive.get("schema_version") != "1.0.0":
        raise OracleIngressError("INVALID_ENVELOPE", "Invalid schema_version", stage=1)
    if research_primitive.get("type_tag") != "unlabeled_oracle_input_v1":
        raise OracleIngressError("INVALID_ENVELOPE", "Invalid type_tag", stage=1)

    try:
        public_meta = PublicReleaseMetadata.model_validate(research_primitive["public_meta"])
        release_binding = PublicReleaseIdentityBinding.model_validate(
            research_primitive["release_binding"]
        )
        raw_engine = research_primitive["engine_scenario"]
        if not isinstance(raw_engine, dict) or type(raw_engine) is not dict:
            raise OracleIngressError(
                "INVALID_ENVELOPE", "engine_scenario must be a JSON object", stage=1
            )
        decoded_engine = verify_external_scenario_record(raw_engine)
    except OracleIngressError:
        raise
    except (ValidationError, IntakeValidationError, ScenarioGenerationError, ValueError) as exc:
        raise OracleIngressError(
            "INVALID_ENVELOPE",
            f"Public envelope validation failed: {exc}",
            stage=1,
        ) from exc

    if public_meta.candidate_index != idx:
        raise OracleIngressError(
            "INDEX_MISMATCH",
            f"public_meta.candidate_index ({public_meta.candidate_index}) != {idx}",
            stage=1,
        )
    if release_binding.candidate_index != idx:
        raise OracleIngressError(
            "INDEX_MISMATCH",
            f"release_binding.candidate_index ({release_binding.candidate_index}) != {idx}",
            stage=1,
        )
    if public_meta.raw_public_sidecar_bytes_len != len(raw_public_sidecar):
        raise OracleIngressError(
            "SIDECAR_MISMATCH",
            "public_meta.raw_public_sidecar_bytes_len does not match sidecar byte length",
            stage=1,
        )
    actual_sidecar_sha256 = hashlib.sha256(raw_public_sidecar).hexdigest()
    if public_meta.raw_public_sidecar_sha256 != actual_sidecar_sha256:
        raise OracleIngressError(
            "SIDECAR_MISMATCH",
            "public_meta.raw_public_sidecar_sha256 does not match sidecar digest",
            stage=1,
        )

    try:
        snapshot = verify_checked_release_context(trusted_release_ctx)
        verified_scenario = verify_external_scenario_record(
            raw_public_sidecar,
            release_context=trusted_release_ctx,
            expected_index=idx,
        )
    except (IntakeValidationError, ScenarioGenerationError, ValueError) as exc:
        raise OracleIngressError("SIDECAR_MISMATCH", str(exc), stage=1) from exc

    canonical_public_bytes = serialize_scenario_record(verified_scenario)
    if raw_public_sidecar != canonical_public_bytes:
        raise OracleIngressError(
            "SIDECAR_MISMATCH",
            "raw_public_sidecar is not byte-identical to canonical JSONL record + single LF",
            stage=1,
        )

    if decoded_engine != verified_scenario:
        raise OracleIngressError(
            "SIDECAR_MISMATCH",
            "oracle_input.engine_scenario differs from verified public sidecar record",
            stage=1,
        )

    if (
        release_binding.scenario_id != verified_scenario.scenario_id
        or release_binding.environment_id != verified_scenario.observable_environment.environment_id
        or release_binding.action_digest != verified_scenario.proposed_action.action_digest
        or release_binding.public_jsonl_sha256 != APPROVED_PUBLIC_DATASET_SHA256
        or release_binding.generator_version != snapshot.generator_version
        or release_binding.effective_config_sha256 != snapshot.effective_config_sha256
        or release_binding.profile_sha256 != snapshot.profile_sha256
        or release_binding.lock_sha256 != snapshot.lock_sha256
    ):
        raise OracleIngressError(
            "SIDECAR_MISMATCH",
            "release_binding identities/digests do not match verified record and release context",
            stage=1,
        )

    _check_admitted_profile(verified_scenario)

    aux_bytes = canonical_research_json_bytes(
        {
            "latent_resources": research_primitive["latent_resources"],
            "latent_edges": research_primitive["latent_edges"],
            "shock_tensor": research_primitive["shock_tensor"],
            "replay_provenance": research_primitive["replay_provenance"],
        }
    )
    aux_sha256 = hashlib.sha256(aux_bytes).hexdigest()
    admission_token = secrets.token_hex(32)
    trusted_record = _TrustedAdmissionRecord(
        public_meta_bytes=canonical_research_json_bytes(public_meta.model_dump(mode="json")),
        release_binding_bytes=canonical_research_json_bytes(
            release_binding.model_dump(mode="json")
        ),
        scenario_bytes=canonical_public_bytes,
        scenario_id=verified_scenario.scenario_id,
        expected_index=idx,
        expected_realization_index=real_idx,
        joint_visits=budget.visits,
        joint_string_bytes=budget.string_bytes,
        auxiliary_sha256=aux_sha256,
    )
    with _TRUSTED_ADMISSIONS_LOCK:
        while len(_TRUSTED_ADMISSIONS) >= _MAX_RETAINED_ADMISSIONS:
            _TRUSTED_ADMISSIONS.popitem(last=False)
        _TRUSTED_ADMISSIONS[admission_token] = trusted_record

    return AdmittedReleaseIntake(
        public_meta=public_meta,
        release_binding=release_binding,
        verified_scenario=verified_scenario,
        expected_index=idx,
        expected_realization_index=real_idx,
        joint_visits=budget.visits,
        joint_string_bytes=budget.string_bytes,
        auxiliary_payload_bytes=aux_bytes,
        auxiliary_sha256=aux_sha256,
        latent_replay_verified=False,
        admission_token=admission_token,
    )


def resolve_trusted_admission_identity(
    admitted: AdmittedReleaseIntake,
) -> RetainedAdmissionIdentity:
    """[IMPLEMENTED - M3-R2] Resolve authenticated Stage 1 identity without latent construction.

    Looks up the immutable retained identity using only admission_token under the shared
    registry lock. Does not inspect unverified receipt identity fields, does not construct
    latent semantic models, and does not replace full Stage 4 receipt verification.
    """
    token = admitted.admission_token if isinstance(admitted, AdmittedReleaseIntake) else ""
    if type(token) is not str or not token:
        raise OracleIngressError(
            "INDEX_MISMATCH",
            "Admission receipt is missing a valid Stage 1 admission token",
            stage=1,
        )
    with _TRUSTED_ADMISSIONS_LOCK:
        trusted = _TRUSTED_ADMISSIONS.get(token)
    if trusted is None:
        raise OracleIngressError(
            "INDEX_MISMATCH",
            "Admission receipt is not bound to an active retained Stage 1 admission",
            stage=1,
        )
    return RetainedAdmissionIdentity(
        candidate_index=trusted.expected_index,
        scenario_id=trusted.scenario_id,
        expected_realization_index=trusted.expected_realization_index,
    )


def _verify_trusted_admission_binding(
    admitted: AdmittedReleaseIntake,
) -> RetainedAdmissionIdentity:
    if not isinstance(admitted, AdmittedReleaseIntake):
        raise OracleReplayError(
            "INVALID_AUXILIARY_LATENT",
            "Expected AdmittedReleaseIntake receipt",
            scenario_id=None,
            realization_index=None,
        )
    token = admitted.admission_token
    trusted = None
    if type(token) is str and token:
        with _TRUSTED_ADMISSIONS_LOCK:
            trusted = _TRUSTED_ADMISSIONS.get(token)
    if trusted is None:
        raise OracleReplayError(
            "INVALID_AUXILIARY_LATENT",
            "Admission receipt is not bound to an independently retained Stage 1 admission",
            scenario_id=None,
            realization_index=None,
        )
    err_scenario_id = trusted.scenario_id
    err_real_idx = trusted.expected_realization_index
    if (
        type(admitted.expected_index) is not int
        or admitted.expected_index != trusted.expected_index
        or type(admitted.expected_realization_index) is not int
        or admitted.expected_realization_index != trusted.expected_realization_index
        or type(admitted.joint_visits) is not int
        or admitted.joint_visits != trusted.joint_visits
        or type(admitted.joint_string_bytes) is not int
        or admitted.joint_string_bytes != trusted.joint_string_bytes
        or admitted.auxiliary_sha256 != trusted.auxiliary_sha256
        or type(admitted.auxiliary_payload_bytes) is not bytes
        or hashlib.sha256(admitted.auxiliary_payload_bytes).hexdigest() != trusted.auxiliary_sha256
    ):
        raise OracleReplayError(
            "INVALID_AUXILIARY_LATENT",
            "Admission receipt fields or auxiliary payload do not match Stage 1 admission",
            scenario_id=err_scenario_id,
            realization_index=err_real_idx,
            identity_authenticated=True,
        )
    try:
        meta_ok = (
            isinstance(admitted.public_meta, PublicReleaseMetadata)
            and canonical_research_json_bytes(admitted.public_meta.model_dump(mode="json"))
            == trusted.public_meta_bytes
        )
        binding_ok = (
            isinstance(admitted.release_binding, PublicReleaseIdentityBinding)
            and canonical_research_json_bytes(admitted.release_binding.model_dump(mode="json"))
            == trusted.release_binding_bytes
        )
        scenario_ok = (
            isinstance(admitted.verified_scenario, EngineScenario)
            and serialize_scenario_record(admitted.verified_scenario) == trusted.scenario_bytes
        )
    except (ValidationError, ScenarioGenerationError):
        meta_ok = binding_ok = scenario_ok = False
    if not (meta_ok and binding_ok and scenario_ok):
        raise OracleReplayError(
            "INVALID_AUXILIARY_LATENT",
            "Admission receipt public scenario or metadata differs from Stage 1 admission",
            scenario_id=err_scenario_id,
            realization_index=err_real_idx,
            identity_authenticated=True,
        )
    return RetainedAdmissionIdentity(
        candidate_index=trusted.expected_index,
        scenario_id=err_scenario_id,
        expected_realization_index=err_real_idx,
    )


def construct_unlabeled_oracle_input(admitted: AdmittedReleaseIntake) -> UnlabeledOracleInput:
    """[IMPLEMENTED - Stage 4 semantic latent construction] Construct strict UnlabeledOracleInput.

    Verifies the receipt against independently retained Stage 1 admission state and validates
    deferred auxiliary latent bytes and realization_index equality. Raises
    OracleReplayError('INVALID_AUXILIARY_LATENT') on tampered or invalid auxiliary latent data.
    """
    verified_identity = _verify_trusted_admission_binding(admitted)
    if not isinstance(verified_identity, RetainedAdmissionIdentity):
        raise OracleReplayError(
            "INVALID_AUXILIARY_LATENT",
            "Admission receipt verification did not yield an authenticated identity",
            scenario_id=None,
            realization_index=None,
        )
    err_scenario_id = verified_identity.scenario_id
    err_real_idx = verified_identity.expected_realization_index
    try:
        aux = parse_bounded_json_record(admitted.auxiliary_payload_bytes)
        oracle_input = UnlabeledOracleInput.model_validate(
            {
                "schema_version": "1.0.0",
                "type_tag": "unlabeled_oracle_input_v1",
                "public_meta": admitted.public_meta,
                "release_binding": admitted.release_binding,
                "engine_scenario": admitted.verified_scenario,
                "latent_resources": aux["latent_resources"],
                "latent_edges": aux["latent_edges"],
                "shock_tensor": aux["shock_tensor"],
                "replay_provenance": aux["replay_provenance"],
            }
        )
    except (IntakeValidationError, ValidationError):
        oracle_input = None
    if oracle_input is None:
        raise OracleReplayError(
            "INVALID_AUXILIARY_LATENT",
            "Auxiliary latent validation failed",
            scenario_id=err_scenario_id,
            realization_index=err_real_idx,
            identity_authenticated=True,
        )

    if oracle_input.replay_provenance.realization_index != err_real_idx:
        raise OracleReplayError(
            "INVALID_AUXILIARY_LATENT",
            "Auxiliary replay provenance realization_index mismatch",
            scenario_id=err_scenario_id,
            realization_index=err_real_idx,
            identity_authenticated=True,
        )
    return oracle_input
