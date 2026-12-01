"""Trusted application-controlled release boundary for Phase 3B (v0.3).

Threat model:
    This module enforces a trusted application-controlled release boundary against
    untrusted caller/request payloads, counterfeit release records, unchecked Pydantic
    models, post-authorization context tampering, and tampered profile/lock/config
    files. Python-level controls are NOT a sandbox against arbitrary hostile code
    executing inside the same trusted Python process.
"""

from __future__ import annotations

import hashlib
import math
import os
import platform
import stat
from pathlib import Path
from typing import Literal, NamedTuple

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from safe_twin.contracts._common import HEX64_PATTERN
from safe_twin.contracts.configuration import (
    ComputeBudgetConfig,
    EffectiveConfig,
    EnvironmentModelConfig,
    FidelitySettingsConfig,
    PolicyReferenceConfig,
    ReproducibilityConfig,
    ReproducibilityHashes,
    UncertaintySettingsConfig,
    UnresolvedRequirementNotice,
)
from safe_twin.core.configuration.hashing import compute_core_config_sha256
from safe_twin.core.configuration.loader import load_yaml_file
from safe_twin_research.configuration.loader import load_research_config
from safe_twin_research.configuration.projection import project_to_effective_config
from safe_twin_research.scenarios.errors import IntakeValidationError, ReleaseBindingError
from safe_twin_research.scenarios.intake import preflight_primitive_record

__all__ = [
    "APPROVED_APPROVAL_STATUS",
    "APPROVED_CANDIDATE_COUNT",
    "APPROVED_CHECKPOINT",
    "APPROVED_EFFECTIVE_CONFIG_SHA256",
    "APPROVED_GENERATOR_VERSION",
    "APPROVED_LOCK_SHA256",
    "APPROVED_PROFILE_PATH",
    "APPROVED_PROFILE_SHA256",
    "APPROVED_PUBLIC_SEED",
    "APPROVED_PYTHON_IMPLEMENTATION",
    "APPROVED_PYTHON_VERSION",
    "GeneratorProfileConfig",
    "Phase3BReleaseRecord",
    "TrustedReleaseContext",
    "VerifiedReleaseSnapshot",
    "authorize_phase_3b_release",
    "load_release_record",
    "verify_checked_release_context",
    "verify_release_bindings",
]

# Authoritative trusted release facts (independent of caller/request inputs).
APPROVED_CHECKPOINT: str = "64460759b952a00ac271fddcec1f9de928ae38e6"
APPROVED_GENERATOR_VERSION: Literal["safe-twin-phase-3b-generator-v0.3"] = (
    "safe-twin-phase-3b-generator-v0.3"
)
APPROVED_PROFILE_PATH: str = "docs/SAFE_TWIN_PHASE_3A_R1_GENERATOR_SPEC_v0.3.md"
APPROVED_PROFILE_SHA256: str = "89c11031a3bbc818312b43dc82dd55287a759d318b0ec31629780e3a48e0073c"
APPROVED_EFFECTIVE_CONFIG_SHA256: str = (
    "24f8e8e5fe27fe28a32b3da9a070cf353ab65947c7ed65797951cd9b67c9b11a"
)
APPROVED_LOCK_SHA256: str = "463e5da0b1b95afa153597a838c415ce573cd063164a0214966aeb9b21d070a1"
APPROVED_PYTHON_IMPLEMENTATION: Literal["CPython"] = "CPython"
APPROVED_PYTHON_VERSION: Literal["3.11.18"] = "3.11.18"
APPROVED_PUBLIC_SEED: int = 42
APPROVED_CANDIDATE_COUNT: int = 1000
APPROVED_APPROVAL_STATUS: Literal["APPROVED_FOR_PHASE_3B_ONLY"] = "APPROVED_FOR_PHASE_3B_ONLY"

_MAX_RELEASE_ARTIFACT_BYTES: int = 4 * 1024 * 1024  # 4 MiB cap for profile/lock reads
_MAX_UNRESOLVED_REQS: int = 64
_MAX_ACTION_CATS: int = 16
_MAX_EFFECTIVE_SEED: int = (1 << 31) - 1
_ALLOWED_REQ_STATUSES: frozenset[str] = frozenset(
    {"provisional", "pending_validation", "unavailable"}
)
_AUTHORIZATION_TOKEN: object = object()


