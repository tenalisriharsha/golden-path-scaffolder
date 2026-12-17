"""Regression test for issue #21.

pyproject.toml declares `license = { text = "MIT" }` -- the TOML-table
form of the `project.license` key. setuptools (>=77) flags that form as
deprecated and warns on every build that it will stop working after
2027-02-18. The fix is to use the SPDX-string form (`license = "MIT"`)
instead.

This test actually runs `python -m build --wheel` against the repo, the
same command the issue's reproduction uses, and asserts the build
produces no license-related deprecation warning.
"""

from __future__ import annotations

import re
import subprocess
import sys
try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10 has no tomllib
    import tomli as tomllib
from pathlib import Path

import pytest

pytest.importorskip("build")

REPO_ROOT = Path(__file__).resolve().parent.parent
PYPROJECT_PATH = REPO_ROOT / "pyproject.toml"


def test_pyproject_license_is_not_a_deprecated_table():
    """`project.license` must be an SPDX string, not the deprecated TOML table."""
    data = tomllib.loads(PYPROJECT_PATH.read_text())
    license_value = data["project"]["license"]
    assert isinstance(license_value, str), (
        "pyproject.toml's `project.license` is the deprecated TOML-table form "
        f"({license_value!r}); setuptools>=77 wants a plain SPDX string, e.g. "
        '`license = "MIT"`'
    )


def test_build_wheel_emits_no_license_deprecation_warning(tmp_path):
    """`python -m build --wheel` must not warn about a deprecated license table."""
    result = subprocess.run(
        [sys.executable, "-m", "build", "--wheel", "--outdir", str(tmp_path)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        timeout=120,
    )
    output = result.stdout + result.stderr

    assert result.returncode == 0, f"build failed:\n{output}"
    assert not re.search(r"project\.license.*deprecated", output, re.I), (
        "`python -m build --wheel` printed a `project.license` deprecation "
        f"warning:\n{output}"
    )
    assert list(tmp_path.glob("*.whl")), "expected a wheel to be produced"
