"""AUTO 0.4.0 T12: Dispatch's limits (R55-R59).

Turning Dispatch off with a session running is also verified by live check LC7
(`050_requirements/0_4_0-AUTO.md`).
"""

from __future__ import annotations

import os
import signal
import time
from pathlib import Path

import pytest

from council_monorepo.tests.auto.devcontainer_repo import (
    MakeRepo,
    after_service,
    environment,
    exec_call,
)
from council_monorepo.tests.auto.task_repo import (
    TaskRepo,
    alive,
    ask,
    finish,
    wait_until,
)
from council_monorepo.tests.auto.texts import assert_mentions, skill, unbuilt

TWO = {"COUNCIL_DISPATCH_MAX_SESSIONS": "2"}


@pytest.fixture
def repo(tmp_path):
    repo = TaskRepo(tmp_path)
    return repo


@unbuilt("T12")
def test_r55_a_session_past_its_time_is_ended_and_its_task_held(repo):
    repo.ok("dispatch", "on")
    name = repo.create("hamilton")
    started = time.monotonic()
    repo.dispatch("sleep 50", COUNCIL_DISPATCH_MAX_HOURS="0.0003")
    assert time.monotonic() - started < 40
    assert len(repo.claude_calls()) == 1
    assert repo.show(name)["held"]


@unbuilt("T12")
def test_r55_r56_the_limits_are_4_hours_and_8_sessions_unless_set(repo, tmp_path):
    status = repo.dispatch_status()
    assert status["max_hours"] == 4 and status["max_sessions"] == 8

    root = tmp_path / "make"
    root.mkdir()
    make = MakeRepo(root)
    limits = {"COUNCIL_DISPATCH_MAX_HOURS": "2", "COUNCIL_DISPATCH_MAX_SESSIONS": "5"}
    for overrides, expected in [({}, ("4", "8")), (limits, ("2", "5"))]:
        assert make.make("setup", env=make.setup_env(**overrides)).returncode == 0
        found = environment(make.rendered_compose())
        assert tuple(found[name] for name in limits) == expected


@unbuilt("T12")
def test_r56_a_family_is_held_after_its_sessions_without_the_operator(repo):
    repo.ok("dispatch", "on")
    parent = repo.create("hamilton", agent="enoch")
    child = repo.create("rosalind", "--from", parent, agent="hamilton")
    other = repo.create("jefferson")
    repo.ok("hold", other, "Not part of this")
    repo.dispatch(ask(parent), **TWO)
    repo.dispatch(ask(child), **TWO)
    repo.dispatch(**TWO)
    assert len(repo.claude_calls()) == 2
    assert repo.show(parent)["held"] and repo.show(child)["held"]
    assert repo.show(other)["held"] == "Not part of this"

    repo.ok("release", parent)
    repo.ok("release", child)
    repo.dispatch(f"council-task answer {parent} Q1 Yes", **TWO)
    assert len(repo.claude_calls()) == 3


@unbuilt("T12")
def test_r56_an_operator_act_starts_the_count_again(repo):
    repo.ok("dispatch", "on")
    name = repo.create("hamilton")
    for number in range(1, 5):
        repo.dispatch(ask(name), **TWO)
        assert len(repo.claude_calls()) == number
        repo.ok("answer", name, f"Q{number}", "This one")
    assert repo.show(name)["held"] is None


@unbuilt("T12")
def test_r24_r56_release_family_releases_what_the_limit_held(repo):
    repo.ok("dispatch", "on")
    parent = repo.create("hamilton", agent="enoch")
    child = repo.create("rosalind", "--from", parent, agent="hamilton")
    other = repo.create("jefferson", "--from", child, agent="rosalind")
    repo.ok("hold", other, "Not yet")
    repo.dispatch(ask(parent), **TWO)
    repo.dispatch(ask(child), **TWO)
    repo.dispatch(**TWO)
    assert repo.show(parent)["held"] and repo.show(child)["held"]
    assert repo.show(other)["held"] == "Not yet"

    repo.refused("release", child, "--family", agent="rosalind")
    repo.ok("release", child, "--family")
    assert repo.show(parent)["held"] is None and repo.show(child)["held"] is None
    assert repo.show(other)["held"] == "Not yet"
    repo.dispatch(f"council-task answer {parent} Q1 Yes", **TWO)
    assert len(repo.claude_calls()) == 3


