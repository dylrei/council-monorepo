"""The Task database (AUTO 0.4.0 D1): the only module that reads or writes it.

`council_task` (the command), `task_session` (a session on a Task), and `dispatch` all use `Store`.
The database, the session logs, and the locks are in `COUNCIL_TASKS_DIR`. Every change is one
transaction, so a refused change (`Refused`) changes nothing (R20).

A claim (R38) is a file lock, so it ends with the processes that hold it. Every transaction first
clears claims whose lock is gone and holds their Tasks (R39).
"""

from __future__ import annotations

import fcntl
import json
import os
import re
import sqlite3
import subprocess
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

from council_monorepo.complete_release import frontmatter

TASKS_VARIABLE = "COUNCIL_TASKS_DIR"
CLONES_VARIABLE = "COUNCIL_TASK_CLONES_DIR"
PROFILES = Path("council/repos/council/agents")
OPERATORS = Path("council/slack.yaml")
EXPORTS = Path("council/artifacts/000_tasks")
STEPS = (
    "rc|intent|design_choices|plans|requirements|implementation|verification|validation"
    "|prototype-[a-z0-9-]+"
)
# A Task's `branch`, in the usual form or the UAT form (R31).
BRANCH = re.compile(rf"agent/(?:uat/)?(?P<release>[^/\s]+)/(?:{STEPS})")
CODE = re.compile(r"[A-Z][A-Z0-9]*")
NEXT_STATUS = {"DRAFT": "REVIEW", "REVIEW": "WIP", "WIP": "COMPLETED"}
SCHEMA_VERSION = 1
SCHEMA = """
CREATE TABLE tasks (
    number INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    body TEXT NOT NULL,
    owner TEXT NOT NULL,
    author TEXT NOT NULL,
    reviewers TEXT NOT NULL,
    branch TEXT NOT NULL,
    root TEXT NOT NULL,
    status TEXT NOT NULL,
    waits TEXT NOT NULL,
    waiter TEXT,
    waiting_since TEXT NOT NULL,
    held TEXT,
    held_by_limit INTEGER NOT NULL DEFAULT 0,
    claimed INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE waits_for (task TEXT NOT NULL, other TEXT NOT NULL, PRIMARY KEY (task, other));
CREATE TABLE questions (
    number INTEGER PRIMARY KEY,
    task TEXT NOT NULL,
    id TEXT NOT NULL,
    text TEXT NOT NULL,
    of TEXT NOT NULL,
    asked_by TEXT NOT NULL,
    answer TEXT,
    answered_by TEXT,
    UNIQUE (task, id)
);
CREATE TABLE history (
    number INTEGER PRIMARY KEY,
    task TEXT NOT NULL,
    actor TEXT NOT NULL,
    time TEXT NOT NULL,
    change TEXT NOT NULL
);
CREATE TABLE sessions (
    number INTEGER PRIMARY KEY AUTOINCREMENT,
    task TEXT NOT NULL,
    root TEXT NOT NULL,
    agent TEXT NOT NULL,
    time TEXT NOT NULL,
    log TEXT NOT NULL,
    counted INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE serials (code TEXT PRIMARY KEY, last INTEGER NOT NULL);
CREATE TABLE state (key TEXT PRIMARY KEY, value TEXT NOT NULL);
"""


class Refused(Exception):
    """Why a command was refused. Nothing was changed."""


@dataclass(frozen=True)
class Actor:
    """Who a change is recorded as: an agent's `name`, or an Operator Handle."""

    name: str

    @property
    def is_operator(self) -> bool:
        return self.name.startswith("@")


@dataclass
class Claim:
    """A session's claim on a Task, held while any of the session's processes has `lock` open."""

    task: str
    agent: str
    lock: int


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="microseconds")


def repository() -> Path:
    """The clone of the repository the command runs from."""
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise Refused("run this from inside a clone of the Council repository")
    return Path(result.stdout.strip())