class VerifiedReleaseSnapshot(NamedTuple):
    """Immutable primitive snapshot verified and consumed identically by generation/manifest."""

    foundation_checkpoint: str
    generator_version: str
    profile_path: str
    profile_sha256: str
    effective_config_sha256: str
    lock_sha256: str
    python_implementation: str
    python_version: str
    public_seed: int
    candidate_count: int
    approval_status: str


class Phase3BReleaseRecord(BaseModel):
    """Externally approved release bindings for Phase 3B public generator."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    foundation_checkpoint: str = Field(..., pattern=r"^[a-f0-9]{40}$")
    generator_version: Literal["safe-twin-phase-3b-generator-v0.3"]
    profile_path: str = Field(..., min_length=1, max_length=256)
    profile_sha256: str = Field(..., pattern=HEX64_PATTERN)
    effective_config_sha256: str = Field(..., pattern=HEX64_PATTERN)
    lock_sha256: str = Field(..., pattern=HEX64_PATTERN)
    python_implementation: Literal["CPython"]
    python_version: Literal["3.11.18"]
    public_seed: int = Field(..., ge=0, le=(1 << 64) - 1)
    candidate_count: int = Field(..., ge=1, le=APPROVED_CANDIDATE_COUNT)
    approval_status: Literal["APPROVED_FOR_PHASE_3B_ONLY"]

    @field_validator("public_seed", "candidate_count", mode="before")
    @classmethod
    def _reject_bool_ints(cls, value: object) -> object:
        if type(value) is not int:
            raise ValueError("Exact integer required for release-record field")
        return value


class GeneratorProfileConfig(BaseModel):
    """Validated public generator profile configuration."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    generator_version: Literal["safe-twin-phase-3b-generator-v0.3"] = APPROVED_GENERATOR_VERSION
    foundation_checkpoint: str = Field(default=APPROVED_CHECKPOINT, pattern=r"^[a-f0-9]{40}$")
    public_seed: int = Field(default=APPROVED_PUBLIC_SEED, ge=0, le=(1 << 64) - 1)
    candidate_count: int = Field(
        default=APPROVED_CANDIDATE_COUNT, ge=1, le=APPROVED_CANDIDATE_COUNT
    )
    profile_sha256: str = Field(..., pattern=HEX64_PATTERN)
    effective_config_sha256: str = Field(..., pattern=HEX64_PATTERN)
    lock_sha256: str = Field(..., pattern=HEX64_PATTERN)

    @field_validator("public_seed", "candidate_count", mode="before")
    @classmethod
    def _reject_bool_ints(cls, value: object) -> object:
        if type(value) is not int:
            raise ValueError("Exact integer required for profile field")
        return value


class TrustedReleaseContext:
    """Checked release context storing an immutable VerifiedReleaseSnapshot."""

    __slots__ = ("_snapshot", "_token")

    def __init__(
        self,
        *,
        token: object,
        snapshot: VerifiedReleaseSnapshot,
    ) -> None:
        if token is not _AUTHORIZATION_TOKEN:
            raise ReleaseBindingError(
                "TrustedReleaseContext must be constructed via authorize_phase_3b_release()"
            )
        if type(snapshot) is not VerifiedReleaseSnapshot:
            raise ReleaseBindingError("snapshot must be a VerifiedReleaseSnapshot")
        self._token = token
        self._snapshot = snapshot

    @property
    def snapshot(self) -> VerifiedReleaseSnapshot:
        """Return the immutable VerifiedReleaseSnapshot."""
        return self._snapshot


