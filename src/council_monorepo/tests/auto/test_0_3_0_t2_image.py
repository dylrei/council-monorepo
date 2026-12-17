"""AUTO 0.3.0 T2: Devcontainer image behind a checked firewall (R4, R5, R9).

R6-R8 are verified by live checks LC1 and LC2 (`050_requirements/0_3_0-AUTO.md`).
"""

from __future__ import annotations

import re
import subprocess

import pytest

from council_monorepo.tests.auto.completion import ROOT
from council_monorepo.tests.auto.devcontainer_repo import (
    ORIGIN,
    REQUIRED_SETUP_VARIABLES,
    MakeRepo,
)

DEVCONTAINER = ROOT / ".devcontainer"
VERSION = r"v?(\d+\.\d+\.\d+)\b"
TOOLS = {
    "Claude Code": [
        rf"claude-code@{VERSION}",
        rf"install\.sh\S*\s*\|\s*(?:ba)?sh\s+-s\s+(?:--\s+)?{VERSION}",
    ],
    "uv": [rf"\buv(?:==|@|:|/|_|-){VERSION}", rf"astral\.sh/uv/{VERSION}"],
    "gh": [rf"\bgh(?:==|=|@|:|_|-){VERSION}", rf"cli/cli/releases/download/{VERSION}"],
}
REQUIRED_HOSTS = {
    "github.com",
    "api.github.com",
    "api.anthropic.com",
    "pypi.org",
    "files.pythonhosted.org",
    "slack.com",
}

pending = pytest.mark.xfail(strict=True, reason="AUTO 0.3.0 T2 not implemented")


def dockerfile_with_args() -> str:
    """The Dockerfile's text with each `ARG NAME=value` default substituted for `$NAME` and
    `${NAME}`."""
    text = (DEVCONTAINER / "Dockerfile").read_text()
    for name, value in re.findall(r"^ARG\s+(\w+)=(\S+)", text, re.MULTILINE):
        text = re.sub(rf"\$\{{{name}\}}|\${name}\b", value.strip("\"'"), text)
    return text


@pending
def test_r4_the_dockerfile_pins_its_versions():
    text = dockerfile_with_args()
    froms = re.findall(r"^FROM\s+(?:--\S+\s+)*(\S+)", text, re.MULTILINE)
    assert froms
    for image in froms:
        assert re.fullmatch(
            r"[^\s:@]+(?::[^\s:@]+)?:[^\s@]+@sha256:[0-9a-f]{64}", image
        ), image
    for tool, patterns in TOOLS.items():
        assert any(re.search(p, text) for p in patterns), (
            f"{tool} has no exact x.y.z version"
        )
    assert not re.search(r"\blatest\b", text, re.IGNORECASE)
    assert not re.search(r"(?:@|==|=)\s*[\^~>]|>=|~=|\.x\b|@\*", text)


@pending
def test_r5_the_allowlist_names_exact_hosts():
    hosts = []
    for line in (DEVCONTAINER / "allowlist.txt").read_text().splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            hosts.append(line)
    assert hosts
    for host in hosts:
        assert "*" not in host
        assert re.fullmatch(r"[a-z0-9-]+(\.[a-z0-9-]+)+", host), host
    assert REQUIRED_HOSTS <= set(hosts)


@pending
def test_r9_make_setup_renders_the_compose_file(tmp_path):
    repo = MakeRepo(tmp_path)
    result = repo.make("setup", env=repo.setup_env())
    assert result.returncode == 0, result.output
    assert (tmp_path / ".devcontainer/compose.local.yaml").is_file()
    assert result.docker_calls_other_than_ps() == []


@pending
def test_r9_the_rendered_compose_file_is_ignored_by_git():
    ignored = subprocess.run(
        ["git", "check-ignore", "-q", ".devcontainer/compose.local.yaml"],
        cwd=ROOT,
        check=False,
    )
    assert ignored.returncode == 0


@pending
def test_r9_make_setup_names_each_missing_variable_and_writes_nothing(tmp_path):
    repo = MakeRepo(tmp_path)
    result = repo.make(
        "setup", env=repo.setup_env(**dict.fromkeys(REQUIRED_SETUP_VARIABLES))
    )
    assert result.returncode != 0
    for name in REQUIRED_SETUP_VARIABLES:
        assert name in result.output
    assert not (tmp_path / ".devcontainer/compose.local.yaml").exists()

    result = repo.make("setup", env=repo.setup_env(COUNCIL_GIT_USER_EMAIL=None))
    assert result.returncode != 0
    assert "COUNCIL_GIT_USER_EMAIL" in result.output
    assert not (tmp_path / ".devcontainer/compose.local.yaml").exists()


@pending
def test_r9_the_repository_url_defaults_to_origin_and_can_be_overridden(tmp_path):
    repo = MakeRepo(tmp_path)
    assert repo.make("setup", env=repo.setup_env()).returncode == 0
    assert ORIGIN in (tmp_path / ".devcontainer/compose.local.yaml").read_text()

    other = "https://github.com/example/other.git"
    assert (
        repo.make("setup", env=repo.setup_env(COUNCIL_REPO_URL=other)).returncode == 0
    )
    assert other in (tmp_path / ".devcontainer/compose.local.yaml").read_text()


@pending
def test_r9_make_setup_refuses_a_repository_url_that_is_not_https(tmp_path):
    repo = MakeRepo(tmp_path)
    result = repo.make(
        "setup",
        env=repo.setup_env(
            COUNCIL_REPO_URL="git@github.com:example/council-monorepo.git"
        ),
    )
    assert result.returncode != 0
    assert "https" in result.output.lower()
    assert not (tmp_path / ".devcontainer/compose.local.yaml").exists()
