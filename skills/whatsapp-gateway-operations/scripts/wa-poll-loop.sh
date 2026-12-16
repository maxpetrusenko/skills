#!/usr/bin/env bash
# wa-poll-loop.sh — stable CLI transport loop for an already-paired Baileys bridge.
# Polls the standalone bridge HTTP API, applies a deterministic policy gate,
# drafts via DeepSeek (or any OpenAI-compatible endpoint), sends via /send.
# Run from cron every 60s on the bridge host. Idempotent (seen-id tracking).
#
# Prereqs:
#   - bridge running standalone: tmux new-session -d -s wa-bridge -x 140 -y 50 \
#       "cd ~/.hermes/hermes-agent/scripts/whatsapp-bridge && node bridge.js --port 3000 --session ~/.hermes/whatsapp/session"
#   - DEEPSEEK_API_KEY in ~/.hermes/.env (or export it)
#   - persona file (e.g. tantra-reply SKILL.md) at $PERSONA
#   - POLICY_GATE_PY: path to a gate script that prints silence|send|<reply>|allow
#
# This is the transport pattern that survived when the gateway adapter kept
# killing its spawned bridge. No gateway involved — a crashed poll just reruns.

export PATH="/usr/local/bin:/opt/homebrew/bin:$HOME/.local/bin:/usr/bin:/bin"
BRIDGE="${BRIDGE:-http://127.0.0.1:3000}"
LOG="${LOG:-$HOME/.hermes/logs/wa-poll-loop.log}"
STATE="${STATE:-$HOME/.hermes/evals/tantra-whatsapp/seen-ids.txt}"
PERSONA="${PERSONA:-$HOME/.hermes/skills/social-media/tantra-reply/SKILL.md}"
POLICY_GATE_PY="${POLICY_GATE_PY:-/tmp/policy_gate.py}"  # override per lane
mkdir -p "$(dirname "$STATE")"; touch "$STATE"

log() { echo "$(date '+%Y-%m-%d %H:%M:%S') $*" >> "$LOG"; }

draft_reply() { # <sender_ctx> <text> -> stdout reply (empty on failure)
  local key
  key=$(python3 -c "
import os, re
for line in open(os.path.expanduser('~/.hermes/.env')):
    m = re.match(r'^DEEPSEEK_API_KEY=(.+)$', line.strip())
    if m: print(m.group(1).strip().strip('\"')); break
" 2>/dev/null)
  [ -z "$key" ] && { echo ""; return; }
  local persona
  persona=$(head -80 "$PERSONA" 2>/dev/null)
  [ -z "$persona" ] && persona="You are a warm, consent-led assistant."
  curl -s -m 45 "https://api.deepseek.com/chat/completions" \
    -H "Content-Type: application/json" -H "Authorization: Bearer $key" \
    -d "$(python3 -c "
import json
persona='''$persona'''; sender='''$1'''; text='''$2'''
print(json.dumps({'model':'deepseek-v4-flash','messages':[
  {'role':'system','content':persona+'\\n\\nReply as a short WhatsApp message. One clear next step. No markdown. No code.'},
  {'role':'user','content':sender+'\\n\\nUser message: '+text}],'max_tokens':300,'temperature':0.4}))
")" 2>/dev/null | python3 -c "
import json,sys
try: print(json.load(sys.stdin)['choices'][0]['message']['content'].strip())
except Exception: print('')
"
}

# Drain bridge queue -> only NEW messages, as JSONL
curl -s -m 8 "$BRIDGE/messages" 2>/dev/null | python3 -c "
import json, sys, os
try: msgs = json.load(sys.stdin)
except Exception: sys.exit(0)
if not isinstance(msgs, list): sys.exit(0)
state = os.path.expanduser('$STATE')
seen = set(open(state).read().split()) if os.path.exists(state) else set()
new = []
for m in msgs:
    mid = str(m.get('id') or m.get('messageId') or m.get('key', {}).get('id', ''))
    if mid and mid not in seen:
        seen.add(mid); new.append(m)
open(state, 'w').write('\n'.join(seen))
for m in new: print(json.dumps(m))
" > /tmp/wa-new-msgs.jsonl 2>/dev/null
[ -s /tmp/wa-new-msgs.jsonl ] || exit 0

while IFS= read -r line; do
  [ -z "$line" ] && continue
  chat_id=$(echo "$line" | python3 -c "import json,sys; print(json.loads(sys.stdin.read()).get('chatId',''))")
  body=$(echo "$line" | python3 -c "import json,sys; print(json.loads(sys.stdin.read()).get('body',''))")
  sender=$(echo "$line" | python3 -c "import json,sys; print(json.loads(sys.stdin.read()).get('senderId',''))")
  sname=$(echo "$line" | python3 -c "import json,sys; print(json.loads(sys.stdin.read()).get('senderName',''))")
  from_me=$(echo "$line" | python3 -c "import json,sys; print(json.loads(sys.stdin.read()).get('fromMe', False))")
  [ "$from_me" = "True" ] && continue
  [ -z "$chat_id" ] && continue
  phone=$(echo "$chat_id" | sed 's/@.*//; s/^+//')

  # Deterministic policy gate — override POLICY_GATE_PY per lane (geo/language).
  g=$(python3 "$POLICY_GATE_PY" "$phone" "$sname" "$body" 2>/dev/null)
  case "$g" in
    silence)
      log "SILENCE: $phone ($sname) — $body"
      ;;
    send\|*)
      reply="${g#send|}"
      curl -s -m 10 -X POST "$BRIDGE/send" -H "Content-Type: application/json" \
        -d "$(python3 -c "import json,sys; print(json.dumps({'chatId':'$chat_id','message':'''$reply'''}))")" >/dev/null 2>&1
      log "POLICY-REPLY: $phone"
      ;;
    allow)
      reply=$(draft_reply "Sender phone: $phone\nSender name: $sname" "$body")
      if [ -n "$reply" ]; then
        curl -s -m 10 -X POST "$BRIDGE/send" -H "Content-Type: application/json" \
          -d "$(python3 -c "import json,sys; print(json.dumps({'chatId':'$chat_id','message':'''$reply'''}))")" >/dev/null 2>&1
        log "LLM-REPLY: $phone (${#reply} chars)"
      else
        log "NO-REPLY: $phone — draft failed"
      fi
      ;;
  esac
done < /tmp/wa-new-msgs.jsonl
exit 0
