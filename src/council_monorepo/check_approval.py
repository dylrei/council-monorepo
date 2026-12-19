"""Check an approval: `scripts/check-approval step|completion <pr>` (AUTO 0.4.0 T16).

Exits 0 and prints the approved commit only when every condition holds. Exits 3 when the approver's
latest counted review requests changes, and otherwise 1, naming each condition that failed. It only
reads GitHub, through `scripts/agent-gh api`.

Both kinds need the approver's latest review that approves, requests changes, or was dismissed to
approve the PR's current head (R67). A step's approver is the one `council/ROLES.md` names for the
step in the PR's branch (R68). A completion's is an approver in `council/slack.yaml`; it also needs
CI to have passed on the head, and an earlier comment by the Council GitHub App that names the head
(R69).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

APP = "council-agent[bot]"
COUNTED = ("APPROVED", "CHANGES_REQUESTED", "DISMISSED")
PASSED = ("success", "neutral", "skipped")
NOT_APPROVED = 1
CHANGES_REQUESTED = 3
STEP_BRANCH = re.compile(r"agent/(?:uat/)?[^/]+/([^/]+)")
REMOTE = re.compile(r"[:/]([^/:]+/[^/]+?)(?:\.git)?/?$")
USAGE = "usage: check-approval step|completion <pr>"


class CheckError(Exception):
    """Why an approval cannot be checked."""


def run(root: Path, *command: str) -> str:
    try:
        result = subprocess.run(
            command, cwd=root, capture_output=True, text=True, check=False
        )
    except OSError as error:
        raise CheckError(f"{command[0]} cannot run: {error}") from error
    if result.returncode != 0:
        raise CheckError(f"{' '.join(command)} failed: {result.stderr.strip()}")
    return result.stdout


class GitHub:
    """Reads one repository, every page of a list at a time."""

    def __init__(self, root: Path):
        self.root = root
        url = run(root, "git", "remote", "get-url", "origin").strip()
        match = REMOTE.search(url)
        if match is None:
            raise CheckError(f"origin ({url}) is not a GitHub repository")
        self.repository = match[1]

    def pages(self, path: str) -> list[Any]:
        """The JSON value of each page. `gh` may print them one after another."""
        command = ("scripts/agent-gh", "api", "--paginate")
        text = run(self.root, *command, f"repos/{self.repository}/{path}").strip()
        decoder, values = json.JSONDecoder(), []
        try:
            while text:
                value, end = decoder.raw_decode(text)
                values.append(value)
                text = text[end:].strip()
        except ValueError as error:
            raise CheckError(f"GitHub's answer for {path} is not JSON") from error
        return values

    def one(self, path: str) -> dict[str, Any]:
        return self.pages(path)[0]

    def all(self, path: str) -> list[dict[str, Any]]:
        return [item for page in self.pages(path) for item in page]


def step_approvers(root: Path, branch: str) -> list[str]:
    """The Approver(s) `council/ROLES.md` names for the step of `branch` (R68)."""
    match = STEP_BRANCH.fullmatch(branch)
    if match is None:
        raise CheckError(f"the PR's branch {branch} is not a step branch")
    for line in (root / "council/ROLES.md").read_text().splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) == 4 and cells[0].lower().replace(" ", "_") == match[1]:
            found = re.findall(r"@\w+(?:-\w+)*", cells[3])
            if found:
                return found
    raise CheckError(f"council/ROLES.md names no Approver for the step {match[1]}")


def completion_approvers(root: Path) -> list[str]:
    data = yaml.safe_load((root / "council/slack.yaml").read_text())
    listed = data.get("approvers") if isinstance(data, dict) else None
    if not listed:
        raise CheckError("council/slack.yaml lists no approvers")
    return [str(handle) for handle in listed]


def login(item: dict[str, Any]) -> str:
    return str((item.get("user") or {}).get("login", "")).lower()


def latest_reviews(
    reviews: list[dict[str, Any]], approvers: list[str]
) -> list[dict[str, Any]]:
    """Each approver's latest counted review (R67)."""
    latest = {}
    counted = [review for review in reviews if review.get("state") in COUNTED]
    for review in sorted(counted, key=lambda review: review["submitted_at"]):
        latest[login(review)] = review
    logins = [approver.removeprefix("@").lower() for approver in approvers]
    return [latest[name] for name in logins if name in latest]


