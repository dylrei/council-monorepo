"""AUTO 0.4.0 T10: the launcher with no terminal (R45-R47).

Its tests with a usable cache at or below 95%, and at a terminal above 95%, are 0.3.0 AUTO R22's
(`test_0_3_0_t7_launcher.py`). 0.3.0's tests that it started with no terminal and no usable cache
moved here, rewritten.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta

import pytest

from council_monorepo.tests.auto.test_0_3_0_t7_launcher import (
    FUTURE,
    PROMPT,
    command,
    launch_at_terminal,
    run_module,
)
from council_monorepo.tests.auto.texts import unbuilt

NOT_STARTED = 75
WINDOW = {"used_percentage": 10, "resets_at": FUTURE}


def written(hours_ago: float = 0) -> str:
    return (datetime.now(UTC) - timedelta(hours=hours_ago)).isoformat()


UNUSABLE = {
    "missing": None,
    "unparseable": "not json {",
    "not-an-object": "[]",
    "no-written-at": json.dumps({"rate_limits": {"w": WINDOW}}),
    "bad-written-at": json.dumps({"rate_limits": {"w": WINDOW}, "written_at": "now"}),
    "bad-rate-limits": json.dumps({"rate_limits": "x", "written_at": written()}),
    "no-windows": json.dumps({"rate_limits": {}, "written_at": written()}),
    "bad-window": json.dumps({"rate_limits": {"w": 3}, "written_at": written()}),
    "old": json.dumps({"rate_limits": {"w": WINDOW}, "written_at": written(5.1)}),
}


def cache_with(tmp_path, content: str | None):
    cache = tmp_path / "cache.json"
    if content is not None:
        cache.write_text(content)
    return cache


@unbuilt("T10")
@pytest.mark.parametrize("state", UNUSABLE)
def test_r45_with_no_terminal_an_unusable_cache_starts_nothing(tmp_path, state):
    marker = tmp_path / "started"
    cache = cache_with(tmp_path, UNUSABLE[state])
    result = run_module(cache, "enoch", "--", *command(marker))
    assert result.returncode == NOT_STARTED, result.stderr
    assert not marker.exists()
    assert "interactive session" in result.stderr


@unbuilt("T10")
def test_r45_with_no_terminal_an_unset_cache_starts_nothing(tmp_path):
    marker = tmp_path / "started"
    result = run_module(None, "enoch", "--", *command(marker))
    assert result.returncode == NOT_STARTED, result.stderr
    assert not marker.exists()


def test_r45_with_no_terminal_a_cache_under_5_hours_old_starts(tmp_path):
    """Not marked xfail: it starts today, and MUST keep starting."""
    marker = tmp_path / "started"
    data = {"rate_limits": {"w": WINDOW}, "written_at": written(4.9)}
    cache = cache_with(tmp_path, json.dumps(data))
    result = run_module(cache, "enoch", "--", *command(marker))
    assert result.returncode == 7, result.stderr
    assert marker.exists()


@unbuilt("T10")
def test_r46_above_95_it_says_when_that_can_change(tmp_path):
    marker = tmp_path / "started"
    soon = datetime.now(UTC).replace(microsecond=0) + timedelta(hours=2)
    late = soon + timedelta(days=3)
    windows = {
        "five_hour": {"used_percentage": 40, "resets_at": soon.isoformat()},
        "seven_day": {"used_percentage": 96, "resets_at": late.timestamp()},
    }
    data = {"rate_limits": windows, "written_at": written()}
    cache = cache_with(tmp_path, json.dumps(data))
    result = run_module(cache, "enoch", "--", *command(marker))
    assert result.returncode == NOT_STARTED, result.stderr
    assert not marker.exists()
    assert "96" in result.stderr
    assert late.strftime("%Y-%m-%dT%H:%M") in result.stderr
    assert soon.strftime("%Y-%m-%dT%H:%M") not in result.stderr


@unbuilt("T10")
def test_r46_with_several_windows_above_95_it_gives_the_latest_reset(tmp_path):
    marker = tmp_path / "started"
    soon = datetime.now(UTC).replace(microsecond=0) + timedelta(hours=2)
    late = soon + timedelta(days=3)
    windows = {
        "five_hour": {"used_percentage": 99, "resets_at": soon.isoformat()},
        "seven_day": {"used_percentage": 96, "resets_at": late.isoformat()},
        "other": {"used_percentage": 98, "resets_at": soon.timestamp()},
    }
    data = {"rate_limits": windows, "written_at": written()}
    cache = cache_with(tmp_path, json.dumps(data))
    result = run_module(cache, "enoch", "--", *command(marker))
    assert result.returncode == NOT_STARTED, result.stderr
    assert late.strftime("%Y-%m-%dT%H:%M") in result.stderr
    assert soon.strftime("%Y-%m-%dT%H:%M") not in result.stderr


@pytest.mark.parametrize("state", UNUSABLE)
def test_r47_at_a_terminal_it_still_starts_without_asking(tmp_path, state):
    """Not marked xfail: 0.3.0 AUTO R22's behaviour, which MUST be kept."""
    marker = tmp_path / "started"
    cache = cache_with(tmp_path, UNUSABLE[state])
    returncode, output = launch_at_terminal(cache, marker, "n")
    assert returncode == 7, output
    assert marker.exists()
    assert PROMPT not in output
