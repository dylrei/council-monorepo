"""Tests for the `owner` and profile rules in the frontmatter validation."""

from pathlib import Path

from council_monorepo.tests.scripts.frontmatter import validate

PROFILE = (
    "---\nname: {name}\ndisplay-name: {title}\nversion: 0.1.0\nstatus: REVIEW\n---\n"
)


def write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def make_repo(root: Path) -> None:
    write(
        root,
        "council/repos/council/agents/enoch/PROFILE.md",
        PROFILE.format(name="enoch", title="Enoch"),
    )


def test_profile_without_owner_is_valid(tmp_path: Path) -> None:
    make_repo(tmp_path)
    assert validate(tmp_path) == []


def test_owner_naming_an_agent_is_valid(tmp_path: Path) -> None:
    make_repo(tmp_path)
    write(
        tmp_path,
        "council/MAIN.md",
        "---\nname: main\nstatus: REVIEW\nowner: enoch\n---\n",
    )
    assert validate(tmp_path) == []


def test_owner_naming_an_unknown_agent_is_an_error(tmp_path: Path) -> None:
    make_repo(tmp_path)
    write(
        tmp_path,
        "council/MAIN.md",
        "---\nname: main\nstatus: REVIEW\nowner: nobody\n---\n",
    )
    errors = validate(tmp_path)
    assert len(errors) == 1
    assert "council/MAIN.md: `owner` is 'nobody'" in errors[0]


def test_owner_as_operator_handle_is_an_error(tmp_path: Path) -> None:
    make_repo(tmp_path)
    write(
        tmp_path,
        "council/MAIN.md",
        '---\nname: main\nstatus: REVIEW\nowner: "@dylrei"\n---\n',
    )
    assert len(validate(tmp_path)) == 1


def test_released_step_document_may_be_completed(tmp_path: Path) -> None:
    make_repo(tmp_path)
    write(
        tmp_path,
        "council/releases/released/0.1.0/020_intent-0_1_0-INFRA.md",
        "---\nname: 0_1_0-INFRA\nstatus: COMPLETED\n---\n",
    )
    assert validate(tmp_path) == []


def test_release_plan_may_not_be_completed(tmp_path: Path) -> None:
    make_repo(tmp_path)
    write(
        tmp_path,
        "council/releases/release-0_1_0.md",
        "---\nname: release-0_1_0\nstatus: COMPLETED\n---\n",
    )
    assert len(validate(tmp_path)) == 1
