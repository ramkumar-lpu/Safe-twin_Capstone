"""Restricted latent realization, shock generation, and Stage-4 replay verification (M3)."""

from __future__ import annotations

from dataclasses import dataclass

from safe_twin.contracts.environment import ResourceState
from safe_twin.contracts.scenarios import EngineScenario
from safe_twin_research.oracle.contracts import (
    InitialReplicaSlotRecord,
    LatentEdgeRecord,
    LatentResourceRecord,
    ShockTensor,
    UnlabeledOracleInput,
)
from safe_twin_research.oracle.errors import OracleInternalError, OracleReplayError
from safe_twin_research.oracle.intake import (
    AdmittedReleaseIntake,
    check_public_delete_cascade_refusal,
    construct_unlabeled_oracle_input,
    resolve_trusted_admission_identity,
)
from safe_twin_research.oracle.replay import (
    ORACLE_MODEL_VERSION,
    REPLAY_PROTOCOL_VERSION,
    SOLVER_POLICY_VERSION,
    RestrictedReplayStream,
    RestrictedRootContext,
    RestrictedRootProvider,
    compute_restricted_root_id,
)
from safe_twin_research.oracle.serialization import (
    canonical_research_json_bytes,
    canonical_research_sha256,
    restricted_latent_record_preimage_dict,
    shock_tensor_preimage_dict,
)

__all__ = [
    "GeneratedLatentBundle",
    "generate_latent_realization",
    "generate_shock_tensor",
    "verify_trusted_replay_input",
]

_DEGRADATION_GRID: tuple[float, ...] = (0.40, 0.50, 0.60, 0.70, 0.80)
_EDGE_SENSITIVITY_VALUES: tuple[float, ...] = (0.25, 0.50, 0.75, 1.0)
_EDGE_SENSITIVITY_WEIGHTS: tuple[int, ...] = (15, 25, 30, 30)
_SHOCK_SEVERITIES: tuple[float, ...] = (0.15, 0.30, 0.50)


@dataclass(frozen=True, slots=True)
class GeneratedLatentBundle:
    """Reconstructed latent resources, edges, shocks, and canonical digests."""

    latent_resources: tuple[LatentResourceRecord, ...]
    latent_edges: tuple[LatentEdgeRecord, ...]
    shock_tensor: ShockTensor
    canonical_latent_sha256: str
    exogenous_shocks_digest: str


def _generate_initial_slots(
    *,
    resource_id: str,
    state: ResourceState,
    m_orig: int,
    stream: RestrictedReplayStream,
) -> tuple[InitialReplicaSlotRecord, ...]:
    if state == ResourceState.STOPPED:
        return tuple(
            InitialReplicaSlotRecord(
                schema_version="1.0.0",
                slot_index=slot_idx,
                initial_state="INACTIVE",
            )
            for slot_idx in range(m_orig)
        )
    if state == ResourceState.RUNNING:
        slots: list[InitialReplicaSlotRecord] = [
            InitialReplicaSlotRecord(schema_version="1.0.0", slot_index=0, initial_state="USABLE")
        ]
        for slot_idx in range(1, m_orig):
            cur = stream.cursor("mask", resource_id, sub_id=slot_idx, step_index=-1)
            usable = stream.bernoulli(cur, 95, 100)
            slots.append(
                InitialReplicaSlotRecord(
                    schema_version="1.0.0",
                    slot_index=slot_idx,
                    initial_state="USABLE" if usable else "FAILED",
                )
            )
        return tuple(slots)
    if state == ResourceState.DEGRADED:
        if m_orig == 1:
            return (
                InitialReplicaSlotRecord(
                    schema_version="1.0.0", slot_index=0, initial_state="USABLE"
                ),
            )
        cur = stream.cursor("mask", resource_id, sub_id=0, step_index=-1)
        while True:
            bits, accepted = stream.degraded_mask_trial(cur, m_orig)
            if accepted:
                return tuple(
                    InitialReplicaSlotRecord(
                        schema_version="1.0.0",
                        slot_index=slot_idx,
                        initial_state="USABLE" if bit == 1 else "FAILED",
                    )
                    for slot_idx, bit in enumerate(bits)
                )
    raise ValueError(f"Unsupported public resource state for latent replay: {state!r}")


