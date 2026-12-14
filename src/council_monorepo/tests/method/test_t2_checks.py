"""METHOD T2: `complete-release` checks (R3-R5), run against a temporary repository."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from council_monorepo.tests.method.release_repo import (
    GIT_ENV,
    PLAN,
    READMES,
    STEP_DOCUMENTS,
    TAG,
    WORKING_COPY,
    build_release_repo,
)

NOT_IMPLEMENTED = pytest.mark.xfail(
    strict=True, reason="METHOD T2 not implemented yet (Requirements step)"
)

MAKEFILE = Path(__file__).resolve().parents[4] / "Makefile"


def make(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["make", "-f", str(MAKEFILE), *args],
        cwd=cwd,
        env=GIT_ENV,
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.fixture
def repo(tmp_path):
    return build_release_repo(tmp_path)


@NOT_IMPLEMENTED
def test_r3_make_target_runs_the_completion_through_uv(repo):
    result = make(repo.root, "-n", "complete-release", f"TAG={TAG}")

    assert result.returncode == 0, result.stderr
    assert "uv run" in result.stdout
    assert f"-m council_monorepo.complete_release {TAG}" in result.stdout


@NOT_IMPLEMENTED
def test_r3_make_target_without_tag_fails_and_changes_nothing(repo):
    assert make(repo.root, "-n", "complete-release", f"TAG={TAG}").returncode == 0
    before = repo.snapshot()

    result = make(repo.root, "complete-release")

    assert result.returncode != 0
    assert repo.snapshot() == before


CHECKS = [
    "working-tree-clean",
    "on-rc-branch",
    "working-copy-testing",
    "step-documents-active",
    "tag-absent",
    "working-copy-exists",
    "plan-exists",
]


def failed_checks(stderr: str) -> dict[str, str]:
    """The failed checks reported on standard error (`METHOD R5`), by name, with their line."""
    failed = {}
    for line in stderr.splitlines():
        name, sep, _ = line.partition(": ")
        if sep and name in CHECKS:
            failed[name] = line
    return failed


def set_status(repo, relative: str, old: str, new: str) -> None:
    repo.write(
        relative,
        repo.read(relative).replace(f"\nstatus: {old}\n", f"\nstatus: {new}\n", 1),
    )


def refused(repo) -> dict[str, str]:
    """Run the completion, require a refusal that changed nothing, and return the failed checks."""
    before = repo.snapshot()
    result = repo.complete()

    assert result.returncode == 1, result.stderr
    assert repo.snapshot() == before
    return failed_checks(result.stderr)


@NOT_IMPLEMENTED
def test_r4_working_tree_must_be_clean(repo):
    repo.write(READMES[0], "# Step folder, edited and not committed\n")

    assert set(refused(repo)) == {"working-tree-clean"}


@NOT_IMPLEMENTED
def test_r4_branch_must_be_rc(repo):
    repo.git("switch", "-q", "-c", f"agent/{TAG}/plans")

    assert set(refused(repo)) == {"on-rc-branch"}


@NOT_IMPLEMENTED
def test_r4_working_copy_must_be_testing(repo):
    set_status(repo, WORKING_COPY, "TESTING", "WIP")
    repo.commit_all("Working copy back to WIP")

    assert set(refused(repo)) == {"working-copy-testing"}


@NOT_IMPLEMENTED
def test_r4_every_step_document_must_be_active(repo):
    not_active = [STEP_DOCUMENTS[1], STEP_DOCUMENTS[3]]
    for relative in not_active:
        set_status(repo, relative, "ACTIVE", "REVIEW")
    repo.commit_all("Two step documents back to REVIEW")

    failed = refused(repo)

    assert set(failed) == {"step-documents-active"}
    for relative in not_active:
        assert relative in failed["step-documents-active"]
    for relative in set(STEP_DOCUMENTS) - set(not_active):
        assert relative not in failed["step-documents-active"]


@NOT_IMPLEMENTED
def test_r4_documents_that_are_not_step_documents_are_not_checked(repo):
    # `.template.md` carries `release: 9.8.7` but is REVIEW, and `notes.md` has no `release`;
    # neither is a step document of the Release, so neither blocks the completion.
    assert "\nstatus: REVIEW\n" in repo.read(
        "council/artifacts/050_requirements/.template.md"
    )

    result = repo.complete()

    assert result.returncode == 0, result.stderr


@NOT_IMPLEMENTED
def test_r4_tag_must_not_exist(repo):
    repo.git("tag", TAG)

    assert set(refused(repo)) == {"tag-absent"}


@NOT_IMPLEMENTED
def test_r4_working_copy_must_exist(repo):
    repo.git("rm", "-q", WORKING_COPY)
    repo.git("commit", "-q", "-m", "Remove the working copy")

    failed = set(refused(repo))

    # Without the file, its status cannot be TESTING either; reporting both is allowed.
    assert "working-copy-exists" in failed
    assert failed <= {"working-copy-exists", "working-copy-testing"}


@NOT_IMPLEMENTED
def test_r4_plan_must_exist(repo):
    repo.git("rm", "-q", PLAN)
    repo.git("commit", "-q", "-m", "Remove the plan")

    assert set(refused(repo)) == {"plan-exists"}


@NOT_IMPLEMENTED
def test_r5_every_failed_check_is_reported(repo):
    set_status(repo, STEP_DOCUMENTS[0], "ACTIVE", "REVIEW")
    repo.commit_all("A step document back to REVIEW")
    repo.git("tag", TAG)
    repo.git("switch", "-q", "-c", "elsewhere")
    repo.write(READMES[0], "# Step folder, edited and not committed\n")

    failed = refused(repo)

    assert set(failed) == {
        "working-tree-clean",
        "on-rc-branch",
        "step-documents-active",
        "tag-absent",
    }
