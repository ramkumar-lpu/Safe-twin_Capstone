"""Deterministic amendment resolution with bound approval and base-config provenance."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence

from safe_twin.contracts._common import normalize_json_value
from safe_twin.core.configuration.errors import ConfigurationValidationError
from safe_twin_research.configuration.schemas import (
    AmendmentResolutionAudit,
    AmendmentSpec,
    AmendmentStatus,
    ApprovalEvidence,
    ResearchConfig,
    ResolvedResearchState,
)

__all__ = [
    "AUTHORIZED_AMENDMENT_PATHS",
    "compute_amendment_sha256",
    "compute_research_config_sha256",
    "resolve_amendments",
]

AUTHORIZED_AMENDMENT_PATHS: frozenset[str] = frozenset(
    {
        "research_sampling.natural_harmful_prevalence_min",
        "research_sampling.natural_harmful_prevalence_max",
        "research_sampling.targeted_borderline_min",
        "research_sampling.targeted_borderline_max",
        "computational_budgets.max_f0_ms",
        "computational_budgets.max_f1_ms",
        "computational_budgets.max_f2_ms",
        "computational_budgets.max_total_budget_units",
    }
)


def compute_research_config_sha256(config: ResearchConfig) -> str:
    """Compute canonical SHA-256 digest of a ResearchConfig."""
    payload = normalize_json_value(config.model_dump(mode="json"))
    encoded = json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def compute_amendment_sha256(amendment: AmendmentSpec) -> str:
    """Compute canonical SHA-256 digest of an AmendmentSpec (excluding mutable status)."""
    payload = normalize_json_value(amendment.model_dump(mode="json", exclude={"status"}))
    encoded = json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _apply_change(data: dict[str, object], path: str, new_value: float | int | str | bool) -> None:
    if path not in AUTHORIZED_AMENDMENT_PATHS:
        raise ConfigurationValidationError(f"Unauthorized amendment path: '{path}'")
    section, field_name = path.split(".", maxsplit=1)
    section_obj = data.get(section)
    if not isinstance(section_obj, dict) or field_name not in section_obj:
        raise ConfigurationValidationError(f"Unknown amendment target path: '{path}'")
    section_obj[field_name] = new_value


def resolve_amendments(
    base_config: ResearchConfig,
    amendments: Sequence[AmendmentSpec],
    *,
    approvals: Sequence[ApprovalEvidence] = (),
    allow_multi_amendment: bool = False,
) -> ResolvedResearchState:
    """Deterministically resolve amendments with bound cryptographic digest provenance.

    - Never treats amendment YAML status or bare gate strings as authorization.
    - Requires ApprovalEvidence bound to exact amendment_digest, base_version,
      base_config_digest, and required_validation_gate.
    - Rejects duplicate amendment IDs, conflicting paths, and ambiguous multi-amendment
      composition unless explicitly permitted via allow_multi_amendment=True.
    - Preserves historical active_amendment_ids.
    """
    seen_ids: set[str] = set()
    for amendment in amendments:
        if amendment.amendment_id in seen_ids:
            raise ConfigurationValidationError(
                f"Duplicate amendment identifier: '{amendment.amendment_id}'"
            )
        seen_ids.add(amendment.amendment_id)
        for change in amendment.changes:
            if change.path not in AUTHORIZED_AMENDMENT_PATHS:
                raise ConfigurationValidationError(
                    f"Unauthorized amendment path '{change.path}' in {amendment.amendment_id}"
                )

    base_digest = compute_research_config_sha256(base_config)
    approval_by_id: dict[str, ApprovalEvidence] = {}
    for apr in approvals:
        if apr.amendment_id in approval_by_id:
            raise ConfigurationValidationError(
                f"Duplicate approval evidence for '{apr.amendment_id}'"
            )
        approval_by_id[apr.amendment_id] = apr

    ordered = sorted(amendments, key=lambda a: a.amendment_id)
    working_data: dict[str, object] = base_config.model_dump(mode="python")

    applied_ids: list[str] = []
    unapplied_ids: list[str] = []
    reasons: list[tuple[str, str]] = []
    accepted_paths: dict[str, str] = {}

    for amendment in ordered:
        if amendment.target_base_version != base_config.effective_version:
            raise ConfigurationValidationError(
                f"Amendment {amendment.amendment_id} targets version "
                f"'{amendment.target_base_version}', incompatible with base "
                f"'{base_config.effective_version}'"
            )

        if amendment.status != AmendmentStatus.ACCEPTED:
            unapplied_ids.append(amendment.amendment_id)
            reasons.append((amendment.amendment_id, f"status:{amendment.status.value}"))
            continue

        approval = approval_by_id.get(amendment.amendment_id)
        if approval is None:
            unapplied_ids.append(amendment.amendment_id)
            reasons.append((amendment.amendment_id, "missing_approval_evidence"))
            continue

        amendment_digest = compute_amendment_sha256(amendment)
        if approval.amendment_digest != amendment_digest:
            raise ConfigurationValidationError(
                f"Approval digest mismatch for '{amendment.amendment_id}'"
            )
        if approval.base_version != base_config.effective_version:
            raise ConfigurationValidationError(
                f"Approval base_version mismatch for '{amendment.amendment_id}'"
            )
        if approval.base_config_digest != base_digest:
            raise ConfigurationValidationError(
                f"Approval base_config_digest mismatch for '{amendment.amendment_id}'"
            )
        if approval.satisfied_gate != amendment.required_validation_gate:
            unapplied_ids.append(amendment.amendment_id)
            reasons.append(
                (amendment.amendment_id, f"unsatisfied_gate:{amendment.required_validation_gate}")
            )
            continue

        if applied_ids and not allow_multi_amendment:
            raise ConfigurationValidationError(
                "Ambiguous multi-amendment composition rejected: no approved composition policy"
            )

        for change in amendment.changes:
            if change.path in accepted_paths:
                raise ConfigurationValidationError(
                    f"Conflicting amendments '{accepted_paths[change.path]}' and "
                    f"'{amendment.amendment_id}' both modify '{change.path}'"
                )
            accepted_paths[change.path] = amendment.amendment_id
            _apply_change(working_data, change.path, change.new_value)

        applied_ids.append(amendment.amendment_id)
        reasons.append((amendment.amendment_id, f"applied_by:{approval.approved_by}"))
        working_data["effective_version"] = amendment.resulting_version

    if applied_ids:
        meta = working_data["amendment_metadata"]
        if isinstance(meta, dict):
            existing = tuple(base_config.amendment_metadata.active_amendment_ids)
            meta["active_amendment_ids"] = existing + tuple(applied_ids)

    effective_cfg = ResearchConfig.model_validate(working_data)
    effective_digest = compute_research_config_sha256(effective_cfg)
    audit = AmendmentResolutionAudit(
        base_version=base_config.effective_version,
        base_config_digest=base_digest,
        effective_version=effective_cfg.effective_version,
        effective_config_digest=effective_digest,
        applied_amendment_ids=tuple(applied_ids),
        unapplied_amendment_ids=tuple(unapplied_ids),
        reasons=tuple(reasons),
    )
    return ResolvedResearchState(
        base_config=base_config,
        effective_research_config=effective_cfg,
        audit=audit,
    )
