"""Typed error hierarchy for the Phase 3C restricted Ground-Truth Oracle."""

from __future__ import annotations

import re
from typing import Literal

from safe_twin.contracts._common import HEX64_PATTERN

__all__ = [
    "OracleIngressCode",
    "OracleIngressError",
    "OracleInternalError",
    "OracleReplayCode",
    "OracleReplayError",
]

OracleIngressCode = Literal[
    "INVALID_BYTES",
    "INVALID_ENVELOPE",
    "INDEX_MISMATCH",
    "SIDECAR_MISMATCH",
    "OUT_OF_PROFILE",
    "UNCHECKED_MODEL",
]

OracleReplayCode = Literal[
    "UNTRUSTED_ROOT",
    "INVALID_AUXILIARY_LATENT",
    "REPLAY_EXHAUSTED",
    "REPLAY_MISMATCH",
]

_INGRESS_CODES = frozenset(
    {
        "INVALID_BYTES",
        "INVALID_ENVELOPE",
        "INDEX_MISMATCH",
        "SIDECAR_MISMATCH",
        "OUT_OF_PROFILE",
        "UNCHECKED_MODEL",
    }
)
_REPLAY_CODES = frozenset(
    {
        "UNTRUSTED_ROOT",
        "INVALID_AUXILIARY_LATENT",
        "REPLAY_EXHAUSTED",
        "REPLAY_MISMATCH",
    }
)
_HEX64_RE = re.compile(HEX64_PATTERN)


class OracleIngressError(ValueError):
    """Typed Stage 1/2 ingress failure raised before Oracle evaluation."""

    def __init__(
        self,
        code: OracleIngressCode,
        reason: str,
        *,
        stage: Literal[1, 2] = 1,
    ) -> None:
        if code not in _INGRESS_CODES:
            raise ValueError(f"Invalid OracleIngressError code: {code!r}")
        if type(stage) is not int or stage not in (1, 2):
            raise ValueError(f"Invalid OracleIngressError stage: {stage!r}")
        if type(reason) is not str:
            raise ValueError("OracleIngressError reason must be str")
        if not (1 <= len(reason) <= 256):
            reason = reason[:256] if reason else "Ingress validation failed"
        self.code: OracleIngressCode = code
        self.stage: Literal[1, 2] = stage
        self.reason: str = reason
        super().__init__(f"[{code} @ stage {stage}] {reason}")


class OracleReplayError(ValueError):
    """Typed Stage 4 trusted replay or auxiliary latent failure."""

    def __init__(
        self,
        code: OracleReplayCode,
        reason: str,
        *,
        scenario_id: str | None,
        realization_index: int | None,
        identity_authenticated: bool = False,
    ) -> None:
        if code not in _REPLAY_CODES:
            raise ValueError(f"Invalid OracleReplayError code: {code!r}")
        if type(identity_authenticated) is not bool:
            raise ValueError("OracleReplayError identity_authenticated must be bool")
        if (scenario_id is None) != (realization_index is None):
            raise ValueError(
                "OracleReplayError requires both scenario_id and realization_index "
                "or both None when authenticated identity is unavailable"
            )
        if identity_authenticated and scenario_id is None:
            raise ValueError(
                "OracleReplayError cannot mark identity_authenticated=True when identity is absent"
            )
        if scenario_id is not None and (
            type(scenario_id) is not str or not _HEX64_RE.fullmatch(scenario_id)
        ):
            raise ValueError(
                f"OracleReplayError requires 64-hex scenario_id, got {scenario_id!r}"
            )
        if realization_index is not None and (
            type(realization_index) is not int or not (0 <= realization_index <= 999)
        ):
            raise ValueError(
                f"OracleReplayError requires realization_index in [0, 999], "
                f"got {realization_index!r}"
            )
        if type(reason) is not str:
            raise ValueError("OracleReplayError reason must be str")
        if not (1 <= len(reason) <= 256):
            reason = reason[:256] if reason else "Replay validation failed"
        self.code: OracleReplayCode = code
        self.stage: Literal[4] = 4
        self.reason: str = reason
        self.scenario_id: str | None = scenario_id
        self.realization_index: int | None = realization_index
        self.identity_authenticated: bool = identity_authenticated
        super().__init__(f"[{code} @ stage 4] {reason}")


class OracleInternalError(RuntimeError):
    """[IMPLEMENTED] Abort replay without recording a scientific failure."""

    def __init__(self, scenario_id: str, realization_index: int) -> None:
        self.scenario_id = scenario_id
        self.realization_index = realization_index
        super().__init__("Internal Oracle processing failure")
