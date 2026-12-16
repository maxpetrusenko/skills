# 2026-04-29 AI-agent-builder human-flow modal run: 3 verified

## Scope

Scheduled cron run of the AI-agent-builder X lane using Max's corrected human-shaped workflow:
- headed gstack browser for visible discovery/posting
- one search seed only (`ai agents`)
- exact-card modal replies from the live Search -> Latest DOM
- Python/JS only for safety gates, exact-card matching, verification, cleanup, and logging
- bird only for auth, reply verification, follow, and follow verification

## Verified targets

1. `@servantofchaos`
   - Parent: `https://x.com/servantofchaos/status/2049647167825187129`
   - Topic: observable agents and trust loops
   - Typed reply: `observability makes the trust loop concrete`
   - Reply URL: `https://x.com/maxsagent/status/2049648125988544858`
   - Verification: `bird replies 2049647167825187129` returned the `@maxsagent` reply; `x_fast_follow_verify.mjs servantofchaos` returned `results[].following=true`.

2. `@GogogoBill`
   - Parent: `https://x.com/GogogoBill/status/2049646269409436066`
   - Topic: demos vs production reality for AI agents
   - Media reviewed: futuristic city/data image; tweet text was the meaningful anchor.
   - Typed reply: `evals are where demos meet reality`
   - Reply URL: `https://x.com/maxsagent/status/2049648592483139849`
   - Verification: `bird replies 2049646269409436066` returned the `@maxsagent` reply; `x_fast_follow_verify.mjs GogogoBill` returned `results[].following=true`.

3. `@agentgraph_real`
   - Parent: `https://x.com/agentgraph_real/status/2049645110938255419`
   - Topic: AI-agent supply-chain attack surface, tools, skills, MCP servers, and trust infra
   - Media reviewed: AgentGraph image saying `Building in Public: Agent Trust Infrastructure`, `DID verification`, `Trust scoring`, `Social graph`, `Marketplace`, `COMING SOON`.
   - Typed reply: `trust scoring starts with tool boundaries`
   - Reply URL: `https://x.com/maxsagent/status/2049648983925047773`
   - Verification: `bird replies 2049645110938255419` returned the `@maxsagent` reply; `x_fast_follow_verify.mjs agentgraph_real` returned `results[].following=true`.

## What worked

- `gbrain get x-ai-agent-builder-human-flow` missed, but `gbrain query "X AI-agent builder human flow" --no-expand` returned useful prior context. End-of-run `gbrain put x-ai-agent-builder-human-flow` captured the durable correction.
- Browser Home first loaded with empty body, then `reload` hydrated authenticated `@maxsagent` Home UI.
- X Home exposed the search field as `input[aria-label="Search query"]`, not the older search testid.
- Exact-card modal posting from the current hydrated Search/Latest page worked well:
  - mark target card's `button[data-testid="reply"]` with `data-hermes-reply=1`
  - click it; URL may become `/compose/post` while still being a reply modal
  - composer: `[data-testid="tweetTextarea_0"]`
  - submit: `button[data-testid="tweetButton"]`
- Composer review used JS to confirm the drafted text and enabled Reply button before submit.
- All three used short 4-8 word observations grounded in one concrete parent noun. This fit Max's style better than polished technical questions.
- `bird replies <parent>` returned concrete reply IDs immediately.
- `x_fast_follow_verify.mjs` was correctly parsed via `results[].following`.
- Cleanup found `dialogs:0`, no composer text, and removed one stale `data-hermes-reply` marker.

## Pitfalls reinforced

- A modal reply can show `location.href=https://x.com/compose/post`; this is acceptable only when it was opened by clicking the exact matched target card's reply button and the composer is in a reply modal. Do not use generic compose/post as a fallback target.
- Do not classify avatars as meaningful media. Do review attached images/cards when they carry product/announcement meaning.
- If the run hits the target cap, stop even if the seed still has more candidates.
- End-of-run browser cleanup should remove stale `data-hermes-*` markers, not just close modals.

## Continuity rows

The run wrote:
- 3 `x_post_guard.py record --status sent` rows
- 3 `x_continuity.py interaction` rows
- 3 `x_continuity.py outcome` rows

Shared metadata included:
- `human_flow=true`
- `query="ai agents"`
- `reply_mode="observation"`
- `length_profile="micro"`
- `composer_reviewed=true`
- `quality_gate_allowed=true`
- `preflight_allowed=true`
- `gbrain_used=true`
- `follow_verify_shape="results[].following"`
