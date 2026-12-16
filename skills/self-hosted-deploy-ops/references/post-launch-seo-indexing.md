# Post-Launch SEO Discovery: Indexing + Internal Links (fleet, validated 2026-08)

Companion to `seo-fleet-rollout.md` (creation/deploy traps). This covers what to do AFTER
the pages ship, so they actually get discovered.

## Indexing: sitemaps + robots are the baseline; GSC requests are acceleration

- New sitemapped pages on established domains get crawled within days to ~2 weeks without
  any manual step. GSC Request Indexing collapses that to hours. Do one pass per money page,
  then stop — it is not a gate.
- GSC practical daily request limit is ~10-20 URLs per property; split larger lists into batches.
- Fleet indexing list (2026-08, 22 URLs): tantrastudio.app `/blog/*-reddit` (12) + `/reviews`;
  maxpetrusenko.com `/ai-consulting-reddit`; unfollow-x.com `/mass-unfollow-reddit` + `/reviews`;
  geo-analyzer.com `/geo-analyzer-reddit` + `/reviews`; southfloridaqigong.com `/reviews`,
  `/qigong-fort-lauderdale-reddit`, `/chi-gong-south-florida-reddit`,
  `/qigong-massage-hallandale-reddit`.
- GSC access on this machine: NONE via API. No Search Console token in doppler (api_keys /
  agent-stack); `gws` CLI covers drive/sheets/gmail/calendar/docs/slides/tasks but NOT
  Search Console (probe: `gws schema | grep -i webmaster`). Paths: user pastes the list in
  GSC URL Inspection manually, or drive it through a logged-in browser session.

## What these pages actually drive (set expectations)

Reddit-suffix + reviews pages are long-tail + GEO plays, not Google-traffic engines. Their
value is LLM/AI-Overview citation (ChatGPT, Perplexity). Levers that matter more than
indexing speed: llms.txt on the site, GPTBot/other AI-crawler Allow in robots.txt,
crawlable static content (prerendered HTML, see seo-fleet-rollout.md for the empty-shell fix).

## Internal links > indexing requests

A page reachable only via sitemap is under-discovered (Google and LLM crawlers both rely on
link discovery). Pattern proven on southfloridaqigong.com (Vite SPA, prerendered):

1. Homepage "Guides" section: cards linking to each SEO page with descriptive anchor text
   (`Qigong in Fort Lauderdale`, `Chi Gong in South Florida`, ...).
2. Footer quick-links nav on EVERY page — each SEO page then cross-links the other SEO pages.
   This turns the sitemap-only set into a link graph.
3. Plain `<a href>` is fine in a prerendered Vite SPA (full-page navigation is expected for
   static routes; React Router `Link` also works but anchors are simplest for static output).

## Verification trap: minified HTML breaks grep line-counting

Prerendered/SSR output is minified into a few giant lines. `grep -c` counts LINES, not
occurrences: it reports 1 for a section that appears 8 times, and misses matches buried in a
10KB line. Count occurrences with python:

```python
h = open("dist/index.html").read()          # or: curl -s URL | python3 -c "import sys; print(sys.stdin.read().count('...'))"
print(h.count('href="/reviews"'), h.count("Answers to the questions"))
```

Apply the same to live-page verification (`curl -s <url> | python3 ...`) before declaring
content present or absent.
