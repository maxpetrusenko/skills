# Tantra Studio — SEO/GEO/AEO + analytics + trust batch (2026-08-11)

Date: 2026-08-11. Related commits/docs: dispatched as two parallel delegate batches (3+3 agents) — verify results before trusting.

## GSC unblock (from Max's screenshot)

Screenshot: `/Users/maxpetrusenko/Desktop/Screenshot 2026-08-11 at 1.01.11 PM.png` (NOTE: filename contains U+202F narrow no-break space before "PM" — direct shell/vision paths break; copy via python `glob` + `shutil.copy2`, then `vision_analyze` on the copy).

GSC Page indexing report for tantrastudio.app:
- 26 known pages, **13 indexed / 13 not indexed** (2 reasons)
- Row 1: **"Discovered - currently not indexed" — 12 pages** (Google found via sitemap, hasn't crawled — new-site crawl priority)
- Row 2: **"Crawled - currently not indexed" — 1 page**
- Timeline: site live ~mid-May 2026, first indexed data Jun–Jul 2026.

Diagnosis: NOT a technical problem (robots Allow, sitemap 200, valid JSON-LD). It's an authority/crawl-priority problem → fix with backlinks + E-E-A-T/trust + internal linking + GSC re-crawl requests. GSC URL Inspection → Request Indexing and Google Business Profile verification REQUIRE Max's Google login — we prep, he clicks.

## Orchestration pattern (worked)

3 separable asks → 3 leaf agents via `delegate_task(tasks=[...])`. For same-repo parallel work, give each agent explicit file ownership and tell them:
- `git add` only their own files, NEVER `git add -A` (repo has untracked scratch dirs)
- `pull --rebase` before push; keep BOTH their changes and other agents' changes when merging HTML
- Verify before commit: node --check, python http.server + curl, Playwright via `/Users/maxpetrusenko/.browser-use-env/bin/python` (browser-use CLI daemon unstable on this Mac — use Playwright directly)
- Report verifiable handles (commit SHA, CI status, live URL), then parent verifies independently.

## Lane 1 — Analytics (agent A)

- Cloudflare Web Analytics beacon (cookieless → no EU consent banner needed; anonymous-brand fit)
- `site/assets/analytics.js`: `window.__track(eventName, props)`, auto `[data-track]` click capture, UTM capture, attaches `ts_ab_variant` to every event, listens for `ts:chat-open` / `ts:chat-message-sent` / `ts:chat-whatsapp-handoff`, delegated wa.me + `/inquiry` + `/referral` click → `cta_clicked`
- Wired into all 45 HTML pages; `docs/analytics-tracking-plan.md`

## Lane 2 — Pricing visibility A/B test (agent B)

- Test: sessions pages only. A = prices visible (from $222 / from $400). B = hidden + "Message for pricing" wa.me CTA
- `site/assets/ab-test.js`: sticky 50/50 via `ts_ab_variant` (cookie/localStorage), stable per visitor, only runs on pages with `[data-ab]`
- Hooks: `data-ab` / `data-ab-price` / `data-ab-cta`; events `ab_variant_viewed` / `ab_variant_cta_clicked`
- 6 files: `site/sessions.html` + `site/sessions/*.html`; `docs/ab-test-pricing-visibility.md`
- Reality check: near-zero traffic until indexing → long time to significance; don't call early.

## Lane 3 — Langfuse LLM tracing (agent C)

- `lib/llm-tracing.ts`: `traceChatCompletion({provider, model, messages, response, latencyMs, metadata})`, plain fetch to Langfuse ingestion, flag-gated `LANGFUSE_ENABLED=false` default, never throws
- Wired into `src/concierge.js` `callDeepSeek()`/`websiteChatReply()`
- `docs/langfuse-concierge-tracing.md`; Coolify app uuid `dj6dgxzvwuyn7e43shdtbu4m`

## Batch 2 (SEO + trust + backlinks)

- Agent D: `docs/backlinks-plan.md` + `docs/backlinks-outreach-template.md` — GBP (address-privacy tradeoff: service-area mode), Bing Places, Yelp/TripAdvisor wellness, directories, guest posts, Qwoted/HARO, 4-week calendar. Docs-only, verified URLs only.
- Agent E: on-page AEO/GEO/SEO — robots.txt AI-crawler allows (OAI-SearchBot, ChatGPT-User, PerplexityBot, ClaudeBot), sitemap completeness (should match `find site -name '*.html' | wc -l`), self-referencing canonicals, internal links (every page linked from ≥2 places), FAQPage JSON-LD (was only 1 page), answer-first light edits, real stats with citations (never fabricated), title/meta refresh; `docs/keyword-map.md`, `docs/gsc-unblock-steps.md`.
- Agent F: `site/trust.html` — standards/values, Review JSON-LD (structured for future real reviews; NO fake ratings), GBP/Trustpilot placeholders, safety FAQ, contact CTA; nav/footer "Trust" link on all 45 pages; `docs/trust-reviews-setup.md`. Verify grep -c 'trust.html' = 45.

## GEO framework reminders (from seo-geo / geo-aeo-optimization skills)

Princeton GEO methods: cite sources +40%, statistics +37%, quotes +30%, authoritative tone +25%, simplicity +20%, technical terms +18%, unique words +15%, fluency +15-30%; FAQPage schema +40% AI visibility; keyword stuffing −10%. Answer-first (first 40–60 words answer the query), question-format H2s, tables/lists, E-E-A-T (author bios, credentials, original data, fresh dates, contact info).

## Post-batch verification checklist

- [ ] All 6 agents' commits on origin/main; CI green (`gh run list -R maxpetrusenko/TantraStudio`)
- [ ] `curl -s https://tantrastudio.app/ | grep -c 'analytics.js'` → 1 (domain lags ~30s; use direct `wrangler pages deployment list` URL first)
- [ ] JSON-LD parses (python json.loads on ld+json blocks); FAQPage count up from 1
- [ ] A/B: force variant B via localStorage, prices hidden + CTA visible; variant A prices visible
- [ ] `curl -s https://app.tantrastudio.app/api/status` → ok:true after src/ push (Coolify auto-deploy)
- [ ] `node tests/concierge.test.mjs` → ALL CHAT TESTS PASSED (Langfuse wrapper must not break fake-key path)
