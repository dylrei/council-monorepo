"""AUTO 0.4.0 T3: allowlisted hosts stay reachable (R7-R11).

The firewall itself is verified by live check LC3 (`050_requirements/0_4_0-AUTO.md`).
"""

from __future__ import annotations

import importlib.util
import os
import re
import signal
import subprocess

import pytest

from council_monorepo.tests.auto.completion import ROOT
from council_monorepo.tests.auto.task_repo import wait_until
from council_monorepo.tests.auto.texts import unbuilt

DEVCONTAINER = ROOT / ".devcontainer"
KEEP_RUNNING = DEVCONTAINER / "keep-running.sh"
HOSTS = "127.0.0.1\tlocalhost\n172.17.0.2\tcouncil-99\n"


class Network:
    """What a `Refresher` resolves, and what it does, in order."""

    def __init__(self, tmp_path, **addresses: list[str]):
        spec = importlib.util.spec_from_file_location(
            "refresh_hosts_under_test", DEVCONTAINER / "refresh_hosts.py"
        )
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)
        self.addresses = {f"{k}.example": v for k, v in addresses.items()}
        self.hosts_file = tmp_path / "hosts"
        self.hosts_file.write_text(HOSTS)
        self.now = 1000.0
        self.open: set[str] = set()
        self.unopened_in_hosts: list[str] = []
        self.logged: list[str] = []
        self.refresher = self.module.Refresher(
            hosts=list(self.addresses),
            resolve=self.resolve,
            open_address=self.open_address,
            close_address=self.open.discard,
            hosts_file=self.hosts_file,
            clock=lambda: self.now,
            log=self.logged.append,
        )

    def resolve(self, host: str) -> list[str]:
        found = self.addresses[host]
        if not found:
            raise OSError(f"cannot resolve {host}")
        return found

    def open_address(self, address: str) -> None:
        if address not in self.open and address in self.hosts_file.read_text():
            self.unopened_in_hosts.append(address)
        self.open.add(address)

    def refresh(self, after: float = 0) -> None:
        self.now += after
        self.refresher.refresh()

    def written(self, host: str) -> set[str]:
        lines = (line.split() for line in self.hosts_file.read_text().splitlines())
        return {line[0] for line in lines if host in line[1:]}


@unbuilt("T3")
def test_r7_a_process_that_stops_is_started_again(tmp_path):
    runs = tmp_path / "runs"
    log = tmp_path / "log"
    command = ["bash", "-c", f"echo run >> '{runs}'; exit 3"]
    with log.open("w") as output:
        process = subprocess.Popen(
            [str(KEEP_RUNNING), "example", *command],
            stdout=output,
            stderr=output,
            start_new_session=True,
        )
        try:
            wait_until(lambda: runs.exists() and runs.read_text().count("run") >= 2)
            assert process.poll() is None
        finally:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()
    assert "example" in log.read_text()


@unbuilt("T3")
def test_r8_the_entrypoint_keeps_the_refresh_running_after_its_checks():
    text = (DEVCONTAINER / "entrypoint.sh").read_text().replace("\\\n", " ")
    line = next(
        line
        for line in text.splitlines()
        if "refresh_hosts.py" in line and not line.strip().startswith("#")
    )
    assert "keep-running.sh" in line and "python3 -I " in line
    assert line.rstrip().endswith("&")
    assert "council" not in re.sub(r"/\S*", "", line)  # it runs as root
    assert text.index("firewall checks passed") < text.index(line)


@unbuilt("T3")
@pytest.mark.parametrize("name", ["keep-running.sh", "refresh_hosts.py"])
def test_r8_root_runs_the_images_copy_of_each_script(name):
    """Never the clone's copy, which `council` can write."""
    dockerfile = (DEVCONTAINER / "Dockerfile").read_text()
    copy = re.search(
        rf"^COPY .*\.devcontainer/{re.escape(name)} (/\S+)$", dockerfile, re.MULTILINE
    )
    assert copy and copy[1].startswith("/usr/local/")
    entrypoint = (DEVCONTAINER / "entrypoint.sh").read_text()
    used = re.findall(rf"\S*{re.escape(name)}", entrypoint)
    assert used and set(used) <= {copy[1], name}


