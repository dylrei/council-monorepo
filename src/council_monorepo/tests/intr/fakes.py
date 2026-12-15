"""Fakes and a temporary Council directory for the INTR tests: no network, no Slack tokens.

The Socket Mode fakes come from the INFRA tests; this adds a fake Slack Web API client.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

THREAD = "1765000000.000100"  # the request message
AGENT = "Rosalind 0.1.0 (@dylrei) / Claude Opus 5.5"
BOT_USER = "U_BOT"
OPERATOR = "U_OPERATOR"  # @dylrei, an approver
OTHER = "U_OTHER"  # @other, an Operator who is not an approver
CHANNEL = "C_COUNCIL"
PERMALINK = "https://example.slack.com/archives/C_COUNCIL/p1765000000000100"

CONFIG = """\
channel:
  name: council
  id: C_COUNCIL
operators:
  "@dylrei": U_OPERATOR
  "@other": U_OTHER
approvers:
  - "@dylrei"
"""

WORKING_COPY = "council/artifacts/010_releases/release-0_1_0.md"
WORKING_COPY_TEXT = """\
---
name: release-0_1_0
tag: 0.1.0
status: TESTING
description: >-
  The working copy for Release 0.1.0
---

# Release 0.1.0

## Validation
Validated.

## Release Approval

## Open Questions

## Proposals

## Discussion

## Future
"""


def iso(ts: str) -> str:
    """A Slack `ts` as the record writes it (UTC, `YYYY-MM-DDTHH:MM:SSZ`)."""
    return datetime.fromtimestamp(float(ts), UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def thread_message(user: str, text: str, ts: str, **extra: Any) -> dict[str, Any]:
    return {
        "type": "message",
        "user": user,
        "text": text,
        "ts": ts,
        "thread_ts": THREAD,
        **extra,
    }


def council_dir(root: Path, config: str = CONFIG) -> Path:
    """A repository root with `council/slack.yaml` and a Release 0.1.0 working copy."""
    (root / "council").mkdir(parents=True, exist_ok=True)
    (root / "council/slack.yaml").write_text(config)
    working_copy = root / WORKING_COPY
    working_copy.parent.mkdir(parents=True, exist_ok=True)
    working_copy.write_text(WORKING_COPY_TEXT)
    return root


class FakeWebClient:
    """The Slack Web API calls the commands use, recorded; replies come from `thread`."""

    def __init__(self, thread: list[dict[str, Any]] | None = None) -> None:
        self.thread = (
            thread
            if thread is not None
            else [
                thread_message(
                    BOT_USER, f"{AGENT}: Release 0.1.0 is ready", THREAD, bot_id="B1"
                )
            ]
        )
        self.posted: list[dict[str, Any]] = []
        self.calls: list[str] = []
        self._next_ts = 1765000900

    def auth_test(self, **_: Any) -> dict[str, Any]:
        self.calls.append("auth_test")
        return {"ok": True, "user_id": BOT_USER}

    def chat_postMessage(
        self, *, channel: str, text: str, thread_ts: str | None = None, **_: Any
    ):
        self.calls.append("chat_postMessage")
        self._next_ts += 1
        ts = f"{self._next_ts}.000100"
        self.posted.append(
            {"channel": channel, "text": text, "thread_ts": thread_ts, "ts": ts}
        )
        return {"ok": True, "channel": channel, "ts": ts}

    def conversations_replies(
        self, *, channel: str, ts: str, **_: Any
    ) -> dict[str, Any]:
        self.calls.append("conversations_replies")
        assert channel == CHANNEL and ts == THREAD
        return {"ok": True, "messages": list(self.thread), "has_more": False}

    def chat_getPermalink(
        self, *, channel: str, message_ts: str, **_: Any
    ) -> dict[str, Any]:
        self.calls.append("chat_getPermalink")
        return {"ok": True, "channel": channel, "permalink": PERMALINK}


class WebClientFactory:
    """A `web_client_factory` that records the token it was given."""

    def __init__(self, client: FakeWebClient | None = None) -> None:
        self.client = client or FakeWebClient()
        self.tokens: list[str] = []

    def __call__(self, bot_token: str) -> FakeWebClient:
        self.tokens.append(bot_token)
        return self.client


def run(
    argv: list[str], capsys, *, web=None, socket=None
) -> tuple[int, dict | None, str]:
    """Run a command through `main`; return its exit status, its JSON output, and stderr."""
    from council_monorepo.interaction import main

    kwargs: dict[str, Any] = {"web_client_factory": web or WebClientFactory()}
    if socket is not None:
        kwargs["client_factory"] = socket
    status = main(argv, **kwargs)
    captured = capsys.readouterr()
    output = json.loads(captured.out) if captured.out.strip() else None
    return status, output, captured.err
