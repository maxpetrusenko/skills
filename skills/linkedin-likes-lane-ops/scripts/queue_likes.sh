#!/bin/bash
# Sequential likes queue for 2026-10-15 r1 with stop rules.
# usage: bash queue_likes.sh <id1> <id2> ...
set -u
cd "$(dirname "$0")" || exit 1
mkdir -p logs
S1=/Users/maxsmacmini/.hermes/scripts/state/linkedin-lane.STOP
S2=/Users/maxsmacmini/.hermes/scripts/state/linkedin-likes.STOP
TIMEOUT_CMD=""
if command -v gtimeout >/dev/null 2>&1; then TIMEOUT_CMD="gtimeout -k 10 500"; fi
echo "QUEUE_START $(date '+%H:%M:%S') n=$# timeout_cmd=[$TIMEOUT_CMD]"
nf_streak=0
for id in "$@"; do
  if test -e "$S1" || test -e "$S2"; then echo "QUEUE_STOP_STOPFILE"; break; fi
  echo "=== QUEUE $(date '+%H:%M:%S') START $id"
  $TIMEOUT_CMD bash like_persist.sh targets.tsv "$id" 2>&1 | tee "logs/$id.log" | tail -45
  rc=${PIPESTATUS[0]}
  echo "=== QUEUE $(date '+%H:%M:%S') END $id rc=$rc"
  printf '%s\t%s\t%s\n' "$(date '+%H:%M:%S')" "$id" "$rc" >> queue_summary.tsv
  case "$rc" in
    0) nf_streak=0 ;;
    5) echo "QUEUE_SKIP $id (state/text mismatch; continuing)"; nf_streak=0 ;;
    4) nf_streak=$((nf_streak+1)); echo "QUEUE_NOTFOUND $id streak=$nf_streak"; if [ $nf_streak -ge 2 ]; then echo "QUEUE_STOP_TWO_NOTFOUND"; break; fi ;;
    *) echo "QUEUE_ABORT $id rc=$rc"; break ;;
  esac
done
echo "QUEUE_DONE $(date '+%H:%M:%S')"
