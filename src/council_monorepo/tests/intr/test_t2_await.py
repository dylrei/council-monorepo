"""INTR T2: `await` (R7-R11), built on INFRA's await-first-Event with fake Slack clients."""

from __future__ import annotations

import pytest

from council_monorepo.tests.infra.fakes import (
    FakeSocketModeClient,
    RecordingFactory,
    request,
)
from council_monorepo.tests.infra.fakes import message as slack_message
from council_monorepo.tests.intr.fakes import (
    AGENT,
    BOT_USER,
    OPERATOR,
    OTHER,
    THREAD,
    FakeWebClient,
    WebClientFactory,
    council_dir,
    run,
    thread_message,
)

AGENT_LATEST = "1765000500.000100"  # the agent's latest message in the thread


@pytest.fixture
def root(tmp_path, monkeypatch):
    monkeypatch.setenv("SLACK_BOT_TOKEN", "xoxb-test")
    monkeypatch.setenv("SLACK_APP_TOKEN", "xapp-test")
    monkeypatch.chdir(council_dir(tmp_path))
    return tmp_path


def web_with_agent_latest(*later) -> WebClientFactory:
    """The thread up to the agent's latest message, then `later` messages already posted."""
    return WebClientFactory(
        FakeWebClient(
            [
                thread_message(BOT_USER, f"{AGENT}: request", THREAD, bot_id="B1"),
                thread_message(OPERATOR, "old reply", "1765000300.000100"),
                thread_message(
                    BOT_USER, f"{AGENT}: restated", AGENT_LATEST, bot_id="B1"
                ),
                *later,
            ]
        )
    )


def reply(
    user: str, text: str, ts: str, *, thread_ts: str | None = THREAD, event_id: str
):
    return request(
        slack_message(
            user=user, text=text, ts=ts, thread_ts=thread_ts, channel="C_COUNCIL"
        ),
        event_id=event_id,
    )


def socket(*requests) -> RecordingFactory:
    return RecordingFactory(FakeSocketModeClient(list(requests), bot_user_id=BOT_USER))


def test_r7_returns_the_operators_next_thread_message(root, capsys):
    sock = socket(
        reply(OTHER, "I approve too", "1765000601.000100", event_id="Ev1"),
        reply(
            OPERATOR, "off thread", "1765000602.000100", thread_ts=None, event_id="Ev2"
        ),
        reply(OPERATOR, "Looks good", "1765000603.000100", event_id="Ev3"),
    )

    status, output, err = run(
        ["await", "--thread", THREAD, "--from", "@dylrei", "--timeout", "2"],
        capsys,
        web=web_with_agent_latest(),
        socket=sock,
    )

    assert status == 0, err
    assert output["text"] == "Looks good"
    assert output["user"] == OPERATOR
    assert output["ts"] == "1765000603.000100"


def test_r8_ignores_messages_older_than_the_agents_latest(root, capsys):
    web = web_with_agent_latest()
    sock = socket(
        reply(OPERATOR, "redelivered approval", "1765000300.000100", event_id="Ev1"),
        reply(OPERATOR, "confirm 0.1.0", "1765000700.000100", event_id="Ev2"),
    )

    status, output, err = run(
        ["await", "--thread", THREAD, "--from", "@dylrei", "--timeout", "2"],
        capsys,
        web=web,
        socket=sock,
    )

    assert status == 0, err
    assert output["text"] == "confirm 0.1.0"
    assert "conversations_replies" in web.client.calls


def test_r9_timeout_is_reported_with_status_3(root, capsys):
    sock = socket(reply(OTHER, "not the operator", "1765000601.000100", event_id="Ev1"))

    status, _, _ = run(
        ["await", "--thread", THREAD, "--from", "@dylrei", "--timeout", "0.3"],
        capsys,
        web=web_with_agent_latest(),
        socket=sock,
    )

    assert status == 3


def test_r9_default_wait_is_60_minutes(root, capsys, monkeypatch):
    import council_monorepo.events.slack as infra_slack

    seen = {}

    def spy(subscription, timeout, *, client_factory=None, **_):
        seen["timeout"] = timeout

    monkeypatch.setattr(infra_slack, "await_first_event", spy)

    status, _, _ = run(
        ["await", "--thread", THREAD, "--from", "@dylrei"],
        capsys,
        web=web_with_agent_latest(),
        socket=socket(),
    )

    assert status == 3
    assert seen["timeout"] == 60 * 60


@pytest.mark.parametrize(
    "text", ["confirm 0.1.0", "  confirm 0.1.0\n"], ids=["exact", "spaced"]
)
def test_r10_expect_accepts_the_exact_text(root, capsys, text):
    sock = socket(reply(OPERATOR, text, "1765000601.000100", event_id="Ev1"))

    status, output, err = run(
        ["await", "--thread", THREAD, "--from", "@dylrei", "--expect", "confirm 0.1.0"],
        capsys,
        web=web_with_agent_latest(),
        socket=sock,
    )

    assert status == 0, err
    assert output["text"] == text


