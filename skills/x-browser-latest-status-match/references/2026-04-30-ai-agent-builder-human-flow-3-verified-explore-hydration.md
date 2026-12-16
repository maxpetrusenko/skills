# 2026-04-30 AI-agent-builder human-flow: Explore hydration + 3 verified modal replies

## Outcome

Scheduled AI-agent-builder human-flow run completed 3/3 fully verified targets from one visible X Search -> Latest seed (`ai agents`). Browser posting was done through exact-card reply modals in headed gstack; `bird replies` verified reply URLs; `bird follow` plus `x_fast_follow_verify.mjs` verified following.

Verified replies:
- `@SokeyeA` parent `2049934230134591673` -> `https://x.com/maxsagent/status/2049935348935860402`; typed `docs and skills beat boards here`
- `@micdoty` parent `2049934549115953313` -> `https://x.com/maxsagent/status/2049935785986503073`; typed `local endpoints make the pipeline useful`
- `@pinchenchong` parent `2049934748261494813` -> `https://x.com/maxsagent/status/2049936167856996616`; typed `infinite canvas fits agent work surprisingly well`

All three were followed and verified via `node ~/.hermes/scripts/x_fast_follow_verify.mjs <handle>` by parsing `results[].following === true`.

## What mattered

- Initial `https://x.com/home` had `title:""`, `innerText.length === 0`, and no search inputs even after reload. This was not an auth failure.
- Navigating to `https://x.com/explore`, snapshotting, then waiting for network idle hydrated the authenticated UI: visible `@maxsagent`, side nav, and `[data-testid="SearchBox_Search_Input"]` appeared.
- After hydration, normal browser Search worked: click/fill search input with `ai agents`, press Enter, click Latest via JS link detection.
- Exact-card modal posting stayed stable. Each target was matched from current visible `article` cards by normalized `https://x.com/<handle>/status/<id>` before clicking its `button[data-testid="reply"]`.
- The modal route opened `/compose/post`, which was acceptable because it was reached by clicking the exact matched card reply icon, not as a generic compose fallback.
- Composer review used JS to read `[data-testid=tweetTextarea_0]` before clicking `button[data-testid="tweetButton"]`.
- Cleanup removed stale `data-hermes-*` markers and verified `dialogs:0`, `composers:[]`, `disabledSubmitButtons:0`, `markers:0`.

## Reply/content lessons

- Strongest replies were 6-7 word micro-observations anchored to exact visible nouns: `docs/skills/boards`, `local endpoints/pipeline`, `infinite canvas/agent work`.
- For link cards that changed meaning, pass `--has-media --media-reviewed` with a short concrete summary even when the visible card is just a GitHub/site preview.
- Quality-gate advisory warnings like “a concrete implementation question may learn more” remain advisory when `allowed:true` and the deliberate mode is `observation`.

## Incidents

- `gbrain get x-ai-agent-builder-human-flow` and fallback `gbrain query "X AI-agent builder human flow" --no-expand` both failed with `EACCES: permission denied, mkdir '/Users/maxpetrusenko'`. This was logged as `gbrain_used=false` and treated as non-blocking because the loaded skill carried the workflow.
- Continuity task/session logs initially contained placeholder `...` sections after close; they were manually patched. Future continuity cleanup should read back task logs as well as session logs.
