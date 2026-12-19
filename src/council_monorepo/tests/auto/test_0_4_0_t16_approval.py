"""AUTO 0.4.0 T16: one command checks an approval (R66-R70), with a stand-in for GitHub.

It is also run on real PRs, by live check LC9 (`050_requirements/0_4_0-AUTO.md`).
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys

import pytest

from council_monorepo.tests.auto.completion import ROOT
from council_monorepo.tests.auto.texts import assert_mentions, skill, unbuilt

HEAD, OLD = "a" * 40, "b" * 40
APP = "council-agent[bot]"

# Answers `scripts/agent-gh api [--paginate] <path>` from $GITHUB, and refuses anything that could
# change GitHub. Without `--paginate`, or a `page` in the path, a list has only its first item.
AGENT_GH = """#!{python}
import json, os, re, sys

args = sys.argv[1:]
writes = ("-X", "--method", "-f", "-F", "--field", "--raw-field", "--input")
if not args or args[0] != "api" or any(a.split("=")[0] in writes for a in args):
    sys.exit("this stand-in only answers GET requests: " + " ".join(args))
path = next(a for a in args[1:] if "repos/" in a).lstrip("/")
path, _, query = path.partition("?")
found = re.fullmatch(r"repos/[^/]+/[^/]+/(.+)", path)
data = json.load(open(os.environ["GITHUB"])).get(found[1] if found else "")
if data is None:
    sys.exit("gh: Not Found (HTTP 404)")
if isinstance(data, list) and "--paginate" not in args:
    page = re.search(r"(?:^|&)page=(\\d+)", query)
    number = int(page[1]) if page else 1
    data = data[number - 1 : number]
