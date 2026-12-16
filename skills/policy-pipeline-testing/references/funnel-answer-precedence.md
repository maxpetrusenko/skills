# Answer-first funnels: implementation, measurement, and post-deploy proof

Depth for the "Answer-first precedence" section of SKILL.md. Read this when a
scripted intake/routing branch shares a funnel with a model lane, or when you have
to prove a change to that funnel actually shipped.

## 1. Detecting each precedence case

Keep one predicate per case, exported from the same module as the funnel so the
branch and its tests cannot drift:

| Case | Predicate shape | Do |
|---|---|---|
| Request for a person | phrase list + terse standalone forms (`help`, `agent`, `is there a real person`) | terminal handoff on that turn; bypass the model |
| Statement of feeling | distress/hesitation cue list, minus bare slot answers | answer, ask nothing further, attach the way forward; cap at 3 then hand over |
| Real question | `?` or question-shape opener or an info-seeking cue | answer, then append the pending scripted question |
| Action request with no information content | booking/scheduling verb with no info word in it | scripted branch, no model call |
| Bare slot answer | exact short answers: yes/no/first time/next week/alone/no preference, or a typed email/phone | scripted branch, no model call, never treated as distress |

Two failure modes live in the *predicates*, not the branches: a cue list that
matches an ordinary answer ("first time" is also a distress-adjacent phrase), and
an info-seeking cue list that matches a value (the substring `example` makes an
email address look like a question). Both are fixed with an explicit exemption
list that runs BEFORE the cue test, not by shortening the cue list.

## 2. The text → question-id matcher is load-bearing

These funnels usually recover their state by matching the assistant's own copy
back to a question id (ask caps, non-answer guards, and "what did I just ask" all
depend on it). When question copy changes, the matcher must change in the same
commit: a stale matcher makes the ask cap decorative (the same question asked
forever) and makes the literal-answer guard attribute an answer to the wrong
field. Add the new copy's distinctive phrase to the matcher and keep the retired
phrases so old threads still resolve.

## 3. Field-value guard chain

Validate in this order and stop at the first hit:

1. question-shaped (contains `?` or starts with a question word),
2. non-answer (bare yes/no/greeting) and refusal patterns,
3. statement-of-feeling without a desire marker,
4. for free-text motivation/intent fields only: require an aspiration token
   (feel, relax, release, reconnect, heal, explore, learn, ground, boundaries,
   safe, calm, ...). Without step 4, "I want to book X in Y" is stored as the
   user's motivation — it then rides into the handoff summary as though they had
   said it about themselves, and the funnel skips the question it should ask.

Apply the chain in BOTH paths: the extractor and the at-most-once literal-escape
fallback. Guarding only the extractor leaves the escape as an open door.

## 4. Cohort measurement without an A/B allocator

- **Do the sample-size arithmetic before designing the experiment.** Two-sided
  95%, 80% power, two-proportion: a 40% baseline needs ~600 responses per arm to
  detect a +20% relative lift, ~100 per arm for +50%. At a few dozen qualifying
  visitors a month that is quarters-to-years per arm; say so instead of shipping a
test that will never conclude.
- **Stamp a version marker on the record, not a randomizer.** One constant in the
  funnel module, written into the response, the per-record state, and the handoff/
  output packet. Cohorts are then `marker = ''` (pre-deploy) vs the new value.
- **Choose an outcome downstream of the change.** Shortening a funnel mechanically
  raises "reached the next screen"; measure the committed outcome (consent sent,
  lead created, order placed), and leave screen-reach as a diagnostic.
- **Filter your own synthetic traffic, and prefer the collection that can be
  filtered.** Live/CI gates create records under recognisable ids (`ci-…`,
  `cadence-…`, `hermes-…`); a collection whose rows do not carry the actor id
  cannot be cleaned at all, so quote rates from the collection that does (e.g. the
  handoff/lead records with `visitor_id`) and use the rest only for shape.
- **Snapshot the pre-period before deploying**, from that same clean collection:
  count, active days, and the by-day list, saved to a file. A baseline computed
  after the deploy is worthless.

## 5. Post-deploy proof (two steps, neither is CI)

1. **Read the marker from the live endpoint.** Poll one POST at the live chat/API
   route until the response carries the current version marker or the behaviour
   you changed. Do NOT read the CI run list: concurrent work pushes to the same
   branch, the list scrolls, and a green conclusion can belong to someone else's
   commit.
2. **Probe with real user phrasings, then run the project's own gates.** A
   scripted gate walks by question id and a fixed answer map, so it cannot see an
   extractor swallowing a phrase — a build can pass every gate and still route a
   booking phrase past the question that should have been asked. Use
   `scripts/live-funnel-probe.py` (labels each reply answered-vs-canned and prints
   the ids and version marker), then the repo's live golden-path and cadence
   gates, and check the trail order they report matches the intended funnel.

Any test the funnel's author writes from the same mental model as the funnel will
share its blind spot. The independent check is a real HTTP conversation with
phrasing the author did not script.
