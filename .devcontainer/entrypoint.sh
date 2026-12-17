#!/bin/bash
# The devcontainer's entrypoint (AUTO R7, R8). It starts as root, applies the firewall, checks
# that it works, and only then drops to `council` for the container's lifetime. Any failure exits
# non-zero, naming what failed, and the container stops.
set -euo pipefail

if [ "$(id -u)" -ne 0 ]; then
  echo "entrypoint: must start as root to apply the firewall" >&2
  exit 1
fi

/usr/local/sbin/init-firewall.sh /etc/council/allowlist.txt

reachable() { curl --silent --output /dev/null --max-time 10 "$1"; }
if ! reachable https://api.github.com; then
  echo "entrypoint: firewall check failed: api.github.com is not reachable" >&2
  exit 1
fi
if reachable https://example.com; then
  echo "entrypoint: firewall check failed: example.com is reachable" >&2
  exit 1
fi
echo "entrypoint: firewall checks passed"

exec setpriv --reuid=council --regid=council --init-groups sleep infinity
