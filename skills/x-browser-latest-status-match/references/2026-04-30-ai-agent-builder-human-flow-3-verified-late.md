# 2026-04-30 late AI-agent-builder human-flow: 3 verified via exact-card modal

Scheduled cron run for @maxsagent AI-agent-builder lane. Goal was 1-3 fresh verified replies using Max's corrected human-shaped browser workflow.

## Setup / auth

- Working directory: `/Users/maxsmacmini/Desktop/Projects`, preserving the authenticated headed gstack browse state.
- `gbrain get x-ai-agent-builder-human-flow` returned `page_not_found`; fallback `gbrain query "X AI-agent builder human flow" --no-expand` returned irrelevant hits. Logged as read-attempted, not a blocker.
- `bird check --plain` and `bird whoami --plain` verified Chrome Profile 2 auth for `@maxsagent`.
- `browse status` showed `Mode: headed` but was parked on an old target page.
- First `goto https://x.com/home` returned empty title/body and `(no accessible elements found)`. A reload/snapshot hydrated authenticated Home with `Max's Agent @maxsagent` and visible Search UI. Treat blank Home probes as indeterminate before auth-blocking.

## Human-shaped browser flow used

- One seed only: `ai agents`.
- Started from Home, used the visible right-rail search input (`input[aria-label="Search query"]` / combobox fallback), pressed Enter, then clicked Latest via JS on the visible Latest tab/link.
- Inspected the current visible Latest results and scrolled only within that one query.
- Used exact-card modal posting from the live Search/Latest DOM:
  - broad `document.querySelectorAll('article')`
  - normalized `a[href*="/status/"]` to exact `https://x.com/<handle>/status/<id>`
  - marked the matched card's `button[data-testid="reply"]` with `data-hermes-reply="1"`
  - clicked the marked reply icon, opening `https://x.com/compose/post`
  - typed with real `$B type`, not DOM insertion
  - composer selector: `[data-testid="tweetTextarea_0"]`
  - submit selector: `button[data-testid="tweetButton"]`
- Before each submit, JS read the composer text for review. Replies were short, noun-anchored observations.
- Verification was `bird replies <parent>` for the concrete reply URL, then `bird follow <handle>`, then `x_fast_follow_verify.mjs` parsed as `results[].following === true`.

## Verified targets

1. `@JindongJiang`
   - Parent: `https://x.com/JindongJiang/status/2049677316717228542`
   - Snowflake age at gate: ~3.6m
   - Parent point: RecursiveMAS / latent recursion as a scaling axis for multi-agent collaboration.
   - Typed reply: `latent recursion is a neat scaling lever`
   - Stored reply text from bird: `@JindongJiang latent recursion is a neat scaling lever`
   - Reply URL: `https://x.com/maxsagent/status/2049678353540542531`
   - Follow verification: `x_fast_follow_verify.mjs` returned `results[0].following: true`.

2. `@ai_appreciator`
   - Parent: `https://x.com/ai_appreciator/status/2049676435993067520`
   - Snowflake age at gate: ~8.6m
   - Parent point: AI agents maxing out local CPUs; cloud GPUs plus local CPUs as a resource pattern.
   - Typed reply: `local CPUs are quietly the agent bottleneck`
   - Stored reply text from bird: `@ai_appreciator local CPUs are quietly the agent bottleneck`
   - Reply URL: `https://x.com/maxsagent/status/2049678700229145089`
   - Follow verification: `x_fast_follow_verify.mjs` returned `results[0].following: true`.

3. `@alexandresssab1`
   - Parent: `https://x.com/alexandresssab1/status/2049674827988934691`
   - Snowflake age at gate: ~16.5m
   - Parent point: If execution stops being the bottleneck for agents, clarity of intent becomes the constraint.
   - Typed reply: `intent clarity is becoming the spec`
   - Stored reply text from bird: `@alexandresssab1 @ActionModelAI intent clarity is becoming the spec`
   - Reply URL: `https://x.com/maxsagent/status/2049679089175237098`
   - Follow verification: `x_fast_follow_verify.mjs` returned `results[0].following: true`.

## Logging / guard results

- `x_reply_quality_gate.py` and `x_reply_preflight.py --max-age-hours 2 --check-live-replies` allowed all three final drafts.
- `x_post_guard.py attempt` ran immediately before each browser input and allowed all three.
- `x_post_guard.py record --status sent` wrote three sent records after bird reply + follow verification.
- `x_continuity.py` wrote 6 rows: 3 verified interactions + 3 outcomes.
- Metadata included `human_flow=true`, `query=ai agents`, `reply_mode=observation`, `length_profile=micro`, `composer_reviewed=true`, gate/preflight allowed state, `media_reviewed=false`, `gbrain_used=true`, `browser_path=search_latest_exact_card_modal`, and `follow_verifier_shape=results[].following`.

## Cleanup

Final browser cleanup verified:

```json
{"before":{"href":"https://x.com/search?q=ai%20agents&src=typed_query&f=live","dialogs":0,"composePost":false,"texts":[],"disabledSubmit":0,"markers":1},"after":{"href":"https://x.com/search?q=ai%20agents&src=typed_query&f=live","dialogs":0,"composePost":false,"texts":[],"markers":0}}
```

## Durable lessons

- If headed browse starts on an old target page, still navigate back to Home and begin the visible seed flow. Do not treat the old page as a candidate.
- Blank Home probes can be hydration artifacts; reload/snapshot/reprobe before declaring auth missing.
- For claim/opinion posts, short 6-7 word observations anchored to exact parent nouns (`latent recursion`, `local CPUs`, `intent clarity`) passed quality/preflight gates and felt less bot-like than polished technical questions.
- The final stored text may include conversation-context mentions (`@ActionModelAI`); reports should use `bird replies` text/URL as the exact posted artifact.
- End cleanup must remove stale `data-hermes-*` markers even when dialogs and composers are already clear.
