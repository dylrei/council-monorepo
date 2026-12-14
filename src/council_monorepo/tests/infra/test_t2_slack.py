"""INFRA T2: Slack adapter and await-first-Event (R6-R15).

All tests use the fakes in `fakes.py`: no network, no Slack tokens. Behaviour a fake cannot show
is covered by live checks LC1 and LC2 in `050_requirements/0_1_0-INFRA.md`.
"""

from __future__ import annotations

import ssl
import time

import pytest

from council_monorepo.tests.infra.fakes import (
    FakeSocketModeClient,
    RecordingFactory,
    message,
    request,
)

NOT_IMPLEMENTED = pytest.mark.xfail(
    strict=True, reason="INFRA T2 not implemented yet (Requirements step)"
)

THREAD = "1700000001.000100"


@pytest.fixture
def tokens(monkeypatch):
    monkeypatch.setenv("SLACK_BOT_TOKEN", "xoxb-test")
    monkeypatch.setenv("SLACK_APP_TOKEN", "xapp-test")


def adapter_with_sink(bot_user_id: str = "U_BOT"):
    from council_monorepo.events import Router, Subscription
    from council_monorepo.events.slack import SlackAdapter

    router = Router()
    received = []
    router.subscribe(Subscription("slack", "message"), received.append)
    return SlackAdapter(router, bot_user_id), received


def in_thread():
    from council_monorepo.events import Subscription

    return Subscription(
        "slack", "message", where=lambda e: e.payload.get("thread_ts") == THREAD
    )


# R6: tokens come from the environment; a missing token fails before connecting.


@NOT_IMPLEMENTED
def test_r6_tokens_are_read_from_the_environment(tokens):
    from council_monorepo.events.slack import await_first_event

    factory = RecordingFactory(FakeSocketModeClient([request(message())]))
    await_first_event(in_thread(), timeout=2, client_factory=factory)

    assert factory.calls == [("xapp-test", "xoxb-test")]


@NOT_IMPLEMENTED
@pytest.mark.parametrize("missing", ["SLACK_BOT_TOKEN", "SLACK_APP_TOKEN"])
@pytest.mark.parametrize("unset", [True, False], ids=["unset", "empty"])
def test_r6_missing_token_fails_before_connecting(tokens, monkeypatch, missing, unset):
    from council_monorepo.events.slack import MissingTokenError, await_first_event

    if unset:
        monkeypatch.delenv(missing)
    else:
        monkeypatch.setenv(missing, "")
    factory = RecordingFactory(FakeSocketModeClient())

    with pytest.raises(MissingTokenError, match=missing):
        await_first_event(in_thread(), timeout=1, client_factory=factory)
    assert factory.calls == []
    assert not factory.client.connected


# R7: every envelope is acknowledged, including dropped ones.


@NOT_IMPLEMENTED
def test_r7_every_envelope_is_acknowledged():
    adapter, _ = adapter_with_sink()
    client = FakeSocketModeClient()
    reqs = [
        request(message(), event_id="Ev1", envelope_id="env-1"),
        request(message(user="U_BOT"), event_id="Ev2", envelope_id="env-2"),
        request(
            message(subtype="message_changed"), event_id="Ev3", envelope_id="env-3"
        ),
        request(message(), event_id="Ev1", envelope_id="env-4"),
    ]
    for req in reqs:
        adapter.handle(client, req)

    assert sorted(client.acked_envelope_ids()) == ["env-1", "env-2", "env-3", "env-4"]


# R8: conversion of a Slack message into an Event.


@NOT_IMPLEMENTED
def test_r8_message_becomes_slack_event():
    adapter, received = adapter_with_sink()
    slack_event = message(user="U_OPERATOR", text="approve", ts="1700000002.000200")
    adapter.handle(FakeSocketModeClient(), request(slack_event))

    assert len(received) == 1
    event = received[0]
    assert event.source == "slack"
    assert event.type == "message"
    assert event.actor == "U_OPERATOR"
    assert event.payload["text"] == "approve"
    assert event.payload["channel"] == "C_COUNCIL"
    assert event.payload["ts"] == "1700000002.000200"
    assert event.payload["thread_ts"] == THREAD
    assert event.received_at.tzinfo is not None
    assert event.raw == slack_event


@NOT_IMPLEMENTED
def test_r8_message_outside_a_thread_has_no_thread_ts():
    adapter, received = adapter_with_sink()
    adapter.handle(FakeSocketModeClient(), request(message(thread_ts=None)))

    assert len(received) == 1
    assert received[0].payload.get("thread_ts") is None


# R9: the app's own messages are dropped.


@NOT_IMPLEMENTED
def test_r9_own_messages_are_dropped():
    adapter, received = adapter_with_sink(bot_user_id="U_BOT")
    adapter.handle(
        FakeSocketModeClient(), request(message(user="U_BOT", bot_id="B_COUNCIL"))
    )

    assert received == []


