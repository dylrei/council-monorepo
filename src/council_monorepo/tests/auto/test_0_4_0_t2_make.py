"""AUTO 0.4.0 T2: clearer `make` targets, a test cache, and `make copy` (R3-R6).

Copying twice in a row and the test cache are also verified by live check LC2
(`050_requirements/0_4_0-AUTO.md`).
"""

from __future__ import annotations

import pytest

from council_monorepo.tests.auto.devcontainer_repo import (
    MakeRepo,
    exec_call,
    path_without,
    sets_variable,
)
from council_monorepo.tests.auto.texts import unbuilt

NEEDS_RUNNING = ["exec", "copy", "hamilton", "rosalind", "jefferson", "enoch"]
PBCOPY = '#!/bin/sh\ncat > "$PASTED"\n'


def copy_repo(tmp_path) -> MakeRepo:
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    repo._write_fake(repo.bin / "pbcopy", PBCOPY)
    return repo


@unbuilt("T2")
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


@unbuilt("T2")
@pytest.mark.parametrize("target", NEEDS_RUNNING)
def test_r4_an_error_from_compose_ps_is_shown(tmp_path, target):
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    result = repo.make(target, env=repo.env(FAKE_PS_ERROR="the daemon is asleep"))
    assert result.returncode != 0
    assert "the daemon is asleep" in result.output
    assert "is not running" not in result.output
    assert result.docker_calls_other_than_ps() == []


@unbuilt("T2")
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


@unbuilt("T2")
@pytest.mark.parametrize("text", ["one line", "two\nlines, é and 'quotes' $HOME\n"])
def test_r6_make_copy_puts_the_text_on_the_clipboard(tmp_path, text):
    repo = copy_repo(tmp_path)
    pasted = tmp_path / "pasted"
    env = repo.env(FAKE_RUNNING="council-2", FAKE_EXEC_OUTPUT=text, PASTED=str(pasted))
    result = repo.make("copy", "INDEX=2", env=env)
    assert result.returncode == 0, result.output
    assert pasted.read_bytes() == text.encode()


@unbuilt("T2")
def test_r6_make_copy_with_nothing_saved_leaves_the_clipboard_alone(tmp_path):
    repo = copy_repo(tmp_path)
    pasted = tmp_path / "pasted"
    env = repo.env(FAKE_RUNNING="council-0", FAKE_EXEC_EXIT="1", PASTED=str(pasted))
    result = repo.make("copy", env=env)
    assert result.returncode != 0
    assert "/copy" in result.output
    assert not pasted.exists()


@unbuilt("T2")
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
