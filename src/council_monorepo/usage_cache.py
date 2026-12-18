"""The usage-cache statusline: `python -m council_monorepo.usage_cache` (AUTO R20).

Run by `scripts/usage-cache` as Claude Code's statusline. Reads the statusline's JSON on standard
input; when it has `rate_limits` and `COUNCIL_USAGE_CACHE` names a path, writes
`{"rate_limits": <as given>, "written_at": <ISO 8601 time>}` there, replacing the file atomically.
Otherwise it leaves the cache unchanged. In every case it prints one line and exits 0, so that a
statusline failure never disturbs the session.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

CACHE_VARIABLE = "COUNCIL_USAGE_CACHE"


def parse(text: str) -> dict[str, Any] | None:
    try:
        data = json.loads(text)
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def write_atomically(path: Path, content: str) -> None:
    """Write `content` to `path` through a temporary file in the same folder, then rename it."""
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    try:
        with os.fdopen(fd, "w") as handle:
            handle.write(content)
        os.replace(temporary, path)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise


def status_line(status: dict[str, Any] | None) -> str:
    """The one line shown: the model's name and each window's used percentage, when given."""
    parts = []
    model = (status or {}).get("model")
    if isinstance(model, dict) and isinstance(model.get("display_name"), str):
        parts.append(model["display_name"])
    rate_limits = (status or {}).get("rate_limits")
    if isinstance(rate_limits, dict):
        for name, window in rate_limits.items():
            if isinstance(window, dict) and "used_percentage" in window:
                parts.append(f"{name} {window['used_percentage']}%")
    return " | ".join(parts).replace("\n", " ") or "council"


def update(status: dict[str, Any] | None, cache: str | None) -> None:
    """Write the cache when the status has `rate_limits` and a cache path is set."""
    if status is None or status.get("rate_limits") is None or not cache:
        return
    content = json.dumps(
        {
            "rate_limits": status["rate_limits"],
            "written_at": datetime.now(UTC).isoformat(),
        }
    )
    write_atomically(Path(cache), content)


def main() -> int:
    status = None
    try:
        status = parse(sys.stdin.read())
        update(status, os.environ.get(CACHE_VARIABLE))
    except Exception as error:  # noqa: BLE001 - the statusline must always print and exit 0
        print(f"usage cache not written: {error}", file=sys.stderr)
    print(status_line(status))
    return 0


if __name__ == "__main__":
    sys.exit(main())
