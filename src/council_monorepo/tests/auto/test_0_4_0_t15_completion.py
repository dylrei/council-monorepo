"""AUTO 0.4.0 T15: a completion that creates no tag (R63-R65).

These replace the tests that the completion tagged: 0.1.0 METHOD R10, 0.2.0 AUTO R12, and the
final-review test of an interruption after the tag.
"""

from __future__ import annotations

from council_monorepo import complete_release
from council_monorepo.tests.auto.completion import (
    ARCHIVES,
    release_repo,
    run_completion,
)
from council_monorepo.tests.auto.texts import assert_in_order, skill, unbuilt
from council_monorepo.tests.method.release_repo import (
    PLAN,
    RC_BRANCH,
    STEP_DOCUMENTS,
    TAG,
    WORKING_COPY,
)


def assert_completed(repo, before: str) -> None:
    assert repo.git("rev-parse", "HEAD~1") == before
    assert repo.git("branch", "--show-current") == RC_BRANCH
    assert repo.git("log", "-1", "--format=%s") == f"Complete Release {TAG}"
    changed = repo.git("diff", "--no-renames", "--name-only", before, "HEAD")
    expected = {WORKING_COPY, PLAN, *STEP_DOCUMENTS, *ARCHIVES}
    assert set(changed.splitlines()) == expected
    assert repo.git("status", "--porcelain", "--untracked-files=all") == ""
    assert repo.git("tag", "--list") == ""


@unbuilt("T15")
def test_r63_one_commit_and_no_tag(tmp_path):
    repo = release_repo(tmp_path)
    before = repo.git("rev-parse", "HEAD")
    result = repo.complete()
    assert result.returncode == 0, result.stderr
    assert_completed(repo, before)
    assert "tagged" not in result.stdout.replace("not tagged", "")


@unbuilt("T15")
def test_r63_no_tag_from_a_worktree(tmp_path):
    checkout = release_repo(tmp_path)
    checkout.git("switch", "-q", "-c", "agent/1.0.0/rc")
    checkout.git("worktree", "add", "-q", str(tmp_path / "wt"), RC_BRANCH)
    result = run_completion(checkout.root, TAG, "--worktree", "../wt")
    assert result.returncode == 0, result.stderr
    assert checkout.git("log", "-1", "--format=%s", RC_BRANCH) == (
        f"Complete Release {TAG}"
    )
    assert checkout.git("tag", "--list") == ""


@unbuilt("T15")
def test_r63_an_interruption_once_the_commit_is_made_keeps_it(tmp_path, monkeypatch):
    repo = release_repo(tmp_path)
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "Test")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "test@example.invalid")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", "/dev/null")
    real = complete_release.run_git

    def run_git(root, *args):
        result = real(root, *args)
        if args[0] == "commit":
            raise KeyboardInterrupt
        return result

    monkeypatch.setattr(complete_release, "run_git", run_git)
    before = repo.git("rev-parse", "HEAD")
    try:
        complete_release.complete(complete_release.Release(repo.root, TAG))
    except KeyboardInterrupt:
        pass
    assert_completed(repo, before)


@unbuilt("T15")
def test_r65_the_tag_is_created_only_after_the_approval():
    text = skill("completing-a-release")
    procedure = text[text.index("## procedure") :]
    assert_in_order(
        procedure,
        "council-task export",
        "--final",
        "make complete-release tag=",
        "release-approval",
        "git tag -a <release-tag>",
        "<approved-commit>",
        "git push origin <release-tag>",
        "pr merge",
    )
    export = procedure.index("council-task export")
    assert "devcontainer" in procedure[max(0, export - 300) : export + 300]
    for old in ("git tag -d", "local tag", "stay local", "until release 0.4.0"):
        assert old not in text, old
