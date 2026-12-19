"""AUTO T4: tag logging on UAT-form branches (R10-R13), on a temporary repository."""

from __future__ import annotations

from council_monorepo.tests.auto.completion import (
    failed_names,
    release_repo,
)
from council_monorepo.tests.method.release_repo import (
    RC_BRANCH,
    STEP_DOCUMENTS,
    TAG,
    WORKING_COPY,
)

UAT_RC = f"agent/uat/{TAG}/rc"
WOULD_RUN = f'would run: git tag -a {TAG} -m "Release {TAG}"'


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
