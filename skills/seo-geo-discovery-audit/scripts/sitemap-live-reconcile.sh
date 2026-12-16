#!/usr/bin/env bash
# sitemap-live-reconcile.sh — is the live sitemap current, and is every URL in it 200?
#
# Read-only. Usage:
#   scripts/sitemap-live-reconcile.sh [site-url] [repo-dir] [sitemap-path-in-repo]
# Defaults: https://tantrastudio.app  ~/Desktop/Projects/tantraStudio  site/sitemap.xml
#
# WHY THIS EXISTS
#   Two traps manufacture a fake "we lost URLs" / "crawl trust is broken" finding:
#     1. A clean `git status` does NOT mean the checkout is current. A tree sat 192
#        commits behind origin/main, so site/sitemap.xml looked like it had dropped 31
#        live URLs while origin/main and live were byte-identical. This script always
#        reads origin/main, never the working tree.
#     2. A single non-200 in the sitemap reads as a defect. Usually it is the
#        trailing-slash rule (/blog -> 308), which is correct behaviour.
#   Run this before claiming either finding.
set -uo pipefail

SITE="${1:-https://tantrastudio.app}"
REPO="${2:-$HOME/Desktop/Projects/tantraStudio}"
SM_PATH="${3:-site/sitemap.xml}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

cd "$REPO" 2>/dev/null || { echo "no repo at $REPO" >&2; exit 1; }
git fetch origin --quiet 2>/dev/null || true

loc() { grep -o '<loc>[^<]*</loc>' | sed 's/<[^>]*>//g' | sort; }

echo "=== working tree vs origin/main ==="
BEHIND=$(git log --oneline HEAD..origin/main 2>/dev/null | wc -l | tr -d ' ')
HEAD_SHA=$(git rev-parse --short HEAD 2>/dev/null)
MAIN_SHA=$(git rev-parse --short origin/main 2>/dev/null)
printf '  HEAD=%s  origin/main=%s  behind=%s commit(s)\n' "$HEAD_SHA" "$MAIN_SHA" "$BEHIND"
if [ "${BEHIND:-0}" -gt 0 ]; then
  echo "  WARNING: the working tree is stale; any file read from it can fake a defect."
  echo "           read files with: git show origin/main:<path>"
fi

echo
echo "=== live sitemap vs origin/main sitemap ==="
curl -sS --max-time 30 "$SITE/sitemap.xml" | loc > "$TMP/live.txt"
git show "origin/main:$SM_PATH" 2>/dev/null | loc > "$TMP/main.txt"
printf '  live=%s  origin/main:%s=%s\n' \
  "$(wc -l < "$TMP/live.txt" | tr -d ' ')" "$SM_PATH" "$(wc -l < "$TMP/main.txt" | tr -d ' ')"
if diff -q "$TMP/live.txt" "$TMP/main.txt" >/dev/null 2>&1; then
  echo "  IDENTICAL"
else
  echo "  --- LIVE only (on the site, absent from origin/main) ---"
  comm -23 "$TMP/live.txt" "$TMP/main.txt" | sed 's/^/    /'
  echo "  --- origin/main only (in the repo, not served live) ---"
  comm -13 "$TMP/live.txt" "$TMP/main.txt" | sed 's/^/    /'
fi

echo
echo "=== status sweep: every live sitemap URL ==="
xargs -P 12 -I{} sh -c 'code=$(curl -sS -o /dev/null -w "%{http_code}" --max-time 25 "{}"); [ "$code" != "200" ] && printf "  %s  %s\n" "$code" "{}"' \
  < "$TMP/live.txt" 2>/dev/null
cat <<'NOTE'
  (no lines above = every URL answered 200)
  EXPECTED non-200: the blog index answering 308 (trailing-slash rule). Do not "fix" it.
NOTE
