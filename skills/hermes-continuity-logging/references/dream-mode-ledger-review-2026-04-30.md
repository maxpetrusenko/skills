# Dream-mode ledger review — 2026-04-30

Session-specific detail from a nightly autonomous dream-mode pass.

## What worked

- Use `session_search` first for recent sessions, but ground the report in continuity files and ledgers when session previews are truncated.
- High-signal local files for recent work:
  - `~/.hermes/state/continuity/daily/YYYY/MM/YYYY-MM-DD.md`
  - `~/.hermes/state/continuity/tasks/YYYY/MM/*.md`
  - `~/.hermes/state/continuity/x_interactions.jsonl`
  - `~/.hermes/state/continuity/x_outcomes.jsonl`
  - `~/.hermes/state/continuity/x_post_dedupe.jsonl`
  - `~/.hermes/DREAMS.md`
- For X-heavy periods, count ledger rows by `workflow`, `lane`, `browser_submit_status`, `engagement_outcome`, and `status` instead of reading full transcripts. This quickly revealed verified reply volume, duplicate blocks, no-response passes, and X post failures.
- Skills to inspect for X/digest-heavy dream reviews: `x-hourly-digest-posting`, `x-notifications-triage-reply`, `x-browser-latest-status-match`, and `bird-x-scout-review-apply`.

## Research fallback when web tools fail

`web_search` / `web_extract` can fail with Firecrawl `Payment Required`. Do not keep retrying them. For lightweight current research in dream mode:

```bash
python3 - <<'PY'
import urllib.parse, urllib.request, re
q = 'Mistral Medium 3.5 remote agents'
url = 'https://duckduckgo.com/html/?q=' + urllib.parse.quote(q)
req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
html = urllib.request.urlopen(req, timeout=15).read().decode('utf-8','ignore')
for m in re.finditer(r'<a rel="nofollow" class="result__a" href="([^"]+)"[^>]*>(.*?)</a>', html):
    print(re.sub('<.*?>','',m.group(2)), m.group(1))
    break
PY
```

Then fetch official pages directly with `urllib.request` and extract title/meta/RSS/GitHub API data. Keep research bullets minimal and cite only what materially affects ongoing work.

## Report style

- Keep the final dream report compact and in the requested sections only.
- Prefer patterns and next moves over exhaustive session archaeology.
- If the diary entry is appended, verify the exact `~/.hermes/DREAMS.md` lines afterward.
