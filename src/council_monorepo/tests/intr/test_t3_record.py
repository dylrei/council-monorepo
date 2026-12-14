"""INTR T3: `record` (R12-R14), writing to a temporary Release 0.1.0 working copy."""

from __future__ import annotations

import pytest

from council_monorepo.tests.intr.fakes import (
    AGENT,
    BOT_USER,
    OPERATOR,
    PERMALINK,
    THREAD,
    WORKING_COPY,
    FakeWebClient,
    WebClientFactory,
    council_dir,
    iso,
    run,
    thread_message,
)

NOT_IMPLEMENTED = pytest.mark.xfail(
    strict=True, reason="INTR T3 not implemented yet (Requirements step)"
)

REPLY = "1765000300.000100"
CONFIRMATION = "1765000700.000100"
REPLY_TEXT = "Approved — go ahead with *0.1.0* <https://example.com|notes> & thanks"


@pytest.fixture
def root(tmp_path, monkeypatch):
    monkeypatch.setenv("SLACK_BOT_TOKEN", "xoxb-test")
    monkeypatch.setenv("SLACK_APP_TOKEN", "xapp-test")
    monkeypatch.chdir(council_dir(tmp_path))
    return tmp_path


@pytest.fixture
def web():
    return WebClientFactory(
        FakeWebClient(
            [
                thread_message(
                    BOT_USER, f"{AGENT}: Release 0.1.0 is ready", THREAD, bot_id="B1"
                ),
                thread_message(OPERATOR, REPLY_TEXT, REPLY),
                thread_message(
                    BOT_USER, f"{AGENT}: confirm?", "1765000500.000100", bot_id="B1"
                ),
                thread_message(OPERATOR, "confirm 0.1.0", CONFIRMATION),
            ]
        )
    )


def section(root) -> str:
    text = (root / WORKING_COPY).read_text()
    return text.split("\n## Release Approval\n", 1)[1].split(
        "\n## Open Questions\n", 1
    )[0]


def outside_section(root) -> tuple[str, str]:
    text = (root / WORKING_COPY).read_text()
    before, rest = text.split("\n## Release Approval\n", 1)
    return before, rest.split("\n## Open Questions\n", 1)[1]


def record(capsys, web, outcome, *extra):
    argv = ["record", "--release", "0.1.0", "--thread", THREAD, "--outcome", outcome]
    return run([*argv, "--summary", f"Summary of {outcome}", *extra], capsys, web=web)


@NOT_IMPLEMENTED
def test_r12_approval_record_has_verbatim_messages_ids_times_and_link(
    root, capsys, web
):
    status, _, err = record(
        capsys, web, "approval", "--reply", REPLY, "--confirmation", CONFIRMATION
    )

    assert status == 0, err
    written = section(root)
    assert "Summary of approval" in written
    assert REPLY_TEXT in written
    assert "confirm 0.1.0" in written
    assert written.count(OPERATOR) >= 2
    assert iso(REPLY) in written
    assert iso(CONFIRMATION) in written
    assert PERMALINK in written
    assert "conversations_replies" in web.client.calls


@NOT_IMPLEMENTED
@pytest.mark.parametrize(
    ("outcome", "label", "extra"),
    [
        ("approval", "approval", ["--reply", REPLY, "--confirmation", CONFIRMATION]),
        ("refusal", "refusal", ["--reply", REPLY]),
        ("changes", "request for changes", ["--reply", REPLY]),
        ("no-reply", "no reply", []),
    ],
)
def test_r13_each_outcome_is_recorded(root, capsys, web, outcome, label, extra):
    status, _, err = record(capsys, web, outcome, *extra)

    assert status == 0, err
    written = section(root)
    assert label in written.lower()
    assert f"Summary of {outcome}" in written
    assert PERMALINK in written
    if extra:
        assert REPLY_TEXT in written


@NOT_IMPLEMENTED
def test_r13_approval_without_confirmation_fails_and_writes_nothing(root, capsys, web):
    before = (root / WORKING_COPY).read_text()

    status, _, _ = record(capsys, web, "approval", "--reply", REPLY)

    assert status == 1
    assert (root / WORKING_COPY).read_text() == before


@NOT_IMPLEMENTED
def test_r14_only_the_section_changes_and_entries_are_added(root, capsys, web):
    outside = outside_section(root)

    assert record(capsys, web, "refusal", "--reply", REPLY)[0] == 0
    first = section(root)
    assert (
        record(
            capsys, web, "approval", "--reply", REPLY, "--confirmation", CONFIRMATION
        )[0]
        == 0
    )
    second = section(root)

    assert outside_section(root) == outside
    assert second.startswith(first.rstrip("\n"))
    assert "Summary of refusal" in second
    assert "Summary of approval" in second
