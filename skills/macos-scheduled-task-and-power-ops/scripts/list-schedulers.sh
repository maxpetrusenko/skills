#!/usr/bin/env bash
# Read-only inventory of everything that can schedule work or a power-state change on a macOS host.
# Run this BEFORE believing any single scheduler is responsible. Changes nothing.
set -uo pipefail

hr() { printf '\n=== %s ===\n' "$1"; }

hr "1. pmset repeating power events (reboot / wake / poweron / sleep)"
pmset -g sched 2>&1 || true

hr "2. pmset power settings"
pmset -g custom 2>&1 | grep -E '^[[:space:]]*(sleep|displaysleep|disksleep|womp|autopoweroff|standby)' || true

hr "3. crontab ($(whoami))"
crontab -l 2>&1 || true
if [ -r /etc/crontab ]; then
  echo "--- /etc/crontab"
  grep -v '^[[:space:]]*#' /etc/crontab || true
fi

hr "4. launchd jobs with a time trigger"
for d in "$HOME/Library/LaunchAgents" /Library/LaunchAgents /Library/LaunchDaemons; do
  [ -d "$d" ] || continue
  for f in "$d"/*.plist; do
    [ -e "$f" ] || continue
    grep -qE 'StartCalendarInterval|StartInterval|RunAtLoad' "$f" 2>/dev/null || continue
    echo "--- $f"
    /usr/libexec/PlistBuddy -c 'Print :Label' "$f" 2>/dev/null | sed 's/^/    Label: /' || true
    /usr/libexec/PlistBuddy -c 'Print :StartCalendarInterval' "$f" 2>/dev/null | sed 's/^/    /' || true
    /usr/libexec/PlistBuddy -c 'Print :StartInterval' "$f" 2>/dev/null | sed 's/^/    Interval: /' || true
  done
done

hr "5. scripts that MUTATE power state or reboot the host"
# Bounded on purpose: never grep a desktop/archive tree, it times out with no result.
grep -rl -E 'pmset repeat|shutdown -r|/sbin/reboot' \
  "$HOME/Library/LaunchAgents" /Library/LaunchAgents /Library/LaunchDaemons \
  "$HOME/.hermes/scripts" 2>/dev/null || true

hr "6. privilege path (can an unattended agent change any of this?)"
sudo -n true 2>/dev/null && echo "SUDO: passwordless OK" || echo "SUDO: password required (piping to 'sudo -S' is gate-blocked; use SUDO_PASSWORD or hand the user the command)"
if [ -d /etc/sudoers.d ]; then
  n=$(ls -A /etc/sudoers.d 2>/dev/null | wc -l | tr -d ' ')
  echo "sudoers.d: $n entr(y|ies)"
fi
[ -f /etc/pam.d/sudo_local ] && echo "pam_tid: configured" || echo "pam_tid: /etc/pam.d/sudo_local absent (no Touch ID for sudo)"
if grep -q '^SUDO_PASSWORD=' "$HOME/.hermes/.env" 2>/dev/null; then
  echo "SUDO_PASSWORD: present in ~/.hermes/.env"
else
  echo "SUDO_PASSWORD: absent from ~/.hermes/.env"
fi
