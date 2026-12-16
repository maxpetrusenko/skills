# Community Discovery Lane — workflow (article source research)

Context: a delegated "LANE N (community discovery)" research task for an article. Goal: inspect ≥8 unique external community sources across ≥4 platform classes (X, Reddit, LinkedIn, specialist forums/practitioner communities), classify each vs. the article thesis, record complaints/limitations, and hand back a JSON summary. Validated 2026-08-14 on a Hermes Agent review lane.

## Deliverable contract (write files FIRST, then summarize)

- `<article>/research/lane<N>-manifest.md` — source table: URL, title, platform, date, what it establishes, classification (SUPPORTS / CHALLENGES / CHALLENGES (mixed) / BLOCKED) vs. the article thesis; summary counts; sentiment summary.
- `<article>/research/lane<N>-notes.md` — per-source detail with EXACT quotes + locators (Reddit permalink IDs like `ok0j029`, HN author names, GitHub issue event timestamps), plus a cross-source patterns section (the 3–5 recurring themes: adoption, cost, maturity, trust).
- Final reply: single JSON object matching the parent's schema (`sources_inspected`, `x_count`, `reddit_count`, `linkedin_count`, `forum_count`, `challenging_count`, `blockers[]`), no prose around it.

Writing deliverables before summarizing is mandatory — context-cap truncation loses the summary, never the files (see main SKILL.md "Delegation resilience").

## Per-platform recipes (tested 2026-08-14, Mac)

1. **Discovery search**: `~/Desktop/Projects/skills/skills/search/scripts/search.sh '{"query":"...","max_results":8}'` (Brave → DDG fallback). Brave `site:` is useless — use plain queries with brand terms (e.g. `hermes agent linkedin nous research`). For HN: hn.algolia.com `search?query=…&tags=story&hitsPerPage=10` gives objectID + points + comment counts — the story IDs are then used with the items API.
2. **Reddit**: `~/.browser-use-env/bin/scrapling extract get "https://old.reddit.com/r/<sub>/comments/<id>/<slug>/" /tmp/lane2_<name>.md --ai-targeted` → 200 with full comment tree. The comment section sits between the "all N comments" line and "Comments, continued..." — skip the sidebar "More from r/..." nav noise. Locators = comment permalink IDs; also record file+line of the extract. A 35–90KB thread is fine; read the comment range, not the nav.
3. **X**: same scrapling recipe on `https://x.com/<user>/status/<id>`. Output starts with `User on X: "<full post text>"`, then body with date/time, view count, and the first few visible replies. Logged-out wall follows — no like/RT totals. Enough to cite official announcements and public replies; state the limitation instead of promising engagement numbers.
4. **HN**: `curl -s "https://hn.algolia.com/api/v1/items/<objectID>" -o /tmp/hn.json` → `children[]` recursion (author, created_at, text) yields the WHOLE comment tree in one call. Strip HTML tags from `text`. Story metadata (title/url/points) is in the same payload.
5. **GitHub**: repo meta `GET /repos/O/R` (stars, `has_discussions`, `open_issues_count`, `pushed_at`); issue `GET /issues/<n>`; comments `GET /issues/<n>/comments`; history `GET /issues/<n>/timeline` with header `Accept: application/vnd.github+json`. Timeline events include `user_blocked`, `comment_deleted`, `renamed`, `cross-referenced`, `labeled`, `closed` with actor + timestamp — this is how you PROVE an issue was scrubbed (title/body now ".") even when the visible content is empty. GitHub search API won't find scrubbed issues by content — locate them via HN/news references, then pull the timeline.
6. **LinkedIn**: expect the authwall on both posts and Pulse articles (`get` and `stealthy-fetch` both return "Agree & Join LinkedIn"). Verify once, then record `linkedin_access_blocked` in `blockers[]`, count the URLs in `linkedin_count`, and mark them "BLOCKED (discovery signal only)" using search-result titles. Don't burn the lane trying to defeat it.
7. **Practitioner blogs / Substack**: count as forum-class sources; they often carry the sharpest limitations quotes (setup friction, trust gaps) and are fully extractable.

## Classification rules

- Classify each source against the ARTICLE THESIS (not against the product in general). A quote praising features still counts CHALLENGES if the thesis overclaims that feature's reliability.
- Quotes must be exact words with a locator (permalink ID / author / timestamp) — no paraphrase-as-quote. Community sources are discovery signals, never sole verification of material facts.
- Research articles need ≥3 challenging/limiting sources — hunt deliberately for complaints (bugs, Windows issues, migration problems, orchestrator failures, governance controversies, token costs). The strongest challenges are often in the comments, not the headline.
- End with a cross-source patterns section: the 3–5 themes that recur (e.g. adoption real, cost brutal, orchestrator immature, trust controversy) — these become the article's hedging points.

## Pitfalls hit

- `curl | python3` triggers the security scanner (auto-approved but noisy) — write JSON to a file with `-o`, then parse the file.
- GitHub `has_discussions: false` is common — don't assume a Discussions section exists; use issues + HN + blogs instead.
- X card/`t.co` links show the target URL text (e.g. "RFC: review the Kanban (PR #16100)") — good enough for citation, no need to resolve the shortlink.
- Scraped HN comment text is HTML-escaped (`&#x27;`, `&gt;`) — unescape before quoting.
- Blocker strings in the JSON summary must be the exact tokens the parent expects (`linkedin_access_blocked`, `x_access_blocked`, `reddit_access_blocked`) — use those names verbatim.
