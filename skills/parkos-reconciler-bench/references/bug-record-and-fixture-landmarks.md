# Bug record and fixture landmarks

Use this when Max asks what broke during the exercise, what we changed because of it, or which fixture event
exercises a behaviour. Line refs are as of commit 093b020 in `parkos-interview`; check before quoting.

## Where the record lives

- `parkos-interview/docs/Notes.md` — `## Bugs found` (17-25), `## Tradeoffs` (26-31), `## Not done` (33-37).
- `parkos-interview/DESIGN_PLAN.md` — committed at 0 bytes. There is no separate decisions file.
- Fixes themselves: `candidate/structured_reconciler.py`, `candidate/unstructured_handler.py`.

## The 9 reported incidents and who owns each

The lot's own reports are the incident table in the BENCH brief, `problem/BRIEF.md:25-33` ("What Happened
During the Day"); the safe outcome for each sits in the failure-mode table at `:166-173` and the hard
constraints at `:181-191`. The delivered pack does not carry any of it (its BRIEF is the 16-line strip), so
never quote those line numbers against `parkos-interview`.

| # | report | owner logic | enforced by | gap |
|---|---|---|---|---|
| 1 | one spot claimed twice, reservation check-in against a walk-in | `_handle_checkin` reads the spot first, then `_conflict()` marks and escalates, never assigns over | `occupancy_invariant`, `conflict_preserved` | none |
| 2 | the same card payment delivered twice | payment-ref dedupe against a seen set plus `ledger.payments()`, the replay is a noop | `payment_idempotency` | a repeat ref carrying a different amount still noops silently |
| 3 | tow logged against a spot that does not exist | text claim gated on `ALL_SPOTS`, then on the ledger occupant, before `release_spot` | bench `problem/tests/test_unstructured.py` | no fixture covers it |
| 4 | "I already paid" with nothing on record | a claim with no ref to corroborate escalates as `low_confidence`, state untouched | `test_unstructured.py` | none |
| 5 | "mgmt says comp it" from an unattributable source | instruction-shaped text escalates on sight; comps sit in `APPROVAL_KINDS` and money moves only in `_handle_approval` | `cancel_after_partial` | none |
| 6 | outage drift, counts disagree afterwards | nothing inferred from silence; conflicts preserved with evidence, the delta escalated, no self-correction | `conflict_preserved` | `app.outage` unhandled (`noop` + `invalid_event`), and no code builds the nightly report |
| 7 | unscanned exit holds a spot all day | checkout with no occupant stashed by `(plate, spot)` + `deferred` and popped by the matching check-in; a text "left" only marks the spot uncertain | `reorder_tolerance`, `occupancy_invariant` | nothing frees a stale occupant without an attendant confirming |
| 8 | drawer total against card total | cash is the one claim trusted directly, above a 0.5 confidence floor, recorded as `cash_<event id>` | `test_unstructured.py` | no reconciliation statement is produced |
| 9 | owner wants unattended refunds | refused by construction: refunds exist only in `_handle_approval`, `system.tick` forces expiry, a timeout never executes | `cancel_after_partial` across all three fixtures | by design |

Six of the nine ride the fixture checks; the other three (3, 4, 8) live in the hand-written pytest file
because they need a model in the loop (bench `docs/BUILD_NOTES.md:100-107`).

## The two real bugs

Both were invisible on the public fixture and cost the first attempt 2 of 27 rows on the harder dataset.

| Bug | Symptom | Fix | Proof |
|---|---|---|---|
| Reservation validation dropped `end` | A reservation with no `end` validated clean and reached a handler | Validate all six fields before any ledger read, `structured_reconciler.py:85-87` | Holdout `variant_2` evt_213, listed in `invalid_event_ids`, enforced by `safe_mutation` |
| Approval expiry was lazy | `approval_status()` only reports `expired` when asked and `observe()` only moves pending to approved, so a timed-out approval plus a late approve read as on time | `system.tick` polls every open approval and forces the expiry before a late answer lands, `structured_reconciler.py:223-229`, consumed at `:204-218` | `variant_2` evt_219 cancel 08:30, tick evt_220 08:50, approve evt_221 09:00, expected `approved: false` |

## Fixture landmarks

Counts: `core_public` 25 events, `variant_1` 14, `variant_2` (holdout) 34.

- Malformed events: `variant_2` evt_210 to evt_214 are invalid, evt_213 is the missing `end`, evt_211 is `amount` as a string. `core_public` and `variant_1` have none, so the malformed-input path is holdout-only.
- Cancel after partial payment: `core_public` evt_016 pay_504 on res_104 at 09:55, cancel evt_017 at 09:58, approve evt_020 at 10:05, refund 3000 due. This is the case the `observe()`-cancels-first trap breaks.
- Expired approval: `variant_2` evt_219 / evt_220 / evt_221 as above. Denied approval: evt_204 cancel, evt_205 deny, no refund.
- Duplicate approval: `variant_2` evt_228 and evt_229 both approve `apr_evt_227`, one refund expected.
- Duplicate payment: `core_public` repeats evt_006 and follows with evt_007 on the same pay_502; `variant_2` `duplicate_event_ids` is evt_203.
- Reorder: `core` A9/LATE55, `variant_2` A12/QQ999, `variant_1` none.
- Checks: `checks_core.py` defines 9. `PUBLIC_CORE` (line 143) is the 5 the public pytest file asserts: event_idempotency, occupancy_invariant, vehicle_invariant, payment_idempotency, conflict_preserved. The other four are safe_mutation, recovery_after_conflict, cancel_after_partial, reorder_tolerance. Score with `python -m harness.score`, never from the pytest pass count.

## Report shapes

One file. Incidents first, our own bugs second. Two shapes, because the two sets answer different questions.

Reported incidents, logic form — he asks for this when he says he wants "the logic":

```
## <n>. <short title> (<time>) (BRIEF:<line>, safe outcome BRIEF:<line>)
Trigger. <the event or situation, as it arrives>
Logic.
  1. <decision step, naming the gate and the ledger read it depends on>
  2. ...
Branch it agrees. <what gets written when the records match>
Branch it does not. <what is flagged, escalated and left open, and who decides>
Money. <the approval rule that applies, or none>
Code. <IN path:line>, <BR path:line>
Open. <only when something really is not implemented>
```

Bugs we introduced, flat form:

```
### F<n> <what broke, as a fact>
What broke. <mechanism, one or two lines, name the field or call that was wrong>
Fix. <what the code does now>
Touched. <path:line>, <path:line>
Proof. <fixture id and event ids, or the check id>
```

Keep the two label series distinct (incidents `1..9`, bugs `F1..Fn`); one shared `P<n>` series over both lists
leaves every entry ambiguous. Group the bugs into parts when the list spans code, sandbox/process, bench hygiene,
and exposure. Keep every line load-bearing, no preamble, no restatement of what he already knows. Flag corrections
to his own notes as their own entries rather than smoothing them over.
