"""AUTO T6: Enoch's `completing-a-release` skill (R18-R19), checked by its text."""

from __future__ import annotations

import re

import yaml

from council_monorepo.tests.auto.completion import ROOT

SKILL = ROOT / "council/repos/council/agent-skills/completing-a-release/SKILL.md"
ENOCH = ROOT / "council/repos/council/agents/enoch/PROFILE.md"

# The Procedure's numbered steps, in order (R18, as AUTO P74, P76, and P77 changed it), each by the
# markers its text MUST contain (case-insensitive).
STEPS = [
    (".worktrees/", "git worktree add"),  # create the worktree
    ("validation", "codeowner"),  # check that Validation is Accepted
    ("--squash",),  # squash-merge each step branch up to the Release Branch
    ("release approval", "`rc` pr"),  # say that approval is given on the rc PR
    ("council-task export", "0.4.0"),  # export Tasks, once Release 0.4.0 has built it
    ("make complete-release tag=<release-tag> worktree=", "stay local"),
    ("check`", "test`", "git push origin agent/<release-tag>/rc"),  # and no tag
    ("release-approval", "exact head commit"),  # obtain approval on the rc PR
    ("git push origin <release-tag>", "approved commit"),  # push the tag
    ("--merge", "--match-head-commit"),  # merge into the parent
    ("retarget", "favor"),  # retarget open PRs; resolve conflicts in main's favor
    ("git worktree remove",),  # remove the worktree
]
COMPLETION, PUSH_BRANCH, APPROVAL, PUSH_TAG, MERGE = 5, 6, 7, 8, 9


def skill_body() -> str:
    text = SKILL.read_text()
    assert text.startswith("---\n")
    end = text.index("\n---\n", 4)
    meta = yaml.safe_load(text[4:end])
    assert meta["name"] == "completing-a-release"
    assert str(meta.get("description", "")).strip()
    return text[end + 5 :].lower()


def section(heading: str) -> str:
    """One H2 section of the skill, lower-cased."""
    body = skill_body()
    start = body.index(f"\n## {heading.lower()}\n")
    end = body.find("\n## ", start + 1)
    return body[start : end if end != -1 else len(body)]


def procedure_steps() -> list[str]:
    parts = re.split(r"^(\d+)\. ", section("Procedure"), flags=re.MULTILINE)
    assert [int(n) for n in parts[1::2]] == list(range(1, len(parts) // 2 + 1))
    return [" ".join(step.split()) for step in parts[2::2]]


def test_r18_the_skill_describes_each_step_in_order():
    assert "branches, prs, and statuses" in " ".join(skill_body().split())
    steps = procedure_steps()
    assert len(steps) == len(STEPS)
    for number, (step, markers) in enumerate(zip(steps, STEPS, strict=True), 1):
        for marker in markers:
            assert marker in step, f"step {number} does not contain {marker!r}"


def test_p74_nothing_is_tagged_on_origin_or_merged_before_the_approval():
    steps = procedure_steps()
    assert COMPLETION < PUSH_BRANCH < APPROVAL < PUSH_TAG < MERGE
    for step in steps[: APPROVAL + 1]:
        assert "git push origin <release-tag>" not in step
        assert "pr merge" not in step
    assert "must not push the tag" in steps[PUSH_BRANCH]


def test_p74_the_skill_covers_refusal_and_requested_changes():
    text = " ".join(section("Refusal or Requested Changes").split())
    for marker in ("git revert", "`testing`", "`review`", "git tag -d <release-tag>"):
        assert marker in text, marker
    assert "must not move or delete a tag" in text


def test_r19_enochs_profile_names_the_skill():
    assert "completing-a-release" in ENOCH.read_text()
