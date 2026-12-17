"""AUTO 0.3.0 T6: Usage cache (R20, R21).

Whether headless sessions update the cache is recorded by live check LC6
(`050_requirements/0_3_0-AUTO.md`).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime

import pytest

from council_monorepo.tests.auto.completion import ROOT
from council_monorepo.tests.auto.devcontainer_repo import MakeRepo, environment

USAGE_CACHE = ROOT / "scripts/usage-cache"
RATE_LIMITS = {
    "five_hour": {"used_percentage": 42, "resets_at": 1893456000},
    "seven_day": {"used_percentage": 13, "resets_at": 1893888000},
}
STATUS = {
    "session_id": "abc",
    "model": {"display_name": "Opus"},
    "rate_limits": RATE_LIMITS,
}

pending = pytest.mark.xfail(strict=True, reason="AUTO 0.3.0 T6 not implemented")


def run_statusline(stdin: str, cache=None) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k != "COUNCIL_USAGE_CACHE"}
    if cache is not None:
        env["COUNCIL_USAGE_CACHE"] = str(cache)
    return subprocess.run(
        [str(USAGE_CACHE)],
        cwd=ROOT,
        env=env,
        input=stdin,
        check=False,
        capture_output=True,
        text=True,
        timeout=60,
    )


def assert_one_line(result: subprocess.CompletedProcess) -> None:
    assert result.returncode == 0, result.stderr
    assert len(result.stdout.strip().splitlines()) == 1


@pending
def test_r20_the_statusline_writes_the_rate_limits(tmp_path):
    cache = tmp_path / "usage-cache.json"
    result = run_statusline(json.dumps(STATUS), cache)
    assert_one_line(result)
    data = json.loads(cache.read_text())
    assert data["rate_limits"] == RATE_LIMITS
    assert datetime.fromisoformat(data["written_at"])
    assert sorted(p.name for p in tmp_path.iterdir()) == ["usage-cache.json"]


@pending
@pytest.mark.parametrize(
    "stdin",
    [json.dumps({k: v for k, v in STATUS.items() if k != "rate_limits"}), "not json {"],
    ids=["no-rate-limits", "unparseable"],
)
def test_r20_without_rate_limits_the_cache_is_unchanged(tmp_path, stdin):
    cache = tmp_path / "usage-cache.json"
    cache.write_text('{"rate_limits": {}, "written_at": "2026-01-01T00:00:00+00:00"}')
    before = cache.read_text()
    result = run_statusline(stdin, cache)
    assert_one_line(result)
    assert cache.read_text() == before
    assert sorted(p.name for p in tmp_path.iterdir()) == ["usage-cache.json"]


@pending
def test_r20_without_a_cache_path_the_statusline_still_prints(tmp_path):
    result = run_statusline(json.dumps(STATUS))
    assert_one_line(result)


@pending
def test_r21_the_statusline_is_set_in_both_places():
    managed = json.loads((ROOT / ".devcontainer/managed-settings.json").read_text())
    assert (
        managed["statusLine"]["command"]
        == "/workspace/council-monorepo/scripts/usage-cache"
    )
    enoch = json.loads((ROOT / ".claude/enoch-settings.json").read_text())
    assert enoch["statusLine"]["command"] == "scripts/usage-cache"


@pending
def test_r21_the_devcontainer_cache_sits_in_the_login_volume(tmp_path):
    repo = MakeRepo(tmp_path)
    assert repo.make("setup", env=repo.setup_env()).returncode == 0
    variables = environment(repo.rendered_compose())
    assert variables["COUNCIL_USAGE_CACHE"] == "/home/council/.claude/usage-cache.json"


@pending
def test_r21_enochs_host_cache_is_ignored_by_git(tmp_path):
    ignored = subprocess.run(
        ["git", "check-ignore", "-q", "--no-index", ".usage-cache/usage.json"],
        cwd=ROOT,
        check=False,
    )
    assert ignored.returncode == 0

    repo = MakeRepo(tmp_path, fake_launcher=True)
    result = repo.make("enoch", "LOCAL=1")
    assert result.returncode == 0, result.output
    calls = result.tool_calls("launch-agent")
    assert len(calls) == 1
    assert calls[0].usage_cache == ".usage-cache/usage.json"

    result = repo.make(
        "enoch", "LOCAL=1", env=repo.env(COUNCIL_USAGE_CACHE="/tmp/x.json")
    )
    assert result.tool_calls("launch-agent")[0].usage_cache == "/tmp/x.json"


@pending
def test_r20_the_statusline_is_a_wrapper_around_a_python_module():
    text = USAGE_CACHE.read_text()
    assert len(text.splitlines()) <= 10
    assert "council_monorepo." in text


# The module behind `scripts/usage-cache` (R20), run directly: the wrapper is outside the
# Implementation step's grant (Implementation, Q1), so these tests show the module's behaviour
# until it exists.


def run_module(stdin: str, cache=None) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k != "COUNCIL_USAGE_CACHE"}
    if cache is not None:
        env["COUNCIL_USAGE_CACHE"] = str(cache)
    return subprocess.run(
        [sys.executable, "-m", "council_monorepo.usage_cache"],
        cwd=ROOT,
        env=env,
        input=stdin,
        check=False,
        capture_output=True,
        text=True,
        timeout=60,
    )


def test_r20_module_writes_the_rate_limits(tmp_path):
    cache = tmp_path / "usage-cache.json"
    result = run_module(json.dumps(STATUS), cache)
    assert_one_line(result)
    data = json.loads(cache.read_text())
    assert data["rate_limits"] == RATE_LIMITS
    assert datetime.fromisoformat(data["written_at"]).tzinfo is not None
    assert sorted(p.name for p in tmp_path.iterdir()) == ["usage-cache.json"]


def test_r20_module_replaces_an_existing_cache(tmp_path):
    cache = tmp_path / "usage-cache.json"
    cache.write_text('{"rate_limits": {}, "written_at": "2026-01-01T00:00:00+00:00"}')
    result = run_module(json.dumps(STATUS), cache)
    assert_one_line(result)
    assert json.loads(cache.read_text())["rate_limits"] == RATE_LIMITS
    assert sorted(p.name for p in tmp_path.iterdir()) == ["usage-cache.json"]


@pytest.mark.parametrize(
    "stdin",
    [
        json.dumps({k: v for k, v in STATUS.items() if k != "rate_limits"}),
        json.dumps({**STATUS, "rate_limits": None}),
        "not json {",
        "[1, 2]",
        "",
    ],
    ids=["no-rate-limits", "null-rate-limits", "unparseable", "not-an-object", "empty"],
)
def test_r20_module_without_rate_limits_leaves_the_cache_unchanged(tmp_path, stdin):
    cache = tmp_path / "usage-cache.json"
    cache.write_text('{"rate_limits": {}, "written_at": "2026-01-01T00:00:00+00:00"}')
    before = cache.read_text()
    result = run_module(stdin, cache)
    assert_one_line(result)
    assert cache.read_text() == before
    assert sorted(p.name for p in tmp_path.iterdir()) == ["usage-cache.json"]


def test_r20_module_without_a_cache_path_still_prints():
    assert_one_line(run_module(json.dumps(STATUS)))


def test_r20_module_with_an_unwritable_cache_path_still_prints(tmp_path):
    result = run_module(json.dumps(STATUS), tmp_path / "missing-dir" / "cache.json")
    assert_one_line(result)
    assert not (tmp_path / "missing-dir").exists()
