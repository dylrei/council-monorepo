"""Validate YAML frontmatter in Council Markdown files."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import yaml

from council_monorepo.council_task_store import BRANCH as BRANCH_RE

SKILLS_DIR = Path("council/repos/council/agent-skills")
AGENTS_DIR = Path("council/repos/council/agents")
# `.worktrees/` holds other branches' worktrees (AUTO D2), which are validated on their own branch.
SKIP_DIRS = {
    ".git",
    ".venv",
    ".idea",
    "node_modules",
    ".pytest_cache",
    ".ruff_cache",
    ".worktrees",
    ".uv-cache",
}
EXTERNAL_DIR = Path("council/repos/external")
FRONTMATTER_RE = re.compile(r"---\n(.*?)\n---(?:\n|$)", re.DOTALL)
NAME_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
HANDLE_RE = re.compile(r"@[A-Za-z0-9_]+")
PROFILE_KEYS = ("name", "display-name", "version")
STATUSES = ("DRAFT", "REVIEW", "ACTIVE", "AGENT-IGNORE")
RELEASE_STATUSES = ("DRAFT", "REVIEW", "WIP", "TESTING", "RELEASED", "AGENT-IGNORE")
STEP_STATUSES = ("DRAFT", "REVIEW", "WIP", "COMPLETED", "AGENT-IGNORE")
RELEASE_DIRS = (Path("council/releases"), Path("council/artifacts/010_releases"))
RELEASED_DIR = Path("council/releases/released")
TASKS_DIR = Path("council/artifacts/000_tasks")
STEP_DIRS = tuple(
    Path("council/artifacts") / name
    for name in (
        "020_intent",
        "030_design_choices",
        "040_plans",
        "050_requirements",
        "060_implementation",
        "090_verification",
        "100_validation",
    )
)


class FrontmatterError(Exception):
    """Raised when a file's frontmatter is present but malformed."""


def read_frontmatter(path: Path) -> dict | None:
    """Return a file's frontmatter as a dict, or None if it has none."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return None
    match = FRONTMATTER_RE.match(text)
    if match is None:
        raise FrontmatterError("frontmatter is not closed with '---'")
    try:
        data = yaml.safe_load(match.group(1))
    except yaml.YAMLError as exc:
        raise FrontmatterError(f"invalid YAML: {exc}") from exc
    if not isinstance(data, dict):
        raise FrontmatterError("frontmatter is not a YAML mapping")
    return data


def allowed_statuses(rel: Path) -> tuple[str, ...]:
    """Return the statuses FRAMEWORK.md "Status" allows for a file's location."""
    if RELEASED_DIR in rel.parents or TASKS_DIR in rel.parents:
        return STEP_STATUSES
    if any(d in rel.parents for d in RELEASE_DIRS):
        return RELEASE_STATUSES
    if any(d in rel.parents for d in STEP_DIRS):
        return STEP_STATUSES
    return STATUSES


def check_status(rel: Path, data: dict) -> list[str]:
    """Apply FRAMEWORK.md "Status" rules to one file's frontmatter."""
    allowed = allowed_statuses(rel)
    status = data.get("status")
    if status is None:
        return [f"{rel}: missing `status` (one of {', '.join(allowed)})"]
    if status not in allowed:
        return [f"{rel}: `status` is {status!r}, must be one of {', '.join(allowed)}"]
    return []


def check_skill(rel: Path, data: dict) -> list[str]:
    """Apply FRAMEWORK.md "Agent Skills" rules to one SKILL.md."""
    errors = []
    name = data.get("name")
    if not isinstance(name, str) or not NAME_RE.fullmatch(name):
        errors.append(f"{rel}: `name` must be lowercase with hyphens, got {name!r}")
    elif name != rel.parent.name:
        errors.append(
            f"{rel}: `name` is {name!r} but the directory is {rel.parent.name!r}"
        )
    description = data.get("description")
    if not isinstance(description, str) or not description.strip():
        errors.append(f"{rel}: missing or empty `description`")
    return errors


def check_profile(rel: Path, data: dict) -> list[str]:
    """Check the keys council-identity uses to build the Agent Identifier."""
    missing = [key for key in PROFILE_KEYS if not data.get(key)]
    if missing:
        return [f"{rel}: missing {', '.join(missing)}"]
    errors = []
    if data["name"] != rel.parent.name:
        errors.append(
            f"{rel}: `name` is {data['name']!r} but the directory is {rel.parent.name!r}"
        )
    return errors


