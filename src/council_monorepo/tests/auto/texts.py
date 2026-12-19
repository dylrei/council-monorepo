"""Helpers for the AUTO 0.4.0 tests of documents' text."""

from __future__ import annotations

import re

import pytest
import yaml

from council_monorepo.tests.auto.completion import ROOT

COUNCIL = ROOT / "council/repos/council"
SKILLS = COUNCIL / "agent-skills"
METHODOLOGY = COUNCIL / "METHODOLOGY.md"
FRAMEWORK = COUNCIL / "FRAMEWORK.md"
ENOCH = COUNCIL / "agents/enoch/PROFILE.md"


def unbuilt(ticket: str):
    """Marks a test that fails until Implementation builds `ticket`, which removes the marker."""
    return pytest.mark.xfail(strict=True, reason=f"0.4.0 AUTO {ticket} is not built")


def rules(path) -> str:
    """A document's text before its Annotation Sections, lower-cased, on one line."""
    text = re.split(r"^## Open Questions$", path.read_text(), flags=re.MULTILINE)[0]
    return " ".join(text.lower().split())


def skill(name: str) -> str:
    path = SKILLS / name / "SKILL.md"
    meta = yaml.safe_load(path.read_text().split("\n---\n")[0].removeprefix("---\n"))
    assert meta["name"] == name
    assert str(meta.get("description", "")).strip()
    return rules(path)


def assert_mentions(text: str, *markers: str) -> None:
    missing = [marker for marker in markers if marker not in text]
    assert not missing, missing


def assert_in_order(text: str, *markers: str) -> None:
    """Every marker appears, each after the one before it."""
    position = 0
    for marker in markers:
        found = text.find(marker, position)
        assert found != -1, f"{marker!r} is missing, or out of order"
        position = found + len(marker)
