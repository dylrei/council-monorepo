"""AUTO 0.3.0 T1: Validation document names (R1-R3).

R1 and R2 replace 0.2.0 AUTO R2 and R3's Validation case, moved here from `test_t1_templates.py`
(0.3.0 AUTO Q2).
"""

from __future__ import annotations

import pytest
import yaml

from council_monorepo.tests.auto.completion import ROOT
from council_monorepo.tests.auto.test_t1_templates import (
    ANNOTATION,
    PLACEHOLDERS,
    h2s,
    parts,
    section,
    title,
)
from council_monorepo.tests.scripts.frontmatter import validate

VALIDATION = "council/artifacts/100_validation/.template.md"
VALIDATION_DIR = ROOT / "council/artifacts/100_validation"
KEEP_THEIR_NAMES = {".template.md", "README.md", "0_1_0.md", "0_2_0.md"}

pending = pytest.mark.xfail(strict=True, reason="AUTO 0.3.0 T1 not implemented")


@pending
def test_r1_validation_template_uses_the_validation_suffix():
    text = (ROOT / VALIDATION).read_text()
    frontmatter = text[4 : text.index("\n---\n", 4)]
    assert "name: <release-tag-with-underscores>-validation" in frontmatter.splitlines()

    meta, lines, body = parts(VALIDATION)
    assert meta["name"] == "<release-tag-with-underscores>-validation"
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


@pending
def test_r2_filled_in_copy_passes_the_frontmatter_validation(tmp_path):
    text = (ROOT / VALIDATION).read_text()
    for placeholder, value in PLACEHOLDERS.items():
        text = text.replace(placeholder, value)
    target = tmp_path / "council/artifacts/100_validation/9_8_7-validation.md"
    target.parent.mkdir(parents=True)
    target.write_text(text)

    assert validate(tmp_path) == []
    name = yaml.safe_load(text[4 : text.index("\n---\n", 4)])["name"]
    assert name == "9_8_7-validation"
    assert name == target.stem


def test_r3_validation_documents_are_named_with_the_suffix():
    """Not marked xfail: it passes while no such document exists, and MUST keep passing once
    0.3.0's own (`0_3_0-validation.md`) does (0.3.0 AUTO Q4)."""
    for path in sorted(VALIDATION_DIR.iterdir()):
        if path.suffix != ".md" or path.name in KEEP_THEIR_NAMES:
            continue
        text = path.read_text()
        meta = yaml.safe_load(text[4 : text.index("\n---\n", 4)])
        expected = f"{str(meta['release']).replace('.', '_')}-validation"
        assert isinstance(meta["name"], str), path.name
        assert meta["name"] == expected, path.name
        assert path.name == f"{expected}.md"