def profiles(root: Path) -> dict[str, dict[str, str]]:
    """Each agent's `PROFILE.md` frontmatter, by the agent's name."""
    found = {}
    for path in sorted((root / PROFILES).glob("*/PROFILE.md")):
        found[path.parent.name] = frontmatter(path.read_text()) or {}
    return found


def operators(root: Path) -> list[str]:
    try:
        data = yaml.safe_load((root / OPERATORS).read_text())
    except (OSError, yaml.YAMLError) as error:
        raise Refused(f"{OPERATORS} cannot be read: {error}") from error
    listed = data.get("operators") if isinstance(data, dict) else None
    return [str(handle) for handle in listed] if isinstance(listed, dict) else []


def the_operator(root: Path) -> Actor:
    """The one Operator `council/slack.yaml` lists (R18)."""
    listed = operators(root)
    if len(listed) != 1:
        raise Refused(
            f"{OPERATORS} lists {len(listed)} Operators, so it does not say which one this is; "
            "name one with --operator @<handle>"
        )
    return Actor(listed[0])


def agent_code(root: Path, agent: str) -> str:
    """The agent's Agent Code, refused when another agent has the same one (R15)."""
    codes = {}
    for name, profile in profiles(root).items():
        codes[name] = str(profile.get("agent-code") or name[:3].upper())
    if agent not in codes:
        raise Refused(f"no agent named {agent!r} has a PROFILE.md")
    code = codes[agent]
    if not CODE.fullmatch(code):
        raise Refused(f"{agent}'s agent-code {code!r} must be capitals and digits")
    same = [name for name, other in codes.items() if other == code and name != agent]
    if same:
        raise Refused(
            f"the Agent Code {code} belongs to {agent} and to {', '.join(same)}; "
            "set `agent-code` in one PROFILE.md"
        )
    return code


def highest_exported(root: Path, code: str) -> int:
    """The highest serial exported for `code` on any `origin` branch the clone has (R16)."""

    def git(*args: str) -> str:
        result = subprocess.run(
            ["git", *args], cwd=root, capture_output=True, text=True, check=False
        )
        return result.stdout if result.returncode == 0 else ""

    serial = re.compile(rf"-{re.escape(code)}-T(\d+)\.md$", re.MULTILINE)
    refs = git("for-each-ref", "--format=%(refname)", "refs/remotes/origin")
    trees = {
        git("rev-parse", "-q", "--verify", f"{ref}:{EXPORTS}") for ref in refs.split()
    }
    return max(
        (
            int(number)
            for tree in trees
            if tree.strip()
            for number in serial.findall(
                git("ls-tree", "-r", "--name-only", tree.strip())
            )
        ),
        default=0,
    )


