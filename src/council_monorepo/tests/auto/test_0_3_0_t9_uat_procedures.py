"""AUTO 0.3.0 T9: UAT procedures (R26-R29), checked by their text.

Whether the procedures work is shown by 0.3.0's Validation (0.3.0 AUTO Q13).
"""

from __future__ import annotations

import pytest
import yaml

from council_monorepo.tests.auto.completion import ROOT

SKILLS = ROOT / "council/repos/council/agent-skills"
ENOCH = ROOT / "council/repos/council/agents/enoch/PROFILE.md"

pending = pytest.mark.xfail(strict=True, reason="AUTO 0.3.0 T9 not implemented")


def skill(name: str) -> str:
    """The skill's body, lower-cased, after checking its frontmatter."""
    text = (SKILLS / name / "SKILL.md").read_text()
    assert text.startswith("---\n")
    end = text.index("\n---\n", 4)
    meta = yaml.safe_load(text[4:end])
    assert meta["name"] == name
    assert str(meta.get("description", "")).strip()
    return text[end + 5 :].lower()


def section(body: str, heading: str) -> str:
    start = body.index(f"\n## {heading.lower()}\n")
    end = body.find("\n## ", start + 1)
    return body[start : end if end != -1 else len(body)]


@pending
def test_r26_uat_setup_creates_the_trivial_release_and_branch():
    body = skill("uat-setup")
    for marker in ("999.0.0", "998.", "uatx", "agent/uat/<version>/main"):
        assert marker in body, marker


@pending
def test_r27_uat_cleanup_deletes_only_uat_branches_and_the_staging_devcontainer():
    body = skill("uat-cleanup")
    for marker in (
        "make enoch local=1",
        "agent/uat/<version>/main",
        "agent/uat/",
        "make remove index=99",
        "0.3.0",
        "state of its own",
    ):
        assert marker in body, marker


@pending
def test_r28_user_acceptance_testing_has_a_uat_isolation_section():
    text = (SKILLS / "user-acceptance-testing/SKILL.md").read_text().lower()
    body = section(text, "UAT Isolation")
    for marker in (
        "uat-setup",
        "uat-cleanup",
        "index=99",
        "devcontainer 0",
        "0.3.0",
        "uat:",
        "one-step",
        "make-release",
        "make complete-release",
        "git tag",
        "results",
    ):
        assert marker in body, marker


@pending
def test_r29_enochs_profile_names_the_uat_skills():
    text = ENOCH.read_text()
    assert "uat-setup" in text
    assert "uat-cleanup" in text


def test_r29_the_uat_form_text_is_kept():
    """Not marked xfail: the UAT-form text exists today, and MUST be kept."""
    completing = (SKILLS / "completing-a-release/SKILL.md").read_text()
    assert "\n## UAT Form\n" in completing
    making = (SKILLS / "make-release/SKILL.md").read_text().lower()
    assert "agent/uat/" in section(making, "Tagging the Release Candidate")
