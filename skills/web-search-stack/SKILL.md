---
name: web-search-stack
description: Use for web search or extraction on Max's machine.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [web-search, brave, duckduckgo, extraction, search-providers]
    related_skills: [research-automation-workflows, agent-research-workflows]
---

# Web Search Stack (free, no paid APIs)

## When to Use

- Any programmatic web search or URL-content extraction via skills/scripts on Max's machine.
- Deciding which search provider to use (or whether a paid API like Tavily is justified — it is not, by default).
- Debugging or extending the `search`, `extract`, or `research` skill scripts.

## Core Rule (user preference)

**Never default to a paid web-search API (Tavily, etc.) when free configured substitutes exist on the machine.** Max does not pay for search APIs. The free stack is already wired up; use it. If a skill or workflow says "Tavily" or asks for a `TAVILY_API_KEY`, treat it as stale and rotate to this stack.

## Current routing

- Start with `~/.local/bin/browse.sh search "query"` and `browse.sh get URL`. The helper searches DuckDuckGo HTML through Scrapling; it has no Brave or built-in `web_search` fallback.
- Validate the returned body even when the command exits zero. A duck-selection challenge or other interstitial is a failed search, not an empty result set. Rotate to built-in `web_search` when the primary route actually fails; use direct official URLs when known.
- Inspect built-in search provenance such as `served_by`, `rescued_from`, and `backend_error`. A rescued result does not prove the configured backend worked.
- Treat dated provider tests below as historical observations, not current availability or routing authority. Never diagnose every Brave key from one old token failure.

| Route | What it does | Caveat |
|---|---|---|
| `browse.sh search` | DuckDuckGo HTML via Scrapling `get` | No automatic provider fallback or search-challenge rejection |
| `browse.sh get URL` | Scrapling HTTP extraction | Reddit URLs automatically use headed Chrome |
| `browse.sh fetch URL` | Playwright-rendered extraction | Use for JS-only content, not as evidence of authentication |
| `browse.sh stealth URL` | Scrapling `stealthy-fetch` | Escalate only when plain extraction is insufficient |
| built-in `web_search` | Alternate indexed search after a live primary failure | Validate the actual serving backend |
| local HTML parser | Direct HTTP plus stdlib parsing | Static HTML only |

Keep temporary extraction artifacts under `$HERMES_HOME/cache/scratch` and explicitly set `TMPDIR` there when a helper inherits the system temporary directory.

## Key Commands

```bash
# Rotation helper (state in ~/.hermes/state/brave_key_rotation.json)
~/.hermes/scripts/brave-key status      # masked keys + rotation state
~/.hermes/scripts/brave-key next        # print + advance
~/.hermes/scripts/brave-key export      # prints: export BRAVE_SEARCH_API_KEY='...'
~/.hermes/scripts/brave-key reset 1     # back to key #1

# The three skills (live in ~/Desktop/Projects/skills/skills/, external dir)
search/scripts/search.sh    '{"query": "...", "max_results": 5, "time_range": "week"}'
extract/scripts/extract.sh  '{"urls": ["https://example.com/page"]}'
research/scripts/research.sh '{"input": "topic"}' [output.md]
```

- `search.sh` auto-loads the next key via `brave-key export` and auto-falls back to DDG (via scrapling) on 402/no-key. Output JSON has `provider` = `brave` or `duckduckgo`.
- `research.sh` chains 3 queries (or custom `queries` array) → dedupe by URL → markdown report. **Deep mode**: `{"input": "...", "deep": true, "max_pages": 5}` extracts full page content (up to 8000 chars each) from the top N results via scrapling, embeds in `<details>` blocks. This is the free replacement for Perplexity/Google Deep Research-style dives — no paid API.
- `extract.sh` returns `method` = `scrapling` or `local`, so you can tell which path produced the content.
- The `search.sh` commands above describe a separate legacy wrapper, not `browse.sh`. Historical reports of working or rejected Brave keys do not establish present availability. Follow Current routing and validate a fresh response before relying on a provider.

