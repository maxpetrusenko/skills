# 2026-04-30 AI-agent-builder human-flow: 3 verified via exact-card modal

Scheduled cron run for @maxsagent AI-agent-builder lane. Goal was 1-3 fresh verified replies using Max's corrected visible browser flow, not a batch scraper.

## Setup / auth

- Working directory mattered: ran browser commands from `/Users/maxsmacmini/Desktop/Projects` so `browse` attached to the authenticated headed state.
- `gbrain get x-ai-agent-builder-human-flow` returned `page_not_found`; fallback `gbrain query "X AI-agent builder human flow" --no-expand` returned irrelevant Notion/wiki hits. Treated this as gbrain read attempted, not a blocker.
- `bird check --plain` and `bird whoami --plain` verified Chrome Profile 2 auth for `@maxsagent`.
- `browse status` showed `Mode: headed`.
- First `goto https://x.com/home` + JS auth probe returned `document.body.innerText.length === 0`, title empty. This was indeterminate, not auth failure. A snapshot/reload/networkidle retry hydrated authenticated Home with `Max's Agent @maxsagent` and search UI.

## Human-shaped browser flow used

- One seed only: `ai agents`.
- Started from X Home, used the visible Home search input (`input[aria-label="Search query"]`), pressed Enter, then clicked Latest via JS on the visible Latest tab/link.
- Inspected visible Latest posts one screen at a time, scrolling only after handling/choosing from the current view.
- Used exact-card modal posting from hydrated Search/Latest DOM:
  - broad `document.querySelectorAll('article')`
  - normalized `a[href*="/status/"]` to exact `https://x.com/<handle>/status/<id>`
  - marked the matched card's `button[data-testid="reply"]` with `data-hermes-reply="1"`
  - clicked the marked reply icon, opening `https://x.com/compose/post`
  - typed with real `$B type`, not DOM insertion
  - composer selector: `[data-testid="tweetTextarea_0"]`
  - submit selector: `button[data-testid="tweetButton"]`
- Before submit, JS checked the composer text and enabled Reply button; this served as visual/composer review evidence.
- Post-submit `wait --networkidle` timeouts were ignored; `bird replies` was the decisive verification.

## Verified targets

1. `@xeroaievo`
   - Parent: `https://x.com/xeroaievo/status/2049662696241635655`
   - Visible/snowflake age: ~2m
   - Parent point: Echo Reviews tight input validation for unchecked AI-agent context.
   - Typed reply: `tight input validation is the useful constraint here`
   - Reply URL: `https://x.com/maxsagent/status/2049663333960171944`
   - Follow: `x_fast_follow_verify.mjs` returned `results[0].following: true`.

2. `@Adityarou6688`
   - Parent: `https://x.com/Adityarou6688/status/2049661513326088482`
   - Visible/snowflake age: ~8m
   - Parent point: ICLR 2026/tool-call hallucinations get worse when models reason harder.
   - First draft `tool-call hallucinations are the eval gap` was blocked by `x_reply_quality_gate.py` as `reply_not_context_specific_enough`.
   - Rewritten typed reply: `reasoning harder makes tool-call evals matter`
   - Reply URL: `https://x.com/maxsagent/status/2049663750748139992`
   - Follow: `x_fast_follow_verify.mjs` returned `results[0].following: true`.

3. `@tom_doerr`
   - Parent: `https://x.com/tom_doerr/status/2049658988992585936`
   - Visible/snowflake age: ~20m
   - Parent point: GitHub repo/card for GSAP skills teaching AI coding agents animation patterns.
   - Media/card: meaningful GitHub link/card; passed `--has-media --media-reviewed` with summary.
   - Typed reply: `GSAP patterns make good agent skills`
   - Reply URL: `https://x.com/maxsagent/status/2049664098313330991`
   - Follow: `x_fast_follow_verify.mjs` returned `results[0].following: true`.

## Logging / guard results

- `x_post_guard.py attempt` ran immediately before each browser input and allowed all three posted replies.
- `x_post_guard.py record --status sent` wrote three sent records after bird reply + follow verification.
- `x_continuity.py` wrote 7 rows:
  - 1 quality-block interaction row for the rejected draft.
  - 3 verified interaction rows.
  - 3 outcome rows (`--engagement-outcome replied --followed yes`).
- Metadata included `human_flow=true`, `query=ai agents`, `reply_mode=observation`, `length_profile`, `composer_reviewed=true`, gate/preflight allowed state, media review state, `gbrain_used=true`, and `follow_verifier_shape=results[].following`.

## Cleanup

End-state browser cleanup removed stale `data-hermes-reply` / `data-hermes-submit` markers and verified:

```json
{"href":"https://x.com/search?q=ai%20agents&src=typed_query&f=live","dialogs":0,"composerTexts":[],"markers":0,"disabledSubmit":[]}
```

## Durable lessons

- Blank Home `innerText` immediately after `goto` can be a hydration artifact even in a valid headed/authenticated session. Snapshot/reload/reprobe before reporting auth missing.
- For the AI-agent builder lane, one-seed visible flow plus exact-card modal posting can complete 3/3 quickly while still matching the human-shaped correction.
- Short 4-8 word observations work when grounded in exact parent nouns (`input validation`, `reasoning harder`, `GSAP patterns`). Generic-sounding technical labels can still be blocked; rewrite using the gate guidance before typing.
- A `gbrain get` miss or irrelevant `gbrain query` should be recorded, but should not block the browser lane when the loaded skill already carries the corrected workflow.
