"""AUTO 0.3.0 T4: Prompt-free sessions (R15, R16).

What the deny rules refuse in a session is also verified by live check LC4
(`050_requirements/0_3_0-AUTO.md`).
"""

from __future__ import annotations

import json
import re

import pytest

from council_monorepo.tests.auto.completion import ROOT

DEVCONTAINER = ROOT / ".devcontainer"
MERGE_DENY = "Bash(scripts/agent-gh pr merge:*)"

pending = pytest.mark.xfail(strict=True, reason="AUTO 0.3.0 T4 not implemented")


def managed_settings() -> dict:
    return json.loads((DEVCONTAINER / "managed-settings.json").read_text())


def settings(agent: str) -> dict:
    return json.loads((ROOT / f".claude/{agent}-settings.json").read_text())


@pending
def test_r15_the_dockerfile_installs_the_managed_settings():
    dockerfile = (DEVCONTAINER / "Dockerfile").read_text()
    assert re.search(
        r"^COPY\s+(?:--\S+\s+)*\S*managed-settings\.json\s+"
        r"/etc/claude-code/(?:managed-settings\.json)?\s*$",
        dockerfile,
        re.MULTILINE,
    )


@pending
def test_r15_the_managed_settings_bypass_prompts_and_turn_off_the_sandbox():
    data = managed_settings()
    assert data["permissions"]["defaultMode"] == "bypassPermissions"
    assert data["sandbox"]["enabled"] is False


@pending
def test_r15_the_managed_settings_deny_pushes_to_main_and_force_pushes():
    pushes = [r for r in managed_settings()["permissions"]["deny"] if "git push" in r]
    assert any(re.search(r"[\s(]main\b", r) and ":main" not in r for r in pushes)
    for form in (
        "HEAD:main",
        "refs/heads/main",
        "--force-with-lease",
        "--force",
        " -f",
        "+",
    ):
        assert any(form in rule for rule in pushes), form


@pending
def test_r16_the_merge_deny_stays_in_the_agents_settings():
    for agent in ("hamilton", "rosalind", "jefferson"):
        assert MERGE_DENY in settings(agent)["permissions"]["deny"], agent
    assert MERGE_DENY not in settings("enoch").get("permissions", {}).get("deny", [])
    assert "agent-gh pr merge" not in json.dumps(managed_settings())
