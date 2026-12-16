# Source retrieval fallback chain — real session log

Concrete evidence of what worked vs what didn't for X-Article paywalled content. Date: June 19 2026. Source: 0xJeff X Article 2066882780286550016 ("Hermes Analyst 10x Better").

## What failed (don't waste cycles)

1. **scrapling get on x.com/0xJeff/status/...** → returned login wall HTML
2. **scrapling stealthy_fetch with solve_cloudflare=true on x.com/i/article/...** → redirected to `/i/jf/onboarding/web?mode=login`
3. **xcancel.com mirror** → 503 "X Cancelled | Verifying your request" anti-bot
4. **threadreaderapp.com/thread/...** → redirected to login
5. **Browserbase browser_navigate** → loaded the tweet but the page showed "Log in / Sign up" CTAs. Browserbase is headless, NOT Max's logged-in Chrome Profile 2.
6. **DuckDuckGo HTML bot challenge** → after 3 searches in same session, DDG served a captcha. Don't burn more than 2 DDG queries per session.

## What worked

1. **DuckDuckGo HTML search** (first 1–2 queries) for unique quoted phrases from the article preview. Returned enough of the body to identify:
   - The author (0xJeff) and their curator context (200+ founder convos)
   - The full ship list (Hermes Windows, Hermes Desktop, Agent profiles, Async sub-agent, Nested orchestrator, Stripe)
   - The follow-up tweet (2066886171192709420) with the bullet list
2. **Primary source cross-reference** — Hermes Agent v0.16.0 docs at `hermes-agent.nousresearch.com/docs/`. Gave accurate per-feature explanations:
   - Subagent Delegation section in features/overview confirmed depth-2 cap and 3 default concurrent children
   - Key Features section gave tech detail on terminal backends, platform list, skills standard
3. **Official Nous Research releases table** at nousresearch.com/releases — confirmed v0.16.0 release date 02/25/26

## Decision rule when source is paywalled

After 2 failed fetch attempts (per AGENTS.md), ask Max ONCE with sharp options and a 10-min timeout. If no answer, default to **write faithful recap from public primary sources** with explicit source-constraint flagged in:

- `overview.md` frontmatter (`source_constraint` field)
- `evidence.json` source field at top
- Article body (briefly, in a "What this is" line or the limitations section)

## What this means for the "10x" claim

0xJeff's "10x" was a curator framing, not a benchmark claim. When writing the recap, reframe as "structural 10x" (framework features moved 10x in capability surface area) rather than benchmark 10x. Both are defensible, but they're different claims and only the first is supported by the public sources.

## Tools confirmed NOT useful for X Articles

- `bird` CLI: referenced in medium-automation AGENTS.md but `ls /Users/maxpetrusenko/Desktop/Projects/bird/bird` returns "No such file or directory" on this install. Skip in replies unless verified present.
- `firecrawl`: explicitly NOT allowed in AGENTS.md without Max's per-turn approval. Skip.
- Browserbase: useful only for non-auth-walled content. For X, useless.

## What WOULD work if Max provides

- Paste article body
- `bird read <tweet_id>` once bird is installed and authenticated
- Run browser via real Chrome Profile 2 (not Browserbase) — that's outside Hermes Agent's tooling reach; needs Max to run locally