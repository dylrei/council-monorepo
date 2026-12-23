#!/bin/bash
# Keep a process running beside the container's main one (AUTO 0.4.0 R7):
# `keep-running.sh <name> <command...>` starts the command again whenever it stops, and logs it.
set -uo pipefail

name="$1"
shift
while true; do
  "$@"
  echo "keep-running: $name stopped (exit $?); starting it again in 2 seconds" >&2
  sleep 2
done
