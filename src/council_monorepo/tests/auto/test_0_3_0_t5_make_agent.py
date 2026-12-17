"""AUTO 0.3.0 T5: `make <agent>` in a devcontainer (R17-R19).

A session in devcontainer 0 is also verified by live check LC5 (`050_requirements/0_3_0-AUTO.md`).
"""

from __future__ import annotations

import pytest
import yaml

from council_monorepo.tests.auto.completion import ROOT
from council_monorepo.tests.auto.devcontainer_repo import (
    AGENTS,
    MakeRepo,
    after_service,
    exec_call,
    option,
    project,
    runs_as_council,
    runs_in_clone,
)

pending = pytest.mark.xfail(strict=True, reason="AUTO 0.3.0 T5 not implemented")


def template_compose() -> dict | None:
    path = ROOT / ".devcontainer/compose.template.yaml"
    return yaml.safe_load(path.read_text()) if path.exists() else None


def claude_arguments(command: list[str], agent: str) -> list[str]:
    """The `claude` arguments in a devcontainer command, past the launcher for Enoch (R23)."""
    if agent == "enoch":
        assert "scripts/launch-agent" in command[0]
        command = command[command.index("--") + 1 :]
    assert command[0] == "claude"
    return command[1:]


def assert_session_arguments(
    arguments: list[str], agent: str, step: str | None
) -> None:
    assert option(arguments, "--name") == agent
    assert option(arguments, "--settings") == f".claude/{agent}-settings.json"
    prompt = option(arguments, "--append-system-prompt")
    assert prompt and f"You are {agent.capitalize()}, a Council Agent" in prompt
    if step:
        assert f"This session is working on the {step} step." in prompt
        assert arguments[-1] == f"Proceed with the {step} step"


@pending
@pytest.mark.parametrize("agent", AGENTS)
@pytest.mark.parametrize(("args", "index"), [((), "0"), (("INDEX=5", "LOCAL=0"), "5")])
def test_r17_make_agent_starts_the_session_in_the_devcontainer(
    tmp_path, agent, args, index
):
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    result = repo.make(agent, *args, env=repo.env(FAKE_RUNNING=f"council-{index}"))
    assert result.returncode == 0, result.output
    assert result.tool_calls("claude") == []
    call = exec_call(result)
    assert project(call) == f"council-{index}"
    assert runs_as_council(call)
    assert runs_in_clone(call, template_compose())
    assert "-T" not in call.argv
    assert_session_arguments(claude_arguments(after_service(call), agent), agent, None)


@pending
@pytest.mark.parametrize("agent", ("hamilton", "rosalind"))
def test_r17_the_step_prompt_is_kept(tmp_path, agent):
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    result = repo.make(
        agent, "STEP=requirements", env=repo.env(FAKE_RUNNING="council-0")
    )
    assert result.returncode == 0, result.output
    arguments = claude_arguments(after_service(exec_call(result)), agent)
    assert_session_arguments(arguments, agent, "requirements")


@pending
@pytest.mark.parametrize("agent", AGENTS)
def test_r18_make_agent_does_not_start_a_stopped_devcontainer(tmp_path, agent):
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    result = repo.make(agent, "INDEX=2", env=repo.env(FAKE_RUNNING="council-0"))
    assert result.returncode != 0
    assert "make start INDEX=2" in result.output
    assert result.docker_calls_other_than_ps() == []
    assert result.tool_calls("claude") == []


def test_r19_make_jefferson_local_runs_in_the_current_directory(tmp_path):
    """Not marked xfail: `make jefferson` runs on the host today, and with `LOCAL=1` MUST keep
    doing so."""
    repo = MakeRepo(tmp_path)
    result = repo.make("jefferson", "LOCAL=1")
    assert result.returncode == 0, result.output
    assert result.tool_calls("docker") == []
    calls = result.tool_calls("claude")
    assert len(calls) == 1
    assert calls[0].cwd == str(tmp_path.resolve()) or calls[0].cwd == str(tmp_path)
    assert_session_arguments(calls[0].argv, "jefferson", None)


@pending
@pytest.mark.parametrize("agent", ("hamilton", "rosalind"))
def test_r19_local_is_refused_for_other_agents(tmp_path, agent):
    repo = MakeRepo(tmp_path)
    result = repo.make(agent, "LOCAL=1")
    assert result.returncode != 0
    assert "LOCAL=1" in result.output
    assert "jefferson" in result.output.lower() and "enoch" in result.output.lower()
    assert result.calls == []
