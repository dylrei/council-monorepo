"""METHOD T1: Release Approval section (R1-R2). These tests read the Council repository's files."""

from __future__ import annotations

from pathlib import Path

import pytest

NOT_IMPLEMENTED = pytest.mark.xfail(
    strict=True, reason="METHOD T1 not implemented yet (Requirements step)"
)

ROOT = Path(__file__).resolve().parents[4]
METHODOLOGY = ROOT / "council/repos/council/METHODOLOGY.md"
RELEASE_TEMPLATE = ROOT / "council/releases/.template.md"
WORKING_COPY_0_1_0 = ROOT / "council/artifacts/010_releases/release-0_1_0.md"


def h2_headings(path: Path) -> list[str]:
    return [
        line[3:].strip()
        for line in path.read_text().splitlines()
        if line.startswith("## ")
    ]


@NOT_IMPLEMENTED
def test_r1_methodology_lists_release_approval_after_validation():
    lines = METHODOLOGY.read_text().splitlines()
    start = next(
        i
        for i, line in enumerate(lines)
        if "Release documents contain several blank" in line
    )
    items = []
    for line in lines[start + 1 :]:
        if line.startswith("- "):
            items.append(line[2:].strip())
        elif items and line.strip():
            break

    assert "Release Approval" in items
    assert items.index("Release Approval") == items.index("Validation") + 1


@pytest.mark.parametrize(
    "path",
    [
        pytest.param(RELEASE_TEMPLATE, marks=NOT_IMPLEMENTED),
        WORKING_COPY_0_1_0,
    ],
    ids=["template", "working-copy-0.1.0"],
)
def test_r2_release_approval_section_follows_validation(path):
    headings = h2_headings(path)

    assert "Release Approval" in headings
    assert headings.index("Release Approval") == headings.index("Validation") + 1
    assert headings.index("Release Approval") < headings.index("Open Questions")
