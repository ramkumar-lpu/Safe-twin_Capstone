"""Tests for fail-closed amendment resolution and non-authoritative assessment (F03)."""

from pathlib import Path

import pytest

from safe_twin.core.configuration.errors import ConfigurationValidationError
from safe_twin_research.configuration import (
    AmendmentChange,
    AmendmentSpec,
    AmendmentStatus,
    ApprovalEvidence,
    ResearchConfig,
    assess_amendment_hypothetical,
    compute_amendment_sha256,
    compute_research_config_sha256,
    load_amendment_file,
    load_research_config,
    resolve_amendments,
)


def _load_canonical(repo_root: Path) -> tuple[ResearchConfig, AmendmentSpec]:
    cfg_root = repo_root / "research" / "config"
    base = load_research_config(cfg_root / "ground_truth.yaml", cfg_root)
    a001 = load_amendment_file(cfg_root / "amendments" / "A001.yaml", cfg_root)
    return base, a001


def _make_approval(
    base: ResearchConfig,
    amendment: AmendmentSpec,
    *,
    gate: str | None = None,
) -> ApprovalEvidence:
    return ApprovalEvidence(
        amendment_id=amendment.amendment_id,
        amendment_digest=compute_amendment_sha256(amendment),
        base_version=base.effective_version,
        base_config_digest=compute_research_config_sha256(base),
        satisfied_gate=gate or amendment.required_validation_gate,
        approved_by="caller-fixture",
    )


@pytest.mark.unit
def test_canonical_ground_truth_and_a001_remain_unapplied(repo_root: Path) -> None:
    """F03-9 & F03-10: A001 remains unapplied and effective_version stays 0.2.2."""
    base, a001 = _load_canonical(repo_root)
    assert base.effective_version == "0.2.2"
    assert base.proposed_version == "0.2.3-proposed"
    assert base.research_sampling.structural_subgroup_tags == 500
    assert base.research_sampling.correlated_subgroup_tags == 1250
    assert base.benchmark_freeze.freeze_status == "design_frozen_pending_validation"
    assert base.benchmark_freeze.statistical_sufficiency == "pending_prompt_2_mode_b"
    assert a001.amendment_id == "A001"
    assert a001.status == AmendmentStatus.PROPOSED_NOT_ACCEPTED

    resolved = resolve_amendments(base, [a001])
    assert resolved.effective_research_config.effective_version == "0.2.2"
    assert (
        resolved.effective_research_config.research_sampling.natural_harmful_prevalence_min == 0.15
    )
    assert (
        resolved.effective_research_config.research_sampling.natural_harmful_prevalence_max == 0.30
    )
    assert resolved.audit.applied_amendment_ids == ()
    assert resolved.audit.unapplied_amendment_ids == ("A001",)


@pytest.mark.unit
def test_caller_created_evidence_with_valid_digests_and_gates_fails_closed(
    repo_root: Path,
) -> None:
    """F03-1, F03-2, F03-3: Caller-supplied ApprovalEvidence & ACCEPTED YAML never authorize."""
    base, a001 = _load_canonical(repo_root)
    accepted = a001.model_copy(update={"status": AmendmentStatus.ACCEPTED})
    approval = _make_approval(base, accepted)

    resolved = resolve_amendments(base, [accepted], approvals=[approval])
    assert resolved.audit.applied_amendment_ids == ()
    assert resolved.audit.unapplied_amendment_ids == ("A001",)
    assert ("A001", "no_trusted_approval_authority") in resolved.audit.reasons
    assert resolved.effective_research_config.effective_version == "0.2.2"
    assert resolved.effective_research_config == base


@pytest.mark.unit
def test_hypothetical_assessment_is_explicitly_non_authoritative(repo_root: Path) -> None:
    """Hypothetical assessment never authorizes or mutates effective configuration."""
    base, a001 = _load_canonical(repo_root)
    assessment = assess_amendment_hypothetical(base, a001)
    assert assessment.is_authoritative is False
    assert assessment.authorizes_effective_config is False
    assert assessment.compatible_with_base is True
    assert assessment.blocker == "no_trusted_approval_authority"

    bad_path = AmendmentSpec(
        amendment_id="A099",
        status=AmendmentStatus.PROPOSED,
        target_base_version="0.2.2",
        resulting_version="0.2.99",
        required_validation_gate="none",
        rationale="Unauthorized path",
        changes=(AmendmentChange(path="safety_policy.fail_closed_default", new_value=False),),
    )
    with pytest.raises(ConfigurationValidationError, match="Unauthorized amendment path"):
        assess_amendment_hypothetical(base, bad_path)


