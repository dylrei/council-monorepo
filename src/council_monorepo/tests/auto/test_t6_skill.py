"""AUTO T6: Enoch's `completing-a-release` skill (R18-R19), checked by its text."""

from __future__ import annotations

import pytest
import yaml

from council_monorepo.tests.auto.completion import ROOT

pytestmark = pytest.mark.xfail(strict=True, reason="AUTO T6 not implemented")

SKILL = ROOT / "council/repos/council/agent-skills/completing-a-release/SKILL.md"
ENOCH = ROOT / "council/repos/council/agents/enoch/PROFILE.md"

# R18's steps, in order, each by a marker its description MUST contain (case-insensitive).
STEPS = [
    ".worktrees/",  # ask the Operator to create the worktree
    "validation",  # check that Validation is Accepted
    "--squash",  # squash-merge each step branch up to the Release Branch
    "release-approval",  # obtain approval
    "worktree=",  # run make complete-release TAG=<release-tag> WORKTREE=<path>
    "push",  # push the Release Branch and the tag
    "codeowner",  # merge into main once a codeowner approves
    "retarget",  # retarget open PRs to main and merge main into their heads
    "favor",  # resolve conflicts on archived step documents in main's favor
    "remove",  # ask the Operator to remove the worktree
]


def test_r18_the_skill_describes_each_step_in_order():
    text = SKILL.read_text()
    assert text.startswith("---\n")
    end = text.index("\n---\n", 4)
    meta = yaml.safe_load(text[4:end])
    assert meta["name"] == "completing-a-release"
    assert str(meta.get("description", "")).strip()

    body = text[end + 5 :].lower()
    assert "make complete-release tag=<release-tag> worktree=" in body
    assert "branches, prs, and statuses" in body
    position = -1
    for marker in STEPS:
        found = body.find(marker, position + 1)
        assert found != -1, f"{marker!r} not found after position {position}"
        position = found


def test_r19_enochs_profile_names_the_skill():
    assert "completing-a-release" in ENOCH.read_text()
