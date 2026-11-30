"""Secure YAML configuration loader with descriptor-relative containment and bounds."""

from __future__ import annotations

import errno
import os
import stat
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


def _require_dir_fd_containment_support() -> tuple[int, int, int]:
    """Verify platform supports O_DIRECTORY, O_NOFOLLOW, O_NONBLOCK, and os.open(dir_fd=...)."""
    o_dir = getattr(os, "O_DIRECTORY", None)
    o_nofollow = getattr(os, "O_NOFOLLOW", None)
    o_nonblock = getattr(os, "O_NONBLOCK", None)
    supports_dir_fd: set[object] = getattr(os, "supports_dir_fd", set())
    if o_dir is None or o_nofollow is None or o_nonblock is None or os.open not in supports_dir_fd:
        raise ConfigurationValidationError(
            "Platform does not support O_DIRECTORY/O_NOFOLLOW/O_NONBLOCK with dir_fd containment"
        )
    return o_dir, o_nofollow, o_nonblock


def _open_trusted_root_fd(allowed_root: Path) -> int:
    """Enforce root trust policy by opening allowed_root component-by-component from anchor.

    Every ancestor component of allowed_root is opened with O_DIRECTORY | O_NOFOLLOW
    relative to its parent descriptor so symlinked root ancestors cannot bypass containment.
    """
    o_dir, o_nofollow, _ = _require_dir_fd_containment_support()
    if not isinstance(allowed_root, Path):
        raise ConfigurationValidationError("allowed_root must be a pathlib.Path")
    if not allowed_root.is_absolute():
        raise PathTraversalError(f"Allowed root '{allowed_root}' must be an absolute path")
    if ".." in allowed_root.parts:
        raise PathTraversalError(
            f"Allowed root '{allowed_root}' must not contain '..' traversal segments"
        )

    anchor = allowed_root.anchor
    try:
        cur_fd = os.open(anchor, os.O_RDONLY | o_dir)
    except OSError as exc:
        raise ConfigurationValidationError(
            f"Unable to open filesystem anchor '{anchor}': {exc}"
        ) from exc

    try:
        for root_part in allowed_root.parts[1:]:
            if root_part in ("", "."):
                continue
            try:
                next_fd = os.open(root_part, os.O_RDONLY | o_dir | o_nofollow, dir_fd=cur_fd)
            except OSError as exc:
                if exc.errno in (errno.ELOOP, errno.ENOTDIR):
                    raise PathTraversalError(
                        f"Allowed root '{allowed_root}' must not be a symbolic link "
                        f"(rejected at '{root_part}')"
                    ) from exc
                raise ConfigurationValidationError(
                    f"Unable to open allowed root component '{root_part}': {exc}"
                ) from exc
            os.close(cur_fd)
            cur_fd = next_fd
    except BaseException:
        os.close(cur_fd)
        raise
    return cur_fd


def _extract_relative_parts(config_path: Path, allowed_root: Path) -> tuple[str, ...]:
    """Extract relative path components without following symlinks."""
    if not isinstance(config_path, Path):
        raise ConfigurationValidationError("config_path must be a pathlib.Path")
    if not isinstance(allowed_root, Path) or not allowed_root.is_absolute():
        raise PathTraversalError(f"Allowed root '{allowed_root}' must be an absolute path")
    if config_path.is_absolute():
        try:
            rel = config_path.relative_to(allowed_root)
        except ValueError as exc:
            raise PathTraversalError(
                f"Configuration path '{config_path}' escapes allowed root '{allowed_root}'"
            ) from exc
    else:
        rel = config_path

    parts = tuple(p for p in rel.parts if p not in ("", "."))
    if not parts or any(p == ".." for p in parts):
        raise PathTraversalError(
            f"Configuration path '{config_path}' contains invalid traversal segments"
        )
    return parts


