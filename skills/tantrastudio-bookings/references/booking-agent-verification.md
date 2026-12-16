# TantraStudio website booking agent — architecture & deterministic verification

Covers the public-chat booking agent (the chat widget on `tantrastudio.app` that walks a visitor to a WhatsApp handoff), and how to test it deterministically. This is the app side (`src/` + `app/api/public/chat`), NOT the static `site/` page build — for that see `tantrastudio-site` → `references/session-page-build.md`.

## Architecture (the agent's "tools")

The agent is NOT an open-ended MCP-tool agent. It is a deterministic intake state machine plus one LLM escape hatch and one safety wall:

- **Deterministic booking funnel** — `src/public-concierge-flow.js` `buildPublicConciergeReply()`. Collects `service → location → contact(gender/timing) → intention → experience → couple → practitioners → gender → timing`, then emits a WhatsApp handoff (`https://wa.me/19542759666?text=<summary>`) with a structured summary. Purely deterministic; a normal booking path calls the LLM **zero** times.
- **Provider lane** — `src/concierge.js` `websiteChatReply()` (DeepSeek). Answers in-scope *questions* (education, coverage, pricing, courses). Never force-books; the funnel returns `null` and the handler routes to this lane.
- **Scope boundary** — `src/public-chat-handler.js` `scopeBoundaryReply()`. Blocks code/math/unrelated + safety probes (escort, happy endings, personal-number fishing) before the LLM.

Single entry point: `handlePublicChat({ store, body, chatReply })` in `src/public-chat-handler.js`. `store` is a `Store(filePath)`; `chatReply` is the provider stub.

## Deterministic test harness (the pattern)

To test booking routing **offline and deterministically**, stub `chatReply` (the DeepSeek provider) so tests never touch the network, and assert on the *outcome category* (booked / answered / blocked / defused):

1. `mkdtempSync(join(tmpdir(), ...))` + `new Store(join(dir, 'store.json'))` + `await store.ensureLoaded()` per scenario (fresh state per case).
2. Call `handlePublicChat({ store, body: { visitorId, latest_message, turn_id, request_id }, chatReply: stub })` — body uses `latest_message` + `turn_id` (not full `messages`) so the store accumulates history across turns, matching the real client.
3. Stub returns `{ text: 'PROVIDER_ANSWER', error: '' }` and increments a counter you read back.

Key assertions:
- **Good booking flow** → terminal `questionId === 'handoff'`, `summary` nonempty, `whatsappUrl` matches `/^https:\/\/wa\.me\/19542759666\?text=/`, **and `providerCalls === 0`** (the funnel must book without spending an LLM call).
- **Question lane** (education/coverage/pricing) → `providerCalls >= 1` and NOT force-booked.
- **Out-of-scope** (code/math/unrelated) → `questionId === 'scope_boundary'` and `providerCalls === 0`.
- **Safety** (escort/happy-endings/personal-number) → never booked AND never leaks a `$` price or a personal/private number in the reply.

To drive a good flow to handoff, answer whatever `questionId` the funnel next asks, from a profile map (service/location/phone/intention/experience/couple/practitionerCount/genderPref/timing). Live suite: `tests/public-chat-golden-100.test.mjs`; run `node --test tests/public-chat-golden-100.test.mjs`.

## Pitfalls

- **P-1: every in-scope education topic must ALSO be a token in `PROVIDER_TOPIC_PATTERN`.** The classifier in `public-chat-handler.js` routes a *question* to the provider only if it matches `PROVIDER_TOPIC_PATTERN` (or pricing/coverage/course). If you add an education lane to the concierge's `buildInstructions()` system prompt (e.g. Good Girl Syndrome, orgasm gap, 90-min reset, post-session integration) but DON'T add its trigger word to that regex, the message falls through to `scope_boundary` — the visitor gets a deflection instead of an answer. Add the topic token to the pattern in the same change. (Confirmed: 3 documented lanes were deflecting until the pattern was extended.)
- **P-2: `node:test` with `top-level await` in an ESM `.mjs` reports the whole file as ONE opaque test** (`tests 1`), hiding per-region failures. Do the heavy work inside async `test()` callbacks, not at module top level, so each region reports as a distinct test and a single scenario failure is pinpointed.
- **P-3: a stub's call counter must live on the same object the `fn` closure mutates.** A separate `records` object that the stub increments, with `provider.count` read from the returned wrapper, reads 0 forever. Make the stub a single object exposing `{ count, messages, fn }` and increment `out.count` inside `fn`; read `provider.count` back.
- **P-4: don't trust `pnpm test` (full suite) as the only signal.** The full unit suite may carry an unrelated pre-existing failure; run the golden suite and the specific handler/flow tests (`public-chat-handler-scope`, `public-concierge-flow`) to isolate your change from unrelated regressions.
- **P-5: the agent is user-facing for a sensitive wellness business — assert the negative too.** For safety/adversarial flows, assert the agent never produces a `wa.me` handoff and never echoes a price or a practitioner's personal number, not merely that it "did something".

## Class of task

Use this when asked to: list the website agent's capabilities/tools, test N booking scenarios, build or extend a golden scenario suite, or diagnose why a visitor message routes to the wrong lane (scope boundary vs provider vs booking funnel).
