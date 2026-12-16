#!/bin/bash
# Snapshot the live social-poster SQLite DB from the VPS and print the diagnostic views:
# recent published posts (with correct mixed-format timestamps), enabled schedules, feed sources.
# Usage: bash query-recent-posts.sh [limit]
set -euo pipefail
LIMIT="${1:-15}"
HOST="${SP_VPS_HOST:-max-vps}"
VOL="${SP_VOLUME:-ch6cjsgcqn6afd5052etgvwn-data}"

echo "==> Copying DB (db + wal + shm) from ${HOST}:${VOL} ..."
scp "${HOST}:/var/lib/docker/volumes/${VOL}/_data/social-poster.db"* /tmp/ >/dev/null 2>&1

echo
echo "==> Recent published posts (top ${LIMIT})"
sqlite3 -readonly /tmp/social-poster.db \
  "SELECT title, substr(content,1,120), source_url,
          CASE WHEN published_at > 1000000000000 THEN datetime(published_at/1000,'unixepoch')
               ELSE datetime(published_at,'unixepoch') END AS pub
   FROM posts
   WHERE status IN ('published','partial_failure') AND published_at IS NOT NULL
   ORDER BY published_at DESC
   LIMIT ${LIMIT};"

echo
echo "==> Enabled schedules"
sqlite3 -readonly -header -column /tmp/social-poster.db \
  "SELECT id, name, job_type, enabled FROM schedules WHERE enabled = 1;"

echo
echo "==> Feed sources (name | url | enabled | weight | updated)"
sqlite3 -readonly -header -column /tmp/social-poster.db \
  "SELECT name, url, enabled, weight,
          datetime(COALESCE(updated_at, created_at)/1000,'unixepoch') AS updated
   FROM rss_sources
   ORDER BY weight DESC
   LIMIT 30;"

echo
echo "==> X liked autopost latest state (via health)"
curl -sL -m 20 https://social.maxpetrusenko.com/api/health 2>/dev/null \
  | python3 -c "import json,sys; d=json.load(sys.stdin); r=d.get('xLikedAutopost',{}).get('latestRun',{}); print('enabled:', d.get('xLikedAutopost',{}).get('enabled')); print('latest:', r.get('status'), '-', r.get('error')); print('queue total:', d.get('xLikedAutopost',{}).get('queue',{}).get('totalCount'))" 2>/dev/null || true
