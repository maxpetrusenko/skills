#!/usr/bin/env bash
# Prove that a deployed STATIC ASSET change is reachable by a returning visitor.
#
# Why not just curl the asset: pages are served no-cache but assets are served with a
# 4h max-age, and the browser's cache key is the FULL url including the ?v= query. So the
# edge can hold the new bytes while every returning visitor is still on the old file, and
# a bare-path curl shows the new bytes either way. This script reads the token the PAGES
# reference, fetches THAT url, and asserts the marker is present in what a visitor gets.
#
# Usage: verify-live-asset-token.sh <page-url> <asset-path> <marker> [min-count]
#   verify-live-asset-token.sh https://example.com/sessions /assets/chat.js chat-help
#   verify-live-asset-token.sh https://example.com/ /assets/site.css 'warm-referral' 1
#
# Exit 0 only when the versioned url fetches 200 AND contains the marker.
set -euo pipefail

PAGE="${1:?page url required}"
ASSET="${2:?asset path required, e.g. /assets/chat.js}"
MARKER="${3:?marker string required}"
MIN="${4:-1}"

page_html="$(curl -fsS "$PAGE")"

# The token as the pages actually reference it (allow ../ and absolute forms).
versioned="$(printf '%s' "$page_html" \
  | grep -oE "[./a-zA-Z0-9_-]*${ASSET//\//\\/}\\?v=[0-9A-Za-z._-]+" \
  | head -1 || true)"

if [ -z "$versioned" ]; then
  echo "FAIL: $PAGE does not reference ${ASSET}?v=... at all" >&2
  echo "      an asset with NO query can never bust its cache — give it one" >&2
  exit 1
fi

origin="$(printf '%s' "$PAGE" | grep -oE '^https?://[^/]+')"
url="${origin}/${versioned#../}"
url="$(printf '%s' "$url" | sed 's#//assets#/assets#')"

headers="$(curl -fsSI "$url")"
status="$(printf '%s' "$headers" | head -1 | awk '{print $2}')"
body="$(curl -fsS "$url")"
count="$(printf '%s' "$body" | grep -c -- "$MARKER" || true)"

printf 'page      %s\n' "$PAGE"
printf 'asset url %s\n' "$url"
printf 'status    %s\n' "$status"
printf 'bytes     %s\n' "$(printf '%s' "$body" | wc -c | tr -d ' ')"
printf 'cache     %s\n' "$(printf '%s' "$headers" | grep -i '^cache-control' | tr -d '\r' | head -1)"
printf 'marker    %s x%s\n' "$MARKER" "$count"

if [ "$status" != "200" ] || [ "$count" -lt "$MIN" ]; then
  echo "FAIL: a returning visitor on this token would not see the change" >&2
  exit 1
fi
echo "OK: the versioned asset a visitor's browser requests contains the change"
