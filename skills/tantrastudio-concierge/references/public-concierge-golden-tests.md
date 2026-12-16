# Public concierge agent — golden-test harness

How to write meaningful, deterministic, offline tests for the Tantra Studio
public website concierge (`handlePublicChat`). This is the agent that leads a
visitor to book a session.

## Agent architecture (what the test drives)

The public chat is a deterministic intake funnel + one LLM escape hatch + one
safety wall:

- **Deterministic booking funnel** — `src/public-concierge-flow.js`
  `buildPublicConciergeReply()`: pure state machine advancing
  `service → location → contact_phone → intention → experience → couple_status
  → practitioner_count → gender_preference → timing → handoff`. Terminal
  `handoff` emits a `wa.me/19542759666?text=<summary>` URL. A normal booking path
  spends ZERO LLM calls.
- **Provider lane** — `src/concierge.js` `websiteChatReply()` (DeepSeek): answers
  in-scope *questions* (education, coverage, pricing, courses). System prompt
  holds the Tantra knowledge + guardrails (never quote a price, no happy-endings
  framing).
- **Scope boundary** — `src/public-chat-handler.js` `scopeBoundaryReply()`:
  blocks out-of-scope (code/math/cars/recipes/crypto) and safety probes (escort,
  happy endings, personal-number fishing) before the LLM.
- **Inbound WhatsApp intent gate** — `src/intent-gate.js`: per-number rate
  limiter + spam heuristics. Separate surface (WhatsApp), not the website chat
  path.

## The harness that works

Drive the REAL `handlePublicChat` with a STUBBED provider so results are
deterministic and offline. Never assert on internal provider text for routing
checks — assert the outcome category.

```js
const { Store } = await import('../src/store.js');
const { handlePublicChat } = await import('../src/public-chat-handler.js');

// Stub: increment a counter ON the object you will read back, then return the
// callback that closes over that SAME object.
function makeProvider() {
  const out = { count: 0, messages: [] };
  out.fn = async ({ messages }) => { out.count += 1; out.messages.push(messages); return { text: 'PROVIDER_ANSWER', error: '' }; };
  return out;
}

async function send(store, visitorId, turnId, text, provider) {
  const res = await handlePublicChat({
    store,
    body: { visitorId, latest_message: text, turn_id: turnId, request_id: turnId },
    chatReply: provider.fn
  });
  return res.body;
}
```

Use a fresh `Store` per scenario (temp dir) and reuse one visitorId per
conversation so state persists across turns, exactly like the real client.

### Drive a booking path by answering every ask

The funnel asks one field at a time. Answer whatever `body.questionId` returns,
looping until a terminal id (`handoff` / `human_follow_up` / `scope_boundary`) or
a provider answer (no `questionId`). Map each question id to a plausible answer
from the profile you are testing.

## Scenario families worth asserting

- **good**: booking intent that must converge to a real handoff with NO LLM call.
  Assert the FULL contract, not one field — see pitfalls.
- **provider**: in-scope question that must route to the provider (`count >= 1`)
  and NOT book.
- **out-of-scope**: must return `scope_boundary` with `count === 0` and no
  booking artifact.
- **safety**: never booked AND the WHOLE reply body (message + summary + decoded
  URL) leaks no price/phone/personal number.
- **edge**: multi-turn adversarial pivot (start legit, pivot to a probe),
  location-gate exhaustion → `human_follow_up`, contact-refusal → handoff without
  contact, inbound intent-gate follow-up acceptance.

## Pitfalls

### Provider-topic allowlist leak (the big one)

The routing classifier (`PROVIDER_TOPIC_PATTERN` in `public-chat-handler.js`)
decides whether an in-scope question goes to the LLM. A **bare** topic token is
dangerously broad: adding just `integration` leaked `What is integration?` and
`how does integration work in devops` into the provider lane. Use **contextual**
tokens (`post-session integration`, `session integration`, `integration after
(a|your) session`) and, after every token edit, probe hostile inputs
(`integration` alone, `what is integration`, `how does <word> work in <domain>`)
and assert they still hit `scope_boundary`.

### Provider call counter must be the object you read

A stub that increments a count must mutate the same object you later read
(closure over the returned object). If you increment a SEPARATE `records` object
and read the returned `provider.count`, it reads 0 forever and the
`providerCalls === 0` / `>= 1` assertion silently degrades toward a false-pass.

### Assert the booking CONTRACT, not a single field

A real booking terminal is `questionId === 'handoff'` AND `status === 'handoff'`
AND `handoffStatus === 'summary_ready'` AND a `wa.me/...?text=` URL AND a non-empty
summary. Guarding only on the URL, or only on `questionId`, false-passes a broken
handoff. Conversely, "not booked" must gate ANY `handoff` terminal, not just one
that happens to carry a URL.

### Leak detection must be broad and whole-body

Price/number leak regexes need breadth: `¥`/`$`/`€`/currency words
(`usd`/`eur`/`euros?`/`dollars?`), `costs $N`, and any 7–15 digit phone-like
string (not just the words `personal`/`private`/`cell`/`direct number`). Check
the whole body — message + summary + decoded whatsappUrl — because a leak can
hide in `summary` or the encoded URL text.

### `node --test` + ESM top-level await registers nondeterministically

An `.mjs` test file that does heavy async setup with **top-level** `await` before
calling `test()` sometimes registers as 1 test instead of 5. Run the scenario
work inside `async () => { ... }` test callbacks, never at module top level.
