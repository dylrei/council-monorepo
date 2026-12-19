"""AUTO 0.4.0 T13 and T14: the `agent-tasking` skill and the first test case (R60-R62), by their
text. The test case itself is verified by live check LC8 (`050_requirements/0_4_0-AUTO.md`).
"""

from __future__ import annotations

from council_monorepo.tests.auto.texts import (
    FRAMEWORK,
    METHODOLOGY,
    SKILLS,
    assert_mentions,
    rules,
    skill,
    unbuilt,
)

COMMANDS = (
    *("create", "list", "show", "ask", "propose", "answer", "status", "wait", "hold"),
    *("release", "export"),
)


@unbuilt("T13")
def test_r60_the_skill_covers_every_command_and_the_workflow():
    text = skill("agent-tasking")
    assert_mentions(text, *(f"council-task {command}" for command in COMMANDS))
    assert_mentions(
        text,
        *("`draft`", "`review`", "`wip`", "`completed`", "--operator", "grants no"),
        *("dispatch started", "--of operator", "make <agent> task="),
        *("no longer needed", "terminal session"),
    )


@unbuilt("T13")
def test_r60_every_agent_is_required_to_use_it():
    path = "council/repos/council/agent-skills/agent-tasking/skill.md"
    assert path in rules(SKILLS / "REQUIRED.md")


@unbuilt("T13")
def test_r61_the_rules_no_longer_say_that_tasks_do_not_exist():
    for path in (FRAMEWORK, METHODOLOGY):
        text = rules(path)
        assert "council-task" in text
        for old in ("there are no tasks", "neither exists", "release 0.4.0 builds"):
            assert old not in text, (path.name, old)


@unbuilt("T14")
def test_r62_the_methodology_numbers_minor_releases_as_auto_does():
    text = rules(METHODOLOGY)
    assert "(x-1).y.0" in text
    assert "minor (x.y.0)" not in text
