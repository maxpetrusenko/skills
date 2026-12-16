---
name: web-search-provider-stack
description: "Use for free web search/extraction (Brave+scrapling)."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [search, web, brave, duckduckgo, scrapling, anti-bot, extraction, free]
    related_skills: [scrapling-official, agent-research-workflows, research-source-operations]
---

# Web Search Provider Stack

## Overview

Class-level skill for doing web search and page extraction on Max's machine without paid APIs (no Tavily, no Firecrawl). The working implementation lives in the user-owned skills at `~/Desktop/Projects/skills/skills/{search,extract,research}/` — this skill documents the provider choices, escalation path, and pitfalls so future sessions pick the right tool first.

## Provider chain (in order)

1. **Brave Search API** — primary. Free tier ~2000 queries/month per key, 3 keys with automatic rotation.
   - Keys: `BRAVE_SEARCH_API_KEY_ROTATE_1/2/3` in `~/.hermes/.env`
   - Rotation helper: `~/.hermes/scripts/brave-key` (commands: `next`, `export`, `status`, `reset N`)
   - State: `~/.hermes/state/brave_key_rotation.json`
   - Query shape: `curl "https://api.search.brave.com/res/v1/web/search?q=...&count=N" -H "X-Subscription-Token: $KEY"`
   - Supports `freshness=pd/pw/pm/py` for time-range filtering
   - Note: Brave publicly killed its free tier in 2025, but Max's keys still return live results (grandfathered). If a key starts returning 402, the search skill auto-rotates/falls back — no action needed.
2. **DuckDuckGo via scrapling** — fallback. No key, no auth.
   - `scrapling extract get "https://html.duckduckgo.com/html/?q=..." out.md --ai-targeted` (plain HTTP w/ TLS impersonation, fast, ~3s)
   - Escalate to `scrapling extract stealthy-fetch ... --ai-targeted` if `get` gets rate-limited or CAPTCHA'd
   - Binary: `~/.browser-use-env/bin/scrapling` (v0.4.7, also on PATH in that venv)
   - DDG redirect URLs look like `//duckduckgo.com/l/?uddg=<urlencoded>&rut=...` — must unquote and strip `&rut=` / `&amp;rut=` suffixes
3. **Bing via scrapling** — occasional. Works (200, real results) but results can be degraded; use only if Brave+DDG both fail.

## Extraction path

- Primary: scrapling (`get` → `stealthy-fetch`) — handles JS-rendered pages (GitHub, SPAs) and Cloudflare. Add `--solve-cloudflare` for CF challenges.
- Fallback: curl + Python stdlib HTML parser for static pages when scrapling is unavailable.

### Unsplash photo ID extraction (verified 2026-08)

Unsplash uses Anubis anti-bot protection that blocks plain curl, `gstack browse`, `browser-use`, and `scrapling get/stealthy-fetch` without a dynamic browser session. The working path:

```bash
# Step 1: Use Brave Search to find photo slugs (URLs like /photos/descriptive-title-UUID)
curl -s "https://api.search.brave.com/res/v1/web/search?q=site:unsplash.com+macrame+rope&count=10" \
  -H "X-Subscription-Token: $BRAVE_KEY" -H "Accept: application/json"

# Step 2: Extract the full CDN URL from the photo page using scrapling with dynamic session
~/.browser-use-env/bin/scrapling extract stealthy-fetch \
  "https://unsplash.com/photos/{slug-from-step-1}" \
  /tmp/unsplash_out.md --solve-cloudflare 2>&1 | tail -3

# Step 3: Find numeric photo IDs in the page HTML (look for og:image or img src attrs)
grep -o 'images.unsplash.com/photo-[^"?]*\|plus.unsplash.com/[^"?]*' /tmp/unsplash_out.md | head -3

# Step 4: Validate with curl
curl -s -o /dev/null -w "%{http_code}" -L "https://images.unsplash.com/photo-{numeric-id}?auto=format&fit=crop&w=1600&q=80"
```

**Critical URL format note:** The Unsplash CDN (`images.unsplash.com`) only accepts **numeric IDs** in the form `photo-{timestamp}-{hexid}` (e.g. `photo-1776721977064-d4e5389db6b9`). Slug-style IDs from search results (e.g. `macrame-wall-hangings-Z1oJwd3kyu0`) do NOT work on the CDN and return 404. Always extract the numeric ID from the photo page's HTML — it appears in `og:image` meta tags and in embedded `img` `src` attributes on the photo page. The slug is only for the web UI.

