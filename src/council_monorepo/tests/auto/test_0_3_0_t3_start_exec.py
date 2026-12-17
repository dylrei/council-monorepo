"""AUTO 0.3.0 T3: `make start` and `make exec` (R10-R14).

The clone itself (R12) is also verified by live check LC3 (`050_requirements/0_3_0-AUTO.md`).
"""

from __future__ import annotations

import importlib.util
import io
import json
import re
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from council_monorepo.tests.auto.completion import ROOT
from council_monorepo.tests.auto.devcontainer_repo import (
    CLONE,
    ORIGIN,
    MakeRepo,
    after_service,
    env_files,
    environment,
    exec_call,
    mounts,
    option,
    project,
    runs_as_council,
)

DEVCONTAINER = ROOT / ".devcontainer"

pending = pytest.mark.xfail(strict=True, reason="AUTO 0.3.0 T3 not implemented")


@pending
@pytest.mark.parametrize(("args", "index"), [((), "0"), (("INDEX=3",), "3")])
def test_r10_make_start_brings_up_the_devcontainer(tmp_path, args, index):
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    result = repo.make("start", *args)
    assert result.returncode == 0, result.output
    ups = [
        c for c in result.tool_calls("docker") if "compose" in c.argv and "up" in c.argv
    ]
    assert len(ups) == 1, result
    up = ups[0]
    assert project(up) == f"council-{index}"
    compose_file = option(up.argv, "-f", "--file")
    assert compose_file and compose_file.endswith(".devcontainer/compose.local.yaml")
    assert up.council_index == index


@pending
def test_r10_make_start_without_the_compose_file_names_make_setup(tmp_path):
    repo = MakeRepo(tmp_path)
    result = repo.make("start")
    assert result.returncode != 0
    assert "make setup" in result.output
    assert result.tool_calls("docker") == []


@pending
def test_r11_the_rendered_compose_file_gives_the_devcontainer_its_credentials(tmp_path):
    repo = MakeRepo(tmp_path)
    env = repo.setup_env()
    assert repo.make("setup", env=env).returncode == 0
    compose = repo.rendered_compose()
    variables = environment(compose)
    found = mounts(compose)

    assert variables["COUNCIL_GITHUB_APP_ID"] == "12345"
    assert variables["COUNCIL_GITHUB_APP_INSTALLATION_ID"] == "67890"
    assert variables["COUNCIL_REPO_URL"] == ORIGIN
    assert {"Council Bot", "bot@example.invalid"} <= set(variables.values())

    key_target = variables["COUNCIL_GITHUB_APP_KEY"]
    keys = [m for m in found if m.target == key_target]
    assert len(keys) == 1
    assert keys[0].type == "bind"
    assert Path(keys[0].source) == Path(env["COUNCIL_GITHUB_APP_KEY"])
    assert keys[0].read_only

    cache = variables["COUNCIL_GITHUB_APP_TOKEN_CACHE"]
    assert cache.startswith("/")
    assert Path(cache).parent != Path(key_target).parent

    assert env["COUNCIL_SLACK_ENV_FILE"] in env_files(compose)


@pending
def test_r11_the_rendered_compose_file_has_the_clone_and_login_volumes(tmp_path):
    repo = MakeRepo(tmp_path)
    assert repo.make("setup", env=repo.setup_env()).returncode == 0
    compose = repo.rendered_compose()
    by_source = {m.source: m for m in mounts(compose) if m.type == "volume"}

    clone = by_source["council-${COUNCIL_INDEX}-clone"]
    assert clone.target in (CLONE, str(Path(CLONE).parent))
    login = by_source["council-${COUNCIL_INDEX}-claude"]
    assert login.target == "/home/council/.claude"


@pending
def test_r11_the_rendered_compose_file_mounts_no_working_copy_and_no_docker_socket(
    tmp_path,
):
    repo = MakeRepo(tmp_path)
    assert repo.make("setup", env=repo.setup_env()).returncode == 0
    text = (tmp_path / ".devcontainer/compose.local.yaml").read_text()
    assert "docker.sock" not in text

    working_copies = {tmp_path.resolve(), ROOT.resolve()}
    for mount in mounts(repo.rendered_compose()):
        if mount.type != "bind":
            continue
        source = (tmp_path / mount.source).resolve()
        for working_copy in working_copies:
            assert source != working_copy
            assert source not in working_copy.parents


