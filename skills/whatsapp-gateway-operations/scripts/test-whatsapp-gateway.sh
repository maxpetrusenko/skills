#!/usr/bin/env bash
# test-whatsapp-gateway.sh — end-to-end tests for the Hermes WhatsApp gateway on the mini
# Run: ssh maxiclaw 'bash ~/Desktop/Projects/manager/scripts/test-whatsapp-gateway.sh'
# Exits non-zero on first failure. Safe: sends only when -s <number> is given.
export PATH="/usr/local/bin:/opt/homebrew/bin:$HOME/.local/bin:/usr/bin:/bin"
set -uo pipefail

BRIDGE="http://127.0.0.1:3000"
PASS=0; FAIL=0

ok()   { PASS=$((PASS+1)); echo "✅ $1"; }
bad()  { FAIL=$((FAIL+1)); echo "❌ $1"; }

echo "== 1. Bridge health =="
HEALTH=$(curl -s -m 5 "$BRIDGE/health" 2>/dev/null)
if echo "$HEALTH" | grep -q '"status":"connected"'; then ok "bridge connected"; else bad "bridge NOT connected: $HEALTH"; fi

echo "== 2. Bridge allowlist env =="
BPID=$(ps aux | grep "bridge.js --port 3000" | grep -v grep | awk '{print $2}' | head -1)
if [ -z "$BPID" ]; then bad "no bridge process"; else
  ALLOW=$(ps eww -p "$BPID" 2>/dev/null | tr ' ' '\n' | grep '^WHATSAPP_ALLOWED_USERS=' | head -1)
  DMPOL=$(ps eww -p "$BPID" 2>/dev/null | tr ' ' '\n' | grep '^WHATSAPP_DM_POLICY=' | head -1)
  if echo "$ALLOW" | grep -q '=\*'; then ok "allowlist open (*)"; else bad "allowlist NOT open: ${ALLOW:-unset}"; fi
  if echo "$DMPOL" | grep -q 'open'; then ok "dm_policy open"; else bad "dm_policy: ${DMPOL:-unset}"; fi
fi

echo "== 3. Gateway process =="
GW=$(ps aux | grep "gateway run" | grep -v grep | wc -l | tr -d ' ')
if [ "$GW" -ge 1 ]; then ok "gateway running ($GW proc)"; else bad "gateway NOT running"; fi

echo "== 4. Gateway tmux session =="
if tmux ls 2>/dev/null | grep -q hermes-gw; then ok "tmux hermes-gw alive"; else bad "tmux hermes-gw missing"; fi

echo "== 5. Creds freshness =="
CREDS=$(stat -f "%m" ~/.hermes/whatsapp/session/creds.json 2>/dev/null || echo 0)
NOW=$(date +%s)
AGE=$(( (NOW - CREDS) / 60 ))
if [ "$CREDS" -gt 0 ] && [ "$AGE" -lt 1440 ]; then ok "creds fresh ($AGE min old)"; else bad "creds stale/missing (age ${AGE}m)"; fi

echo "== 6. Inbound queue drain (bridge /messages) =="
MSGS=$(curl -s -m 5 "$BRIDGE/messages" 2>/dev/null)
if echo "$MSGS" | grep -qE '^\[|^null'; then ok "messages endpoint reachable"; else bad "messages endpoint: $MSGS"; fi

echo "== 7. Send test (only with -s <number>) =="
SEND_TO=""
while getopts "s:" opt; do case "$opt" in s) SEND_TO="$OPTARG";; esac; done
if [ -n "$SEND_TO" ]; then
  JID="${SEND_TO%@*}@s.whatsapp.net"
  RESP=$(curl -s -m 20 -X POST "$BRIDGE/send" -H "Content-Type: application/json" \
    -d "{\"chatId\":\"$JID\",\"message\":\"[gateway test] ping $(date +%s)\"}" 2>/dev/null)
  if echo "$RESP" | grep -q '"success":true'; then ok "send OK ($JID)"; else bad "send failed: $RESP"; fi
else
  echo "   (skipped — pass -s <phone> to send a real test message)"
fi

echo
echo "==== RESULT: $PASS passed, $FAIL failed ===="
[ "$FAIL" -eq 0 ] && echo "ALL GREEN" || echo "HAS FAILURES"
exit $([ "$FAIL" -eq 0 ] && echo 0 || echo 1)
