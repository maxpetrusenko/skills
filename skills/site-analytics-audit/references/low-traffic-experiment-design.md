# Experiment design when the funnel is thin

Use when asked to A/B test, or to "try a second option" for, a conversion funnel
(chat / intake / quiz / onboarding) on a property that does not have much traffic.
Most of the work is refusing a design that cannot answer the question, then
choosing one that can.

## 1. Size the test before you design it

Two-proportion, 80% power, 95% two-sided:

```python
n_per_arm = ((1.96*math.sqrt(2*pbar*(1-pbar)) + 0.84*math.sqrt(p1*(1-p1)+p2*(1-p2)))**2) / (p2-p1)**2
# pbar = (p1+p2)/2, p1 = current rate, p2 = p1 + absolute lift
```

Feed it the **in-arm denominator** — the population that actually reaches the step
being changed, not site sessions. Then invert it: for a fixed window, what is the
smallest absolutely detectable lift? Publish that number to the user before
anything is built. A funnel doing single-digit conversions per day on the changed
step cannot detect a 20% relative improvement inside a quarter, and saying so early
is the most valuable output of the whole exercise.

Sanity anchors (re-measure, they move; the point is the order of magnitude):

| in-arm volume | effect you can expect to detect in ~3 months |
|---|---|
| ~10/mo | nothing smaller than ~50pp absolute |
| ~40/mo | ~15-20pp absolute |
| ~150/mo | ~8-10pp absolute |

## 2. Pre-register n, not a date

Commit to reading at a fixed **count per arm** (with a time cap as the backstop),
not on a calendar date. Report n and the window alongside every number, and label
the outcome **directional** when the pre-registered n was not reached. A null at
this size is not evidence of no effect, and presenting it as one is the failure mode
to avoid.

If the change is wanted on first principles regardless, say that out loud and prefer
a 100% rollout with a **pre/post** read: same denominator, twice the exposure per
month, honestly labelled as the confound-prone design it is.

## 3. Metrics: pick the layer that survives, and name the roles

| Role | What to use |
|---|---|
| Primary | the farthest step the funnel itself records, read from the app store and split by the arm stamp |
| Secondary | the step the change targets (its capture rate), plus messages/fields per conversation |
| Guardrail | the business outcome (a consent, a purchase, a lead) must not fall; the flow's own contract must still hold |
| Auxiliary only | client analytics events — never the decision metric (see rule 10 in SKILL.md; the client layer can lose the downstream conversion events while still logging opens) |

## 4. Assignment contract

- **Server-side, sticky, hash-based** on a stable visitor id the app already owns.
- Persist the arm on the visitor's own server-side state so a returning visitor
  cannot be re-asked a different funnel at the same step (that looks exactly like a
  bug in the flow's loop guard).
- **Stamp the arm onto the records the outcome is read from** (the handoff/lead
  packet and the response body). Without the stamp, the primary metric is
  unreadable unless the analytics provider co-operates.
- **Pin automated traffic to control**, and allow an explicit override only for the
  synthetic ids the contract gates use, so the gates can exercise the new arm on
  purpose. Otherwise every fixed-script gate fails at random the moment the variant
  goes live, and it reads as a product regression.
- **No client-side assignment script** unless the project's gates permit one: they
  are frequently banned by name after a blind-run incident, and in-page test
  tooling reproduces the classic failures (unversioned asset cache, init-order
  dependency, a write-only key).

## 5. What a funnel change couples

For any variant that edits a step's copy, order, or exit condition, check all of:

1. the step/order table itself;
2. **any text-to-step matcher** that infers the current step from the assistant's
   previous message (ask caps, "already asked" checks and answer-parsing pipelines
   route through it — new copy the matcher cannot recognise silently disables the
   guards);
3. terminal/escalation copy and the cap logic for the step added or removed;
4. the summary/transcript that is handed onward (this is often the literal message
   a human or an external system receives — every field the variant collects has to
   appear in it, and dropped fields' lines have to go);
5. UI affordances keyed by step id (quick replies, chips, buttons);
6. the tests and contract gates, which must assert **both** arms.

A promise in the copy binds the order: if an ask says "we can continue elsewhere
afterward", the next step must be that elsewhere.

## 6. Readout

State: arm counts, primary, guardrails, secondary, the read window, and the fact
that it was not statistically powered. Decide keep / revert / extend with the rule
written down BEFORE launch, and extend only by adding n — never by re-reading the
same data.

## Pitfalls

- **Promising a test you cannot power.** Do the arithmetic first; the honest answer
  is often "a monitored rollout, read at n".
- **Reading drop-off from a store your own gates also write to.** Bound it with a
  collection that carries a usable identity prefix.
- **Letting the arm flip mid-thread.** Persist it.
- **Dropping a contact-capture step without naming the loss.** If contact details
  arrive by another route, in-funnel capture legitimately goes to zero — but
  "consented and never sent" becomes an unmeasured loss. Name it and guardrail the
  consented count.
- **Testing three changes at once and attributing the result to one of them.** Either
  sequence the changes or report the bundled result as a redesign, not as evidence
  about a single mechanism.
