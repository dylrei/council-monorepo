"""Helpers for the AUTO completion tests (Release 0.2.0), built on the METHOD test repository.

The completion tests run against temporary repositories, never against the Council repository.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from council_monorepo.tests.method.release_repo import GIT_ENV, STEP_DOCUMENTS, TAG

ROOT = Path(__file__).resolve().parents[4]
MAKEFILE = ROOT / "Makefile"
CHECK_NAMES = [
    "working-tree-clean",
    "on-rc-branch",
    "working-copy-testing",
    "step-documents-active",
    "tag-absent",
    "working-copy-exists",
    "plan-exists",
    "archive-absent",
    "worktree-of-this-repository",
]


def archive_path(step_document: str, tag: str = TAG) -> str:
    """Where `AUTO R6` archives a step document."""
    path = Path(step_document)
    return f"council/releases/released/{tag}/{path.parent.name}-{path.name}"


ARCHIVES = [archive_path(path) for path in STEP_DOCUMENTS]


def run_completion(
    cwd: Path, *args: str, env: dict | None = None
) -> subprocess.CompletedProcess:
    """Run `python -m council_monorepo.complete_release <args>` from `cwd`."""
    result = subprocess.run(
        [sys.executable, "-m", "council_monorepo.complete_release", *args],
        cwd=cwd,
        env=env or GIT_ENV,
        capture_output=True,
        text=True,
        check=False,
    )
    assert "No module named council_monorepo.complete_release" not in result.stderr
    return result


def make(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["make", "-f", str(MAKEFILE), *args],
        cwd=cwd,
        env=GIT_ENV,
        capture_output=True,
        text=True,
        check=False,
    )


def failure_lines(stderr: str) -> list[str]:
    """The failed-check lines on standard error (`METHOD R5`), in the order reported."""
    return [
        line
        for line in stderr.splitlines()
        if line.partition(": ")[0] in CHECK_NAMES and ": " in line
    ]


def failed_names(stderr: str) -> list[str]:
    return [line.partition(": ")[0] for line in failure_lines(stderr)]


def set_status(repo, relative: str, old: str, new: str) -> None:
    text = repo.read(relative)
    assert f"\nstatus: {old}\n" in text, relative
    repo.write(relative, text.replace(f"\nstatus: {old}\n", f"\nstatus: {new}\n", 1))


def with_status(text: str, old: str, new: str) -> str:
    line = f"\nstatus: {old}\n"
    assert line in text
    return text.replace(line, f"\nstatus: {new}\n", 1)


def snapshot_without_tags(repo) -> dict:
    snapshot = repo.snapshot()
    del snapshot["tags"]
    return snapshot


def release_repo(parent: Path):
    """`build_release_repo` under `parent`, which is created if needed (for several per test)."""
    from council_monorepo.tests.method.release_repo import build_release_repo

    parent.mkdir(parents=True, exist_ok=True)
    return build_release_repo(parent)
