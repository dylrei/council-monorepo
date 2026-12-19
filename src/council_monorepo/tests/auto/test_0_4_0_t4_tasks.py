"""AUTO 0.4.0 T4: create, list, and show a Task (R12-R20)."""

from __future__ import annotations

import re
import string

import pytest

from council_monorepo.tests.auto.completion import ROOT
from council_monorepo.tests.auto.devcontainer_repo import (
    AGENTS,
    MakeRepo,
    environment,
    exec_call,
    mounts,
    project,
    sets_variable,
)
from council_monorepo.tests.auto.task_repo import BRANCH, OPERATOR, TaskRepo
from council_monorepo.tests.auto.texts import unbuilt

SOURCE = ROOT / "src/council_monorepo"


@pytest.fixture
def repo(tmp_path):
    return TaskRepo(tmp_path)


@unbuilt("T4")
def test_r12_the_image_installs_council_task_and_only_it_uses_the_database():
    assert "council-task" in (ROOT / ".devcontainer/Dockerfile").read_text()
    users = [
        path.name
        for path in SOURCE.rglob("*.py")
        if "tests" not in path.relative_to(SOURCE).parts
        and re.search(r"\bsqlite3\b", path.read_text())
    ]
    assert users and all(name.startswith("council_task") for name in users), users


def shared_volumes(repo: MakeRepo, index: str) -> dict[str, str]:
    """Each volume devcontainer `index` mounts, by its target, with its variables filled in."""
    result = repo.make("start", f"INDEX={index}")
    assert result.returncode == 0, result.output
    up = next(c for c in result.tool_calls("docker") if "up" in c.argv)

    def fill(text: str) -> str:
        text = re.sub(
            r"\$\{(\w+):?-([^}]*)\}", lambda m: up.env.get(m[1]) or m[2], text
        )
        return string.Template(text).substitute(up.env)

    found = mounts(repo.rendered_compose())
    return {m.target: fill(m.source) for m in found if m.type == "volume"}


@unbuilt("T4")
def test_r13_devcontainers_share_the_tasks_except_the_staging_one(tmp_path):
    repo = MakeRepo(tmp_path)
    assert repo.make("setup", env=repo.setup_env()).returncode == 0
    variables = environment(repo.rendered_compose())
    tasks = variables["COUNCIL_TASKS_DIR"]
    clones = variables["COUNCIL_TASK_CLONES_DIR"]
    for index, names in [
        ("0", ("council-tasks", "council-task-clones")),
        ("3", ("council-tasks", "council-task-clones")),
        ("99", ("council-99-tasks", "council-99-task-clones")),
    ]:
        volumes = shared_volumes(repo, index)
        assert (volumes[tasks], volumes[clones]) == names
        assert f"council-{index}-clone" in volumes.values()


@unbuilt("T4")
def test_r14_create_makes_a_draft_task_owned_by_the_actor(repo):
    name = repo.create("hamilton", "--reviewers", "rosalind", agent="enoch")
    assert name == "HAM-T1"
    task = repo.show(name)
    assert task["status"] == "DRAFT"
    assert task["owner"] == "enoch" and task["author"] == "hamilton"
    assert task["reviewers"] == ["rosalind"]
    assert task["branch"] == BRANCH and task["title"] == "A Task"
    assert task["body"].strip() == "Do the work."
    assert task["waits_for"] == "author" and task["held"] is None
    assert task["claimed"] is False

    second = repo.create("rosalind", "--from", name, "--waits-for", name)
    assert repo.show(second)["waits_for"] == [name]
    assert set(repo.show(second)["family"]) == {name, second}


@unbuilt("T4")
def test_r14_create_reads_the_body_from_a_file(repo, tmp_path):
    body = tmp_path / "body.md"
    body.write_text("From a file.\n")
    name = repo.create("hamilton", "--body-file", str(body))
    assert repo.show(name)["body"].strip() == "From a file."


@unbuilt("T4")
def test_r14_create_can_ask_the_operator_in_the_same_change(repo):
    args = ("--ask-operator", "Is the PR approved?")
    name = repo.create("enoch", *args, agent="rosalind")
    task = repo.show(name)
    assert task["status"] == "DRAFT" and task["waits_for"] == "operator"
    (question,) = task["questions"]
    assert question["id"] == "Q1" and question["text"] == "Is the PR approved?"
    assert question["answer"] is None
    repo.refused("answer", name, "Q1", "Yes", agent="rosalind")
    repo.ok("answer", name, "Q1", "Yes")
    assert repo.show(name)["waits_for"] == "author"


@unbuilt("T4")
def test_r15_the_agent_code_comes_from_the_profile(repo):
    repo.write_profile("rosalind", "agent-code: RSL\n")
    assert repo.create("rosalind") == "RSL-T1"
    assert repo.create("jefferson") == "JEF-T1"


