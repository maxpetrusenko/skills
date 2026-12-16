#!/usr/bin/env bash
# Run the complete Medium gate suite and report honest exit codes.
# Usage: run-all-medium-gates.sh <article.md>
# Usage: run-all-medium-gates.sh <article.md> <script_dir>
#  - <script_dir> defaults to the medium-article-pipeline-ops/scripts dir.
#
# Why this exists: the Medium pipeline has NINE gates, not two. Reporting PASS
# after only structure-gate + anti-slop is a false pass (2026-09-04,
# youtube-diamond-scam-collapsing-qf78spqj37o: structure/anti-slop passed
# vacuously while narrative, title, and the image gates all failed).
#
# IMPORTANT: must NOT pipe a gate through tail/grep and read $?  -- the pipe
# swallows the gate's exit code. This script runs each gate unhooked and
# captures the real rc.
set -uo pipefail

article="${1:?usage: run-all-medium-gates.sh <article.md> [script_dir]}"
export SCRIPT_DIR="${2:-$HOME/.hermes/skills/content-publishing/medium-article-pipeline-ops/scripts}"

# Real gate scripts (0 = pass). claim-verification is ADVISORY (content-blind
# URL-only LLM judge that over-fires; the accepted collapse article fails it too).
gates=(
  medium-structure-gate.py
  medium-narrative-gate.py
  medium-craft-gate-lint.py
  medium-title-simplicity-gate.py
  medium-consistency-gate.py
  medium-article-audit.py
  medium-image-face-gate.py
  medium-image-quality-gate.py
)

pass=0; fail=0
for g in "${gates[@]}"; do
  python3 "$SCRIPT_DIR/$g" "$article" > /tmp/mg_"$g".txt 2>&1
  rc=$?
  label=$(grep -m1 -oE 'PASS|FAIL|BLOCKED' /tmp/mg_"$g".txt || echo "exit=$rc")
  if [ "$rc" -eq 0 ]; then pass=$((pass+1)); else fail=$((fail+1)); fi
  printf '%-32s %-10s exit=%s\n' "$g" "$label" "$rc"
done

echo
printf 'BLOCKING GATES: %s passed, %s failed\n' "$pass" "$fail"
if [ "$fail" -gt 0 ] && [ "$fail" -lt 8 ]; then
  echo 'One or more blocking gates failed. Open the per-gate /tmp/mg_*.txt files and fix before export.'
fi

# image-quality-gate's per-image content-match score is LLM-generated and
# NON-DETERMINISTIC (wobbles run-to-run). If it shows as failed, re-run it once
# before trusting the FAIL — the image may match fine (2026-09-04: body image
# scored 7.0 one run, 8.0 the next, flipping the whole gate). Never chase a
# single run's vision delta when re-running resolves it.
if grep -q '^FAIL' /tmp/mg_medium-image-quality-gate.py.txt 2>/dev/null; then
  echo
  echo '<< note: image-quality-gate FAILed this run, but its content-match score is NON-DETERMINISTIC >>'
  echo '   Re-run it once: python3 "$SCRIPT_DIR/medium-image-quality-gate.py" "$article"' 
  echo '   If the re-run passes, the original FAIL was a vision-model wobble, not a real image defect.'
fi

if [ -f "$SCRIPT_DIR/medium-claim-verification-gate.py" ]; then
  echo
  echo '<< claim-verification-gate (ADVISORY -- see SKILL.md; do not ship-block on it) >>'
  python3 "$SCRIPT_DIR/medium-claim-verification-gate.py" "$article" 2>&1 | head -3
fi

# Also surface the anti-slop prose check (a currency gate for Max's pipeline).
aslop="$HOME/.hermes/skills/content-publishing/anti-slop-prose-check/scripts/anti_slop_check.py"
if [ -f "$aslop" ]; then
  echo
  echo '<< anti-slop prose check >>'
  python3 "$aslop" "$article" 2>/dev/null | python3 -c "import sys,json; d=json.load(sys.stdin); print('em_dashes:',d['em_dashes'],'| glue:',d['glue_pivots'],'| source_framing:',d['source_framing_refs'],'| meta_lines:',d['meta_lines'],'| issues:',d['issues'])" || true
fi
