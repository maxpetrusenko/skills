# Social-Poster content drift — Aug 17, 2026 diagnosis

Max: "anything wrong with ssm agent? it started posting non ai related posts?"
Result: diagnosed feed-selection gap, added an AI-topic gate, deployed, verified live.

## Evidence

Recent published posts (all 3 daily `image_post` lanes → X + LinkedIn), from the DB:

| published_at (UTC) | title | source | topic |
|---|---|---|---|
| 2026-08-16 19:00 | The weekend is 100 years old | theguardian.com/money | NON-AI |
| 2026-08-16 17:00 | Super El Niño Keeps Growing | severe-weather.eu | NON-AI |
| 2026-08-16 15:00 | Claude: System Prompts | platform.claude.com | AI |
| 2026-08-15 19:00 | First At-Home Test for Infected Ticks | smithsonianmag.com | NON-AI |
| 2026-08-15 17:00 | The other Sean Byrne doesn't exist | conic.al | NON-AI |
| 2026-08-15 15:00 | Auto-research with codex: 232x Faster Kernel | sankalp.bearblog.dev | AI-ish |
| 2026-08-14 17:00 | Australia Home Battery Boom | e360.yale.edu | NON-AI |
| 2026-08-14 15:00 | Accelerating GPT-5.6 Sol Ultrafast | cerebras.ai | AI |
| 2026-08-14 12:00 | Liked X post by @akshay_pachaar (DeepSeek Harness) | x.com | AI |
| 2026-08-13 19:00 | Gemini 3.7 Flash | blog.google | AI |

Pattern: Aug 12–14 was all AI (fresh Anthropic/OpenAI/Google posts). From Aug 14 evening,
high-traction non-AI HN front-page stories won the ranking. Not a code regression:
last pipeline change was Jul 25 (git log on src/lib/pipeline/runners was empty since 07-25).

## Root cause

- Feed pool is tech+AI, not AI-only: `DEFAULT_RSS_FEEDS` in src/lib/rss-config.ts
  (HN weight 20 = highest, TechCrunch/Verge 15, Ars/Wired/IEEE 12, + AI blogs 10–18).
- `scoreItem` in feed-engine.ts: total = freshness(≤28) + AI-keyword relevance(≤24, a BOOST
  not a gate; `DEFAULT_AI_KEYWORDS` at feed-engine.ts:69) + sourceWeightScore + tractionScore×(tractionWeight/10).
- `selectFeedStoryForSchedule` was literally "first story with an image" — no topic filter.
- Workspace settings (rss_settings): candidate_pool_size 24, minimum_score 0, keyword_boost_terms [].
- `enrichSummaryIfNeeded` + `draftHumanPostContent` write captions from the story — no topic check.

## The fix (commit bd3ea1d, deployed live)

- New `src/lib/pipeline/runners/ai-topic-gate.ts`: deterministic gate.
  - `AI_TOPIC_TERMS`: ~60 specific keywords. Deliberately EXCLUDED bare "ai", "model", "agent",
    "tokens" (false positives: "said"/"email"/"fashion model"/"real estate agent"/crypto tokens).
    Covers model names (gpt, claude, gemini, deepseek, qwen, llama, mistral, codex, copilot, grok…),
    companies (openai, anthropic, huggingface, cerebras, groq…), research (neurips, icml, arxiv),
    phrased topics (ai model, ai startup, ai news, ai-powered, agi…).
  - `AI_SOURCE_ALLOWLIST`: AI-only feeds (google ai, openai, anthropic, meta ai, lilian weng,
    simon willison, marktechpost, kdnuggets, langchain, infoq ai, synced, venturebeat ai,
    the batch, bair) as a recall backstop for sparse text.
- `feed-story-selection.ts`: accepts `aiTopicGate?: boolean`; filters candidates before image pick.
- `image-post.ts`: `aiTopicGate: true` for `image_post` job type; fetched pool widened 8 → 12 so
  the filtered pool stays viable. Non-AI days now fail the run ("No stories with image") → no post.
- Tests: ai-topic-gate.test.ts (regression cases from the actual bad posts + false-positive guards)
  and image-post.test.ts additions. 12/12 passed; CI Local Gates (unit/typecheck/lint/E2E/browser) green.

## Deploy run (reusable)

1. Local node 26 broke better-sqlite3 (NODE_MODULE_VERSION 147 vs 137). Fix:
   `export NVM_DIR="$HOME/.nvm"; . "$NVM_DIR/nvm.sh"; nvm use 22; npm rebuild better-sqlite3`.
2. `npm run build:docker` passed under node 22.
3. Pushed to main → GH Actions "Fast Coolify Deploy" (run 31994441698, ~10 min).
4. Deploy webhook `curl localhost:8000/api/v1/deploy?uuid=...` returned `Unauthenticated.`
   → used `coolify --context contabo-coolify deploy uuid ch6cjsgcqn6afd5052etgvwn`
   (UUID from container label `coolify.name`; deployment y6iw598yn2kbebeto3isots2 → finished).
5. Verified: `docker ps` image = ghcr.io/maxpetrusenko/social-poster:sha-bd3ea1d9…
   container recreated (new random suffix), Up (healthy), /api/health ok, 4 schedules, drift 0.

## Other findings (open at session end)

- X liked autopost STALLED (not the culprit for off-topic posts): hourly runs "0 posted, 10 skipped",
  latest run failed `source-backed news claim needs external verification`
  (src/lib/x-liked-autopost-writer.ts:462 — blocks factual-news-looking likes without a credible
  external URL). Last successful liked post Aug 14. If Max wants that lane posting again, this gate
  needs revisiting.
- Instagram token invalid: FB OAuth error 190 (session invalidated — password/security change). Re-auth needed.
- YouTube token refreshes every sweep (1 refreshed each time); profile refresh has 2 failures.
