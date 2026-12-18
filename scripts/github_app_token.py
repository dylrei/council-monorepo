"""Mint a GitHub App installation token for Council Agents.

Usage:
    github_app_token.py            print a token (e.g. GH_TOKEN=$(...) gh pr create ...)
    github_app_token.py get        git credential helper protocol (store/erase are ignored)

Reads COUNCIL_GITHUB_APP_ID, COUNCIL_GITHUB_APP_INSTALLATION_ID, and
COUNCIL_GITHUB_APP_KEY (path to the App's private key). Caches the token until five minutes
before it expires, at COUNCIL_GITHUB_APP_TOKEN_CACHE when it is set (e.g. in a devcontainer, where
the key is mounted read-only), and otherwise next to the key.
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

import jwt

API = "https://api.github.com"
MARGIN_SECONDS = 300


def _settings() -> tuple[str, str, Path]:
    try:
        return (
            os.environ["COUNCIL_GITHUB_APP_ID"],
            os.environ["COUNCIL_GITHUB_APP_INSTALLATION_ID"],
            Path(os.environ["COUNCIL_GITHUB_APP_KEY"]),
        )
    except KeyError as exc:
        raise SystemExit(f"missing environment variable {exc}") from exc


def _cached(cache: Path) -> str | None:
    if not cache.exists():
        return None
    data = json.loads(cache.read_text())
    expires = datetime.fromisoformat(data["expires_at"]).timestamp()
    return data["token"] if expires - time.time() > MARGIN_SECONDS else None


def token() -> str:
    """Return a cached installation token, minting a new one when needed."""
    app_id, installation_id, key_path = _settings()
    cache = Path(
        os.environ.get("COUNCIL_GITHUB_APP_TOKEN_CACHE")
        or key_path.parent / "token.json"
    )
    if found := _cached(cache):
        return found
    now = int(time.time())
    assertion = jwt.encode(
        {"iat": now - 60, "exp": now + 540, "iss": app_id},
        key_path.read_text(),
        algorithm="RS256",
    )
    request = urllib.request.Request(
        f"{API}/app/installations/{installation_id}/access_tokens",
        method="POST",
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {assertion}",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    with urllib.request.urlopen(request) as response:
        data = json.load(response)
    cache.write_text(
        json.dumps({"token": data["token"], "expires_at": data["expires_at"]})
    )
    cache.chmod(0o600)
    return data["token"]


def main(argv: list[str]) -> int:
    """Print a token, or answer a git credential request."""
    if not argv:
        print(token())
        return 0
    if argv[0] != "get":
        return 0  # git also calls "store" and "erase"; nothing to do.
    request = dict(
        line.split("=", 1) for line in sys.stdin.read().splitlines() if "=" in line
    )
    if request.get("host") == "github.com":
        print(f"username=x-access-token\npassword={token()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