@pytest.mark.unit
def test_yaml_accepted_without_approval_evidence_remains_unapplied(repo_root: Path) -> None:
    """YAML status='accepted' without ApprovalEvidence fails closed."""
    base, a001 = _load_canonical(repo_root)
    tampered_accepted = a001.model_copy(update={"status": AmendmentStatus.ACCEPTED})
    resolved = resolve_amendments(base, [tampered_accepted])
    assert resolved.audit.applied_amendment_ids == ()
    assert ("A001", "missing_approval_evidence") in resolved.audit.reasons
    assert resolved.effective_research_config.effective_version == "0.2.2"


@pytest.mark.unit
def test_modified_amendment_content_invalidates_approval(repo_root: Path) -> None:
    """F03-4: Changing amendment payload after approval invalidates approval_digest binding."""
    base, a001 = _load_canonical(repo_root)
    accepted = a001.model_copy(update={"status": AmendmentStatus.ACCEPTED})
    approval = _make_approval(base, accepted)

    modified = accepted.model_copy(
        update={
            "changes": (
                AmendmentChange(
                    path="research_sampling.natural_harmful_prevalence_min", new_value=0.19
                ),
            )
        }
    )
    with pytest.raises(ConfigurationValidationError, match="Approval digest mismatch"):
        resolve_amendments(base, [modified], approvals=[approval])


@pytest.mark.unit
def test_incorrect_base_digest_version_and_unsatisfied_gate_rejected(repo_root: Path) -> None:
    """F03-5 & F03-6: Mismatched base_config_digest, base_version, or gate are rejected."""
    base, a001 = _load_canonical(repo_root)
    accepted = a001.model_copy(update={"status": AmendmentStatus.ACCEPTED})

    bad_digest_apr = _make_approval(base, accepted).model_copy(
        update={"base_config_digest": "0" * 64}
    )
    with pytest.raises(ConfigurationValidationError, match="base_config_digest mismatch"):
        resolve_amendments(base, [accepted], approvals=[bad_digest_apr])

    bad_ver_apr = _make_approval(base, accepted).model_copy(update={"base_version": "0.1.0"})
    with pytest.raises(ConfigurationValidationError, match="base_version mismatch"):
        resolve_amendments(base, [accepted], approvals=[bad_ver_apr])

    wrong_gate_apr = _make_approval(base, accepted, gate="some_other_gate")
    res_gate = resolve_amendments(base, [accepted], approvals=[wrong_gate_apr])
    assert res_gate.audit.applied_amendment_ids == ()
    assert ("A001", "unsatisfied_gate:pending_prompt_2_mode_b") in res_gate.audit.reasons


@pytest.mark.unit
def test_unchecked_model_construct_cannot_bypass_resolver(repo_root: Path) -> None:
    """F03-7: model_construct()-created malformed inputs are rejected by resolver."""
    base, _a001 = _load_canonical(repo_root)
    bad_amd = AmendmentSpec.model_construct(
        amendment_id="INVALID_ID",
        status=AmendmentStatus.ACCEPTED,
        target_base_version="0.2.2",
        resulting_version="0.2.3",
        required_validation_gate="g",
        rationale="bypass",
        changes=(),
    )
    with pytest.raises(ConfigurationValidationError, match="Unvalidated or malformed"):
        resolve_amendments(base, [bad_amd])
    with pytest.raises(ConfigurationValidationError, match="Invalid input for assessment"):
        assess_amendment_hypothetical(base, bad_amd)


