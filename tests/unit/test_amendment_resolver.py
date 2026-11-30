"""Tests for deterministic research amendment resolution with bound provenance (F03)."""

from pathlib import Path

import pytest

from safe_twin.core.configuration.errors import ConfigurationValidationError
from safe_twin_research.configuration import (
    AmendmentChange,
    AmendmentSpec,
    AmendmentStatus,
    ApprovalEvidence,
    ResearchConfig,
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
        approved_by="research-lead-fixture",
    )


@pytest.mark.unit
def test_canonical_ground_truth_and_a001_remain_unapplied(repo_root: Path) -> None:
    """A001 (proposed_not_accepted) must remain unapplied and effective_version stay 0.2.2."""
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
def test_yaml_accepted_without_approval_evidence_remains_unapplied(repo_root: Path) -> None:
    """YAML status='accepted' alone without bound ApprovalEvidence must fail closed."""
    base, a001 = _load_canonical(repo_root)
    tampered_accepted = a001.model_copy(update={"status": AmendmentStatus.ACCEPTED})
    resolved = resolve_amendments(base, [tampered_accepted])
    assert resolved.audit.applied_amendment_ids == ()
    assert resolved.audit.unapplied_amendment_ids == ("A001",)
    assert ("A001", "missing_approval_evidence") in resolved.audit.reasons
    assert resolved.effective_research_config.effective_version == "0.2.2"


@pytest.mark.unit
def test_accepted_amendment_applies_only_with_bound_approval_and_preserves_provenance(
    repo_root: Path,
) -> None:
    """Bound ApprovalEvidence applies amendment and preserves historical active_amendment_ids."""
    base, a001 = _load_canonical(repo_root)
    base_with_history = base.model_copy(
        update={
            "amendment_metadata": base.amendment_metadata.model_copy(
                update={"active_amendment_ids": ("A000",)}
            )
        }
    )
    accepted = a001.model_copy(update={"status": AmendmentStatus.ACCEPTED})
    approval = _make_approval(base_with_history, accepted)

    resolved = resolve_amendments(base_with_history, [accepted], approvals=[approval])
    assert resolved.audit.applied_amendment_ids == ("A001",)
    assert resolved.effective_research_config.effective_version == "0.2.3-proposed"
    assert resolved.effective_research_config.amendment_metadata.active_amendment_ids == (
        "A000",
        "A001",
    )
    assert resolved.base_config.effective_version == "0.2.2"


@pytest.mark.unit
def test_modified_amendment_content_invalidates_approval(repo_root: Path) -> None:
    """Changing amendment payload after approval invalidates approval_digest binding."""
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
def test_incorrect_base_digest_or_version_or_missing_gate_rejected(repo_root: Path) -> None:
    """Mismatched base_config_digest, base_version, or unsatisfied gate are rejected."""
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
def test_rejected_and_proposed_amendments_remain_unapplied(repo_root: Path) -> None:
    """PROPOSED and REJECTED amendments never apply even if ApprovalEvidence is passed."""
    base, a001 = _load_canonical(repo_root)
    for status in (AmendmentStatus.PROPOSED, AmendmentStatus.REJECTED):
        cand = a001.model_copy(update={"status": status})
        apr = _make_approval(base, cand)
        res = resolve_amendments(base, [cand], approvals=[apr])
        assert res.audit.applied_amendment_ids == ()
        assert res.effective_research_config.effective_version == "0.2.2"


@pytest.mark.unit
def test_ambiguous_multi_amendment_and_conflicts_and_duplicates_rejected(repo_root: Path) -> None:
    """Duplicate IDs, ambiguous multi-amendment composition, and conflicts are rejected."""
    base, a001 = _load_canonical(repo_root)
    with pytest.raises(ConfigurationValidationError, match="Duplicate amendment"):
        resolve_amendments(base, [a001, a001])

    a1 = a001.model_copy(update={"status": AmendmentStatus.ACCEPTED})
    a2 = AmendmentSpec(
        amendment_id="A002",
        status=AmendmentStatus.ACCEPTED,
        target_base_version="0.2.2",
        resulting_version="0.2.4-proposed",
        required_validation_gate="pending_prompt_2_mode_b",
        rationale="Second disjoint amendment",
        changes=(AmendmentChange(path="computational_budgets.max_f0_ms", new_value=400.0),),
    )
    apr1 = _make_approval(base, a1)
    apr2 = _make_approval(base, a2)

    with pytest.raises(ConfigurationValidationError, match="Ambiguous multi-amendment"):
        resolve_amendments(base, [a1, a2], approvals=[apr1, apr2])

    a2_conflict = a1.model_copy(update={"amendment_id": "A002"})
    with pytest.raises(ConfigurationValidationError, match="Conflicting amendments"):
        resolve_amendments(
            base,
            [a1, a2_conflict],
            approvals=[apr1, _make_approval(base, a2_conflict)],
            allow_multi_amendment=True,
        )


@pytest.mark.unit
def test_unauthorized_paths_rejected(repo_root: Path) -> None:
    """Unauthorized amendment paths are rejected."""
    base, _ = _load_canonical(repo_root)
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
