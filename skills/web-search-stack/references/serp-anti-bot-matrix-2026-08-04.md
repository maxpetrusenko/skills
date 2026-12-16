# SERP Anti-Bot Matrix — live-tested on Max's Mac (2026-08-04)

Empirical results from trying every browser/search combo against the same query
(`best free llm evaluation harness 2026`) on Max's machine. Use this to skip
dead ends, not to re-test them.

## Combo matrix

| Agent | Google | DuckDuckGo html | Bing |
|---|---|---|---|
| gstack browse (`~/.hermes/skills/gstack/browse/dist/browse`) | CAPTCHA wall (`google.com/sorry`) | 202 rate-limit | 200 but degraded: dictionary junk, `bing.com/ck/a` obfuscated redirect URLs. Useless |
| browser-use (`~/.browser-use-env/bin/browser-use`) | n/a (no `--browser real` flag in this build) | duck-selection CAPTCHA ("select all squares containing a duck") | not tested |
| scrapling `extract get` | n/a (429 sorry page) | 200 clean, ~3s, full results | 200 real results |
| scrapling `extract stealthy-fetch` | CAPTCHA wall (429 sorry) | 200 clean (when get rate-limits) | 200 real results |
| Brave Search API (keys) | n/a | n/a | n/a — structured JSON, always works while keys live |

## Verdicts

- **Google SERP is unusable from Max's IP for every agent.** No browser trick
  helped. Don't try; use Brave/DDG/Bing.
- **scrapling is the anti-bot winner.** `get` (plain HTTP with browser TLS
  impersonation) sailed through DDG when curl and gstack both got blocked.
  `stealthy-fetch` is the escalation for Cloudflare/JS-heavy pages.
- **browser-use build is old.** `browser-use --version` errors, no `--browser
  real`; the `google-search-browser-use` skill's primary flow can't run. DDG
  also CAPTCHAs it.
- **gstack browse is for QA, not SERPs.** Keep it for login flows, forms,
  deployments. All its SERP attempts got blocked or degraded.

## Key binary paths

```
gstack browse:  ~/.hermes/skills/gstack/browse/dist/browse
browser-use:    ~/.browser-use-env/bin/browser-use
scrapling:      ~/.browser-use-env/bin/scrapling   (Python 3.13, v0.4.7)
Brave rotation: ~/.hermes/scripts/brave-key
```

## scrapling usage patterns that worked

```bash
# Plain fetch (fast, usually enough)
~/.browser-use-env/bin/scrapling extract get "https://html.duckduckgo.com/html/?q=QUERY" out.md --ai-targeted

# Escalation for JS/anti-bot pages
~/.browser-use-env/bin/scrapling extract stealthy-fetch "https://github.com/..." out.md --ai-targeted
```

- `--ai-targeted` = main-content extraction + ad blocking + nav chrome strip. Use it by default.
- GitHub via stealthy-fetch returns ~50k chars (hits the cap) — expect big blobs, extract what you need.
- DDG markdown output format: `[Title](//duckduckgo.com/l/?uddg=<urlencoded>&rut=<hash>)`. Decode with `urllib.parse.unquote`, strip `&rut=`/`&amp;rut=`.
