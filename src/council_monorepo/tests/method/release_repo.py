"""A temporary git repository holding a Release ready for completion, for the METHOD tests.

The completion tests run against this repository, never against the Council repository.
"""

from __future__ import annotations

import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

TAG = "9.8.7"
RC_BRANCH = f"agent/{TAG}/rc"
WORKING_COPY = "council/artifacts/010_releases/release-9_8_7.md"
PLAN = "council/releases/release-9_8_7.md"

STEP_FOLDERS = [
    "020_intent",
    "030_design_choices",
    "040_plans",
    "050_requirements",
    "060_implementation",
    "090_verification",
    "100_validation",
]
STEP_DOCUMENTS = [f"council/artifacts/{folder}/9_8_7-ABC.md" for folder in STEP_FOLDERS]

# Files in the step folders that are not step documents of the Release: they MUST NOT change.
NOT_STEP_DOCUMENTS = {
    "council/artifacts/020_intent/1_0_0-ABC.md": ("1.0.0", "ACTIVE"),
    "council/artifacts/050_requirements/.template.md": ("9.8.7", "REVIEW"),
    "council/artifacts/020_intent/notes.md": (None, "REVIEW"),
}
READMES = [f"council/artifacts/{folder}/README.md" for folder in STEP_FOLDERS]

# Keep git deterministic: no system or global config (hooks, signing, identity).
GIT_ENV = {
    **os.environ,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_AUTHOR_NAME": "Test",
    "GIT_AUTHOR_EMAIL": "test@example.invalid",
    "GIT_COMMITTER_NAME": "Test",
    "GIT_COMMITTER_EMAIL": "test@example.invalid",
}


def step_document(name: str, release: str | None, status: str) -> str:
    release_line = f"release: {release}\n" if release is not None else ""
    return (
        "---\n"
        f"name: {name}\n"
        f"status: {status}\n"
        "project: ABC\n"
        f"{release_line}"
        "description: >-\n"
        "  A document in the temporary repository\n"
        "---\n"
        f"# {name}\n\n"
        "## Context\n"
        "Body text that mentions `status: ACTIVE` MUST NOT change.\n\n"
        "## Open Questions\n\n## Proposals\n\n## Discussion\n\n## Future\n"
    )


WORKING_COPY_TEXT = (
    "---\n"
    "name: release-9_8_7\n"
    f"tag: {TAG}\n"
    "status: TESTING\n"
    "description: >-\n"
    "  The working copy for Release 9.8.7\n"
    "---\n\n"
    "# Release 9.8.7\n\n"
    "## Goals\n1. Test the completion.\n\n"
    "## Validation\nValidated.\n\n"
    "## Release Approval\nApproved by @operator; body text `status: TESTING` stays.\n\n"
    "## Open Questions\n\n## Proposals\n\n## Discussion\n\n## Future\n"
)

PLAN_TEXT = (
    "---\n"
    "name: release-9_8_7\n"
    f"tag: {TAG}\n"
    "status: WIP\n"
    "description: >-\n"
    "  The plan file for Release 9.8.7\n"
    "---\n\n"
    "# Release 9.8.7\n\n## Goals\n1. Test the completion.\n"
)


def git(repo: Path, *args: str, check: bool = True) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=repo,
        env=GIT_ENV,
        capture_output=True,
        text=True,
        check=check,
    )
    return result.stdout.strip()


@dataclass
class ReleaseRepo:
    root: Path
    origin: Path

    def path(self, relative: str) -> Path:
        return self.root / relative

    def read(self, relative: str) -> str:
        return self.path(relative).read_text()

    def write(self, relative: str, text: str) -> None:
        path = self.path(relative)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def git(self, *args: str, check: bool = True) -> str:
        return git(self.root, *args, check=check)

    def commit_all(self, message: str) -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def snapshot(self) -> dict:
        """Everything the completion could change: files, index, branch, commits, and tags."""
        files = {
            str(path.relative_to(self.root)): path.read_bytes()
            for path in sorted(self.root.rglob("*"))
            if path.is_file() and ".git" not in path.relative_to(self.root).parts
        }
        return {
            "files": files,
            "index": self.git("ls-files", "--stage"),
            "status": self.git("status", "--porcelain", "--untracked-files=all"),
            "branch": self.git("branch", "--show-current"),
            "head": self.git("rev-parse", "HEAD"),
            "tags": self.git("tag", "--list"),
        }

    def complete(self, tag: str = TAG) -> subprocess.CompletedProcess:
        """Run the completion command (`METHOD R3`) from the repository root."""
        result = subprocess.run(
            [sys.executable, "-m", "council_monorepo.complete_release", tag],
            cwd=self.root,
            env=GIT_ENV,
            capture_output=True,
            text=True,
            check=False,
        )
        # Until Implementation, the module does not exist; that MUST NOT look like a refusal.
        assert "No module named council_monorepo.complete_release" not in result.stderr
        return result


def build_release_repo(tmp_path: Path) -> ReleaseRepo:
    """A repository on `agent/9.8.7/rc` where every completion check passes."""
    root = tmp_path / "repo"
    origin = tmp_path / "origin.git"
    root.mkdir()
    git(tmp_path, "init", "-q", "--bare", str(origin))
    git(root, "init", "-q", "-b", RC_BRANCH)
    repo = ReleaseRepo(root, origin)

    repo.write(WORKING_COPY, WORKING_COPY_TEXT)
    repo.write(PLAN, PLAN_TEXT)
    for relative in STEP_DOCUMENTS:
        repo.write(relative, step_document(Path(relative).stem, TAG, "ACTIVE"))
    for relative, (release, status) in NOT_STEP_DOCUMENTS.items():
        repo.write(relative, step_document(Path(relative).stem, release, status))
    for relative in READMES:
        repo.write(relative, "# Step folder\n")

    repo.commit_all("Release 9.8.7 ready for completion")
    repo.git("remote", "add", "origin", str(origin))
    return repo
