#!/bin/bash
# Sweep Max's feed top-down for likes lane 2026-10-15 r1.
set -u
D="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$D" || exit 1
source ./ab_lib.sh
stop_check || { echo STOP_PRESENT; exit 3; }
STEPS="${1:-36}"
AB tab engage-likes >/dev/null
ensure_recent2 || { echo SWEEP_SORT_FAILED; exit 5; }
AB eval '(() => { const m = document.querySelector("main"); m.scrollTop = 0; m.dispatchEvent(new Event("scroll")); return "top"; })()' >/dev/null
AB wait 900 >/dev/null
: > sweep.log
for i in $(seq 1 "$STEPS"); do
  stop_check || { echo STOP_PRESENT_MIDSWEEP; exit 3; }
  R=$(AB eval "$(cat scan_step.js)")
  OUT=$(printf '%s' "$R" | LIKE_SCAN_DIR="$D" python3 filter_cards.py 2>>sweep_err.log)
  SUM=$(echo "$OUT" | grep '^SUMMARY' || echo "SUMMARY_missing")
  CAND=$(echo "$OUT" | grep -c '^CAND ' || true)
  echo "STEP|$i|$SUM|cands=$CAND" | tee -a sweep.log
  AB eval '(() => { const m = document.querySelector("main"); m.scrollTop += 900; m.dispatchEvent(new Event("scroll")); return "sc"; })()' >/dev/null
  AB wait 1000 >/dev/null
done
echo "SWEEP_DONE steps=$STEPS cand_total=$(wc -l < candidates.jsonl | tr -d ' ')"
