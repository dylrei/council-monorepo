"""AUTO 0.4.0 T7: `make <agent> TASK=<id>` in the Task's clone (R32-R37).

A real session on a Task is also verified by live check LC5 (`050_requirements/0_4_0-AUTO.md`).
"""

from __future__ import annotations

from pathlib import Path

import pytest

from council_monorepo.tests.auto.devcontainer_repo import (
    AGENTS,
    MakeRepo,
    after_service,
    exec_call,
    option,
    project,
    runs_as_council,
    sets_variable,
)
from council_monorepo.tests.auto.task_repo import (
    BRANCH,
    OPERATOR,
    SUBMODULE,
    TaskRepo,
    ask,
)
from council_monorepo.tests.auto.texts import unbuilt

COMMIT = "echo work > work.txt && git add -A && git commit -q -m Work"


@pytest.fixture
def repo(tmp_path):
    return TaskRepo(tmp_path)


@unbuilt("T7")
@pytest.mark.parametrize("agent", AGENTS)
def test_r32_make_agent_starts_a_session_on_the_task(tmp_path, agent):
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    env = repo.env(FAKE_RUNNING="council-2")
    result = repo.make(agent, "TASK=HAM-T1", "INDEX=2", env=env)
    assert result.returncode == 0, result.output
    call = exec_call(result)
    assert project(call) == "council-2" and runs_as_council(call)
    assert "-T" not in call.argv
    assert sets_variable(call, "COUNCIL_AGENT", agent)
    command = after_service(call)
    assert Path(command[0]).name == "council-task-session"
    assert command[1:] == [agent, "HAM-T1"]


@unbuilt("T7")
def test_r32_the_session_reports_on_the_task_and_waits(repo):
    name = repo.create("hamilton")
    result = repo.session("hamilton", name, ask(name))
    assert result.returncode == 0, result.stderr
    (call,) = repo.claude_calls()
    arguments = call["argv"]
    assert option(arguments, "--name") == "hamilton"
    assert option(arguments, "--settings") == ".claude/hamilton-settings.json"
    system = option(arguments, "--append-system-prompt")
    assert system and "You are Hamilton, a Council Agent" in system
    prompt = arguments[-1]
    assert f"council-task show {name}" in prompt
    assert "next steps" in prompt and "wait" in prompt.lower()
    assert "-p" not in arguments and "--print" not in arguments
    assert call["env"]["COUNCIL_AGENT"] == "hamilton"
    assert "COUNCIL_DISPATCH" not in call["env"]


@unbuilt("T7")
def test_r32_enoch_still_goes_through_the_launcher(repo):
    """With no terminal and an old cache, only the launcher stops the session (R45)."""
    repo.write_cache(age_hours=6)
    hamiltons, enochs = repo.create("hamilton"), repo.create("enoch")
    repo.session("hamilton", hamiltons, ask(hamiltons))
    assert len(repo.claude_calls()) == 1
    assert repo.session("enoch", enochs).returncode == 75
    assert len(repo.claude_calls()) == 1


@unbuilt("T7")
def test_r33_the_clone_is_on_the_tasks_branch_with_its_submodules(repo):
    name = repo.create("hamilton")
    script = (
        "git branch --show-current; git remote get-url origin;"
        " git config --get-regexp '^branch\\.' | wc -l; git submodule status"
    )
    result = repo.session("hamilton", name, f"({script}) > '{repo.root}/seen'")
    assert result.returncode == 0, result.stderr
    branch, origin, tracking, submodule = (
        (repo.root / "seen").read_text().rstrip("\n").split("\n")
    )
    assert branch == BRANCH and origin == str(repo.origin)
    assert tracking.strip() == "0"
    pinned = repo.git("rev-parse", f"HEAD:{SUBMODULE}")
    assert submodule.startswith(f" {pinned} {SUBMODULE}")
    (call,) = repo.claude_calls()
    assert Path(call["cwd"]).resolve() == (repo.clones / name).resolve()


@unbuilt("T7")
@pytest.mark.parametrize(
    "script",
    [
        "true",
        f"{COMMIT} && git push -q origin {BRANCH}",
        "mkdir ignored && echo x > ignored/file",
    ],
    ids=["nothing-done", "pushed", "ignored-files"],
)
def test_r34_a_clean_and_pushed_clone_is_removed(repo, script):
    name = repo.create("hamilton")
    result = repo.session("hamilton", name, f"{script} && {ask(name)}")
    assert result.returncode == 0, result.stderr
    assert not (repo.clones / name).exists()
    task = repo.show(name)
    assert task["held"] is None and task["clone"] is None