def _open_contained_regular_file(config_path: Path, allowed_root: Path) -> int:
    """Open config_path relative to trusted allowed_root using O_DIRECTORY | O_NOFOLLOW."""
    o_dir, o_nofollow, o_nonblock = _require_dir_fd_containment_support()
    parts = _extract_relative_parts(config_path, allowed_root)
    cur_fd = _open_trusted_root_fd(allowed_root)

    try:
        for parent_part in parts[:-1]:
            try:
                next_fd = os.open(parent_part, os.O_RDONLY | o_dir | o_nofollow, dir_fd=cur_fd)
            except OSError as exc:
                if exc.errno in (errno.ELOOP, errno.ENOTDIR):
                    raise PathTraversalError(
                        f"Symlink traversal rejected in parent directory '{parent_part}'"
                    ) from exc
                raise ConfigurationValidationError(
                    f"Unable to traverse directory '{parent_part}': {exc}"
                ) from exc
            os.close(cur_fd)
            cur_fd = next_fd

        final_part = parts[-1]
        try:
            file_fd = os.open(final_part, os.O_RDONLY | o_nofollow | o_nonblock, dir_fd=cur_fd)
        except OSError as exc:
            if exc.errno == errno.ELOOP:
                raise PathTraversalError(
                    f"Symlink traversal rejected at final component '{final_part}'"
                ) from exc
            raise ConfigurationValidationError(
                f"Configuration file does not exist or cannot be opened: '{final_part}': {exc}"
            ) from exc
    finally:
        os.close(cur_fd)

    try:
        st_mode = os.fstat(file_fd).st_mode
    except OSError as exc:
        os.close(file_fd)
        raise ConfigurationValidationError(f"Failed to fstat '{final_part}': {exc}") from exc

    if not stat.S_ISREG(st_mode):
        os.close(file_fd)
        raise ConfigurationValidationError(
            f"Configuration target '{final_part}' is not a regular file"
        )
    return file_fd


def resolve_safe_config_path(config_path: Path, allowed_root: Path) -> Path:
    """Point-in-time containment check via descriptor-relative traversal.

    Note: Returns a normalized Path for metadata/diagnostics only. Callers reading
    configuration files MUST use load_yaml_file(), which reads from the pinned
    descriptor directly and avoids check-then-open TOCTOU races.
    """
    fd = _open_contained_regular_file(config_path, allowed_root)
    os.close(fd)
    parts = _extract_relative_parts(config_path, allowed_root)
    return allowed_root.joinpath(*parts)


def parse_yaml_safely(
    raw_text: str,
    *,
    max_bytes: int = DEFAULT_MAX_BYTES,
    max_depth: int = DEFAULT_MAX_DEPTH,
    max_nodes: int = DEFAULT_MAX_NODES,
) -> dict[str, object]:
    """Parse YAML text using streaming preflight bounds and StrictSafeLoader."""
    if not isinstance(raw_text, str):
        raise ConfigurationValidationError("YAML input must be a string")
    try:
        encoded_len = len(raw_text.encode("utf-8"))
    except UnicodeEncodeError as exc:
        raise ConfigurationValidationError(f"Invalid UTF-8 string input: {exc}") from exc

    if encoded_len > max_bytes:
        raise InputLimitError(
            f"Configuration size ({encoded_len} bytes) exceeds limit ({max_bytes} bytes)"
        )

    _preflight_stream_events(raw_text, max_depth=max_depth, max_nodes=max_nodes)

    try:
        parsed: object = yaml.load(raw_text, Loader=_StrictSafeLoader)  # noqa: S506 - _StrictSafeLoader subclasses SafeLoader and rejects custom tags/aliases/non-str keys
    except (DuplicateKeyError, UnsafeYamlError, ConfigurationValidationError):
        raise
    except (yaml.YAMLError, ValueError, OverflowError, TypeError) as exc:
        if "could not determine a constructor for the tag" in str(exc):
            raise UnsafeYamlError(f"Unsafe YAML tag rejected: {exc}") from exc
        raise ConfigurationValidationError(f"Invalid YAML syntax or scalar: {exc}") from exc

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
    """Safely open, bound-read, and parse a YAML file using descriptor-relative containment."""
    file_fd = _open_contained_regular_file(config_path, allowed_root)
    try:
        handle = os.fdopen(file_fd, "rb")
    except Exception as exc:
        os.close(file_fd)
        raise ConfigurationValidationError(
            f"Failed to wrap configuration file descriptor: {exc}"
        ) from exc

    try:
        with handle:
            raw_bytes = handle.read(max_bytes + 1)
    except OSError as exc:
        raise ConfigurationValidationError(
            f"Unable to read configuration file '{config_path}': {exc}"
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
