---
name: deep-research-free-stack
description: "Use for free-stack deep research: run, compare, verify."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [deep-research, storm, gpt-researcher, open_deep_research, deepwiki, verification, deepseek, duckduckgo, free-stack]
    related_skills: [web-search-stack, multi-lane-research-orchestration, research-automation-workflows]
---

# Deep Research on the Free Stack (DeepSeek + DuckDuckGo)

## When to Use

- Max asks to run deep research on a topic (tables, comparisons, rankings, buyer guides) using the open-source research agents.
- Max asks to test/compare/evaluate deep-research tools (gpt-researcher, STORM, open_deep_research, DeepWiki, or new ones).
- Any agent-generated research artifact needs verification before it is presented as an answer.

## Core Rules

1. **Free stack only**: DeepSeek API for LLM (`deepseek-chat` via DeepSeek's endpoint), DuckDuckGo for search. NO Firecrawl, NO Tavily, NO paid search. DeepSeek's API rejects `json_schema` response_format — only `json_object` is supported; route through `deepseek:` langchain-native prefixes or providers that don't force json_schema.
2. **Agent output quality is bounded by SOURCE quality, not architecture.** All three open agents scraped stale shopping blogs (goebikelife, ebikegearlab, bikeride, kayakcambria) and produced 2-3/10 audit scores: wrong current prices, discontinued models, specs blended across generations. Never ship an agent draft as the final answer.
3. **Verification layer is mandatory**: draft → verify → filter → publish (see below).
4. **Match the user's stated goal**: if they reference a prior thread ("the bikes", "same query"), the test query must be THEIRS, not a meta-query. Confirm before burning a fan-out.
5. **SaaS topics: expect to REBUILD the ranked table, not fix rows.** 5-topic test (2026-08-05) showed SaaS drafts are the worst class: PM-tools draft ranked zero actual tools (Top Hat = education platform, Solo Stove = outdoor brand, SoLo = dead domain, MOST = 529 plan); AI-notes draft overstated prices 2-3x and described a dead Notion AI add-on. The verification prompt must say "replace the draft's ranked table with verified tools when the draft has none" — otherwise the verifier wastes effort patching garbage rows.
6. **Expected quality baseline (tested): raw STORM ≈ 3/10, verified ≈ 8/10.** Across 5 diverse topics (keyboards, AI notes, NAS, espresso, PM tools) raw drafts scored 1-5/10 (avg 3.2); verified outputs scored 7-9/10 (avg 7.8). Fast-turnover physical products rot within a year (7/10 keyboard picks were discontinued); hardware drafts get CPUs/EOL wrong; SaaS drafts hallucinate existence + prices. Draft = candidate names + structure ONLY. Never ship a raw draft.

## Improvement Roadmap (2026-08-05, research complete)

Full plan + research: `~/Desktop/Projects/deep-research-test-results/improve-pipeline/IMPROVE-PLAN.md` (+ `perplexity-method.md`, `google-method.md`, `academic-method.md`, `context-sharding.md`, `oss-repos-100k.md`, `websearch-options.md`, `pushback-context.md`).

The 3/10 draft quality is a STRUCTURAL problem: STORM is one-shot (outline → write), not an agent. Converged findings from Perplexity + Google + academic lanes — the five mechanisms that matter, in order:

1. **Plan/decompose before search** — outline + 3-5 sub-questions per section, then search
2. **Bounded iterative loop** (ReAct, max_steps ~8-12) with gap detection — search → read → find missing evidence → search again
3. **Ground every claim to a source** — claim→source table, sentence-level `[url]` citations
4. **Verify before publish** — Self-RAG-style claim classifier `[Supported]/[Contradicted]/[No evidence]`, contradiction second-pass, two-model debate for contested rows
5. **Freshness control** — date-stamped facts + explicit "today is <date>" (FreshLLMs), manufacturer-first source weighting (CRAG-lite)

### Token-budget verdict (adversarial pushback lane, 2026-08-06)

- **Modular stages + compact structured state between stages = YES.** Parallelism for independent searches, auditability, cost predictability — this is the valuable core.
- **100k INPUT ceiling = NO, outdated for 2026 models.** arXiv 2605.23170 (9-LLM audit): newer flagship models hold ±6pp at 64K middle-position; lost-in-the-middle is a positional-encoding artifact (STRING 2410.18745 fixes it +10pts), not a universal model weakness.
- **Handoff loss is the real risk** — RecaLLM 2604.09494 shows retrieval degrades even within a model after reasoning; 4 handoffs at 90% fidelity = 66%. Modular is also ~13% pricier on tokens than monolithic.
- **Stage budgets**: Search = parallel, full context per query. Eval + Ground/Synthesize = 150-200k (cross-referencing needs joint context). Write = 50-100k. Budget OUTPUTS, not inputs.
- **BINDING CONSTRAINT: retrieval precision + grounding, NOT context size.** The 3/10 drafts failed on retrieval quality and grounding discipline.
- **Kill outdated/dead searches at the SEARCH stage, tiered cheap→expensive (Max 2026-08-06):** Tier 0 freshness-constrained queries (Brave `freshness=py/pw/pd`, SearXNG `time_range`, DDG time filters — zero LLM cost, do first); Tier 1 domain routing (product topics → manufacturer/vendor allowlist queried directly, blogs only for color); Tier 2 deterministic pre-fetch validation (`requests.head()` status/redirect/content-type + snippet date-regex — kills 404s and dead domains like solo.com for $0); Tier 3 Observer agent (1-2k token DeepSeek V3 call per batch: keep/kill + reformulated queries, CRAG-style relevant/incorrect/ambiguous scoring, corrective search on kill); Tier 4 survivors only → fetch + extract + evidence log with `retrieved_at` + `snippet_date`. Deterministic tiers kill ~80% of garbage for free; observer handles only judgment. Expected: search/extract token spend down 50%+, stale-blog failure mode eliminated at source.
- **No OSS repo ships this** (14 checked) — closest: dzhng/deep-research (trimPrompt + learnings[]), LangGraph (DIY per-node state), Letta (memory blocks, overkill). We build it.

Not replicable free: proprietary search index depth, citation-RLHF training, frontier model ceiling (DeepSeek ~8.5% HLE vs Perplexity 21.1%).

### Websearch options (catalog in websearch-options.md)
**Free now**: Jina Reader r.jina.ai + s.jina.ai (URL extraction + SERP with citations, 10M free tokens — best free grounding upgrade), SearXNG self-hosted (274 engines), Brave free tier (2k/mo), Wikipedia API.
**Paid-low (needs Max approval)**: Tavily Search $0.008/q, Exa $0.007/q, Linkup $0.005/q, Tavily Deep Research $0.12-2.00/q.
**Paid-high (needs Max approval)**: Perplexity Sonar Pro $0.50-2.00+/q, OpenAI Deep Research $1-5/q, Gemini Deep Research $0.50-3/q. Firecrawl stays BANNED.
Recommendation: Phases 1-3 stay 100% free; paid only after free phases measured, only with Max's approval.

Implementation order (each phase has a proof gate, see plan): Phase 1 draft-stage fixes (outline-first, ReAct loop, query decomposition, freshness) → Phase 2 grounding/verification (claim-source table, CRAG retrieval evaluator, claim classifier, contradiction pass) → Phase 3 frozen eval bench (re-run same 6 topics, per-phase deltas in SCORECARD-evals.md) → Phase 4 paid decision. Slice 1 = new run_research.py doing Phase 1.1+1.3+1.4 on the keyboards topic, proof = draft ≥6/10 no fabricated products.

## Slice 1 SHIPPED (2026-08-06) — run_research.py

Path: `~/Desktop/Projects/deep-research-test-results/slice1/run_research.py`. Generic topic-agnostic research agent (DeepSeek + DDG + Brave, no STORM). Eval ledger: `SCORECARD-slice1.md`.

Architecture: planner (outline + sub-questions + freshness window + domain hints) → tiered search pruning (Tier 0 freshness-constrained queries: DDG timelimit=y for fast topics, Brave freshness=py; Tier 1 domain routing; Tier 2 deterministic pre-fetch validation via requests.head() status/redirect/content-type; Tier 3 observer LLM keep/kill + reformulated queries; Tier 4 survivors → Jina Reader extraction → evidence log) → grounder (batched claim extraction, Self-RAG verdicts SUPPORTED/CONTRADICTED/NO_EVIDENCE) → writer (sentence-level [n] citations + [UNVERIFIED] flags + unverified section).

Results: SAT scoring (evergreen) 7/10 — 76 claims, honest unverified section, caught CAT-exam contamination; Keyboards <$150 (product) 5.5/10 — 126 claims, observer killed Alibaba Q&A/Taobao/dictionary junk, BUT crowned Epomaker TH80 Pro which is DISCONTINUED (stale guide passed the observer). Cost $0.0035-0.026/topic, 2-4 min.

KNOWNS + PITFALLS:
- Grounder MUST batch sources (4/batch, 1800 chars each) — one giant prompt truncates and yields 2 claims instead of 76.
- A "best of 2026" guide can still recommend dead products; freshness helps but does NOT replace the availability/existence lane. Slice 2 wires the verification lane INTO the pipeline: after ground, top picks → manufacturer-page status check → DQ discontinued, report [VERIFIED]/[DISCONTINUED] per pick.
- Run with `~/Desktop/Projects/deep-research-test-results/venv/bin/python` (has openai, requests, duckduckgo_search; /tmp venvs get wiped between sessions).
- Jina Reader anonymous is 401-blocked from AS7018 (AT&T) IPs as of 2026-08-06 — fetch_text falls back to raw requests (fine for server-rendered pages); JS-rendered product pages end up UNVERIFIED without a JINA_API_KEY or browser fetch.

## Slice 2 SHIPPED (2026-08-06) — availability lane wired IN

Path: `~/Desktop/Projects/deep-research-test-results/slice1/run_research.py`. Eval: `SCORECARD-slice1.md` (Slice 2 section).

Architecture: ground → `extract_picks` (1 cheap LLM call: product picks + candidate official URLs from the claims table) → `stage_availability` (per-pick, ZERO LLM: find official page — evidence URL on vendor domain first, then DDG/Brave search preferring product-path URLs — then raw-HTML signal classification) → writer constrained: ONLY VERIFIED products may rank or be crowned; DISCONTINUED/OOS → "Discontinued & Unavailable" section; UNVERIFIED → flagged candidates section.

Verdict taxonomy + signals (deterministic, from verify-research-draft-ground-truth skill):
- DISCONTINUED: http >= 400; product-path URL redirects to site root (Shopify dead-listing pattern); `<title>` contains 404/not-found; product-path page with no buy-form/price signals.
- VERIFIED: real buy form present (`action="/cart/add"` or `name="add"` — NOT the raw 'add to cart' string, that's theme-JS noise) OR price signals (`"price":`, itemprop, og:price). Jina-rendered markdown fallback for JS shells when available.
- OUT_OF_STOCK: oos/sold-out text and no buy form (still excluded from ranking).
- UNVERIFIED: no official page found; checked page is site root/category (not product); JS-shell title ("Loading...") with no render available; any ambiguous case. Never crowned.

Proof (2026-08-06): keyboards run — 6 VERIFIED / 1 OOS / 3 UNVERIFIED, all ranked picks [VERIFIED], no dead crown (was: crowned discontinued TH80 Pro). SAT evergreen run — lane skips gracefully ("no product picks"), no regression. Lane cost ≈ $0 (1 LLM call + HTTP signals). 7/7 agreement with the 08-05 manual verification ground truth; out-verified it once (C3 Pro has a LIVE qmk-via-wired listing the manual lane's old-slug check missed).

PITFALLS (Slice 2, all hit live):
- Planner domain_hints are AUTHORITY hints (can be review sites like rtings.com) — never treat them as vendor domains for availability checks, or every pick "verifies" against the review category page.
- Redirect-to-root = discontinued ONLY when the checked URL was a deep product link; a search result that was already the homepage is UNVERIFIED, not dead.
- JS-rendered stores (title "Loading...") have zero signals in raw HTML — that's UNVERIFIED, never DISCONTINUED.
- `add to cart` string count is theme-JS noise (18 hits on a homepage bundle); use `action="/cart/add"` / `name="add"` form count.
- DeepSeek API times out intermittently on long runs — llm() has a 120s timeout + 1 retry.
- Search fallback must prefer product-path URLs (`/products/` or model slug in path) over any official-domain hit, or you check the brand homepage.

## Slices 3-4 SHIPPED (2026-08-06) + Phase 3 bench + Phase 4 decision

Slices 3+4 add to run_research.py:
- **Successor lane** (`stage_successors`): for DISCONTINUED/OOS picks, search brand's official domain for successor product pages, availability-verify each, one cheap LLM call to name the direct successor + price. Smoke-tested: Epomaker TH80 Pro → TH80 V2 Pro ($69).
- **Contradiction second-pass** (`stage_contradictions`): one LLM call over the claims table → contradictions + uncorroborated list; writer flags [CONTESTED] / [UNVERIFIED] instead of silently picking sides. (Same-model second pass is the free-stack version of two-model debate.)
- **SaaS live-signals**: signup CTA + pricing page = VERIFIED for software topics only (`_topic_is_saas` gate — product topics must not verify from homepage boilerplate).
- **Robust pick extraction**: product-relevance pre-filter → LLM picks merged with a brand+model regex pass (`_auto_pick_candidates`, stopword + junk-phrase + topic-category gated) so extraction is complete even when claims are descriptive ("X is a budget keyboard") or truncated.
- **Planner shape drift guard**: `_flatten_subquestions` handles planner returning [{section, questions:[...]}] instead of flat strings (hit live on NAS bench).
- **Candidate-URL fallback**: evidence slugs can be stale/truncated (a Keychron V3 Max slug 404'd while the live page had `-custom-` in the slug). `candidate_urls_for` + `stage_availability` try evidence URLs then search results in order, keep first VERIFIED, accept OOS only from real `/products/` pages (user-guide `/pages/` boilerplate excluded).
- Ablation flag: `--skip-availability` (Phase-3 runner).

Phase 3 bench (6 frozen topics, 2026-08-06): avg 272s / $0.0276 / 33 sources / 96 claims. Zero dead picks ranked across all topics (Slice-1's TH80-Pro crown is structurally impossible now). pm-tools — the worst Phase-0 topic (ranked zero real tools: Top Hat/Solo Stove/dead SoLo) — now 8/10 VERIFIED. ebikes: 4 VERIFIED / 2 OOS / 4 UNVERIFIED (matches manual lane's "most budget ebikes sold out"). NAS weakest (1/6 VERIFIED) because Synology/QNAP official pages have no buy-forms (retailer model) → honest UNVERIFIED; NAS-style topics need a retailer check. Contradiction pass flagged 12 uncorroborated on NAS.

Phase 4 decision: **STAY FREE.** Paid (Tavily $0.008/q, Perplexity $1-3/topic) costs 40-200x and buys nothing the residual gaps need; those gaps (JS-store UNVERIFIED, spec/cert checks, price-MSRP) are free-fixable (JINA_API_KEY, spec lane, price lane). Decision memo: `slice1/PHASE4-DECISION.md`.

PITFALLS (Slices 3-4):
- OOS verdict from a brand homepage or `/pages/` user-guide is boilerplate, not evidence — only accept OOS from `/products/` URLs.
- Auto-extracted picks need a topic-category gate or you verify "Sport bikes under 750cc" inside a keyboards report (hit live).
- Planner output shape drifts across runs (dicts vs flat lists) — always normalize before use.
- Evidence-URL slugs rot; a 404 evidence slug must not sink a pick whose live page search finds.
- Run with `~/Desktop/Projects/deep-research-test-results/venv/bin/python`; bench harness: `run_bench.sh` + `aggregate_bench.py` in slice1/.

## Slices 3-4 SHIPPED (2026-08-06) — successors, contradictions, SaaS signals

Same file + bench harness: `run_research.py`, `run_bench.sh`, `aggregate_bench.py` in `~/Desktop/Projects/deep-research-test-results/slice1/`. Ledgers: `SCORECARD-slice1.md`, `SCORECARD-evals.md`, `PHASE4-DECISION.md`.

Added after Slice 2:
- **Successor lane** (`stage_successors`): for DISCONTINUED/OOS picks, search the brand's official domain for successor product pages, availability-check them, then one cheap LLM call names the successor + price. Smoke-tested: TH80 Pro → TH80 V2 Pro ($69). Bench reality: names few successors when brands are OOS-heavy (no VERIFIED candidates on the brand domain) — successor-via-retailer search is the open improvement.
- **SaaS live signals**: `signup_cta` + `has_pricing` → VERIFIED ("live service") — BUT gated by `_topic_is_saas(plan)` so product topics (keyboards/espresso/ebikes) can NEVER verify a pick from homepage boilerplate. PM-tools/AI-notes got 8/10 VERIFIED this way.
- **Contradiction second-pass** (`stage_contradictions`): flags claim pairs that disagree + uncorroborated single-source claims; writer must state both sides and mark unresolved rows [CONTESTED]. NAS bench flagged 12 uncorroborated.
- **Phase 3 bench (6 topics, final code)**: keyboards 6V/1DQ/1OOS/2UNV, ai-note-apps 8V/2UNV, pm-tools 8V/2UNV, nas 1V/5UNV + 12 uncorroborated, ebikes 4V/2OOS/4UNV, espresso 2V/6OOS/2UNV. All ranked tables zero dead crowns. Cost $0.025-0.030/topic, 4-5.5 min.
- **Phase 4 decision: STAY FREE.** Paid APIs cost 40-200x and buy nothing the free pipeline doesn't deliver; residual gaps (JS-store UNVERIFIEDs, spec/cert checks) are fixable free.

PITFALLS (Slices 3-4, all hit live — full detail + fix recipes in `references/slice2-4-verification-lane-2026-08.md`):
- **Claims are source-ordered; product picks sit past truncation windows.** `extract_picks` must pre-filter claims to product-relevant ones, then merge LLM picks with a brand+model regex pass (`_auto_pick_candidates`). Without it: 1 junk pick instead of 12.
- **Auto-extraction needs stopwords + junk phrases + a topic-category gate** or it emits "Sport bikes under 750cc" inside a keyboards report, "Rivian R2" in espresso, "RTINGS.com has tested 296". Category gate = claim must mention a plan-title content word.
- **Evidence candidate URLs can be stale/truncated slugs that 404** (Keychron `...-wireless-mechanical-keyboard` vs live `...-wireless-custom-mechanical-keyboard`). `find_official_url` must try candidates IN ORDER and keep the first VERIFIED — never trust the first official-domain hit.
- **OOS verdicts only count on real `/products/` URLs.** Homepages and Shopify `/pages/` user-guide pages carry OOS/sold-out boilerplate; a homepage check produced 6 false-OOS espresso verdicts. `_product_path` must exclude `/pages/`.
- **Planner sub-question shape drifts** (flat strings one run, `[{section, questions:[...]}]` dicts the next) — the dict-shaped run searches garbage ("getting to know someone" pages) and yields 0 evidence. Normalize with a flattener; the observer saved the run by killing everything.
- **SaaS VERIFIED branch must be topic-gated** — without the gate, breville.com homepage boilerplate can VERIFY a coffee machine.
- **NAS-style manufacturers (Synology/QNAP/Asustor) sell via retailers — no buy forms on official pages → honest UNVERIFIED, not DQ.** The availability lane answers "can you buy it on the official page"; for existence+specs topics it under-verifies by design. Record as a limitation, not a bug.

## Token-Budgeted Modular Architecture (Max's 100k constraint, verified 2026-08-06)

Max's design rule: **scope every agent task to ~100k tokens; the model degrades with longer context; chain modular single-purpose agents passing compact state.** Research verdict (context-sharding.md, oss-repos-100k.md, websearch-options.md in `~/Desktop/Projects/deep-research-test-results/improve-pipeline/`): the premise is CONFIRMED.

- **Lost-in-the-middle is quantified** (Liu et al, NAACL 2024): facts in the middle third of a 20-doc context lose ~15-25% accuracy; multi-needle synthesis <50% at 32k+ tokens. RULER: effective context is 30-50% shorter than nominal window.
- **Cost math**: 5×100k modular on DeepSeek ≈ $0.39/run vs monolithic 500k on GPT-4o ≈ $1.28 (3.3x cheaper) — modular is cheaper AND avoids attention degradation.
- **Budget flex**: 100k default per agent; Ground/Synthesis stage flexes to 120-150k (needs all artifacts simultaneously); Plan stage compresses to 60-70k; NEVER exceed 150k (attention cliff).
- **State passing**: compact JSON between stages — query (~170t) → outline (~400t) → claim-source table (~6k) → gaps/verdicts (~8.8k) → drafts (~20k) → report (~15k). Rule: if a state exceeds ~15k tokens before a stage, distill it first.
- **NO open-source repo enforces per-task token budgets** (checked 14: STORM/Co-STORM, gpt-researcher, smolagents, OWL, LangGraph, Perplexica/Vane, nanobrowser, dzhng/deep-research, deep-searcher, Letta, MiroThinker, open-deep-research, DocsGPT). Closest: dzhng/deep-research (25k-char per-result trim + learnings[] state), LangGraph (per-node state dict — the right scaffold, DIY enforcement), Letta/MemGPT (memory paging — overkill for bounded research). Conclusion: build it ourselves; that IS the differentiator.
- **Websearch options** (full catalog in websearch-options.md): FREE NOW — Jina Reader r.jina.ai + s.jina.ai (URL extraction + SERP with citations, 10M free tokens; best free grounding upgrade), SearXNG self-hosted (274 engines), Brave free tier (2k q/mo), Wikipedia API. PAID-LOW (needs Max approval) — Tavily Search ($0.008/q), Exa ($0.007/q), Linkup ($0.005/q), Tavily Deep Research ($0.12-2.00/q). PAID-HIGH (needs Max approval + budget) — Perplexity Sonar Deep Research ($0.50-2.00+/q), OpenAI Deep Research ($1-5/q), Gemini Deep Research ($0.50-3/q). Firecrawl stays BANNED. Recommendation: Phase 1-3 stay 100% free.
- Full architecture detail: `references/token-budgeted-architecture-2026-08.md`.

## Tool-by-Tool Free-Stack Status (verified 2026-08-05)

| Tool | Status on free stack | Setup notes |
|------|---------------------|-------------|
| STORM (stanford-oval/storm) | ✅ Best for narrative + tables | `pip install duckduckgo_search`; patch `knowledge_storm/rm.py` (backend="auto", custom giveup handler); `STORMWikiRunner` takes positional args; real search works |
| open_deep_research (langchain-ai) | ⚠️ Runs, but searchless | Drop redundant `.compile()`; `deepseek:` prefix + GET_API_KEYS_FROM_CONFIG=true + apiKeys dict; search_api="none" (native search is paid-only); searchless runs HALLUCINATE provider support |
| gpt-researcher (assafelovic, v0.14.7) | ❌ Fragile / broken end-to-end | FAST_LLM/SMART_LLM/STRATEGIC_LLM (provider:model), DEEPSEEK_API_KEY env var, EMBEDDING='huggingface:all-MiniLM-L6-v2', RETRIEVER=duckduckgo + `pip install duckduckgo_search`, typing import patch, report_source MUST be "web"; segfaults (139) in embedding/multiprocessing step |
| DeepWiki (deepwiki.com) | ✅ Free cloud, repo-docs ONLY | Cannot do topic research — repo comprehension only. Swap github.com → deepwiki.com |

Full per-tool diagnostics, exact patches, and working runner scripts: `references/free-stack-deep-research-2026-08.md`.

## Verification Layer (the methodology)

1. **Draft**: deep-research agent produces raw comparison (fast, free — good for candidate discovery and structure).
2. **Verify**: fan out one Hermes verification lane per slice (e.g. per price tier). Each lane checks EVERY row against ground truth:
   - Manufacturer official page for CURRENT MSRP (never sale/clearance/refurb price; state price type)
   - In-stock vs discontinued vs replaced (name verified successor + price)
   - Spec cross-checks: motor brand (not just wattage), battery Wh, class definition (Class 3 = pedal-assist to 28 mph; throttle is NOT a class marker), weight
   - Certifications where relevant (e-bikes: UL 2849 electrical system, UL 2271 battery) + replacement-battery availability + warranty/recall
   - Mark anything unverifiable as "unverified" — never invent
3. **Filter**: disqualify over-budget/discontinued entries; replace with verified in-stock alternatives.
4. **Publish**: final table with per-row source URL, verification date, and confidence note. That artifact survives an independent audit.

### HARD DISQUALIFICATION RULE (Max-enforced, ebikes 2026-08-05)

- **Discontinued / sold out / 404 = automatic disqualification.** A dead product NEVER appears as a ranked row — not even as a "rank —" row or a placeholder. Ranked tables contain ONLY verified in-stock current models.
- Dead picks go in a separate "**Disqualified**" section below the ranking, each with the evidence (URL + status) and the verified successor (name + price) when one exists. That section is for audit trail, not ranking.
- Anything unverifiable (price, spec, availability) stays OUT of the ranked table or is explicitly flagged "UNVERIFIED" — never invented, never ranked on faith.

### Verification lane briefs (one lane per slice, fan out via delegate_task)

Each lane receives the raw draft rows for its slice and must return per-row verdicts with source URL + date:

- **Availability lane**: manufacturer official page → IN STOCK / DISCONTINUED / SOLD OUT / 404. Also check official successor (name + price).
- **Price lane**: current official MSRP only (never sale/clearance/refurb as the headline); state price type; flag anything unverifiable.
- **Specs lane**: motor brand (not just wattage — Bafang vs Brose vs Bosch matter), battery Wh, class definition (Class 3 = pedal-assist to 28mph; throttle is NOT a class marker), weight.
- **Cert lane**: UL 2849 (system) / UL 2271 (battery) where relevant; battery replacement availability; recall/warranty flags.
- **Successor lane**: for every discontinued pick, name the verified successor + price, or mark "no direct successor".

Output contract: ranked table with per-row [source URL, verification date, confidence], then Disqualified section, then scorecard (draft claim vs verified reality). No dead product anywhere in the ranked table.

Source hierarchy: manufacturer official pages > independent instrumented reviews (e.g. electricbikereview.com) > shopping blogs (unreliable — do not trust). Google SERP is blocked from Max's IP for all agents; use the web-search-stack (Brave rotating keys + DDG via scrapling).

## Pitfalls

- **NEVER run STORM drafts in parallel — run sequentially.** 5 concurrent runs (tested 2026-08-05) crash in two ways: (a) DDG rate-limits under concurrent load → empty SERPs → `cosine_similarity` ValueError on empty array (`Expected 2D array, got 1D array instead: array=[]` in `storm_wiki/modules/storm_dataclass.py` `retrieve_information`); (b) concurrent sentence-transformers encoding on Apple MPS segfaults (exit 139/133). One STORM run at a time, 10s gap between topics, works reliably (~3 min/topic). If 5 topics: sequential driver script, not 5 background processes.
- **Test-subject drift**: burning a 3-lane fan-out on a meta-query when Max wanted the original subject (ebikes) wastes the whole session and produces "I don't see bikes in those searches" feedback.
- **/tmp wipes**: research artifacts in /tmp are gone between sessions. Copy to a stable dir (~/Desktop/Projects/deep-research-test-results/...) and hand Max absolute paths.
- **mkdir before redirect**: background runs die instantly with "No such file or directory" if the log/output dir doesn't exist yet. `mkdir -p` first.
- **Silent failures**: agent sub-logs often go to file handlers that write nowhere visible (run_report-style runners without a logs dir). Check the tool's own log path (e.g. logs/app.log) before concluding zero results = zero work.
- **Provider/enum drift**: these tools rename env vars and enum values across versions (FAST_MODEL→FAST_LLM, report_source "web_search"→"web"). Verify against the installed source, not prior-session memory.
- **delegate_task caps at max_concurrent_children (3 on this setup)**: a `tasks` array of 5 fails with "Too many tasks: 5 provided, but max_concurrent_children is 3". Split verification fan-outs into 3+2 batches and dispatch sequentially (verified 2026-08-05).

## Verification Checklist

- [ ] Free stack only (DeepSeek + DDG; no Firecrawl/Tavily).
- [ ] Test query matches Max's stated goal (not a meta-query).
- [ ] Draft from agent → verification lanes → filtered → published with per-row sources + dates.
- [ ] Artifacts copied to stable Desktop dir; paths handed over.
- [ ] Unverifiable rows marked, not invented.
