"""Helpers for the AUTO 0.3.0 tests of `make` targets (Requirements `050_requirements/0_3_0-AUTO.md`).

Each test runs the Makefile in a temporary copy of the repository, with a fake `docker`, `claude`,
and (where a test asks) `scripts/launch-agent` that record their arguments instead of acting. No
test changes the repository's own files, needs Docker, or reaches the network.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import yaml

from council_monorepo.tests.auto.completion import ROOT

ORIGIN = "https://github.com/example/council-monorepo.git"
CLONE = "/workspace/council-monorepo"
AGENTS = ("hamilton", "rosalind", "jefferson", "enoch")
REQUIRED_SETUP_VARIABLES = (
    "COUNCIL_GITHUB_APP_ID",
    "COUNCIL_GITHUB_APP_INSTALLATION_ID",
    "COUNCIL_GITHUB_APP_KEY",
    "COUNCIL_SLACK_ENV_FILE",
    "COUNCIL_GIT_USER_NAME",
    "COUNCIL_GIT_USER_EMAIL",
)

# A stand-in for `docker`, `claude`, or `scripts/launch-agent`. It appends one JSON line per call
# to $FAKE_LOG, and answers `docker compose ... ps` with a container ID when the compose project is
# listed in $FAKE_RUNNING (comma-separated), as "Running" is defined (Terms).
FAKE = """#!{python}
import json, os, sys

argv = sys.argv[1:]
with open(os.environ["FAKE_LOG"], "a") as log:
    log.write(json.dumps({{
        "tool": os.path.basename(sys.argv[0]),
        "argv": argv,
        "cwd": os.getcwd(),
        "COUNCIL_INDEX": os.environ.get("COUNCIL_INDEX"),
        "COUNCIL_USAGE_CACHE": os.environ.get("COUNCIL_USAGE_CACHE"),
        "env": {{k: v for k, v in os.environ.items() if k.startswith("COUNCIL_")}},
        "stdin": sys.stdin.read() if os.environ.get("FAKE_READ_STDIN") else None,
    }}) + "\\n")
if os.path.basename(sys.argv[0]) == "docker" and "ps" in argv and "FAKE_PS_ERROR" in os.environ:
    sys.exit(os.environ["FAKE_PS_ERROR"])
if os.path.basename(sys.argv[0]) == "docker" and "ps" in argv:
    project = None
    for i, arg in enumerate(argv):
        if arg in ("-p", "--project-name") and i + 1 < len(argv):
            project = argv[i + 1]
        elif arg.startswith("--project-name="):
            project = arg.split("=", 1)[1]
    running = [p for p in os.environ.get("FAKE_RUNNING", "").split(",") if p]
    if project in running:
        print("0123456789ab")
elif os.path.basename(sys.argv[0]) == "docker" and "exec" in argv:
    sys.stdout.write(os.environ.get("FAKE_EXEC_OUTPUT", ""))
    sys.stdout.flush()
    sys.exit(int(os.environ.get("FAKE_EXEC_EXIT", "0")))
