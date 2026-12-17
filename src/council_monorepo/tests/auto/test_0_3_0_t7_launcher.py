"""AUTO 0.3.0 T7: Launcher, terminal path (R22, R23).

Asking at the Operator's terminal is also verified by live check LC7
(`050_requirements/0_3_0-AUTO.md`).
"""

from __future__ import annotations

import json
import os
import select
import subprocess
import sys
import time
from datetime import UTC, datetime

import pytest

from council_monorepo.tests.auto.completion import ROOT
from council_monorepo.tests.auto.devcontainer_repo import (
    MakeRepo,
    after_service,
    exec_call,
    project,
)

LAUNCHER = ROOT / "scripts/launch-agent"
PROMPT = "Start enoch? [y/N]"
FUTURE = int(time.time()) + 3600
PAST = int(time.time()) - 3600

pending = pytest.mark.xfail(strict=True, reason="AUTO 0.3.0 T7 not implemented")


def write_cache(path, *windows) -> None:
    rate_limits = {
        f"window_{i}": {"used_percentage": used, "resets_at": resets}
        for i, (used, resets) in enumerate(windows)
    }
    path.write_text(
        json.dumps({"rate_limits": rate_limits, "written_at": "2026-12-17T00:00Z"})
    )


def command(marker) -> list[str]:
    """The agent command the launcher starts: it records that it ran, and exits 7."""
    return ["sh", "-c", f"echo started > {marker}; exit 7"]


def launch_env(cache) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if k != "COUNCIL_USAGE_CACHE"}
    if cache is not None:
        env["COUNCIL_USAGE_CACHE"] = str(cache)
    return env


def launch_without_terminal(cache, marker) -> subprocess.CompletedProcess:
    return subprocess.run(
        [str(LAUNCHER), "enoch", "--", *command(marker)],
        cwd=ROOT,
        env=launch_env(cache),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        text=True,
        timeout=60,
    )


def launch_at_terminal(cache, marker, answer: str) -> tuple[int, str]:
    """Run the launcher with a terminal on standard input, answering its prompt with `answer`."""
    try:
        master, slave = os.openpty()
    except PermissionError:
        pytest.skip(
            "no pseudo-terminal in this environment (e.g. a sandboxed agent session); "
            "runs in CI and in devcontainers"
        )
    process = subprocess.Popen(
        [str(LAUNCHER), "enoch", "--", *command(marker)],
        cwd=ROOT,
        env=launch_env(cache),
        stdin=slave,
        stdout=slave,
        stderr=slave,
        close_fds=True,
    )
    os.close(slave)
    output, answered, deadline = b"", False, time.monotonic() + 60
    try:
        while time.monotonic() < deadline:
            ready, _, _ = select.select([master], [], [], 0.2)
            if ready:
                try:
                    data = os.read(master, 1024)
                except OSError:
                    break
                if not data:
                    break
                output += data
                if not answered and b"[y/N]" in output:
                    os.write(master, answer.encode() + b"\n")
                    answered = True
            elif process.poll() is not None:
                break
        else:
            process.kill()
        return process.wait(timeout=10), output.decode(errors="replace")
    finally:
        os.close(master)


@pending
@pytest.mark.parametrize(
    "windows",
    [
        (),
        ((95, FUTURE), (10, FUTURE)),
        ((99, PAST), (40, FUTURE)),
    ],
    ids=["no-windows", "at-95", "only-the-high-window-expired"],
)
def test_r22_at_or_below_95_the_agent_starts_without_asking(tmp_path, windows):
    cache, marker = tmp_path / "cache.json", tmp_path / "started"
    write_cache(cache, *windows)
    result = launch_without_terminal(cache, marker)
    assert result.returncode == 7, result.stdout + result.stderr
    assert marker.exists()
    assert PROMPT not in result.stdout + result.stderr


@pending
@pytest.mark.parametrize("cache_state", ["unset", "missing", "unreadable"])
def test_r22_with_no_readable_cache_the_agent_starts(tmp_path, cache_state):
    cache, marker = tmp_path / "cache.json", tmp_path / "started"
    if cache_state == "unreadable":
        cache.write_text("not json {")
    result = launch_without_terminal(None if cache_state == "unset" else cache, marker)
    assert result.returncode == 7, result.stdout + result.stderr
    assert marker.exists()


@pending
@pytest.mark.parametrize(
    "resets",
    [FUTURE, datetime.fromtimestamp(FUTURE, UTC).isoformat()],
    ids=["epoch", "iso-8601"],
)
@pytest.mark.parametrize(
    ("answer", "starts"), [("y", True), ("yes", True), ("n", False), ("", False)]
)
def test_r22_above_95_it_asks_at_the_terminal(tmp_path, resets, answer, starts):
    cache, marker = tmp_path / "cache.json", tmp_path / "started"
    write_cache(cache, (96, resets), (20, FUTURE))
    returncode, output = launch_at_terminal(cache, marker, answer)
    assert PROMPT in output
    assert marker.exists() is starts
    assert (returncode == 7) if starts else (returncode != 0)


