#!/bin/bash
# One-shot finisher, safe to leave unattended:
#   1. wait for the in-flight matrix to write its MATRIX DONE marker
#   2. archive those results and run the clean matrix (fresh text/seeds, fixed runners)
#   3. regenerate the comparison table
#   4. run the full test suite (model + real-Chrome integration)
set -u
ROOT="/Users/maxpetrusenko/.hermes/skills/software-development/browser-interaction-qa"
cd "$ROOT" || exit 1
LOG="$ROOT/bench/final_run.log"
: > "$LOG"
PY="$ROOT/.venv/bin/python"

echo "waiting for in-flight matrix ... $(date +%H:%M:%S)" >> "$LOG"
for _ in $(seq 1 200); do
  if grep -q "MATRIX DONE" "$ROOT/bench/matrix.log" 2>/dev/null; then break; fi
  sleep 10
done
echo "in-flight matrix settled $(date +%H:%M:%S)" >> "$LOG"

echo "=== clean matrix ===" >> "$LOG"
bash "$ROOT/scripts/clean_matrix.sh" >> "$LOG" 2>&1
echo "clean matrix rc=$? $(date +%H:%M:%S)" >> "$LOG"

echo "=== report ===" >> "$LOG"
"$PY" "$ROOT/scripts/bench_report.py" >> "$LOG" 2>&1
echo "report rc=$?" >> "$LOG"

echo "=== pytest (unit + integration) ===" >> "$LOG"
"$PY" -m pytest "$ROOT/tests" -q >> "$LOG" 2>&1
echo "pytest rc=$?" >> "$LOG"

echo "=== FINAL DONE $(date +%H:%M:%S) ===" >> "$LOG"
