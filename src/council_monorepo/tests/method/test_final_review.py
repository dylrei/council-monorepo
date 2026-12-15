"""METHOD R12 fixes from the final whole-branch review: restore on any interruption, and report
a restore that itself failed. These call the completion in-process to inject the failures."""

from __future__ import annotations

import subprocess

import pytest

from council_monorepo import complete_release
from council_monorepo.tests.method.release_repo import TAG, build_release_repo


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


def interrupt_at(monkeypatch, step: str, exception: BaseException) -> None:
    """Make `run_git` raise `exception` when it reaches the git subcommand `step`."""
    real = complete_release.run_git

    def run_git(root, *args):
        if args[0] == step:
            raise exception
        return real(root, *args)

    monkeypatch.setattr(complete_release, "run_git", run_git)


@pytest.mark.parametrize("step", ["commit", "tag"])
def test_interrupt_after_checks_restores_everything(repo, monkeypatch, step):
    before = repo.snapshot()
    interrupt_at(monkeypatch, step, KeyboardInterrupt())

    with pytest.raises(KeyboardInterrupt):
        complete_release.complete(complete_release.Release(repo.root, TAG))

    assert repo.snapshot() == before


def test_unexpected_error_after_checks_restores_and_is_reported(repo, monkeypatch):
    before = repo.snapshot()
    interrupt_at(monkeypatch, "commit", UnicodeEncodeError("ascii", "x", 0, 1, "boom"))

    with pytest.raises(complete_release.CompletionError, match="boom"):
        complete_release.complete(complete_release.Release(repo.root, TAG))

    assert repo.snapshot() == before


def test_failed_restore_is_reported(repo, monkeypatch):
    interrupt_at(
        monkeypatch, "commit", complete_release.CompletionError("commit refused")
    )
    real_git = complete_release.git

    def git(root, *args):
        if args[0] == "reset":
            return subprocess.CompletedProcess(args, 128, "", "fatal: index locked")
        return real_git(root, *args)

    monkeypatch.setattr(complete_release, "git", git)

    with pytest.raises(complete_release.CompletionError) as raised:
        complete_release.complete(complete_release.Release(repo.root, TAG))

    message = str(raised.value)
    assert "commit refused" in message
    assert "restore" in message and "index locked" in message
