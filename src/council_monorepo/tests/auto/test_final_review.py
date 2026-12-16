"""AUTO 0.2.0 final whole-branch review fixes. These call the completion in-process to inject an
interruption at a chosen moment."""

from __future__ import annotations

import pytest

from council_monorepo import complete_release
from council_monorepo.tests.method.release_repo import (
    RC_BRANCH,
    TAG,
    WORKING_COPY,
    build_release_repo,
)


@pytest.fixture
def repo(tmp_path, monkeypatch):
    repo = build_release_repo(tmp_path)
    for key in (
        "GIT_AUTHOR_NAME",
        "GIT_AUTHOR_EMAIL",
        "GIT_COMMITTER_NAME",
        "GIT_COMMITTER_EMAIL",
    ):
        monkeypatch.setenv(key, "test@example.invalid" if "EMAIL" in key else "Test")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", "/dev/null")
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    return repo


def test_interrupt_after_the_tag_is_written_keeps_the_completion(repo, monkeypatch):
    """Ctrl-C reaching the process after `git tag` has written the tag MUST NOT reset the branch
    under it: tags are never moved or deleted, so the completed commit stays on the branch."""
    real = complete_release.run_git

    def run_git(root, *args):
        result = real(root, *args)
        if args[0] == "tag":
            raise KeyboardInterrupt
        return result

    monkeypatch.setattr(complete_release, "run_git", run_git)
    before = repo.git("rev-parse", "HEAD")

    complete_release.complete(complete_release.Release(repo.root, TAG))

    head = repo.git("rev-parse", "HEAD")
    assert repo.git("rev-parse", "HEAD~1") == before
    assert repo.git("rev-parse", f"{TAG}^{{commit}}") == head
    assert repo.git("branch", "--show-current") == RC_BRANCH
    assert "\nstatus: RELEASED\n" in repo.read(WORKING_COPY)
    assert repo.git("status", "--porcelain", "--untracked-files=all") == ""
