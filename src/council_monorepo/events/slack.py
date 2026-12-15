"""The Slack Event source: a Socket Mode adapter and `await_first_event` (INFRA D2, D4, D7).

`await_first_event` connects over Socket Mode with the tokens in `SLACK_BOT_TOKEN` and
`SLACK_APP_TOKEN`, routes Slack messages as Events, and returns the first Event that matches a
Subscription, or `None` on timeout. Nothing is persisted: Events exist only while it runs.
"""

from __future__ import annotations

import os
import ssl
import threading
from collections.abc import Callable, Iterable
from datetime import UTC, datetime
from typing import Any

import certifi

from council_monorepo.events import Event, Router, Subscription

SOURCE = "slack"
MESSAGE = "message"
KEPT_SUBTYPES = {None, "thread_broadcast"}  # every other subtype is dropped (R10)


class MissingTokenError(RuntimeError):
    """A Slack token environment variable is missing or empty."""


def ssl_context() -> ssl.SSLContext:
    """A TLS context that verifies Slack against certifi's CA bundle, not the system's (R12)."""
    return ssl.create_default_context(cafile=certifi.where())


def token(name: str) -> str:
    value = os.environ.get(name, "")
    if not value:
        raise MissingTokenError(f"environment variable {name} is missing or empty")
    return value


def acknowledge(client: Any, envelope_id: str) -> None:
    from slack_sdk.socket_mode.response import SocketModeResponse

    client.send_socket_mode_response(SocketModeResponse(envelope_id=envelope_id))


class SlackAdapter:
    """A Socket Mode request listener that converts Slack messages into routed Events."""

    def __init__(self, router: Router, bot_user_id: str) -> None:
        self.router = router
        self.bot_user_id = bot_user_id
        self._seen_event_ids: set[str] = set()
        self._lock = threading.Lock()

    def handle(self, client: Any, request: Any) -> None:
        acknowledge(client, request.envelope_id)  # every envelope, dropped or not (R7)
        if request.type != "events_api":
            return
        payload = request.payload or {}
        event_id = payload.get("event_id")
        with self._lock:
            if event_id is not None:
                if event_id in self._seen_event_ids:
                    return  # a duplicate delivery (R11)
                self._seen_event_ids.add(event_id)
        event = self.convert(payload.get("event") or {})
        if event is not None:
            self.router.route(event)

    def convert(self, slack_event: dict[str, Any]) -> Event | None:
        """The Event for a plain message or thread broadcast; None for anything dropped."""
        if slack_event.get("type") != MESSAGE:
            return None
        if slack_event.get("subtype") not in KEPT_SUBTYPES:
            return None
        user = slack_event.get("user")
        if not user or user == self.bot_user_id:
            return None  # the Council app's own messages (R9)
        return Event(
            source=SOURCE,
            type=MESSAGE,
            actor=user,
            payload={
                "text": slack_event.get("text", ""),
                "channel": slack_event.get("channel"),
                "ts": slack_event.get("ts"),
                "thread_ts": slack_event.get("thread_ts"),
            },
            received_at=datetime.now(UTC),
            raw=slack_event,
        )


def default_client_factory(app_token: str, bot_token: str) -> Any:
    from slack_sdk import WebClient
    from slack_sdk.socket_mode import SocketModeClient

    # The Socket Mode websocket uses the Web API client's SSL context.
    web_client = WebClient(token=bot_token, ssl=ssl_context())
    return SocketModeClient(app_token=app_token, web_client=web_client)


def await_first_event(
    subscription: Subscription,
    timeout: float,
    *,
    client_factory: Callable[[str, str], Any] = default_client_factory,
    backlog: Callable[[], Iterable[dict[str, Any]]] | None = None,
) -> Event | None:
    """Connect, route Events, and return the first one `subscription` matches (R13-R14).

    `backlog`, if given, returns Slack messages that may have arrived before the connection
    (e.g. from `conversations.replies`). It is read after connecting, so no message falls
    between the two; its matches and any live ones received meanwhile compete by `ts`, and the
    earliest wins. Without it, a message sent before the connection is seen only when Slack
    redelivers it, which can come after a later live message (UAT of 0.1.0-rc.1, S1.3).

    Returns `None` if none arrives within `timeout` seconds. The connection is closed either way.
    """
    bot_token = token("SLACK_BOT_TOKEN")
    app_token = token("SLACK_APP_TOKEN")

    client = client_factory(app_token, bot_token)
    found: list[Event] = []
    held: list[Event] = []  # matches received before the backlog has been read
    holding = backlog is not None
    done = threading.Event()
    first = threading.Lock()  # Socket Mode MAY call listeners from several threads

    def deliver(event: Event) -> None:
        with first:
            if done.is_set():
                return
            if holding:
                held.append(event)
                return
            found.append(event)
            done.set()

    try:
        bot_user_id = client.web_client.auth_test()["user_id"]
        router = Router()
        router.subscribe(subscription, deliver)
        adapter = SlackAdapter(router, bot_user_id)
        client.socket_mode_request_listeners.append(adapter.handle)
        client.connect()
        if backlog is not None:
            for message in backlog():
                event = adapter.convert(message)
                if event is not None:
                    router.route(event)
            with first:
                holding = False
                if held:
                    found.append(
                        min(held, key=lambda e: float(e.payload.get("ts") or 0))
                    )
                    done.set()
        done.wait(timeout)
    finally:
        client.close()
    return found[0] if found else None
