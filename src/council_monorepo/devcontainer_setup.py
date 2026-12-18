"""Render the devcontainers' compose file: `python -m council_monorepo.devcontainer_setup` (AUTO R9).

Run by `make setup` from the repository root. Fills `.devcontainer/compose.template.yaml` from
environment variables and writes `.devcontainer/compose.local.yaml`, which git ignores. Each
required variable that is unset is named, and nothing is written. `COUNCIL_REPO_URL` defaults to
`git remote get-url origin` and MUST be an `https://` URL, and Dispatch's limits have defaults.
`${COUNCIL_INDEX}` and the Task volumes' names are left in the rendered file for `docker compose` to
fill in, so one rendered file serves every index (R10).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from string import Template

TEMPLATE = Path(".devcontainer/compose.template.yaml")
RENDERED = Path(".devcontainer/compose.local.yaml")
REQUIRED = (
    "COUNCIL_GITHUB_APP_ID",
    "COUNCIL_GITHUB_APP_INSTALLATION_ID",
    "COUNCIL_GITHUB_APP_KEY",
    "COUNCIL_SLACK_ENV_FILE",
    "COUNCIL_GIT_USER_NAME",
    "COUNCIL_GIT_USER_EMAIL",
    "COUNCIL_PYCHARM_PUBKEY",
)
# Dispatch's limits (AUTO 0.4.0 R55, R56), with their values when they are unset.
DEFAULTS = {"COUNCIL_DISPATCH_MAX_HOURS": "4", "COUNCIL_DISPATCH_MAX_SESSIONS": "8"}
PATHS = ("COUNCIL_GITHUB_APP_KEY", "COUNCIL_SLACK_ENV_FILE")
PATHS = ("COUNCIL_GITHUB_APP_KEY", "COUNCIL_SLACK_ENV_FILE", "COUNCIL_PYCHARM_PUBKEY")


class SetupError(Exception):
    """A reason the compose file cannot be rendered."""


def origin_url() -> str:
    result = subprocess.run(
        ["git", "remote", "get-url", "origin"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0 or not result.stdout.strip():
        raise SetupError(
            "COUNCIL_REPO_URL is unset and `git remote get-url origin` failed; "
            "set COUNCIL_REPO_URL to the repository's https:// URL"
        )
    return result.stdout.strip()


def settings(env: dict[str, str]) -> dict[str, str]:
    """The values to fill in, or SetupError naming every missing variable or a bad URL."""
    missing = [name for name in REQUIRED if not env.get(name)]
    if missing:
        raise SetupError(
            "missing environment variable(s) for make setup: " + ", ".join(missing)
        )
    values = {name: env[name] for name in REQUIRED}
    for name, default in DEFAULTS.items():
        values[name] = env.get(name) or default
    for name in PATHS:
        values[name] = os.path.abspath(os.path.expanduser(values[name]))
    url = env.get("COUNCIL_REPO_URL") or origin_url()
    if not url.startswith("https://"):
        raise SetupError(
            f"COUNCIL_REPO_URL must be an https:// URL (the App's credential helper "
            f"answers only https), not {url!r}"
        )
    values["COUNCIL_REPO_URL"] = url
    return values


def quoted(value: str) -> str:
    """`value` as a YAML double-quoted string that `docker compose` does not interpolate."""
    return json.dumps(value).replace("$", "$$")


def render(template: str, values: dict[str, str]) -> str:
    return Template(template).safe_substitute(
        {name: quoted(value) for name, value in values.items()}
    )


def write_atomically(path: Path, content: str) -> None:
    temporary = path.with_name(f".{path.name}.tmp")
    temporary.write_text(content)
    os.replace(temporary, path)


def main() -> int:
    try:
        values = settings(dict(os.environ))
        content = render(TEMPLATE.read_text(), values)
    except (SetupError, OSError) as error:
        print(f"make setup: {error}", file=sys.stderr)
        return 1
    write_atomically(RENDERED, content)
    print(f"Wrote {RENDERED}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