def _read_contained_raw_bytes(rel_path: Path, allowed_root: Path) -> bytes:
    """Read raw bytes via descriptor-relative O_DIRECTORY | O_NOFOLLOW | O_NONBLOCK traversal."""
    if not isinstance(allowed_root, Path) or not allowed_root.is_absolute():
        raise ReleaseBindingError("allowed_root must be an absolute pathlib.Path")
    if ".." in allowed_root.parts or not isinstance(rel_path, Path) or rel_path.is_absolute():
        raise ReleaseBindingError("Invalid relative release artifact path")
    parts = tuple(p for p in rel_path.parts if p not in ("", "."))
    if not parts or any(p == ".." for p in parts):
        raise ReleaseBindingError(f"Invalid traversal in release artifact path '{rel_path}'")

    o_dir = getattr(os, "O_DIRECTORY", None)
    o_nofollow = getattr(os, "O_NOFOLLOW", None)
    o_nonblock = getattr(os, "O_NONBLOCK", None)
    supports_dir_fd: set[object] = getattr(os, "supports_dir_fd", set())
    if o_dir is None or o_nofollow is None or o_nonblock is None or os.open not in supports_dir_fd:
        raise ReleaseBindingError("Platform lacks dir_fd descriptor containment support")

    try:
        cur_fd = os.open(allowed_root.anchor, os.O_RDONLY | o_dir)
    except OSError as exc:
        raise ReleaseBindingError(f"Unable to open filesystem anchor: {exc}") from exc

    try:
        for root_part in allowed_root.parts[1:]:
            if root_part in ("", "."):
                continue
            try:
                next_fd = os.open(root_part, os.O_RDONLY | o_dir | o_nofollow, dir_fd=cur_fd)
            except OSError as exc:
                raise ReleaseBindingError(
                    f"Untrusted or symlinked root ancestor '{root_part}': {exc}"
                ) from exc
            os.close(cur_fd)
            cur_fd = next_fd

        for parent_part in parts[:-1]:
            try:
                next_fd = os.open(parent_part, os.O_RDONLY | o_dir | o_nofollow, dir_fd=cur_fd)
            except OSError as exc:
                raise ReleaseBindingError(
                    f"Symlink or invalid directory '{parent_part}' in release artifact path: {exc}"
                ) from exc
            os.close(cur_fd)
            cur_fd = next_fd

        try:
            file_fd = os.open(parts[-1], os.O_RDONLY | o_nofollow | o_nonblock, dir_fd=cur_fd)
        except OSError as exc:
            raise ReleaseBindingError(f"Cannot open release artifact '{rel_path}': {exc}") from exc
    finally:
        os.close(cur_fd)

    try:
        if not stat.S_ISREG(os.fstat(file_fd).st_mode):
            raise ReleaseBindingError(f"Release artifact '{rel_path}' is not a regular file")
        handle = os.fdopen(file_fd, "rb")
    except Exception as exc:
        if isinstance(exc, ReleaseBindingError):
            os.close(file_fd)
            raise
        os.close(file_fd)
        raise ReleaseBindingError(f"Failed to wrap release artifact descriptor: {exc}") from exc

    try:
        with handle:
            data = handle.read(_MAX_RELEASE_ARTIFACT_BYTES + 1)
    except OSError as exc:
        raise ReleaseBindingError(f"Failed reading release artifact '{rel_path}': {exc}") from exc

    if len(data) > _MAX_RELEASE_ARTIFACT_BYTES:
        raise ReleaseBindingError(f"Release artifact '{rel_path}' exceeds 4 MiB limit")
    return data


def _check_utf8_str(val: object, name: str, max_bytes: int, *, allow_empty: bool = False) -> str:
    if type(val) is not str:
        raise ReleaseBindingError(f"{name} must be an exact str")
    if not allow_empty and not val:
        raise ReleaseBindingError(f"{name} must be non-empty")
    if len(val) > max_bytes:
        raise ReleaseBindingError(f"{name} exceeds {max_bytes} byte limit")
    try:
        encoded_len = len(val.encode("utf-8"))
    except UnicodeEncodeError as exc:
        raise ReleaseBindingError(f"{name} contains invalid Unicode: {exc}") from exc
    if encoded_len > max_bytes:
        raise ReleaseBindingError(f"{name} UTF-8 length ({encoded_len}) exceeds {max_bytes} bytes")
    return val


