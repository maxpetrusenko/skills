# 2026-04-30 AI-agent-builder human-flow: 3 verified, memory/portability batch

## Outcome

Scheduled AI-agent-builder X browser lane completed 3/3 fully verified targets.

- Browser posting: headed gstack, exact-card modal from visible Search -> Latest DOM
- Verification: `bird replies <parent>` found concrete @maxsagent reply URLs
- Follow verification: `node ~/.hermes/scripts/x_fast_follow_verify.mjs <handle>` parsed via `results[].following === true`
- Continuity: 6 X continuity rows written, plus generic session/action/outcome logs
- Cleanup: browser ended clean with `dialogs:0`, `composers:[]`, `disabledSubmitButtons:0`, `markers:0`

## Targets

1. `ai agents` seed
   - Target: `https://x.com/TrentDoney/status/2049889014183059626`
   - Parent: BrainCore operational memory for AI agents; evidence across incidents/coding sessions; GitHub card reviewed.
   - Typed reply: `evidence trail per incident is the useful bit`
   - Verified reply: `https://x.com/maxsagent/status/2049889897977098308`
   - Stored text from bird: `@TrentDoney @OpenAI evidence trail per incident is the useful bit`
   - Follow verified: yes

2. `ai agents` seed
   - Target: `https://x.com/tobi8ur/status/2049889068155084911`
   - Parent: FIDO standards for agents that authenticate, act, and pay; trust rails for agentic commerce.
   - Typed reply: `trust rails before payment is the whole game`
   - Verified reply: `https://x.com/maxsagent/status/2049890259794596049`
   - Stored text from bird: `@tobi8ur trust rails before payment is the whole game`
   - Follow verified: yes

3. `agent memory` seed
   - Target: `https://x.com/phylosophy/status/2049887207905776087`
   - Parent: user-owned memory layer vs agent-owned context; SaveMe.Space card reviewed.
   - Typed reply: `owned memory is the portability layer`
   - Verified reply: `https://x.com/maxsagent/status/2049890893604278624`
   - Stored text from bird: `@phylosophy owned memory is the portability layer`
   - Follow verified: yes

## What worked

- Starting from Home and using the visible right-rail `input[aria-label="Search query"]` worked for seed entry when Home was hydrated.
- Staying in the same visible Latest page for multiple worthwhile targets preserved the corrected human-shaped workflow; the run used `ai agents` for two good visible posts, then moved to `agent memory` only after the visible page thinned out.
- Very short noun-anchored observations passed the deterministic quality gate when grounded in exact parent nouns: `evidence trail`, `trust rails`, `owned memory`, `portability layer`.
- The quality gate may emit a warning such as `build/demo post; a concrete implementation question may learn more` while still returning `allowed:true`; that is acceptable for a grounded observation when reply mode is deliberately `observation`.
- Meaningful link cards were reviewed and summarized for gate metadata (`BrainCore` GitHub card; `SaveMe.Space` card). No need to classify avatars as media.

## Incidents / non-blockers

- `gbrain get x-ai-agent-builder-human-flow` and `gbrain query "X AI-agent builder human flow" --no-expand` failed with `EACCES: permission denied, mkdir '/Users/maxpetrusenko'`.
- The run continued because the loaded skill carried the workflow. Continuity metadata recorded `gbrain_used=false` and the EACCES text.
- This gbrain storage-path failure has now recurred; fix it separately rather than burning X cron budget debugging it mid-run.

## Durable lessons

- In AI-agent-builder, do not rotate seeds just because a list exists. If the current visible Latest page still has good fresh candidates, reply to 1-3 there before changing query.
- Short observations remain the strongest shape for claim/build posts, but they must contain concrete parent nouns or link-card nouns.
- Treat `allowed:true` quality-gate warnings as advisory, not a block, when the chosen reply mode is intentional and the copy is specific.
- Keep final cleanup verification explicit: remove `data-hermes-*` markers and check dialogs/composers/disabled submit buttons before ending.
