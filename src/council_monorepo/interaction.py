"""Council Interaction over Slack: `python -m council_monorepo.interaction <command>`.

Commands (run from the repository root):
  post   --agent <agent-identifier> --text <text> [--thread <ts>]
  await  --thread <ts> --from <operator-handle> [--expect <text>] [--timeout <seconds>]
  record --release <release-tag> --thread <ts> --outcome approval|refusal|changes|no-reply
         --summary <text> [--reply <ts>] [--confirmation <ts>]

Each command prints one JSON object on standard output and exits 0 on success, 1 on an error,
3 when `await` times out, and 4 when `await --expect` receives a different reply.

The channel, the Operator Handle to Slack user ID map, and the approvers come from
`council/slack.yaml`, which these commands only read. Slack tokens come only from the
`SLACK_BOT_TOKEN` and `SLACK_APP_TOKEN` environment variables.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

CONFIG_PATH = Path("council/slack.yaml")

OK = 0
ERROR = 1
TIMEOUT = 3
MISMATCH = 4

DEFAULT_TIMEOUT = 60 * 60  # seconds (INTR D5)


class InteractionError(Exception):
    """An error reported as exit status 1, before or while talking to Slack."""


# Configuration (INTR R1-R2)


@dataclass(frozen=True)
class Config:
    channel_id: str
    operators: dict[str, str]
    approvers: tuple[str, ...]

    def user_id(self, operator_handle: str) -> str:
        """The Slack user ID of an Operator Handle."""
        try:
            return self.operators[operator_handle]
        except KeyError:
            raise InteractionError(
                f"{CONFIG_PATH}: no Slack user ID for {operator_handle} in operators"
            ) from None

    def is_approver(self, slack_user_id: str) -> bool:
        """The one lookup that decides whether a Slack user ID belongs to an approver."""
        return any(self.operators[handle] == slack_user_id for handle in self.approvers)


def load_config(path: Path | str = CONFIG_PATH) -> Config:
    """Read the Slack configuration; fail, naming what is missing, if it is incomplete."""
    path = Path(path)
    try:
        data = yaml.safe_load(path.read_text())
    except OSError as error:
        raise InteractionError(f"cannot read {path}: {error}") from error
    if not isinstance(data, dict):
        raise InteractionError(f"{path}: expected a mapping")

    channel = data.get("channel")
    channel_id = channel.get("id") if isinstance(channel, dict) else None
    if not channel_id:
        raise InteractionError(f"{path}: missing key channel.id")

    operators = data.get("operators")
    if not isinstance(operators, dict):
        raise InteractionError(f"{path}: missing key operators")
    operators = {str(handle): str(user) for handle, user in operators.items()}

    approvers = data.get("approvers")
    if not approvers or not isinstance(approvers, list):
        raise InteractionError(f"{path}: missing key approvers")
    approvers = tuple(str(handle) for handle in approvers)
    for handle in approvers:
        if handle not in operators:
            raise InteractionError(
                f"{path}: approver {handle} has no entry in operators"
            )

    return Config(str(channel_id), operators, approvers)


# Slack clients


def environment_token(name: str) -> str:
    value = os.environ.get(name, "")
    if not value:
        raise InteractionError(f"environment variable {name} is missing or empty")
    return value


def default_web_client_factory(bot_token: str) -> Any:
    from slack_sdk import WebClient

    from council_monorepo.events.slack import ssl_context

    return WebClient(token=bot_token, ssl=ssl_context())


def thread_messages(web: Any, channel: str, thread: str) -> list[dict[str, Any]]:
    """Every message in a thread, the request message first."""
    messages: list[dict[str, Any]] = []
    cursor = None
    while True:
        kwargs: dict[str, Any] = {"channel": channel, "ts": thread}
        if cursor:
            kwargs["cursor"] = cursor
        response = web.conversations_replies(**kwargs)
        messages.extend(response.get("messages", []))
        cursor = (response.get("response_metadata") or {}).get("next_cursor")
        if not response.get("has_more") or not cursor:
            return messages


def iso_time(ts: str) -> str:
    """A Slack `ts` in UTC, as `YYYY-MM-DDTHH:MM:SSZ`."""
    return datetime.fromtimestamp(float(ts), UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


# Commands


@dataclass
class Context:
    config: Config
    web: Any
    client_factory: Callable[..., Any] | None


def cmd_post(args: argparse.Namespace, ctx: Context) -> tuple[int, dict[str, Any]]:
    """Start a request message, or reply in its thread; name the speaking agent (R4-R6)."""
    if not args.agent.strip():
        raise InteractionError("--agent MUST be the speaking agent's Agent Identifier")
    if args.thread:
        # Slack posts at the top level when thread_ts names no message; never post outside (R5).
        parent = ctx.web.conversations_replies(
            channel=ctx.config.channel_id, ts=args.thread, limit=1
        ).get("messages", [])
        if not parent or parent[0].get("ts") != args.thread:
            raise InteractionError(f"--thread {args.thread} is not a request thread")
    response = ctx.web.chat_postMessage(
        channel=ctx.config.channel_id,
        text=f"{args.agent}: {args.text}",
        thread_ts=args.thread,
    )
    ts = response["ts"]
    return OK, {
        "ok": True,
        "channel": ctx.config.channel_id,
        "ts": ts,
        "thread": args.thread or ts,
    }


def agent_latest_ts(web: Any, channel: str, thread: str) -> float:
    """The `ts` of the Council app's latest message in the thread, looked up in Slack (R8)."""
    bot_user_id = web.auth_test()["user_id"]
    own = [
        float(m["ts"])
        for m in thread_messages(web, channel, thread)
        if m.get("user") == bot_user_id and m.get("ts")
    ]
    return max(own, default=float(thread))


