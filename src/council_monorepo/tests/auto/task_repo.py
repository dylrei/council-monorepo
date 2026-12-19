"""Helpers for the AUTO 0.4.0 Task and Dispatch tests (Requirements `050_requirements/0_4_0-AUTO.md`,
"Interfaces").

Each test uses a temporary clone of a temporary `origin`, a Task database in a temporary folder, and
a stand-in for `claude` that runs a shell script the test gives it.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path

from council_monorepo.tests.method.release_repo import GIT_ENV, git

OPERATOR = "@dylrei"
BRANCH = "agent/9.8.7/implementation"
SUBMODULE = "council/repos/external/example"
AGENTS = {"hamilton": "HAM", "rosalind": "ROS", "jefferson": "JEF", "enoch": "ENO"}

FAKE_CLAUDE = """#!{python}
import json, os, subprocess, sys

with open(os.environ["FAKE_LOG"], "a") as log:
    log.write(json.dumps({{
        "argv": sys.argv[1:],
        "cwd": os.getcwd(),
        "env": {{k: v for k, v in os.environ.items() if k.startswith("COUNCIL_")}},
    }}) + "\\n")
sys.exit(subprocess.call(["bash", "-c", os.environ.get("FAKE_CLAUDE_SCRIPT", "")]))
"""


def wait_until(condition: Callable[[], object], timeout: float = 30) -> None:
    deadline = time.monotonic() + timeout
    while not condition():
        assert time.monotonic() < deadline, "timed out"
        time.sleep(0.02)


def alive(pid: int) -> bool:
    """Whether a process is running (a zombie is not)."""
    state = subprocess.run(
        ["ps", "-o", "stat=", "-p", str(pid)],
        capture_output=True,
        text=True,
        check=False,
    ).stdout.strip()
    return bool(state) and not state.startswith("Z")


class TaskRepo:
    def __init__(self, root: Path):
        self.root = root
        self.origin = root / "origin.git"
        self.clone = root / "clone"
        self.tasks = root / "tasks"
        self.clones = root / "clones"
        self.cache = root / "usage.json"
        self.log = root / "claude.jsonl"
        for folder in (self.tasks, self.clones, root / "bin"):
            folder.mkdir()
        fake = root / "bin" / "claude"
        fake.write_text(FAKE_CLAUDE.format(python=sys.executable))
        fake.chmod(0o755)
        tool = root / "bin" / "council-task"
        tool.write_text(
            f'#!/bin/sh\nexec {sys.executable} -m council_monorepo.council_task "$@"\n'
        )
        tool.chmod(0o755)
        self.write_cache()
        self._build()

    def _build(self) -> None:
        external = self.root / "external"
        external.mkdir()
        git(external, "init", "-q", "-b", "main")
        (external / "SKILL.md").write_text("an external skill\n")
        git(external, "add", "-A")
        git(external, "commit", "-q", "-m", "An external skill")
        git(self.root, "init", "-q", "--bare", "-b", "main", str(self.origin))
        git(self.root, "clone", "-q", str(self.origin), str(self.clone))
        for agent in AGENTS:
            self.write_profile(agent)
            self.write(f".claude/{agent}-settings.json", "{}\n")
        self.write_operators(OPERATOR)
        self.write(".gitignore", "ignored/\n")
        self.git(
            *("-c", "protocol.file.allow=always", "submodule", "add", "-q"),
            *(str(external), SUBMODULE),
        )
        self.commit("The repository")
        self.git("push", "-q", "origin", "HEAD:refs/heads/main")
        for step in ("implementation", "requirements"):
            self.git("push", "-q", "origin", f"HEAD:refs/heads/agent/9.8.7/{step}")
        self.git("fetch", "-q", "origin")

    def git(self, *args: str) -> str:
        return git(self.clone, *args)

    def write(self, relative: str, text: str) -> None:
        path = self.clone / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def commit(self, message: str) -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def write_profile(self, agent: str, extra: str = "") -> None:
        self.write(
            f"council/repos/council/agents/{agent}/PROFILE.md",
            f"---\nname: {agent}\ndisplay-name: {agent.capitalize()}\nversion: 0.1.0\n"
            f"status: REVIEW\n{extra}---\n# {agent.capitalize()}\n",
        )

    def write_operators(self, *handles: str) -> None:
        lines = "".join(f'  "{handle}": U{i}\n' for i, handle in enumerate(handles))
        self.write(
            "council/slack.yaml",
            f'channel:\n  id: C1\noperators:\n{lines}approvers:\n  - "{handles[0]}"\n',
        )

    def write_cache(self, used: float = 10, age_hours: float = 0) -> None:
        now = datetime.now(UTC)
        window = {
            "used_percentage": used,
            "resets_at": (now + timedelta(hours=1)).isoformat(),
        }
        written = (now - timedelta(hours=age_hours)).isoformat()
        self.cache.write_text(
            json.dumps({"rate_limits": {"five_hour": window}, "written_at": written})
        )

    def env(self, agent: str | None = None, **extra: str) -> dict[str, str]:
        env = {k: v for k, v in GIT_ENV.items() if not k.startswith("COUNCIL_")}
        env.update(
            PATH=f"{self.root / 'bin'}{os.pathsep}{env['PATH']}",
            FAKE_LOG=str(self.log),
            COUNCIL_TASKS_DIR=str(self.tasks),
            COUNCIL_TASK_CLONES_DIR=str(self.clones),
            COUNCIL_REPO_URL=str(self.origin),
            COUNCIL_USAGE_CACHE=str(self.cache),
            # git refuses local submodules without this.
            GIT_CONFIG_COUNT="1",
            GIT_CONFIG_KEY_0="protocol.file.allow",
            GIT_CONFIG_VALUE_0="always",
        )
        if agent:
            env["COUNCIL_AGENT"] = agent
        env.update(extra)
        return env

    def start(self, module: str, *args: str, env: dict[str, str]) -> subprocess.Popen:
        """Start one of the installed commands, in a process group of its own."""
        return subprocess.Popen(
            [sys.executable, "-m", f"council_monorepo.{module}", *args],
            cwd=self.clone,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            start_new_session=True,
        )

    def start_dispatch(
        self, *args: str, env: dict[str, str], **times: float
    ) -> subprocess.Popen:
        """Start `council-dispatch` with `INTERVAL` or `KILL_AFTER` changed."""
        changes = "".join(f"dispatch.{k} = {v}; " for k, v in times.items())
        code = (
            f"import sys; from council_monorepo import dispatch; {changes}"
            "sys.exit(dispatch.main())"
        )
        return subprocess.Popen(
            [sys.executable, "-c", code, *args],
            cwd=self.clone,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            start_new_session=True,
        )

    def run(
        self, module: str, *args: str, env: dict[str, str], stdin: str = ""
    ) -> subprocess.CompletedProcess:
        result = subprocess.run(
            [sys.executable, "-m", f"council_monorepo.{module}", *args],
            cwd=self.clone,
            env=env,
            input=stdin,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        # Until Implementation, the module does not exist; that MUST NOT look like a refusal.
        assert "No module named" not in result.stderr, result.stderr
        return result

    def task(self, *args: str, agent: str | None = None, stdin: str = "", **extra: str):
        return self.run(
            "council_task", *args, env=self.env(agent, **extra), stdin=stdin
        )

    def ok(self, *args: str, agent: str | None = None, stdin: str = "") -> str:
        result = self.task(*args, agent=agent, stdin=stdin)
        assert result.returncode == 0, result.stderr
        return result.stdout.strip()

    def refused(self, *args: str, agent: str | None = None, **extra: str) -> str:
        """Run a command that MUST be refused: it fails, says why, and changes nothing (R20)."""
        before = self.everything()
        result = self.task(*args, agent=agent, **extra)
        assert result.returncode != 0, result.stdout
        assert result.stderr.strip() and "Traceback" not in result.stderr, result.stderr
        assert self.everything() == before
        return result.stderr

    def create(
        self, author: str = "hamilton", *args: str, agent: str | None = None, **options
    ) -> str:
        branch = options.get("branch", BRANCH)
        return self.ok(
            *("create", "--author", author, "--branch", branch, "--title", "A Task"),
            *args,
            agent=agent,
            stdin="Do the work.\n",
        )

    def show(self, name: str) -> dict:
        return json.loads(self.ok("show", name, "--json"))

    def list(self, *args: str) -> dict[str, dict]:
        return {t["name"]: t for t in json.loads(self.ok("list", *args, "--json"))}

    def everything(self) -> list[dict]:
        return [self.show(name) for name in sorted(self.list("--all"))]

    def complete(self, name: str, agent: str) -> None:
        for status in ("REVIEW", "WIP", "COMPLETED"):
            self.ok("status", name, status, agent=agent)

    def session(self, agent: str, name: str, script: str = "", **extra: str):
        """Run a terminal session on a Task, with `claude` running `script`."""
        env = self.env(agent, FAKE_CLAUDE_SCRIPT=script, **extra)
        return self.run("task_session", agent, name, env=env)

    def dispatch(self, script: str = "", **extra: str):
        """Make one Dispatch pass, with `claude` running `script`."""
        result = self.run(
            "dispatch", "--once", env=self.env(FAKE_CLAUDE_SCRIPT=script, **extra)
        )
        assert result.returncode == 0, result.stderr
        return result

    def dispatch_status(self) -> dict:
        return json.loads(self.ok("dispatch", "status", "--json"))

    def claude_calls(self) -> list[dict]:
        if not self.log.exists():
            return []
        return [json.loads(line) for line in self.log.read_text().splitlines()]


def finish(name: str) -> str:
    """A session's script that does its Task from `DRAFT` to `COMPLETED`."""
    return " && ".join(
        f"council-task status {name} {status}"
        for status in ("REVIEW", "WIP", "COMPLETED")
    )


def ask(name: str, text: str = "Which?") -> str:
    return f"council-task ask {name} '{text}'"
