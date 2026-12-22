"""Tests for the `owner` and profile rules in the frontmatter validation."""

import subprocess
from pathlib import Path

from council_monorepo.tests.scripts.frontmatter import validate

PROFILE = (
    "---\nname: {name}\ndisplay-name: {title}\nversion: 0.1.0\nstatus: REVIEW\n---\n"
)


def write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def make_repo(root: Path) -> None:
    write(
        root,
        "council/repos/council/agents/enoch/PROFILE.md",
        PROFILE.format(name="enoch", title="Enoch"),
    )


def test_profile_without_owner_is_valid(tmp_path: Path) -> None:
    make_repo(tmp_path)
    assert validate(tmp_path) == []


def test_owner_naming_an_agent_is_valid(tmp_path: Path) -> None:
    make_repo(tmp_path)
    write(
        tmp_path,
        "council/MAIN.md",
        "---\nname: main\nstatus: REVIEW\nowner: enoch\n---\n",
    )
    assert validate(tmp_path) == []


def test_owner_naming_an_unknown_agent_is_an_error(tmp_path: Path) -> None:
    make_repo(tmp_path)
    write(
        tmp_path,
        "council/MAIN.md",
        "---\nname: main\nstatus: REVIEW\nowner: nobody\n---\n",
    )
    errors = validate(tmp_path)
    assert len(errors) == 1
    assert "council/MAIN.md: `owner` is 'nobody'" in errors[0]


def test_owner_as_operator_handle_is_valid(tmp_path: Path) -> None:
    make_repo(tmp_path)
    write(
        tmp_path,
        "council/MAIN.md",
        '---\nname: main\nstatus: REVIEW\nowner: "@dylrei"\n---\n',
    )
    assert validate(tmp_path) == []


def test_released_step_document_may_be_completed(tmp_path: Path) -> None:
    make_repo(tmp_path)
    write(
        tmp_path,
        "council/releases/released/0.1.0/020_intent-0_1_0-INFRA.md",
        "---\nname: 0_1_0-INFRA\nstatus: COMPLETED\n---\n",
    )
    assert validate(tmp_path) == []


def test_release_plan_may_not_be_completed(tmp_path: Path) -> None:
    make_repo(tmp_path)
    write(
        tmp_path,
        "council/releases/release-0_1_0.md",
        "---\nname: release-0_1_0\nstatus: COMPLETED\n---\n",
    )
    assert len(validate(tmp_path)) == 1


def test_owner_may_be_an_operator_handle_with_author_and_reviewers(
    tmp_path: Path,
) -> None:
    make_repo(tmp_path)
    write(
        tmp_path,
        "council/MAIN.md",
        '---\nname: main\nstatus: REVIEW\nowner: "@dylrei"\nauthor: enoch\n'
        "reviewers: [enoch]\n---\n",
    )
    assert validate(tmp_path) == []


def test_author_without_owner_is_an_error(tmp_path: Path) -> None:
    make_repo(tmp_path)
    write(
        tmp_path,
        "council/MAIN.md",
        "---\nname: main\nstatus: REVIEW\nauthor: enoch\n---\n",
    )
    errors = validate(tmp_path)
    assert len(errors) == 1
    assert "only allowed on a file with an `owner`" in errors[0]


def test_unknown_reviewer_is_an_error(tmp_path: Path) -> None:
    make_repo(tmp_path)
    write(
        tmp_path,
        "council/MAIN.md",
        "---\nname: main\nstatus: REVIEW\nowner: enoch\nreviewers: [nobody]\n---\n",
    )
    assert len(validate(tmp_path)) == 1


def test_malformed_operator_handle_is_an_error(tmp_path: Path) -> None:
    make_repo(tmp_path)
    write(
        tmp_path,
        "council/MAIN.md",
        '---\nname: main\nstatus: REVIEW\nowner: "@dyl rei"\n---\n',
    )
    assert len(validate(tmp_path)) == 1


def test_task_may_be_completed(tmp_path: Path) -> None:
    make_repo(tmp_path)
    write(
        tmp_path,
        "council/artifacts/000_tasks/enoch/0.2.0-ENO-T1.md",
        "---\nname: 0.2.0-ENO-T1\nstatus: COMPLETED\nowner: enoch\nauthor: enoch\n"
        "branch: agent/0.2.0/implementation\n---\n",
    )
    assert validate(tmp_path) == []


def test_task_without_branch_is_an_error(tmp_path: Path) -> None:
    make_repo(tmp_path)
    write(
        tmp_path,
        "council/artifacts/000_tasks/enoch/0.2.0-ENO-T2.md",
        "---\nname: 0.2.0-ENO-T2\nstatus: DRAFT\nowner: enoch\nauthor: enoch\n---\n",
    )
    errors = validate(tmp_path)
    assert len(errors) == 1
    assert "`branch`" in errors[0]


def test_task_with_malformed_branch_is_an_error(tmp_path: Path) -> None:
    make_repo(tmp_path)
    write(
        tmp_path,
        "council/artifacts/000_tasks/enoch/0.2.0-ENO-T3.md",
        "---\nname: 0.2.0-ENO-T3\nstatus: DRAFT\nowner: enoch\nbranch: main\n---\n",
    )
    assert len(validate(tmp_path)) == 1


def test_worktrees_are_not_validated(tmp_path: Path) -> None:
    """A worktree at `.worktrees/` (AUTO D2) holds another branch's files, e.g. 0.1.0's working
    copy at `TESTING`, a status allowed only by its own location; they MUST NOT fail this
    checkout's validation."""
    make_repo(tmp_path)
    write(
        tmp_path,
        ".worktrees/0.1.0/council/artifacts/010_releases/release-0_1_0.md",
        "---\nname: release-0_1_0\nstatus: TESTING\n---\n",
    )
    assert validate(tmp_path) == []


def git_init(root: Path) -> None:
    subprocess.run(["git", "init", "-q", str(root)], check=True)


def test_files_git_ignores_are_not_validated(tmp_path: Path) -> None:
    """A folder `.gitignore` names (e.g. `.uv-cache/`, where a package's own Markdown lands) is
    not this repository's content, whatever its name."""
    git_init(tmp_path)
    make_repo(tmp_path)
    write(tmp_path, ".gitignore", ".uv-cache/\nscratch/\n")
    write(tmp_path, ".uv-cache/pkg/NOTES.md", "no frontmatter\n")
    write(tmp_path, "scratch/draft.md", "no frontmatter\n")
    assert validate(tmp_path) == []


def test_untracked_files_git_does_not_ignore_are_validated(tmp_path: Path) -> None:
    git_init(tmp_path)
    make_repo(tmp_path)
    write(tmp_path, "notes.md", "no frontmatter\n")
    assert validate(tmp_path) == [
        "notes.md: missing frontmatter (required except in README.md files)"
    ]


def test_tracked_files_deleted_from_the_work_tree_are_not_validated(
    tmp_path: Path,
) -> None:
    git_init(tmp_path)
    make_repo(tmp_path)
    write(tmp_path, "gone.md", "no frontmatter\n")
    subprocess.run(["git", "-C", str(tmp_path), "add", "gone.md"], check=True)
    (tmp_path / "gone.md").unlink()
    assert validate(tmp_path) == []