def _project_and_validate_effective_config(effective_config: object) -> EffectiveConfig:
    """Field-by-field bounded projection and primitive preflight WITHOUT model_dump()."""
    if type(effective_config) is not EffectiveConfig:
        raise ReleaseBindingError("effective_config must be an exact EffectiveConfig instance")

    em = effective_config.environment_model
    fs = effective_config.fidelity_settings
    cb = effective_config.computational_budgets
    sp = effective_config.safety_policy
    us = effective_config.uncertainty_settings
    rp = effective_config.reproducibility
    cats = effective_config.supported_action_categories
    reqs = effective_config.unresolved_requirements
    hashes = effective_config.hashes

    _check_utf8_str(effective_config.schema_version, "effective_config.schema_version", 16)
    _check_utf8_str(effective_config.config_version, "effective_config.config_version", 64)
    if type(effective_config.is_production_eligible) is not bool:
        raise ReleaseBindingError("effective_config.is_production_eligible must be bool")

    if (
        type(em) is not EnvironmentModelConfig
        or type(fs) is not FidelitySettingsConfig
        or type(cb) is not ComputeBudgetConfig
        or type(sp) is not PolicyReferenceConfig
        or type(us) is not UncertaintySettingsConfig
        or type(rp) is not ReproducibilityConfig
        or type(cats) is not tuple
        or type(reqs) is not tuple
    ):
        raise ReleaseBindingError("effective_config contains invalid or unchecked nested types")
    if len(cats) > _MAX_ACTION_CATS or len(reqs) > _MAX_UNRESOLVED_REQS:
        raise ReleaseBindingError("effective_config collection cardinality exceeds bounds")

    _check_utf8_str(em.model_type, "effective_config.environment_model.model_type", 128)
    if type(em.is_synthetic) is not bool or type(em.declared_support_enforced) is not bool:
        raise ReleaseBindingError("effective_config.environment_model has invalid bool types")

    if type(fs.enabled_tiers) is not tuple or not (1 <= len(fs.enabled_tiers) <= 8):
        raise ReleaseBindingError(
            "effective_config.fidelity_settings.enabled_tiers must be a bounded tuple"
        )
    tier_list = [
        _check_utf8_str(tier, "effective_config.fidelity_settings.tier", 16)
        for tier in fs.enabled_tiers
    ]
    for mode_name, mode_val in (
        ("f0_mode", fs.f0_mode),
        ("f1_mode", fs.f1_mode),
        ("f2_mode", fs.f2_mode),
    ):
        _check_utf8_str(mode_val, f"effective_config.fidelity_settings.{mode_name}", 128)

    _check_utf8_str(sp.policy_bundle_id, "effective_config.safety_policy.policy_bundle_id", 128)
    _check_utf8_str(sp.policy_version, "effective_config.safety_policy.policy_version", 64)
    if type(sp.fail_closed_default) is not bool:
        raise ReleaseBindingError("effective_config.safety_policy.fail_closed_default must be bool")

    _check_utf8_str(
        us.estimator_interface, "effective_config.uncertainty_settings.estimator_interface", 128
    )
    _check_utf8_str(
        us.candidate_method, "effective_config.uncertainty_settings.candidate_method", 128
    )
    _check_utf8_str(
        us.calibration_status, "effective_config.uncertainty_settings.calibration_status", 64
    )

    for name, fval in (
        ("max_f0_ms", cb.max_f0_ms),
        ("max_f1_ms", cb.max_f1_ms),
        ("max_f2_ms", cb.max_f2_ms),
        ("max_total_budget_units", cb.max_total_budget_units),
    ):
        if type(fval) is not float or not math.isfinite(fval):
            raise ReleaseBindingError(f"effective_config.{name} must be finite float")

    if (
        type(rp.random_seed) is not int
        or not (0 <= rp.random_seed <= _MAX_EFFECTIVE_SEED)
        or type(rp.deterministic_mode) is not bool
    ):
        raise ReleaseBindingError("effective_config.reproducibility has invalid scalar values")

    cat_list = [
        _check_utf8_str(cat, "effective_config.supported_action_categories", 64) for cat in cats
    ]

    req_list: list[dict[str, object]] = []
    for req in reqs:
        if type(req) is not UnresolvedRequirementNotice:
            raise ReleaseBindingError("effective_config contains unchecked requirement notice")
        req_key = _check_utf8_str(req.key, "effective_config.requirement.key", 256)
        req_status = _check_utf8_str(req.status, "effective_config.requirement.status", 64)
        if req_status not in _ALLOWED_REQ_STATUSES:
            raise ReleaseBindingError(
                f"effective_config.requirement.status '{req_status}' is not allowed"
            )
        req_notes = _check_utf8_str(
            req.notes, "effective_config.requirement.notes", 1024, allow_empty=True
        )
        req_list.append({"key": req_key, "status": req_status, "notes": req_notes})

    hashes_dict: dict[str, object] | None = None
    if hashes is not None:
        if type(hashes) is not ReproducibilityHashes:
            raise ReleaseBindingError(
                "effective_config.hashes must be ReproducibilityHashes or None"
            )
        core_sha = _check_utf8_str(hashes.core_config_sha256, "hashes.core_config_sha256", 64)
        if len(core_sha) != 64:
            raise ReleaseBindingError("effective_config.hashes.core_config_sha256 invalid")
        for opt_hash in (hashes.test_set_sha256, hashes.final_config_sha256):
            if opt_hash is not None:
                checked_opt = _check_utf8_str(opt_hash, "hashes.optional_hash", 64)
                if len(checked_opt) != 64:
                    raise ReleaseBindingError("effective_config.hashes optional hash invalid")
        hashes_dict = {
            "core_config_sha256": core_sha,
            "test_set_sha256": hashes.test_set_sha256,
            "final_config_sha256": hashes.final_config_sha256,
        }

    preflight_tree: dict[str, object] = {
        "schema_version": effective_config.schema_version,
        "config_version": effective_config.config_version,
        "environment_model": {
            "model_type": em.model_type,
            "is_synthetic": em.is_synthetic,
            "declared_support_enforced": em.declared_support_enforced,
        },
        "supported_action_categories": cat_list,
        "fidelity_settings": {
            "enabled_tiers": tier_list,
            "f0_mode": fs.f0_mode,
            "f1_mode": fs.f1_mode,
            "f2_mode": fs.f2_mode,
        },
        "computational_budgets": {
            "max_f0_ms": cb.max_f0_ms,
            "max_f1_ms": cb.max_f1_ms,
            "max_f2_ms": cb.max_f2_ms,
            "max_total_budget_units": cb.max_total_budget_units,
        },
        "safety_policy": {
            "policy_bundle_id": sp.policy_bundle_id,
            "policy_version": sp.policy_version,
            "fail_closed_default": sp.fail_closed_default,
        },
        "uncertainty_settings": {
            "estimator_interface": us.estimator_interface,
            "candidate_method": us.candidate_method,
            "calibration_status": us.calibration_status,
        },
        "reproducibility": {
            "random_seed": rp.random_seed,
            "deterministic_mode": rp.deterministic_mode,
        },
        "unresolved_requirements": req_list,
        "is_production_eligible": effective_config.is_production_eligible,
        "hashes": hashes_dict,
    }
    try:
        preflight_primitive_record(preflight_tree)
    except IntakeValidationError as exc:
        raise ReleaseBindingError(f"EffectiveConfig primitive preflight failed: {exc}") from exc

    # Deliberately reconstruct required strict tuples after bounded primitive preflight.
    projected: dict[str, object] = {
        **preflight_tree,
        "supported_action_categories": tuple(cat_list),
        "fidelity_settings": {
            **preflight_tree["fidelity_settings"],  # type: ignore[dict-item]
            "enabled_tiers": tuple(tier_list),
        },
        "unresolved_requirements": tuple(req_list),
    }
    try:
        return EffectiveConfig.model_validate(projected)
    except ValidationError as exc:
        raise ReleaseBindingError(
            f"EffectiveConfig failed strict bounded validation: {exc}"
        ) from exc