class Store:
    """The Task database, as seen from the clone at `root`."""

    def __init__(self, root: Path):
        self.root = root
        folder = os.environ.get(TASKS_VARIABLE)
        if not folder or not Path(folder).is_dir():
            raise Refused(
                f"there is no Task database here ({TASKS_VARIABLE} does not name a folder); "
                "on the host, use scripts/council-task"
            )
        self.folder = Path(folder)
        self.logs = self.folder / "logs"
        self.clones = Path(
            os.environ.get(CLONES_VARIABLE) or self.folder / "clones"
        ).absolute()
        (self.folder / "locks").mkdir(exist_ok=True)
        self.db = sqlite3.connect(
            self.folder / "tasks.sqlite3", timeout=60, autocommit=True
        )
        self.db.row_factory = sqlite3.Row
        with self._transaction():
            version = self.db.execute("PRAGMA user_version").fetchone()[0]
            if version == 0:
                for statement in SCHEMA.split(";"):
                    self.db.execute(statement)
                self.db.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
            elif version != SCHEMA_VERSION:
                raise Refused(
                    f"the Task database has schema {version} and this command uses "
                    f"{SCHEMA_VERSION}; rebuild this devcontainer (make start)"
                )

    # Transactions and claims

    @contextmanager
    def _transaction(self) -> Iterator[None]:
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
        except BaseException:
            if self.db.in_transaction:
                self.db.execute("ROLLBACK")
            raise
        self.db.execute("COMMIT")

    @contextmanager
    def _change(self) -> Iterator[None]:
        """A transaction, after clearing dead claims in one of its own (so a refusal keeps that)."""
        with self._transaction():
            self._clear_dead_claims()
        with self._transaction():
            yield

    def _lock(self, name: str) -> int | None:
        """The Task's lock, taken; None when a session holds it. Only used in a transaction."""
        lock = os.open(
            self.folder / "locks" / f"{name}.lock", os.O_RDWR | os.O_CREAT, 0o644
        )
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            os.close(lock)
            return None
        return lock

    def _clear_dead_claims(self) -> None:
        for row in self.db.execute("SELECT name FROM tasks WHERE claimed").fetchall():
            lock = self._lock(row["name"])
            if lock is None:
                continue
            os.close(lock)
            self._set(row["name"], claimed=0)
            self._hold(
                row["name"], "council-task", "its session ended without reporting back"
            )

    def claim(self, name: str, agent: str, *, dispatched: bool = False) -> Claim:
        """Claim the Task for a session of `agent`'s (R36, R38), or refuse."""
        with self._change():
            task = self._task(name)
            if task["status"] == "COMPLETED":
                raise Refused(f"{name} is COMPLETED")
            if agent not in (task["author"], task["owner"]):
                raise Refused(
                    f"{agent} is neither the author ({task['author']}) nor the owner "
                    f"({task['owner']}) of {name}"
                )
            if task["claimed"]:
                raise Refused(f"{name} is claimed: a session is working on it")
            if dispatched and (task["held"] or task["waiter"] != agent):
                raise Refused(f"{name} no longer waits for {agent}")
            lock = self._lock(name)
            if lock is None:
                raise Refused(f"{name} is claimed: a session on it has not fully ended")
            self._set(name, claimed=1)
            return Claim(name, agent, lock)

    def unclaim(self, claim: Claim, hold: str | None = None) -> None:
        """End a claim whose session did not start, holding the Task when `hold` says why."""
        with self._transaction():
            self._set(claim.task, claimed=0)
            if hold:
                self._hold(claim.task, "council-task", hold)
            self._unlock(claim)

    def start_at_terminal(self, claim: Claim, operator: Actor) -> bool:
        """Record the Operator starting a session (an Operator act). Whether it released a hold."""
        with self._transaction():
            released = self._task(claim.task)["held"] is not None
            if released:
                self._set(claim.task, held=None, held_by_limit=0)
                self._record(claim.task, operator, "released, by starting a session")
            self._record(
                claim.task, operator, f"started {claim.agent}'s session at a terminal"
            )
            return released

    def finish(self, claim: Claim, *problems: str | None) -> str | None:
        """End a session's claim, holding its Task for `problems`, or when the session left it
        neither `COMPLETED` nor waiting for something other than its agent (R34, R40). Returns why
        it is now held, if it is."""
        with self._transaction():
            task = self._task(claim.task)
            reasons = [problem for problem in problems if problem]
            if task["status"] != "COMPLETED" and task["waiter"] == claim.agent:
                reasons.append(
                    f"{claim.agent}'s session ended with the Task still waiting for it"
                )
            if reasons:
                self._hold(claim.task, "council-task", "; ".join(reasons))
            self._set(claim.task, claimed=0)
            self._unlock(claim)
            return self._task(claim.task)["held"]

    @staticmethod
    def _unlock(claim: Claim) -> None:
        # Explicitly, because a process the session left behind may still have the lock open.
        fcntl.flock(claim.lock, fcntl.LOCK_UN)
        os.close(claim.lock)

    # Rows

    def _task(self, name: str) -> sqlite3.Row:
        row = self.db.execute("SELECT * FROM tasks WHERE name = ?", (name,)).fetchone()
        if row is None:
            raise Refused(f"there is no Task {name}")
        return row

    def _open_task(self, name: str) -> sqlite3.Row:
        task = self._task(name)
        if task["status"] == "COMPLETED":
            raise Refused(f"{name} is COMPLETED and cannot change")
        return task

    def _set(self, name: str, **values: Any) -> None:
        columns = ", ".join(f"{column} = ?" for column in values)
        self.db.execute(
            f"UPDATE tasks SET {columns} WHERE name = ?", (*values.values(), name)
        )

    def _record(self, name: str, actor: Actor | str, change: str) -> None:
        """Add to the Task's history (R27). An Operator act restarts its family's count (R56)."""
        who = actor.name if isinstance(actor, Actor) else actor
        self.db.execute(
            "INSERT INTO history (task, actor, time, change) VALUES (?, ?, ?, ?)",
            (name, who, now(), change),
        )
        if who.startswith("@"):
            self.db.execute(
                "UPDATE sessions SET counted = 0 WHERE root = ?",
                (self._task(name)["root"],),
            )

    def _hold(
        self, name: str, actor: Actor | str, reason: str, by_limit: bool = False
    ) -> None:
        """Hold the Task. A reason it is already held for is kept, and the new one added."""
        held = self._task(name)["held"]
        self._set(
            name,
            held=f"{held}; {reason}" if held else reason,
            held_by_limit=int(by_limit),
        )
        self._record(name, actor, f"held: {reason}")

    def _others(self, name: str) -> list[str]:
        """The Tasks `name` waits for that are not completed."""
        rows = self.db.execute(
            "SELECT other FROM waits_for JOIN tasks ON tasks.name = other "
            "WHERE task = ? AND status != 'COMPLETED' ORDER BY tasks.number",
            (name,),
        )
        return [row["other"] for row in rows]

    def _waits_for(self, task: sqlite3.Row) -> str | list[str] | None:
        """What the Task waits for (R22, R23)."""
        if task["status"] == "COMPLETED":
            return None
        of = {
            row["of"]
            for row in self.db.execute(
                "SELECT of FROM questions WHERE task = ? AND answer IS NULL",
                (task["name"],),
            )
        }
        if "operator" in of:
            return "operator"
        waits = "owner" if of else task["waits"]
        if waits == "tasks":
            return self._others(task["name"]) or "author"
        if waits == "owner" and task["owner"].startswith("@"):
            return "operator"
        return waits

    def _settle(self, name: str) -> None:
        """Keep the agent the Task waits for, and since when, up to date after a change."""
        task = self._task(name)
        waits = self._waits_for(task)
        waiter = task[waits] if waits in ("author", "owner") else None
        if waiter != task["waiter"]:
            self._set(name, waiter=waiter, waiting_since=now())

    def _wait(self, name: str, targets: Sequence[str]) -> None:
        """Make the Task wait for one party, or for named Tasks, refusing a circle (R23)."""
        self.db.execute("DELETE FROM waits_for WHERE task = ?", (name,))
        if len(targets) == 1 and targets[0] in ("author", "owner", "operator"):
            self._set(name, waits=targets[0])
            return
        for target in targets:
            if target in ("author", "owner", "operator"):
                raise Refused(
                    f"a Task waits for one party or for Tasks, not for {target!r} and others"
                )
            self._task(target)
            if name in self._reachable(target):
                raise Refused(
                    f"{target} already waits for {name}, directly or not: they would wait for "
                    "each other"
                    if target != name
                    else f"{name} cannot wait for itself"
                )
        self.db.executemany(
            "INSERT OR IGNORE INTO waits_for (task, other) VALUES (?, ?)",
            [(name, target) for target in targets],
        )
        self._set(name, waits="tasks")

    def _reachable(self, name: str) -> set[str]:
        """`name`, and every Task it waits for, directly or through others."""
        found, left = {name}, [name]
        while left:
            for other in self._others(left.pop()):
                if other not in found:
                    found.add(other)
                    left.append(other)
        return found

    def _family(self, root: str) -> list[str]:
        rows = self.db.execute(
            "SELECT name FROM tasks WHERE root = ? ORDER BY number", (root,)
        )
        return [row["name"] for row in rows]

    # The command's changes

    def create(
        self,
        actor: Actor,
        *,
        author: str,
        branch: str,
        title: str,
        body: str,
        reviewers: Sequence[str] = (),
        parent: str | None = None,
        waits_for: Sequence[str] = (),
        ask_operator: str | None = None,
    ) -> str:
        """Create a `DRAFT` Task and return its name (R14-R16)."""
        code = agent_code(self.root, author)
        known = profiles(self.root)
        unknown = [name for name in reviewers if name not in known]
        if unknown:
            raise Refused(f"no PROFILE.md for reviewer(s): {', '.join(unknown)}")
        if not BRANCH.fullmatch(branch):
            raise Refused(
                f"the branch {branch!r} is not in the form agent/<release-tag>/<step>"
            )
        if not title.strip() or "\n" in title:
            raise Refused("the title must be one line of text")
        if ask_operator is not None and waits_for:
            raise Refused(
                "a Task waits for exactly one thing: --ask-operator or --waits-for, not both"
            )
        with self._change():
            root = self._task(parent)["root"] if parent else None
            row = self.db.execute(
                "SELECT last FROM serials WHERE code = ?", (code,)
            ).fetchone()
            last = row["last"] if row else highest_exported(self.root, code)
            self.db.execute(
                "INSERT OR REPLACE INTO serials (code, last) VALUES (?, ?)",
                (code, last + 1),
            )
            name = f"{code}-T{last + 1}"
            self.db.execute(
                "INSERT INTO tasks (name, title, body, owner, author, reviewers, branch, root, "
                "status, waits, waiter, waiting_since) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'DRAFT', 'author', NULL, ?)",
                (
                    *(name, title.strip(), body, actor.name, author),
                    *(json.dumps(list(reviewers)), branch, root or name, now()),
                ),
            )
            if waits_for:
                self._wait(name, waits_for)
            source = f" from {parent}" if parent else ""
            self._record(name, actor, f"created{source}, status DRAFT")
            if ask_operator is not None:
                self._add_question(name, actor, "Q", ask_operator, "operator")
            self._settle(name)
            return name

    def _add_question(
        self, name: str, actor: Actor, letter: str, text: str, of: str
    ) -> str:
        if not text.strip():
            raise Refused("the text is empty")
        count = self.db.execute(
            "SELECT COUNT(*) FROM questions WHERE task = ? AND id LIKE ?",
            (name, f"{letter}%"),
        ).fetchone()[0]
        item = f"{letter}{count + 1}"
        self.db.execute(
            "INSERT INTO questions (task, id, text, of, asked_by) VALUES (?, ?, ?, ?, ?)",
            (name, item, text, of, actor.name),
        )
        # Once it is answered, the Task waits for its author (R22).
        self._wait(name, ["author"])
        return item

    def ask(
        self, actor: Actor, name: str, text: str, *, of: str, proposal: bool = False
    ) -> str:
        """Record a question or proposal for the owner or the Operator (R22). Returns its ID."""
        with self._change():
            task = self._open_task(name)
            self._party(task, actor, "ask or propose on")
            if task["owner"].startswith("@") or task["owner"] == task["author"]:
                of = "operator"
            item = self._add_question(name, actor, "P" if proposal else "Q", text, of)
            verb = "proposed" if proposal else "asked"
            self._record(name, actor, f"{verb} {item}, for the {of}")
            self._settle(name)
            return item

    @staticmethod
    def _party(task: sqlite3.Row, actor: Actor, what: str) -> None:
        if actor.is_operator or actor.name in (task["author"], task["owner"]):
            return
        raise Refused(
            f"only {task['name']}'s author ({task['author']}), its owner ({task['owner']}), or "
            f"an Operator may {what} it, not {actor.name}"
        )

    def answer(self, actor: Actor, name: str, item: str, text: str) -> None:
        with self._change():
            task = self._open_task(name)
            question = self.db.execute(
                "SELECT * FROM questions WHERE task = ? AND id = ?", (name, item)
            ).fetchone()
            if question is None:
                raise Refused(f"{name} has no {item}")
            if question["answer"] is not None:
                raise Refused(f"{item} of {name} is already answered")
            if not text.strip():
                raise Refused("the answer is empty")
            waits = self._waits_for(task)
            if not actor.is_operator and not (
                waits == "owner" and actor.name == task["owner"]
            ):
                raise Refused(
                    f"{name} waits for its {waits}, so {actor.name} cannot answer {item}"
                )
            self.db.execute(
                "UPDATE questions SET answer = ?, answered_by = ? WHERE number = ?",
                (text, actor.name, question["number"]),
            )
            self._record(name, actor, f"answered {item}")
            self._settle(name)

    def set_status(self, actor: Actor, name: str, status: str) -> None:
        """Move the Task to its next status (R21)."""
        with self._change():
            task = self._open_task(name)
            if actor.name != task["author"]:
                raise Refused(
                    f"only {name}'s author ({task['author']}) may change its status, not "
                    f"{actor.name}"
                )
            following = NEXT_STATUS[task["status"]]
            if status != following:
                raise Refused(
                    f"{name} is {task['status']}, so its next status is {following}, not "
                    f"{status}"
                )
            if status == "COMPLETED":
                self._no_open_question(name, "be COMPLETED")
            self._set(name, status=status)
            self._record(name, actor, f"status {status}")
            self._settle(name)
            if status == "COMPLETED":
                rows = self.db.execute(
                    "SELECT task FROM waits_for WHERE other = ?", (name,)
                ).fetchall()
                for row in rows:
                    self._settle(row["task"])

    def _no_open_question(self, name: str, what: str) -> None:
        rows = self.db.execute(
            "SELECT id FROM questions WHERE task = ? AND answer IS NULL ORDER BY number",
            (name,),
        ).fetchall()
        if rows:
            items = ", ".join(row["id"] for row in rows)
            raise Refused(f"{name} cannot {what} while {items} is open")

    def wait(self, actor: Actor, name: str, targets: Sequence[str]) -> None:
        with self._change():
            task = self._open_task(name)
            self._party(task, actor, "change what is waited for by")
            self._no_open_question(name, "wait for something else")
            self._wait(name, targets)
            self._record(name, actor, f"waits for {', '.join(targets)}")
            self._settle(name)

    def hold(self, actor: Actor, name: str, reason: str) -> None:
        with self._change():
            held = self._open_task(name)["held"]
            if held:
                raise Refused(f"{name} is already held: {held}")
            if not reason.strip():
                raise Refused("say why the Task is held")
            self._hold(name, actor, reason)

    def release(self, actor: Actor, name: str, *, family: bool = False) -> list[str]:
        """Release the Task, or every Task of its family that the limit held (R24)."""
        if not actor.is_operator:
            raise Refused(f"only an Operator may release a Task, not {actor.name}")
        with self._change():
            names = [name]
            if family:
                names = [
                    member
                    for member in self._family(self._task(name)["root"])
                    if self._task(member)["held_by_limit"]
                ]
                if not names:
                    raise Refused(f"the limit holds no Task of {name}'s family")
            elif self._task(name)["held"] is None:
                raise Refused(f"{name} is not held")
            for member in names:
                self._set(member, held=None, held_by_limit=0)
                self._record(member, actor, "released")
            return names

    # What the command shows

    def _summary(self, task: sqlite3.Row) -> dict[str, Any]:
        return {
            "name": task["name"],
            "title": task["title"],
            "owner": task["owner"],
            "author": task["author"],
            "reviewers": json.loads(task["reviewers"]),
            "branch": task["branch"],
            "status": task["status"],
            "waits_for": self._waits_for(task),
            "held": task["held"],
            "claimed": bool(task["claimed"]),
        }

    def list(
        self,
        *,
        everything: bool = False,
        held: bool = False,
        waiting_for: str | None = None,
    ) -> list[dict[str, Any]]:
        """The open Tasks (R17), or those asked for (R26)."""
        with self._change():
            rows = self.db.execute("SELECT * FROM tasks ORDER BY number").fetchall()
            found = []
            for row in rows:
                # A completed Task is still held when its session left work in its clone.
                if row["status"] == "COMPLETED" and not (
                    everything or (held and row["held"])
                ):
                    continue
                task = self._summary(row)
                if held and not task["held"]:
                    continue
                if waiting_for and task["waits_for"] != waiting_for:
                    continue
                found.append(task)
            return found

    def show(self, name: str) -> dict[str, Any]:
        with self._change():
            task = self._task(name)
            questions = self.db.execute(
                "SELECT id, text, of, asked_by, answer, answered_by FROM questions "
                "WHERE task = ? ORDER BY number",
                (name,),
            ).fetchall()
            history = self.db.execute(
                "SELECT actor, time, change FROM history WHERE task = ? ORDER BY number",
                (name,),
            ).fetchall()
            logs = self.db.execute(
                "SELECT log FROM sessions WHERE task = ? ORDER BY number", (name,)
            ).fetchall()
            clone = self.clones / name
            kept = clone.is_dir() and not task["claimed"]
            return {
                **self._summary(task),
                "body": task["body"],
                "family": self._family(task["root"]),
                "questions": [dict(row) for row in questions],
                "history": [dict(row) for row in history],
                "logs": [row["log"] for row in logs if Path(row["log"]).exists()],
                "clone": str(clone) if kept else None,
            }

    # Export

    def export(self, release: str) -> tuple[list[Path], list[str]]:
        """Write the Release's `COMPLETED` Tasks that have no file yet (R29). Returns the files
        written, and the names of its Tasks that are still open (R30)."""
        written, still_open = [], []
        for task in self.list(everything=True):
            match = BRANCH.fullmatch(task["branch"])
            if match is None or match["release"] != release:
                continue
            if task["status"] != "COMPLETED":
                still_open.append(task["name"])
                continue
            path = EXPORTS / task["author"] / f"{release}-{task['name']}.md"
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            try:
                with target.open("x") as file:
                    file.write(exported(self.show(task["name"])))
            except FileExistsError:
                continue
            written.append(path)
        return written, still_open

    # Dispatch

    def _get(self, key: str) -> str | None:
        row = self.db.execute(
            "SELECT value FROM state WHERE key = ?", (key,)
        ).fetchone()
        return row["value"] if row else None

    def _put(self, key: str, value: str | None) -> None:
        if value is None:
            self.db.execute("DELETE FROM state WHERE key = ?", (key,))
        else:
            self.db.execute(
                "INSERT OR REPLACE INTO state (key, value) VALUES (?, ?)", (key, value)
            )

    def switch(self, actor: Actor, on: bool, *, end_now: bool = False) -> str | None:
        """Turn Dispatch on or off (R54, R57). Returns the Task of the session it ends, if any."""
        if not actor.is_operator:
            raise Refused(
                f"only an Operator may turn Dispatch on or off, not {actor.name}"
            )
        with self._change():
            self._put("on", "1" if on else None)
            self._put("idle", None)
            session = self._get("session")
            if not end_now or session is None:
                return None
            self._put("end", session)
            return self._session_task(session)

    def switched_on(self) -> bool:
        return self._get("on") is not None

    def _session_task(self, session: str) -> str | None:
        row = self.db.execute(
            "SELECT task FROM sessions WHERE number = ?", (session,)
        ).fetchone()
        return row["task"] if row else None

    def dispatch_status(self) -> dict[str, Any]:
        """Whether Dispatch is on, the Task it is running, and why it starts nothing (R54)."""
        with self._change():
            session = self._get("session")
            running = self._session_task(session) if session else None
            if running and not self._task(running)["claimed"]:
                running = None  # left by a Dispatch that crashed
            on = self.switched_on()
            idle = None
            if running is None:
                idle = (
                    self._get("idle") or "Dispatch has not looked for work yet"
                    if on
                    else "its switch is off (make dispatch-on turns it on)"
                )
            return {"on": on, "running": running, "idle_reason": idle}

    def set_idle(self, reason: str | None) -> None:
        if self._get("idle") != reason:
            with self._transaction():
                self._put("idle", reason)

    def next_task(self, limit: int) -> tuple[str, str] | None:
        """The Task that has waited longest for an agent, and that agent (R49). A family that has
        had `limit` sessions without an Operator act is held instead (R56)."""
        with self._change():
            while True:
                task = self.db.execute(
                    "SELECT * FROM tasks WHERE waiter IS NOT NULL AND held IS NULL "
                    "AND NOT claimed ORDER BY waiting_since, number LIMIT 1"
                ).fetchone()
                if task is None:
                    return None
                count = self.db.execute(
                    "SELECT COUNT(*) FROM sessions WHERE root = ? AND counted",
                    (task["root"],),
                ).fetchone()[0]
                if count < limit:
                    return task["name"], task["waiter"]
                for name in self._family(task["root"]):
                    member = self._task(name)
                    if member["status"] != "COMPLETED" and member["held"] is None:
                        self._hold(
                            name,
                            "council-task",
                            f"Dispatch started {count} sessions on this Task family without the "
                            "Operator",
                            by_limit=True,
                        )

    def begin_session(self, claim: Claim, log: Path) -> int:
        """Record a session Dispatch is starting, which counts toward its family's limit."""
        with self._transaction():
            number = self.db.execute(
                "INSERT INTO sessions (task, root, agent, time, log) VALUES (?, ?, ?, ?, ?)",
                (
                    *(claim.task, self._task(claim.task)["root"], claim.agent, now()),
                    str(log),
                ),
            ).lastrowid
            assert number is not None
            self._put("session", str(number))
            self._put("end", None)
            self._put("idle", None)
            return number

    def forget_session(self, number: int) -> None:
        """Drop a session the launcher did not start: it is not counted (R50)."""
        with self._transaction():
            self.db.execute("DELETE FROM sessions WHERE number = ?", (number,))
            self._put("session", None)

    def started_session(self, number: int) -> None:
        with self._transaction():
            row = self.db.execute(
                "SELECT task, agent FROM sessions WHERE number = ?", (number,)
            ).fetchone()
            self._record(
                row["task"], "Dispatch", f"started and ended {row['agent']}'s session"
            )
            self._put("session", None)

    def asked_to_end(self, number: int) -> bool:
        return self._get("end") == str(number)

    def unfinished_session(self) -> int | None:
        """The session of a Dispatch that stopped without ending it, if there is one."""
        session = self._get("session")
        return int(session) if session else None

    def forget_unfinished_session(self) -> None:
        with self._transaction():
            self._put("session", None)


def exported(task: dict[str, Any]) -> str:
    """A completed Task as the file `export` writes (R29, R31)."""
    meta = {
        key: task[key]
        for key in ("name", "title", "status", "owner", "author", "reviewers", "branch")
    }
    lines = [
        f"---\n{yaml.safe_dump(meta, sort_keys=False, allow_unicode=True)}---",
        f"# {task['name']}: {task['title']}\n",
        "## Task",
        f"{task['body'].strip()}\n",
        "## Questions and Proposals",
    ]
    for item in task["questions"]:
        lines.append(
            f"### {item['id']}\n{item['text'].strip()}\n\n"
            f"Asked by {item['asked_by']}. Answered by {item['answered_by']}:\n\n"
            f"{item['answer'].strip()}\n"
        )
    if not task["questions"]:
        lines.append("None.\n")
    lines.append("## History")
    for entry in task["history"]:
        change = " ".join(entry["change"].split())
        lines.append(f"- {entry['time']} {entry['actor']}: {change}")
    return "\n".join(lines) + "\n"
