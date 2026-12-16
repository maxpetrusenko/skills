# Tested Search Matrix — 2026-08-04

Live verification on Max's main Mac of every search tool × engine combination. All tests ran real queries and checked actual returned content (not just HTTP status).

## Results

| Tool | Google | DuckDuckGo | Bing | Notes |
|------|--------|-----------|------|-------|
| **Brave API** (rotating keys) | n/a | n/a | n/a | PRIMARY. Structured JSON, ~2000 free q/mo per key × 3 keys. Keys grandfathered past 2025 free-tier kill — verified live. |
| **scrapling `get`** (no browser) | — | ✅ 200, clean markdown, 40 links, ~3s | n/a | Best fallback. Plain HTTP with Chrome TLS impersonation gets past DDG rate-limits. |
| **scrapling `stealthy-fetch`** | ❌ 429 "unusual traffic" CAPTCHA | ✅ 200, clean results | ✅ 200, real results | Stealth browser. Beats DDG CAPTCHAs; Google still blocks at network level. |
| **gstack browse** (headless Chromium) | ❌ "unusual traffic" CAPTCHA | ❌ HTTP 202 rate-limit | ⚠️ 200 but degraded junk (dictionary results, obfuscated `bing.com/ck/a` redirects) | Fine for site QA/dogfooding. Useless for SERP scraping. |
| **browser-use** (skill_cli build) | n/a | ❌ duck CAPTCHA ("select all squares containing a duck") | n/a | Installed build is old skill_cli variant — no `--browser real` flag, so google-search-browser-use skill's main path is dead. |

## Key takeaways

1. **Google SERP is network-blocked from Max's IP** — every agent (headless Chromium, stealth browser, plain curl) gets the CAPTCHA page. Never budget time for Google SERP scraping.
2. **scrapling is the anti-bot workhorse** — it's the only tool that consistently gets real results where curl/gstack/browser-use fail. `get` for speed, `stealthy-fetch` for JS/Cloudflare/hard targets.
3. **gstack browse + browser-use are QA tools, not search tools** — keep them for site flows, dogfooding, form testing.
4. **DDG redirect URL parsing** — results are `//duckduckgo.com/l/?uddg=<urlencoded>&rut=<hash>`; the rut param appears as `&rut=` or `&amp;rut=` (HTML-encoded). Must URL-decode `uddg` and strip the rut suffix or URLs come out corrupt.

## Skill script changes made this session (user-owned, at ~/Desktop/Projects/skills/skills/)

- `search/scripts/search.sh` — Brave primary → DDG via scrapling fallback (get → stealthy-fetch escalation). Handles freshness param, 402 → fallback.
- `extract/scripts/extract.sh` — scrapling primary (JS pages, Cloudflare) → curl+stdlib parser fallback. Returns `method` field.
- `research/scripts/research.sh` — multi-query search → dedupe → markdown report (path fix: needs `../../search/scripts/search.sh`, not `../`).
- All three SKILL.md docs rewritten to drop Tavily and document the free stack.

## Environment facts

- scrapling binary: `~/.browser-use-env/bin/scrapling` (v0.4.7) — venv at `~/.browser-use-env/`
- Brave rotation helper: `~/.hermes/scripts/brave-key` (reads keys from `~/.hermes/.env`)
- No `TAVILY_API_KEY` anywhere in env/config — Tavily was never paid for, skills were just defaulting to it
