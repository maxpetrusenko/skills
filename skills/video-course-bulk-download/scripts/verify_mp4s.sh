#!/usr/bin/env bash
# verify_mp4s.sh <dir>
# ffprobe every .mp4 under <dir>, flag stubs (<30s), unreadable, and unreadable output.
# Use after a bulk download to confirm no 6-second Panda stubs slipped in.
set -uo pipefail
dir="${1:-.}"
total=0; size=0; bad=0; stub=0
while IFS= read -r -d '' f; do
  dur=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$f" 2>/dev/null || true)
  sz=$(stat -f%z "$f" 2>/dev/null || stat -c%s "$f" 2>/dev/null || echo 0)
  total=$((total+1)); size=$((size+sz))
  flag=""
  if [ -z "$dur" ]; then flag="UNREADABLE"; bad=$((bad+1)); fi
  if awk "BEGIN{exit !(${dur:-0} <= 30)}" 2>/dev/null; then flag="${flag} STUB"; stub=$((stub+1)); fi
  if awk "BEGIN{exit !($sz < 2097152)}" 2>/dev/null; then flag="${flag} SMALL"; bad=$((bad+1)); fi
  printf "%-60s %8sMB %9.1fs %s\n" "$(basename "$f")" "$(echo "scale=1;$sz/1048576"|bc)" "${dur:-0}" "$flag"
done < <(find "$dir" -name '*.mp4' -print0)
echo "---- TOTAL: $total files, $(echo "scale=1;$size/1073741824"|bc) GB, $stub stub(s), $bad problem(s)"
