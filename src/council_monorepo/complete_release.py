"""Complete a Release: `python -m council_monorepo.complete_release <release-tag>`.

Run from the repository root (`make complete-release TAG=<release-tag>`). With
`--worktree <path>`, the completion's root is `<path>`, a worktree of the same repository, and
every check and action runs there (AUTO R14-R16). The completion first
runs every check (METHOD R4) and, if any fails, reports each failed check on its own line of
standard error and exits 1 without changing anything (METHOD R5).
"""

from __future__ import annotations

import re
import subprocess
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

import yaml

STEP_FOLDERS = (
    "020_intent",
    "030_design_choices",
    "040_plans",
    "050_requirements",
    "060_implementation",
    "090_verification",
    "100_validation",
)
RELEASED = Path("council/releases/released")
UAT_FORM = re.compile(r"agent/uat/[^/]+/[^/]+")


class CompletionError(Exception):
    """A failure after every check passed."""


def git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            ["git", *args], cwd=root, capture_output=True, text=True, check=False
        )
    except OSError as error:  # e.g. a --worktree path that does not exist
        return subprocess.CompletedProcess(["git", *args], 1, "", str(error))


def frontmatter(text: str) -> dict[str, str] | None:
    """The YAML frontmatter of a document, every value read as a string; None if it has none."""
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end == -1:
        return None
    data = yaml.load(text[4 : end + 1], Loader=yaml.BaseLoader)
    return data if isinstance(data, dict) else None


def status_of(path: Path) -> str | None:
    meta = frontmatter(path.read_text()) if path.is_file() else None
    return meta.get("status") if meta else None


@dataclass(frozen=True)
class Release:
    """The files and names of one Release, relative to the repository root."""

    root: Path
    tag: str
    # The current checkout, when `--worktree` makes another directory the root (AUTO R16).
    checkout: Path | None = None

    @property
    def file_name(self) -> str:
        return f"release-{self.tag.replace('.', '_')}.md"

    @property
    def working_copy(self) -> Path:
        return Path("council/artifacts/010_releases") / self.file_name

    @property
    def plan(self) -> Path:
        return Path("council/releases") / self.file_name

    @property
    def rc_branch(self) -> str:
        return f"agent/{self.tag}/rc"

    @property
    def uat_rc_branch(self) -> str:
        """The UAT form of the Release Branch (`council/ROLES.md`, "UAT Branches")."""
        return f"agent/uat/{self.tag}/rc"

    def current_branch(self) -> str:
        return git(self.root, "branch", "--show-current").stdout.strip()

    def on_uat_branch(self) -> bool:
        """Whether the branch at the completion's root is in the UAT form (AUTO R11)."""
        return UAT_FORM.fullmatch(self.current_branch()) is not None

    @property
    def tag_command(self) -> list[str]:
        return ["tag", "-a", self.tag, "-m", f"Release {self.tag}"]

    @property
    def archive(self) -> Path:
        return RELEASED / self.tag

    def archive_path(self, step_document: Path) -> Path:
        """Where the completion moves a step document (AUTO R6)."""
        return self.archive / f"{step_document.parent.name}-{step_document.name}"

    def step_documents(self) -> list[Path]:
        """`.md` files in the step folders whose frontmatter `release` is this Release's tag."""
        found = []
        for folder in STEP_FOLDERS:
            directory = self.root / "council/artifacts" / folder
            if not directory.is_dir():
                continue
            for path in sorted(directory.glob("*.md")):
                if path.name == "README.md" or path.name.startswith("."):
                    continue
                meta = frontmatter(path.read_text())
                if meta and meta.get("release") == self.tag:
                    found.append(path.relative_to(self.root))
        return found


def check_working_tree_clean(release: Release) -> str | None:
    result = git(release.root, "status", "--porcelain", "--untracked-files=all")
    if result.returncode != 0:
        return f"git status failed: {result.stderr.strip()}"
    if result.stdout.strip():
        return "the working tree has uncommitted changes"
    return None


def check_on_rc_branch(release: Release) -> str | None:
    branch = release.current_branch()
    if branch not in (release.rc_branch, release.uat_rc_branch):
        return (
            f"the current branch is {branch or '(detached HEAD)'!r}, "
            f"not {release.rc_branch!r} or {release.uat_rc_branch!r}"
        )
    return None


def check_working_copy_testing(release: Release) -> str | None:
    status = status_of(release.root / release.working_copy)
    if status != "TESTING":
        return f"{release.working_copy} has status {status}, not TESTING"
    return None


# `ACTIVE` is the pre-P8 name for `WIP`, which 0.1.0's step documents still carry (AUTO D1).
ACTIVE_STATUSES = ("WIP", "ACTIVE")


