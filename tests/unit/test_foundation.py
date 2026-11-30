"""Foundation unit tests for production package importability and runtime compatibility."""

import importlib
import sys
from pathlib import Path

import pytest


@pytest.mark.unit
def test_production_package_importable() -> None:
    """Verify safe_twin and all architectural plane subpackages import cleanly."""
    pkg = importlib.import_module("safe_twin")
    assert isinstance(pkg.__version__, str)
    assert len(pkg.__version__) > 0

    for subpkg in (
        "safe_twin.core",
        "safe_twin.contracts",
        "safe_twin.evaluation",
        "safe_twin.control",
        "safe_twin.execution",
    ):
        loaded = importlib.import_module(subpkg)
        assert hasattr(loaded, "__all__")


@pytest.mark.unit
def test_python_runtime_compatibility() -> None:
    """Verify the active test runtime is Python 3.11.x on Linux."""
    assert sys.version_info >= (3, 11)
    assert sys.version_info < (3, 12)
    assert sys.platform.startswith("linux")


@pytest.mark.unit
def test_py_typed_marker_present(repo_root: Path) -> None:
    """Verify PEP 561 py.typed marker is present in production and research packages."""
    assert (repo_root / "src" / "safe_twin" / "py.typed").is_file()
    assert (repo_root / "research" / "src" / "safe_twin_research" / "py.typed").is_file()
