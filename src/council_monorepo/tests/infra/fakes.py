"""Fakes for the INFRA tests: Slack Socket Mode requests and a Socket Mode client.

They imitate the parts of `slack_sdk`'s `SocketModeClient` and `SocketModeRequest` that the
interface in `050_requirements/0_1_0-INFRA.md` relies on, so tests need no network or tokens.
"""

from __future__ import annotations

import threading
from types import SimpleNamespace
from typing import Any


def message(
    *,
    user: str = "U_OPERATOR",
    text: str = "hello",
    channel: str = "C_COUNCIL",
    ts: str = "1700000002.000200",
    thread_ts: str | None = "1700000001.000100",
    subtype: str | None = None,
    bot_id: str | None = None,
) -> dict[str, Any]:
    """A Slack `message` event as it appears inside an Events API payload."""
    event: dict[str, Any] = {
        "type": "message",
        "user": user,
        "text": text,
        "channel": channel,
        "ts": ts,
    }
    if thread_ts is not None:
        event["thread_ts"] = thread_ts
    if subtype is not None:
        event["subtype"] = subtype
    if bot_id is not None:
        event["bot_id"] = bot_id
    return event


def request(
    event: dict[str, Any], *, event_id: str = "Ev001", envelope_id: str = "env-001"
) -> SimpleNamespace:
    """A Socket Mode request carrying an Events API payload."""
    return SimpleNamespace(
        type="events_api",
        envelope_id=envelope_id,
        payload={"type": "event_callback", "event_id": event_id, "event": event},
    )


class FakeSocketModeClient:
    """Records acknowledgements; on `connect()`, delivers queued requests to its listeners."""

    def __init__(
        self, requests: list[SimpleNamespace] | None = None, bot_user_id: str = "U_BOT"
    ) -> None:
        self.requests = list(requests or [])
        self.socket_mode_request_listeners: list[Any] = []
        self.web_client = SimpleNamespace(auth_test=lambda: {"user_id": bot_user_id})
        self.responses: list[Any] = []
        self.connected = False
        self.closed = False

    def send_socket_mode_response(self, response: Any) -> None:
        self.responses.append(response)

    def acked_envelope_ids(self) -> list[str]:
        return [response.envelope_id for response in self.responses]

    def connect(self) -> None:
        self.connected = True

        def deliver() -> None:
            for req in self.requests:
                for listener in list(self.socket_mode_request_listeners):
                    listener(self, req)

        threading.Thread(target=deliver, daemon=True).start()

    def close(self) -> None:
        self.closed = True


class RecordingFactory:
    """A `client_factory` that records the tokens it was given and returns one fake client."""

    def __init__(self, client: FakeSocketModeClient) -> None:
        self.client = client
        self.calls: list[tuple[str, str]] = []

    def __call__(self, app_token: str, bot_token: str) -> FakeSocketModeClient:
        self.calls.append((app_token, bot_token))
        return self.client
