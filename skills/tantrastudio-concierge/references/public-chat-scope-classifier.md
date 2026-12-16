# Public chat scope classifier (website concierge)

The website chat agent (`src/public-chat-handler.js`) routes each visitor message to
two lanes: the deepseek provider (concierge) OR the deterministic intake / canned
scope boundary. `isScopedProviderQuestion` decides provider vs the rest.

## Symptom of misclassification

A genuine question phrased as a fragment or statement gets the canned scope boundary
("I can help with Tantra Studio sessions, practices, boundaries, pricing...") or the
deterministic intake loop ("What are you feeling drawn to today...?") instead of an
answer. These routed to the provider after the fix:

- "availble in ukraine?" / "available in ukraine?" / "where are you located?"
- "do you operate in poland?" / "do you have a practitioner in berlin?"
- "example price for massage" / "asking for the price"
- "i want a course"
- "I have a question"

## Root cause

`isScopedProviderQuestion` required a `?` or a canonical question opener
(`QUESTION_SHAPE_PATTERN`). A booking word ("available", "i want") hit the
booking-intent exclusion and never reached the provider; "ukraine"/"course" are
not provider-topic words, so the message fell through to deterministic intake or a
canned boundary.

## Rule

Route to the provider when the message is an information ask about the studio, even
without a question mark. Signals: coverage/location ("available in X", "do you
operate", "where are you", "service in X"), pricing, course/training, or a bare
question opener ("I have a question"). Keep blocked: code/math/unrelated
(`NON_TANTRA_TOPIC_PATTERN`, `MATH_EXPRESSION_PATTERN`). Keep in deterministic
intake: short answers to the active intake question ("Ubud", "first time", "yes",
phone/email, "next week") AND clean booking declarations the intake recognizes
("I want tantra massage in Ubud." — service+location). Booking declarations stay
intake UNLESS they name a course/training offering the intake does not model.

Use the `avail\w*` stem so the common "availble" typo still matches. Drive the
decision from `isInfoSeek` (message has `?`, a question opener, or an info-seek cue
word) — not from `looksLikeQuestion` alone.

## Change / verify

The classifier is a pure function but not exported. Test it through
`handlePublicChat` with a mock `chatReply` that increments a counter, then assert
`providerCalls` is 0 (blocked/intake) or 1 (provider). Extend
`tests/public-chat-handler-scope.test.mjs` (blocked / provider / intake lanes) every
time routing changes. Before touching the real file, validate the decision matrix
against the existing test cases; the risk is over-broadening the provider lane so
short intake answers or clean booking declarations get answered by the model instead
of staying in the state machine.