@pending
def test_r12_the_image_sets_the_apps_credential_helper():
    gitconfig = (DEVCONTAINER / "gitconfig").read_text()
    assert re.search(r"^\s*\[credential", gitconfig, re.MULTILINE)
    assert re.search(r"helper\s*=.*scripts/github_app_token\.py", gitconfig)
    dockerfile = (DEVCONTAINER / "Dockerfile").read_text()
    assert re.search(
        r"^COPY\s+(?:--\S+\s+)*\S*gitconfig\s+/etc/gitconfig\s*$",
        dockerfile,
        re.MULTILINE,
    )


def load_token_module():
    spec = importlib.util.spec_from_file_location(
        "github_app_token_under_test", ROOT / "scripts/github_app_token.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fake_github(monkeypatch, module, token: str) -> list[str]:
    """Answer token requests with `token`, without the network, and count them."""
    requests: list[str] = []
    expires = (
        (datetime.now(UTC) + timedelta(hours=1)).isoformat().replace("+00:00", "Z")
    )

    def urlopen(request):
        requests.append(request.full_url)
        return io.BytesIO(json.dumps({"token": token, "expires_at": expires}).encode())

    monkeypatch.setattr(module.jwt, "encode", lambda *args, **kwargs: "assertion")
    monkeypatch.setattr(module.urllib.request, "urlopen", urlopen)
    return requests


def app_environment(monkeypatch, tmp_path) -> Path:
    key = tmp_path / "keys" / "app.pem"
    key.parent.mkdir()
    key.write_text("not a real key\n")
    monkeypatch.setenv("COUNCIL_GITHUB_APP_ID", "12345")
    monkeypatch.setenv("COUNCIL_GITHUB_APP_INSTALLATION_ID", "67890")
    monkeypatch.setenv("COUNCIL_GITHUB_APP_KEY", str(key))
    return key


@pending
def test_r13_the_token_cache_moves_to_the_configured_path(tmp_path, monkeypatch):
    key = app_environment(monkeypatch, tmp_path)
    cache = tmp_path / "cache" / "token.json"
    cache.parent.mkdir()
    monkeypatch.setenv("COUNCIL_GITHUB_APP_TOKEN_CACHE", str(cache))
    module = load_token_module()
    requests = fake_github(monkeypatch, module, "token-one")

    assert module.token() == "token-one"
    assert json.loads(cache.read_text())["token"] == "token-one"
    assert not (key.parent / "token.json").exists()
    assert module.token() == "token-one"
    assert len(requests) == 1


def test_r13_without_the_variable_the_cache_stays_next_to_the_key(
    tmp_path, monkeypatch
):
    """Not marked xfail: the host's behaviour before `T3`, which MUST keep holding."""
    key = app_environment(monkeypatch, tmp_path)
    monkeypatch.delenv("COUNCIL_GITHUB_APP_TOKEN_CACHE", raising=False)
    module = load_token_module()
    requests = fake_github(monkeypatch, module, "token-two")

    assert module.token() == "token-two"
    assert json.loads((key.parent / "token.json").read_text())["token"] == "token-two"
    assert module.token() == "token-two"
    assert len(requests) == 1


@pending
@pytest.mark.parametrize(("args", "index"), [((), "0"), (("INDEX=2",), "2")])
def test_r14_make_exec_opens_a_shell_as_council(tmp_path, args, index):
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    result = repo.make("exec", *args, env=repo.env(FAKE_RUNNING=f"council-{index}"))
    assert result.returncode == 0, result.output
    call = exec_call(result)
    assert project(call) == f"council-{index}"
    assert runs_as_council(call)
    assert "-T" not in call.argv
    command = after_service(call)
    assert command and Path(command[0]).name in ("bash", "sh", "zsh")


@pending
def test_r14_make_exec_does_not_start_a_stopped_devcontainer(tmp_path):
    repo = MakeRepo(tmp_path)
    repo.write_compose_local()
    result = repo.make("exec", "INDEX=4", env=repo.env(FAKE_RUNNING="council-0"))
    assert result.returncode != 0
    assert "make start INDEX=4" in result.output
    assert result.docker_calls_other_than_ps() == []