def generate_shock_tensor(
    *, resource_ids: tuple[str, ...], stream: RestrictedReplayStream
) -> ShockTensor:
    """Generate deterministic non-persistent n x 30 shock schedule per Spec v0.8 §3."""
    sorted_ids = tuple(sorted(resource_ids))
    rows: list[tuple[float, ...]] = []
    for rid in sorted_ids:
        row: list[float] = []
        for t in range(30):
            cur = stream.cursor("exogenous_shock", rid, sub_id=0, step_index=t)
            if stream.bernoulli(cur, 2, 100):
                row.append(stream.choose(cur, _SHOCK_SEVERITIES))
            else:
                row.append(0.0)
        rows.append(tuple(row))
    values = tuple(rows)
    shocks_digest = canonical_research_sha256(
        shock_tensor_preimage_dict(resource_ids=sorted_ids, values=values)
    )
    return ShockTensor(
        schema_version="1.0.0",
        resource_ids=sorted_ids,
        steps=30,
        values=values,
        exogenous_shocks_digest=shocks_digest,
    )


def generate_latent_realization(
    *,
    scenario: EngineScenario,
    stream: RestrictedReplayStream,
) -> tuple[tuple[LatentResourceRecord, ...], tuple[LatentEdgeRecord, ...]]:
    """Generate conditional latent resources and edge sensitivities per Spec v0.8 §3."""
    env = scenario.observable_environment
    sorted_resources = sorted(env.resources, key=lambda r: r.resource_id)
    latent_resources: list[LatentResourceRecord] = []
    for res in sorted_resources:
        m_orig = 1 + res.redundancy_count
        slots = _generate_initial_slots(
            resource_id=res.resource_id,
            state=res.state,
            m_orig=m_orig,
            stream=stream,
        )
        if res.state == ResourceState.DEGRADED:
            deg_cur = stream.cursor("degradation", res.resource_id)
            degradation_factor = stream.choose(deg_cur, _DEGRADATION_GRID)
        else:
            degradation_factor = 1.0

        start_delay = 1 + stream.randbelow(stream.cursor("delay_start", res.resource_id), 12)
        prov_delay = 2 + stream.randbelow(stream.cursor("delay_prov", res.resource_id), 17)
        drain_delay = 1 + stream.randbelow(stream.cursor("delay_drain", res.resource_id), 10)

        latent_resources.append(
            LatentResourceRecord(
                schema_version="1.0.0",
                resource_id=res.resource_id,
                m_orig=m_orig,
                initial_slots=slots,
                degradation_factor=degradation_factor,
                start_delay_s=start_delay,
                provision_delay_s=prov_delay,
                drain_delay_s=drain_delay,
            )
        )

    sorted_edges = sorted(env.dependencies, key=lambda e: (e.source_id, e.target_id))
    latent_edges: list[LatentEdgeRecord] = []
    for edge in sorted_edges:
        edge_id = f"{edge.source_id}->{edge.target_id}"
        edge_cur = stream.cursor("edge_sensitivity", edge_id)
        sens = stream.weighted(edge_cur, _EDGE_SENSITIVITY_VALUES, _EDGE_SENSITIVITY_WEIGHTS)
        latent_edges.append(
            LatentEdgeRecord(
                schema_version="1.0.0",
                source_id=edge.source_id,
                target_id=edge.target_id,
                sensitivity=sens,
            )
        )

    return tuple(latent_resources), tuple(latent_edges)


