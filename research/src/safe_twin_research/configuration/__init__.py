"""Restricted research configuration management for SAFE-TWIN."""

from safe_twin_research.configuration.amendment_resolver import (
    AUTHORIZED_AMENDMENT_PATHS,
    assess_amendment_hypothetical,
    compute_amendment_sha256,
    compute_research_config_sha256,
    resolve_amendments,
)
from safe_twin_research.configuration.loader import load_amendment_file, load_research_config
from safe_twin_research.configuration.projection import project_to_effective_config
from safe_twin_research.configuration.schemas import (
    AmendmentChange,
    AmendmentResolutionAudit,
    AmendmentSpec,
    AmendmentStatus,
    ApprovalEvidence,
    BenchmarkFreezeMetadata,
    HypotheticalAmendmentAssessment,
    ResearchAmendmentMetadata,
    ResearchConfig,
    ResearchSamplingConfig,
    ResolvedResearchState,
)

__all__ = [
    "AUTHORIZED_AMENDMENT_PATHS",
    "AmendmentChange",
    "AmendmentResolutionAudit",
    "AmendmentSpec",
    "AmendmentStatus",
    "ApprovalEvidence",
    "BenchmarkFreezeMetadata",
    "HypotheticalAmendmentAssessment",
    "ResearchAmendmentMetadata",
    "ResearchConfig",
    "ResearchSamplingConfig",
    "ResolvedResearchState",
    "assess_amendment_hypothetical",
    "compute_amendment_sha256",
    "compute_research_config_sha256",
    "load_amendment_file",
    "load_research_config",
    "project_to_effective_config",
    "resolve_amendments",
]