## Anti-bot reality on SERPs (live-tested 2026-08-04)

- **Google SERP is hard-blocked from Max's IP for EVERY agent** — gstack browse, browser-use, and even scrapling stealthy-fetch all hit the `google.com/sorry` CAPTCHA wall. Do NOT burn time on Google SERP scraping; use Brave/DDG/Bing instead.
- **DuckDuckGo can return a challenge through Scrapling too.** Detect body text such as `Unfortunately, bots use DuckDuckGo too` or `Select all squares containing a duck`. HTTP 202, a saved Markdown file, and exit zero do not prove search success. After a live challenge, rotate to built-in `web_search` or fetch known official pages directly instead of retrying the same SERP or assuming a particular Brave key works.
- **Bing via gstack browse is garbage** — degraded page serving dictionary results with obfuscated `bing.com/ck/a` redirect URLs. Via scrapling it's usable (200, real results).
- **browser-use on this machine is the older skill_cli build** — no `--browser real` flag, so the `google-search-browser-use` skill's primary path is dead here; DDG also presents it a CAPTCHA.
- **gstack browse stays for site QA/dogfooding**, not SERP scraping. The persistent headless Chromium is still the right tool for login flows, form fills, and deployment checks.

## Community discovery & social-platform extraction (tested 2026-08-14)

Research lanes that must collect community sentiment (X, Reddit, LinkedIn, HN, GitHub) for an article/thesis:

| Platform | Access on this machine | Working recipe |
|---|---|---|
| Reddit | WORKS (headed) | `browse.sh get <reddit-url>` returns the full thread with comments through headed Chrome on the mini, no auth. Headless, `.json` and `old.reddit` are blocked. `reddit.com/search` is blocked too, so search with `browse.sh search` or the Arctic Shift API. |
| X | PARTIAL | `scrapling extract get https://x.com/<user>/status/<id> out.md --ai-targeted` returns post text, date, view count, and visible reply chain — but NO like/RT numbers and it stops at a login wall. Sufficient for official announcements + visible replies |
| LinkedIn | BLOCKED | Posts AND Pulse articles return the "Agree & Join LinkedIn" authwall via `get` AND `stealthy-fetch`. Record `linkedin_access_blocked`; use search-result titles as discovery-only signals; don't block the whole lane on it |
| Hacker News | WORKS (API) | hn.algolia.com REST: `search?query=…&tags=story` for stories; `items/<objectID>` returns story + FULL nested comment tree in ONE JSON call — no page scraping, exact author/date per comment |
| GitHub issues | WORKS (API) | `/repos/O/R/issues/<n>` + `/comments` + `/timeline` (header `Accept: application/vnd.github+json`). Timeline events (`user_blocked`, `comment_deleted`, `renamed`) expose scrubbed/controversial issue history that the current title/body hides |

Full lane workflow (manifest + notes files, support/challenge classification, blocker recording, JSON summary contract): `references/community-discovery-lane.md`.

## Deep research vs. paid `deep-research` skill

- The `deep-research` skill in the skills pack hits Google's paid `generativelanguage.googleapis.com` interactions API ($2–5/task, needs `GEMINI_API_KEY` — only a BACKUP var exists). It is NOT the default path.
- The free deep-research flow on this machine is `research.sh` with `"deep": true`: multiple queries → dedupe → scrapling full-page extraction of top N → markdown report with `<details>` full-content blocks. Verified 2026-08-04: 5 results, 3 pages extracted, 25KB report in ~10s.
- Caveat: extracted pages include nav boilerplate; for a specific important page, re-extract just that URL and strip chrome.

## Deep-research agent tooling on the free stack (tested 2026-08-05)

