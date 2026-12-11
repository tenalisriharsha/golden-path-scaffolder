"""Regression test for issue #29.

README.md points readers at DAILY_REPORT.md for the project's "known
limitations and ideas for next steps", framing it as the current,
authoritative list of what the tool cannot yet do. But the "Known
limitations" section still says Docker/kubectl verification never
happened ("No live Docker build or `kubectl apply` verification... Neither
Docker nor a Kubernetes cluster was available in this environment") and
that there is "No end-to-end smoke test that actually builds and runs the
generated Docker image... isn't automated or repeatable in CI". The
"Future ideas" section still lists that same smoke test -- "builds the
generated image, runs it, and curls `/healthz` and `/metrics`" -- as
future work.

That was true when it was written, but issue #4 (see
test_docker_k8s_verification.py) landed a fix: `.github/workflows/ci.yml`
now builds the Docker image for both generated flavors, creates a real
`kind` cluster, loads the images into it, and runs `kubectl apply` +
`kubectl rollout status` against the generated `k8s/` manifests on every
push and pull request. DAILY_REPORT.md was never updated, so it now tells
readers the opposite of what CI actually does.

This test parses the real `ci.yml` (so it tracks whatever CI does today
rather than a hard-coded guess) and asserts that if CI already builds and
deploys both generated images to a real cluster, DAILY_REPORT.md's "Known
limitations" section must not claim that verification never happened, and
its "Future ideas" section must not list that same, already-implemented
smoke test as future work.
"""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CI_PATH = REPO_ROOT / ".github" / "workflows" / "ci.yml"
DAILY_REPORT_PATH = REPO_ROOT / "DAILY_REPORT.md"


def _ci_builds_and_deploys_both_flavors() -> bool:
    ci_text = CI_PATH.read_text()
    builds_both_images = (
        re.search(r"docker build\b.*orders-api", ci_text) is not None
        and re.search(r"docker build\b.*inventory-svc", ci_text) is not None
    )
    creates_cluster = re.search(r"\bkind create cluster\b|\bminikube start\b", ci_text) is not None
    applies_manifests = re.search(r"\bkubectl apply\b.*k8s", ci_text) is not None
    waits_for_ready = re.search(r"\bkubectl rollout status\b", ci_text) is not None
    return builds_both_images and creates_cluster and applies_manifests and waits_for_ready


def _section(markdown: str, heading: str) -> str:
    match = re.search(
        rf"^## {re.escape(heading)}\s*\n(.*?)(?=^## |\Z)", markdown, re.S | re.M
    )
    assert match, f"DAILY_REPORT.md must have a '## {heading}' section"
    return match.group(1)


def test_known_limitations_no_longer_claims_docker_k8s_verification_is_missing():
    """CI (fixed for issue #4) already builds+deploys both flavors to a real cluster."""
    assert _ci_builds_and_deploys_both_flavors(), (
        "expected ci.yml to already build both Docker images and apply the "
        "generated k8s manifests to a real kind cluster (issue #4's fix) -- "
        "if that's no longer true, this test's premise is stale"
    )

    known_limitations = _section(DAILY_REPORT_PATH.read_text(), "Known limitations")

    assert "no live docker build" not in known_limitations.lower(), (
        "DAILY_REPORT.md's 'Known limitations' still claims there is 'No live "
        "Docker build or `kubectl apply` verification', but ci.yml already "
        "builds both generated Docker images and applies their k8s manifests "
        "to a real kind cluster on every push/PR"
    )
    assert "no end-to-end smoke test" not in known_limitations.lower(), (
        "DAILY_REPORT.md's 'Known limitations' still claims there is 'No "
        "end-to-end smoke test that actually builds and runs the generated "
        "Docker image' and that it 'isn't automated or repeatable in CI', but "
        "ci.yml's wheel-smoke job already does exactly that on every push/PR"
    )


def test_future_ideas_no_longer_lists_the_implemented_smoke_test():
    """The 'build the image, run it' smoke test described as future work already exists in CI."""
    assert _ci_builds_and_deploys_both_flavors(), (
        "expected ci.yml to already build both Docker images and apply the "
        "generated k8s manifests to a real kind cluster (issue #4's fix) -- "
        "if that's no longer true, this test's premise is stale"
    )

    future_ideas = _section(DAILY_REPORT_PATH.read_text(), "Future ideas")

    builds_and_runs_image_idea = re.search(
        r"builds the generated image, runs it", future_ideas, re.I
    )
    assert not builds_and_runs_image_idea, (
        "DAILY_REPORT.md's 'Future ideas' still lists a smoke test that "
        "'builds the generated image, runs it' as future work, but ci.yml "
        "already builds, deploys, and waits for Ready pods for both "
        "generated flavors on every push/PR"
    )
