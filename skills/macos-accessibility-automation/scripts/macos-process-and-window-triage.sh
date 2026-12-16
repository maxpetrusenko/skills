#!/usr/bin/env bash
# Read-only triage: which processes match a pattern, who owns a port, and which GUI windows
# exist without a Dock entry (LSUIElement apps, accessory-policy AppKit windows).
# Prints evidence only - it never kills anything. Read the command lines, then kill by PID.
#
#   ./macos-process-and-window-triage.sh <process-pattern> [port ...]
set -uo pipefail

PATTERN="${1:?usage: $0 <process-pattern> [port ...]}"
shift || true

echo "== processes matching: $PATTERN =="
ps -ax -o pid,ppid,lstart,command | grep -i -- "$PATTERN" | grep -v -- "grep -i" || echo "none"

echo
echo "== orphaned capture helpers holding mic/camera =="
pgrep -fl ffmpeg || echo "none"

for p in "$@"; do
  echo
  echo "== port $p =="
  lsof -nP -iTCP:"$p" -sTCP:LISTEN 2>/dev/null || echo "free"
  for pid in $(lsof -nP -tiTCP:"$p" -sTCP:LISTEN 2>/dev/null); do
    echo "  owner -> $(ps -p "$pid" -o pid=,ppid=,command= | sed 's/^ *//')"
  done
  curl -s -m 3 -o /dev/null -w "  http://127.0.0.1:$p/ -> %{http_code}\n" "http://127.0.0.1:$p/" 2>/dev/null || true
done

echo
echo "== GUI windows owned by interpreter/helper processes (Quartz) =="
PY=""
for cand in "$HOME/.hermes/hermes-agent/venv/bin/python" /opt/homebrew/bin/python3 python3; do
  if command -v "$cand" >/dev/null 2>&1 && "$cand" -c 'import Quartz' 2>/dev/null; then PY="$cand"; break; fi
done
if [ -z "$PY" ]; then
  echo "no interpreter with pyobjc found - borrow one from a project venv that has it"
else
  echo "using $PY"
  "$PY" - <<'PY'
import Quartz
wl = Quartz.CGWindowListCopyWindowInfo(Quartz.kCGWindowListOptionAll, Quartz.kCGNullWindowID)
rows = []
for w in wl:
    owner = w.get("kCGWindowOwnerName") or ""
    if owner.lower() in ("python", "python3") or "driver" in owner.lower():
        b = w.get("kCGWindowBounds", {})
        rows.append((owner, w.get("kCGWindowName"), int(b.get("Width", 0)),
                     int(b.get("Height", 0)), w.get("kCGWindowLayer"),
                     w.get("kCGWindowIsOnscreen")))
print("\n".join(str(r) for r in rows) if rows else "none")
PY
fi
