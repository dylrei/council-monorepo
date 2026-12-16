"""AUTO T2: the completion accepts pre-P8 `ACTIVE` (R4-R5), on a temporary repository."""

from __future__ import annotations

import pytest

from council_monorepo.tests.auto.completion import (
    archive_path,
    failure_lines,
    release_repo,
    set_status,
    with_status,
)
from council_monorepo.tests.method.release_repo import (
    STEP_DOCUMENTS,
    build_release_repo,
)

pytestmark = pytest.mark.xfail(strict=True, reason="AUTO T2 not implemented")


def completed_text(repo, path: str) -> str:
    """A step document after the completion, wherever it is (archived once T3 is built)."""
    archived = repo.path(archive_path(path))
    return archived.read_text() if archived.exists() else repo.read(path)


def test_r4_wip_and_active_pass_and_other_statuses_fail(tmp_path):
    passing = release_repo(tmp_path / "passing")
    for path in STEP_DOCUMENTS[::2]:
        set_status(passing, path, "WIP", "ACTIVE")
    passing.commit_all("Half the step documents are pre-P8 ACTIVE")

    result = passing.complete()

    assert result.returncode == 0, result.stderr

    failing = release_repo(tmp_path / "failing")
    set_status(failing, STEP_DOCUMENTS[0], "WIP", "ACTIVE")
    set_status(failing, STEP_DOCUMENTS[1], "WIP", "REVIEW")
    set_status(failing, STEP_DOCUMENTS[2], "WIP", "COMPLETED")
    failing.commit_all("Mixed statuses")
    before = failing.snapshot()

    result = failing.complete()

    assert result.returncode == 1, result.stderr
    assert failing.snapshot() == before
    lines = [
        line
        for line in failure_lines(result.stderr)
        if line.startswith("step-documents-active: ")
    ]
    assert len(lines) == 1, result.stderr
    assert STEP_DOCUMENTS[1] in lines[0] and "REVIEW" in lines[0]
    assert STEP_DOCUMENTS[2] in lines[0] and "COMPLETED" in lines[0]
    assert STEP_DOCUMENTS[0] not in lines[0]


def test_r5_wip_and_active_are_both_completed(tmp_path):
    repo = build_release_repo(tmp_path)
    active = STEP_DOCUMENTS[::2]
    for path in active:
        set_status(repo, path, "WIP", "ACTIVE")
    repo.commit_all("Half the step documents are pre-P8 ACTIVE")
    originals = {path: repo.read(path) for path in STEP_DOCUMENTS}

    result = repo.complete()

    assert result.returncode == 0, result.stderr
    for path, text in originals.items():
        old = "ACTIVE" if path in active else "WIP"
        assert completed_text(repo, path) == with_status(text, old, "COMPLETED"), path
