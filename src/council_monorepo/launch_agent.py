"""The launcher: `python -m council_monorepo.launch_agent <agent> -- <command...>` (AUTO R22).

Run by `scripts/launch-agent`. Reads the usage cache named by `COUNCIL_USAGE_CACHE` (written by
`council_monorepo.usage_cache`) and takes the highest `used_percentage` among windows whose
`resets_at` (epoch seconds or ISO 8601) has not passed. Above 95, it asks `Start <agent>? [y/N]` at
the terminal and starts only on `y` or `yes`; on any other answer, end of input, or no terminal on
standard input, it exits 1 without starting. At or below 95, or with no cache, an unreadable cache,
or only expired windows, it starts without asking. Starting replaces this process with
`<command...>`.
"""

from __future__ import annotations

import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

CACHE_VARIABLE = "COUNCIL_USAGE_CACHE"
THRESHOLD = 95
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


def highest_usage(cache: dict[str, Any], now: float) -> float | None:
    """The highest `used_percentage` among windows that have not reset; None if there are none.

    A window whose `resets_at` cannot be read is counted, since it cannot be shown to have passed.
    """
    rate_limits = cache.get("rate_limits")
    if not isinstance(rate_limits, dict):
        return None
    highest = None
    for window in rate_limits.values():
        if not isinstance(window, dict):
            continue
        used = window.get("used_percentage")
        if isinstance(used, bool) or not isinstance(used, int | float):
            continue
        resets = reset_time(window.get("resets_at"))
        if resets is not None and resets <= now:
            continue
        highest = used if highest is None else max(highest, used)
    return highest


def read_cache(path: str | None) -> dict[str, Any] | None:
    if not path:
        return None
    try:
        data = json.loads(Path(path).read_text())
    except OSError, ValueError:
        return None
    return data if isinstance(data, dict) else None


def confirmed(agent: str, used: float) -> bool:
    """Ask at the terminal; False with no terminal on standard input or at end of input."""
    if not sys.stdin.isatty():
        print(
            f"Plan usage is at {used}%, above {THRESHOLD}%, and there is no terminal to ask: "
            f"{agent} was not started.",
            file=sys.stderr,
        )
        return False
    print(f"Plan usage is at {used}%, above {THRESHOLD}%.", flush=True)
    try:
        answer = input(f"Start {agent}? [y/N] ")
    except EOFError:
        return False
    return answer.strip().lower() in ("y", "yes")


def main(argv: list[str]) -> int:
    if len(argv) < 3 or argv[1] != "--":
        print(USAGE, file=sys.stderr)
        return 2
    agent, command = argv[0], argv[2:]
    cache = read_cache(os.environ.get(CACHE_VARIABLE))
    used = highest_usage(cache, time.time()) if cache is not None else None
    if used is not None and used > THRESHOLD and not confirmed(agent, used):
        print(f"{agent} was not started.", file=sys.stderr)
        return 1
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
