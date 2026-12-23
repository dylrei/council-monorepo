"""AUTO 0.4.0 T2: clearer `make` targets, a test cache, and `make copy` (R3-R6).

Copying twice in a row and the test cache are also verified by live check LC2
(`050_requirements/0_4_0-AUTO.md`).
"""

from __future__ import annotations

import os
import subprocess

import pytest

from council_monorepo.tests.auto.devcontainer_repo import (
    MakeRepo,
    after_service,
    exec_call,
    path_without,
    sets_variable,
)

NEEDS_RUNNING = ["exec", "copy", "hamilton", "rosalind", "jefferson", "enoch"]
PBCOPY = '#!/bin/sh\ncat > "$PASTED"\n'


def copy_repo(tmp_path) -> MakeRepo:
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    repo._write_fake(repo.bin / "pbcopy", PBCOPY)
    return repo


@pytest.mark.parametrize("target", ["start", "remove", *NEEDS_RUNNING])
def test_r3_a_missing_docker_is_explained(tmp_path, target):
    root = tmp_path / "repo"
    root.mkdir()
    repo = MakeRepo(root)
    repo.write_compose_local()
    (repo.bin / "docker").unlink()
    path = f"{repo.bin}:{path_without(tmp_path / 'bin', 'docker')}"
    args = ["INDEX=99"] if target == "remove" else []
    result = repo.make(target, *args, env=repo.env(PATH=path))
    assert result.returncode != 0
    output = result.output.lower()
    assert "docker" in output and "on the host" in output
    assert "is not running" not in output


@pytest.mark.parametrize("target", NEEDS_RUNNING)
def test_r4_an_error_from_compose_ps_is_shown(tmp_path, target):
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    result = repo.make(target, env=repo.env(FAKE_PS_ERROR="the daemon is asleep"))
    assert result.returncode != 0
    assert "the daemon is asleep" in result.output
    assert "is not running" not in result.output
    assert result.docker_calls_other_than_ps() == []


def test_r5_a_test_cache_reaches_the_devcontainer_for_one_command(tmp_path):
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    running = {"FAKE_RUNNING": "council-0"}
    path = "/tmp/test cache.json"
    result = repo.make("enoch", env=repo.env(COUNCIL_USAGE_CACHE=path, **running))
    assert result.returncode == 0, result.output
    assert sets_variable(exec_call(result), "COUNCIL_USAGE_CACHE", path)

    usual = exec_call(repo.make("enoch", env=repo.env(**running)))
    assert "COUNCIL_USAGE_CACHE" not in " ".join(usual.argv)


@pytest.mark.parametrize("text", ["one line", "two\nlines, é and 'quotes' $HOME\n"])
def test_r6_make_copy_puts_the_text_on_the_clipboard(tmp_path, text):
    repo = copy_repo(tmp_path)
    pasted = tmp_path / "pasted"
    env = repo.env(FAKE_RUNNING="council-2", FAKE_EXEC_OUTPUT=text, PASTED=str(pasted))
    result = repo.make("copy", "INDEX=2", env=env)
    assert result.returncode == 0, result.output
    assert pasted.read_bytes() == text.encode()


def read_saved(tmp_path, saved: list[str]) -> subprocess.CompletedProcess[str]:
    """Run the command `make copy` gives the devcontainer, with `/tmp` moved into `tmp_path` and
    each file in `saved`, oldest first, holding its own name."""
    root = tmp_path / "repo"
    root.mkdir()
    repo = copy_repo(root)
    env = repo.env(FAKE_RUNNING="council-0", PASTED=str(tmp_path / "pasted"))
    command = after_service(exec_call(repo.make("copy", env=env)))
    folder = tmp_path / f"claude-{os.getuid()}"
    folder.mkdir()
    for age, name in enumerate(reversed(saved)):
        (folder / name).write_text(name)
        os.utime(folder / name, (1_000_000 - age, 1_000_000 - age))
    command = [arg.replace("/tmp/claude-", f"{tmp_path}/claude-") for arg in command]
    return subprocess.run(command, check=False, capture_output=True, text=True)


@pytest.mark.parametrize(
    "saved",
    [
        ["response.md"],
        ["copy.bash"],
        ["copy.bash", "response.md"],
        ["response.md", "copy.bash"],
        ["copy.txt", "response.md", "copy.bash"],
        ["copy.bash", "copy.txt"],
    ],
    ids=" then ".join,
)
def test_r6_make_copy_reads_what_copy_saved_last(tmp_path, saved):
    result = read_saved(tmp_path, saved)
    assert result.returncode == 0, result.stderr
    assert result.stdout == saved[-1]


def test_r6_make_copy_fails_when_copy_saved_nothing(tmp_path):
    result = read_saved(tmp_path, [])
    assert result.returncode != 0
    assert result.stdout == ""


def test_r6_make_copy_with_nothing_saved_leaves_the_clipboard_alone(tmp_path):
    repo = copy_repo(tmp_path)
    pasted = tmp_path / "pasted"
    env = repo.env(FAKE_RUNNING="council-0", FAKE_EXEC_EXIT="1", PASTED=str(pasted))
    result = repo.make("copy", env=env)
    assert result.returncode != 0
    assert "/copy" in result.output
    assert not pasted.exists()


def test_r6_make_copy_supports_macos_only(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    repo = MakeRepo(root)
    repo.write_compose_local()
    path = f"{repo.bin}:{path_without(tmp_path / 'bin', 'docker', 'pbcopy')}"
    env = repo.env(FAKE_RUNNING="council-0", FAKE_EXEC_OUTPUT="text", PATH=path)
    result = repo.make("copy", env=env)
    assert result.returncode != 0
    assert "macos" in result.output.lower()
