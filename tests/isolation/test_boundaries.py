"""Architecture import-boundary tests including negative detection tests."""

import ast
import tomllib
from pathlib import Path

import grimp
import pytest


def _scan_forbidden_imports(root: Path, forbidden_prefixes: tuple[str, ...]) -> list[str]:
    """Return any module import lines under root matching forbidden_prefixes."""
    violations: list[str] = []
    for py_file in root.rglob("*.py"):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.startswith(forbidden_prefixes):
                        violations.append(f"{py_file}:{node.lineno}: import {alias.name}")
            elif (
                isinstance(node, ast.ImportFrom)
                and node.module
                and node.module.startswith(forbidden_prefixes)
            ):
                violations.append(f"{py_file}:{node.lineno}: from {node.module} import ...")
    return violations


@pytest.mark.isolation
def test_production_to_research_import_boundary(repo_root: Path) -> None:
    """Verify production code has zero imports of safe_twin_research."""
    prod_root = repo_root / "src" / "safe_twin"
    assert _scan_forbidden_imports(prod_root, ("safe_twin_research",)) == []

    graph = grimp.build_graph("safe_twin")
    for mod in graph.modules:
        imported = graph.find_modules_directly_imported_by(mod)
        assert not any(m.startswith("safe_twin_research") for m in imported), (
            f"Prohibited research import in {mod}: {imported}"
        )


@pytest.mark.isolation
def test_core_to_infrastructure_and_plane_boundary(repo_root: Path) -> None:
    """Verify safe_twin.core has zero imports of other planes or infra frameworks."""
    core_root = repo_root / "src" / "safe_twin" / "core"
    forbidden = (
        "safe_twin.control",
        "safe_twin.evaluation",
        "safe_twin.execution",
        "safe_twin_research",
        "fastapi",
        "sqlalchemy",
        "asyncpg",
        "psycopg",
        "redis",
        "docker",
        "kubernetes",
    )
    assert _scan_forbidden_imports(core_root, forbidden) == []


@pytest.mark.isolation
def test_negative_prohibited_import_is_detected(tmp_path: Path) -> None:
    """Negative test: prove our boundary scanner detects a prohibited import."""
    bad_file = tmp_path / "bad_core_module.py"
    bad_file.write_text(
        "import safe_twin_research\nfrom fastapi import FastAPI\n", encoding="utf-8"
    )
    violations = _scan_forbidden_imports(tmp_path, ("safe_twin_research", "fastapi"))
    assert len(violations) == 2
    assert any("safe_twin_research" in v for v in violations)
    assert any("fastapi" in v for v in violations)


@pytest.mark.isolation
def test_importlinter_contracts_configured(repo_root: Path) -> None:
    """Verify pyproject.toml defines all required import-linter boundary contracts."""
    data = tomllib.loads((repo_root / "pyproject.toml").read_text(encoding="utf-8"))
    contracts = data["tool"]["importlinter"]["contracts"]
    assert len(contracts) >= 3
    forbidden_sets = [set(c.get("forbidden_modules", [])) for c in contracts]
    assert any("safe_twin_research" in fs for fs in forbidden_sets)
    assert any("fastapi" in fs for fs in forbidden_sets)