def load_release_record(record_path: Path, allowed_root: Path) -> Phase3BReleaseRecord:
    """Load and strictly validate a Phase3BReleaseRecord via trusted-root YAML loader."""
    raw = load_yaml_file(record_path, allowed_root)
    try:
        return Phase3BReleaseRecord.model_validate(raw)
    except ValidationError as exc:
        raise ReleaseBindingError(f"Invalid Phase 3B release record: {exc}") from exc


def verify_release_bindings(
    *,
    release_record: Phase3BReleaseRecord,
    profile: GeneratorProfileConfig,
    effective_config: EffectiveConfig,
    profile_bytes: bytes,
    lock_bytes: bytes,
) -> VerifiedReleaseSnapshot:
    """Verify runtime, lock, profile, EffectiveConfig, and bindings; return immutable snapshot."""
    if type(release_record) is not Phase3BReleaseRecord:
        raise ReleaseBindingError("release_record must be an exact Phase3BReleaseRecord instance")
    if type(profile) is not GeneratorProfileConfig:
        raise ReleaseBindingError("profile must be an exact GeneratorProfileConfig instance")
    if type(profile_bytes) is not bytes or type(lock_bytes) is not bytes:
        raise ReleaseBindingError("profile_bytes and lock_bytes must be exact bytes")

    try:
        validated_record = Phase3BReleaseRecord.model_validate(
            {
                "foundation_checkpoint": release_record.foundation_checkpoint,
                "generator_version": release_record.generator_version,
                "profile_path": release_record.profile_path,
                "profile_sha256": release_record.profile_sha256,
                "effective_config_sha256": release_record.effective_config_sha256,
                "lock_sha256": release_record.lock_sha256,
                "python_implementation": release_record.python_implementation,
                "python_version": release_record.python_version,
                "public_seed": release_record.public_seed,
                "candidate_count": release_record.candidate_count,
                "approval_status": release_record.approval_status,
            }
        )
        validated_profile = GeneratorProfileConfig.model_validate(
            {
                "generator_version": profile.generator_version,
                "foundation_checkpoint": profile.foundation_checkpoint,
                "public_seed": profile.public_seed,
                "candidate_count": profile.candidate_count,
                "profile_sha256": profile.profile_sha256,
                "effective_config_sha256": profile.effective_config_sha256,
                "lock_sha256": profile.lock_sha256,
            }
        )
    except ValidationError as exc:
        raise ReleaseBindingError(f"Unchecked or invalid release/profile object: {exc}") from exc

    validated_cfg = _project_and_validate_effective_config(effective_config)

    if validated_record.foundation_checkpoint != APPROVED_CHECKPOINT:
        raise ReleaseBindingError("foundation_checkpoint does not match approved checkpoint")
    if validated_record.generator_version != APPROVED_GENERATOR_VERSION:
        raise ReleaseBindingError("generator_version does not match approved release")
    if validated_record.profile_path != APPROVED_PROFILE_PATH:
        raise ReleaseBindingError("profile_path does not match approved specification path")
    if validated_record.profile_sha256 != APPROVED_PROFILE_SHA256:
        raise ReleaseBindingError("release_record.profile_sha256 does not match approved digest")
    if validated_record.effective_config_sha256 != APPROVED_EFFECTIVE_CONFIG_SHA256:
        raise ReleaseBindingError(
            "release_record.effective_config_sha256 does not match approved digest"
        )
    if validated_record.lock_sha256 != APPROVED_LOCK_SHA256:
        raise ReleaseBindingError("release_record.lock_sha256 does not match approved digest")
    if validated_record.public_seed != APPROVED_PUBLIC_SEED:
        raise ReleaseBindingError("public_seed does not match approved seed 42")
    if validated_record.candidate_count != APPROVED_CANDIDATE_COUNT:
        raise ReleaseBindingError("candidate_count must be exactly 1000 for approved release")
    if validated_record.approval_status != APPROVED_APPROVAL_STATUS:
        raise ReleaseBindingError("approval_status does not match APPROVED_FOR_PHASE_3B_ONLY")

    py_impl = platform.python_implementation()
    py_ver = platform.python_version()
    if py_impl != APPROVED_PYTHON_IMPLEMENTATION or py_ver != APPROVED_PYTHON_VERSION:
        raise ReleaseBindingError(
            f"Runtime mismatch: expected {APPROVED_PYTHON_IMPLEMENTATION} "
            f"{APPROVED_PYTHON_VERSION}, got {py_impl} {py_ver}"
        )

    if validated_cfg.config_version != "0.2.2":
        raise ReleaseBindingError(
            f"EffectiveConfig version must be '0.2.2', got '{validated_cfg.config_version}'"
        )
    if validated_cfg.is_production_eligible is not False:
        raise ReleaseBindingError("Research EffectiveConfig must have is_production_eligible=False")
    if not validated_cfg.reproducibility.deterministic_mode:
        raise ReleaseBindingError("EffectiveConfig must enforce deterministic_mode=True")
    if validated_cfg.reproducibility.random_seed != APPROVED_PUBLIC_SEED:
        raise ReleaseBindingError("EffectiveConfig random_seed does not match approved seed 42")

    actual_profile_sha = hashlib.sha256(profile_bytes).hexdigest()
    if actual_profile_sha != APPROVED_PROFILE_SHA256:
        raise ReleaseBindingError(
            f"Profile SHA-256 mismatch: expected {APPROVED_PROFILE_SHA256}, "
            f"got {actual_profile_sha}"
        )

    actual_lock_sha = hashlib.sha256(lock_bytes).hexdigest()
    if actual_lock_sha != APPROVED_LOCK_SHA256:
        raise ReleaseBindingError(
            f"Lockfile SHA-256 mismatch: expected {APPROVED_LOCK_SHA256}, got {actual_lock_sha}"
        )

    actual_cfg_sha = compute_core_config_sha256(validated_cfg)
    if actual_cfg_sha != APPROVED_EFFECTIVE_CONFIG_SHA256:
        raise ReleaseBindingError(
            f"EffectiveConfig SHA-256 mismatch: expected {APPROVED_EFFECTIVE_CONFIG_SHA256}, "
            f"got {actual_cfg_sha}"
        )

    if (
        validated_profile.foundation_checkpoint != APPROVED_CHECKPOINT
        or validated_profile.generator_version != APPROVED_GENERATOR_VERSION
        or validated_profile.public_seed != APPROVED_PUBLIC_SEED
        or validated_profile.candidate_count != APPROVED_CANDIDATE_COUNT
        or validated_profile.profile_sha256 != APPROVED_PROFILE_SHA256
        or validated_profile.effective_config_sha256 != APPROVED_EFFECTIVE_CONFIG_SHA256
        or validated_profile.lock_sha256 != APPROVED_LOCK_SHA256
    ):
        raise ReleaseBindingError("GeneratorProfileConfig does not match approved release facts")

    return VerifiedReleaseSnapshot(
        foundation_checkpoint=validated_record.foundation_checkpoint,
        generator_version=validated_record.generator_version,
        profile_path=validated_record.profile_path,
        profile_sha256=validated_record.profile_sha256,
        effective_config_sha256=validated_record.effective_config_sha256,
        lock_sha256=validated_record.lock_sha256,
        python_implementation=validated_record.python_implementation,
        python_version=validated_record.python_version,
        public_seed=validated_record.public_seed,
        candidate_count=validated_record.candidate_count,
        approval_status=validated_record.approval_status,
    )


