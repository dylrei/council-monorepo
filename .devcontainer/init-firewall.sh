#!/bin/bash
# The devcontainer's default-deny outbound firewall (AUTO R7). Run as root by the entrypoint.
# Allows loopback, DNS to the container's resolvers, replies, and the hosts in the allowlist,
# resolved now; every other outbound connection is rejected. GitHub's published address ranges are
# not allowed: they would let a host off the allowlist (e.g. api.github.com, removed in LC2) stay
# reachable. Only the filter table is reset, so Docker's own DNS rules (nat table) are kept.
set -euo pipefail

ALLOWLIST="${1:-/etc/council/allowlist.txt}"
SET=council-allowed

iptables -F
iptables -X
ipset destroy "$SET" 2>/dev/null || true
ipset create "$SET" hash:net

while IFS= read -r line || [ -n "$line" ]; do
  host="$(printf '%s' "${line%%#*}" | tr -d '[:space:]')"
  [ -n "$host" ] || continue
  addresses="$(dig +short +time=5 +tries=2 A "$host" | grep -E '^[0-9]+(\.[0-9]+){3}$' || true)"
  if [ -z "$addresses" ]; then
    echo "init-firewall: could not resolve $host" >&2
    exit 1
  fi
  for address in $addresses; do
    ipset add -exist "$SET" "$address"
  done
done < "$ALLOWLIST"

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

echo "init-firewall: applied ($(ipset list "$SET" | grep -cE '^[0-9]') allowed addresses)"