@pytest.mark.unit
def test_multiple_amendments_duplicates_and_transition_rules_rejected(repo_root: Path) -> None:
    """F03-8: Multiple accepted amendments, duplicates, and invalid transitions are rejected."""
    base, a001 = _load_canonical(repo_root)
    with pytest.raises(ConfigurationValidationError, match="Duplicate amendment"):
        resolve_amendments(base, [a001, a001])

    a1 = a001.model_copy(update={"status": AmendmentStatus.ACCEPTED})
    apr1 = _make_approval(base, a1)
    with pytest.raises(ConfigurationValidationError, match="Duplicate approval evidence"):
        resolve_amendments(base, [a1], approvals=[apr1, apr1])

    a2 = AmendmentSpec(
        amendment_id="A002",
        status=AmendmentStatus.ACCEPTED,
        target_base_version="0.2.2",
        resulting_version="0.2.4-proposed",
        required_validation_gate="pending_prompt_2_mode_b",
        rationale="Second amendment",
        changes=(AmendmentChange(path="computational_budgets.max_f0_ms", new_value=400.0),),
    )
    with pytest.raises(ConfigurationValidationError, match="Ambiguous multi-amendment"):
        resolve_amendments(base, [a1, a2], approvals=[apr1, _make_approval(base, a2)])

    same_ver = a001.model_copy(update={"resulting_version": "0.2.2"})
    with pytest.raises(ConfigurationValidationError, match="resulting_version must differ"):
        resolve_amendments(base, [same_ver])

    wrong_base = a001.model_copy(update={"target_base_version": "0.1.0"})
    with pytest.raises(ConfigurationValidationError, match="incompatible with base"):
        resolve_amendments(base, [wrong_base])

    reused_base = base.model_copy(
        update={
            "amendment_metadata": base.amendment_metadata.model_copy(
                update={"active_amendment_ids": ("A001",)}
            )
        }
    )
    with pytest.raises(ConfigurationValidationError, match="already in historical"):
        resolve_amendments(reused_base, [a001])


@pytest.mark.unit
def test_rejected_and_proposed_and_unauthorized_paths(repo_root: Path) -> None:
    """PROPOSED/REJECTED remain unapplied and unauthorized paths are rejected."""
    base, a001 = _load_canonical(repo_root)
    for status in (AmendmentStatus.PROPOSED, AmendmentStatus.REJECTED):
        cand = a001.model_copy(update={"status": status})
        res = resolve_amendments(base, [cand], approvals=[_make_approval(base, cand)])
        assert res.audit.applied_amendment_ids == ()
        assert res.effective_research_config.effective_version == "0.2.2"

    bad_path = AmendmentSpec(
        amendment_id="A099",
        status=AmendmentStatus.ACCEPTED,
        target_base_version="0.2.2",
        resulting_version="0.2.99",
        required_validation_gate="none",
        rationale="Unauthorized override attempt",
        changes=(AmendmentChange(path="safety_policy.fail_closed_default", new_value=False),),
    )
    with pytest.raises(ConfigurationValidationError, match="Unauthorized amendment path"):
        resolve_amendments(base, [bad_path])


@pytest.mark.unit
def test_research_config_sampling_validation_branches(repo_root: Path) -> None:
    """ResearchConfig rejects inverted prevalence/borderline ranges and unsupported output."""
    base, _ = _load_canonical(repo_root)
    raw = base.model_dump(mode="python")

    bad_prev = dict(raw)
    bad_prev["research_sampling"] = dict(raw["research_sampling"])
    bad_prev["research_sampling"]["natural_harmful_prevalence_min"] = 0.8
    with pytest.raises(ValueError, match="natural_harmful_prevalence_min"):
        ResearchConfig.model_validate(bad_prev)

    bad_border = dict(raw)
    bad_border["research_sampling"] = dict(raw["research_sampling"])
    bad_border["research_sampling"]["targeted_borderline_min"] = 0.9
    with pytest.raises(ValueError, match="targeted_borderline_min"):
        ResearchConfig.model_validate(bad_border)

    bad_support = dict(raw)
    bad_support["research_sampling"] = dict(raw["research_sampling"])
    bad_support["research_sampling"]["service_outputs_within_declared_support"] = False
    with pytest.raises(ValueError, match="service_outputs_within_declared_support"):
        ResearchConfig.model_validate(bad_support)
