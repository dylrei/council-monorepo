#!/bin/bash
# The devcontainer's entrypoint (AUTO R7, R8, R12). It starts as root, applies the firewall, checks
# that it works, clones the repository on first start, and only then drops to `council` for the container's lifetime. Any failure exits
# non-zero, naming what failed, and the container stops.
set -euo pipefail

# Root runs only root-owned commands, from a directory `council` cannot write: the image's PATH
# starts with council's ~/.local/bin, and the working directory is the clone.
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
cd /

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

# Keep every allowlisted host reachable when its addresses change (AUTO 0.4.0 R8). Root's, and its
# own copy: never the clone's, which `council` can write.
/usr/local/sbin/keep-running.sh refresh-hosts \
  python3 -I /usr/local/lib/council/refresh_hosts.py /etc/council/allowlist.txt &

# On first start, clone the repository into the clone volume as `council`, through the App's
# credential helper (R12); on later starts, reuse it.
clone=/workspace/council-monorepo
chown council:council "$clone" /home/council/.claude \
  /var/lib/council/tasks /var/lib/council/task-clones
if [ -d "$clone/.git" ]; then
  echo "entrypoint: reusing the clone in $clone"
else
  : "${COUNCIL_REPO_URL:?entrypoint: COUNCIL_REPO_URL is not set}"
  echo "entrypoint: cloning $COUNCIL_REPO_URL into $clone"
  if ! runuser -u council -- git clone --quiet "$COUNCIL_REPO_URL" "$clone"; then
    echo "entrypoint: clone of $COUNCIL_REPO_URL failed" >&2
    exit 1
  fi
fi

# The clone's submodules hold the external skills agents' profiles name. Without them the container
# still starts, since the gap is visible and repairable in it (AUTO 0.4.0 R1).
runuser -u council -- git -C "$clone" submodule --quiet update --init \
  || echo "entrypoint: the clone's submodules were not initialized, so external skills are missing" >&2

# Dispatch runs in devcontainer 0 and the staging one, 99, each on its own Task database, and starts
# sessions only while its switch is on (AUTO 0.4.0 R48). Sessions need council's own HOME and PATH.
if [ "${COUNCIL_INDEX:-}" = 0 ] || [ "${COUNCIL_INDEX:-}" = 99 ]; then
  runuser -u council -- env --chdir="$clone" HOME=/home/council USER=council LOGNAME=council \
    PATH="/home/council/.local/bin:$PATH" /usr/local/sbin/keep-running.sh dispatch council-dispatch &
fi

exec setpriv --reuid=council --regid=council --init-groups sleep infinity