def running_dispatch(repo: TaskRepo, name: str, then: str, **times: float):
    """Dispatch with a session running, which has started a process of its own."""
    repo.ok("dispatch", "on")
    script = (
        f"sleep 120 & echo $! > '{repo.root}/pid.new';"
        f" mv '{repo.root}/pid.new' '{repo.root}/pid'; {then}"
    )
    env = repo.env(FAKE_CLAUDE_SCRIPT=script)
    process = repo.start_dispatch("--once", env=env, **times)
    wait_until(lambda: (repo.root / "pid").exists() or process.poll() is not None)
    assert process.poll() is None, process.communicate()
    assert repo.dispatch_status()["running"] == name
    return process, int((repo.root / "pid").read_text())


def stop(process, pid: int) -> None:
    if process.poll() is None:
        os.killpg(process.pid, signal.SIGKILL)
        process.wait()
    if alive(pid):
        os.kill(pid, signal.SIGKILL)


@unbuilt("T12")
def test_r57_off_now_ends_the_session_and_every_process_it_started(repo):
    name = repo.create("hamilton")
    process, pid = running_dispatch(repo, name, "wait")
    try:
        repo.ok("dispatch", "off", "--now")
        process.communicate(timeout=50)
        assert not alive(pid)
    finally:
        stop(process, pid)
    assert repo.show(name)["held"]
    assert repo.dispatch_status()["on"] is False


@unbuilt("T12")
def test_r57_off_now_kills_what_has_not_stopped_after_30_seconds(repo):
    from council_monorepo import dispatch

    assert dispatch.KILL_AFTER == 30
    name = repo.create("hamilton")
    # `trap ''` makes the session, and what it starts from here on, ignore SIGTERM.
    stubborn = (
        "kill %1; trap '' TERM; sleep 120 & "
        f"echo $! > '{repo.root}/new'; mv '{repo.root}/new' '{repo.root}/stubborn';"
        " while :; do sleep 0.1; done"
    )
    process, first = running_dispatch(repo, name, stubborn, KILL_AFTER=1)
    pid = first
    try:
        wait_until((repo.root / "stubborn").exists)
        pid = int((repo.root / "stubborn").read_text())
        started = time.monotonic()
        repo.ok("dispatch", "off", "--now")
        process.communicate(timeout=50)
        assert time.monotonic() - started >= 1
        assert not alive(pid)
    finally:
        stop(process, pid)
    assert repo.show(name)["held"]


@unbuilt("T12")
def test_r57_off_lets_the_session_finish(repo):
    name = repo.create("hamilton")
    waiting = f"while [ ! -e '{repo.root}/go' ]; do sleep 0.05; done"
    process, pid = running_dispatch(repo, name, f"{waiting}; kill %1; {finish(name)}")
    try:
        repo.ok("dispatch", "off")
        (repo.root / "go").touch()
        process.communicate(timeout=50)
    finally:
        stop(process, pid)
    assert repo.show(name)["status"] == "COMPLETED"


@unbuilt("T12")
def test_r57_make_dispatch_off_now(tmp_path):
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    env = repo.env(FAKE_RUNNING="council-0")
    result = repo.make("dispatch-off", "NOW=1", env=env)
    assert result.returncode == 0, result.output
    command = after_service(exec_call(result))
    assert command == ["council-task", "dispatch", "off", "--now"]


@unbuilt("T12")
def test_r58_logs_are_deleted_after_14_days(repo):
    repo.ok("dispatch", "on")
    old, recent = repo.create("hamilton"), repo.create("rosalind")
    repo.dispatch(finish(old))
    repo.dispatch(finish(recent))
    (old_log,), (recent_log,) = (repo.show(name)["logs"] for name in (old, recent))
    day = 24 * 60 * 60
    for path, days in ((old_log, 15), (recent_log, 13)):
        then = time.time() - days * day
        os.utime(path, (then, then))
    repo.dispatch()
    assert not Path(old_log).exists()
    assert Path(recent_log).exists()


@unbuilt("T12")
def test_r59_the_uat_skills_turn_the_real_dispatch_off_and_on_again():
    assert_mentions(skill("uat-setup"), "make dispatch-off", "whether it was on")
    assert_mentions(skill("uat-cleanup"), "make dispatch-on", "if it was on")