**Plus photos:** Some results map to `plus.unsplash.com/premium_photo-...` URLs — these require an Unsplash+ subscription and return 200 but may be paywalled at download. The free CDN `images.unsplash.com/photo-{id}` alternative should always be preferred.

## What does NOT work from Max's IP (verified 2026-08)

- **Google SERP is hard-blocked for ALL agents** (gstack browse, browser-use, scrapling stealthy-fetch, plain curl) — Google serves a "unusual traffic" CAPTCHA page. Do not waste time on Google SERP scraping.
- **gstack browse** on DDG = HTTP 202 rate-limit; on Bing = 200 but degraded/junk results with obfuscated redirect URLs. Use gstack for site QA/dogfooding, not SERP scraping.
- **browser-use** on DDG = duck CAPTCHA challenge. The installed build is the older skill_cli variant (no `--browser real` flag, so the google-search-browser-use skill's main path is dead on this install).

## Verification

```bash
# Brave path — expect "provider": "brave"
~/Desktop/Projects/skills/skills/search/scripts/search.sh '{"query": "test", "max_results": 3}'

# DDG fallback — stub the key, expect "provider": "duckduckgo"
# (replace get_brave_key body with `echo ""` in a temp copy, or run with rotation helper unavailable)

# Extraction — expect "method": "scrapling"
~/Desktop/Projects/skills/skills/extract/scripts/extract.sh '{"urls": ["https://example.com"]}'
```

## Common Pitfalls

1. Reaching for Tavily because a `search`/`extract`/`research` skill says so — those skills were rewritten to Brave+scrapling. There is no TAVILY_API_KEY configured.
2. Burning time on Google SERP from Max's IP — it is blocked at network level for every browser agent and fetcher tested.
3. Using gstack/browser-use for SERP scraping — they are QA tools; they hit CAPTCHAs/rate-limits. scrapling is the anti-bot tool.
4. Forgetting to strip `&rut=` / `&amp;rut=` from DDG redirect URLs, or URL-decoding the `uddg=` param.
5. Assuming Brave keys are dead because public free tier was killed — Max's keys are grandfathered and work; verify with a live query before abandoning.
6. Trying to use slug-style Unsplash IDs on the CDN — `/photos/macrame-wall-hangings-Z1oJwd3kyu0` is a web UI slug; the CDN needs the numeric `photo-1776721977064-d4e5389db6b9` extracted from the page HTML. Always verify CDN format with a live HTTP 200 check.

## Deep research agents (open-source, free-stack verified 2026-08)

When Max wants Perplexity/Google-Deep-Research-style deep dives, the free paths are:

- **Zero-install**: `research.sh '{"input": "...", "deep": true, "max_pages": N}'` — multiple queries → dedupe → scrapling full-page extraction → `<details>` report. Verified: 5 results, 3 pages, 25KB in ~10s.
- **gpt-researcher** (`assafelovic/gpt-researcher`) — best for STRUCTURED TABLES. True multi-lane (planner + parallel execution agents). Requires `RETRIEVER=duckduckgo` (Brave 429s under concurrent load) + one typing-import patch + `deepseek:deepseek-v4-flash` model name. ~$0.25-0.35/run on DeepSeek.
- **stanford-oval/storm** — deepest narrative output (130 URLs, 56 citations verified) but Wikipedia-style prose, no tables. Needs the BraveRM `description`→`snippets` patch (extra_snippets is always empty) + URL-encoded query. Its DuckDuckGoSearchRM is dead from Max's IP (ddgs lib returns 0).
- **Paid-locked, skip unless reworking**: dzhng/deep-research (Firecrawl-only), openai/deep-research (Responses API + paid search), and the `deep-research` skill (Gemini interactions API, $2-5/task).
- **langchain-ai/open_deep_research** — architecture is right (concurrent research units) but the DDG-default run starved on rate limits; produced a weak "no data exists" report. Skip until search backend is fixed.
- **Scale reality**: none hit 300-800 pages at defaults; the ceiling is free-search rate limits, not the agents. A self-hosted SearXNG instance (all three repos have native retrievers) is the unlock for true 300-800 page runs.

Full trial detail (exact patches, commands, output samples): `references/deep-research-agents-gpt-researcher-trial.md`

## References

- `references/tested-search-matrix-2026-08.md` — full live test results of every search tool/engine combination tried this session.
- `references/deep-research-agents-gpt-researcher-trial.md` — COMPLETED live trial of gpt-researcher, Stanford STORM, and langchain open_deep_research against the e-bike benchmark: working configs, exact source patches, paid-lock blockers, and the 300-800 page scale reality.
