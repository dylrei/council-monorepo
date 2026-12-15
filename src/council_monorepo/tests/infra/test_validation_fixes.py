"""INFRA fix from Validation (UAT of 0.1.0-rc.1, S1.3): Events already sent before the call connects.

Slack redelivers events sent while no listener is connected, but not before a later live message
(INFRA D4, R14), so a caller MAY pass a `backlog` of messages already posted. The call MUST read
it only after connecting, so that no message falls between the two, and the earliest match by
`ts` MUST win over a live match received meanwhile.
"""

from __future__ import annotations

import time

from council_monorepo.tests.infra.fakes import (
    FakeSocketModeClient,
    RecordingFactory,
    message,
    request,
)
from council_monorepo.tests.infra.test_t2_slack import in_thread, tokens  # noqa: F401


def test_backlog_is_read_after_connecting_and_routed(tokens):  # noqa: F811
    from council_monorepo.events.slack import await_first_event

    client = FakeSocketModeClient()
    connected_when_read = []

    def backlog():
        connected_when_read.append(client.connected)
        return [
            message(thread_ts=None, text="off-thread", ts="1700000002.000100"),
            message(text="already posted", ts="1700000003.000100"),
        ]

    event = await_first_event(
        in_thread(), timeout=2, client_factory=RecordingFactory(client), backlog=backlog
    )

    assert connected_when_read == [True]
    assert event is not None
    assert event.payload["text"] == "already posted"
    assert client.closed


def test_earliest_match_wins_over_a_live_one_received_while_reading(tokens):  # noqa: F811
    from council_monorepo.events.slack import await_first_event

    client = FakeSocketModeClient(
        [request(message(text="live", ts="1700000009.000100"), event_id="Ev1")]
    )

    def backlog():
        deadline = time.monotonic() + 2
        while not client.responses and time.monotonic() < deadline:
            time.sleep(0.01)  # the live message is delivered while the thread is read
        time.sleep(0.05)
        return [message(text="already posted", ts="1700000003.000100")]

    event = await_first_event(
        in_thread(), timeout=2, client_factory=RecordingFactory(client), backlog=backlog
    )

    assert client.responses, "the live message was not delivered during the read"
    assert event is not None
    assert event.payload["text"] == "already posted"
