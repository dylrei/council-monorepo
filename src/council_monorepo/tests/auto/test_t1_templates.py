"""AUTO T1: Verification and Validation templates (R1-R3)."""

from __future__ import annotations

import pytest
import yaml

from council_monorepo.tests.auto.completion import ROOT
from council_monorepo.tests.scripts.frontmatter import validate

pytestmark = pytest.mark.xfail(strict=True, reason="AUTO T1 not implemented")

VERIFICATION = "council/artifacts/090_verification/.template.md"
VALIDATION = "council/artifacts/100_validation/.template.md"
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


def test_r2_validation_template():
    meta, lines, body = parts(VALIDATION)

    assert meta["name"] == "<release-tag-with-underscores>"
    assert meta["status"] == "REVIEW"
    assert "project" not in meta
    assert meta["release"] == "<release-tag>"
    assert str(meta.get("description", "")).strip()
    assert title(lines) == "# Validation for Release <release-tag>"
    assert h2s(lines) == [
        "Context",
        "Test Plan",
        "Environment",
        "Script",
        "Results",
        *ANNOTATION,
    ]
    assert "| Step | Result | Observed | Operator | Time |" in section(body, "Results")


@pytest.mark.parametrize(
    ("template", "copy"),
    [
        (VERIFICATION, "council/artifacts/090_verification/9_8_7-ABC.md"),
        (VALIDATION, "council/artifacts/100_validation/9_8_7.md"),
    ],
)
def test_r3_filled_in_copies_pass_the_frontmatter_validation(tmp_path, template, copy):
    text = (ROOT / template).read_text()
    for placeholder, value in PLACEHOLDERS.items():
        text = text.replace(placeholder, value)
    target = tmp_path / copy
    target.parent.mkdir(parents=True)
    target.write_text(text)

    assert validate(tmp_path) == []
    end = text.index("\n---\n", 4)
    assert yaml.safe_load(text[4:end])["name"] == target.stem
