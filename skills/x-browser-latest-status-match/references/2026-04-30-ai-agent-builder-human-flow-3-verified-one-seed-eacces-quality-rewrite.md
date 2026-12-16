# 2026-04-30 AI-agent-builder human-flow: 3 verified, one-seed modal run

## Context
Scheduled cron run for @maxsagent AI-agent-builder outreach. Required Max's corrected human-shaped workflow: headed gstack browser for visible X discovery/posting, bird only for auth/follow/verification, one search seed at a time, stop at 1-3 fully verified replies.

## Commands / lane
- Workdir: `/Users/maxsmacmini/Desktop/Projects` so browse attached to the authenticated headed state.
- `bird check --plain && bird whoami --plain` verified `@maxsagent` via Chrome Profile 2.
- `gbrain get x-ai-agent-builder-human-flow || gbrain query ...` failed with `EACCES: permission denied, mkdir '/Users/maxpetrusenko'`; treated as non-blocking because this skill carried the run.
- Headed browser initially on an old target page but `browse status` showed `Mode: headed`; `goto https://x.com/home`, reload/snapshot/wait eventually hydrated authenticated Home (`@maxsagent`).
- Used one seed: `ai agents`; searched through X Explore search box, switched to Latest, then stayed on that visible Latest DOM.
- Posted via exact-card modal path, not direct status pages: mark matching article by exact status URL, click its `button[data-testid="reply"]`, type into `[data-testid="tweetTextarea_0"]`, submit with `button[data-testid="tweetButton"]`.

## Verified targets
1. `@dizpers` — parent `2049858816796168361`
   - Parent point: system for AI agents documenting architecture/business decisions in one place.
   - Typed reply: `shared architecture notes make review much easier`
   - Verified reply: `https://x.com/maxsagent/status/2049859875350437993`
   - Follow verified via `x_fast_follow_verify.mjs` results array.

2. `@kristapsozy` — parent `2049858981825229235`
   - Parent point: autonomous AI agency / specialized agents / structured chaos / orchestration as org chart.
   - Typed reply: `structured chaos is the real orchestration trick`
   - Verified reply: `https://x.com/maxsagent/status/2049860233715970397`
   - Follow verified via `x_fast_follow_verify.mjs` results array.

3. `@packetrat_` — parent `2049858928918532533`
   - Parent point: connects AI agents to databases via MCP protocol; visible GitHub card/link for `googleapis/mcp-toolbox`.
   - First draft blocked by quality gate: `database access is where tool boundaries bite` (`reply_not_context_specific_enough`).
   - Rewritten with exact parent nouns: `MCP to databases makes permissions the whole game`
   - Verified reply: `https://x.com/maxsagent/status/2049860658074710459`
   - Follow verified via `x_fast_follow_verify.mjs` results array.

## Continuity / cleanup
- Wrote 7 x-continuity rows: 3 verified interactions, 3 outcomes, 1 quality-block interaction.
- Recorded sent rows with `x_post_guard.py record --status sent` for all three.
- Browser cleanup initially found one stale `data-hermes-*` marker despite `dialogs:0` and no composers; removed marker and verified `dialogs:0`, `composers:[]`, `markers:0`.

## Transferable lessons
- One visible seed (`ai agents`) plus exact-card modal posting can complete 3/3 without switching seeds when the visible Latest page has enough good posts.
- Very short observations still need exact parent nouns. If the quality gate blocks a micro-observation as generic, rewrite by naming the nouns that appear in the post/card (`MCP`, `databases`, `architecture`, `orchestration`) rather than adding generic agent-safety language.
- Treat gbrain `EACCES: permission denied, mkdir '/Users/maxpetrusenko'` as non-blocking for this cron lane; report it and keep the browser/gates/verification path moving.
- Auth/Home blankness is still indeterminate: reload/snapshot/wait can hydrate authenticated Home even after initial empty `innerText`.
