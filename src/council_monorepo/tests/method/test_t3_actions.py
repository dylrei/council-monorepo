"""METHOD T3: `complete-release` actions (R6-R12), run against a temporary repository."""

from __future__ import annotations

import stat

import pytest

from council_monorepo.tests.method.release_repo import (
    NOT_STEP_DOCUMENTS,
    PLAN,
    RC_BRANCH,
    READMES,
    STEP_DOCUMENTS,
    TAG,
    WORKING_COPY,
    build_release_repo,
)


@pytest.fixture
def repo(tmp_path):
    return build_release_repo(tmp_path)


def archive_path(step_document: str) -> str:
    """Where AUTO R6 (Release 0.2.0) archives a step document."""
    folder, name = step_document.split("/")[-2:]
    return f"council/releases/released/{TAG}/{folder}-{name}"


def step_document_after(repo, path: str) -> str:
    """A step document after the completion: its archive path if it exists, else its own path."""
    archived = archive_path(path)
    return archived if repo.path(archived).exists() else path


def with_status(text: str, old: str, new: str) -> str:
    """The text with only its frontmatter `status` changed (the first `status:` line)."""
    line = f"\nstatus: {old}\n"
    assert line in text
    return text.replace(line, f"\nstatus: {new}\n", 1)


def test_r6_working_copy_is_released(repo):
    result = repo.complete()

    assert result.returncode == 0, result.stderr
    assert "\nstatus: RELEASED\n" in repo.read(WORKING_COPY)


def test_r7_step_documents_are_completed_and_nothing_else_changes(repo):
    others = {path: repo.read(path) for path in [*NOT_STEP_DOCUMENTS, *READMES]}

    result = repo.complete()

    assert result.returncode == 0, result.stderr
    for path in STEP_DOCUMENTS:
        after = step_document_after(repo, path)
        assert "\nstatus: COMPLETED\n" in repo.read(after), path
    for path, text in others.items():
        assert repo.read(path) == text, path


def test_r8_plan_receives_the_working_copy(repo):
    result = repo.complete()

    assert result.returncode == 0, result.stderr
    assert repo.path(WORKING_COPY).exists()
    assert repo.read(PLAN) == repo.read(WORKING_COPY)
    assert "\nstatus: RELEASED\n" in repo.read(PLAN)


def test_r9_only_the_status_value_changes(repo):
    working_copy = repo.read(WORKING_COPY)
    steps = {path: repo.read(path) for path in STEP_DOCUMENTS}

    result = repo.complete()

    assert result.returncode == 0, result.stderr
    assert repo.read(WORKING_COPY) == with_status(working_copy, "TESTING", "RELEASED")
    assert repo.read(PLAN) == with_status(working_copy, "TESTING", "RELEASED")
    for path, text in steps.items():
        after = step_document_after(repo, path)
        assert repo.read(after) == with_status(text, "WIP", "COMPLETED"), path


def test_r10_one_commit_then_an_annotated_tag(repo):
    before = repo.git("rev-parse", "HEAD")

    result = repo.complete()

    assert result.returncode == 0, result.stderr
    head = repo.git("rev-parse", "HEAD")
    assert repo.git("rev-parse", "HEAD~1") == before
    assert repo.git("branch", "--show-current") == RC_BRANCH
    assert repo.git("log", "-1", "--format=%s") == f"Complete Release {TAG}"
    changed = repo.git("diff", "--no-renames", "--name-only", before, head)
    archived = {
        archive_path(path)
        for path in STEP_DOCUMENTS
        if repo.path(archive_path(path)).exists()
    }
    assert set(changed.splitlines()) == {WORKING_COPY, PLAN, *STEP_DOCUMENTS, *archived}
    assert repo.git("status", "--porcelain", "--untracked-files=all") == ""

    assert repo.git("tag", "--list") == TAG
    assert repo.git("cat-file", "-t", TAG) == "tag"
    assert repo.git("rev-parse", f"{TAG}^{{commit}}") == head
    assert (
        repo.git("tag", "-l", "--format=%(contents:subject)", TAG) == f"Release {TAG}"
    )


def test_r11_nothing_is_pushed(repo):
    result = repo.complete()

    assert result.returncode == 0, result.stderr
    assert repo.git("--git-dir", str(repo.origin), "for-each-ref") == ""


def test_r12_failure_after_checks_restores_everything(repo):
    hook = repo.path(".git/hooks/pre-commit")
    hook.write_text("#!/bin/sh\necho 'commit refused by test hook' >&2\nexit 1\n")
    hook.chmod(hook.stat().st_mode | stat.S_IXUSR)
    before = repo.snapshot()

    result = repo.complete()

    assert result.returncode != 0
    assert result.stderr.strip()
    assert repo.snapshot() == before