@unbuilt("T4")
def test_r15_colliding_agent_codes_are_refused(repo):
    repo.write_profile("hambone")
    args = ("create", "--branch", BRANCH, "--title", "A Task", "--author")
    assert "HAM" in repo.refused(*args, "hambone")
    repo.write_profile("hambone", "agent-code: HBN\n")
    assert repo.create("hambone") == "HBN-T1"


@unbuilt("T4")
def test_r16_serials_do_not_repeat_when_created_at_the_same_time(repo):
    args = ("create", "--author", "hamilton", "--branch", BRANCH, "--title", "One")
    processes = [repo.start("council_task", *args, env=repo.env()) for _ in range(6)]
    names = []
    for process in processes:
        output, errors = process.communicate(timeout=60)
        assert process.returncode == 0, errors
        names.append(output.strip())
    assert sorted(names) == [f"HAM-T{n}" for n in range(1, 7)]
    assert repo.create("rosalind") == "ROS-T1"


@unbuilt("T4")
def test_r16_a_new_database_continues_the_exported_serials(repo):
    folder = "council/artifacts/000_tasks/hamilton"
    repo.write(f"{folder}/9.8.6-HAM-T4.md", "exported\n")
    repo.commit("Exported on main")
    repo.git("push", "-q", "origin", "HEAD:refs/heads/main")
    repo.git("switch", "-q", "--detach")
    repo.write(f"{folder}/9.8.7-HAM-T12.md", "exported\n")
    repo.commit("Exported on another branch")
    repo.git("push", "-q", "origin", "HEAD:refs/heads/agent/9.8.7/plans")
    repo.git("fetch", "-q", "origin")
    repo.git("switch", "-q", "main")
    assert repo.create("hamilton") == "HAM-T13"
    assert repo.create("hamilton") == "HAM-T14"


@unbuilt("T4")
def test_r17_list_shows_what_each_open_task_waits_for(repo):
    first = repo.create("hamilton")
    second = repo.create("rosalind", "--waits-for", first)
    tasks = repo.list()
    assert set(tasks) == {first, second}
    assert tasks[first]["waits_for"] == "author"
    assert tasks[second]["waits_for"] == [first]
    for task in tasks.values():
        assert task["status"] == "DRAFT"
        assert task["held"] is None and task["claimed"] is False
    repo.complete(first, "hamilton")
    assert set(repo.list()) == {second}
    assert set(repo.list("--all")) == {first, second}
    text = repo.ok("list")
    assert second in text and "DRAFT" in text
    assert "A Task" in repo.ok("show", second)


@unbuilt("T4")
@pytest.mark.parametrize("agent", AGENTS)
def test_r18_make_agent_names_the_agent_in_the_devcontainer(tmp_path, agent):
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    result = repo.make(agent, env=repo.env(FAKE_RUNNING="council-0"))
    assert result.returncode == 0, result.output
    assert sets_variable(exec_call(result), "COUNCIL_AGENT", agent)


@unbuilt("T4")
@pytest.mark.parametrize("agent", ["jefferson", "enoch"])
def test_r18_make_agent_names_the_agent_on_the_host(tmp_path, agent):
    repo = MakeRepo(tmp_path, fake_launcher=True)
    result = repo.make(agent, "LOCAL=1")
    assert result.returncode == 0, result.output
    (call,) = result.calls  # `claude`, or Enoch's launcher
    assert call.env.get("COUNCIL_AGENT") == agent


@unbuilt("T4")
def test_r18_with_no_agent_the_actor_is_the_one_operator(repo):
    name = repo.create("hamilton")
    task = repo.show(name)
    assert task["owner"] == OPERATOR
    assert task["history"][0]["actor"] == OPERATOR
    assert repo.show(repo.create(agent="enoch"))["history"][0]["actor"] == "enoch"
    repo.write_operators(OPERATOR, "@another")
    repo.refused("hold", name, "Wait")


@unbuilt("T4")
def test_r19_make_remove_removes_the_staging_devcontainers_tasks(tmp_path):
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    result = repo.make("remove", "INDEX=99", env=repo.env(FAKE_RUNNING="council-99"))
    assert result.returncode == 0, result.output
    down, *removals = result.docker_calls_other_than_ps()
    assert project(down) == "council-99" and down.argv[-1] == "down"
    assert all(call.argv[:2] == ["volume", "rm"] for call in removals)
    removed = {arg for call in removals for arg in call.argv[2:]}
    assert {"council-99-clone", "council-99-tasks"} <= removed
    assert removed <= {"council-99-clone", "council-99-tasks", "council-99-task-clones"}


@unbuilt("T4")
def test_r20_refused_commands_change_nothing(repo):
    name = repo.create("hamilton")
    refused = [
        ("show", "HAM-T99"),
        ("ask", "HAM-T99", "Which?"),
        ("status", name, "ACTIVE"),
        ("answer", name, "Q1", "No such question"),
        ("create", "--author", "nobody", "--branch", BRANCH, "--title", "A Task"),
        ("create", "--author", "enoch", "--branch", "topic", "--title", "A Task"),
    ]
    for args in refused:
        repo.refused(*args)
