# Slices 2-4: Availability/Successor/Contradiction Lanes — Detail & Bench (2026-08-06)

Companion to SKILL.md "Slices 3-4 SHIPPED". All code in
`~/Desktop/Projects/deep-research-test-results/slice1/run_research.py`.
Ledgers: `SCORECARD-slice1.md`, `SCORECARD-evals.md`, `PHASE4-DECISION.md`.

## Architecture (final)

planner → tiered prune → ground → extract_picks → stage_availability → stage_successors → stage_contradictions → writer

- `extract_picks`: 1 LLM call + deterministic brand+model regex merge (`_auto_pick_candidates`).
- `stage_availability`: ZERO LLM per pick. `candidate_urls_for` (evidence URLs → search product-path URLs → any official URL), then `availability_verdict` per URL, keep first VERIFIED; OOS only accepted from real `/products/` URLs.
- `stage_successors`: for DISCONTINUED/OOS picks, brand-domain successor search → availability-check candidates → 1 LLM call names successor + price.
- `stage_contradictions`: 1 LLM call over claims → {contradictions: [{claims, resolution}], uncorroborated: [{claim, source_url}]}; writer marks unresolved [CONTESTED].
- Writer: only VERIFIED ranks; DQ/OOS → Discontinued & Unavailable section with evidence URL + named successor; UNVERIFIED → flagged candidates; contradictions stated both-sides.

## Verdict signals (final, deterministic)

- DISCONTINUED: http>=400 | product-path URL redirects to site root | title contains 404/not-found | product-path page with no buy-form/price signals (and not a JS shell)
- VERIFIED: `action="/cart/add"` or `name="add"` form count >=1 | price signals (`"price":`, itemprop, og:price) | JS-rendered via Jina fallback | SaaS: signup_cta + has_pricing BUT only when `_topic_is_saas(plan)`
- OUT_OF_STOCK: oos/sold-out text and no buy form, AND checked URL is a real product page
- UNVERIFIED: no official page | root/category/blog page | JS-shell title ("Loading...") with no render | any ambiguity. Never crowned.

## Bugs hit + fixes (all verified against live sites)

1. rtings.com in planner domain_hints treated as vendor → every pick "verified" against the review category page → false DISCONTINUED. Fix: `_official_domain_set` = VENDOR_DOMAINS allowlist only.
2. Redirect-to-root fired on search results that were already the homepage (redragon.com/). Fix: only counts when the CHECKED url had a deep path.
3. `add to cart` raw string count = theme-JS noise (18 hits in bundles). Fix: count real buy forms.
4. JS-shell product pages (title "Loading...", e.g. nuphy.com) have zero raw signals → were DISCONTINUED. Fix: js_shell → UNVERIFIED (Jina render tried first; anonymous Jina 401-blocked from AS7018, so UNVERIFIED is common).
5. DeepSeek API timeouts killed a run mid-pipeline. Fix: 120s client timeout + 1 retry in llm().
6. Pick extraction truncated at claims[:60]/9000 chars → 1 junk pick (Gateron switch) instead of 12 boards. Fix: `_product_relevant_claims` pre-filter + 16k window.
7. LLM pick-extractor too strict for descriptive claims ("X is a budget keyboard" ≠ "best"). Fix: regex auto-extraction merged in; availability lane judges every candidate.
8. Auto-regex greedy: "The Keychron V5 Max", "Over 48", "October 2025", "In 2026". Fix: stopword set + digit-model requirement + pure-year exclusion + trailing-verb trim.
9. Cross-topic junk: "Sport bikes under 750cc" in keyboards, "Rivian R2"/"BMW iX3" in espresso, "RTINGS.com has tested 296". Fix: `_PICK_JUNK` phrases + `_category_words(plan)` gate (claim must mention a plan-title content word).
10. Planner sub-question shape drift (dicts `{section, questions:[...]}` instead of flat strings) → garbage queries → 0 evidence (NAS bench run). Fix: `_flatten_subquestions`. Observer saved the run by killing all junk results.
11. Stale/truncated evidence slugs sink live picks: Keychron V3/V5/V6 Max checked on `...-wireless-mechanical-keyboard` (404) instead of live `...-wireless-custom-mechanical-keyboard`. Fix: `candidate_urls_for` tries candidates in order, keeps first VERIFIED.
12. User-guide pages (`/pages/...`) produce OOS boilerplate → false OOS (Keychron K2 Pro). Fix: `_product_path` excludes `/pages/`; OOS final only on `/products/` URLs.
13. Homepage OOS boilerplate → espresso 6 false-OOS (breville.com/, miicoffee.com/). Fix: same product-URL OOS gate + SaaS branch topic-gated (`_topic_is_saas`).

## Bench (frozen 6-topic set, final code)

Driver: `run_bench.sh` (sequential, 8s gaps — DDG rate limits under concurrency). Aggregator: `aggregate_bench.py`.

| Topic | Time(s) | Cost | Sources | Claims | Verdicts |
|---|---|---|---|---|---|
| keyboards <$150 | 292 | $0.0289 | 34 | 111 | 6V / 1DQ / 1OOS / 2UNV |
| ai-note-apps | 236 | $0.0278 | 33 | 107 | 8V / 2UNV |
| nas <$500 | 291 | $0.0273 | 30 | 62 | 1V / 5UNV + 12 uncorroborated |
| espresso <$500 | 293 | $0.0251 | 30 | 93 | 2V / 6OOS / 2UNV (post-fix re-run in flight at session end) |
| pm-tools | 263 | $0.0302 | 35 | 116 | 8V / 2UNV |
| ebikes <$2000 | 254 | $0.0263 | 33 | 89 | 4V / 2OOS / 4UNV |

Phase 0 baseline: STORM raw 3.2/10; verified 7.8/10 via MANUAL lanes. Final pipeline: ~7/10 draft + inline verdicts, zero dead crowns, ~$0.03/topic.

## Phase 4 decision (memo: PHASE4-DECISION.md)

STAY FREE. Tavily/Perplexity/OpenAI Deep Research cost 40-200x and buy retrieval depth we don't need. Residual gaps are free-fixable: JINA_API_KEY (clears JS-store UNVERIFIEDs), spec/cert lane (Phase 5), price-MSRP lane, auto-extract category filter. Re-evaluate paid only if known-answer recall failures exceed ~15% or a specific high-stakes topic needs frontier synthesis — pay per-query, don't switch the pipeline.

## Known limitations (recorded, not bugs)

- NAS-style brands (Synology/QNAP/Asustor/TerraMaster) sell via retailers → no buy forms on official pages → honest UNVERIFIED. Lane answers "buyable on official page", not "exists + specs". Existence-mode verification is a separate future lane.
- Successor lane finds nothing for OOS-heavy brands (search restricted to brand domain; all candidates OOS). Retailer-search would raise coverage.
- Anonymous Jina Reader 401-blocked from AS7018 (AT&T) — JS-store picks stay UNVERIFIED without a JINA_API_KEY.
- Auto-extract still emits minor cross-category noise (mice/headsets/OS in keyboard topics); it dies at UNVERIFIED and never ranks.