def authorize_phase_3b_release(
    workspace_root: Path,
    *,
    effective_config: EffectiveConfig | None = None,
) -> TrustedReleaseContext:
    """Load, verify, and return a TrustedReleaseContext wrapping an immutable snapshot."""
    if not isinstance(workspace_root, Path) or not workspace_root.is_absolute():
        raise ReleaseBindingError("workspace_root must be an absolute pathlib.Path")

    cfg_root = workspace_root / "research" / "config"
    release_record = load_release_record(cfg_root / "phase_3b_release_record.yaml", cfg_root)
    if effective_config is None:
        research_cfg = load_research_config(cfg_root / "ground_truth.yaml", cfg_root)
        effective_cfg = project_to_effective_config(research_cfg)
    else:
        effective_cfg = effective_config

    profile_bytes = _read_contained_raw_bytes(Path(APPROVED_PROFILE_PATH), workspace_root)
    lock_bytes = _read_contained_raw_bytes(Path("uv.lock"), workspace_root)

    profile = GeneratorProfileConfig(
        generator_version=APPROVED_GENERATOR_VERSION,
        foundation_checkpoint=APPROVED_CHECKPOINT,
        public_seed=APPROVED_PUBLIC_SEED,
        candidate_count=APPROVED_CANDIDATE_COUNT,
        profile_sha256=APPROVED_PROFILE_SHA256,
        effective_config_sha256=APPROVED_EFFECTIVE_CONFIG_SHA256,
        lock_sha256=APPROVED_LOCK_SHA256,
    )
    snapshot = verify_release_bindings(
        release_record=release_record,
        profile=profile,
        effective_config=effective_cfg,
        profile_bytes=profile_bytes,
        lock_bytes=lock_bytes,
    )
    return TrustedReleaseContext(token=_AUTHORIZATION_TOKEN, snapshot=snapshot)


