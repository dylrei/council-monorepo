"""Dispatch: `council-dispatch [--once]` (AUTO 0.4.0 T11, T12).

While its switch is on, Dispatch starts the agent of the Task that has waited longest, one session
at a time, in the Task's clone and through the launcher. It ends a session that runs too long, or
when the Operator says so, and holds its Task. With `--once` it makes one pass, waits for the
session it starts, if any, and exits.
"""

from __future__ import annotations

import fcntl
import os
import signal
import subprocess
import sys
import time
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

from council_monorepo import launch_agent
from council_monorepo.council_task import AGENT_VARIABLE, DISPATCH_VARIABLE, limits
from council_monorepo.council_task_store import Claim, Refused, Store, repository
from council_monorepo.task_session import (
    CloneError,
    claude_command,
    clear_clone,
    prepare_clone,
)

INTERVAL = 10  # seconds between passes
KILL_AFTER = 30  # seconds a session has to stop before it is killed
POLL = 0.2
LOG_DAYS = 14
# Marks every process a session starts, so that all of them can be ended, including those that
# leave its process group, as the commands Claude Code runs do.
SESSION_VARIABLE = "COUNCIL_DISPATCH_SESSION"


class Stopped(Exception):
    """Dispatch itself was told to stop."""


def say(text: str) -> None:
    print(f"dispatch: {text}", flush=True)


def dispatch_prompt(name: str) -> str:
    return (
        f"Dispatch started this session on the Task {name}, with no Operator at a terminal. Run "
        f"`council-task show {name}`, then do the Task's work, following the `agent-tasking` "
        "skill (council/repos/council/agent-skills/agent-tasking/SKILL.md). If you need the "
        "Operator, do what you can without them, record your questions on the Task, and leave it "
        "waiting for them."
    )


def take_lock(store: Store) -> int:
    """The lock that lets only one Dispatch use a Task database (R48), or refuse."""
    lock = os.open(store.folder / "dispatch.lock", os.O_RDWR | os.O_CREAT, 0o644)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError as error:
        os.close(lock)
        raise Refused("another Dispatch already uses this Task database") from error
    return lock


def session_processes(marker: str, group: int | None) -> list[int]:
    """The running processes a session started: those marked as its own, and its group's."""
    found = set()
    if group is not None:
        listed = subprocess.run(
            ["ps", "-A", "-o", "pid=,pgid=,stat="],
            capture_output=True,
            text=True,
            check=False,
        ).stdout
        for line in listed.splitlines():
            pid, pgid, state = line.split()[:3]
            if int(pgid) == group and not state.startswith("Z"):
                found.add(int(pid))
    wanted = f"{SESSION_VARIABLE}={marker}".encode()
    for folder in Path("/proc").glob("[0-9]*"):
        try:
            if wanted in (folder / "environ").read_bytes().split(b"\0"):
                found.add(int(folder.name))
        except OSError:  # it ended, or it is another user's
            continue
    found.discard(os.getpid())
    return sorted(found)


def end_processes(
    marker: str, group: int | None, reap: Callable[[], object] = lambda: None
) -> None:
    """End every process of a session, killing what has not stopped after `KILL_AFTER` (R57)."""

    def send(number: signal.Signals) -> None:
        for pid in session_processes(marker, group):
            try:
                os.kill(pid, number)
            except ProcessLookupError, PermissionError:
                continue

    send(signal.SIGTERM)
    deadline = time.monotonic() + KILL_AFTER
    while session_processes(marker, group):
        reap()
        if time.monotonic() >= deadline:
            send(signal.SIGKILL)
        time.sleep(0.05)


def marker_of(store: Store, number: int) -> str:
    """A session's marker: its number, in this database."""
    return f"{store.folder.resolve()}#{number}"