def check_step_documents_active(release: Release) -> str | None:
    not_active = [
        f"{path} ({status_of(release.root / path)})"
        for path in release.step_documents()
        if status_of(release.root / path) not in ACTIVE_STATUSES
    ]
    if not_active:
        return "not WIP or ACTIVE: " + ", ".join(not_active)
    return None


def check_tag_absent(release: Release) -> str | None:
    result = git(
        release.root, "rev-parse", "-q", "--verify", f"refs/tags/{release.tag}"
    )
    if result.returncode == 0:
        return f"the tag {release.tag!r} already exists"
    return None


def check_working_copy_exists(release: Release) -> str | None:
    if not (release.root / release.working_copy).is_file():
        return f"{release.working_copy} does not exist"
    return None


def check_plan_exists(release: Release) -> str | None:
    if not (release.root / release.plan).is_file():
        return f"{release.plan} does not exist"
    return None


def check_archive_absent(release: Release) -> str | None:
    existing = [
        str(archived)
        for archived in map(release.archive_path, release.step_documents())
        if (release.root / archived).exists()
    ]
    if existing:
        return "already exists: " + ", ".join(existing)
    return None


CHECKS: list[tuple[str, Callable[[Release], str | None]]] = [
    ("working-tree-clean", check_working_tree_clean),
    ("on-rc-branch", check_on_rc_branch),
    ("working-copy-testing", check_working_copy_testing),
    ("step-documents-active", check_step_documents_active),
    ("tag-absent", check_tag_absent),
    ("working-copy-exists", check_working_copy_exists),
    ("plan-exists", check_plan_exists),
    ("archive-absent", check_archive_absent),
]


def common_dir(directory: Path) -> Path | None:
    """`git rev-parse --git-common-dir` in `directory`, as an absolute path; None if not git."""
    result = git(directory, "rev-parse", "--git-common-dir")
    if result.returncode != 0:
        return None
    return (directory / result.stdout.strip()).resolve()


def top_level(directory: Path) -> Path | None:
    result = git(directory, "rev-parse", "--show-toplevel")
    return Path(result.stdout.strip()).resolve() if result.returncode == 0 else None


def check_worktree_of_this_repository(release: Release) -> str | None:
    assert release.checkout is not None
    ours = common_dir(release.checkout)
    if ours is None:
        return (
            f"the current directory {str(release.checkout)!r} is not a git repository"
        )
    theirs = common_dir(release.root)
    if theirs is None:
        return f"{str(release.root)!r} is not a git repository"
    if theirs != ours:
        return (
            f"{str(release.root)!r} is a worktree of {str(theirs)!r}, not {str(ours)!r}"
        )
    if top_level(release.root) != release.root.resolve():
        return f"{str(release.root)!r} is not the top level of a worktree"
    return None


def failed_checks(release: Release) -> list[str]:
    """One line per failed check, in METHOD R4's order: `<check-name>: <detail>`.

    With `--worktree`, `worktree-of-this-repository` is checked last (AUTO R16).
    """
    checks = list(CHECKS)
    if release.checkout is not None:
        checks.append(
            ("worktree-of-this-repository", check_worktree_of_this_repository)
        )
    failures = []
    for name, check in checks:
        detail = check(release)
        if detail is not None:
            failures.append(f"{name}: {detail}")
    return failures


STATUS_LINE = re.compile(r"^(status:[ \t]*)[^\s#]+", re.MULTILINE)


def with_status(text: str, status: str) -> str:
    """`text` with only the value of its frontmatter `status` changed (METHOD R9)."""
    end = text.find("\n---\n", 4) if text.startswith("---\n") else -1
    if end == -1:
        raise CompletionError("the document has no frontmatter")
    head, count = STATUS_LINE.subn(rf"\g<1>{status}", text[:end], count=1)
    if count != 1:
        raise CompletionError("the frontmatter has no status")
    return head + text[end:]


def run_git(root: Path, *args: str) -> str:
    result = git(root, *args)
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        raise CompletionError(f"git {' '.join(args)} failed: {detail}")
    return result.stdout.strip()


