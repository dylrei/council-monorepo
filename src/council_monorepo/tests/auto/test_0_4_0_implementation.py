"""AUTO 0.4.0: behaviour chosen in Implementation, beside the Requirements' own tests (see the
rulings in `060_implementation/0_4_0-AUTO.md`)."""

from __future__ import annotations

import os
import signal
import sqlite3

import pytest

from council_monorepo.check_approval import CheckError, GitHub, asked_before
from council_monorepo.tests.auto.task_repo import (
    BRANCH,
    OPERATOR,
    TaskRepo,
    alive,
    ask,
    finish,
    wait_until,
)
from council_monorepo.tests.auto.test_0_4_0_t3_firewall import Network
from council_monorepo.tests.auto.test_0_4_0_t7_task_clone import COMMIT


@pytest.fixture
def repo(tmp_path):
    return TaskRepo(tmp_path)


def test_a_completed_task_with_unsaved_work_is_held_and_can_be_released(repo):
    """R34 holds it, and R21 keeps everything else about it as it was."""
    name = repo.create("hamilton", agent="enoch")
    repo.session("hamilton", name, f"{COMMIT} && {finish(name)}")
    task = repo.show(name)
    assert task["status"] == "COMPLETED" and task["clone"] in task["held"]
    assert name not in repo.list() and name in repo.list("--held")
    repo.refused("ask", name, "Which?", agent="hamilton")
    repo.ok("release", name)
    assert repo.show(name)["held"] is None


def test_a_hold_made_during_a_session_keeps_its_reason(repo):
    name = repo.create("hamilton")
    repo.session("hamilton", name, f"council-task hold {name} 'Wait for Enoch'")
    held = repo.show(name)["held"]
    assert held.startswith("Wait for Enoch; ") and "still waiting" in held


def test_a_session_that_cannot_be_prepared_leaves_a_held_task_held(repo):
    name = repo.create("hamilton", branch="agent/9.8.7/verification")
    repo.ok("hold", name, "Later")
    assert repo.session("hamilton", name).returncode != 0
    task = repo.show(name)
    assert task["held"] == "Later" and task["claimed"] is False
    assert list(repo.clones.iterdir()) == []


def test_create_refuses_to_wait_for_two_things(repo):
    first = repo.create("hamilton")
    repo.refused(
        *("create", "--author", "enoch", "--branch", BRANCH, "--title", "A Task"),
        *("--ask-operator", "Ready?", "--waits-for", first),
    )


def test_options_cannot_be_abbreviated(repo, tmp_path):
    """`scripts/council-task` looks for `--body-file` as it is written (R41)."""
    (tmp_path / "body.md").write_text("From a file.")
    args = ("create", "--author", "enoch", "--branch", BRANCH, "--title", "A Task")
    repo.refused(*args, "--body-f", str(tmp_path / "body.md"))


def test_a_database_with_another_schema_is_refused(repo):
    repo.create("hamilton")
    with sqlite3.connect(repo.tasks / "tasks.sqlite3") as database:
        database.execute("PRAGMA user_version = 99")
    result = repo.task("list")
    assert result.returncode != 0 and "rebuild" in result.stderr


def test_no_clone_is_made_when_the_launcher_would_not_start(repo):
    repo.ok("dispatch", "on")
    repo.create("hamilton")
    repo.write_cache(used=96)
    (repo.root / "external").rename(repo.root / "moved")  # a clone would fail
    repo.dispatch()
    assert repo.list("--held") == {}
    assert "96" in repo.dispatch_status()["idle_reason"]


@pytest.mark.skipif(not os.path.isdir("/proc/self"), reason="reads /proc")
def test_processes_outside_the_sessions_group_are_ended_too(repo):
    """Claude Code starts its commands in process groups of their own."""
    repo.ok("dispatch", "on")
    name = repo.create("hamilton")
    pid = repo.root / "pid"
    repo.dispatch(
        f"setsid sh -c 'echo $$ > {pid}.new; mv {pid}.new {pid}; exec sleep 120' & "
        f"while [ ! -e {pid} ]; do sleep 0.05; done; {finish(name)}"
    )
    assert not alive(int(pid.read_text()))
    assert repo.show(name)["status"] == "COMPLETED"