"""


@dataclass
class Call:
    tool: str
    argv: list[str]
    cwd: str
    council_index: str | None
    usage_cache: str | None
    env: dict[str, str]
    stdin: str | None


@dataclass
class Result:
    returncode: int
    output: str
    calls: list[Call]

    def tool_calls(self, tool: str) -> list[Call]:
        return [call for call in self.calls if call.tool == tool]

    def docker_calls_other_than_ps(self) -> list[Call]:
        return [call for call in self.tool_calls("docker") if "ps" not in call.argv]


class MakeRepo:
    """A temporary copy of the repository's `make` surface, with fakes first on `PATH`."""

    def __init__(self, root: Path, *, fake_launcher: bool = False):
        self.root = root
        self.bin = root / ".fake-bin"
        self.log = root / ".fake-log.jsonl"
        self.bin.mkdir()
        shutil.copy2(ROOT / "Makefile", root / "Makefile")
        shutil.copytree(ROOT / ".claude", root / ".claude", ignore=_only_json_settings)
        if (ROOT / ".devcontainer").is_dir():
            shutil.copytree(
                ROOT / ".devcontainer",
                root / ".devcontainer",
                ignore=shutil.ignore_patterns("compose.local.yaml"),
            )
        # The Python project is linked, not copied, so `uv run` in the copy uses the installed
        # environment without syncing.
        for name in ("pyproject.toml", "uv.lock", "src", ".venv"):
            if (ROOT / name).exists():
                (root / name).symlink_to(ROOT / name)
        scripts = root / "scripts"
        scripts.mkdir()
        for path in (ROOT / "scripts").iterdir():
            (scripts / path.name).symlink_to(path)
        script = FAKE.format(python=sys.executable)
        for tool in ("docker", "claude"):
            self._write_fake(self.bin / tool, script)
        if fake_launcher:
            (scripts / "launch-agent").unlink(missing_ok=True)
            self._write_fake(scripts / "launch-agent", script)
        _git(root, "init", "-q", "-b", "main")
        _git(root, "remote", "add", "origin", ORIGIN)

    @staticmethod
    def _write_fake(path: Path, script: str) -> None:
        path.write_text(script)
        path.chmod(0o755)

    def env(self, **extra: str) -> dict[str, str]:
        env = {
            key: value
            for key, value in os.environ.items()
            if not key.startswith(("COUNCIL_", "FAKE_", "MAKE", "GITHUB_BASE_REF"))
        }
        env.update(
            PATH=f"{self.bin}{os.pathsep}{env.get('PATH', '')}",
            FAKE_LOG=str(self.log),
            UV_NO_SYNC="1",
            UV_OFFLINE="1",
        )
        env.update(extra)
        return env

    def make(self, *args: str, env: dict[str, str] | None = None) -> Result:
        self.log.unlink(missing_ok=True)
        completed = subprocess.run(
            ["make", "-s", *args],
            check=False,
            cwd=self.root,
            env=env if env is not None else self.env(),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=120,
        )
        calls = []
        if self.log.exists():
            for line in self.log.read_text().splitlines():
                data = json.loads(line)
                calls.append(
                    Call(
                        data["tool"],
                        data["argv"],
                        data["cwd"],
                        data["COUNCIL_INDEX"],
                        data["COUNCIL_USAGE_CACHE"],
                        data["env"],
                        data["stdin"],
                    )
                )
        return Result(completed.returncode, completed.stdout + completed.stderr, calls)

    def write_compose_local(self) -> None:
        path = self.root / ".devcontainer" / "compose.local.yaml"
        path.parent.mkdir(exist_ok=True)
        path.write_text("services:\n  devcontainer:\n    image: example\n")

    def setup_env(self, **overrides: str | None) -> dict[str, str]:
        """An environment with every variable `make setup` needs (R9), with overrides; a value of
        None removes that variable."""
        key = self.root / "keys" / "app.pem"
        key.parent.mkdir(exist_ok=True)
        key.write_text("not a real key\n")
        slack = self.root / "slack.env"
        slack.write_text("SLACK_BOT_TOKEN=xoxb-test\nSLACK_APP_TOKEN=xapp-test\n")
        pubkey = self.root / "keys" / "pycharm.pub"
        pubkey.write_text("ssh-ed25519 not-a-real-key test\n")
        values: dict[str, str | None] = {
            "COUNCIL_GITHUB_APP_ID": "12345",
            "COUNCIL_GITHUB_APP_INSTALLATION_ID": "67890",
            "COUNCIL_GITHUB_APP_KEY": str(key),
            "COUNCIL_SLACK_ENV_FILE": str(slack),
            "COUNCIL_GIT_USER_NAME": "Council Bot",
            "COUNCIL_GIT_USER_EMAIL": "bot@example.invalid",
            "COUNCIL_PYCHARM_PUBKEY": str(pubkey),
        }
        values.update(overrides)
        return self.env(**{k: v for k, v in values.items() if v is not None})

    def rendered_compose(self) -> dict:
        return yaml.safe_load(
            (self.root / ".devcontainer" / "compose.local.yaml").read_text()
        )


