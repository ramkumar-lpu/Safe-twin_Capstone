"""Fail-closed amendment resolution and non-authoritative assessment (F03).

No trusted approval authority exists in Phase 0-2. Therefore, actual amendment
application is disabled and always fails closed, even when caller-supplied
ApprovalEvidence contains valid digests, versions, and gate names.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence

from pydantic import ValidationError

from safe_twin.contracts._common import normalize_json_value
from safe_twin.core.configuration.errors import ConfigurationValidationError
from safe_twin_research.configuration.schemas import (
    AmendmentResolutionAudit,
    AmendmentSpec,
    AmendmentStatus,
    ApprovalEvidence,
    HypotheticalAmendmentAssessment,
    ResearchConfig,
    ResolvedResearchState,
)

__all__ = [
    "AUTHORIZED_AMENDMENT_PATHS",
    "assess_amendment_hypothetical",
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


def assess_amendment_hypothetical(
    base_config: ResearchConfig,
    amendment: AmendmentSpec,
) -> HypotheticalAmendmentAssessment:
    """Perform a non-authoritative assessment of an amendment without applying it."""
    try:
        validated_base = ResearchConfig.model_validate(base_config.model_dump(mode="python"))
        validated_amd = AmendmentSpec.model_validate(amendment.model_dump(mode="python"))
    except ValidationError as exc:
        raise ConfigurationValidationError(f"Invalid input for assessment: {exc}") from exc

    for change in validated_amd.changes:
        if change.path not in AUTHORIZED_AMENDMENT_PATHS:
            raise ConfigurationValidationError(
                f"Unauthorized amendment path '{change.path}' in {validated_amd.amendment_id}"
            )

    compatible = (
        validated_amd.target_base_version == validated_base.effective_version
        and validated_amd.resulting_version != validated_base.effective_version
    )
    return HypotheticalAmendmentAssessment(
        amendment_id=validated_amd.amendment_id,
        amendment_digest=compute_amendment_sha256(validated_amd),
        base_version=validated_base.effective_version,
        base_config_digest=compute_research_config_sha256(validated_base),
        would_target_version=validated_amd.resulting_version,
        target_paths=tuple(c.path for c in validated_amd.changes),
        compatible_with_base=compatible,
    )


def resolve_amendments(
    base_config: ResearchConfig,
    amendments: Sequence[AmendmentSpec],
    *,
    approvals: Sequence[ApprovalEvidence] = (),
) -> ResolvedResearchState:
    """Fail-closed amendment resolver for Phase 0-2.

    Validates amendment structure, version compatibility, duplicate IDs, conflicts,
    authorized paths, and ApprovalEvidence digest bindings. Because no trusted approval
    authority exists yet, NO amendment is ever applied to the effective configuration.
    """
    try:
        validated_base = ResearchConfig.model_validate(base_config.model_dump(mode="python"))
        validated_amendments = [
            AmendmentSpec.model_validate(a.model_dump(mode="python")) for a in amendments
        ]
        validated_approvals = [
            ApprovalEvidence.model_validate(apr.model_dump(mode="python")) for apr in approvals
        ]
    except ValidationError as exc:
        raise ConfigurationValidationError(
            f"Unvalidated or malformed amendment resolution input: {exc}"
        ) from exc

    seen_ids: set[str] = set()
    for amendment in validated_amendments:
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

    base_digest = compute_research_config_sha256(validated_base)
    approval_by_id: dict[str, ApprovalEvidence] = {}
    for apr in validated_approvals:
        if apr.amendment_id in approval_by_id:
            raise ConfigurationValidationError(
                f"Duplicate approval evidence for '{apr.amendment_id}'"
            )
        approval_by_id[apr.amendment_id] = apr

    ordered = sorted(validated_amendments, key=lambda a: a.amendment_id)
    unapplied_ids: list[str] = []
    reasons: list[tuple[str, str]] = []
    candidate_paths: dict[str, str] = {}
    accepted_count = 0

    for amendment in ordered:
        if amendment.target_base_version != validated_base.effective_version:
            raise ConfigurationValidationError(
                f"Amendment {amendment.amendment_id} targets version "
                f"'{amendment.target_base_version}', incompatible with base "
                f"'{validated_base.effective_version}'"
            )
        if amendment.resulting_version == validated_base.effective_version:
            raise ConfigurationValidationError(
                f"Amendment {amendment.amendment_id} resulting_version must differ from base"
            )
        if amendment.amendment_id in validated_base.amendment_metadata.active_amendment_ids:
            raise ConfigurationValidationError(
                f"Amendment {amendment.amendment_id} is already in historical active_amendment_ids"
            )

        if amendment.status != AmendmentStatus.ACCEPTED:
            unapplied_ids.append(amendment.amendment_id)
            reasons.append((amendment.amendment_id, f"status:{amendment.status.value}"))
            continue

        accepted_count += 1
        if accepted_count > 1:
            raise ConfigurationValidationError(
                "Ambiguous multi-amendment composition rejected: no approved composition policy"
            )

        for change in amendment.changes:
            if change.path in candidate_paths:
                raise ConfigurationValidationError(
                    f"Conflicting amendments '{candidate_paths[change.path]}' and "
                    f"'{amendment.amendment_id}' both modify '{change.path}'"
                )
            candidate_paths[change.path] = amendment.amendment_id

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
        if approval.base_version != validated_base.effective_version:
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

        # Fail closed: even with syntactically valid caller-supplied ApprovalEvidence,
        # no trusted approval authority exists in Phase 0-2.
        unapplied_ids.append(amendment.amendment_id)
        reasons.append((amendment.amendment_id, "no_trusted_approval_authority"))

    audit = AmendmentResolutionAudit(
        base_version=validated_base.effective_version,
        base_config_digest=base_digest,
        effective_version=validated_base.effective_version,
        effective_config_digest=base_digest,
        applied_amendment_ids=(),
        unapplied_amendment_ids=tuple(unapplied_ids),
        reasons=tuple(reasons),
    )
    return ResolvedResearchState(
        base_config=validated_base,
        effective_research_config=validated_base,
        audit=audit,
    )