def complete(release: Release) -> bool:
    """Set the statuses, archive, write back the plan, commit once, and tag; or restore and raise.

    On a UAT-form branch the tag is not created (AUTO R11). Returns whether it tagged. Nothing is
    pushed and no remote is contacted (METHOD R11).
    """
    root = release.root
    tagging = not release.on_uat_branch()
    working_copy_text = (root / release.working_copy).read_text()
    released = with_status(working_copy_text, "RELEASED")
    changes: dict[Path, str] = {release.working_copy: released, release.plan: released}
    step_documents = release.step_documents()
    for path in step_documents:
        changes[path] = with_status((root / path).read_text(), "COMPLETED")

    original_head = run_git(root, "rev-parse", "HEAD")
    originals = {path: (root / path).read_bytes() for path in changes}
    paths = [str(path) for path in changes]
    # The archive directories that do not exist yet, outermost first: a restore removes them.
    created_dirs = [
        directory
        for directory in (RELEASED, release.archive)
        if not (root / directory).exists()
    ]
    moved: list[Path] = []
    try:
        for path, text in changes.items():
            (root / path).write_text(text)
        run_git(root, "add", "--", *paths)
        (root / release.archive).mkdir(parents=True, exist_ok=True)
        for path in step_documents:
            archived = release.archive_path(path)
            run_git(root, "mv", "--", str(path), str(archived))
            moved.append(archived)
        run_git(root, "commit", "-q", "-m", f"Complete Release {release.tag}")
        if tagging:
            run_git(root, *release.tag_command)
    except (
        BaseException
    ) as error:  # including Ctrl-C: never leave the repository half-changed
        if tagging and tag_written(release, original_head):
            # The last action finished before the interruption: the Release is complete, and
            # resetting the branch would strand a tag that is never moved or deleted.
            return True
        problems = restore(root, original_head, originals, moved, created_dirs)
        if problems:
            raise CompletionError(
                f"{error}; restore also failed, repair by hand: {'; '.join(problems)}"
            ) from error
        if isinstance(error, CompletionError) or not isinstance(error, Exception):
            raise
        raise CompletionError(f"{type(error).__name__}: {error}") from error
    return tagging


def tag_written(release: Release, original_head: str) -> bool:
    """Whether the Release's tag exists and points at a completion commit made after
    `original_head` (so the commit and the tag are both done)."""
    head = git(release.root, "rev-parse", "HEAD").stdout.strip()
    tagged = git(
        release.root, "rev-parse", "-q", "--verify", f"{release.tag}^{{commit}}"
    )
    return (
        tagged.returncode == 0
        and head != original_head
        and tagged.stdout.strip() == head
    )


def restore(
    root: Path,
    original_head: str,
    originals: dict[Path, bytes],
    moved: Sequence[Path] = (),
    created_dirs: Sequence[Path] = (),
) -> list[str]:
    """Put HEAD, the index, and the files back as they were before the completion (METHOD R12).

    Archived step documents (`moved`) are removed and the archive directories the completion
    created (`created_dirs`, outermost first) are deleted (AUTO R9). Returns what could not be
    restored, if anything.
    """
    problems = []
    if git(root, "rev-parse", "HEAD").stdout.strip() != original_head:
        result = git(root, "reset", "-q", "--soft", original_head)
        if result.returncode != 0:
            problems.append(
                f"HEAD not reset to {original_head}: {result.stderr.strip()}"
            )
    index_paths = [str(path) for path in [*originals, *moved]]
    result = git(root, "reset", "-q", "--", *index_paths)
    if result.returncode != 0:
        problems.append(f"index not reset: {result.stderr.strip()}")
    for path, data in originals.items():
        try:
            (root / path).write_bytes(data)
        except OSError as error:
            problems.append(f"{path} not restored: {error}")
    for path in moved:
        try:
            (root / path).unlink(missing_ok=True)
        except OSError as error:
            problems.append(f"{path} not removed: {error}")
    for directory in reversed(created_dirs):
        try:
            if (root / directory).exists():
                (root / directory).rmdir()
        except OSError as error:
            problems.append(f"{directory} not removed: {error}")
    return problems


USAGE = "usage: python -m council_monorepo.complete_release <release-tag> [--worktree <path>]"


def parse(args: list[str]) -> Release | None:
    """The Release to complete, rooted at `--worktree` when given (AUTO R14); None if misused."""
    if len(args) == 1 and args[0]:
        return Release(Path.cwd(), args[0])
    if len(args) == 3 and args[0] and args[1] == "--worktree" and args[2]:
        checkout = Path.cwd()
        return Release((checkout / args[2]).absolute(), args[0], checkout=checkout)
    return None


def main(argv: list[str] | None = None) -> int:
    release = parse(sys.argv[1:] if argv is None else argv)
    if release is None:
        print(USAGE, file=sys.stderr)
        return 2

    failures = failed_checks(release)
    if failures:
        for line in failures:
            print(line, file=sys.stderr)
        return 1

    try:
        tagged = complete(release)
    except CompletionError as error:
        print(f"completion failed: {error}", file=sys.stderr)
        return 2
    if tagged:
        print(f"Completed Release {release.tag}: committed and tagged {release.tag}.")
    else:
        print(f'would run: git tag -a {release.tag} -m "Release {release.tag}"')
        print(
            f"Completed Release {release.tag}: committed; not tagged on the UAT-form "
            f"branch {release.current_branch()!r}."
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
