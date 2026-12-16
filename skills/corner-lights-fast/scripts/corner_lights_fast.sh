#!/usr/bin/env bash
set -euo pipefail

ACTION="${1:-}"
TIMEOUT="${CORNER_LIGHTS_TIMEOUT:-5}"
VERIFY_TIMEOUT="${CORNER_LIGHTS_VERIFY_TIMEOUT:-35}"
REMOTE_HOST="${CORNER_LIGHTS_HOST:-maxiclaw}"
REMOTE_SCRIPT="/tmp/hermes_corner_lights_${ACTION:-unknown}.command"
REMOTE_LOG="/Users/maxsmacmini/.hermes/logs/corner-lights-${ACTION:-unknown}-$(date +%Y%m%d-%H%M%S).log"

case "$ACTION" in
  on|off|purple|white|red|green|blue|hex:*) ;;
  \#??????) ;;
  *) echo "usage: $0 {on|off|purple|white|red|green|blue|#rrggbb|hex:#rrggbb}" >&2; exit 2 ;;
esac

cat > /tmp/hermes_corner_lights_payload.command <<EOF
#!/usr/bin/env bash
set -euo pipefail
export HOME="/Users/maxsmacmini"
export PATH="/usr/local/bin:/opt/homebrew/bin:/Users/maxsmacmini/.local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
mkdir -p "\$HOME/.hermes/logs"
{
  echo "start \$(date '+%Y-%m-%dT%H:%M:%S%z')"
  if [ -x "\$HOME/.hermes/ble-venv/bin/python" ]; then
    "\$HOME/.hermes/ble-venv/bin/python" "\$HOME/.hermes/skills/smart-home/house-lights/scripts/house_lights_ble.py" tall-round-corner-lamp "$ACTION" --timeout "$TIMEOUT"
  else
    /Users/maxsmacmini/.local/bin/uvx --with bleak python "\$HOME/.hermes/skills/smart-home/house-lights/scripts/house_lights_ble.py" tall-round-corner-lamp "$ACTION" --timeout "$TIMEOUT"
  fi
  echo "done \$(date '+%Y-%m-%dT%H:%M:%S%z')"
} >> "$REMOTE_LOG" 2>&1
EOF

chmod +x /tmp/hermes_corner_lights_payload.command
scp -q /tmp/hermes_corner_lights_payload.command "$REMOTE_HOST:$REMOTE_SCRIPT"
ssh -o BatchMode=yes -o ConnectTimeout=8 "$REMOTE_HOST" "zsh -lc 'chmod +x "$REMOTE_SCRIPT"; open -a Terminal "$REMOTE_SCRIPT"'" >/dev/null 2>&1 || true
end=$((SECONDS + VERIFY_TIMEOUT))
out=""
while [ "$SECONDS" -lt "$end" ]; do
  out="$(ssh -o BatchMode=yes -o ConnectTimeout=8 "$REMOTE_HOST" "zsh -lc '[ -f "$REMOTE_LOG" ] || exit 1; echo "$REMOTE_LOG"; tail -100 "$REMOTE_LOG"'" 2>/dev/null || true)"
  if printf '%s\n' "$out" | grep -q '^done '; then
    printf '%s\n' "$out"
    exit 0
  fi
  sleep 1
done
printf '%s\n' "$out"
echo "corner lights command did not finish within ${VERIFY_TIMEOUT}s; latest log above" >&2
exit 1
