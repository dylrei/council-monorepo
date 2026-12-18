"""AUTO T1: Verification and Validation templates (R1-R3).

0.2.0 AUTO R2 and R3's Validation case moved to `test_0_3_0_t1_validation_names.py`, where 0.3.0
AUTO R1 and R2 replace them for the `-validation` name (0.3.0 AUTO Q2).
"""

from __future__ import annotations

import yaml

from council_monorepo.tests.auto.completion import ROOT
from council_monorepo.tests.scripts.frontmatter import validate

VERIFICATION = "council/artifacts/090_verification/.template.md"
ANNOTATION = ["Open Questions", "Proposals", "Discussion", "Future"]
PLACEHOLDERS = {
    "<release-tag-with-underscores>": "9_8_7",
    "<release-tag>": "9.8.7",
    "<project-code>": "ABC",
}


def parts(relative: str) -> tuple[dict, list[str], str]:
    """The template's frontmatter, its body lines, and its body text."""
    text = (ROOT / relative).read_text()
    assert text.startswith("---\n"), relative
    end = text.index("\n---\n", 4)
    meta = yaml.safe_load(text[4:end])
    body = text[end + 5 :]
    return meta, body.splitlines(), body


def title(lines: list[str]) -> str:
    return next(line for line in lines if line.startswith("# "))


def h2s(lines: list[str]) -> list[str]:
    return [line[3:].strip() for line in lines if line.startswith("## ")]


def section(body: str, heading: str) -> str:
    start = body.index(f"\n## {heading}\n")
    end = body.find("\n## ", start + 1)
    return body[start : end if end != -1 else len(body)]


def test_r1_verification_template():
    meta, lines, body = parts(VERIFICATION)

    assert meta["name"] == "<release-tag-with-underscores>-<project-code>"
    assert meta["status"] == "REVIEW"
    assert meta["project"] == "<project-code>"
    assert meta["release"] == "<release-tag>"
    assert str(meta.get("description", "")).strip()
    assert title(lines) == "# Verification for <project-code> in <release-tag>"
    assert h2s(lines) == ["Context", "Conformance", "Completion Criteria", *ANNOTATION]
    assert "| Design Choice | Reviewer | Conforms | Evidence |" in section(
        body, "Conformance"
    )
    assert "| Criterion | Reviewer | Met | Evidence |" in section(
        body, "Completion Criteria"
    )


def test_r3_filled_in_copies_pass_the_frontmatter_validation(tmp_path):
    copy = "council/artifacts/090_verification/9_8_7-ABC.md"
    text = (ROOT / VERIFICATION).read_text()
    for placeholder, value in PLACEHOLDERS.items():
        text = text.replace(placeholder, value)
    target = tmp_path / copy
    target.parent.mkdir(parents=True)
    target.write_text(text)

    assert validate(tmp_path) == []
    end = text.index("\n---\n", 4)
    assert yaml.safe_load(text[4:end])["name"] == target.stem
