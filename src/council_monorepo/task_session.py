"""A session on a Task: `council-task-session <agent> <task>` (AUTO 0.4.0 T7, T8).

Run by `make <agent> TASK=<id>`, in a devcontainer. It claims the Task, prepares the Task's clone,
runs the agent in it, and then removes the clone if nothing in it would be lost. Dispatch uses the
same claim, clone, and command line for the sessions it starts.
"""

from __future__ import annotations

import os
import shutil
import signal
import subprocess
import sys
from pathlib import Path

from council_monorepo import launch_agent
from council_monorepo.council_task import AGENT_VARIABLE, DISPATCH_VARIABLE
from council_monorepo.council_task_store import (
    Refused,
    Store,
    profiles,
    repository,
    the_operator,
)

URL_VARIABLE = "COUNCIL_REPO_URL"
USAGE = "usage: council-task-session <agent> <task>"


class CloneError(Exception):
    """Why a Task's clone cannot be prepared."""


def git(folder: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=folder, capture_output=True, text=True, check=False
    )
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        raise CloneError(f"git {args[0]} failed: {detail}")
    return result.stdout.strip()


def origin_url(root: Path) -> str:
    return os.environ.get(URL_VARIABLE) or git(root, "remote", "get-url", "origin")


def check_branch(root: Path, branch: str) -> None:
    """Fail unless the Task's branch is on `origin` (R36, R52)."""
    ref = f"refs/heads/{branch}"
    if not git(root, "ls-remote", "--heads", origin_url(root), ref):
        raise CloneError(f"its branch {branch} is not on origin")


def prepare_clone(root: Path, clone: Path, branch: str) -> None:
    """Make the Task's clone, or continue in the one that was kept (R33)."""
    if not clone.is_dir():
        check_branch(root, branch)
        # Made under another name, so that a clone with the Task's name is always whole.
        making = clone.with_name(f".{clone.name}.new")
        shutil.rmtree(making, ignore_errors=True)
        making.mkdir(parents=True)
        try:
            git(making, "init", "-q")
            git(making, "remote", "add", "origin", origin_url(root))
            git(making, "fetch", "-q", "origin")
            git(making, "switch", "-q", "--no-track", "-c", branch, f"origin/{branch}")
            prepare_submodules(making)
            making.rename(clone)
        except BaseException:
            shutil.rmtree(making, ignore_errors=True)
            raise
    else:
        prepare_submodules(clone)


def prepare_submodules(clone: Path) -> None:
    try:
        git(clone, "submodule", "update", "-q", "--init")
    except CloneError as error:
        raise CloneError(f"its submodules cannot be prepared: {error}") from error


def unsaved_work(clone: Path) -> str | None:
    """What would be lost if the clone were removed (R34); None when nothing would."""
    try:
        if git(clone, "status", "--porcelain", "--untracked-files=all"):
            return "uncommitted or untracked files"
        if git(clone, "stash", "list"):
            return "a stash"
        git(clone, "fetch", "-q", "--prune", "origin")
        if git(
            *(clone, "rev-list", "--max-count=1", "HEAD", "--branches"),
            *("--not", "--remotes=origin"),
        ):
            return "commits that are not on origin"
    except CloneError as error:
        return f"work that could not be checked ({error})"
    return None


def clear_clone(clone: Path) -> str | None:
    """Remove the clone if nothing would be lost; otherwise keep it and say why (R34)."""
    if not clone.is_dir():
        return None
    unsaved = unsaved_work(clone)
    if unsaved is None:
        try:
            shutil.rmtree(clone)
            return None
        except OSError as error:
            unsaved = f"files that could not be removed ({error})"
    return f"its clone {clone} was kept, with {unsaved}"


def claude_command(root: Path, agent: str, prompt: str, *options: str) -> list[str]:
    """The agent's `claude` command line, as `make <agent>` writes it."""
    display_name = profiles(root).get(agent, {}).get("display-name") or agent
    identity = (
        f"You are {display_name}, a Council Agent. Before doing anything else, read "
        f"council/repos/council/agents/{agent}/PROFILE.md: it defines your identity, roles, and "
        "skills."
    )
    return [
        *("claude", "--name", agent, "--settings", f".claude/{agent}-settings.json"),
        *("--append-system-prompt", identity, *options, prompt),
    ]


def terminal_prompt(name: str) -> str:
    return (
        f"This session is on the Task {name}. Run `council-task show {name}`, report the Task's "
        "status and your next steps, and then wait for the Operator before you do any of them."
    )


def run_at_terminal(command: list[str], clone: Path, agent: str, lock: int) -> int:
    """Run the agent at the terminal, and return its exit status."""
    env = {k: v for k, v in os.environ.items() if k != DISPATCH_VARIABLE}
    env[AGENT_VARIABLE] = agent
    try:
        process = subprocess.Popen(command, cwd=clone, env=env, pass_fds=[lock])
    except OSError as error:
        print(f"could not start {agent}: {error}", file=sys.stderr)
        return 127
    # Ctrl-C and a closed terminal reach the agent too. This process stays, to end the claim.
    for number in (signal.SIGINT, signal.SIGHUP, signal.SIGTERM):
        signal.signal(number, lambda received, _: _pass_on(process, received))
    return process.wait()


def _pass_on(process: subprocess.Popen, received: int) -> None:
    if received == signal.SIGTERM:  # sent to this process alone
        process.terminate()


def session(agent: str, name: str) -> int:
    if os.environ.get(DISPATCH_VARIABLE):
        raise Refused("a session Dispatch started cannot start another")
    root = repository()
    store = Store(root)
    operator = the_operator(root)
    if agent not in profiles(root):
        raise Refused(f"no agent named {agent!r} has a PROFILE.md")
    if agent == "enoch":  # from a terminal, only Enoch goes through the launcher (R32)
        refused = launch_agent.refusal(agent)
        if refused is not None:
            return refused
    claim = store.claim(name, agent)
    clone = store.clones / name
    try:
        prepare_clone(root, clone, store.show(name)["branch"])
    except (CloneError, OSError) as error:
        store.unclaim(claim)
        raise Refused(f"{name} was not started: {error}") from error
    except BaseException:
        store.unclaim(claim)
        raise
    if store.start_at_terminal(claim, operator):
        print(f"{name} was held, and is released", flush=True)
    command = claude_command(root, agent, terminal_prompt(name))
    status = run_at_terminal(command, clone, agent, claim.lock)
    failure = f"{agent}'s session failed (exit {status})" if status != 0 else None
    kept = clear_clone(clone)
    held = store.finish(claim, failure, kept)
    if held:
        print(f"{name} is held: {held}", file=sys.stderr)
    return status


def main() -> int:
    if len(sys.argv) != 3:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        return session(sys.argv[1], sys.argv[2])
    except (Refused, CloneError) as error:
        print(f"council-task-session: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