@NOT_IMPLEMENTED
def test_r9_await_uses_auth_test_for_own_user_id(tokens):
    from council_monorepo.events.slack import await_first_event

    client = FakeSocketModeClient(
        [
            request(message(user="U_SELF", text="request"), event_id="Ev1"),
            request(message(user="U_OPERATOR", text="reply"), event_id="Ev2"),
        ],
        bot_user_id="U_SELF",
    )
    event = await_first_event(
        in_thread(), timeout=2, client_factory=RecordingFactory(client)
    )

    assert event is not None
    assert event.payload["text"] == "reply"


# R10: every subtype is dropped except thread_broadcast.


@NOT_IMPLEMENTED
@pytest.mark.parametrize(
    "subtype", ["message_changed", "message_deleted", "channel_join", "bot_message"]
)
def test_r10_subtypes_are_dropped(subtype):
    adapter, received = adapter_with_sink()
    adapter.handle(FakeSocketModeClient(), request(message(subtype=subtype)))

    assert received == []


@NOT_IMPLEMENTED
def test_r10_thread_broadcast_is_converted():
    adapter, received = adapter_with_sink()
    adapter.handle(
        FakeSocketModeClient(),
        request(message(subtype="thread_broadcast", text="also here")),
    )

    assert len(received) == 1
    assert received[0].payload["text"] == "also here"
    assert received[0].actor == "U_OPERATOR"


# R11: duplicate deliveries are dropped by Slack event ID.


@NOT_IMPLEMENTED
def test_r11_duplicate_event_id_is_dropped():
    adapter, received = adapter_with_sink()
    client = FakeSocketModeClient()
    adapter.handle(client, request(message(), event_id="Ev1", envelope_id="env-1"))
    adapter.handle(client, request(message(), event_id="Ev1", envelope_id="env-2"))
    adapter.handle(
        client, request(message(text="new"), event_id="Ev2", envelope_id="env-3")
    )

    assert [e.payload["text"] for e in received] == ["hello", "new"]


# R12: TLS uses a CA bundle the adapter supplies.


@NOT_IMPLEMENTED
def test_r12_ssl_context_has_its_own_ca_bundle(monkeypatch, tmp_path):
    from council_monorepo.events.slack import ssl_context

    # Hide the system's CA locations, as on a Python build with no CA certificates.
    monkeypatch.setenv("SSL_CERT_FILE", str(tmp_path / "missing.pem"))
    monkeypatch.setenv("SSL_CERT_DIR", str(tmp_path / "missing-dir"))

    context = ssl_context()

    assert isinstance(context, ssl.SSLContext)
    assert context.verify_mode == ssl.CERT_REQUIRED
    assert context.check_hostname
    assert len(context.get_ca_certs()) > 0


# R13: one call returns the first matching Event, or None on timeout, and closes the connection.


@NOT_IMPLEMENTED
def test_r13_returns_first_matching_event_and_closes(tokens):
    from council_monorepo.events.slack import await_first_event

    client = FakeSocketModeClient(
        [
            request(message(thread_ts=None, text="off-thread"), event_id="Ev1"),
            request(
                message(thread_ts="1699999999.000000", text="other"), event_id="Ev2"
            ),
            request(message(text="first"), event_id="Ev3"),
            request(message(text="second"), event_id="Ev4"),
        ]
    )
    event = await_first_event(
        in_thread(), timeout=2, client_factory=RecordingFactory(client)
    )

    assert event is not None
    assert event.payload["text"] == "first"
    assert client.connected
    assert client.closed


@NOT_IMPLEMENTED
def test_r13_timeout_returns_none_and_closes(tokens):
    from council_monorepo.events.slack import await_first_event

    client = FakeSocketModeClient([request(message(thread_ts=None))])
    started = time.monotonic()
    event = await_first_event(
        in_thread(), timeout=0.3, client_factory=RecordingFactory(client)
    )

    assert event is None
    assert time.monotonic() - started >= 0.3
    assert client.closed


# R14: Events sent before the call started are routed; no ordering is assumed.


@NOT_IMPLEMENTED
def test_r14_redelivered_events_are_routed_in_delivery_order(tokens):
    from council_monorepo.events.slack import await_first_event

    # Delivered newest first, and both sent long before the call started.
    client = FakeSocketModeClient(
        [
            request(message(ts="1600000003.000000", text="newer"), event_id="Ev1"),
            request(message(ts="1600000002.000000", text="older"), event_id="Ev2"),
        ]
    )
    event = await_first_event(
        in_thread(), timeout=2, client_factory=RecordingFactory(client)
    )

    assert event is not None
    assert event.payload["text"] == "newer"


# R15: Events are not persisted.


@NOT_IMPLEMENTED
def test_r15_nothing_is_written_to_disk(tokens, monkeypatch, tmp_path):
    from council_monorepo.events.slack import await_first_event

    monkeypatch.chdir(tmp_path)
    client = FakeSocketModeClient([request(message())])
    event = await_first_event(
        in_thread(), timeout=2, client_factory=RecordingFactory(client)
    )

    assert event is not None
    assert list(tmp_path.iterdir()) == []