def _only_json_settings(directory: str, names: list[str]) -> list[str]:
    return [
        name
        for name in names
        if not (name.endswith("-settings.json") and Path(directory, name).is_file())
    ]


def _git(root: Path, *args: str) -> None:
    subprocess.run(
        ["git", *args],
        cwd=root,
        check=True,
        capture_output=True,
        env={
            **os.environ,
            "GIT_CONFIG_GLOBAL": "/dev/null",
            "GIT_CONFIG_NOSYSTEM": "1",
        },
    )


def path_without(directory: Path, *missing: str) -> str:
    """A `PATH` holding every command on this one except `missing`, as links in `directory`."""
    directory.mkdir()
    for folder in os.environ["PATH"].split(os.pathsep):
        if not Path(folder).is_dir():
            continue
        for command in Path(folder).iterdir():
            link = directory / command.name
            if command.name not in missing and not link.is_symlink():
                link.symlink_to(command)
    return str(directory)


def sets_variable(call: Call, name: str, value: str) -> bool:
    """Whether a `docker compose exec` call gives its command `name=value`."""
    return f"{name}={value}" in call.argv or (
        option(call.argv, "-e", "--env") == name and call.env.get(name) == value
    )


def option(argv: list[str], *names: str) -> str | None:
    """The value given to an option in `argv` (`-p x`, `--project-name x`, `--project-name=x`)."""
    for i, arg in enumerate(argv):
        if arg in names and i + 1 < len(argv):
            return argv[i + 1]
        for name in names:
            if name.startswith("--") and arg.startswith(name + "="):
                return arg.split("=", 1)[1]
    return None


def project(call: Call) -> str | None:
    return option(call.argv, "-p", "--project-name")


def exec_call(result: Result) -> Call:
    """The one `docker compose ... exec` call a target made."""
    calls = [
        call
        for call in result.tool_calls("docker")
        if "compose" in call.argv and "exec" in call.argv
    ]
    assert len(calls) == 1, result
    return calls[0]


def after_service(call: Call) -> list[str]:
    """The command `docker compose exec` runs: the arguments after the service name."""
    argv = call.argv
    return argv[argv.index("devcontainer", argv.index("exec")) + 1 :]


def runs_as_council(call: Call) -> bool:
    return option(call.argv, "-u", "--user") == "council"


def runs_in_clone(call: Call, compose: dict | None = None) -> bool:
    if option(call.argv, "-w", "--workdir") == CLONE:
        return True
    return bool(compose) and service(compose).get("working_dir") == CLONE


def service(compose: dict) -> dict:
    return compose["services"]["devcontainer"]


def environment(compose: dict) -> dict[str, str]:
    env = service(compose).get("environment") or {}
    if isinstance(env, list):
        env = dict(item.split("=", 1) if "=" in item else (item, "") for item in env)
    return {str(k): "" if v is None else str(v) for k, v in env.items()}


def env_files(compose: dict) -> list[str]:
    files = service(compose).get("env_file") or []
    if isinstance(files, str):
        files = [files]
    return [f["path"] if isinstance(f, dict) else f for f in files]


@dataclass
class Mount:
    type: str
    source: str
    target: str
    read_only: bool


def mounts(compose: dict) -> list[Mount]:
    """The service's mounts, with named volumes resolved to their `name` when one is set."""
    named = compose.get("volumes") or {}
    found = []
    for entry in service(compose).get("volumes") or []:
        if isinstance(entry, str):
            parts = entry.split(":")
            source, target = parts[0], parts[1]
            read_only = len(parts) > 2 and "ro" in parts[2].split(",")
            kind = "bind" if source.startswith(("/", ".", "~", "$")) else "volume"
        else:
            source, target = entry.get("source", ""), entry["target"]
            read_only = bool(entry.get("read_only"))
            kind = entry.get("type", "volume")
        if kind == "volume" and source in named and (named[source] or {}).get("name"):
            source = named[source]["name"]
        found.append(Mount(kind, source, target, read_only))
    return found
