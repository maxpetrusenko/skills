# Medium older-article evergreen resurfacing (cron recipe)

Trigger: cron `medium-older-article-social-draft` (sibling: `medium-new-article-social-draft`). Draft-only lane — NEVER publish, no bird tweet, no LinkedIn post, no account mutation.

## Steps

1. Fetch + parse the feed:
   ```bash
   curl -sL --max-time 30 "https://medium.com/feed/@max.petrusenko" -o /tmp/medium_feed.xml
   ```
   Parse with `xml.etree.ElementTree`. Item fields: `title`, `description`, `link`, `guid`, `category[]`, `pubDate`. ~10 items. **No `content:encoded`** — the feed gives only a one-line teaser (e.g. "Tribal knowledge doesn't scale. Neither does the RAG you built to replace it."). Never try to extract the full body from the feed.

2. Read `~/.hermes/state/medium-social-promo/state.json`. Schema has drifted across runs:
   - Older runs: `history[]` with `drafted_at`, `last_evergreen_draft`, `last_seen_newest`.
   - Current (Aug 2026): `records[]` with `draft_timestamp`, `status`.
   Append to whatever shape exists; preserve prior records for dedupe.

3. Dedupe / select:
   - Exclude any guid drafted within the last 45 days (check both state records AND session history — some drafts live only in one).
   - Favor older pubDate + durable technical value (RAG, AI-engineering, security/devops, agent tooling > science/human-interest).
   - Known already-drafted (2026 runs, do not re-draft within 45 days): Scientists Have Confirmed (Jun 23), Claude Code Tasks (Jun 26), The Half-Second (Jul 3), Tournament (Aug 4).

4. Ground the draft — fetch the article page. Medium blocks curl AND headless browser ("Attention Required" / Cloudflare, "Sorry, you have been blocked"). Working method: scrapling MCP `stealthy_fetch`:
   ```json
   {"url": "<canonical url>", "extraction_type": "text", "solve_cloudflare": true, "wait": 3000, "timeout": 45000}
   ```
   Returns the member-only preview (thesis, formal definition, examples, failure taxonomy) — enough for a grounded fresh angle. Full body may be member-gated; use the visible portion.

5. Draft X post: short evergreen hook, line-broken sentences, **weighted ≤ 280 chars** — the URL counts as ~23 chars (t.co behavior):
   ```python
   weighted = len(text.replace(url, "x" * 23))
   ```
   A post that reads fine at 456 raw chars can be 376 weighted — trim until weighted ≤ 280. Title can be shortened ("Fractal RAG — How to Scale Specs (Mar 18, 2026)").

6. Draft LinkedIn (~1,000 chars): substantive — the lesson that aged well, why it matters now, one concrete takeaway, canonical URL.

7. Record in state.json:
   ```json
   {
     "guid": "https://medium.com/p/762a6b249967",
     "title": "Fractal RAG — How to Scale Specs Without Losing Your Mind",
     "url": "https://medium.com/@max.petrusenko/fractal-rag-how-to-scale-specs-without-losing-your-mind-762a6b249967",
     "pubDate": "Wed, 18 Mar 2026 20:04:40 GMT",
     "pubDateIso": "2026-03-18T20:04:40Z",
     "draft_timestamp": "2026-08-07T15:18:33Z",
     "status": "evergreen_draft_suggested"
   }
   ```
   Canonical URL = strip `?source=rss-...` from the RSS link.

8. Report: selected title, canonical URL, original publish date, why-now, both drafts, state path. If every item was drafted recently, report a clean no-op.

## Pitfalls

- Medium → curl/headless browser = Cloudflare wall. Skip straight to scrapling `stealthy_fetch` + `solve_cloudflare: true`; retrying curl/browser is wasted time.
- RSS has no `content:encoded` — one-line `description` only; fetch the page for grounding.
- Weighted char count: X drafts over 280 weighted get trimmed; raw length is a lie.
- State schema drifted across runs; append, don't replace, preserve prior records.
