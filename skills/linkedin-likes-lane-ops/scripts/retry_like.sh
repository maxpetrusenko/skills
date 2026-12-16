#!/bin/bash
# Retry a like across feed reloads: under feed rotation a NOTFOUND often means
# "card not in this sample", not "gone". Reload refreshes the sample; re-sweep before giving up.
# Prereqs in the run dir (D): targets.tsv, ab_lib.sh, do_like.sh, like_one.sh, scan_step.js
# usage: D=<lane run dir> bash retry_like.sh <id> <mt> [tries]
set -u
D="${D:-$(pwd)}"
cd "$D" || exit 1
source ./ab_lib.sh
ID="$1"; MT="${2:-44}"; TRIES="${3:-2}"
for t in $(seq 1 "$TRIES"); do
  stop_check || { echo "STOP_PRESENT before $ID"; exit 3; }
  echo "== TRY $t/$TRIES for $ID (mt=$MT) =="
  OUT=$(bash ./do_like.sh "$ID" "$MT" 2>&1); RC=$?
  echo "$OUT" | tail -14
  case $RC in
    0) echo "RETRY_RESULT|$ID|OK_try$t"; exit 0;;
    4|7) echo "RETRY_MISS_try$t"
       AB tab engage-likes >/dev/null
       AB reload >/dev/null; AB wait 5000 >/dev/null
       ensure_recent2 >/dev/null 2>&1 || true
       ;;
    *) echo "RETRY_RESULT|$ID|RC$RC_try$t"; exit $RC;;
  esac
done
echo "RETRY_RESULT|$ID|EXHAUSTED"
exit 4
