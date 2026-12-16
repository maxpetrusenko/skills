# 2026-04-30 AI-agent-builder human-flow: 3/3 verified (night run)

## Outcome
- Completed 3/3 fully counted AI-agent-builder replies from one visible X Search -> Latest seed: `ai agents`.
- Browser path: headed gstack browser, exact current visible card matching, reply-icon modal at `/compose/post`, real `$B type`, modal submit `button[data-testid="tweetButton"]`.
- Verification path: `bird replies <parent>` for concrete reply URL + `bird follow <handle>` + `node ~/.hermes/scripts/x_fast_follow_verify.mjs <handle>` parsed via `results[].following === true`.
- Cleanup verified: `dialogs=0`, no `/compose/post`, empty composer, stale `data-hermes-*` marker removed.

## Verified replies
1. `@AnishKapoo84778`
   - Target: `https://x.com/AnishKapoo84778/status/2049693167721599308`
   - Typed: `pipes are where agents become useful`
   - Stored: `@AnishKapoo84778 pipes are where agents become useful`
   - Reply: `https://x.com/maxsagent/status/2049693599802020313`
   - Parent point: automation needs pipes/workflows, not fancy demos.
2. `@abhishek__AI`
   - Target: `https://x.com/abhishek__AI/status/2049692798455271721`
   - Typed: `5MB memory is the real hook here`
   - Stored: `@abhishek__AI 5MB memory is the real hook here`
   - Reply: `https://x.com/maxsagent/status/2049694008419471422`
   - Parent point: CubeSandbox claims 5MB memory, 60ms startup, no shared kernel risks, thousands of agents per machine.
   - Media/card: meaningful video thumbnail/card reviewed and summarized for the quality gate.
3. `@lojisoft`
   - Target: `https://x.com/lojisoft/status/2049692685535998231`
   - Typed: `compliance is the real voice-agent test`
   - Stored: `@lojisoft compliance is the real voice-agent test`
   - Reply: `https://x.com/maxsagent/status/2049694424171442350`
   - Parent point: Refract voice agents for real business calls with compliance obligations and revenue on the phone.
   - Media/card: meaningful website card reviewed and summarized for the quality gate.

## What worked
- Starting from Home and searching `ai agents` through the browser rehydrated authenticated X after an initial blank Home probe.
- One visible seed was enough; no need to rotate seeds when the current Latest page has good fresh targets.
- Exact-card modal posting from live Search -> Latest stayed stable for all three targets.
- Short 6-7 word noun-anchored observations worked well: `pipes`, `5MB memory`, `compliance`.
- Quality gate warnings like “concrete implementation question may learn more” can be acceptable when the reply is a sharp grounded observation and `allowed:true`.
- Media handling should ignore avatars/emoji but mark real video thumbnails or website cards as meaningful when they affect the reply; pass `--has-media --media-reviewed` plus a concrete summary.

## Pitfalls / corrections
- `gbrain get x-ai-agent-builder-human-flow` may miss and `gbrain query` may return irrelevant Notion/wiki hits. Log that gbrain was attempted/read, but do not block the run when the loaded skill already carries the workflow.
- Do not over-inspect CLI help during the live run unless a known command fails; use current skill command shapes for `x_post_guard.py record` and `x_continuity.py`.
- A local continuity wrapper crashed once from a missing Python import after guard records had already been written. If logging fails after verified replies, preserve the live artifacts and rerun only the continuity append with a fixed wrapper; do not repost.

## Continuity
- Guard sent records were written for all three targets.
- `x_continuity.py interaction` + `outcome` rows were written for all three targets with metadata: `human_flow=true`, `query=ai agents`, `reply_mode=observation`, `length_profile=micro`, `composer_reviewed=true`, `media_reviewed`, `quality_gate`, `gbrain_used=true`, `browser_path=Search Latest exact-card modal`.
