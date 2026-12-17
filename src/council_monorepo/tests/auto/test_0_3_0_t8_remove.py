"""AUTO 0.3.0 T8: `make remove` for the staging devcontainer (R24, R25).

Removing devcontainer 99 from Enoch's host session is also verified by live check LC8
(`050_requirements/0_3_0-AUTO.md`).
"""

from __future__ import annotations

import json

import pytest

from council_monorepo.tests.auto.completion import ROOT
from council_monorepo.tests.auto.devcontainer_repo import MakeRepo, project

REMOVE = "make remove INDEX=99"

pending = pytest.mark.xfail(strict=True, reason="AUTO 0.3.0 T8 not implemented")


@pending
def test_r24_make_remove_removes_the_staging_devcontainer_and_its_clone(tmp_path):
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    result = repo.make("remove", "INDEX=99", env=repo.env(FAKE_RUNNING="council-99"))
    assert result.returncode == 0, result.output
    calls = result.docker_calls_other_than_ps()
    assert len(calls) == 2, result
    down, volume = calls
    assert "compose" in down.argv and "down" in down.argv
    assert project(down) == "council-99"
    assert "-v" not in down.argv and "--volumes" not in down.argv
    assert volume.argv == ["volume", "rm", "council-99-clone"]
    assert not any("council-99-claude" in arg for call in calls for arg in call.argv)


@pending
@pytest.mark.parametrize("args", [(), ("INDEX=0",), ("INDEX=98",), ("INDEX=",)])
def test_r24_make_remove_refuses_every_other_index(tmp_path, args):
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    result = repo.make(
        "remove", *args, env=repo.env(FAKE_RUNNING="council-0,council-98")
    )
    assert result.returncode != 0
    assert "99" in result.output
    assert result.tool_calls("docker") == []


@pending
def test_r25_enochs_settings_allow_only_the_staging_removal():
    data = json.loads((ROOT / ".claude/enoch-settings.json").read_text())
    allow = data["permissions"]["allow"]
    excluded = data["sandbox"]["excludedCommands"]
    assert f"Bash({REMOVE})" in allow
    assert REMOVE in excluded
    for entry in [*allow, *excluded]:
        if "make remove" in entry or "docker" in entry:
            assert entry in (f"Bash({REMOVE})", REMOVE), entry
