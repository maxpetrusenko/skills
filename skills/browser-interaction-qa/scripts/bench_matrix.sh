#!/bin/bash
# Benchmark matrix: every viable runner x {careful/compose, rushed/compose}
# Runs are SEQUENTIAL on purpose — parallel browsers distort timing fidelity,
# which is one of the things being measured. Log: bench/matrix.log
set -u
cd "$(dirname "$0")/.."
ROOT="$PWD"
PY="$ROOT/.venv/bin/python"
TEXT="$ROOT/scripts/app/bench_text.txt"
LOG="$ROOT/bench/matrix.log"
: > "$LOG"

# make sure the app server is up and stays up for the whole matrix
"$PY" scripts/app/serve.py --port 8811 >> "$LOG" 2>&1 &
SERVER_PID=$!
sleep 2
echo "server pid $SERVER_PID" >> "$LOG"

run() {  # label, cmd...
  local label="$1"; shift
  echo "=== $label  $(date +%H:%M:%S)" >> "$LOG"
  ( timeout 420 "$@" >> "$LOG" 2>&1 )
  local rc=$?
  echo "--- $label rc=$rc $(date +%H:%M:%S)" >> "$LOG"
}

for prof in careful rushed; do
  case "$prof" in
    careful) seed=42 ;;
    rushed)  seed=77 ;;
  esac

  run "playwright/$prof"      "$PY" scripts/runners/run_playwright.py       --profile "$prof" --mode compose --target txt-area --seed "$seed" --text-file "$TEXT"
  run "cdp/$prof"             "$PY" scripts/runners/run_cdp.py              --profile "$prof" --mode compose --target txt-area --seed "$seed" --text-file "$TEXT"
  run "puppeteer/$prof"       node  scripts/runners/run_puppeteer.mjs       --profile "$prof" --mode compose --target txt-area --seed "$seed" --text-file "$TEXT"
  run "selenium/$prof"        "$PY" scripts/runners/run_selenium.py         --profile "$prof" --mode compose --target txt-area --seed "$seed" --text-file "$TEXT"
  run "selenium_bidi/$prof"   "$PY" scripts/runners/run_selenium_bidi.py    --profile "$prof" --mode compose --target txt-area --seed "$seed" --text-file "$TEXT"
  # both targets: the plain textarea records what a JS lane can do, the React
  # field records where it fails, and the table needs both rows to say that
  run "pw_jslane/$prof plain" "$PY" scripts/runners/run_playwright_jslane.py --profile "$prof" --mode compose --target txt-area --seed "$seed" --text-file "$TEXT"
  run "pw_jslane/$prof react" "$PY" scripts/runners/run_playwright_jslane.py --profile "$prof" --mode compose --target txt-react --seed "$seed" --text-file "$TEXT"
done

# rrweb: recorder/replayer, measured once (replay is O(events))
run "rrweb/careful" "$PY" scripts/runners/run_rrweb.py --profile careful --mode compose --target txt-area --seed 42 --text-file "$TEXT"
# browser_use: probe only (documented API findings, no invented numbers)
run "browseruse/careful" "$PY" scripts/runners/run_browser_use.py --profile careful --mode compose --seed 42 --text-file "$TEXT"

kill $SERVER_PID 2>/dev/null
echo "=== MATRIX DONE $(date +%H:%M:%S)" >> "$LOG"
