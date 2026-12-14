"""INTR T1: Slack config and `post` (R1-R6)."""

from __future__ import annotations

from pathlib import Path

import pytest

from council_monorepo.tests.intr.fakes import (
    AGENT,
    CHANNEL,
    CONFIG,
    OPERATOR,
    OTHER,
    THREAD,
    WebClientFactory,
    council_dir,
    run,
)

NOT_IMPLEMENTED = pytest.mark.xfail(
    strict=True, reason="INTR T1 not implemented yet (Requirements step)"
)

PACKAGE = Path(__file__).resolve().parents[2]


@pytest.fixture
def root(tmp_path, monkeypatch):
    monkeypatch.setenv("SLACK_BOT_TOKEN", "xoxb-test")
    monkeypatch.setenv("SLACK_APP_TOKEN", "xapp-test")
    monkeypatch.chdir(council_dir(tmp_path))
    return tmp_path


@NOT_IMPLEMENTED
def test_r1_config_is_read_and_never_written(root, capsys):
    from council_monorepo.interaction import load_config

    config = load_config(root / "council/slack.yaml")
    assert config.channel_id == CHANNEL
    assert config.user_id("@dylrei") == OPERATOR
    assert config.user_id("@other") == OTHER

    status, _, err = run(["post", "--agent", AGENT, "--text", "hello"], capsys)
    assert status == 0, err
    assert (root / "council/slack.yaml").read_text() == CONFIG


@NOT_IMPLEMENTED
@pytest.mark.parametrize(
    ("config", "named"),
    [
        (CONFIG.replace('approvers:\n  - "@dylrei"\n', ""), "approvers"),
        (CONFIG.replace('  - "@dylrei"', '  - "@ghost"'), "@ghost"),
        (CONFIG.replace("  id: C_COUNCIL\n", ""), "id"),
    ],
    ids=["no-approvers", "approver-not-in-operators", "no-channel-id"],
)
def test_r1_incomplete_config_fails_before_contacting_slack(
    root, capsys, config, named
):
    (root / "council/slack.yaml").write_text(config)
    web = WebClientFactory()

    status, _, err = run(["post", "--agent", AGENT, "--text", "hello"], capsys, web=web)

    assert status == 1
    assert named in err
    assert web.client.calls == []


@NOT_IMPLEMENTED
def test_r2_one_approver_lookup(root):
    from council_monorepo.interaction import load_config

    config = load_config(root / "council/slack.yaml")
    assert config.is_approver(OPERATOR)
    assert not config.is_approver(OTHER)
    assert not config.is_approver("U_STRANGER")

    # No code names an approver: approvers come only from the configuration.
    for path in PACKAGE.rglob("*.py"):
        if "tests" in path.relative_to(PACKAGE).parts:
            continue
        source = path.read_text()
        assert "@dylrei" not in source, path
        assert "U0CKLG30DRR" not in source, path


@NOT_IMPLEMENTED
def test_r3_bot_token_comes_from_the_environment(root, capsys):
    web = WebClientFactory()

    status, _, err = run(["post", "--agent", AGENT, "--text", "hello"], capsys, web=web)

    assert status == 0, err
    assert web.tokens == ["xoxb-test"]


@NOT_IMPLEMENTED
def test_r3_missing_bot_token_fails_before_contacting_slack(root, capsys, monkeypatch):
    monkeypatch.delenv("SLACK_BOT_TOKEN")
    web = WebClientFactory()

    status, _, err = run(["post", "--agent", AGENT, "--text", "hello"], capsys, web=web)

    assert status == 1
    assert "SLACK_BOT_TOKEN" in err
    assert web.tokens == []


@NOT_IMPLEMENTED
def test_r4_post_starts_a_request(root, capsys):
    web = WebClientFactory()

    status, output, err = run(
        ["post", "--agent", AGENT, "--text", "Release 0.1.0 is ready"], capsys, web=web
    )

    assert status == 0, err
    assert len(web.client.posted) == 1
    posted = web.client.posted[0]
    assert posted["channel"] == CHANNEL
    assert posted["thread_ts"] is None
    assert output["ts"] == posted["ts"]


@NOT_IMPLEMENTED
def test_r5_post_replies_in_the_thread(root, capsys):
    web = WebClientFactory()

    status, _, err = run(
        ["post", "--agent", AGENT, "--text", "Please confirm", "--thread", THREAD],
        capsys,
        web=web,
    )

    assert status == 0, err
    assert len(web.client.posted) == 1
    assert web.client.posted[0]["channel"] == CHANNEL
    assert web.client.posted[0]["thread_ts"] == THREAD


@NOT_IMPLEMENTED
@pytest.mark.parametrize("thread", [None, THREAD], ids=["request", "reply"])
def test_r6_every_message_names_the_agent(root, capsys, thread):
    web = WebClientFactory()
    argv = ["post", "--agent", AGENT, "--text", "hello"]
    if thread:
        argv += ["--thread", thread]

    status, _, err = run(argv, capsys, web=web)

    assert status == 0, err
    assert AGENT in web.client.posted[0]["text"]
    assert "hello" in web.client.posted[0]["text"]
