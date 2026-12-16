#!/bin/bash
# Sequential queue runner for like2.sh over target ids.
# usage: bash run_batch2.sh <id1> <id2> ...
set -u
cd "$(dirname "$0")" || exit 1
echo "QUEUE2_START $(date '+%H:%M:%S') n=$#"
for id in "$@"; do
  echo "=== QUEUE2 $(date '+%H:%M:%S') START $id"
  MAXTRIES=40 bash like2.sh targets.tsv "$id" 2>&1
  rc=$?
  echo "=== QUEUE2 $(date '+%H:%M:%S') END $id rc=$rc"
  if [ "$rc" -eq 3 ]; then echo "QUEUE2_STOP_STOPFILE"; break; fi
  if [ "$rc" -eq 9 ]; then echo "QUEUE2_STOP_OTHERLANE"; break; fi
done
echo "QUEUE2_DONE $(date '+%H:%M:%S')"
