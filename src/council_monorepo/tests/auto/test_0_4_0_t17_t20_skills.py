"""AUTO 0.4.0 T17-T20: the closing, advancing, approving, and starting skills (R71-R81), by their
text. Whether the procedures work is shown by 0.4.0's Validation.
"""

from __future__ import annotations

import pytest

from council_monorepo.tests.auto.texts import (
    COUNCIL,
    ENOCH,
    METHODOLOGY,
    SKILLS,
    assert_in_order,
    assert_mentions,
    rules,
    skill,
    unbuilt,
)

CLOSES_UNDER = "agent/0.4.0/requirements"


def council_rules() -> dict[str, str]:
    """The rules of every Council skill and profile, and of the Methodology."""
    paths = [
        METHODOLOGY,
        *SKILLS.glob("*/SKILL.md"),
        *(COUNCIL / "agents").glob("*/PROFILE.md"),
    ]
    return {str(path.relative_to(COUNCIL)): rules(path) for path in paths}


@unbuilt("T17")
def test_r71_closing_a_step_does_everything_before_the_approval():
    text = skill("closing-a-step")
    assert_in_order(
        text[text.index("## steps") :],
        *("`wip`", "working copy", "council-task create", "council-task export"),
        "commit-and-push",
    )
    assert_mentions(
        text,
        *("pr description", "before the operator approves", "except in validation"),
        "--ask-operator",
        *("make-release", "make check", "make test", "enoch"),
    )


@unbuilt("T17")
def test_r72_nothing_watches_a_pr():
    commit = (SKILLS / "commit-and-push/SKILL.md").read_text()
    assert "## Watching for Approval" not in commit
    for name, text in council_rules().items():
        assert "watching for approval" not in text, name


@unbuilt("T17")
def test_r72_the_methodology_says_who_closes_a_step():
    text = rules(METHODOLOGY)
    assert_mentions(text, "closing-a-step")
    assert "wip status is set by a council agent when the document is accepted" not in (
        text
    )


@unbuilt("T17")
@pytest.mark.parametrize("name", ["closing-a-step", "commit-and-push"])
def test_r73_t17s_rules_say_which_steps_they_apply_to(name):
    assert_mentions(skill(name), CLOSES_UNDER, "verification")


@unbuilt("T19")
@pytest.mark.parametrize("name", ["approving-a-step", "make-release"])
def test_r73_t19s_rules_say_which_steps_they_apply_to(name):
    assert_mentions(skill(name), CLOSES_UNDER, "verification")
    assert_mentions(rules(METHODOLOGY), CLOSES_UNDER)


@unbuilt("T18")
def test_r74_advancing_tasks_creates_a_steps_tasks_together():
    assert_mentions(
        skill("advancing-tasks"),
        *("council-task create", "--waits-for", "--from", "each reviewer"),
        *("one author task per ticket", "final review", "closing-a-step"),
    )


@unbuilt("T18")
def test_r75_acceptance_is_signaled_only_under_its_conditions():
    assert_mentions(
        skill("advancing-tasks"),
        *("`completed`", "open question", "proposal", "make check", "make test"),
        *("what is missing", "checks again"),
    )


@unbuilt("T18")
def test_r76_enoch_keeps_no_state_file():
    assert_mentions(
        skill("advancing-tasks"), "branches, prs, statuses, and tasks", "state file"
    )


@unbuilt("T19")
def test_r77_the_approval_is_checked_before_anything_is_created():
    text = skill("approving-a-step")
    assert_in_order(
        text[text.index("## steps") :],
        *("scripts/check-approval step", "git tag -a <release-tag>-rc.<serial>"),
        *("git switch --no-track -c", "advancing-tasks"),
    )
    assert_mentions(text, "agent/uat/", "after implementation")


@unbuilt("T19")
def test_r77_on_the_uat_form_the_tag_command_is_logged():
    """Replaces 0.2.0 AUTO R13's test and half of 0.3.0 AUTO R29's, which read `make-release`."""
    text = (SKILLS / "approving-a-step/SKILL.md").read_text()
    paragraphs = [" ".join(p.split()).lower() for p in text.split("\n\n")]
    assert any("agent/uat/" in p and "log" in p and "git tag" in p for p in paragraphs)


@unbuilt("T19")
def test_r78_it_covers_every_other_outcome():
    assert_mentions(
        skill("approving-a-step"),
        *("changes were requested", "`review`", "waits for the operator"),
        *("no author", "start-release", "completing-a-release"),
    )


@unbuilt("T19")
def test_r79_start_step_is_gone():
    assert not (SKILLS / "start-step").exists()
    for name, text in council_rules().items():
        assert "start-step" not in text, name


@unbuilt("T19")
def test_r79_make_release_keeps_only_the_authors_part():
    text = skill("make-release")
    assert_mentions(text, "feature coverage", "approving-a-step")
    for old in ("git tag -a", "git push origin <release-tag>-rc"):
        assert old not in text, old


@unbuilt("T20")
def test_r80_start_release_does_everything_a_release_starts_with():
    text = skill("start-release")
    assert_in_order(
        text[text.index("## steps") :],
        *("council/artifacts/010_releases/", "description", "`wip`"),
        *("agent/<release-tag>/rc", "pr", "agent/<release-tag>/intent"),
        "advancing-tasks",
    )
    assert_mentions(text, "major release", "propose", "minor release")


@unbuilt("T20")
def test_r81_uat_setup_and_enochs_profile_use_the_new_skills():
    assert "start-release" in skill("uat-setup")
    assert_mentions(
        rules(ENOCH),
        *("start-release", "advancing-tasks", "approving-a-step"),
        *("completing-a-release", "uat-setup", "uat-cleanup"),
    )
