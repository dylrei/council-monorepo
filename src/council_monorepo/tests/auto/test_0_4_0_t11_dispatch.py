"""AUTO 0.4.0 T11: Dispatch starts a Task's agent (R48-R54), with a stand-in for `claude`."""

from __future__ import annotations

import os
import re
import signal
from pathlib import Path

import pytest

from council_monorepo.tests.auto.completion import ROOT
from council_monorepo.tests.auto.devcontainer_repo import (
    MakeRepo,
    after_service,
    exec_call,
    option,
    project,
)
from council_monorepo.tests.auto.task_repo import (
    SUBMODULE,
    TaskRepo,
    ask,
    finish,
    wait_until,
)
from council_monorepo.tests.auto.texts import unbuilt


@pytest.fixture
def repo(tmp_path):
    return TaskRepo(tmp_path)


@pytest.fixture
def on(repo):
    repo.ok("dispatch", "on")
    return repo


def started_on(repo: TaskRepo) -> list[str]:
    """The Task of each session started, from its clone."""
    return [Path(call["cwd"]).name for call in repo.claude_calls()]


@unbuilt("T11")
def test_r48_the_entrypoint_runs_dispatch_as_council_in_two_devcontainers():
    assert "council-dispatch" in (ROOT / ".devcontainer/Dockerfile").read_text()
    text = (ROOT / ".devcontainer/entrypoint.sh").read_text().replace("\\\n", " ")
    line = next(
        line
        for line in text.splitlines()
        if "council-dispatch" in line and not line.strip().startswith("#")
    )
    assert "keep-running.sh" in line and "council" in line.split("council-dispatch")[0]
    assert line.rstrip().endswith("&")
    before = text[: text.index(line)]
    start = max(before.rfind(f"\n{word} ") for word in ("if", "case"))
    condition = before[start:]
    assert start >= 0 and "COUNCIL_INDEX" in condition
    assert re.search(r"\b0\b", condition) and re.search(r"\b99\b", condition)


@unbuilt("T11")
def test_r48_only_one_dispatch_uses_a_database(on):
    name = on.create("hamilton")
    script = f"touch '{on.root}/started'; sleep 60"
    first = on.start("dispatch", "--once", env=on.env(FAKE_CLAUDE_SCRIPT=script))
    try:
        wait_until(lambda: (on.root / "started").exists() or first.poll() is not None)
        on.create("rosalind")
        second = on.run("dispatch", "--once", env=on.env())
        assert second.returncode != 0
        assert "Dispatch" in second.stderr
        assert started_on(on) == [name]
    finally:
        os.killpg(first.pid, signal.SIGKILL)
        first.communicate()


@unbuilt("T11")
def test_r49_the_task_that_waited_longest_starts_first(on):
    first, second = on.create("hamilton"), on.create("rosalind")
    on.ok("ask", first, "Which?", agent="hamilton")
    on.ok("answer", first, "Q1", "This one")  # it waits for its author since now
    on.dispatch(finish(second))
    assert started_on(on) == [second]
    on.dispatch(finish(first))
    assert started_on(on) == [second, first]
    assert on.claude_calls()[1]["env"]["COUNCIL_AGENT"] == "hamilton"


@unbuilt("T11")
def test_r49_it_starts_the_owner_when_the_task_waits_for_it(on):
    name = on.create("hamilton", agent="enoch")
    on.ok("ask", name, "Which?", agent="hamilton")
    on.dispatch(f"council-task answer {name} Q1 'This one'")
    (call,) = on.claude_calls()
    assert call["env"]["COUNCIL_AGENT"] == "enoch"
    task = on.show(name)
    assert task["waits_for"] == "author" and task["held"] is None


@unbuilt("T11")
def test_r49_held_waiting_and_unswitched_tasks_are_not_started(repo):
    ready = repo.create("hamilton")
    repo.dispatch()  # the switch starts off
    assert repo.claude_calls() == []
    repo.ok("dispatch", "on")
    repo.ok("hold", ready, "Later")
    asked = repo.create("rosalind")
    repo.ok("ask", asked, "Which?", "--of", "operator", agent="rosalind")
    repo.create("enoch", "--waits-for", asked)
    repo.dispatch()
    assert repo.claude_calls() == []
    assert repo.dispatch_status()["idle_reason"]


@unbuilt("T11")
def test_r49_it_looks_for_work_every_10_seconds(on):
    from council_monorepo import dispatch

    assert dispatch.INTERVAL == 10
    env = on.env(FAKE_CLAUDE_SCRIPT="council-task status $(basename $PWD) REVIEW")
    process = on.start_dispatch(env=env, INTERVAL=0.2)
    try:
        for number, author in enumerate(("hamilton", "rosalind"), start=1):
            name = on.create(author)  # while Dispatch is already running
            wait_until(
                lambda n=number: (
                    len(on.claude_calls()) == n or process.poll() is not None
                )
            )
            assert process.poll() is None, process.communicate()
            assert started_on(on)[-1] == name
            wait_until(lambda n=name: on.show(n)["held"])  # its session has ended
    finally:
        if process.poll() is None:
            os.killpg(process.pid, signal.SIGKILL)
        process.communicate()


