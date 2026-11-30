"""Repository configuration and packaging invariant integration tests."""

import tomllib
from pathlib import Path

import pytest


@pytest.mark.integration
def test_production_dependencies_only_include_phase_1_authorized(repo_root: Path) -> None:
    """Verify only Phase 1 authorized runtime dependencies (pydantic, pyyaml) are declared."""
    prod_pyproject = tomllib.loads((repo_root / "pyproject.toml").read_text(encoding="utf-8"))
    deps = prod_pyproject["project"]["dependencies"]
    dep_names = {d.split(">=")[0].split("==")[0].split("<")[0].strip().lower() for d in deps}
    assert dep_names == {"pydantic", "pyyaml"}
    assert prod_pyproject["project"]["requires-python"] == ">=3.11"


@pytest.mark.integration
def test_research_package_has_separate_pyproject(repo_root: Path) -> None:
    """Verify safe_twin_research is separately packaged with no production coupling."""
    res_pyproject = tomllib.loads(
        (repo_root / "research" / "pyproject.toml").read_text(encoding="utf-8")
    )
    assert res_pyproject["project"]["name"] == "safe-twin-research"
    dep_names = {
        d.split(">=")[0].split("==")[0].split("<")[0].strip().lower()
        for d in res_pyproject["project"]["dependencies"]
    }
    assert dep_names == {"pydantic", "pyyaml", "safe-twin"}


@pytest.mark.integration
def test_gitignore_covers_sensitive_and_generated_paths(repo_root: Path) -> None:
    """Verify .gitignore excludes virtualenvs, secrets, caches, and build artifacts."""
    gitignore = (repo_root / ".gitignore").read_text(encoding="utf-8")
    for pattern in (".venv/", "__pycache__/", ".env", "dist/", "*.whl", "secrets/"):
        assert pattern in gitignore, f"Missing .gitignore pattern: {pattern}"
