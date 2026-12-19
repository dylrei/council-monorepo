"""`council-task`: the command for Tasks (AUTO 0.4.0 T4-T6), and for Dispatch's switch (T11, T12).

Run from inside a clone of the repository, in a devcontainer. A refused command changes nothing,
exits non-zero, and says why (R20).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

from council_monorepo.council_task_store import (
    Actor,
    Refused,
    Store,
    operators,
    profiles,
    repository,
    the_operator,
)

AGENT_VARIABLE = "COUNCIL_AGENT"
DISPATCH_VARIABLE = "COUNCIL_DISPATCH"
MAX_HOURS_VARIABLE = "COUNCIL_DISPATCH_MAX_HOURS"
MAX_SESSIONS_VARIABLE = "COUNCIL_DISPATCH_MAX_SESSIONS"


def acting(root: Path, handle: str | None = None) -> Actor:
    """Who a change is recorded as (R18, R25): the session's agent, or an Operator."""
    agent = os.environ.get(AGENT_VARIABLE)
    if agent and handle is None:
        if agent not in profiles(root):
            raise Refused(f"{AGENT_VARIABLE} is {agent!r}, which has no PROFILE.md")
        return Actor(agent)
    if os.environ.get(DISPATCH_VARIABLE):
        raise Refused(
            "Dispatch started this session, so it cannot act as the Operator: record a question "
            "on the Task instead (council-task ask <id> <text> --of operator)"
        )
    if handle is None:
        return the_operator(root)
    if handle not in operators(root):
        raise Refused(f"{handle} is not an Operator in council/slack.yaml")
    return Actor(handle)


def limits() -> tuple[float, int]:
    """Dispatch's limits: the hours a session may run, and a family's sessions (R55, R56)."""
    hours, sessions = (
        os.environ.get(MAX_HOURS_VARIABLE) or "4",
        os.environ.get(MAX_SESSIONS_VARIABLE) or "8",
    )
    try:
        limit = float(hours), int(sessions)
    except ValueError:
        limit = 0.0, 0
    if not (limit[0] > 0 and math.isfinite(limit[0]) and limit[1] > 0):
        raise Refused(
            f"{MAX_HOURS_VARIABLE} ({hours}) must be a number above 0, and "
            f"{MAX_SESSIONS_VARIABLE} ({sessions}) a whole number above 0"
        )
    return limit


def waits(task: dict[str, Any]) -> str:
    """What a Task waits for, in words."""
    value = task["waits_for"]
    if value is None:
        return "nothing"
    if isinstance(value, list):
        return ", ".join(value)
    return value if value == "operator" else f"{value} ({task[value]})"


def describe_dispatch(status: dict[str, Any]) -> str:
    text = f"Dispatch is {'on' if status['on'] else 'off'}"
    if status["running"]:
        return f"{text}, running a session on {status['running']}"
    return f"{text}, starting nothing: {status['idle_reason']}"


def print_list(tasks: list[dict[str, Any]], dispatch: dict[str, Any]) -> None:
    for task in tasks:
        notes = [f"waits for {waits(task)}"]
        if task["claimed"]:
            notes.append("claimed")
        if task["held"]:
            notes.append(f"held: {task['held']}")
        print(
            f"{task['name']}  {task['status']}  {task['title']}  [{'; '.join(notes)}]"
        )
    if not tasks:
        print("No Tasks.")
    print(describe_dispatch(dispatch))


def print_task(task: dict[str, Any]) -> None:
    print(f"{task['name']}: {task['title']}")
    for label, value in (
        ("Status", task["status"]),
        ("Waits for", waits(task)),
        ("Held", task["held"] or "no"),
        ("Claimed", "yes" if task["claimed"] else "no"),
        ("Owner", task["owner"]),
        ("Author", task["author"]),
        ("Reviewers", ", ".join(task["reviewers"]) or "none"),
        ("Branch", task["branch"]),
        ("Family", ", ".join(task["family"])),
        ("Clone", task["clone"] or "none"),
        ("Logs", "\n  ".join(task["logs"]) or "none"),
    ):
        print(f"{label}: {value}")
    print(f"\n{task['body'].strip()}\n")
    for item in task["questions"]:
        print(
            f"{item['id']} ({item['asked_by']}, for the {item['of']}): {item['text']}"
        )
        answer = item["answer"]
        print(f"  {item['answered_by']}: {answer}" if answer else "  (open)")
    print("History:")
    for entry in task["history"]:
        print(f"  {entry['time']} {entry['actor']}: {entry['change']}")


def read_body(path: str | None) -> str:
    if path is None:
        if sys.stdin.isatty():
            print("Type the Task's body, then Ctrl-D:", file=sys.stderr)
        return sys.stdin.read()
    try:
        return Path(path).read_text()
    except (OSError, UnicodeDecodeError) as error:
        raise Refused(f"the body cannot be read from {path}: {error}") from error


def create(store: Store, args: argparse.Namespace, actor: Callable[[], Actor]) -> int:
    who = actor()
    name = store.create(
        who,
        author=args.author,
        branch=args.branch,
        title=args.title,
        body=read_body(args.body_file),
        reviewers=args.reviewers,
        parent=args.parent,
        waits_for=args.waits_for,
        ask_operator=args.ask_operator,
    )
    print(name)
    return 0


def export(store: Store, args: argparse.Namespace) -> int:
    written, still_open = store.export(args.release)
    for path in written:
        print(f"wrote {path}")
    if not still_open:
        return 0
    text = f"still open in Release {args.release}: {', '.join(still_open)}"
    print(text, file=sys.stderr if args.final else sys.stdout)
    return 1 if args.final else 0