@unbuilt("T3")
def test_r8_new_addresses_are_opened_before_they_are_written(tmp_path):
    net = Network(tmp_path, slack=["192.0.2.1"], pypi=["192.0.2.9"])
    assert net.module.INTERVAL == 30
    net.refresh()
    assert net.written("slack.example") == {"192.0.2.1"}
    net.addresses["slack.example"] = ["192.0.2.2", "192.0.2.3"]
    net.refresh(30)
    assert {"192.0.2.2", "192.0.2.3"} <= net.open
    assert net.written("slack.example") == {"192.0.2.2", "192.0.2.3"}
    assert net.written("pypi.example") == {"192.0.2.9"}
    assert net.unopened_in_hosts == []
    for line in HOSTS.splitlines():
        assert line in net.hosts_file.read_text().splitlines()


@unbuilt("T3")
def test_r8_the_hosts_file_is_written_in_place(tmp_path):
    """Docker mounts `/etc/hosts`, so it cannot be replaced by another file."""
    net = Network(tmp_path, slack=["192.0.2.1"])
    before = net.hosts_file.stat().st_ino
    net.refresh()
    assert net.written("slack.example") == {"192.0.2.1"}
    assert net.hosts_file.stat().st_ino == before


@unbuilt("T3")
def test_r9_an_unused_address_is_closed_after_an_hour(tmp_path):
    net = Network(tmp_path, slack=["192.0.2.1"])
    assert net.module.EXPIRY == 3600
    net.refresh()
    net.addresses["slack.example"] = ["192.0.2.2"]
    net.refresh(30)
    net.refresh(3500)
    assert net.open == {"192.0.2.1", "192.0.2.2"}
    net.refresh(200)
    assert net.open == {"192.0.2.2"}


@unbuilt("T3")
def test_r9_nothing_is_closed_while_a_host_does_not_resolve(tmp_path):
    net = Network(tmp_path, slack=["192.0.2.1"])
    net.refresh()
    net.addresses["slack.example"] = ["192.0.2.2"]
    net.refresh(30)
    net.addresses["slack.example"] = []
    net.refresh(7200)
    assert net.open == {"192.0.2.1", "192.0.2.2"}
    assert net.written("slack.example") == {"192.0.2.2"}


@unbuilt("T3")
def test_r9_an_address_another_host_still_uses_stays_open(tmp_path):
    net = Network(tmp_path, slack=["192.0.2.1"], pypi=["192.0.2.1"])
    net.refresh()
    net.addresses["slack.example"] = ["192.0.2.2"]
    net.refresh(30)
    net.refresh(7200)
    assert net.open == {"192.0.2.1", "192.0.2.2"}


@unbuilt("T3")
def test_r9_the_set_has_no_timeouts_of_its_own():
    assert (DEVCONTAINER / "refresh_hosts.py").exists()
    for name in ("init-firewall.sh", "refresh_hosts.py"):
        text = (DEVCONTAINER / name).read_text()
        for line in text.splitlines():
            assert not ("ipset" in line and "timeout" in line), line


@unbuilt("T3")
def test_r10_one_hosts_failure_is_logged_and_the_others_are_refreshed(tmp_path):
    net = Network(tmp_path, slack=[], pypi=["192.0.2.9"])
    net.refresh()
    assert net.written("pypi.example") == {"192.0.2.9"}
    assert any("slack.example" in line for line in net.logged)


@unbuilt("T3")
def test_r10_the_refresh_never_resets_the_firewalls_rules():
    text = (DEVCONTAINER / "refresh_hosts.py").read_text()
    for command in ("iptables", "ip6tables", "destroy", "flush"):
        assert command not in text, command


@pytest.mark.parametrize("host", ["api.github.com", "example.com"])
def test_r11_the_start_time_checks_are_kept(host):
    """Not marked xfail: 0.3.0 AUTO R8's checks exist today, and MUST be kept."""
    text = (DEVCONTAINER / "entrypoint.sh").read_text()
    assert f"reachable https://{host}" in text
    assert "*" not in "".join(
        line.split("#")[0]
        for line in (DEVCONTAINER / "allowlist.txt").read_text().splitlines()
    )