Local deep-research agents (gpt-researcher, Stanford STORM, langchain open_deep_research) run on DeepSeek + DDG/Brave, but each needs setup fixes. Full detail + process lessons (thread-goal fidelity, /tmp artifact durability, Max's "bike table view" comparison format): `references/deep-research-agents-free-stack.md`.

- **gpt-researcher**: entrypoint is `python cli.py "<query>" --report_type research_report` from the repo root — `python -m gpt_researcher` FAILS (no `__main__.py`). Known bug: `NameError: name 'Any' is not defined` at `gpt_researcher/actions/query_processing.py` → add `from typing import Any, List`. v0.14.7 env-var names (old names FAIL silently → 665-char dead report) and **`report_source` MUST be `"web"`** (the old `"web_search"` string matches no conduct_research branch → same silent dead report even with a fully working retriever; see reference): `FAST_LLM='deepseek:deepseek-chat'` (NOT FAST_MODEL), `SMART_LLM`/`STRATEGIC_LLM` same format, `EMBEDDING='huggingface:all-MiniLM-L6-v2'` (NOT EMBEDDING_PROVIDER), `RETRIEVER=duckduckgo` (Brave free keys 429 under concurrent load), and **`DEEPSEEK_API_KEY` must be exported** (the deepseek provider reads that env var; exporting only OPENAI_API_KEY → KeyError → json_repair crash → silent Default Agent). `langchain_huggingface` + `sentence-transformers` + torch needed for EMBEDDING; embeddings are only touched by the context_manager skill, so a plain web_search run can pass without them. Duckduckgo retriever additionally needs `pip install duckduckgo_search` and the `max_results` string→int patch in `gpt_researcher/skills/researcher.py` (ddgs divides a string → TypeError caught silently → empty results; retriever `__init__` also needs `**kwargs` tolerance).
- **open_deep_research**: `create_deep_researcher()` ALREADY returns a compiled graph — do NOT call `.compile()` (langgraph API change → `AttributeError: 'CompiledStateGraph' object has no attribute 'compile'`). Search backends officially only TAVILY (default) / OPENAI / ANTHROPIC / NONE — no DuckDuckGo natively. VALIDATED DeepSeek recipe (2026-08-05): model string `deepseek:deepseek-chat` + `GET_API_KEYS_FROM_CONFIG=true` + `apiKeys` dict in the configurable block — the `openai:` prefix fails because DeepSeek rejects `response_format: json_schema` ("This response_format type is unavailable now"). Running search=none works but hallucinated provider support in its report — treat searchless output as unverified.
- **STORM**: VALIDATED free recipe (2026-08-05): DuckDuckGoSearchRM (`pip install duckduckgo_search`) + 2 patches in `knowledge_storm/rm.py` — `backend="api"`→`"auto"` and replace `dsp.giveup_hdlr` (DuckDuckGoSearchException has no `.message`). Earlier-trial alternative: BraveRM needs the description-field patch (reads `extra_snippets`, always empty) + URL-encoded queries. Output dir name truncates at 38 chars — glob by prefix.
- **DeepWiki (deepwiki.com)**: free cloud repo wiki — swap `github.com` → `deepwiki.com` for any public repo. Generates 20+ section docs with file+line citations in seconds. Limits: describes the repo, does NOT answer suitability questions; index can be stale (check "Last indexed" date); public repos only. Content is JS-rendered — curl returns a SPA shell, use browser/scrapling to read it.

## Delegation resilience: context-cap recovery

Research lanes that extract big pages (nav-heavy school sites, glassdoor, reddit dumps) can blow context and return `Context length exceeded: max compression attempts (3) reached` with NO summary — but the work is not lost. Full tool traces stream to:

```text
~/.hermes/cache/delegation/live/<delegation_id>/task-<N>.log
```

Search results, extracted content, and file paths the child wrote are embedded there. Recovery pattern (worked 2026-08-06, 2 of 3 lanes capped): `wc -c` the logs → `grep` for final lines + key data terms (search snippets carry numbers like medians/tuition/URLs) → `read_file` for full context. Prevent it: briefs should tell research lanes to write their deliverable file FIRST, then summarize — the summary is the part that gets lost.

## Domain availability checks (fast, no whois)

For domain presearch, `whois` can hang and RDAP (`rdap.org/domain/<domain>`) is unreliable from Max's IP. The fast probe is DNS NS lookup:

```bash
dig +short NS <domain>        # empty = likely available; non-empty = registered
```

A non-empty NS (e.g. `ns1.registrar-servers.com.` = Namecheap, `ns2.abovedomains.com.` = Above.com) confirms registration even when the site doesn't resolve. Confirm a shortlist with `whois -h whois.verisign-grs.com <domain>` only when the dig probe leaves doubt.

**New-gTLD whois false-positive (hit 2026-08-05 on .studio).** For unregistered new-gTLD domains (`.studio`, `.app`, `.io` etc.), plain `whois <domain>` returns the IANA TLD registry block — `domain: STUDIO`, `organisation: Dog Beach, LLC`, `status: ACTIVE` — which reads exactly like a registration. It is NOT. The reliable signal is dig NS: empty = available, non-empty = registered. Do not trust `whois <new-gtld>` alone.

**Registrar TLD gaps — keep the stack unified via Cloudflare NS.** Cloudflare Registrar supports a limited TLD list (`.com .net .org .io .co .app .dev .ai .us` …) and notably does NOT support `.studio`. When Max's chosen domain is outside that list: register at Porkbun/Namecheap/NameSilo, then point the nameservers to Cloudflare (free DNS zone) so the CF Pages/Coolify stack still works. The registrar choice matters only at purchase; Cloudflare DNS + Pages give the same SEO control.

## OTA / travel-rental sources (Booking.com, Vrbo, Vacasa) — tested 2026-09-11

Booking.com amenity data is NOT evidence. Three independent false-positive sources stack up:
1. the search filter (`popular_activities=10;63` = Sauna + Hot tub/Jacuzzi) over-matches and returns properties with neither;
2. the "About this property" paragraph is MACHINE-WRITTEN marketing copy that routinely claims "sauna and hot tub" for properties whose real facilities are `Indoor swimming pool, Free parking, Water park, Elevator, Heating`;
3. the property NAME is bait (`...Fireplace Sauna Pool` with no sauna).
Measured on a 45-property candidate pool: **0 of 45** had a sauna in the real facility list; 22 were apartments/resort units, not houses.

**Only trustworthy facility signal on a Booking PDP = the `Most popular amenities` block.** Parse that region (from `Most popular amenities` to `Property highlights`), and treat `About this property` as advertising to be excluded.

**Dates:** Booking PDPs IGNORE `?checkin=&checkout=` and answer "Select dates to see this property's availability and prices"; `/searchresults.html` is bot-walled (returns ~1.2KB shell). So Booking can never supply date-accurate price/availability to this stack. Vrbo shows "Add dates for prices" and its PDPs return a ~108-byte challenge to gstack browse. Vacasa/Yelp-style "avg / night" is a generic rate, not date-specific. **Never report a price or availability as date-verified when it came from these pages** — and flag it when 2-night totals don't equal ~2x the per-night figure, which is the tell that the per-night number is a generic card price.

**Which client works where (from Max's Mac):**
| Site | gstack browse (headless) | scrapling stealthy-fetch |
|---|---|---|
| Booking.com PDP | WORKS (~8KB innerText) | 202, 0 bytes |
| Booking.com searchresults | bot-walled | — |
| Vrbo PDP | most return 108-byte challenge; some render | earlier lane: works |
| Vacasa unit page | not tried | WORKS (~20KB, includes host amenity text + "shared" labels) |
| Craigslist `search/vac` | not used | WORKS (static HTML; the section code matters — see Date/type sweeps below) |

**Direct cabin-manager sites are the honest source** for private-sauna/hot-tub inventory and carry explicit wording ("Private Sauna", "Shared Sauna - Pool", "Cedar Barrel Sauna"). Prefer them, and grep the fetched text for `shared|community|communal|resort` near the amenity word before calling a feature private.

Workflow pattern that worked: one persistent browse tab, `goto url` -> `js "document.body.innerText"` -> next url (no page open/close churn), append one JSONL row per URL so a long crawl is resumable; separate the `Most popular amenities` block and the `About this property` blurb with regex boundaries before scoring.

### The rule that generalizes: a provider's own metadata is not evidence

Never report an item ATTRIBUTE (amenity, feature, spec, availability, price) sourced from any of these — they are the four places providers overstate:

- a search/facet filter the provider applied (`popular_activities=10;63`, `amenity=...`) — facets over-match and are not per-item facts;
- an auto-generated or AI-written block on the item page ("About this property", "AI-summarized from guest reviews", marketplace blurbs) — marketing copy that routinely invents features;
- the item's own TITLE / listing name — sellers put the desirable words there regardless of truth;
- a search-result snippet.

The only qualifying evidence is a quoted phrase from structured detail the provider renders as fact (facility list, spec table, amenity list, host-written description), plus a `shared|community|communal|resort|public` check within ~120 chars when the question is whether a feature is PRIVATE. No quote, no `true`: mark the row `title_only_unverified` and keep it out of the headline count. Filter-derived attributes are worse than missing data — they yield a full-looking list that is entirely wrong, and the user discovers it one row at a time.

### Date- and type-sensitive sweeps

- **Availability comes from the booking flow, not a card price.** A "from" / "avg per night" figure is a generic rate. Sanity check: a 2-night total should be roughly 2x the per-night figure — when it is not, that per-night number is not for those dates.
- **Date-stamped URLs are only trustworthy after the RENDERED page echoes the dates back.** Pages silently drop `?checkin=&checkout=` / `?arrival=&departure=` and still look normal; the tell is a "Select dates" / "Add dates for prices" prompt on a page you just passed dates to.
- **Property/type attributes come from the page, not the name** — breadcrumb `All <type>`, or the room-type table. Complex-unit listings (`<X> Resort- <UNIT>`) are not standalone houses; exclude them when the ask is a whole house/cabin.
- **Craigslist: the section code is `search/vac`.** `search/vacation-rentals` is silently dropped and re-runs the query against **For Sale**, giving a clean-looking page of sauna heaters instead of rentals. Confirm the rendered heading reads "Vacation Rentals". Section volume varies wildly by market, and much of it is monthly rentals and RV pads rather than nightly stays.

Full lane contract for a multi-region / multi-platform sweep of this kind: `references/listing-attribute-verification.md`.

## Claim-verification extraction (research lanes)

When a research task demands exact, quotable claims (article source research, challenge/context lanes, fact-checking), do NOT trust search snippets — they are truncated and sometimes wrong. Pattern validated 2026-08-14 on an article research lane:

1. Extract full pages: `./extract/scripts/extract.sh '{"urls": [...]}'` → JSON with `raw_content`; save each page's raw to `/tmp/<topic>/raw_<md5-of-url>.md` so any source can be re-grepped without re-extracting.
2. Sanity-check pages opened: `len(raw_content)` > ~5k chars; short results → escalate to `stealthy-fetch` or swap URL. PDFs fail scrapling — use the arXiv abs page for the abstract; headline numbers from the official PDF can be cited from the search snippet but flag them as "PDF snippet / vendor-reported" in the manifest rather than body-verified.
3. Grep exact claims with context windows, never eyeball: `python3 << 'PYEOF'` heredoc, `re.search(kw, raw, re.I)` then print `raw[max(0,start-400):end+400]` per keyword. Yields quotable sentences verified in body text (this complements the Reddit quote-extraction reference, generalized beyond Reddit).
4. Boilerplate-heavy pages (PRNewswire, vendor blogs) bury the substance 2-3k chars in — anchor-grep past nav chrome (e.g. `raw.find('SINGAPORE')`) instead of reading linearly.
5. Multi-source manifests: classify each source (challenge/support/complicates/context), and write deliverable files BEFORE the final summary — the summary is the part context-cap truncation loses (see Delegation resilience above).
6. **Verification lanes (official + independent)**: require ≥5 official/primary + ≥3 independent sources; classify each CLAIM (not just each source) with the verdict taxonomy `verified_fact / firsthand_account / inference / disputed / speculation / unsupported` + supporting source IDs; an org's own X post (scrapling-extractable, timestamp + reply thread included) is primary evidence even without press coverage; pin ship dates from GitHub release notes, never live doc pages. Full lane recipe, taxonomy table, and pitfalls: `references/claim-verification-lane.md`.

## Pitfalls (all hit during the 2026-08-04 rewrite)

1. **`python3 -c "..."` inside bash breaks on embedded double quotes.** When the Python code needs `"` or `'`, use a quoted heredoc instead: `VAR=x python3 - arg1 << 'PYEOF' ... PYEOF`. Pass data as argv or env vars, NOT by string interpolation.
2. **Heredoc consumes stdin.** To feed HTML into a heredoc Python block, pass it as an argv: `python3 - "$html" << 'PYEOF'` and read `sys.argv[1]` — do NOT also try `<<< "$html"`.
3. **DuckDuckGo URL encoding.** `html.duckduckgo.com` links are percent-encoded and carry a `&rut=...` (or `&amp;rut=...`) suffix. Decode with `urllib.parse.unquote`, then strip `&amp;rut=` BEFORE `&rut=`.
4. **Testing fallback paths.** The script calls `get_brave_key()` internally, so setting `BRAVE_SEARCH_API_KEY=` in the shell does NOT trigger DDG. To test the fallback, stub the function in a temp copy: regex-replace the function body with `echo ""`.
5. **Path resolution between sibling skills.** From `research/scripts/`, the search script is at `../../search/scripts/search.sh` (not `../search/...`) — skills are siblings, not nested.
6. **JS-heavy pages give partial extraction — or none at all.** GitHub/SPAs render client-side. Symptom: `web_extract` (or a plain GET) returns HTTP 200 with only the `<title>` and a few hundred bytes for a page that is obviously rich (course/program/product pages are the usual offenders). Fix: **render it** — the scrapling `fetch` tool is playwright-backed and takes a `css_selector` (e.g. `body`), returning the hydrated DOM text including nav, sections and lists; `extract stealthy-fetch --ai-targeted` or gstack/browser are the fallback for harder cases. Do NOT conclude the site is blocked or walk the archive/Jina ladder — an empty-body 200 is a rendering problem, not a 403/WAF problem.
7. **scrapling binary location.** `scrapling` lives at `~/.browser-use-env/bin/scrapling` (a venv bin, not system PATH). `command -v scrapling || echo "$HOME/.browser-use-env/bin/scrapling"` is the reliable resolver. Python 3.13 has scrapling 0.4.7 installed.
8. **scrapling DDG output is markdown, not HTML.** After `scrapling extract get`, results look like `[Title](//duckduckgo.com/l/?uddg=<urlencoded>&rut=...)`. Parse with regex on `\[([^\]]+)\]\(/duckduckgo\.com/l/\?uddg=...\)`, `urllib.parse.unquote` the uddg param, then strip `&rut=` (both `&rut=` and `&amp;rut=` variants).
9. **scrapling escalation ladder.** Start with `extract get` (plain HTTP + TLS impersonation, fast). If it 402s / returns <200 chars / the page is JS-heavy, escalate to `extract stealthy-fetch ... --ai-targeted`. `--ai-targeted` strips nav chrome and enables ad-block — use it by default for AI consumption.
10. **GitHub content via scrapling is large.** `stealthy-fetch` on github.com returned 50k chars (hit the cap); the old local parser got 39k with worse chrome. Fine for research, just expect big raw_content.
11. **Brave `site:` operator returns 0 even for indexed domains** (live-tested 2026-08-07 on tantrastudio.app). To check whether a domain surfaces at all, use a PLAIN domain query (`q=tantrastudio.app`) and look for the brand in results — `site:` is useless as an index probe on Brave. DDG html endpoint handles `site:` cleanly via scrapling (`q=site%3A<domain>` → explicit "No results found" or real hits, no CAPTCHA). Bing `site:` via scrapling returns a ~296-byte JS shell — not usable for index checks; don't rely on it.
12. **`browse.sh` dies with `exit 134` / a dyld error when `/usr/local/bin/node` is first on PATH** (hit 2026-09-14, killed every search in a cron research run). `~/.local/bin/browse.sh` — the shim AGENTS.md names as the main research line — used bare `node` for URL-encoding, and this box's `/usr/local/bin/node` (v20.8.1) can't load `libicui18n.73.dylib` (`Library not loaded: /usr/local/opt/icu4c/lib/libicui18n.73.dylib`). Symptom: `browse.sh search "..."` prints nothing and exits 134 while `curl` to the same network works fine. Fixed in the script to prefer `$HOME/.hermes/node/bin/node` (v22) and fall back to `python3 -c 'urllib.parse.quote_plus'`. General rule: **never call bare `node` from a script on this machine** — resolve an absolute working binary (`~/.hermes/node/bin/node`, `/opt/homebrew/bin/node`) or use python3; the broken `/usr/local/bin/node` is a live landmine for any cron/launchd job that shells out to `node`.
13. **`~/.hermes/scripts/brave-key` is an EXECUTABLE WRAPPER, not a plain key file** (hit 2026-08-10: `head -1 ~/.hermes/scripts/brave-key | cut -d, -f1` grabbed the `#!/bin/sh` script text → `SUBSCRIPTION_TOKEN_INVALID` 422). Always call it: `KEY=$(~/.hermes/scripts/brave-key next)` or use `search.sh` which does this internally. Never `cat`/`head` the file for a key value.
13. **Wikimedia Commons image sourcing (rights-safe heroes/illustrations, hit 2026-08-17 on the amazon hero swap).** Fulltext `generator=search` on the Commons API is NOISY (irrelevant photos pollute topical queries) — discover via `list=categorymembers` on relevant categories plus known-good titles, and read rights/size via `prop=imageinfo&iiprop=url|size|mime|extmetadata` (LicenseShortName + Artist). Burst-downloading full-res files hard-429s the IP for many minutes ("Your request does not comply with our robot policy, https://w.wiki/4wJS") — even the API and thumb URLs keep failing. The low-impact fetch that survived throttling: `https://commons.wikimedia.org/wiki/Special:FilePath/<File:Name>?width=1400` with 5-6s delays between files; or switch IP (download from the mini). Worked end-to-end recipe (download → claude vision compare → caption with CC credit): `references/hero-image-swap-and-claude-vision.md` in medium-article-pipeline-ops.
14. **windows-1251 pages decode as mojibake, which reads as an empty page.** Russian/CIS legal and government sites (garant.ru, consultant.ru, regional registries) still serve windows-1251. Decoded as utf-8 the body is a wall of replacement characters, and you may wrongly conclude the page is blank or blocked. Probe the decode for a known Cyrillic word rather than trusting the charset header: `for enc in ("utf-8", "cp1251"): cand = raw.decode(enc); if "доверенност" in cand.lower(): break` (catch `UnicodeDecodeError` per attempt, fall back to `raw.decode("cp1251", "replace")`). When a page-extract helper refuses a host outright (private-address / bot heuristic), it is usually a false positive on a real site — fetch directly and strip tags yourself:
    ```python
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
        "Accept-Language": "ru,en;q=0.9"})
    raw = urllib.request.urlopen(req, timeout=30).read()
    # then re.sub away <script|style|svg|nav|footer|header>, strip remaining tags, html.unescape
    ```
    Full working snippet + which Russian legal sources are canonical: `legal-document-drafting/references/ru-legal-source-lookup.md`.

15. **Classify a provider from the current response, not a dated key test.** A historical `SUBSCRIPTION_TOKEN_INVALID` 422, a current rate-limit 429, and a successful rescue through another backend are different states. Report the exact layer and non-secret error; never call all credentials dead because one backend failed. Follow Current routing rather than the old `search.sh` provider order.

## Verification

```bash
# Legacy Brave wrapper probe, not the default route or a current health assertion
~/Desktop/Projects/skills/skills/search/scripts/search.sh '{"query": "hermes agent", "max_results": 2}'
# Inspect the returned provider and live error; do not require Brave success.
# For built-in web_search, also inspect served_by/rescued_from/backend_error.
# A rescued result proves the serving backend worked, not the configured backend.

# DDG fallback (stub get_brave_key to echo "" in a temp copy, then run)
# expect: {"provider": "duckduckgo", ...}

# Extract
~/Desktop/Projects/skills/skills/extract/scripts/extract.sh '{"urls": ["https://www.eleuther.ai/"]}'
# expect: results[0].raw_content non-empty

# Research chain
~/Desktop/Projects/skills/skills/research/scripts/research.sh '{"input": "llm eval", "queries": ["lm evaluation harness benchmarks"]}'
# expect: numbered markdown report, provider-agnostic

# Deep mode (full-page extraction)
~/Desktop/Projects/skills/skills/research/scripts/research.sh '{"input": "topic", "deep": true, "max_pages": 3}' /tmp/deep.md
# expect: report with <details> blocks, footer says "(free, deep mode)"

# scrapling directly (if you need it standalone)
~/.browser-use-env/bin/scrapling extract stealthy-fetch "https://example.com" /tmp/out.md --ai-targeted
```

## References

- `references/brave-ddg-migration-2026-08-04.md` — session detail: why Tavily was used, the migration, full script shapes.
- `references/serp-anti-bot-matrix-2026-08-04.md` — live-tested matrix: which agent/search-engine combos work vs. get CAPTCHA'd on Max's machine.
- `references/deep-research-agents-free-stack.md` — tested 2026-08-05: setup/fixes for gpt-researcher, open_deep_research, STORM, DeepWiki on DeepSeek + DDG (entrypoints, known bugs, DeepSeek API quirks, test-harness pattern).
- `references/reddit-deep-research-workflow.md` — Reddit-specific deep research: batch scrapling, MD5-hash file mapping, quote extraction with proper citation (URL + subreddit + title + username + date), CONSENSUS vs SINGLE-REPORT tagging. Use when verified community-attributed quotes are required (e.g., assessment prep, product research).
- `references/community-discovery-lane.md` — multi-platform community discovery lane (X/Reddit/LinkedIn/HN/GitHub) for article source research: platform access recipes, manifest + notes file contract, support/challenge classification, blocker recording, JSON summary schema. Validated 2026-08-14.
- `references/claim-verification-lane.md` — claim verification lane (official + independent sources) for article source research: ≥5 official/≥3 independent requirement, source-table columns, claim verdict taxonomy (verified_fact/firsthand_account/inference/disputed/speculation/unsupported), vendor-benchmark attribution caveats, worked batch-extract + grep recipe, JSON summary contract. Validated 2026-08-14.
- `references/listing-attribute-verification.md` — listing/attribute verification lane for marketplace and booking sweeps: per-attribute quoted-evidence contract, row schema (`<attr>_evidence`, shared_markers, availability tri-state, access_blocked), lane-partitioning and browser-daemon rules, and the pre-report verification checklist.
