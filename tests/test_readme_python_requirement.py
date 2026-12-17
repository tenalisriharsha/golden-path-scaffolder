"""Regression test for issue #18.

pyproject.toml pins `requires-python = ">=3.10"`, but README.md's quick
start under "## Usage" jumps straight to `pip install -e .` without ever
stating a minimum Python version. A first-time user on an older Python
(e.g. macOS's bundled 3.9.6) gets a confusing pip/setuptools error with no
hint that the real cause is the Python version, because the README never
mentions it.

This test reads the actual `requires-python` value out of pyproject.toml
and asserts the README states that minimum version somewhere before the
`pip install -e .` command in the Usage section.
"""

from __future__ import annotations

import re
try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10 has no tomllib
    import tomli as tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README_PATH = ROOT / "README.md"
PYPROJECT_PATH = ROOT / "pyproject.toml"


def _minimum_python_version() -> str:
    data = tomllib.loads(PYPROJECT_PATH.read_text())
    requires_python = data["project"]["requires-python"]
    match = re.search(r"(\d+\.\d+)", requires_python)
    assert match, f"could not parse a version out of requires-python={requires_python!r}"
    return match.group(1)


def test_readme_states_minimum_python_version_before_pip_install():
    min_version = _minimum_python_version()
    text = README_PATH.read_text()

    install_match = re.search(r"pip install -e \.", text)
    assert install_match, "README.md must contain the `pip install -e .` quick start command"

    preceding_text = text[: install_match.start()]
    assert re.search(rf"\bpython\b.*{re.escape(min_version)}", preceding_text, re.I), (
        f"README.md must state the minimum Python version ({min_version}, matching "
        f"pyproject.toml's requires-python) before the `pip install -e .` step, "
        f"but no such mention was found earlier in the file"
    )