@pending
def test_r22_above_95_with_no_terminal_it_does_not_start(tmp_path):
    cache, marker = tmp_path / "cache.json", tmp_path / "started"
    write_cache(cache, (96, FUTURE))
    result = launch_without_terminal(cache, marker)
    assert result.returncode != 0
    assert not marker.exists()


@pending
def test_r22_the_launcher_is_a_wrapper_around_a_python_module():
    text = LAUNCHER.read_text()
    assert len(text.splitlines()) <= 10
    assert "council_monorepo." in text


@pending
def test_r23_make_enoch_uses_the_launcher_in_the_devcontainer(tmp_path):
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    result = repo.make("enoch", env=repo.env(FAKE_RUNNING="council-0"))
    assert result.returncode == 0, result.output
    call = exec_call(result)
    assert project(call) == "council-0"
    assert "-T" not in call.argv
    inner = after_service(call)
    assert inner[0].endswith("scripts/launch-agent")
    assert inner[1:3] == ["enoch", "--"]
    assert inner[3] == "claude"


@pending
def test_r23_make_enoch_local_uses_the_launcher_on_the_host(tmp_path):
    repo = MakeRepo(tmp_path, fake_launcher=True)
    result = repo.make("enoch", "LOCAL=1")
    assert result.returncode == 0, result.output
    assert result.tool_calls("docker") == []
    calls = result.tool_calls("launch-agent")
    assert len(calls) == 1
    assert calls[0].argv[:3] == ["enoch", "--", "claude"]


@pending
@pytest.mark.parametrize("agent", ("hamilton", "rosalind", "jefferson"))
def test_r23_other_agents_do_not_use_the_launcher(tmp_path, agent):
    repo = MakeRepo(tmp_path, fake_launcher=True)
    repo.write_compose_local()
    result = repo.make(agent, env=repo.env(FAKE_RUNNING="council-0"))
    assert result.returncode == 0, result.output
    assert result.tool_calls("launch-agent") == []
    assert "launch-agent" not in " ".join(after_service(exec_call(result)))


# The module behind `scripts/launch-agent` (R22), run directly: the wrapper is outside the
# Implementation step's grant (Implementation, Q1), so these tests show the module's behaviour
# until it exists. Asking at a terminal is shown through the wrapper's tests above and LC7.

MODULE = [sys.executable, "-m", "council_monorepo.launch_agent"]


def run_module(cache, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [*MODULE, *args],
        cwd=ROOT,
        env=launch_env(cache),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        text=True,
        timeout=60,
    )


@pytest.mark.parametrize(
    "windows",
    [
        (),
        ((95, FUTURE), (10, FUTURE)),
        ((99, PAST), (40, FUTURE)),
        ((99, datetime.fromtimestamp(PAST, UTC).isoformat()),),
        ((99, "2020-01-01T00:00:00Z"),),
    ],
    ids=["no-windows", "at-95", "epoch-expired", "iso-expired", "iso-z-expired"],
)
def test_r22_module_at_or_below_95_starts_without_asking(tmp_path, windows):
    cache, marker = tmp_path / "cache.json", tmp_path / "started"
    write_cache(cache, *windows)
    result = run_module(cache, "enoch", "--", *command(marker))
    assert result.returncode == 7, result.stdout + result.stderr
    assert marker.exists()
    assert PROMPT not in result.stdout + result.stderr


@pytest.mark.parametrize(
    "content",
    [None, "not json {", "[]", '{"rate_limits": "x"}', '{"rate_limits": {"w": 3}}'],
    ids=["missing", "unparseable", "not-an-object", "bad-rate-limits", "bad-window"],
)
def test_r22_module_with_no_readable_cache_starts(tmp_path, content):
    cache, marker = tmp_path / "cache.json", tmp_path / "started"
    if content is not None:
        cache.write_text(content)
    result = run_module(cache, "enoch", "--", *command(marker))
    assert result.returncode == 7, result.stdout + result.stderr
    assert marker.exists()


def test_r22_module_with_no_cache_variable_starts(tmp_path):
    marker = tmp_path / "started"
    result = run_module(None, "enoch", "--", *command(marker))
    assert result.returncode == 7, result.stdout + result.stderr
    assert marker.exists()


@pytest.mark.parametrize(
    "resets",
    [FUTURE, datetime.fromtimestamp(FUTURE, UTC).isoformat(), "2999-01-01T00:00:00Z"],
    ids=["epoch", "iso-8601", "iso-z"],
)
def test_r22_module_above_95_with_no_terminal_does_not_start(tmp_path, resets):
    cache, marker = tmp_path / "cache.json", tmp_path / "started"
    write_cache(cache, (96, resets), (20, FUTURE))
    result = run_module(cache, "enoch", "--", *command(marker))
    assert result.returncode != 0
    assert not marker.exists()
    assert "96" in result.stderr


@pytest.mark.parametrize(
    "args",
    [(), ("enoch",), ("enoch", "--"), ("enoch", "claude")],
    ids=["nothing", "no-separator", "no-command", "missing-separator"],
)
def test_r22_module_refuses_a_malformed_command_line(tmp_path, args):
    result = run_module(None, *args)
    assert result.returncode == 2
    assert "usage" in result.stderr
