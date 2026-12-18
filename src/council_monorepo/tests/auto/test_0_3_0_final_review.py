"""AUTO 0.3.0: regression tests for the final whole-branch review's findings
(`060_implementation/0_3_0-AUTO.md`, "Final Review").
"""

from __future__ import annotations

import json
import re
from fnmatch import fnmatchcase

import pytest

from council_monorepo.tests.auto.completion import ROOT
from council_monorepo.tests.auto.devcontainer_repo import MakeRepo

DEVCONTAINER = ROOT / ".devcontainer"
SYSTEM_PATH = "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"


def statements(script: str) -> list[str]:
    """The script's lines, without blank lines, comments, and `set` options."""
    lines = (DEVCONTAINER / script).read_text().splitlines()
    return [
        line.strip()
        for line in lines
        if line.strip() and not line.strip().startswith(("#", "set -"))
    ]


@pytest.mark.parametrize("script", ["entrypoint.sh", "init-firewall.sh"])
def test_root_scripts_use_only_root_owned_commands_and_no_writable_directory(script):
    """Critical: root's scripts must not run commands from `council`'s ~/.local/bin, which is
    on the image's PATH, or import Python modules from the clone, their working directory."""
    first = statements(script)[:2]
    assert first == [f"export PATH={SYSTEM_PATH}", "cd /"], first
    text = (DEVCONTAINER / script).read_text()
    for call in re.findall(r"\bpython3\b[^\n]*", text):
        assert call.startswith("python3 -I "), call


@pytest.mark.parametrize(
    "overrides",
    [
        ("INDEX=0", "STAGING_INDEX=0"),
        ("INDEX=99", "SHELL=/bin/sh"),
        ("INDEX=99", "LOCAL=$(shell touch pwned)"),
        ("INDEX=99", "STEP=$(shell touch pwned)"),
        ("INDEX=99", "GITHUB_BASE_REF=$(shell touch pwned)"),
        ("INDEX=$(shell touch pwned)",),
    ],
    ids=["staging-index", "shell", "local", "step", "github-base-ref", "index"],
)
def test_make_remove_refuses_variables_that_change_what_it_runs(tmp_path, overrides):
    """Important: no command-line variable can point `make remove` at another devcontainer or
    run anything else, even while the Makefile is read."""
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    result = repo.make("remove", *overrides, env=repo.env(FAKE_RUNNING="council-0"))
    assert result.returncode != 0
    assert "99" in result.output
    assert result.calls == []
    assert not (tmp_path / "pwned").exists()


@pytest.mark.parametrize(
    "overrides",
    [
        (),
        ("COMPOSE=true",),
        ("COMPOSE_LOCAL=other.yaml",),
        ("STAGING_INDEX=0",),
        ("LOCAL=1", "STEP=validation"),
    ],
    ids=["none", "compose", "compose-local", "staging-index", "agent-session"],
)
def test_make_remove_runs_literal_commands(tmp_path, overrides):
    """Other variables cannot change the two commands `make remove INDEX=99` runs. `LOCAL` and
    `STEP` arrive from an agent's own `make` session."""
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    result = repo.make(
        "remove", "INDEX=99", *overrides, env=repo.env(FAKE_RUNNING="council-99")
    )
    assert result.returncode == 0, result.output
    down, volume = result.docker_calls_other_than_ps()
    assert down.argv == [
        "compose",
        "-f",
        ".devcontainer/compose.local.yaml",
        "-p",
        "council-99",
        "down",
    ]
    assert volume.argv == ["volume", "rm", "council-99-clone"]


def denied(command: str) -> bool:
    """Whether the image's managed settings deny `command` (each `*` matches any text)."""
    rules = json.loads((DEVCONTAINER / "managed-settings.json").read_text())
    for rule in rules["permissions"]["deny"]:
        pattern = rule.removeprefix("Bash(").removesuffix(")")
        if fnmatchcase(command, pattern.replace("[", "[[]")):
            return True
    return False


@pytest.mark.parametrize(
    "command",
    [
        "git push origin main",
        "git push origin HEAD:main",
        "git push origin refs/heads/main",
        "git push origin HEAD:refs/heads/main",
        "git push origin topic:main",
        "git push --force origin topic",
        "git push -f origin topic",
        "git push -uf origin topic",
        "git push -fu origin topic",
        "git push origin --force-with-lease topic",
        "git push origin +topic",
    ],
)
def test_pushes_to_main_and_force_pushes_are_denied(command):
    """Important: the push-to-main and force-push spellings the review found missing."""
    assert denied(command), command


@pytest.mark.parametrize(
    "command",
    [
        "git push origin agent/0.3.0/implementation",
        "git push -u origin agent/0.3.0/implementation",
        "git push origin HEAD:agent/uat/0.3.0/main",
        "git push --dry-run origin agent/0.3.0/implementation",
    ],
)
def test_ordinary_pushes_are_not_denied(command):
    assert not denied(command), command
