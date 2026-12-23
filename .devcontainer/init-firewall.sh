#!/bin/bash
# The devcontainer's default-deny outbound firewall (AUTO R7). Run as root by the entrypoint.
# Allows loopback, DNS to the container's resolvers, replies, and the hosts in the allowlist;
# every other outbound connection is rejected. Each host is allowed at the addresses it resolves
# to now, and refresh_hosts.py keeps them up to date from then on. GitHub rotates the addresses behind its hosts, so two hosts also bring in GitHub's
# published ranges for them, and only while they are on the allowlist: `github.com` the "web" and
# "git" ranges, and `api.github.com` the "api" ranges. Only the filter table is reset, so Docker's
# own DNS rules (nat table) are kept.
set -euo pipefail

# Root runs only root-owned commands, from a directory `council` cannot write: the image's PATH
# starts with council's ~/.local/bin, and the working directory is the clone.
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
cd /

ALLOWLIST="${1:-/etc/council/allowlist.txt}"
SET=council-allowed

hosts=()
while IFS= read -r line || [ -n "$line" ]; do
  host="$(printf '%s' "${line%%#*}" | tr -d '[:space:]')"
  [ -n "$host" ] && hosts+=("$host")
done < "$ALLOWLIST"

# GitHub's published ranges for the GitHub hosts on the allowlist (IPv4 only), fetched before any
# rule is applied.
groups=()
for host in "${hosts[@]}"; do
  case "$host" in
    github.com) groups+=(web git) ;;
    api.github.com) groups+=(api) ;;
  esac
done
github_ranges=""
if [ "${#groups[@]}" -gt 0 ]; then
  github_ranges="$(
    curl --silent --fail --max-time 10 https://api.github.com/meta | python3 -I -c '
import json, sys
meta = json.load(sys.stdin)
for group in sys.argv[1:]:
    for cidr in meta.get(group, []):
        if ":" not in cidr:
            print(cidr)
' "${groups[@]}"
  )" || {
    echo "init-firewall: could not fetch GitHub's address ranges" >&2
    exit 1
  }
fi

iptables -F
iptables -X
ipset destroy "$SET" 2>/dev/null || true
ipset create "$SET" hash:net

for cidr in $github_ranges; do
  ipset add -exist "$SET" "$cidr"
done

# The addresses opened for hosts, which refresh_hosts.py closes once they are out of use.
install -d -m 0755 /run/council
: > /run/council/opened-addresses

for host in "${hosts[@]}"; do
  addresses="$(dig +short +time=5 +tries=2 A "$host" | grep -E '^[0-9]+(\.[0-9]+){3}$' || true)"
  if [ -z "$addresses" ]; then
    echo "init-firewall: could not resolve $host" >&2
    exit 1
  fi
  for address in $addresses; do
    ipset add -exist "$SET" "$address"
    echo "$address" >> /run/council/opened-addresses
  done
done

iptables -A INPUT -i lo -j ACCEPT
iptables -A OUTPUT -o lo -j ACCEPT
for resolver in $(awk '/^nameserver/ { print $2 }' /etc/resolv.conf | grep -E '^[0-9.]+$' || true); do
  iptables -A OUTPUT -d "$resolver" -p udp --dport 53 -j ACCEPT
  iptables -A OUTPUT -d "$resolver" -p tcp --dport 53 -j ACCEPT
done
iptables -A INPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
iptables -A OUTPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
iptables -A OUTPUT -m set --match-set "$SET" dst -j ACCEPT
iptables -P INPUT DROP
iptables -P FORWARD DROP
iptables -P OUTPUT DROP
iptables -A OUTPUT -j REJECT --reject-with icmp-admin-prohibited

# IPv6: loopback and replies only.
if ip6tables -L -n >/dev/null 2>&1; then
  ip6tables -F
  ip6tables -X
  ip6tables -A INPUT -i lo -j ACCEPT
  ip6tables -A OUTPUT -o lo -j ACCEPT
  ip6tables -A INPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
  ip6tables -A OUTPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
  ip6tables -P INPUT DROP
  ip6tables -P FORWARD DROP
  ip6tables -P OUTPUT DROP
  ip6tables -A OUTPUT -j REJECT
fi

echo "init-firewall: applied ($(ipset list "$SET" | grep -cE '^[0-9]') allowed networks)"
