"""AUTO 0.4.0 T9: Tasks from a host session (R41-R44).

What the sandbox allows and denies is also verified by live check LC6
(`050_requirements/0_4_0-AUTO.md`).
"""

from __future__ import annotations

import json
import subprocess

import pytest

from council_monorepo.tests.auto.completion import ROOT
from council_monorepo.tests.auto.devcontainer_repo import (
    MakeRepo,
    after_service,
    exec_call,
    project,
    runs_as_council,
    sets_variable,
)
from council_monorepo.tests.auto.texts import assert_mentions, skill, unbuilt

SCRIPT = "scripts/council-task"
REMOVE = "make remove INDEX=99"
DENIED = {
    SCRIPT,
    "Makefile",
    "GNUmakefile",
    "makefile",
    ".devcontainer/compose.local.yaml",
    ".devcontainer/.env",
    ".claude/enoch-settings.json",
    ".claude/jefferson-settings.json",
    "scripts/usage-cache",
    "src/council_monorepo/usage_cache.py",
}


def run_script(repo: MakeRepo, *args: str, **extra: str):
    """Run `scripts/council-task` and return its result, and the stand-ins' calls."""
    repo.log.unlink(missing_ok=True)
    completed = subprocess.run(
        [str(repo.root / SCRIPT), *args],
        cwd=repo.root,
        env=repo.env(FAKE_READ_STDIN="1", **extra),
        input="the body",
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    lines = repo.log.read_text().splitlines() if repo.log.exists() else []
    return completed, [json.loads(line) for line in lines]


class Calls:
    """The stand-ins' calls, in the form `exec_call` reads."""

    def __init__(self, calls: list[dict]):
        from council_monorepo.tests.auto.devcontainer_repo import Call

        self.calls = [
            Call(c["tool"], c["argv"], c["cwd"], None, None, c["env"], c["stdin"])
            for c in calls
        ]

    def tool_calls(self, tool: str):
        return [call for call in self.calls if call.tool == tool]


@unbuilt("T9")
@pytest.mark.parametrize(("extra", "index"), [({}, "0"), ({"INDEX": "2"}, "2")])
def test_r41_on_the_host_it_runs_in_the_devcontainer(tmp_path, extra, index):
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    completed, calls = run_script(
        repo,
        *("answer", "HAM-T1", "Q1", "two words; $HOME"),
        FAKE_RUNNING=f"council-{index}",
        FAKE_EXEC_OUTPUT="answered\n",
        FAKE_EXEC_EXIT="3",
        COUNCIL_AGENT="enoch",
        **extra,
    )
    assert completed.returncode == 3, completed.stderr
    assert completed.stdout == "answered\n"
    call = exec_call(Calls(calls))
    assert project(call) == f"council-{index}" and runs_as_council(call)
    command = after_service(call)
    assert command == ["council-task", "answer", "HAM-T1", "Q1", "two words; $HOME"]
    assert sets_variable(call, "COUNCIL_AGENT", "enoch")
    assert call.stdin == "the body"


@unbuilt("T9")
def test_r41_it_does_not_start_a_stopped_devcontainer(tmp_path):
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    completed, calls = run_script(repo, "list")
    assert completed.returncode != 0
    assert "make start" in completed.stderr
    assert all("ps" in call["argv"] for call in calls)


@unbuilt("T9")
@pytest.mark.parametrize(
    ("args", "instead"),
    [
        (("export", "--release", "9.8.7"), "devcontainer session"),
        (("create", "--author", "enoch", "--body-file", "b.md"), "standard input"),
        (("create", "--author", "enoch", "--body-file=b.md"), "standard input"),
    ],
    ids=["export", "body-file", "body-file-with-equals"],
)
def test_r41_on_the_host_it_refuses_what_needs_shared_files(tmp_path, args, instead):
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    completed, calls = run_script(repo, *args, FAKE_RUNNING="council-0")
    assert completed.returncode != 0
    assert instead in completed.stderr
    assert all("exec" not in call["argv"] for call in calls)


@unbuilt("T9")
def test_r41_in_a_devcontainer_it_runs_the_installed_command(tmp_path):
    repo = MakeRepo(tmp_path)
    (repo.bin / "council-task").symlink_to(repo.bin / "claude")
    completed, calls = run_script(repo, "list", COUNCIL_TASKS_DIR="/var/lib/tasks")
    assert completed.returncode == 0, completed.stderr
    assert [(c["tool"], c["argv"]) for c in calls] == [("council-task", ["list"])]


def settings(agent: str) -> dict:
    return json.loads((ROOT / f".claude/{agent}-settings.json").read_text())


@unbuilt("T9")
@pytest.mark.parametrize("agent", ["enoch", "jefferson"])
def test_r42_only_that_script_gains_a_way_out_of_the_sandbox(agent):
    data = settings(agent)
    excluded = set(data["sandbox"]["excludedCommands"])
    allowed = {REMOVE} if agent == "enoch" else set()
    assert excluded - allowed == {f"{SCRIPT} *"}
    assert f"Bash({SCRIPT} *)" in data["permissions"]["allow"]
    assert data["sandbox"].get("allowUnsandboxedCommands") is not True


@unbuilt("T9")
@pytest.mark.parametrize("agent", ["enoch", "jefferson"])
def test_r43_the_files_that_run_outside_the_sandbox_cannot_be_written(agent):
    data = settings(agent)

    def relative(path: str) -> str:
        return path.removeprefix("./").removeprefix("/")

    edits = {
        relative(rule.removeprefix("Edit(").removesuffix(")"))
        for rule in data["permissions"]["deny"]
        if rule.startswith("Edit(")
    }
    assert DENIED <= edits
    assert DENIED <= {relative(p) for p in data["sandbox"]["filesystem"]["denyWrite"]}


@unbuilt("T9")
@pytest.mark.parametrize(
    "name", ["commit-and-push", "completing-a-release", "uat-cleanup"]
)
def test_r44_the_skills_hand_over_git_commands_a_denied_file_blocks(name):
    assert_mentions(skill(name), "makefile", "scripts/council-task", "host session")