def _validate_snapshot_exact_types_and_values(snap: object) -> VerifiedReleaseSnapshot:
    """Enforce exact runtime member types (str/int) BEFORE equality checks against authority."""
    if type(snap) is not VerifiedReleaseSnapshot:
        raise ReleaseBindingError("TrustedReleaseContext snapshot is invalid or replaced")

    str_fields: tuple[tuple[str, object, str], ...] = (
        ("foundation_checkpoint", snap.foundation_checkpoint, APPROVED_CHECKPOINT),
        ("generator_version", snap.generator_version, APPROVED_GENERATOR_VERSION),
        ("profile_path", snap.profile_path, APPROVED_PROFILE_PATH),
        ("profile_sha256", snap.profile_sha256, APPROVED_PROFILE_SHA256),
        ("effective_config_sha256", snap.effective_config_sha256, APPROVED_EFFECTIVE_CONFIG_SHA256),
        ("lock_sha256", snap.lock_sha256, APPROVED_LOCK_SHA256),
        ("python_implementation", snap.python_implementation, APPROVED_PYTHON_IMPLEMENTATION),
        ("python_version", snap.python_version, APPROVED_PYTHON_VERSION),
        ("approval_status", snap.approval_status, APPROVED_APPROVAL_STATUS),
    )
    for field_name, actual, expected in str_fields:
        if type(actual) is not str or actual != expected:
            raise ReleaseBindingError(
                f"Snapshot field '{field_name}' failed exact-str/value verification"
            )

    int_fields: tuple[tuple[str, object, int], ...] = (
        ("public_seed", snap.public_seed, APPROVED_PUBLIC_SEED),
        ("candidate_count", snap.candidate_count, APPROVED_CANDIDATE_COUNT),
    )
    for int_field_name, int_actual, int_expected in int_fields:
        if type(int_actual) is not int or int_actual != int_expected:
            raise ReleaseBindingError(
                f"Snapshot field '{int_field_name}' failed exact-int/value verification"
            )
    return snap


def verify_checked_release_context(ctx: object) -> VerifiedReleaseSnapshot:
    """Verify ctx and return its exact VerifiedReleaseSnapshot for direct consumption."""
    if type(ctx) is not TrustedReleaseContext:
        raise ReleaseBindingError("Expected a verified TrustedReleaseContext")
    if getattr(ctx, "_token", None) is not _AUTHORIZATION_TOKEN:
        raise ReleaseBindingError("TrustedReleaseContext capability token is invalid")
    snap = _validate_snapshot_exact_types_and_values(getattr(ctx, "_snapshot", None))
    py_impl = platform.python_implementation()
    py_ver = platform.python_version()
    if py_impl != APPROVED_PYTHON_IMPLEMENTATION or py_ver != APPROVED_PYTHON_VERSION:
        raise ReleaseBindingError(
            f"Runtime mismatch: expected {APPROVED_PYTHON_IMPLEMENTATION} "
            f"{APPROVED_PYTHON_VERSION}, got {py_impl} {py_ver}"
        )
    return snap