def start_stuck_session(repo: TaskRepo):
    """Dispatch with a session that never ends by itself, and the session's process."""
    repo.ok("dispatch", "on")
    name = repo.create("hamilton")
    script = f"echo $$ > {repo.root}/new; mv {repo.root}/new {repo.root}/pid; sleep 120"
    process = repo.start("dispatch", "--once", env=repo.env(FAKE_CLAUDE_SCRIPT=script))
    wait_until((repo.root / "pid").exists)
    return name, process, int((repo.root / "pid").read_text())


def test_stopping_dispatch_ends_its_session_and_holds_the_task(repo):
    name, process, pid = start_stuck_session(repo)
    process.terminate()
    process.communicate(timeout=50)
    assert not alive(pid)
    assert "stopped" in repo.show(name)["held"]


@pytest.mark.skipif(not os.path.isdir("/proc/self"), reason="reads /proc")
def test_the_next_dispatch_ends_what_a_crashed_one_left(repo):
    name, process, pid = start_stuck_session(repo)
    os.kill(process.pid, signal.SIGKILL)  # Dispatch alone, not its session
    process.communicate()
    assert alive(pid) and repo.show(name)["claimed"] is True
    repo.dispatch(ask(name))
    assert not alive(pid)
    task = repo.show(name)
    assert task["claimed"] is False and task["held"]
    assert len(repo.claude_calls()) == 1


def test_a_terminal_session_restarts_the_familys_count(repo):
    """D10: continuing a Task at a terminal is an Operator act."""
    limit = {"COUNCIL_DISPATCH_MAX_SESSIONS": "1"}
    repo.ok("dispatch", "on")
    name = repo.create("hamilton", agent="enoch")
    repo.dispatch(ask(name), **limit)
    repo.session("enoch", name, f"council-task answer {name} Q1 Yes")
    assert OPERATOR in [entry["actor"] for entry in repo.show(name)["history"]]
    repo.dispatch(finish(name), **limit)
    assert repo.show(name)["status"] == "COMPLETED"


@pytest.mark.parametrize("value", ["0", "-1", "nan", "inf", "many"])
def test_dispatch_refuses_a_limit_that_is_none(repo, value):
    env = repo.env(COUNCIL_DISPATCH_MAX_HOURS=value)
    result = repo.run("dispatch", "--once", env=env)
    assert result.returncode != 0 and "COUNCIL_DISPATCH_MAX_HOURS" in result.stderr


class Answers(GitHub):
    """GitHub, answering every path with `text`."""

    def __init__(self, root, text: str):
        self.root, self.repository = root, "example/repo"
        gh = root / "scripts/agent-gh"
        gh.parent.mkdir()
        (root / "answer").write_text(text)
        gh.write_text("#!/bin/sh\ncat answer\n")
        gh.chmod(0o755)


def test_pages_printed_one_after_another_are_all_read(tmp_path):
    assert Answers(tmp_path, '[{"n": 1}]\n[{"n": 2}][]').all("x") == [
        {"n": 1},
        {"n": 2},
    ]


def test_an_answer_that_is_not_json_is_refused(tmp_path):
    with pytest.raises(CheckError):
        Answers(tmp_path, "<html>").pages("x")


def test_a_comment_edited_after_the_approval_does_not_count(tmp_path):
    comment = (
        '[{"user": {"login": "council-agent[bot]"}, "body": "tags abc",'
        ' "created_at": "2026-12-19T10:01:00Z", "updated_at": "2026-12-19T10:09:00Z"}]'
    )
    github = Answers(tmp_path, comment)
    assert not asked_before(github, "7", "abc", "2026-12-19T10:05:00Z")
    assert asked_before(github, "7", "abc", "2026-12-19T10:10:00Z")


def test_an_address_removed_from_the_firewall_is_opened_again(tmp_path):
    """LC3 removes a host's addresses; DNS may well give the same ones again."""
    net = Network(tmp_path, slack=["192.0.2.1", "192.0.2.2"])
    net.refresh()
    net.open.clear()
    net.refresh(30)
    assert net.open == {"192.0.2.1", "192.0.2.2"}
