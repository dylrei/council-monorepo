"""AUTO T3: archive a Release's step documents (R6-R9), on a temporary repository."""

from __future__ import annotations

import stat

import pytest

from council_monorepo.tests.auto.completion import (
    ARCHIVES,
    failed_names,
    failure_lines,
    with_status,
)
from council_monorepo.tests.method.release_repo import (
    NOT_STEP_DOCUMENTS,
    PLAN,
    READMES,
    STEP_DOCUMENTS,
    TAG,
    WORKING_COPY,
    build_release_repo,
)

RELEASED = "council/releases/released"


@pytest.fixture
def repo(tmp_path):
    return build_release_repo(tmp_path)


def test_r6_step_documents_are_moved_to_the_archive(repo):
    # The fixture's step documents are identical, and git's rename detection keeps at most four
    # candidate sources per destination, so it cannot pair seven identical moves. A distinct line
    # in each lets `git diff -M` show which document went where.
    for path in STEP_DOCUMENTS:
        repo.write(path, repo.read(path) + f"Distinct body for {path}.\n")
    repo.commit_all("Distinct step documents")
    originals = {path: repo.read(path) for path in STEP_DOCUMENTS}

    result = repo.complete()

    assert result.returncode == 0, result.stderr
    for path, archived in zip(STEP_DOCUMENTS, ARCHIVES, strict=True):
        assert not repo.path(path).exists(), path
        assert repo.read(archived) == with_status(
            originals[path], "WIP", "COMPLETED"
        ), archived
    renames = repo.git("diff", "--name-status", "-M", "HEAD~1", "HEAD").splitlines()
    for path, archived in zip(STEP_DOCUMENTS, ARCHIVES, strict=True):
        assert any(
            line.startswith("R") and line.split("\t")[1:] == [path, archived]
            for line in renames
        ), (path, renames)


def test_r7_the_archive_is_part_of_the_one_commit(repo):
    before = repo.git("rev-parse", "HEAD")
    others = {path: repo.read(path) for path in [*NOT_STEP_DOCUMENTS, *READMES]}

    result = repo.complete()

    assert result.returncode == 0, result.stderr
    assert repo.git("rev-parse", "HEAD~1") == before
    assert repo.git("log", "-1", "--format=%s") == f"Complete Release {TAG}"
    changed = repo.git("diff", "--no-renames", "--name-only", before, "HEAD")
    assert set(changed.splitlines()) == {
        WORKING_COPY,
        PLAN,
        *STEP_DOCUMENTS,
        *ARCHIVES,
    }
    assert repo.git("status", "--porcelain", "--untracked-files=all") == ""
    assert repo.path(WORKING_COPY).exists()
    for path, text in others.items():
        assert repo.read(path) == text, path


def test_r8_an_existing_archive_path_fails_the_checks(repo):
    repo.write(ARCHIVES[2], "already archived\n")
    repo.path(PLAN).unlink()
    repo.commit_all("An archive path exists, and the plan is gone")
    before = repo.snapshot()

    result = repo.complete()

    assert result.returncode == 1, result.stderr
    assert repo.snapshot() == before
    assert failed_names(result.stderr) == ["plan-exists", "archive-absent"]
    archive_line = failure_lines(result.stderr)[-1]
    assert ARCHIVES[2] in archive_line
    assert all(path not in archive_line for path in ARCHIVES if path != ARCHIVES[2])


def test_r9_failure_after_checks_restores_the_moves_and_removes_the_archive(
    repo, tmp_path
):
    seen = tmp_path / "index-at-commit.txt"
    hook = repo.path(".git/hooks/pre-commit")
    hook.write_text(
        "#!/bin/sh\n"
        f"git diff --cached --name-status -M > '{seen}'\n"
        "echo 'commit refused by test hook' >&2\n"
        "exit 1\n"
    )
    hook.chmod(hook.stat().st_mode | stat.S_IXUSR)
    before = repo.snapshot()

    result = repo.complete()

    assert result.returncode != 0
    # The archive had been staged when the commit was refused...
    staged = seen.read_text()
    for archived in ARCHIVES:
        assert archived in staged, staged
    # ...and the restore put everything back, leaving no archive directories.
    assert repo.snapshot() == before
    assert not repo.path(f"{RELEASED}/{TAG}").exists()
    assert not repo.path(RELEASED).exists()
