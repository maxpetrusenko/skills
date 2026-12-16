#!/usr/bin/env bash
set -euo pipefail

# Ensure a reusable dedicated gstack tab for autonomous X agent work.
# Prints the tab id only. Caller should run: export BROWSE_TAB="$(.../x_gstack_agent_tab.sh <lane>)"

LANE="${1:-x-agent}"
URL="${2:-https://x.com/home}"
B="${B:-$HOME/.hermes/skills/gstack/browse/dist/browse}"
STATE_DIR="$HOME/.hermes/state/x-gstack-tabs"
STATE_FILE="$STATE_DIR/${LANE}.tab"
mkdir -p "$STATE_DIR"

if [ ! -x "$B" ]; then
  echo "x_gstack_agent_tab: browse binary missing at $B" >&2
  exit 2
fi

status="$($B status 2>/dev/null || true)"
if ! printf '%s\n' "$status" | grep -q 'Mode: headed'; then
  $B connect >/dev/null
fi

tabs="$($B tabs 2>/dev/null || true)"
if [ -s "$STATE_FILE" ]; then
  saved="$(tr -cd '0-9' < "$STATE_FILE")"
  if [ -n "$saved" ] && printf '%s\n' "$tabs" | grep -q "\[$saved\]"; then
    printf '%s\n' "$saved"
    exit 0
  fi
fi

out="$($B newtab "$URL" --json 2>/dev/null || $B newtab "$URL" 2>/dev/null || true)"

tab="$(printf '%s\n' "$out" | python3 -c 'import json,re,sys; s=sys.stdin.read();\ntry:\n d=json.loads(s); print(d.get("tabId") or d.get("id") or ""); raise SystemExit\nexcept Exception: pass\nfor pat in [r"tabId\\D+(\\d+)", r"tab\\D+(\\d+)", r"\\[(\\d+)\\]"]:\n m=re.search(pat,s,re.I)\n if m: print(m.group(1)); raise SystemExit\nprint("")')"

if [ -z "$tab" ]; then
  tabs="$($B tabs 2>/dev/null || true)"
  tab="$(printf '%s\n' "$tabs" | python3 -c 'import re,sys; s=sys.stdin.read(); m=re.search(r"→ \\[(\\d+)\\]", s); print(m.group(1) if m else "")')"
fi

if [ -z "$tab" ]; then
  echo "x_gstack_agent_tab: could not determine gstack tab id" >&2
  printf '%s\n' "$out" >&2
  exit 3
fi

printf '%s\n' "$tab" > "$STATE_FILE"
printf '%s\n' "$tab"