def ci_problem(github: GitHub, head: str) -> str | None:
    pages = github.pages(f"commits/{head}/check-runs")
    runs = [run for page in pages for run in page["check_runs"]]
    if not any(run["conclusion"] == "success" for run in runs):
        return "CI has not passed on the head"
    bad = [
        run["name"]
        for run in runs
        if run["status"] != "completed" or run["conclusion"] not in PASSED
    ]
    return f"CI has not passed on the head: {', '.join(bad)}" if bad else None


def asked_before(github: GitHub, pr: str, head: str, approved_at: str | None) -> bool:
    """Whether the App's comment naming the commit came before the approval (R69). An edited
    comment counts from its last edit."""
    if approved_at is None:
        return False
    return any(
        login(comment) == APP
        and head in (comment.get("body") or "")
        and max(comment["created_at"], comment.get("updated_at") or "") < approved_at
        for comment in github.all(f"issues/{pr}/comments")
    )


def check(root: Path, kind: str, pr: str) -> tuple[int, list[str]]:
    """The exit status, and the approved commit or each condition that failed."""
    github = GitHub(root)
    pull = github.one(f"pulls/{pr}")
    head, branch = pull["head"]["sha"], pull["head"]["ref"]
    if kind == "step":
        approvers = step_approvers(root, branch)
    else:
        approvers = completion_approvers(root)
    names = " or ".join(approvers)
    reviews = latest_reviews(github.all(f"pulls/{pr}/reviews"), approvers)
    for review in reviews:
        if review["state"] == "CHANGES_REQUESTED":
            return CHANGES_REQUESTED, [
                f"{review['user']['login']}'s latest review requests changes"
            ]
    approvals = [review for review in reviews if review["state"] == "APPROVED"]
    on_head = [review for review in approvals if review["commit_id"] == head]
    problems = []
    if not approvals:
        problems.append(f"no current approval of the head by {names}")
    elif not on_head:
        problems.append(
            f"the approval by {names} is of {approvals[0]['commit_id']}, not of the PR's "
            "current head"
        )
    if kind == "completion":
        ci = ci_problem(github, head)
        if ci:
            problems.append(ci)
        approved_at = max((review["submitted_at"] for review in on_head), default=None)
        if not asked_before(github, pr, head, approved_at):
            problems.append(
                f"no comment by {APP} that names the head commit came before an approval of it"
            )
    return (NOT_APPROVED, problems) if problems else (0, [head])


def main(argv: list[str] | None = None) -> int:
    arguments = sys.argv[1:] if argv is None else argv
    if (
        len(arguments) != 2
        or arguments[0] not in ("step", "completion")
        or not arguments[1].isdecimal()
    ):
        print(USAGE, file=sys.stderr)
        return 2
    try:
        root = Path(run(Path.cwd(), "git", "rev-parse", "--show-toplevel").strip())
        status, lines = check(root, *arguments)
    except (CheckError, OSError, KeyError, TypeError, yaml.YAMLError) as error:
        detail = (
            error
            if isinstance(error, (CheckError, OSError))
            else f"unexpected data ({error!r})"
        )
        print(
            f"not approved: the approval cannot be checked: {detail}", file=sys.stderr
        )
        return NOT_APPROVED
    for line in lines:
        if status == 0:
            print(line)
        else:
            print(f"not approved: {line}", file=sys.stderr)
    return status


if __name__ == "__main__":
    sys.exit(main())
