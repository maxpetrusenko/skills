#!/bin/bash
# Open own engage-likes tab, verify auth + Recent sort for likes lane 2026-10-12 r1.
set -u
D="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$D" || exit 1
source ./ab_lib.sh
stop_check || { echo "STOP_PRESENT"; exit 3; }
AB tab new --label engage-likes https://www.linkedin.com/feed/
AB wait 6000
AB tab list
AB tab engage-likes
echo "URL: $(AB eval 'location.href')"
echo "TITLE: $(AB eval 'document.title')"
echo "AUTH: $(AB eval '(() => { const href=location.href; const login=/authwall|\/login|checkpoint|challenge/i.test(href); const form=!!document.querySelector("input#username,.login__form"); const main=!!document.querySelector("main"); return "AUTH|"+href+"|login="+login+"|form="+form+"|main="+main; })()')"
AB open "https://www.linkedin.com/in/me/"
AB wait 5000
echo "ME_URL: $(AB eval 'location.href')"
AB open "https://www.linkedin.com/feed/"
AB wait 5000
ensure_recent2
echo "SORTNOW: $(AB eval "$SORTNOW_JS")"
echo "DONE_OPEN_CHECK"
