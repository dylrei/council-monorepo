"""INFRA T1: Event, Router, Subscription (R1-R5)."""

from __future__ import annotations

import dataclasses
from datetime import UTC, datetime

import pytest

NOT_IMPLEMENTED = pytest.mark.xfail(
    strict=True, reason="INFRA T1 not implemented yet (Requirements step)"
)


def make_event(source: str = "slack", type: str = "message", **payload):
    from council_monorepo.events import Event

    return Event(
        source=source,
        type=type,
        actor="U_OPERATOR",
        payload=payload,
        received_at=datetime.now(UTC),
        raw={"original": True},
    )


@NOT_IMPLEMENTED
def test_r1_event_carries_all_fields():
    from council_monorepo.events import Event

    names = {field.name for field in dataclasses.fields(Event)}
    assert {"source", "type", "actor", "payload", "received_at", "raw"} <= names

    event = make_event(text="hi")
    assert event.source == "slack"
    assert event.type == "message"
    assert event.actor == "U_OPERATOR"
    assert event.payload == {"text": "hi"}
    assert event.received_at.tzinfo is not None
    assert event.raw == {"original": True}
    with pytest.raises(dataclasses.FrozenInstanceError):
        event.source = "other"


@NOT_IMPLEMENTED
def test_r2_event_for_a_non_slack_source():
    from council_monorepo.events import Event

    event = Event(
        source="test-source",
        type="tick",
        actor=None,
        payload={"n": 1},
        received_at=datetime.now(UTC),
        raw=None,
    )
    assert event.source == "test-source"
    assert event.type == "tick"


@NOT_IMPLEMENTED
def test_r3_router_delivers_by_source_and_type():
    from council_monorepo.events import Router, Subscription

    router = Router()
    messages_a, messages_b, reactions = [], [], []
    router.subscribe(Subscription("slack", "message"), messages_a.append)
    router.subscribe(Subscription("slack", "message"), messages_b.append)
    router.subscribe(Subscription("slack", "reaction_added"), reactions.append)

    event = make_event("slack", "message")
    router.route(event)

    assert messages_a == [event]
    assert messages_b == [event]
    assert reactions == []


@NOT_IMPLEMENTED
def test_r3_unmatched_event_is_dropped_without_error():
    from council_monorepo.events import Router, Subscription

    router = Router()
    received = []
    router.subscribe(Subscription("slack", "message"), received.append)

    router.route(make_event("github", "pull_request"))

    assert received == []


@NOT_IMPLEMENTED
def test_r4_narrowed_subscription_gets_only_matching_events():
    from council_monorepo.events import Router, Subscription

    router = Router()
    in_thread = []
    router.subscribe(
        Subscription(
            "slack", "message", where=lambda e: e.payload.get("thread_ts") == "1.0"
        ),
        in_thread.append,
    )

    match = make_event(thread_ts="1.0")
    other_thread = make_event(thread_ts="2.0")
    no_thread = make_event()
    for event in (other_thread, match, no_thread):
        router.route(event)

    assert in_thread == [match]


@NOT_IMPLEMENTED
def test_r5_new_source_and_type_need_only_a_subscription():
    from council_monorepo.events import Router, Subscription

    router = Router()
    ticks = []
    router.subscribe(Subscription("in-memory", "tick"), ticks.append)

    events = [make_event("in-memory", "tick", n=n) for n in range(3)]
    for event in events:
        router.route(event)

    assert ticks == events
