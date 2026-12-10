"""Validate YAML frontmatter in Council Markdown files."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

SKILLS_DIR = Path("council/repos/council/agent-skills")
AGENTS_DIR = Path("council/repos/council/agents")
SKIP_DIRS = {".git", ".venv", ".idea", "node_modules"}
FRONTMATTER_RE = re.compile(r"---\n(.*?)\n---(?:\n|$)", re.DOTALL)
NAME_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
PROFILE_KEYS = ("agent-name", "agent-owner", "agent-version")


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


def check_skill(rel: Path, data: dict | None) -> list[str]:
    """Apply FRAMEWORK.md "Agent Skills" rules to one SKILL.md."""
    if data is None:
        return [f"{rel}: missing frontmatter (needs `name` and `description`)"]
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


def check_profile(rel: Path, data: dict | None) -> list[str]:
    """Check the keys council-identity uses to build the Agent Identifier."""
    data = data or {}
    missing = [key for key in PROFILE_KEYS if not data.get(key)]
    if missing:
        return [f"{rel}: missing {', '.join(missing)}"]
    owner = data["agent-owner"]
    if not isinstance(owner, str) or not owner.startswith("@"):
        return [f"{rel}: `agent-owner` must be an Operator Handle starting with '@'"]
    return []


def validate(root: Path) -> list[str]:
    """Return a list of problems found under root."""
    errors = []
    for path in sorted(root.rglob("*.md")):
        rel = path.relative_to(root)
        if SKIP_DIRS.intersection(rel.parts[:-1]):
            continue
        try:
            data = read_frontmatter(path)
        except FrontmatterError as exc:
            errors.append(f"{rel}: {exc}")
            continue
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
