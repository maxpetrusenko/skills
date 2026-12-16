#!/usr/bin/env bash
# Read-only sitemap freshness sweep: is each sitemap a usable recrawl signal?
#
# Usage: sitemap-freshness-sweep.sh [host ...]      (no args = Max's portfolio)
#
# Per host prints: HTTP status, <loc> count, number of distinct <lastmod> values, newest
# value, and a VERDICT naming the failure shape:
#   sitemap-<code>  -> not 200 (404 = the site advertises no sitemap; nothing to submit)
#   empty           -> 200 with zero <loc>
#   no-lastmod      -> no freshness signal at all
#   single-date     -> every URL claims one date: derived-from-now, or a literal that never moves
#   stale(Nd)       -> newest lastmod older than STALE_DAYS (default 30)
#   ok
#
# Never mutates anything. Network-only, safe against production.
set -uo pipefail

STALE_DAYS="${STALE_DAYS:-30}"

hosts=("$@")
if [ "${#hosts[@]}" -eq 0 ]; then
  hosts=(www.maxpetrusenko.com tantrastudio.app geo-analyzer.com agent-persona.org \
         clawposter.app miamicontactimprov.com www.mindfoldsanctuary.com \
         smmagent.app smmclaw.app southfloridaqigong.com unfollow-x.com)
fi

for h in "${hosts[@]}"; do
  cb=$(date -u +%s)
  body=$(curl -skL --max-time 25 "https://$h/sitemap.xml?cb=$cb")
  code=$(curl -skL --max-time 25 -o /dev/null -w '%{http_code}' "https://$h/sitemap.xml?cb=$cb")
  printf '%s\n' "$body" | HOST="$h" CODE="$code" STALE_DAYS="$STALE_DAYS" python3 - <<'PY'
import datetime, os, re, sys

host = os.environ["HOST"]
code = os.environ["CODE"]
stale_days = int(os.environ["STALE_DAYS"])
body = sys.stdin.read()

locs = re.findall(r"<loc>", body)
dates = [d.strip() for d in re.findall(r"<lastmod>([^<]+)", body)]

verdict = "ok"
if code != "200":
    verdict = "sitemap-%s" % code
elif not locs:
    verdict = "empty"
elif not dates:
    verdict = "no-lastmod"
else:
    uniq = sorted(set(dates))
    if len(uniq) == 1 and len(dates) > 1:
        verdict = "single-date"
    else:
        try:
            age = (datetime.date.today() - datetime.date.fromisoformat(uniq[-1][:10])).days
        except ValueError:
            age = None
        if age is not None and age > stale_days:
            verdict = "stale(%dd)" % age

print("  %-26s http=%-4s urls=%-5s lastmod_values=%-3s newest=%-12s VERDICT=%s"
      % (host, code, len(locs), len(set(dates)), (sorted(set(dates))[-1] if dates else "-"), verdict))
PY
done