def verify_trusted_replay_input(
    *,
    admitted: AdmittedReleaseIntake,
    root_provider: RestrictedRootProvider,
) -> UnlabeledOracleInput | None:
    """[IMPLEMENTED - M3 Stage 3/4] Public refusal precedence and trusted deterministic replay.

    Returns None when Stage 3 public DELETE_CASCADE_REFUSED applies (never opening root_provider
    or constructing auxiliary latent data). Otherwise verifies:
    1. UNTRUSTED_ROOT (provider availability & 32-byte key / root_id)
    2. INVALID_AUXILIARY_LATENT (trusted Stage-1 receipt binding & schema semantics)
    3. REPLAY_EXHAUSTED (during deterministic reconstruction)
    4. REPLAY_MISMATCH (complete canonical latent & shock digest comparison)
    """
    scenario = admitted.verified_scenario
    if check_public_delete_cascade_refusal(scenario):
        return None

    auth_identity = resolve_trusted_admission_identity(admitted)
    auth_scenario_id = auth_identity.scenario_id
    auth_real_idx = auth_identity.expected_realization_index

    validated_root_ctx: RestrictedRootContext | None = None
    captured_key: object = None
    captured_id: object = None
    try:
        raw_ctx = root_provider.get_restricted_root()
        if isinstance(raw_ctx, RestrictedRootContext):
            captured_key = raw_ctx.restricted_root_key
            captured_id = raw_ctx.restricted_root_id
    except Exception:
        captured_key = None

    if type(captured_key) is bytes and len(captured_key) == 32 and type(captured_id) is str:
        internal_fault = False
        try:
            if captured_id == compute_restricted_root_id(captured_key):
                validated_root_ctx = RestrictedRootContext(captured_key, captured_id)
        except Exception:
            internal_fault = True
        if internal_fault:
            raise OracleInternalError(auth_scenario_id, auth_real_idx)

    if validated_root_ctx is None:
        raise OracleReplayError(
            "UNTRUSTED_ROOT",
            "Restricted root provider unavailable or returned untrusted context",
            scenario_id=auth_scenario_id,
            realization_index=auth_real_idx,
            identity_authenticated=True,
        )

    oracle_input: UnlabeledOracleInput | None = None
    invalid_auxiliary = False
    try:
        oracle_input = construct_unlabeled_oracle_input(admitted)
    except OracleReplayError as exc:
        invalid_auxiliary = exc.code == "INVALID_AUXILIARY_LATENT"
    except Exception:
        oracle_input = None

    if invalid_auxiliary:
        raise OracleReplayError(
            "INVALID_AUXILIARY_LATENT",
            "Auxiliary input failed validation",
            scenario_id=auth_scenario_id,
            realization_index=auth_real_idx,
            identity_authenticated=True,
        )
    if oracle_input is None:
        raise OracleInternalError(auth_scenario_id, auth_real_idx)

    regenerated = False
    exhausted = False
    expected_latent_bytes = b""
    expected_latent_sha256 = ""
    actual_latent_bytes = b""
    expected_shocks_digest = ""
    try:
        stream = RestrictedReplayStream(
            root_context=validated_root_ctx,
            pairing_key=auth_scenario_id,
            realization_index=auth_real_idx,
            scenario_id=auth_scenario_id,
        )
        expected_resources, expected_edges = generate_latent_realization(
            scenario=oracle_input.engine_scenario,
            stream=stream,
        )
        expected_shocks = generate_shock_tensor(
            resource_ids=tuple(r.resource_id for r in expected_resources),
            stream=stream,
        )
        expected_shocks_digest = expected_shocks.exogenous_shocks_digest
        expected_latent_preimage = restricted_latent_record_preimage_dict(
            release_binding=oracle_input.release_binding,
            replay_protocol_version=REPLAY_PROTOCOL_VERSION,
            oracle_model_version=ORACLE_MODEL_VERSION,
            solver_policy_version=SOLVER_POLICY_VERSION,
            realization_index=auth_real_idx,
            restricted_root_id=validated_root_ctx.restricted_root_id,
            latent_resources=expected_resources,
            latent_edges=expected_edges,
            shock_resource_ids=expected_shocks.resource_ids,
            shock_values=expected_shocks.values,
        )
        expected_latent_bytes = canonical_research_json_bytes(expected_latent_preimage)
        expected_latent_sha256 = canonical_research_sha256(expected_latent_preimage)

        actual_latent_preimage = restricted_latent_record_preimage_dict(
            release_binding=oracle_input.release_binding,
            replay_protocol_version=oracle_input.replay_provenance.replay_protocol_version,
            oracle_model_version=oracle_input.replay_provenance.oracle_model_version,
            solver_policy_version=oracle_input.replay_provenance.solver_policy_version,
            realization_index=oracle_input.replay_provenance.realization_index,
            restricted_root_id=oracle_input.replay_provenance.restricted_root_id,
            latent_resources=oracle_input.latent_resources,
            latent_edges=oracle_input.latent_edges,
            shock_resource_ids=oracle_input.shock_tensor.resource_ids,
            shock_values=oracle_input.shock_tensor.values,
        )
        actual_latent_bytes = canonical_research_json_bytes(actual_latent_preimage)
        regenerated = True
    except OracleReplayError as exc:
        exhausted = exc.code == "REPLAY_EXHAUSTED"
    except Exception:
        regenerated = False

    if exhausted:
        raise OracleReplayError(
            "REPLAY_EXHAUSTED",
            "Restricted replay stream exhausted",
            scenario_id=auth_scenario_id,
            realization_index=auth_real_idx,
            identity_authenticated=True,
        )
    if not regenerated:
        raise OracleInternalError(auth_scenario_id, auth_real_idx)

    if (
        oracle_input.replay_provenance.restricted_root_id != validated_root_ctx.restricted_root_id
        or actual_latent_bytes != expected_latent_bytes
        or oracle_input.replay_provenance.canonical_latent_sha256 != expected_latent_sha256
        or oracle_input.shock_tensor.exogenous_shocks_digest != expected_shocks_digest
        or oracle_input.replay_provenance.exogenous_shocks_digest != expected_shocks_digest
    ):
        raise OracleReplayError(
            "REPLAY_MISMATCH",
            "Supplied latent realization or shock schedule does not match deterministic replay",
            scenario_id=auth_scenario_id,
            realization_index=auth_real_idx,
            identity_authenticated=True,
        )

    return oracle_input
