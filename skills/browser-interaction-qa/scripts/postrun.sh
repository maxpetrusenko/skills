#!/bin/bash
# Waits for the benchmark matrix to finish, then regenerates the report and runs
# the full test suite. Detached chain so the orchestrator stays thin.
set -u
cd "$(dirname "$0")/.." || exit 1
LOG=bench/postrun.log
: > "$LOG"

echo "waiting for MATRIX DONE ..." >> "$LOG"
for i in $(seq 1 240); do
  grep -q "MATRIX DONE" bench/matrix.log 2>/dev/null && break
  sleep 15
done
echo "matrix settled at $(date +%H:%M:%S)" >> "$LOG"

echo "=== bench_report ===" >> "$LOG"
.venv/bin/python scripts/bench_report.py >> "$LOG" 2>&1
echo "rc=$?" >> "$LOG"

echo "=== pytest (unit) ===" >> "$LOG"
.venv/bin/python -m pytest tests/test_human_model.py -q >> "$LOG" 2>&1
echo "rc=$?" >> "$LOG"

echo "=== pytest (integration, real Chrome) ===" >> "$LOG"
.venv/bin/python -m pytest tests/test_integration.py -q >> "$LOG" 2>&1
echo "rc=$?" >> "$LOG"

echo "=== result inventory ===" >> "$LOG"
ls -1 bench/results/*.json >> "$LOG" 2>&1
echo "POSTRUN DONE $(date +%H:%M:%S)" >> "$LOG"