def new_log(store: Store, name: str) -> Path:
    store.logs.mkdir(exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%f")
    return store.logs / f"{name}-{stamp}.log"


def delete_old_logs(store: Store) -> None:
    """Delete session logs older than 14 days (R58)."""
    oldest = time.time() - LOG_DAYS * 24 * 60 * 60
    for log in store.logs.glob("*.log"):
        if log.stat().st_mtime < oldest:
            log.unlink(missing_ok=True)


def watch(
    store: Store, process: subprocess.Popen, number: int, hours: float
) -> str | None:
    """Wait for the session, ending it when it has to end. Returns why its Task is held, if it
    failed or was ended."""
    deadline = time.monotonic() + hours * 60 * 60
    ended = None
    try:
        while process.poll() is None:
            if store.asked_to_end(number):
                ended = "the Operator ended its session (dispatch off --now)"
            elif time.monotonic() >= deadline:
                ended = f"its session was ended after {hours:g} hours"
            if ended:
                break
            time.sleep(POLL)
    except Stopped:
        ended = "its session was ended because Dispatch was stopped"
    finally:
        # Also after a session that ended by itself, for what it left running in the clone.
        end_processes(marker_of(store, number), process.pid, process.poll)
        process.wait()
    if ended:
        return ended
    if process.returncode not in (0, launch_agent.NOT_STARTED):
        return f"its session failed (exit {process.returncode})"
    return None


def run_session(store: Store, claim: Claim, hours: float) -> None:
    """Run one session on a claimed Task, in its clone, and end the claim."""
    name, agent, clone = claim.task, claim.agent, store.clones / claim.task
    try:
        prepare_clone(store.root, clone, store.show(name)["branch"])
        command = claude_command(
            *(store.root, agent, dispatch_prompt(name), "-p"),
            *("--verbose", "--output-format", "stream-json"),
        )
    except (CloneError, OSError) as error:
        say(f"{name} is held: {error}")
        store.unclaim(claim, hold=f"Dispatch did not start it: {error}")
        return
    log = new_log(store, name)
    number = store.begin_session(claim, log)
    env = {
        **os.environ,
        AGENT_VARIABLE: agent,
        DISPATCH_VARIABLE: "1",
        SESSION_VARIABLE: marker_of(store, number),
    }
    # The launcher installed with Dispatch, never the clone's (R50): -I ignores the clone.
    launcher = [sys.executable, "-I", "-m", "council_monorepo.launch_agent", agent]
    say(f"starting {agent} on {name}; its log is {log}")
    with log.open("w") as output:
        process = subprocess.Popen(
            [*launcher, "--", *command],
            cwd=clone,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=output,
            stderr=subprocess.STDOUT,
            start_new_session=True,
            pass_fds=[claim.lock],
        )
        failure = watch(store, process, number, hours)
    kept = clear_clone(clone)
    if process.returncode == launch_agent.NOT_STARTED and failure is None:
        reason = log.read_text().strip()
        log.unlink()
        store.forget_session(number)
        store.unclaim(claim)
        store.set_idle(reason)
        say(reason)
        return
    store.started_session(number)
    held = store.finish(claim, failure, kept)
    say(f"the session on {name} ended" + (f"; held: {held}" if held else ""))


def one_pass(store: Store, hours: float, sessions: int) -> None:
    delete_old_logs(store)
    if not store.switched_on():
        return
    # Asked here first, so that no clone is made for a session the launcher would not start.
    blocked = launch_agent.why_not_unattended(
        os.environ.get(launch_agent.CACHE_VARIABLE), time.time()
    )
    found = store.next_task(sessions)
    if found is None or blocked:
        store.set_idle(blocked if found else "no Task waits for an agent")
        return
    try:
        claim = store.claim(*found, dispatched=True)
    except Refused as error:  # something else changed the Task first
        store.set_idle(str(error))
        return
    run_session(store, claim, hours)


def end_unfinished_session(store: Store) -> None:
    """End what is left of a session whose Dispatch stopped without ending it. The claim then has no
    process, so it is cleared and its Task held (R39)."""
    number = store.unfinished_session()
    if number is not None:
        end_processes(marker_of(store, number), None)
        store.forget_unfinished_session()


def dispatch(once: bool) -> int:
    hours, sessions = limits()
    store = Store(repository())
    lock = take_lock(store)

    def stop(*_: object) -> None:
        raise Stopped

    signal.signal(signal.SIGTERM, stop)
    try:
        end_unfinished_session(store)
        one_pass(store, hours, sessions)
        while not once:
            time.sleep(INTERVAL)
            one_pass(store, hours, sessions)
    except Stopped:
        say("stopped")
    finally:
        os.close(lock)
    return 0


def main() -> int:
    arguments = sys.argv[1:]
    if arguments not in ([], ["--once"]):
        print("usage: council-dispatch [--once]", file=sys.stderr)
        return 2
    try:
        return dispatch(once=bool(arguments))
    except Refused as error:
        print(f"Dispatch did not start: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
