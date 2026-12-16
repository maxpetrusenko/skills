#!/usr/bin/env bash
# Static buy-state probe for a ticket/event page. No browser required.
#   bash scripts/ticket-page-probe.sh <url>
# Reports: occurrence date/time, prices, schema availability, POST form action,
# hidden ids, select defaults, required inputs, submit controls, door/location wording.
set -uo pipefail

URL="${1:-}"
if [ -z "$URL" ]; then
  echo "usage: bash ticket-page-probe.sh <url>" >&2
  exit 2
fi

UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
HTML="$(mktemp -t ticketpage)"
CODE="$(curl -sL --max-time 30 -A "$UA" -o "$HTML" -w '%{http_code}' "$URL")"
echo "requested: $URL"
echo "http=$CODE bytes=$(wc -c < "$HTML" | tr -d ' ')"
echo

python3 - "$HTML" <<'PY'
import html
import re
import sys

path = sys.argv[1]
raw = open(path, encoding="utf-8", errors="ignore").read()


def text_of(markup):
    markup = re.sub(r"<script.*?</script>|<style.*?</style>", " ", markup, flags=re.S | re.I)
    markup = re.sub(r"<[^>]+>", " ", markup)
    return html.unescape(re.sub(r"\s+", " ", markup)).strip()


t = text_of(raw)
low = t.lower()

print("-- occurrence date/time")
m = re.search(
    r"(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)[a-z]*,?\s+\w+\s+\d{1,2},?\s+\d{4}"
    r"[^A-Za-z0-9]{0,8}\d{1,2}:\d{2}\s*[APap]\.?[Mm]\.?",
    t,
)
print("   " + (m.group(0) if m else "NOT FOUND (promo/landing page may carry no date - follow its event link)"))

print("-- prices on page (dedup, page order)")
seen = []
for p in re.findall(r"\$\s?\d+(?:\.\d{2})?", t):
    p = p.replace(" ", "")
    if p not in seen:
        seen.append(p)
print("   " + (", ".join(seen[:12]) if seen else "none"))

print("-- availability schema")
print("   " + (", ".join(sorted(set(re.findall(r"schema\.org/(\w+)", raw)))) or "none"))
for kw in ("sold out", "sales have ended", "no longer available", "past event", "registration closed"):
    if kw in low:
        print("   !! closed marker: " + kw)

print("-- form actions")
print("   " + (", ".join(re.findall(r'<form[^>]*action=["\']([^"\']+)', raw, re.I)) or "none"))

print("-- hidden POST fields (the event/session identity travels here)")
hidden = re.findall(r"<input[^>]*type=[\"']hidden[\"'][^>]*>", raw, re.I)
if not hidden:
    print("   none")
for tag in hidden:
    name = re.search(r'name=["\']([^"\']+)', tag)
    val = re.search(r'value=["\']([^"\']*)', tag)
    print("   %s = %s" % (name.group(1) if name else "?", val.group(1) if val else ""))

print("-- <select> controls and their DEFAULT option (a 0 default silently blocks submit)")
selects = re.findall(r"<select[^>]*>.*?</select>", raw, re.S | re.I)
if not selects:
    print("   none in initial HTML (widget may render client-side)")
for sel in selects:
    name = re.search(r'name=["\']([^"\']+)', sel)
    first = re.search(r'<option[^>]*value=["\']([^"\']*)', sel)
    print("   %s default=%s" % (name.group(1) if name else "?", first.group(1) if first else "?"))

print("-- required inputs")
req = []
for tag in re.findall(r"<input[^>]*required[^>]*>", raw, re.I):
    name = re.search(r'name=["\']([^"\']+)', tag)
    req.append(name.group(1) if name else "?")
print("   " + (", ".join(req) if req else "none in initial HTML (checkout may render later)"))

print("-- submit controls (label | id)")
controls = re.findall(r"<input[^>]*type=[\"']submit[\"'][^>]*>", raw, re.I)
controls += re.findall(r"<button[^>]*>[^<]*</button>", raw, re.I)
for tag in controls:
    label = re.search(r'value=["\']([^"\']+)', tag) or re.search(r">([^<]*)</button>", tag)
    ident = re.search(r'id=["\']([^"\']+)', tag)
    print("   %s | %s" % ((label.group(1).strip() if label else ""), (ident.group(1) if ident else "")))

print("-- event / promotion ids referenced")
print("   " + (", ".join(sorted(set(re.findall(r"/(?:events|promotions)/\d+", raw)))) or "none"))

print("-- door / location / parking wording")
for kw in ("at the door", "space permitting", "exact location", "location shared", "parking"):
    i = low.find(kw)
    if i >= 0:
        print("   [%s] ...%s..." % (kw, t[max(0, i - 90):i + 110].strip()))
PY

rm -f "$HTML"
