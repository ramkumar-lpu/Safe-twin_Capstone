"""Typed exceptions for Phase 3B research-only synthetic scenario generation."""

from __future__ import annotations

__all__ = [
    "DuplicateCandidateError",
    "IntakeValidationError",
    "PoolBudgetError",
    "ReleaseBindingError",
    "ScenarioGenerationError",
    "StreamExhaustionError",
]


class ScenarioGenerationError(ValueError):
    """Base error for Phase 3B synthetic scenario generation failures."""


class StreamExhaustionError(ScenarioGenerationError):
    """Raised before hashing when a deterministic counter stream exceeds 4096 words."""


class ReleaseBindingError(ScenarioGenerationError):
    """Raised when release bindings, runtime, lock, profile, or config digests mismatch."""


class IntakeValidationError(ScenarioGenerationError):
    """Raised when bounded JSON or primitive intake violates v0.3 §9.1 preflight limits."""


class PoolBudgetError(ScenarioGenerationError):
    """Raised when record, JSONL pool, or manifest byte limits are exceeded."""


class DuplicateCandidateError(ScenarioGenerationError):
    """Raised when a duplicate scenario_id or environment_id occurs in a generated pool."""
