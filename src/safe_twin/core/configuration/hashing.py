"""Reproducibility SHA-256 hashing utilities for SAFE-TWIN configurations.

Preserves the three-stage reproducibility model:
1. core_config_sha256 (implemented for EffectiveConfig)
2. test_set_sha256 (deferred until Phase 8 frozen benchmark dataset)
3. final_config_sha256 (deferred until Phase 8 frozen benchmark dataset)
"""

from __future__ import annotations

import hashlib

from safe_twin.contracts.configuration import EffectiveConfig, ReproducibilityHashes
from safe_twin.core.configuration.serialization import canonicalize_effective_config

__all__ = [
    "attach_core_config_hash",
    "compute_core_config_sha256",
    "compute_final_config_sha256",
    "compute_test_set_sha256",
]


def compute_core_config_sha256(config: EffectiveConfig) -> str:
    """Compute deterministic SHA-256 digest of canonical EffectiveConfig bytes."""
    canonical_bytes = canonicalize_effective_config(config)
    return hashlib.sha256(canonical_bytes).hexdigest()


def attach_core_config_hash(config: EffectiveConfig) -> EffectiveConfig:
    """Return EffectiveConfig copy with core_config_sha256 set (test/final remain None)."""
    digest = compute_core_config_sha256(config)
    hashes = ReproducibilityHashes(
        core_config_sha256=digest,
        test_set_sha256=None,
        final_config_sha256=None,
    )
    return config.model_copy(update={"hashes": hashes})


def compute_test_set_sha256() -> str:
    """Compute frozen test-set hash (deferred to Phase 8 benchmark freeze)."""
    raise NotImplementedError("test_set_sha256 is unavailable until Phase 8 benchmark freeze")


def compute_final_config_sha256() -> str:
    """Compute final benchmark configuration hash (deferred to Phase 8 benchmark freeze)."""
    raise NotImplementedError("final_config_sha256 is unavailable until Phase 8 benchmark freeze")
