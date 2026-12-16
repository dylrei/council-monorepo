"""AUTO T4: tag logging on UAT-form branches (R10-R13), on a temporary repository."""

from __future__ import annotations

import pytest

from council_monorepo.tests.auto.completion import (
    ROOT,
    failed_names,
    release_repo,
    run_completion,
)
from council_monorepo.tests.method.release_repo import (
    GIT_ENV,
    RC_BRANCH,
    STEP_DOCUMENTS,
    TAG,
    WORKING_COPY,
)

UAT_RC = f"agent/uat/{TAG}/rc"
WOULD_RUN = f'would run: git tag -a {TAG} -m "Release {TAG}"'
MAKE_RELEASE = ROOT / "council/repos/council/agent-skills/make-release/SKILL.md"


def uat_repo(tmp_path, branch: str = UAT_RC):
    repo = release_repo(tmp_path)
    repo.git("branch", "-m", RC_BRANCH, branch)
    return repo


def test_r10_on_rc_branch_accepts_the_uat_form_and_tag_absent_still_runs(tmp_path):
    passing = uat_repo(tmp_path / "uat-rc")
    result = passing.complete()
    assert result.returncode == 0, result.stderr

    for name, branch in [
        ("uat-plans", f"agent/uat/{TAG}/plans"),
        ("uat-other-tag", "agent/uat/1.2.3/rc"),
        ("uat-main", f"agent/uat/{TAG}/main"),
    ]:
        repo = uat_repo(tmp_path / name, branch)
        before = repo.snapshot()
        result = repo.complete()
        assert result.returncode == 1, (branch, result.stderr)
        assert failed_names(result.stderr) == ["on-rc-branch"], branch
        assert repo.snapshot() == before

    tagged = uat_repo(tmp_path / "uat-tagged")
    tagged.git("tag", TAG)
    before = tagged.snapshot()
    result = tagged.complete()
    assert result.returncode == 1, result.stderr
    assert failed_names(result.stderr) == ["tag-absent"]
    assert tagged.snapshot() == before


def test_r11_uat_form_logs_the_tag_command_instead_of_tagging(tmp_path):
    repo = uat_repo(tmp_path)
    before = repo.git("rev-parse", "HEAD")

    result = repo.complete()

    assert result.returncode == 0, result.stderr
    assert WOULD_RUN in result.stdout.splitlines()
    assert repo.git("tag", "--list") == ""
    assert repo.git("rev-parse", "HEAD~1") == before
    assert repo.git("log", "-1", "--format=%s") == f"Complete Release {TAG}"
    assert repo.git("branch", "--show-current") == UAT_RC
    assert "\nstatus: RELEASED\n" in repo.read(WORKING_COPY)
    assert not repo.path(STEP_DOCUMENTS[0]).exists()  # archived (R6)


def test_r12_only_the_branch_form_decides_whether_it_tags(tmp_path):
    # Variables a "no tag" switch might plausibly use: they MUST NOT stop the usual tagging.
    env = {**GIT_ENV, "UAT": "1", "COUNCIL_UAT": "1", "NO_TAG": "1", "DRY_RUN": "1"}
    uat = uat_repo(tmp_path / "uat")
    usual = release_repo(tmp_path / "usual")

    uat_result = run_completion(uat.root, TAG)
    usual_result = run_completion(usual.root, TAG, env=env)

    assert uat_result.returncode == 0, uat_result.stderr
    assert uat.git("tag", "--list") == ""
    assert usual_result.returncode == 0, usual_result.stderr
    assert usual.git("tag", "--list") == TAG
    assert usual.git("cat-file", "-t", TAG) == "tag"
    assert WOULD_RUN not in usual_result.stdout


@pytest.mark.xfail(
    strict=True,
    reason="AUTO R13: make-release is outside the Implementation grant (Q1)",
)
def test_r13_make_release_logs_instead_of_tagging_on_the_uat_form():
    text = MAKE_RELEASE.read_text()
    start = text.index("\n## Tagging the Release Candidate\n")
    end = text.index("\n## ", start + 1)
    section = text[start:end]

    assert "agent/uat/" in section
    assert "log" in section.lower()
    assert "git tag" in section
