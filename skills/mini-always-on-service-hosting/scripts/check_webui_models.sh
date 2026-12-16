#!/usr/bin/env bash
# Verify a model/provider appears in the Hermes WebUI model catalog served
# to the phone app (Hermex). Run on the host that serves the WebUI, or pass
# an SSH alias to check a remote host.
#
#   ./check_webui_models.sh                 # local, grep deepseek
#   ./check_webui_models.sh maxiclaw        # via SSH alias, grep deepseek
#   ./check_webui_models.sh maxiclaw claude # grep claude
#
# Reads HERMES_WEBUI_PASSWORD from the webui .env on the target host —
# never echoes the secret. Exits 0 on match, 1 on no match / failure.
set -euo pipefail

HOST="${1:-}"
PATTERN="${2:-deepseek}"
PORT="${HERMES_WEBUI_PORT:-8787}"

if [ -n "$HOST" ]; then
  scp -q "$0" "$HOST:/tmp/check_webui_models.sh"
  ssh -o BatchMode=yes -o ConnectTimeout=8 "$HOST" \
    "HERMES_WEBUI_PORT=$PORT bash /tmp/check_webui_models.sh '' '$PATTERN'"
  exit $?
fi

WEBUI_DIR="${HERMES_WEBUI_DIR:-$HOME/.hermes/hermes-webui}"
ENV_FILE="$WEBUI_DIR/.env"
PW=$(grep '^HERMES_WEBUI_PASSWORD=' "$ENV_FILE" 2>/dev/null | cut -d= -f2-)
if [ -z "$PW" ]; then
  echo "no HERMES_WEBUI_PASSWORD in $ENV_FILE"
  exit 1
fi

BASE="http://127.0.0.1:$PORT"
CJ=$(mktemp)
trap 'rm -f "$CJ" /tmp/webui_models.json' EXIT

curl -s -m 15 -c "$CJ" -X POST "$BASE/api/auth/login" \
  -H "Content-Type: application/json" -d "{\"password\":\"$PW\"}" >/dev/null 2>&1
curl -s -m 120 -b "$CJ" "$BASE/api/models" > /tmp/webui_models.json

python3 - "$PATTERN" /tmp/webui_models.json <<'PY'
import json, sys
pat = sys.argv[1].lower()
try:
    d = json.load(open(sys.argv[2]))
except Exception as e:
    print("catalog parse fail:", e)
    sys.exit(1)
hits = []
def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items(): walk(v, path + "/" + k)
    elif isinstance(o, list):
        for i, v in enumerate(o): walk(v, path + f"[{i}]")
    else:
        if pat in str(o).lower(): hits.append(f"{path} = {o}")
walk(d)
if hits:
    print(f"MATCH {pat}:")
    for h in hits[:40]: print(" ", h)
    sys.exit(0)
groups = [g.get("provider") for g in d.get("groups", [])] if isinstance(d, dict) else "?"
print(f"NO MATCH for {pat} — catalog groups: {groups}")
sys.exit(1)
PY
