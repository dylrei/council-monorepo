"""AUTO 0.4.0 T8: a session claims its Task (R38-R40)."""

from __future__ import annotations

import os
import signal

import pytest

from council_monorepo.tests.auto.task_repo import TaskRepo, ask, finish, wait_until
from council_monorepo.tests.auto.texts import unbuilt


@pytest.fixture
def repo(tmp_path):
    return TaskRepo(tmp_path)


def start_session(repo: TaskRepo, name: str, then: str):
    """A terminal session that runs until the file `go` exists, and then runs `then`."""
    script = (
        f"touch '{repo.root}/started';"
        f" while [ ! -e '{repo.root}/go' ]; do sleep 0.05; done; {then}"
    )
    env = repo.env("hamilton", FAKE_CLAUDE_SCRIPT=script)
    process = repo.start("task_session", "hamilton", name, env=env)
    wait_until(lambda: (repo.root / "started").exists() or process.poll() is not None)
    assert process.poll() is None, process.communicate()
    return process


@unbuilt("T8")
def test_r38_a_claimed_task_refuses_a_second_session(repo):
    name = repo.create("hamilton")
    process = start_session(repo, name, ask(name))
    try:
        assert repo.show(name)["claimed"] is True
        assert repo.list()[name]["claimed"] is True
        second = repo.session("hamilton", name)
        assert second.returncode != 0
        assert "claimed" in second.stderr
        assert len(repo.claude_calls()) == 1
        (repo.root / "go").touch()
        process.communicate(timeout=60)
    finally:
        if process.poll() is None:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()
    task = repo.show(name)
    assert task["claimed"] is False and task["held"] is None


@unbuilt("T8")
def test_r39_a_claim_left_by_a_crash_is_cleared_and_its_task_held(repo):
    name = repo.create("hamilton")
    process = start_session(repo, name, "true")
    os.killpg(process.pid, signal.SIGKILL)
    process.communicate()
    task = repo.list()[name]  # the next command, whatever it is, finds it
    assert task["claimed"] is False
    assert task["held"]


@unbuilt("T8")
@pytest.mark.parametrize(
    "script", ["true", "council-task status {name} REVIEW", "{ask} && exit 3"]
)
def test_r40_a_session_that_moves_nothing_forward_holds_its_task(repo, script):
    name = repo.create("hamilton", agent="enoch")
    repo.session("hamilton", name, script.format(name=name, ask=ask(name)))
    assert len(repo.claude_calls()) == 1
    assert repo.show(name)["held"]


@unbuilt("T8")
@pytest.mark.parametrize("script", [ask, finish])
def test_r40_a_session_that_moves_its_task_forward_does_not_hold_it(repo, script):
    name = repo.create("hamilton", agent="enoch")
    result = repo.session("hamilton", name, script(name))
    assert result.returncode == 0, result.stderr
    assert repo.show(name)["held"] is None


@unbuilt("T8")
def test_r40_the_owners_session_is_judged_by_what_the_owner_left(repo):
    name = repo.create("hamilton", agent="enoch")
    repo.ok("ask", name, "Which?", agent="hamilton")
    repo.session("enoch", name, f"council-task answer {name} Q1 Yes")
    assert repo.show(name)["held"] is None  # it waits for its author again
    repo.ok("ask", name, "And now?", agent="hamilton")
    repo.session("enoch", name, "true")
    assert repo.show(name)["held"]
