"""Secure YAML configuration loader with pre-parse resource bounds and strict key typing."""

from __future__ import annotations

import os
from pathlib import Path

import yaml

from safe_twin.core.configuration.errors import (
    ConfigurationValidationError,
    DuplicateKeyError,
    InputLimitError,
    PathTraversalError,
    UnsafeYamlError,
)

__all__ = [
    "DEFAULT_MAX_BYTES",
    "DEFAULT_MAX_DEPTH",
    "DEFAULT_MAX_NODES",
    "load_yaml_file",
    "parse_yaml_safely",
    "resolve_safe_config_path",
]

DEFAULT_MAX_BYTES: int = 1_048_576  # 1 MiB
DEFAULT_MAX_DEPTH: int = 32
DEFAULT_MAX_NODES: int = 4096


class _StrictSafeLoader(yaml.SafeLoader):
    """YAML SafeLoader rejecting duplicate keys, non-string keys, and custom tags."""


def _construct_mapping_no_duplicates(
    loader: yaml.SafeLoader, node: yaml.nodes.MappingNode, deep: bool = False
) -> dict[str, object]:
    mapping: dict[str, object] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if not isinstance(key, str):
            raise ConfigurationValidationError(
                f"YAML mapping keys must be strings, got {type(key).__name__}: {key!r}"
            )
        if key in mapping:
            raise DuplicateKeyError(f"Duplicate YAML mapping key detected: {key!r}")
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


def _reject_unknown_tag(loader: yaml.SafeLoader, tag_suffix: str, node: yaml.nodes.Node) -> object:
    raise UnsafeYamlError(f"Unsafe or unsupported YAML tag detected: {node.tag!r}")


_StrictSafeLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
    _construct_mapping_no_duplicates,
)
_StrictSafeLoader.add_multi_constructor("", _reject_unknown_tag)


def _preflight_stream_events(raw_text: str, *, max_depth: int, max_nodes: int) -> None:
    """Enforce alias/anchor ban, depth limit, and node budget before graph construction."""
    depth = 0
    nodes = 0
    try:
        for event in yaml.parse(raw_text, Loader=_StrictSafeLoader):
            if isinstance(event, yaml.AliasEvent):
                raise UnsafeYamlError(f"YAML aliases are forbidden for security: *{event.anchor}")
            anchor = getattr(event, "anchor", None)
            if anchor is not None:
                raise UnsafeYamlError(f"YAML anchors are forbidden for security: &{anchor}")
            tag = getattr(event, "tag", None)
            if isinstance(tag, str) and not tag.startswith("tag:yaml.org,2002:"):
                raise UnsafeYamlError(f"Unsafe or unsupported YAML tag detected: {tag!r}")

            if isinstance(event, (yaml.MappingStartEvent, yaml.SequenceStartEvent)):
                depth += 1
                nodes += 1
                if depth > max_depth:
                    raise InputLimitError(
                        f"Configuration nesting depth exceeds limit ({max_depth})"
                    )
            elif isinstance(event, (yaml.MappingEndEvent, yaml.SequenceEndEvent)):
                depth = max(0, depth - 1)
            elif isinstance(event, yaml.ScalarEvent):
                nodes += 1

            if nodes > max_nodes:
                raise InputLimitError(f"Configuration node count exceeds limit ({max_nodes})")
    except (UnsafeYamlError, InputLimitError):
        raise
    except yaml.YAMLError as exc:
        raise ConfigurationValidationError(f"Invalid YAML syntax: {exc}") from exc


def resolve_safe_config_path(config_path: Path, allowed_root: Path) -> Path:
    """Resolve config_path and verify it stays strictly within allowed_root."""
    resolved_root = allowed_root.resolve()
    candidate = config_path if config_path.is_absolute() else (resolved_root / config_path)
    resolved_candidate = candidate.resolve()
    try:
        resolved_candidate.relative_to(resolved_root)
    except ValueError as exc:
        raise PathTraversalError(
            f"Configuration path '{config_path}' escapes allowed root '{allowed_root}'"
        ) from exc
    if not resolved_candidate.is_file():
        raise ConfigurationValidationError(
            f"Configuration file does not exist: '{resolved_candidate}'"
        )
    return resolved_candidate


def parse_yaml_safely(
    raw_text: str,
    *,
    max_bytes: int = DEFAULT_MAX_BYTES,
    max_depth: int = DEFAULT_MAX_DEPTH,
    max_nodes: int = DEFAULT_MAX_NODES,
) -> dict[str, object]:
    """Parse YAML text using streaming preflight bounds and StrictSafeLoader."""
    encoded_len = len(raw_text.encode("utf-8"))
    if encoded_len > max_bytes:
        raise InputLimitError(
            f"Configuration size ({encoded_len} bytes) exceeds limit ({max_bytes} bytes)"
        )

    _preflight_stream_events(raw_text, max_depth=max_depth, max_nodes=max_nodes)

    try:
        parsed: object = yaml.load(raw_text, Loader=_StrictSafeLoader)  # noqa: S506 - _StrictSafeLoader subclasses SafeLoader, rejects custom tags/aliases/non-str keys
    except (DuplicateKeyError, UnsafeYamlError, ConfigurationValidationError):
        raise
    except yaml.YAMLError as exc:
        if "could not determine a constructor for the tag" in str(exc):
            raise UnsafeYamlError(f"Unsafe YAML tag rejected: {exc}") from exc
        raise ConfigurationValidationError(f"Invalid YAML syntax: {exc}") from exc

    if not isinstance(parsed, dict):
        raise ConfigurationValidationError(
            f"Top-level configuration must be a mapping, got {type(parsed).__name__}"
        )
    return parsed


def load_yaml_file(
    config_path: Path,
    allowed_root: Path,
    *,
    max_bytes: int = DEFAULT_MAX_BYTES,
    max_depth: int = DEFAULT_MAX_DEPTH,
    max_nodes: int = DEFAULT_MAX_NODES,
) -> dict[str, object]:
    """Safely resolve and read a bounded YAML file without trusting prior stat() size."""
    safe_path = resolve_safe_config_path(config_path, allowed_root)
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(safe_path, flags)
    except OSError as exc:
        raise ConfigurationValidationError(
            f"Unable to safely open configuration file '{safe_path}': {exc}"
        ) from exc

    try:
        with os.fdopen(fd, "rb") as handle:
            raw_bytes = handle.read(max_bytes + 1)
    except OSError as exc:
        raise ConfigurationValidationError(
            f"Unable to read configuration file '{safe_path}': {exc}"
        ) from exc

    if len(raw_bytes) > max_bytes:
        raise InputLimitError(f"Configuration file exceeds maximum read limit ({max_bytes} bytes)")

    try:
        raw_text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ConfigurationValidationError(f"Configuration file is not valid UTF-8: {exc}") from exc

    return parse_yaml_safely(
        raw_text, max_bytes=max_bytes, max_depth=max_depth, max_nodes=max_nodes
    )
