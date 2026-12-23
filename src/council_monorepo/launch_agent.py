"""The launcher: `python -m council_monorepo.launch_agent <agent> -- <command...>` (AUTO 0.3.0 R22,
0.4.0 R45-R47).

Run by `scripts/launch-agent`, and by Dispatch. Reads the usage cache named by
`COUNCIL_USAGE_CACHE` (written by `council_monorepo.usage_cache`) and takes the highest
`used_percentage` among windows whose `resets_at` (epoch seconds or ISO 8601) has not passed.

With a terminal on standard input: above 95, it asks `Start <agent>? [y/N]` and starts only on `y`
or `yes`; on any other answer or end of input it exits 1 without starting. At or below 95, or with
no cache, an unreadable cache, or only expired windows, it starts without asking.

With no terminal: above 95, or when the cache is missing, unreadable, or more than 5 hours old, it
starts nothing and exits 75, saying why and when that can next change.

Starting replaces this process with `<command...>`.
"""

from __future__ import annotations

import json
import os
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

CACHE_VARIABLE = "COUNCIL_USAGE_CACHE"
THRESHOLD = 95
MAX_AGE = 5 * 60 * 60  # seconds
NOT_STARTED = 75
USAGE = "usage: launch-agent <agent> -- <command...>"


def reset_time(value: Any) -> float | None:
    """`resets_at` as epoch seconds; None when it is neither epoch seconds nor ISO 8601."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int | float):
        return float(value)
    if isinstance(value, str):
        try:
            moment = datetime.fromisoformat(value)
        except ValueError:
            return None
        if moment.tzinfo is None:
            return None
        return moment.timestamp()
    return None


def readable_windows(cache: dict[str, Any]) -> list[tuple[float, float | None]]:
    """Each window's `used_percentage` and reset time, for the windows that can be read.

    The reset time is None when `resets_at` cannot be read: such a window counts as not reset,
    since it cannot be shown to have passed.
    """
    rate_limits = cache.get("rate_limits")
    if not isinstance(rate_limits, dict):
        return []
    found = []
    for window in rate_limits.values():
        if not isinstance(window, dict):
            continue
        used = window.get("used_percentage")
        if isinstance(used, bool) or not isinstance(used, int | float):
            continue
        found.append((used, reset_time(window.get("resets_at"))))
    return found


def current_windows(
    cache: dict[str, Any], now: float
) -> list[tuple[float, float | None]]:
    return [
        (used, resets)
        for used, resets in readable_windows(cache)
        if resets is None or resets > now
    ]


def highest_usage(cache: dict[str, Any], now: float) -> float | None:
    """The highest `used_percentage` among windows that have not reset; None if there are none."""
    return max((used for used, _ in current_windows(cache, now)), default=None)


def why_not_unattended(path: str | None, now: float) -> str | None:
    """Why nothing starts with no terminal, and when that can next change (R45, R46); None when a
    session can start."""
    refresh = "until an interactive session refreshes it"
    cache = read_cache(path)
    written = reset_time(cache.get("written_at")) if cache is not None else None
    if cache is None or written is None or not readable_windows(cache):
        return f"the usage cache is missing or cannot be read, {refresh}"
    if now - written > MAX_AGE:
        return f"the usage cache is more than {MAX_AGE // 3600} hours old, {refresh}"
    above = [
        (used, resets)
        for used, resets in current_windows(cache, now)
        if used > THRESHOLD
    ]
    if not above:
        return None
    usage = f"plan usage is at {max(used for used, _ in above)}%, above {THRESHOLD}%"
    resets = [moment for _, moment in above if moment is not None]
    if len(resets) < len(above):
        return f"{usage}, and the cache does not say until when, {refresh}"
    return f"{usage}, until {datetime.fromtimestamp(max(resets), UTC).isoformat()}"


def read_cache(path: str | None) -> dict[str, Any] | None:
    if not path:
        return None
    try:
        data = json.loads(Path(path).read_text())
    except OSError, ValueError:
        return None
    return data if isinstance(data, dict) else None


def confirmed(agent: str, used: float) -> bool:
    """Ask at the terminal; False at end of input."""
    print(f"Plan usage is at {used}%, above {THRESHOLD}%.", flush=True)
    try:
        answer = input(f"Start {agent}? [y/N] ")
    except EOFError:
        return False
    return answer.strip().lower() in ("y", "yes")


def refusal(agent: str) -> int | None:
    """The exit status when `agent` is not to be started, having said why; None to start it."""
    path = os.environ.get(CACHE_VARIABLE)
    if not sys.stdin.isatty():
        reason = why_not_unattended(path, time.time())
        if reason is None:
            return None
        print(f"{agent} was not started: {reason}.", file=sys.stderr)
        return NOT_STARTED
    cache = read_cache(path)
    used = highest_usage(cache, time.time()) if cache is not None else None
    if used is not None and used > THRESHOLD and not confirmed(agent, used):
        print(f"{agent} was not started.", file=sys.stderr)
        return 1
    return None


def main(argv: list[str]) -> int:
    if len(argv) < 3 or argv[1] != "--":
        print(USAGE, file=sys.stderr)
        return 2
    agent, command = argv[0], argv[2:]
    refused = refusal(agent)
    if refused is not None:
        return refused
    sys.stdout.flush()
    sys.stderr.flush()
    try:
        os.execvp(command[0], command)
    except OSError as error:
        print(f"could not start {agent}: {error}", file=sys.stderr)
        return 127
    return 0  # not reached: execvp replaces this process


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
