#!/bin/bash
# Clean benchmark: archives every previous result, then runs the full matrix
# once, on one text, two seeds, sequentially. Anything that cannot be compared
# with the rest is dropped by bench_report.py, not averaged in.
set -u
cd "$(dirname "$0")/.."
ROOT="$PWD"
PY="$ROOT/.venv/bin/python"
TEXT="$ROOT/scripts/app/bench_text.txt"
LOG="$ROOT/bench/matrix.log"
STAMP=$(date +%Y%m%d-%H%M%S)
ARCHIVE="$ROOT/bench/_archive_$STAMP"

mkdir -p "$ARCHIVE/results" "$ARCHIVE/traces"
mv "$ROOT"/bench/results/*.json "$ARCHIVE/results/" 2>/dev/null
mv "$ROOT"/bench/results/*.png  "$ARCHIVE/results/" 2>/dev/null
mv "$ROOT"/bench/traces/*       "$ARCHIVE/traces/"  2>/dev/null
: > "$LOG"
echo "archived previous runs to $ARCHIVE" >> "$LOG"
pkill -f "scripts/app/serve.py" 2>/dev/null
sleep 1
"$PY" scripts/app/serve.py --port 8811 >> "$LOG" 2>&1 &
SERVER_PID=$!
sleep 2
echo "server pid $SERVER_PID; text=$TEXT ($(wc -c < "$TEXT") bytes)" >> "$LOG"

run() {
  local label="$1"; shift
  local t0=$(date +%s)
  echo "=== $label  $(date +%H:%M:%S)" >> "$LOG"
  ( timeout 480 "$@" >> "$LOG" 2>&1 )
  local rc=$?
  echo "--- $label rc=$rc $(( $(date +%s) - t0 ))s  $(date +%H:%M:%S)" >> "$LOG"
}

for prof in careful rushed; do
  case "$prof" in
    careful) seed=42 ;;
    rushed)  seed=77 ;;
  esac
  run "playwright/$prof"    "$PY" scripts/runners/run_playwright.py    --profile "$prof" --mode compose --target txt-area --seed "$seed" --text-file "$TEXT"
  run "cdp/$prof"           "$PY" scripts/runners/run_cdp.py           --profile "$prof" --mode compose --target txt-area --seed "$seed" --text-file "$TEXT"
  run "puppeteer/$prof"     node  scripts/runners/run_puppeteer.mjs    --profile "$prof" --mode compose --target txt-area --seed "$seed" --text-file "$TEXT"
  run "selenium/$prof"      "$PY" scripts/runners/run_selenium.py      --profile "$prof" --mode compose --target txt-area --seed "$seed" --text-file "$TEXT"
  run "selenium_bidi/$prof" "$PY" scripts/runners/run_selenium_bidi.py --profile "$prof" --mode compose --target txt-area --seed "$seed" --text-file "$TEXT"
done

run "pw_jslane/plain"   "$PY" scripts/runners/run_playwright_jslane.py --profile careful --mode compose --target txt-area  --seed 42 --text-file "$TEXT"
run "pw_jslane/react"   "$PY" scripts/runners/run_playwright_jslane.py --profile careful --mode compose --target txt-react --seed 42 --text-file "$TEXT"
run "rrweb/careful"     "$PY" scripts/runners/run_rrweb.py          --profile careful --mode compose --target txt-area --seed 42 --text-file "$TEXT"
run "browseruse/probe"  "$PY" scripts/runners/run_browser_use.py    --profile careful --mode compose --seed 42 --text-file "$TEXT"

kill $SERVER_PID 2>/dev/null
echo "=== MATRIX DONE $(date +%H:%M:%S)" >> "$LOG"
"$PY" scripts/bench_report.py >> "$LOG" 2>&1
echo "=== REPORT DONE $(date +%H:%M:%S)" >> "$LOG"
