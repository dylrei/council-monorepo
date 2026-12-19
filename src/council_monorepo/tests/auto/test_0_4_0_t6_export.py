"""AUTO 0.4.0 T6: export completed Tasks (R29-R31)."""

from __future__ import annotations

import pytest

from council_monorepo.tests.auto.task_repo import TaskRepo
from council_monorepo.tests.auto.texts import unbuilt
from council_monorepo.tests.scripts import frontmatter

TASKS = "council/artifacts/000_tasks"
EXPORT = ("export", "--release", "9.8.7")


@pytest.fixture
def repo(tmp_path):
    return TaskRepo(tmp_path)


def exported(repo: TaskRepo) -> list[str]:
    folder = repo.clone / TASKS
    return sorted(str(p.relative_to(folder)) for p in folder.rglob("*.md"))


@unbuilt("T6")
def test_r29_completed_tasks_are_exported_once(repo):
    name = repo.create("hamilton", agent="enoch")
    repo.ok("ask", name, "Which color?", agent="hamilton")
    repo.ok("answer", name, "Q1", "Blue", agent="enoch")
    repo.complete(name, "hamilton")
    other = repo.create("hamilton", branch="agent/9.9.0/plans")
    repo.complete(other, "hamilton")

    repo.ok(*EXPORT)
    assert exported(repo) == ["hamilton/9.8.7-HAM-T1.md"]
    path = repo.clone / TASKS / "hamilton/9.8.7-HAM-T1.md"
    text = path.read_text()
    for marker in ("Do the work.", "Which color?", "Blue", "REVIEW", "COMPLETED"):
        assert marker in text, marker

    path.write_text("kept as it is\n")
    repo.ok(*EXPORT)
    assert path.read_text() == "kept as it is\n"


@unbuilt("T6")
def test_r30_open_tasks_are_named_and_final_refuses_them(repo):
    done, still_open = repo.create("hamilton"), repo.create("rosalind")
    repo.complete(done, "hamilton")
    result = repo.task(*EXPORT)
    assert result.returncode == 0, result.stderr
    assert still_open in result.stdout and exported(repo) == [
        "hamilton/9.8.7-HAM-T1.md"
    ]
    final = repo.task(*EXPORT, "--final")
    assert final.returncode != 0
    assert still_open in final.stdout + final.stderr
    repo.complete(still_open, "rosalind")
    repo.ok(*EXPORT, "--final")


@unbuilt("T6")
def test_r31_exported_files_pass_the_frontmatter_validation(repo):
    uat = "agent/uat/9.8.7/intent"
    for name, agent in [
        (repo.create("hamilton", "--reviewers", "rosalind"), "hamilton"),
        (repo.create("rosalind", agent="enoch", branch=uat), "rosalind"),
    ]:
        repo.complete(name, agent)
    repo.ok(*EXPORT)
    assert len(exported(repo)) == 2
    assert [e for e in frontmatter.validate(repo.clone) if TASKS in e] == []