@unbuilt("T7")
@pytest.mark.parametrize(
    "script",
    [
        COMMIT,
        "echo new > untracked.txt",
        "echo more >> .gitignore",
        "echo more >> .gitignore && git stash -q",
        f"git switch -q -c side && {COMMIT} && git switch -q {BRANCH}",
        f"git switch -q --detach && {COMMIT}",
    ],
    ids=[
        "commit",
        "untracked",
        "changed",
        "stash",
        "commit-on-another-branch",
        "commit-on-a-detached-head",
    ],
)
def test_r34_any_other_clone_is_kept_and_its_task_held(repo, script):
    name = repo.create("hamilton")
    result = repo.session("hamilton", name, f"{script} && {ask(name)}")
    path = repo.clones / name
    assert path.is_dir()
    assert str(path) in result.stdout + result.stderr
    task = repo.show(name)
    assert task["held"] and task["clone"] == str(path)


@unbuilt("T7")
def test_r33_a_released_task_continues_in_its_kept_clone(repo):
    name = repo.create("hamilton")
    repo.session("hamilton", name, f"{COMMIT} && {ask(name)}")
    repo.ok("answer", name, "Q1", "This one")
    repo.ok("release", name)
    script = f"cat work.txt > '{repo.root}/seen' && git push -q origin {BRANCH}"
    repo.session("hamilton", name, f"{script} && {ask(name)}")
    assert (repo.root / "seen").read_text() == "work\n"
    assert not (repo.clones / name).exists()


@unbuilt("T7")
@pytest.mark.parametrize("agent", ["jefferson", "enoch"])
def test_r35_local_is_refused_with_a_task(tmp_path, agent):
    repo = MakeRepo(tmp_path)
    result = repo.make(agent, "LOCAL=1", "TASK=JEF-T1")
    assert result.returncode != 0
    assert f"make {agent} TASK=JEF-T1" in result.output
    assert result.calls == []


@unbuilt("T7")
def test_r35_a_step_is_refused_with_a_task(tmp_path):
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    env = repo.env(FAKE_RUNNING="council-0")
    result = repo.make("hamilton", "TASK=HAM-T1", "STEP=plans", env=env)
    assert result.returncode != 0
    assert "STEP" in result.output and "TASK" in result.output
    assert result.docker_calls_other_than_ps() == []


@unbuilt("T7")
def test_r36_sessions_that_cannot_run_are_refused(repo):
    completed = repo.create("hamilton", agent="enoch")
    repo.complete(completed, "hamilton")
    waiting = repo.create("hamilton", agent="enoch")
    missing = repo.create("hamilton", branch="agent/9.8.7/verification")
    for agent, name, reason in [
        ("hamilton", completed, "COMPLETED"),
        ("rosalind", waiting, "rosalind"),
        ("hamilton", missing, "agent/9.8.7/verification"),
    ]:
        result = repo.session(agent, name)
        assert result.returncode != 0
        assert reason in result.stderr
    assert repo.claude_calls() == []


@unbuilt("T7")
def test_r36_a_terminal_session_releases_a_held_task(repo):
    name = repo.create("hamilton", agent="enoch")
    repo.ok("hold", name, "Later", agent="enoch")
    result = repo.session("hamilton", name, ask(name))
    assert result.returncode == 0, result.stderr
    assert "released" in (result.stdout + result.stderr).lower()
    task = repo.show(name)
    assert task["held"] is None
    assert OPERATOR in [entry["actor"] for entry in task["history"]]


@unbuilt("T7")
@pytest.mark.parametrize(
    "overrides",
    [
        (),
        ("COMPOSE=true",),
        ("COMPOSE_LOCAL=other.yaml",),
        ("STAGING_INDEX=0",),
        ("LOCAL=1", "STEP=validation"),
        ("TASK=HAM-T1",),
    ],
    ids=["none", "compose", "compose-local", "staging-index", "agent-session", "task"],
)
def test_r37_make_remove_removes_the_staging_devcontainers_clones(tmp_path, overrides):
    """Other variables cannot change the commands it runs. `LOCAL`, `STEP`, and `TASK` arrive from
    an agent's own `make` session."""
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    env = repo.env(FAKE_RUNNING="council-99")
    result = repo.make("remove", "INDEX=99", *overrides, env=env)
    assert result.returncode == 0, result.output
    down, *removals = result.docker_calls_other_than_ps()
    assert down.argv == [
        *("compose", "-f", ".devcontainer/compose.local.yaml"),
        *("-p", "council-99", "down"),
    ]
    assert all(call.argv[:2] == ["volume", "rm"] for call in removals)
    removed = sorted(arg for call in removals for arg in call.argv[2:])
    assert removed == ["council-99-clone", "council-99-task-clones", "council-99-tasks"]