@pytest.mark.parametrize(
    "text", ["Confirm 0.1.0", "confirm 0.1.0.", "confirm  0.1.0", "stop"]
)
def test_r10_expect_returns_any_other_reply_with_status_4(root, capsys, text):
    sock = socket(reply(OPERATOR, text, "1765000601.000100", event_id="Ev1"))

    status, output, _ = run(
        ["await", "--thread", THREAD, "--from", "@dylrei", "--expect", "confirm 0.1.0"],
        capsys,
        web=web_with_agent_latest(),
        socket=sock,
    )

    assert status == 4
    assert output["text"] == text


def test_r10_expect_requires_an_approver(root, capsys):
    web = web_with_agent_latest()
    sock = socket(reply(OTHER, "confirm 0.1.0", "1765000601.000100", event_id="Ev1"))

    status, _, err = run(
        ["await", "--thread", THREAD, "--from", "@other", "--expect", "confirm 0.1.0"],
        capsys,
        web=web,
        socket=sock,
    )

    assert status == 1
    assert "@other" in err
    assert web.client.calls == []
    assert sock.calls == []


def test_r10_await_without_expect_may_wait_for_a_non_approver(root, capsys):
    sock = socket(reply(OTHER, "a question", "1765000601.000100", event_id="Ev1"))

    status, output, err = run(
        ["await", "--thread", THREAD, "--from", "@other", "--timeout", "2"],
        capsys,
        web=web_with_agent_latest(),
        socket=sock,
    )

    assert status == 0, err
    assert output["user"] == OTHER


def test_r11_await_is_built_on_an_infra_subscription(root, capsys, monkeypatch):
    import council_monorepo.events.slack as infra_slack
    from council_monorepo.events import Event, Subscription

    seen = {}

    def spy(subscription, timeout, *, client_factory=None, **_):
        seen["subscription"] = subscription
        seen["client_factory"] = client_factory

    monkeypatch.setattr(infra_slack, "await_first_event", spy)
    sock = socket()

    run(
        ["await", "--thread", THREAD, "--from", "@dylrei", "--timeout", "1"],
        capsys,
        web=web_with_agent_latest(),
        socket=sock,
    )

    subscription = seen["subscription"]
    assert isinstance(subscription, Subscription)
    assert (subscription.source, subscription.type) == ("slack", "message")
    assert seen["client_factory"] is sock

    def event(thread_ts):
        payload = {
            "text": "x",
            "channel": "C_COUNCIL",
            "ts": "1765000601.0",
            "thread_ts": thread_ts,
        }
        return Event("slack", "message", OPERATOR, payload, None, None)

    assert subscription.where(event(THREAD))
    assert not subscription.where(event("1699999999.000000"))


# A reply posted after the agent's latest message but before `await` connected is already in
# the thread when `await` starts, and no live Event will ever carry it (UAT 0.1.0-rc.1).


def test_r8_returns_a_reply_posted_before_await_connected(root, capsys):
    web = web_with_agent_latest(
        thread_message(OPERATOR, "ok, let's do it", "1765000600.000100")
    )

    status, output, err = run(
        ["await", "--thread", THREAD, "--from", "@dylrei", "--timeout", "2"],
        capsys,
        web=web,
        socket=socket(),
    )

    assert status == 0, err
    assert output["text"] == "ok, let's do it"
    assert output["ts"] == "1765000600.000100"
    assert output["channel"] == "C_COUNCIL"


def test_r10_expect_returns_an_earlier_wrong_reply_with_status_4(root, capsys):
    web = web_with_agent_latest(
        thread_message(OPERATOR, "confirm 0.0.9", "1765000600.000100")
    )
    sock = socket(reply(OPERATOR, "confirm 0.1.0", "1765000650.000100", event_id="Ev1"))

    status, output, _ = run(
        ["await", "--thread", THREAD, "--from", "@dylrei", "--expect", "confirm 0.1.0"],
        capsys,
        web=web,
        socket=sock,
    )

    assert status == 4
    assert output["text"] == "confirm 0.0.9"
    assert output["ts"] == "1765000600.000100"


@pytest.mark.parametrize(
    ("live_ts", "winner"),
    [("1765000650.000100", "already posted"), ("1765000550.000100", "live")],
    ids=["already-posted-is-earlier", "live-is-earlier"],
)
def test_r8_the_earliest_reply_wins_across_thread_and_live(
    root, capsys, live_ts, winner
):
    web = web_with_agent_latest(
        thread_message(OTHER, "not the operator", "1765000580.000100"),
        thread_message(OPERATOR, "already posted", "1765000600.000100"),
    )
    sock = socket(reply(OPERATOR, "live", live_ts, event_id="Ev1"))

    status, output, err = run(
        ["await", "--thread", THREAD, "--from", "@dylrei", "--timeout", "2"],
        capsys,
        web=web,
        socket=sock,
    )

    assert status == 0, err
    assert output["text"] == winner


def test_r9_an_old_reply_in_the_thread_does_not_end_the_wait(root, capsys):
    # "old reply" precedes the agent's latest message, so it is not an answer.
    status, _, _ = run(
        ["await", "--thread", THREAD, "--from", "@dylrei", "--timeout", "0.3"],
        capsys,
        web=web_with_agent_latest(),
        socket=socket(),
    )

    assert status == 3
