# Golden-suite coverage gaps (how to design field-level golden tests)

`tests/public-chat-golden-100.test.mjs` drives the website concierge funnel. It converges to a terminal state on every good scenario, so it proves the HAPPY path works — but it does not prove the funnel handles each FIELD's extraction correctly.

## The gap

`driveFunnel` answers each question via `answerFor(profile, qid)` and the good-matrix opening is `"I want {service} in {location}."` (the opening string). Consequences:

- `location` is loaded by the OFFICIAL opening string, never by the funnel's own `location` question and never through `extractCity` on realistic phrasing. So the suite never exercises "part of city" / non-whitelisted-place answers.
- `answerFor` returns the profile's clean field value verbatim (e.g. `return profile.location`). It bypasses the parser the real funnel uses, so a parser bug (over-collection, raw-fragment escape, wrong coercion) passes silently.
- The WhatsApp intake (`whatsapp-intake-flow.js`) is NOT covered by this golden suite at all — its literal-escape path is only exercised by `whatsapp-intake-flow.test.mjs`.

## Rule

- Field-level golden coverage must feed the field's ARRIVAL through the real parser. For a matrix that builds the profile via the opening string, add a parallel ADJECTIVE/EDGE set that (a) injects the candidate field through the field's own QUESTION with adversarial phrasings ("part of city", non-whitelisted place, decline, garbled) and asserts on the stored profile value, not on the terminal message.
- Assert the stored profile field, not just `kind`/`questionId`. A funnel can reach `complete` with a junk field; convergence is not correctness.
- Keep golden tests deterministic: stub the provider (LLM) so routing assertions don't hit paid/nondeterministic calls.
- A single golden suite should cover ONE surface (website concierge vs WhatsApp intake are different entry points with different extractors/escapes).
