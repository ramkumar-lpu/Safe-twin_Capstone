"""Packaging isolation tests: wheel/sdist exclusion, manifest check, and functional imports."""

import shutil
import subprocess
import tarfile
import venv
import zipfile
from pathlib import Path

import pytest


@pytest.mark.isolation
def test_production_build_excludes_research_and_installs_cleanly(
    repo_root: Path, tmp_path: Path
) -> None:
    """Build production wheel+sdist, verify positive manifest & exclusion, and test clean venv."""
    dist_dir = tmp_path / "dist"
    dist_dir.mkdir()

    uv_exe = shutil.which("uv")
    assert uv_exe is not None, "uv executable must be available on PATH"

    build_proc = subprocess.run(  # noqa: S603 - trusted test-controlled executable & args
        [uv_exe, "build", "--offline", "--wheel", "--sdist", "--out-dir", str(dist_dir)],
        cwd=repo_root,
        capture_output=True,
        text=True,
        check=False,
    )
    assert build_proc.returncode == 0, f"Build failed:\n{build_proc.stdout}\n{build_proc.stderr}"

    wheels = list(dist_dir.glob("safe_twin-*.whl"))
    sdists = list(dist_dir.glob("safe_twin-*.tar.gz"))
    assert len(wheels) == 1
    assert len(sdists) == 1

    with zipfile.ZipFile(wheels[0]) as zf:
        names = zf.namelist()
        # Positive manifest check
        for expected in (
            "safe_twin/__init__.py",
            "safe_twin/py.typed",
            "safe_twin/contracts/configuration.py",
            "safe_twin/contracts/scenarios.py",
            "safe_twin/core/configuration/loader.py",
        ):
            assert expected in names, f"Expected production module missing from wheel: {expected}"
        leaked = [n for n in names if "safe_twin_research" in n or "oracle" in n]
        assert leaked == [], f"Research artifacts leaked into wheel: {leaked}"

    with tarfile.open(sdists[0], "r:gz") as tf:
        members = [m.name for m in tf.getmembers()]
        leaked_sdist = [m for m in members if "safe_twin_research" in m or "/research/" in m]
        assert leaked_sdist == [], f"Research artifacts leaked into sdist: {leaked_sdist}"

    # 1. Clean isolated venv without research or dev deps (--no-deps)
    clean_venv = tmp_path / "clean_venv"
    venv.create(clean_venv, with_pip=True)
    clean_python = clean_venv / "bin" / "python"

    install_proc = subprocess.run(  # noqa: S603 - trusted temp venv python & built wheel
        [str(clean_python), "-m", "pip", "install", "--no-deps", "--no-index", str(wheels[0])],
        capture_output=True,
        text=True,
        check=False,
    )
    assert install_proc.returncode == 0, (
        f"Clean wheel install failed:\n{install_proc.stdout}\n{install_proc.stderr}"
    )

    verify_proc = subprocess.run(  # noqa: S603 - trusted temp venv python & fixed script
        [
            str(clean_python),
            "-I",
            "-c",
            (
                "import safe_twin, safe_twin.core\n"
                "assert safe_twin.__version__\n"
                "try:\n"
                "    import safe_twin_research\n"
                "    raise AssertionError('safe_twin_research unexpectedly importable')\n"
                "except ModuleNotFoundError:\n"
                "    pass"
            ),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert verify_proc.returncode == 0, (
        f"Clean environment verification failed:\n{verify_proc.stdout}\n{verify_proc.stderr}"
    )

    # 2. Functional runtime import check from the installed wheel using runtime deps only
    import importlib.util

    runtime_dep_dirs = []
    for mod_name in (
        "pydantic",
        "pydantic_core",
        "annotated_types",
        "typing_extensions",
        "typing_inspection",
        "yaml",
    ):
        spec = importlib.util.find_spec(mod_name)
        if spec and spec.origin:
            runtime_dep_dirs.append(str(Path(spec.origin).resolve().parent.parent))
    unique_dep_dirs = list(dict.fromkeys(runtime_dep_dirs))

    func_proc = subprocess.run(  # noqa: S603 - trusted temp venv python & fixed script
        [
            str(clean_python),
            "-I",
            "-c",
            (
                f"import sys; sys.path.extend({unique_dep_dirs!r})\n"
                "from safe_twin.contracts.configuration import EffectiveConfig\n"
                "from safe_twin.contracts.scenarios import EngineScenario\n"
                "from safe_twin.core.configuration.loader import parse_yaml_safely\n"
                "assert EffectiveConfig.__name__ == 'EffectiveConfig'\n"
                "assert EngineScenario.__name__ == 'EngineScenario'\n"
                "assert parse_yaml_safely('schema_version: \"1.0.0\"') == "
                "{'schema_version': '1.0.0'}\n"
                "try:\n"
                "    import safe_twin_research\n"
                "    raise AssertionError('safe_twin_research unexpectedly importable')\n"
                "except ModuleNotFoundError:\n"
                "    pass"
            ),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert func_proc.returncode == 0, (
        f"Functional wheel runtime check failed:\n{func_proc.stdout}\n{func_proc.stderr}"
    )


@pytest.mark.isolation
def test_research_package_builds_and_declares_engine_dependency(
    repo_root: Path, tmp_path: Path
) -> None:
    """Verify safe_twin_research builds independently and declares safe-twin dependency."""
    res_dist = tmp_path / "res_dist"
    res_dist.mkdir()
    uv_exe = shutil.which("uv")
    assert uv_exe is not None

    build_proc = subprocess.run(  # noqa: S603 - trusted uv executable
        [uv_exe, "build", "--offline", "--wheel", "--out-dir", str(res_dist)],
        cwd=repo_root / "research",
        capture_output=True,
        text=True,
        check=False,
    )
    assert build_proc.returncode == 0, f"Research build failed:\n{build_proc.stderr}"
    res_wheels = list(res_dist.glob("safe_twin_research-*.whl"))
    assert len(res_wheels) == 1

    with zipfile.ZipFile(res_wheels[0]) as zf:
        names = zf.namelist()
        assert "safe_twin_research/__init__.py" in names
        meta_files = [n for n in names if n.endswith("/METADATA")]
        assert len(meta_files) == 1
        metadata_text = zf.read(meta_files[0]).decode("utf-8")
        assert "Requires-Dist: safe-twin>=" in metadata_text
