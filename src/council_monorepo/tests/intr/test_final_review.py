"""INTR fixes from the final whole-branch review: Slack and network errors, and posting in a thread.

Each command MUST print one JSON object and exit 1 on an error (INTR interface), including errors
raised by Slack or the network; `post --thread` MUST NOT post outside the thread (INTR R5).
"""

from __future__ import annotations

import pytest
from slack_sdk.errors import SlackApiError

from council_monorepo.tests.infra.fakes import FakeSocketModeClient, RecordingFactory
from council_monorepo.tests.intr.fakes import (
    AGENT,
    THREAD,
    FakeWebClient,
    WebClientFactory,
    council_dir,
    run,
)


@pytest.fixture
def root(tmp_path, monkeypatch):
    monkeypatch.setenv("SLACK_BOT_TOKEN", "xoxb-test")
    monkeypatch.setenv("SLACK_APP_TOKEN", "xapp-test")
    monkeypatch.chdir(council_dir(tmp_path))
    return tmp_path


def slack_error(code: str) -> SlackApiError:
    return SlackApiError(
        "The request to the Slack API failed.", {"ok": False, "error": code}
    )


class FailingWebClient(FakeWebClient):
    """A Web API client whose every call fails as Slack would."""

    def __init__(self, error: Exception) -> None:
        super().__init__()
        self.error = error

    def chat_postMessage(self, **kwargs):
        raise self.error

    def conversations_replies(self, **kwargs):
        raise self.error

    def auth_test(self, **kwargs):
        raise self.error


@pytest.mark.parametrize(
    "argv",
    [
        ["post", "--agent", AGENT, "--text", "hello"],
        ["await", "--thread", THREAD, "--from", "@dylrei", "--timeout", "1"],
        [
            "record",
            "--release",
            "0.1.0",
            "--thread",
            THREAD,
            "--outcome",
            "no-reply",
            "--summary",
            "s",
        ],
    ],
    ids=["post", "await", "record"],
)
@pytest.mark.parametrize(
    "error",
    [slack_error("channel_not_found"), OSError("network unreachable")],
    ids=["slack-api-error", "network-error"],
)
def test_slack_and_network_errors_are_reported_as_json(root, capsys, argv, error):
    web = WebClientFactory(FailingWebClient(error))

    status, output, err = run(argv, capsys, web=web)

    assert status == 1
    assert output is not None and output["ok"] is False
    assert str(error).splitlines()[0] in output["error"]
    assert "Traceback" not in err


def test_await_connection_error_is_reported_as_json(root, capsys):
    class FailingSocket(FakeSocketModeClient):
        def connect(self):
            raise OSError("websocket refused")

    status, output, _ = run(
        ["await", "--thread", THREAD, "--from", "@dylrei", "--timeout", "1"],
        capsys,
        socket=RecordingFactory(FailingSocket()),
    )

    assert status == 1
    assert output["ok"] is False
    assert "websocket refused" in output["error"]


def test_post_to_an_unknown_thread_posts_nothing(root, capsys):
    class NoSuchThread(FakeWebClient):
        def conversations_replies(self, *, channel, ts, **_):
            self.calls.append("conversations_replies")
            raise slack_error("thread_not_found")

    web = WebClientFactory(NoSuchThread())

    status, output, _ = run(
        ["post", "--agent", AGENT, "--text", "hi", "--thread", "1111111111.000100"],
        capsys,
        web=web,
    )

    assert status == 1
    assert output["ok"] is False
    assert web.client.posted == []
