#!/usr/bin/env bash
# rdap-check.sh — batch domain availability/state probe via RDAP.
# Usage: rdap-check.sh <domain> [<domain> ...]
# Output: name: AVAILABLE (404) | STATUS (200) | UNKNOWN (code)
# Requires: curl, python3.
# 404 = available; 200 = registered (prints status array); anything else = probe issue.

set -u

if [ "$#" -eq 0 ]; then
  echo "Usage: $0 <domain> [<domain> ...]" >&2
  exit 1
fi

pick_endpoint() {
  local d="$1" tld
  tld="${d##*.}"
  case "$tld" in
    com|net) echo "https://rdap.verisign.com/${tld}/v1/domain/$d" ;;
    app|dev|page|new) echo "https://rdap.nic.google/rdap/domain/$d" ;;
    studio|love|energy|buzz|guru|rest|solutions|today|life|world|online|site|website|space|tech|digital|center|care|club|coach|company|computer|design|email|express|fans|foundation|fun|host|immo|link|live|media|mobi|one|pics|pictures|press|pro|realty|report|review|shop|social|software|store|supply|systems|team|training|video|wiki|work)
      echo "https://rdap.identitydigital.services/rdap/domain/$d" ;;
    *) echo "https://rdap.org/domain/$d" ;;
  esac
}

for d in "$@"; do
  ep="$(pick_endpoint "$d")"
  code=$(curl -s -o "/tmp/rdap_${d}.json" -w "%{http_code}" -m 20 "$ep" 2>/dev/null)
  if [ "$code" = "404" ]; then
    printf "%-32s AVAILABLE\n" "$d"
  elif [ "$code" = "200" ]; then
    st=$(python3 -c "
import json,sys
try:
    d=json.load(open('/tmp/rdap_${d}.json'))
    print(d.get('status',['registered'])[0] if d.get('status') else 'registered')
except Exception:
    print('registered')
" 2>/dev/null)
    printf "%-32s %s\n" "$d" "$st"
  else
    printf "%-32s UNKNOWN (HTTP %s)\n" "$d" "$code"
  fi
done