def dispatch(store: Store, args: argparse.Namespace, actor: Callable[[], Actor]) -> int:
    if args.action == "status":
        hours, sessions = limits()
        status = {
            **store.dispatch_status(),
            "max_sessions": sessions,
            "max_hours": hours,
        }
        if args.json:
            print(json.dumps(status, indent=2))
        else:
            print(describe_dispatch(status))
            print(f"Limits: {sessions} sessions on a Task family, {hours:g} hours each")
        return 0
    if args.now and args.action != "off":
        raise Refused("--now goes with `dispatch off`")
    ending = store.switch(actor(), args.action == "on", end_now=args.now)
    print(f"Dispatch is {args.action}")
    if ending:
        print(f"Its session on {ending} is being ended, and {ending} will be held")
    return 0


def run(args: argparse.Namespace) -> int:
    root = repository()
    store = Store(root)

    def actor() -> Actor:
        return acting(root, args.operator)

    match args.command:
        case "create":
            return create(store, args, actor)
        case "list":
            tasks = store.list(
                everything=args.all, held=args.held, waiting_for=args.waiting_for
            )
            if args.json:
                print(json.dumps(tasks, indent=2))
            else:
                print_list(tasks, store.dispatch_status())
        case "show":
            task = store.show(args.id)
            if args.json:
                print(json.dumps(task, indent=2))
            else:
                print_task(task)
        case "ask" | "propose":
            proposal = args.command == "propose"
            print(store.ask(actor(), args.id, args.text, of=args.of, proposal=proposal))
        case "answer":
            store.answer(actor(), args.id, args.item, args.text)
        case "status":
            store.set_status(actor(), args.id, args.status)
        case "wait":
            store.wait(actor(), args.id, args.targets)
        case "hold":
            store.hold(actor(), args.id, args.reason)
        case "release":
            names = store.release(actor(), args.id, family=args.family)
            print(f"released {', '.join(names)}")
        case "export":
            return export(store, args)
        case "dispatch":
            return dispatch(store, args, actor)
    return 0


def parser() -> argparse.ArgumentParser:
    top = argparse.ArgumentParser(
        prog="council-task", description="Work with Tasks.", allow_abbrev=False
    )
    commands = top.add_subparsers(dest="command", required=True)

    def command(
        name: str, text: str, *, changes: bool = True
    ) -> argparse.ArgumentParser:
        # `scripts/council-task` refuses some options on the host, so each has one spelling.
        added = commands.add_parser(
            name, help=text, description=text, allow_abbrev=False
        )
        if changes:
            added.add_argument(
                "--operator",
                metavar="@HANDLE",
                help="record this as the Operator's act",
            )
        else:
            added.set_defaults(operator=None)
        return added

    added = command("create", "create a Task, and print its name")
    added.add_argument("--author", required=True, help="the agent that does the work")
    added.add_argument("--branch", required=True, help="agent/<release-tag>/<step>")
    added.add_argument("--title", required=True)
    added.add_argument("--body-file", help="read the body here, not on standard input")
    added.add_argument("--reviewers", nargs="+", default=[], help="a record only")
    added.add_argument("--from", dest="parent", metavar="TASK", help="it came from")
    added.add_argument("--waits-for", nargs="+", default=[], metavar="TASK")
    added.add_argument("--ask-operator", metavar="TEXT", help="ask this as Q1")

    added = command("list", "list the open Tasks", changes=False)
    added.add_argument("--all", action="store_true", help="completed Tasks too")
    added.add_argument("--held", action="store_true", help="only those held")
    added.add_argument("--waiting-for", choices=["operator"])
    added.add_argument("--json", action="store_true")

    added = command("show", "show one Task", changes=False)
    added.add_argument("id")
    added.add_argument("--json", action="store_true")

    for name, text in (
        ("ask", "ask a question on a Task"),
        ("propose", "make a proposal on a Task"),
    ):
        added = command(name, text)
        added.add_argument("id")
        added.add_argument("text")
        added.add_argument("--of", choices=["owner", "operator"], default="owner")

    added = command("answer", "answer a question or proposal")
    added.add_argument("id")
    added.add_argument("item", metavar="Q-or-P-number")
    added.add_argument("text")

    added = command("status", "move a Task to its next status (its author only)")
    added.add_argument("id")
    added.add_argument("status")

    added = command("wait", "say what a Task waits for")
    added.add_argument("id")
    added.add_argument("targets", nargs="+", metavar="author|owner|operator|TASK")

    added = command("hold", "keep a Task from being started")
    added.add_argument("id")
    added.add_argument("reason")

    added = command("release", "release a held Task (an Operator's act)")
    added.add_argument("id")
    added.add_argument(
        "--family", action="store_true", help="every Task of its family the limit held"
    )

    added = command(
        "export", "write a Release's completed Tasks to the repository", changes=False
    )
    added.add_argument("--release", required=True, metavar="TAG")
    added.add_argument(
        "--final", action="store_true", help="fail while any of its Tasks is open"
    )

    added = command("dispatch", "turn Dispatch on or off, or show what it is doing")
    added.add_argument("action", choices=["on", "off", "status"])
    added.add_argument("--now", action="store_true", help="also end its session")
    added.add_argument("--json", action="store_true")
    return top


def main() -> int:
    args = parser().parse_args()
    try:
        return run(args)
    except Refused as error:
        print(f"council-task: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
