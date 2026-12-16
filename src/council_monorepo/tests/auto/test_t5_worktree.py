"""AUTO T5: `WORKTREE` makes the worktree the completion's root (R14-R17).

Each test builds a temporary repository whose Release Branch is checked out in a linked worktree,
while the "current checkout" (the main worktree) is on another branch.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pytest

from council_monorepo.tests.auto.completion import (
    ARCHIVES,
    failed_names,
    failure_lines,
    make,
    release_repo,
    run_completion,
    snapshot_without_tags,
)
from council_monorepo.tests.method.release_repo import (
    RC_BRANCH,
    STEP_DOCUMENTS,
    TAG,
    WORKING_COPY,
    ReleaseRepo,
)

OTHER_BRANCH = "agent/1.0.0/rc"


@dataclass
class Setup:
    checkout: ReleaseRepo
    worktree: ReleaseRepo


def with_worktree(tmp_path: Path) -> Setup:
    checkout = release_repo(tmp_path)
    checkout.git("switch", "-q", "-c", OTHER_BRANCH)
    path = tmp_path / "wt"
    checkout.git("worktree", "add", "-q", str(path), RC_BRANCH)
    return Setup(checkout, ReleaseRepo(path, checkout.origin))


def worktrees(repo: ReleaseRepo) -> str:
    """The worktrees and their branches. Each one's `HEAD` line is left out: a successful
    completion commits in the worktree (R15), which moves its HEAD without adding or removing a
    worktree."""
    return "\n".join(
        line
        for line in repo.git("worktree", "list", "--porcelain").splitlines()
        if not line.startswith("HEAD ")
    )


@pytest.mark.xfail(
    strict=True,
    reason="AUTO R14: the Makefile is outside the Implementation grant (Q1)",
)
def test_r14_make_passes_worktree_and_a_relative_path_is_resolved(tmp_path):
    setup = with_worktree(tmp_path)

    with_option = make(
        setup.checkout.root, "-n", "complete-release", f"TAG={TAG}", "WORKTREE=../wt"
    )
    without = make(setup.checkout.root, "-n", "complete-release", f"TAG={TAG}")

    assert with_option.returncode == 0, with_option.stderr
    assert "uv run" in with_option.stdout
    assert f"-m council_monorepo.complete_release {TAG} --worktree ../wt" in (
        with_option.stdout
    )
    assert without.returncode == 0, without.stderr
    assert f"-m council_monorepo.complete_release {TAG}" in without.stdout
    assert "--worktree" not in without.stdout

    result = run_completion(setup.checkout.root, TAG, "--worktree", "../wt")

    assert result.returncode == 0, result.stderr
    assert "\nstatus: RELEASED\n" in setup.worktree.read(WORKING_COPY)


def test_r15_checks_and_actions_run_in_the_worktree(tmp_path):
    setup = with_worktree(tmp_path)
    checkout_before = snapshot_without_tags(setup.checkout)
    rc_before = setup.worktree.git("rev-parse", "HEAD")

    result = run_completion(
        setup.checkout.root, TAG, "--worktree", str(setup.worktree.root)
    )

    assert result.returncode == 0, result.stderr
    wt = setup.worktree
    assert wt.git("branch", "--show-current") == RC_BRANCH
    assert wt.git("rev-parse", "HEAD~1") == rc_before
    assert wt.git("log", "-1", "--format=%s") == f"Complete Release {TAG}"
    assert "\nstatus: RELEASED\n" in wt.read(WORKING_COPY)
    for path, archived in zip(STEP_DOCUMENTS, ARCHIVES, strict=True):
        assert not wt.path(path).exists()
        assert "\nstatus: COMPLETED\n" in wt.read(archived)
    assert wt.git("status", "--porcelain", "--untracked-files=all") == ""
    assert setup.checkout.git("tag", "--list") == TAG
    assert setup.checkout.git("rev-parse", f"{TAG}^{{commit}}") == wt.git(
        "rev-parse", "HEAD"
    )
    assert snapshot_without_tags(setup.checkout) == checkout_before


def test_r15_checks_are_made_in_the_worktree(tmp_path):
    setup = with_worktree(tmp_path)
    # The current checkout is dirty and off the Release Branch; the worktree is neither.
    setup.checkout.write("scratch.txt", "uncommitted\n")
    result = run_completion(
        setup.checkout.root, TAG, "--worktree", str(setup.worktree.root)
    )
    assert result.returncode == 0, result.stderr

    dirty = with_worktree(tmp_path / "dirty")
    dirty.worktree.write("scratch.txt", "uncommitted\n")
    before = dirty.worktree.snapshot()
    result = run_completion(
        dirty.checkout.root, TAG, "--worktree", str(dirty.worktree.root)
    )
    assert result.returncode == 1, result.stderr
    assert failed_names(result.stderr) == ["working-tree-clean"]
    assert dirty.worktree.snapshot() == before


def test_r16_the_worktree_must_belong_to_this_repository(tmp_path):
    setup = with_worktree(tmp_path / "ours")
    stranger = release_repo(tmp_path / "theirs")
    checkout_before = setup.checkout.snapshot()
    stranger_before = stranger.snapshot()

    result = run_completion(setup.checkout.root, TAG, "--worktree", str(stranger.root))

    assert result.returncode == 1, result.stderr
    assert failed_names(result.stderr) == ["worktree-of-this-repository"]
    assert setup.checkout.snapshot() == checkout_before
    assert stranger.snapshot() == stranger_before

    not_git = tmp_path / "plain"
    not_git.mkdir()
    result = run_completion(setup.checkout.root, TAG, "--worktree", str(not_git))

    assert result.returncode == 1, result.stderr
    names = failed_names(result.stderr)
    assert names[-1] == "worktree-of-this-repository"
    assert len(names) > 1
    assert list(not_git.iterdir()) == []
    assert setup.checkout.snapshot() == checkout_before


def test_r16_the_checkouts_main_worktree_passes(tmp_path):
    setup = with_worktree(tmp_path)
    # Swap roles: run from the linked worktree, completing the main worktree.
    setup.worktree.git("switch", "-q", "-c", "agent/1.0.0/plans")
    setup.checkout.git("switch", "-q", RC_BRANCH)

    result = run_completion(
        setup.worktree.root, TAG, "--worktree", str(setup.checkout.root)
    )

    assert result.returncode == 0, result.stderr
    assert "worktree-of-this-repository" not in result.stderr
    assert setup.checkout.git("tag", "--list") == TAG


def test_r17_no_worktree_is_created_or_removed(tmp_path):
    setup = with_worktree(tmp_path / "ok")
    before = worktrees(setup.checkout)
    result = run_completion(
        setup.checkout.root, TAG, "--worktree", str(setup.worktree.root)
    )
    assert result.returncode == 0, result.stderr
    assert worktrees(setup.checkout) == before

    failing = with_worktree(tmp_path / "failing")
    failing.worktree.git("tag", TAG)
    before = worktrees(failing.checkout)
    result = run_completion(
        failing.checkout.root, TAG, "--worktree", str(failing.worktree.root)
    )
    assert result.returncode == 1, result.stderr
    assert failure_lines(result.stderr)
    assert worktrees(failing.checkout) == before