def cmd_await(args: argparse.Namespace, ctx: Context) -> tuple[int, dict[str, Any]]:
    """Wait for the Operator's next message in the request thread (R7-R11)."""
    from council_monorepo.events import Subscription
    from council_monorepo.events import slack as slack_events

    user_id = ctx.config.user_id(args.operator)
    if args.expect is not None and not ctx.config.is_approver(user_id):
        raise InteractionError(
            f"--expect requires an approver; {args.operator} is not one"
        )
    if args.timeout <= 0:
        raise InteractionError("--timeout MUST be a positive number of seconds")

    channel, thread = ctx.config.channel_id, args.thread
    after = agent_latest_ts(ctx.web, channel, thread)

    def in_request_thread(event: Any) -> bool:
        payload = event.payload
        return (
            payload.get("thread_ts") == thread
            and payload.get("channel") == channel
            and event.actor == user_id
            and float(payload.get("ts") or 0) > after
        )

    def earlier_replies() -> list[dict[str, Any]]:
        # Replies posted between the agent's latest message and the connection (R8).
        return [
            {"channel": channel, **m} for m in thread_messages(ctx.web, channel, thread)
        ]

    subscription = Subscription("slack", "message", where=in_request_thread)
    kwargs: dict[str, Any] = {"backlog": earlier_replies}
    if ctx.client_factory:
        kwargs["client_factory"] = ctx.client_factory
    try:
        event = slack_events.await_first_event(subscription, args.timeout, **kwargs)
    except slack_events.MissingTokenError as error:
        raise InteractionError(str(error)) from error

    if event is None:
        return TIMEOUT, {"ok": False, "timeout": True, "waited": args.timeout}
    message = {
        "text": event.payload.get("text", ""),
        "user": event.actor,
        "ts": event.payload.get("ts"),
        "thread_ts": event.payload.get("thread_ts"),
        "channel": event.payload.get("channel"),
    }
    if args.expect is not None and message["text"].strip() != args.expect:
        return MISMATCH, {"ok": False, "expected": args.expect, **message}
    return OK, {"ok": True, **message}


OUTCOMES = {
    "approval": "Approval",
    "refusal": "Refusal",
    "changes": "Request for changes",
    "no-reply": "No reply",
}
SECTION = "## Release Approval"


def quoted(text: str) -> str:
    return "\n".join(f"  > {line}" if line else "  >" for line in text.split("\n"))


def message_lines(label: str, message: dict[str, Any]) -> list[str]:
    return [
        (
            f"- **{label}** from Slack user `{message.get('user')}` at "
            f"{iso_time(message['ts'])} (`ts` {message['ts']}), verbatim:"
        ),
        quoted(message.get("text", "")),
    ]