@unbuilt("T11")
def test_r50_a_session_not_started_keeps_its_task_waiting(on):
    name = on.create("hamilton")
    on.write_cache(age_hours=6)
    limit = {"COUNCIL_DISPATCH_MAX_SESSIONS": "1"}
    for _ in range(2):
        on.dispatch(**limit)
    assert on.claude_calls() == []
    task = on.show(name)
    assert task["held"] is None and task["waits_for"] == "author"
    assert "interactive session" in on.dispatch_status()["idle_reason"]
    on.write_cache()
    on.dispatch(finish(name), **limit)
    assert started_on(on) == [name]


@unbuilt("T11")
def test_r50_the_clones_own_launcher_is_not_used(on):
    used = on.root / "used"
    on.write("scripts/launch-agent", f"#!/bin/sh\ntouch '{used}'\n")
    (on.clone / "scripts/launch-agent").chmod(0o755)
    on.commit("Another launcher")
    on.git("push", "-q", "origin", "HEAD:refs/heads/agent/9.8.7/implementation")
    name = on.create("hamilton")
    on.dispatch(finish(name))
    assert started_on(on) == [name]
    assert not used.exists()


@unbuilt("T11")
def test_r51_a_dispatch_session_is_marked_and_told_to_do_the_work(on):
    name = on.create("hamilton", agent="enoch")
    on.ok("hold", name, "Later")
    on.ok("release", name)
    script = f"council-task release {name} --operator @dylrei; echo $? > '{on.root}/s'"
    on.dispatch(f"{script}; {finish(name)}")
    (call,) = on.claude_calls()
    assert call["env"]["COUNCIL_DISPATCH"] == "1"
    assert call["env"]["COUNCIL_AGENT"] == "hamilton"
    assert (on.root / "s").read_text().strip() != "0"
    arguments = call["argv"]
    assert "-p" in arguments or "--print" in arguments
    prompt = " ".join(arguments)
    assert name in prompt and "agent-tasking" in prompt
    assert ".claude/hamilton-settings.json" in arguments


@unbuilt("T11")
def test_r52_a_branch_missing_from_origin_holds_the_task(on):
    name = on.create("hamilton", branch="agent/9.8.7/verification")
    on.dispatch()
    assert on.claude_calls() == []
    assert "agent/9.8.7/verification" in on.show(name)["held"]


@unbuilt("T11")
def test_r52_submodules_that_cannot_be_prepared_hold_the_task(on):
    name = on.create("hamilton")
    (on.root / "external").rename(on.root / "moved")
    on.dispatch()
    assert on.claude_calls() == []
    held = on.show(name)["held"]
    assert "submodule" in held or SUBMODULE in held


@unbuilt("T11")
def test_r53_each_session_has_one_log(on):
    name = on.create("hamilton", agent="enoch")
    on.dispatch(f"echo to-output; echo to-errors >&2; {ask(name)}")
    on.ok("answer", name, "Q1", "This one")
    on.dispatch(finish(name))
    logs = [Path(path) for path in on.show(name)["logs"]]
    assert len(logs) == 2
    assert all(path.is_relative_to(on.tasks) for path in logs)
    assert "to-output" in logs[0].read_text() and "to-errors" in logs[0].read_text()
    assert str(logs[0]) in on.ok("show", name)


@unbuilt("T11")
def test_r53_the_log_is_written_while_the_session_runs(on):
    name = on.create("hamilton")
    script = f"echo early; while [ ! -e '{on.root}/go' ]; do sleep 0.05; done; {finish(name)}"
    process = on.start("dispatch", "--once", env=on.env(FAKE_CLAUDE_SCRIPT=script))
    logs = on.tasks / "logs"
    try:
        wait_until(
            lambda: (
                any("early" in p.read_text() for p in logs.rglob("*") if p.is_file())
                or process.poll() is not None
            )
        )
        assert process.poll() is None, process.communicate()
        (on.root / "go").touch()
        process.communicate(timeout=50)
    finally:
        if process.poll() is None:
            os.killpg(process.pid, signal.SIGKILL)
            process.communicate()
    arguments = on.claude_calls()[0]["argv"]
    assert "--verbose" in arguments  # Claude Code requires it with `stream-json`
    assert option(arguments, "--output-format") == "stream-json"


@unbuilt("T11")
def test_r53_a_failed_session_holds_its_task(on):
    name = on.create("hamilton", agent="enoch")
    on.dispatch(f"{ask(name)}; exit 3")
    assert on.show(name)["held"]


@unbuilt("T11")
def test_r54_the_switch_starts_off_and_is_kept(repo):
    assert repo.dispatch_status()["on"] is False
    repo.ok("dispatch", "on")
    status = repo.dispatch_status()
    assert status["on"] is True and status["running"] is None
    repo.ok("dispatch", "off")
    assert repo.dispatch_status()["on"] is False
    assert repo.dispatch_status()["idle_reason"]


@unbuilt("T11")
@pytest.mark.parametrize("state", ["on", "off"])
def test_r54_make_works_the_switch(tmp_path, state):
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    env = repo.env(FAKE_RUNNING="council-0,council-99,council-3")
    for args, index in [((), "0"), (("INDEX=99",), "99")]:
        result = repo.make(f"dispatch-{state}", *args, env=env)
        assert result.returncode == 0, result.output
        call = exec_call(result)
        assert project(call) == f"council-{index}"
        assert after_service(call) == ["council-task", "dispatch", state]
        assert "COUNCIL_AGENT" not in " ".join(call.argv)
    refused = repo.make(f"dispatch-{state}", "INDEX=3", env=env)
    assert refused.returncode != 0
    assert refused.docker_calls_other_than_ps() == []