def agent_names(root: Path) -> set[str]:
    """Return the names of the agents that have a PROFILE.md."""
    return {path.parent.name for path in (root / AGENTS_DIR).glob("*/PROFILE.md")}


def check_owner(rel: Path, data: dict, agents: set[str]) -> list[str]:
    """Apply FRAMEWORK.md "Frontmatter" rules to `owner`, `author`, and `reviewers`."""
    known = ", ".join(sorted(agents)) or "none"
    if "owner" not in data:
        return [
            f"{rel}: `{key}` is only allowed on a file with an `owner`"
            for key in ("author", "reviewers")
            if key in data
        ]
    errors = []
    owner = data["owner"]
    is_handle = isinstance(owner, str) and HANDLE_RE.fullmatch(owner)
    if not is_handle and (not isinstance(owner, str) or owner not in agents):
        errors.append(
            f"{rel}: `owner` is {owner!r}, must name an agent profile (known: {known}) "
            "or be an Operator Handle"
        )
    if "author" in data:
        author = data["author"]
        if not isinstance(author, str) or author not in agents:
            errors.append(
                f"{rel}: `author` is {author!r}, must name an agent profile (known: {known})"
            )
    if "reviewers" in data:
        reviewers = data["reviewers"]
        if not isinstance(reviewers, list) or not all(
            isinstance(r, str) and r in agents for r in reviewers
        ):
            errors.append(
                f"{rel}: `reviewers` is {reviewers!r}, must be a list of agent profiles "
                f"(known: {known})"
            )
    return errors


def check_task(rel: Path, data: dict) -> list[str]:
    """Apply FRAMEWORK.md "Frontmatter" rules to a Task's `branch` key."""
    branch = data.get("branch")
    if not isinstance(branch, str) or not BRANCH_RE.fullmatch(branch):
        return [f"{rel}: `branch` is {branch!r}, must be `agent/<release-tag>/<step>`"]
    return []


def markdown_files(root: Path) -> list[Path]:
    """Return the Markdown files under root, leaving out those git ignores.

    Under git, these are the tracked and untracked files `.gitignore` does not exclude (e.g. not
    `.uv-cache/`). A root outside any git work tree is searched in full.
    """
    listed = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others"]
        + ["--exclude-standard", "--", "*.md"],
        capture_output=True,
        text=True,
        check=False,
    )
    if listed.returncode != 0:
        return sorted(root.rglob("*.md"))
    paths = {root / name for name in listed.stdout.split("\0") if name}
    # A file still in the index but deleted from the work tree has nothing to check.
    return sorted(path for path in paths if path.is_file())


def validate(root: Path) -> list[str]:
    """Return a list of problems found under root."""
    errors = []
    agents = agent_names(root)
    for path in markdown_files(root):
        rel = path.relative_to(root)
        if SKIP_DIRS.intersection(rel.parts[:-1]) or path.name == "README.md":
            continue
        if EXTERNAL_DIR in rel.parents:
            continue
        try:
            data = read_frontmatter(path)
        except FrontmatterError as exc:
            errors.append(f"{rel}: {exc}")
            continue
        if data is None:
            errors.append(
                f"{rel}: missing frontmatter (required except in README.md files)"
            )
            continue
        errors += check_status(rel, data)
        errors += check_owner(rel, data, agents)
        if TASKS_DIR in rel.parents:
            errors += check_task(rel, data)
        if path.name == "SKILL.md" and SKILLS_DIR in rel.parents:
            errors += check_skill(rel, data)
        elif path.name == "PROFILE.md" and AGENTS_DIR in rel.parents:
            errors += check_profile(rel, data)
    return errors


def main(argv: list[str] | None = None) -> int:
    """Validate the repository at argv[0] (default: current directory)."""
    argv = sys.argv[1:] if argv is None else argv
    root = Path(argv[0]) if argv else Path.cwd()
    errors = validate(root)
    for error in errors:
        print(error, file=sys.stderr)
    print(f"{len(errors)} problem(s) found." if errors else "Frontmatter OK.")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
