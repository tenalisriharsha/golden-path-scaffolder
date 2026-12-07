"""Generation pipeline: render a flavor's template tree into a new service."""

from __future__ import annotations

import re
import shutil
from pathlib import Path

from . import engine
from .flavors import Flavor

__all__ = ["ScaffoldError", "scaffold_service", "validate_service_name"]

_NAME = re.compile(r"[a-z](?:[a-z0-9-]{0,61}[a-z0-9])?")

_TEMPLATES_ROOT = Path(__file__).resolve().parent / "templates"


class ScaffoldError(Exception):
    """Raised when a service cannot be generated."""


def validate_service_name(name: str) -> str:
    """Return *name* if it is a valid service name, else raise ScaffoldError.

    Valid names are lowercase DNS-label style: start with a letter, end with
    a letter or digit, with letters, digits, or hyphens in between (max 63
    chars) — safe for k8s and image names.
    """
    if not _NAME.fullmatch(name):
        raise ScaffoldError(
            f"invalid service name {name!r}: use lowercase letters, digits and "
            "hyphens, starting with a letter and not ending with a hyphen "
            "(max 63 chars)"
        )
    return name


# Template subtrees that are only written when the platform-asset flag is on.
_K8S_DIRS = ("k8s", "grafana")


def build_context(name: str, flavor: Flavor, *, with_k8s: bool = True) -> dict[str, object]:
    """Build the template context for a service."""
    return {
        "service_name": name,
        "service_slug": name.replace("-", "_"),
        "flavor": flavor.name,
        "language": flavor.language,
        "port": flavor.default_port,
        "health_path": flavor.health_path,
        "with_k8s": with_k8s,
    }


def scaffold_service(
    name: str,
    flavor: Flavor,
    output_dir: Path | str,
    *,
    template_root: Path | None = None,
    with_k8s: bool = True,
) -> list[Path]:
    """Generate a new service named *name* from *flavor* into *output_dir*.

    The service is written to ``output_dir / name``. Every file in the
    flavor's template tree is rendered through the template engine; the
    relative path structure is preserved.

    *output_dir* itself may be created if missing, but only when its parent
    already exists; a typo'd, multi-level-missing *output_dir* raises
    ``ScaffoldError`` instead of silently creating a new directory tree.

    If *with_k8s* is false, the Kubernetes manifests and Grafana dashboard
    (the ``k8s/`` and ``grafana/`` subtrees) are skipped, and any
    ``{% if with_k8s %}`` sections in other templates render empty.

    Returns the sorted list of written file paths.
    """
    validate_service_name(name)
    root = (template_root or _TEMPLATES_ROOT) / flavor.name
    if not root.is_dir():
        raise ScaffoldError(f"template tree for flavor {flavor.name!r} not found at {root}")

    output_dir = Path(output_dir)
    if not output_dir.exists() and not output_dir.parent.exists():
        raise ScaffoldError(f"output directory does not exist: {output_dir}")

    target = output_dir / name
    if target.exists():
        raise ScaffoldError(f"target directory already exists: {target}")

    context = build_context(name, flavor, with_k8s=with_k8s)
    written: list[Path] = []
    target.mkdir(parents=True)
    try:
        for source in sorted(root.rglob("*")):
            if not source.is_file():
                continue
            relative = source.relative_to(root)
            # pip byte-compiles the packaged .py templates on install; skip that cache.
            if "__pycache__" in relative.parts or source.suffix == ".pyc":
                continue
            if not with_k8s and relative.parts[0] in _K8S_DIRS:
                continue
            destination = target / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(
                engine.render(source.read_text(encoding="utf-8"), context),
                encoding="utf-8",
            )
            written.append(destination)
    except Exception:
        # target was created above by this call, so everything under it is ours.
        shutil.rmtree(target, ignore_errors=True)
        raise
    return sorted(written)