print(json.dumps(data))
"""


def review(state: str, at: int, commit: str = HEAD, login: str = "dylrei") -> dict:
    return {
        "user": {"login": login, "type": "User"},
        "state": state,
        "commit_id": commit,
        "submitted_at": f"2026-12-19T10:{at:02}:00Z",
    }


def comment(body: str, at: int, login: str = APP, kind: str = "Bot") -> dict:
    return {
        "user": {"login": login, "type": kind},
        "body": body,
        "created_at": f"2026-12-19T10:{at:02}:00Z",
        "updated_at": f"2026-12-19T10:{at:02}:00Z",
    }


ASKS = comment(f"Approving this PR authorizes tagging {HEAD} as 9.8.7.", 5)


class GitHub:
    """A repository with a stand-in for `scripts/agent-gh`, and PR 7."""

    def __init__(self, root):
        self.root = root
        for path in ("council/ROLES.md", "council/slack.yaml"):
            target = root / path
            target.parent.mkdir(exist_ok=True)
            target.write_text((ROOT / path).read_text())
        roles = root / "council/ROLES.md"
        plans = re.compile(r"^(\| Plans .*\| )@dylrei( +\|)$", re.MULTILINE)
        text, count = plans.subn(r"\g<1>@alice \g<2>", roles.read_text())
        assert count == 1
        roles.write_text(text)
        gh = root / "scripts/agent-gh"
        gh.parent.mkdir()
        gh.write_text(AGENT_GH.format(python=sys.executable))
        gh.chmod(0o755)
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        subprocess.run(
            ["git", "remote", "add", "origin", "https://github.com/example/repo.git"],
            cwd=root,
            check=True,
        )

    def check(
        self,
        kind: str,
        *reviews: dict,
        branch: str = "agent/9.8.7/requirements",
        comments: tuple = (),
        ci: tuple = (("completed", "success"),),
    ) -> subprocess.CompletedProcess:
        data = {
            "pulls/7": {
                "number": 7,
                "state": "open",
                "head": {"sha": HEAD, "ref": branch},
            },
            "pulls/7/reviews": list(reviews),
            "issues/7/comments": list(comments),
            f"commits/{HEAD}/check-runs": {
                "total_count": len(ci),
                "check_runs": [
                    {"name": f"test-{i}", "status": s, "conclusion": c}
                    for i, (s, c) in enumerate(ci)
                ],
            },
        }
        path = self.root / "github.json"
        path.write_text(json.dumps(data))
        env = {k: v for k, v in os.environ.items() if not k.startswith("COUNCIL_")}
        result = subprocess.run(
            [sys.executable, "-m", "council_monorepo.check_approval", kind, "7"],
            cwd=self.root,
            env={**env, "GITHUB": str(path)},
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        assert "No module named" not in result.stderr, result.stderr
        assert "Traceback" not in result.stderr, result.stderr
        return result

    def completion(self, *reviews: dict, comments: tuple = (ASKS,), **kwargs):
        branch = "agent/9.8.7/rc"
        return self.check(
            "completion", *reviews, branch=branch, comments=comments, **kwargs
        )


@pytest.fixture
def github(tmp_path):
    return GitHub(tmp_path)


def approved(result: subprocess.CompletedProcess) -> bool:
    if result.returncode == 0:
        assert result.stdout.strip() == HEAD
        return True
    assert result.returncode in (1, 3), result.stderr
    assert HEAD not in result.stdout
    assert result.stderr.strip()
    return False


@unbuilt("T16")
def test_r66_an_approved_step_prints_its_commit(github):
    assert approved(github.check("step", review("APPROVED", 1)))
    wrapper = (ROOT / "scripts/check-approval").read_text()
    assert "council_monorepo.check_approval" in wrapper


@unbuilt("T16")
def test_r66_requested_changes_have_a_status_of_their_own(github):
    result = github.check("step", review("APPROVED", 1), review("CHANGES_REQUESTED", 2))
    assert result.returncode == 3
    assert github.check("step").returncode == 1


@unbuilt("T16")
def test_r66_every_failed_condition_is_named(github):
    result = github.completion(
        review("APPROVED", 1, OLD), comments=(), ci=(("completed", "failure"),)
    )
    assert result.returncode == 1
    assert_mentions(result.stderr.lower(), "head", "ci", "comment")


@unbuilt("T16")
def test_r67_the_latest_counted_review_must_approve_the_head(github):
    assert not approved(github.check("step", review("APPROVED", 1, OLD)))
    assert not approved(
        github.check("step", review("APPROVED", 1), review("DISMISSED", 2))
    )
    assert approved(
        github.check("step", review("CHANGES_REQUESTED", 1), review("APPROVED", 2))
    )


@unbuilt("T16")
def test_r67_reviews_that_only_comment_are_ignored(github):
    assert approved(
        github.check("step", review("APPROVED", 1), review("COMMENTED", 2, OLD))
    )
    assert not approved(github.check("step", review("COMMENTED", 1)))


@unbuilt("T16")
def test_r68_the_steps_approver_comes_from_roles(github):
    alices = review("APPROVED", 1, login="alice")
    assert approved(github.check("step", alices, branch="agent/9.8.7/plans"))
    assert approved(github.check("step", alices, branch="agent/uat/9.8.7/plans"))
    assert not approved(github.check("step", alices))
    dylreis = review("APPROVED", 1)
    assert not approved(github.check("step", dylreis, branch="agent/9.8.7/plans"))
    assert approved(github.check("step", dylreis, branch="agent/9.8.7/design_choices"))


@unbuilt("T16")
def test_r69_a_completion_needs_an_approver_ci_and_the_comment_first(github):
    good = review("APPROVED", 9)
    assert approved(github.completion(good))
    assert not approved(github.completion(review("APPROVED", 9, login="alice")))
    assert not approved(github.completion(good, ci=()))
    assert not approved(github.completion(good, ci=(("in_progress", None),)))
    mixed = (("completed", "success"), ("completed", "failure"))
    assert not approved(github.completion(good, ci=mixed))


@unbuilt("T16")
def test_r69_only_the_apps_earlier_comment_on_the_commit_counts(github):
    good, body = review("APPROVED", 9), ASKS["body"]
    for found in (
        (),
        (comment(body, 10),),
        (comment(body, 5, "dylrei", "User"),),
        (comment(body.replace(HEAD, OLD), 5),),
    ):
        assert not approved(github.completion(good, comments=found)), found
    earlier = comment("An earlier comment", 1)
    assert approved(github.completion(good, comments=(earlier, ASKS)))


@unbuilt("T16")
def test_r70_release_approval_uses_the_command():
    text = skill("release-approval")
    assert "scripts/check-approval completion" in text
    for old in ("pulls/<number>/reviews", "`commit_id`", "pr checks"):
        assert old not in text, old
