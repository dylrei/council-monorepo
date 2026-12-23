"""Keep the allowlisted hosts reachable when their addresses change (AUTO 0.4.0 R8-R10).

Run as root by the entrypoint, with `python3 -I` and only the standard library. Every 30 seconds it
resolves each host by DNS, opens new addresses in the firewall's set, and only then writes them to
`/etc/hosts`, so that programs get only addresses that are already open. An address is closed once
it has been out of use for an hour. The set has no expiry of its own, so when this process is
stopped, nothing is closed. It never touches the firewall's rules.
"""

import re
import subprocess
import sys
import time
from pathlib import Path

INTERVAL = 30
EXPIRY = 3600
SET = "council-allowed"
HOSTS_FILE = Path("/etc/hosts")
# Addresses opened for a host since the container started, by init-firewall.sh and by this process,
# so that a restarted process still closes them when they go out of use.
OPENED = Path("/run/council/opened-addresses")
MARK = "# council-refresh"
ADDRESS = re.compile(r"\d{1,3}(?:\.\d{1,3}){3}")


class Refresher:
    def __init__(
        self, hosts, resolve, open_address, close_address, hosts_file, clock, log
    ):
        self.hosts = hosts
        self.resolve = resolve
        self.open_address = open_address
        self.close_address = close_address
        self.hosts_file = Path(hosts_file)
        self.clock = clock
        self.log = log
        self.known = {}  # host -> its last known addresses
        self.unused = {}  # address -> (since when, the hosts that used it)

    def adopt(self, addresses):
        """Count addresses an earlier process opened as out of use from now, until a host uses
        them. Which host used them is not known, so every host has to resolve to close one."""
        for address in addresses:
            self.unused.setdefault(address, (self.clock(), set(self.hosts)))

    def refresh(self):
        """Make one pass over every host."""
        failed = set()
        for host in self.hosts:
            try:
                self._refresh_host(host)
            except OSError as error:
                failed.add(host)
                self.log(f"{host} was not refreshed: {error}")
        try:
            self._write_hosts()
        except OSError as error:
            # Programs still get the old addresses, so none of them may be closed.
            self.log(f"{self.hosts_file} was not written: {error}")
            return
        self._close_unused(failed)

    def _refresh_host(self, host):
        addresses = set(self.resolve(host))
        if not addresses:
            raise OSError("it has no addresses")
        before = self.known.get(host, set())
        # Every one, every time: an address removed from the set since then is opened again.
        for address in sorted(addresses):
            self.open_address(address)
        self.known[host] = addresses
        if addresses != before:
            self.log(f"{host} is at {', '.join(sorted(addresses))}")
        for address in before - addresses:
            _, users = self.unused.get(address, (None, set()))
            self.unused[address] = (self.clock(), users | {host})

    def _write_hosts(self):
        """Write the hosts' addresses, keeping every other line. Docker mounts the file, so it is
        changed in place, in one write."""
        text = self.hosts_file.read_text()
        kept = [line for line in text.splitlines() if not line.endswith(MARK)]
        ours = [
            f"{address}\t{host}\t{MARK}"
            for host in self.hosts
            for address in sorted(self.known.get(host, ()))
        ]
        new = "\n".join(kept + ours) + "\n"
        if new == text:
            return
        data = new.encode()
        with self.hosts_file.open("r+b", buffering=0) as file:
            file.write(data)
            file.truncate(len(data))

    def _close_unused(self, failed):
        used = set().union(*self.known.values())
        for address, (since, users) in list(self.unused.items()):
            if address in used:
                del self.unused[address]
            elif self.clock() - since >= EXPIRY and not users & failed:
                try:
                    self.close_address(address)
                except OSError as error:
                    self.log(f"{address} was not closed: {error}")
                    continue
                del self.unused[address]
                self.log(f"closed {address}, out of use for an hour")


def run(*command):
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, check=False, timeout=30
        )
    except subprocess.TimeoutExpired as error:
        raise OSError(f"{command[0]} took too long") from error
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        raise OSError(f"{' '.join(command)} failed: {detail}")
    return result.stdout


def resolve(host):
    """The host's IPv4 addresses, from DNS: `dig` does not read `/etc/hosts`."""
    output = run("dig", "+short", "+time=5", "+tries=2", "A", host)
    found = [line for line in output.splitlines() if ADDRESS.fullmatch(line)]
    if not found:
        raise OSError("it does not resolve")
    return found


def opened():
    return set(OPENED.read_text().split()) if OPENED.exists() else set()


def open_address(address):
    run("ipset", "add", "-exist", SET, address)
    if address not in opened():
        with OPENED.open("a") as file:
            file.write(f"{address}\n")


def close_address(address):
    run("ipset", "del", "-exist", SET, address)
    OPENED.write_text("".join(f"{a}\n" for a in sorted(opened() - {address})))


def log(text):
    print(f"refresh-hosts: {text}", file=sys.stderr)


def main():
    lines = Path(sys.argv[1]).read_text().splitlines()
    hosts = [host for line in lines if (host := line.split("#")[0].strip())]
    refresher = Refresher(
        hosts, resolve, open_address, close_address, HOSTS_FILE, time.monotonic, log
    )
    refresher.adopt(opened())
    while True:
        started = time.monotonic()
        refresher.refresh()
        time.sleep(max(0, INTERVAL - (time.monotonic() - started)))


if __name__ == "__main__":
    main()