def cmd_record(args: argparse.Namespace, ctx: Context) -> tuple[int, dict[str, Any]]:
    """Add an entry for the outcome to the working copy's Release Approval section (R12-R14)."""
    outcome = args.outcome
    if outcome == "no-reply":
        if args.reply or args.confirmation:
            raise InteractionError(
                "--outcome no-reply takes no --reply or --confirmation"
            )
    elif not args.reply:
        raise InteractionError(f"--outcome {outcome} requires --reply")
    if outcome == "approval" and not args.confirmation:
        raise InteractionError("--outcome approval requires --confirmation")
    if outcome in ("refusal", "changes") and args.confirmation:
        raise InteractionError(f"--outcome {outcome} takes no --confirmation")

    working_copy = Path(
        f"council/artifacts/010_releases/release-{args.release.replace('.', '_')}.md"
    )
    if not working_copy.is_file():
        raise InteractionError(f"{working_copy} does not exist")
    text = working_copy.read_text()
    start = text.find(f"\n{SECTION}\n")
    if start == -1:
        raise InteractionError(f"{working_copy} has no {SECTION!r} section")

    channel = ctx.config.channel_id
    by_ts = {m.get("ts"): m for m in thread_messages(ctx.web, channel, args.thread)}
    wanted = [("reply", args.reply), ("confirmation", args.confirmation)]
    for name, ts in wanted:
        if ts and ts not in by_ts:
            raise InteractionError(
                f"--{name} {ts} is not a message in thread {args.thread}"
            )
    permalink = ctx.web.chat_getPermalink(channel=channel, message_ts=args.thread)[
        "permalink"
    ]

    label = OUTCOMES[outcome]
    lines = [
        f"### {label} (recorded {datetime.now(UTC).strftime('%Y-%m-%dT%H:%M:%SZ')})",
        f"- **Outcome:** {label}",
        f"- **Summary:** {args.summary}",
        f"- **Request thread:** {permalink}",
    ]
    if args.reply:
        lines += message_lines(label, by_ts[args.reply])
    if args.confirmation:
        lines += message_lines("Confirmation", by_ts[args.confirmation])
    entry = "\n".join(lines)

    body_start = start + len(f"\n{SECTION}\n")
    next_heading = re.compile(r"^## ", re.MULTILINE).search(text, body_start)
    body_end = next_heading.start() if next_heading else len(text)
    body = text[body_start:body_end].strip("\n")
    new_body = "\n" + "\n\n".join([*([body] if body else []), entry]) + "\n"
    if next_heading:
        new_body += "\n"
    working_copy.write_text(text[:body_start] + new_body + text[body_end:])

    return OK, {
        "ok": True,
        "release": args.release,
        "outcome": outcome,
        "file": str(working_copy),
        "thread": permalink,
    }


# Entry point


class ArgumentError(Exception):
    pass


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> Any:
        raise ArgumentError(message)


def parser() -> argparse.ArgumentParser:
    root = Parser(prog="python -m council_monorepo.interaction")
    commands = root.add_subparsers(dest="command", required=True, parser_class=Parser)

    post = commands.add_parser("post", help="post a request, or reply in its thread")
    post.add_argument("--agent", required=True)
    post.add_argument("--text", required=True)
    post.add_argument("--thread")

    wait = commands.add_parser("await", help="wait for an Operator's reply in a thread")
    wait.add_argument("--thread", required=True)
    wait.add_argument("--from", dest="operator", required=True)
    wait.add_argument("--expect")
    wait.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT)

    record = commands.add_parser("record", help="record the outcome of a request")
    record.add_argument("--release", required=True)
    record.add_argument("--thread", required=True)
    record.add_argument("--outcome", required=True, choices=sorted(OUTCOMES))
    record.add_argument("--summary", required=True)
    record.add_argument("--reply")
    record.add_argument("--confirmation")
    return root


COMMANDS = {"post": cmd_post, "await": cmd_await, "record": cmd_record}


def main(
    argv: Sequence[str] | None = None,
    *,
    web_client_factory: Callable[[str], Any] = default_web_client_factory,
    client_factory: Callable[..., Any] | None = None,
) -> int:
    """Run a command and return its exit status."""
    try:
        args = parser().parse_args(sys.argv[1:] if argv is None else list(argv))
        command = COMMANDS[args.command]
        config = load_config(CONFIG_PATH)
        ctx = Context(config, None, client_factory)
        ctx.web = web_client_factory(environment_token("SLACK_BOT_TOKEN"))
        status, output = command(args, ctx)
    except (ArgumentError, InteractionError) as error:
        print(f"error: {error}", file=sys.stderr)
        status, output = ERROR, {"ok": False, "error": str(error)}
    # Slack API, network, or any other failure: still one JSON object and exit 1.
    except Exception as error:  # noqa: BLE001
        message = f"{type(error).__name__}: {error}"
        print(f"error: {message}", file=sys.stderr)
        status, output = ERROR, {"ok": False, "error": message}
    print(json.dumps(output))
    return status


if __name__ == "__main__":
    sys.exit(main())
