#!/bin/bash
# Geo + VPN probe for Google/YouTube country-verification issues.
# Run BEFORE advising on any country-verification problem.
echo "== Public IP (source of truth for country) =="
curl -s --max-time 10 https://ipinfo.io/json
echo
echo "== Tunnel interfaces =="
ifconfig 2>/dev/null | grep -E '^(utun|tun|tap|ppp|ipsec)' || echo "(none)"
echo "== VPN processes =="
ps aux | grep -iE 'openvpn|wireguard|nordvpn|expressvpn|protonvpn|mullvad|surfshark|tailscale|windscribe' | grep -v grep | awk '{print $11}' | sort -u || echo "(none)"
echo
echo "NOTE: NordVPN's privileged helper runs even when disconnected."
echo "Trust the ipinfo country over any process listing."
