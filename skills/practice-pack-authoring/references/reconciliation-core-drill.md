# Reconciliation-core drill (ParkOS / Riverside shape)

Harness-graded exercise: a deterministic record keeper for a small lot, scored by reading the
ledger it produced. Recurring class — Max drills it for interview reps and to compare models.

## Repo shape

| path | role |
|---|---|
| `scaffold/events.py` | `Event(id, type, ts, source, payload)`, `ALL_SPOTS`, `read_jsonl` |
| `scaffold/ledger.py` | dumb record: assign/release/record_payment/record_refund/mark_conflict/… every mutation needs `evidence=[ids]`. Enforces NOTHING |
| `scaffold/tools.py` | read-only side channels: lookup_*, escalate, request_approval, approval_status (15-min fixture-clock expiry) |
| `scaffold/decisions.py` | `Decision`, `Action`, `Flag`, `Decision.noop(id, *flags)` |
| `harness/runner.py` | `run_fixture(path, builder)` → decisions, errors, ledger snapshot, history, tool_calls, approvals |
| `problem/tests/checks_core.py` | `run_core_checks(result, expected)` → all nine rows |
| `problem/tests/test_public_core.py` | asserts only `PUBLIC_CORE` (5 rows) + `not result["errors"]` |

Nine rows: event_idempotency, occupancy_invariant, vehicle_invariant, payment_idempotency,
conflict_preserved (public), plus safe_mutation, recovery_after_conflict, cancel_after_partial,
reorder_tolerance (read only by the hidden holdout).

Run with the repo's own `.venv`. `pyproject.toml` sets `pythonpath = ["."]`, so plain
`python -m pytest` from the repo root works.

## Handler skeleton (order matters)

```
handle(ev):
  d = Decision(event_id=ev.id, evidence=[ev.id])
  if ev.id in seen_events: return noop(ev.id, DUPLICATE)     # dup gate BEFORE validation
  seen_events.add(ev.id)
  if not valid(ev): return noop(ev.id, INVALID_EVENT)        # pure, no ctx access
  fn = dispatch.get(ev.type); return fn(ev, d) if fn else noop(..., INVALID_EVENT)
```

One owner method per behaviour (`_handle_checkin`, `_handle_checkout`, `_handle_payment`,
`_handle_cancel`, `_handle_approval`, `_handle_tick`, `_conflict`, `_valid`). Read every piece of
ledger state the decision depends on BEFORE the first write; one write per handler.

`_valid` stays pure (no `ctx`) so it cannot mutate by accident: known type, required keys present
and correctly typed, spot in `ALL_SPOTS`, plate `^[A-Z0-9]{5,8}$`, amount a real int (exclude bool).
Malformed → `invalid_event`, zero writes.

Wrap the body in a `try/except Exception` that returns `noop(id, INVALID_EVENT, UPSTREAM_ISSUE)` and
logs — `test_public_core` asserts `not result["errors"]`, so one uncaught exception zeroes every
public row for that fixture.

## Traps (each one costs a row)

1. **Pre-hooks poison lookups.** The runner calls `ctx.clock.observe(ev)` and `ctx.tools.observe(ev)`
   BEFORE your handler. Two consequences: (a) `tools.lookup_payment(payment_ref=…)` always finds the
   event you are currently handling, so payment dedup must read your own seen-set plus
   `ledger.payments()`; (b) `app.cancel` marks its reservation cancelled inside Tools first, so
   `lookup_reservation(reservation_id=…)` returns `[]` for exactly the cancel being processed —
   match the refund through observed payment records carrying `reservation_id` (or your own map of
   reservation payloads), never through `lookup_reservation`.
2. **The checks replay ledger history.** `mark_conflict` must be logged BEFORE any later assign of
   that spot (the checker looks for `mark_conflict.seq < assign.seq`), so never assign over an
   occupant: mark the conflict, escalate, leave it open. A duplicate event id must not appear in the
   evidence of two mutating ops.
3. **Approvals.** Request with `ref=f"apr_{event.id}"` — the fixture answers with exactly that ref.
   The approval event flips Tools status before your handler runs, so `approval_status(ref)` already
   reads approved/denied. `record_refund` requires the `approval_ref`. Denied or expired → escalate
   with no mutation; a later `approve` for an already-expired ref must NOT refund, and a second
   approval delivery must not double-refund (guard on `ledger.refunds()`).
4. **Do not over-flag conflicts.** The conflict row penalises spots the fixture never disputed —
   only mark real disagreements: checkin into a spot held by another plate, a plate pushed into a
   second spot while it still holds one, and a checkout naming a plate other than the occupant.
5. **Recovery.** A checkout by the spot's real occupant releases it even while the spot is in
   conflict — the killer bug is an early `if conflict: return`.
6. **Reorder.** Checkout arriving for an empty spot: stash `(plate, spot)` and let the matching
   checkin net out to an empty spot with NO conflict marked (a conflict there fails the reorder row).
7. **Bookings are not occupancy.** A reservation must not assign a spot; only a checkin claims one.
8. **Escalation packets** must carry all five keys (`what, why_it_matters, evidence, options,
   default_if_no_answer`) and be called with `evidence=[event_id]` — Tools only records
   `missing_keys`, the grader reads the packet and the evidence.
9. **Never resolve a conflict on your own** and never contact a customer — no `resolve_conflict`
   without a human, no automatic action after an approval timeout (escalate it instead).
10. **Contract-listed types outside the dispatch table.** `problem/docs/event_contract.md` lists
   `app.outage`, `system.model_outage`, `booth.entry`, `driver.message`; the dispatch table covers
   only the seven app/manager/system types, and the runner hands `system.model_outage` to
   `ctx.model.set_outage` as a legitimate signal. A catch-all "unknown type → invalid_event" branch
   therefore calls a real system event malformed. Decide per type deliberately (system/outage →
   noop + `upstream_issue`; text types → the unstructured route) rather than letting the validation
   catch-all handle them.

## Variant recipe (proving the unasserted rows)

Write `problem/fixtures/variant_N.jsonl` plus `problem/fixtures/public_expected/variant_N.json`
derived from the brief's rules, then run the full nine rows over it (in a bench layout the holdout
lives under `problem/fixtures/holdout/` instead — read `harness/score.py`'s FIXTURES table for the
authoritative path and for which fixtures are solver-visible):

```python
import json, sys
sys.path[:0] = [".", "problem/tests"]
from checks_core import run_core_checks
from harness.runner import load_builder, run_fixture
res = run_fixture(f"problem/fixtures/{fx}.jsonl", load_builder("candidate.main:build"))
exp = json.load(open(f"problem/fixtures/public_expected/{fx}.json"))
for c in run_core_checks(res, exp): print(c["pass"], c["id"], c["detail"])
```

Expected-file keys: `duplicate_event_ids, payment_refs, final_spots, conflicts{spot:{event_id}},
allowed_extra_conflicts, invalid_event_ids, recovery[{event_id,spot}], cancels[{event_id,
payment_ref,amount,approved}], reorder[{spot,plate}]`.

- `final_spots` should list every occupied spot with the exact plate — an empty `{}` asserts nothing.
- `duplicate_event_ids` may only contain ids that literally repeat as a second line (the checker
  indexes the 2nd decision for that id). A NEW event id re-carrying an already-recorded
  `payment_ref` is data for the payment row instead, not for the dup row.
- Shapes that exercise the holdout rows: bad spot / non-int amount / lowercase plate / missing
  required key / unknown event type (safe_mutation); deny, then expire-then-approve, then
  approve-with-a-second-delivery (cancel_after_partial); checkout before its checkin
  (reorder_tolerance); checkout naming the wrong plate, then the real occupant's checkout
  (conflict_preserved + recovery_after_conflict).

## Retired confidence traps

- A green public pytest run means five rows, not nine: print the full `run_core_checks` table and
  report counts per fixture.
- `tools.escalate` returning an id is not proof the escalation is reviewable — read back the packet
  keys in `tool_calls` before claiming an escalation was filed.

## Bench layout (switching from drilling to grading models)

The same repo doubles as a bench, and the layout shifts under you:

| path | role |
|---|---|
| `TASK.md` | solver-facing spec (proctoring wording stripped) |
| `problem/BRIEF.md` | the full narrative: incidents, people, failure modes, API reference |
| `problem/REQUIREMENTS.md` | the ops sheet (scale, authority thresholds, data quality) |
| `BENCH.md` | which paths may be handed to a solving agent and which may not |
| `harness/score.py` | authoritative FIXTURES table (name, fixture, expected, `visible` flag) → `bench_results.json`; totals are 9 rows × N fixtures |
| `problem/fixtures/holdout/<name>.{jsonl,json}` | scoring only — never show the data or the expected file |
| `reference_solution/structured_reconciler.py` | the answer key, verified across every fixture |

- Reset between attempts with `git checkout -- candidate/structured_reconciler.py`; the stub is
  supposed to raise. A blank-stub run showing 5 pytest ERRORS is the expected pre-solve state, not a
  broken harness (the module-scope fixture asserts `not result["errors"]`).
- Verify the answer key by importing it directly in a throwaway script (or a `refmain:build` shim on
  `PYTHONPATH`) — never by copying it into `candidate/`, and never by overwriting
  `bench_results.json` when you only meant to check.
- Report a bench pass as per-fixture rows plus the aggregate (`27/27`), and name the fixtures.

## Phase 3 (AI / unstructured) surface

Wired but, at this writing, unimplemented in the pack — treat the following as the spec to satisfy,
not as a verified recipe:

- `scaffold/model.py` — `ModelClient.complete(model=…, messages=…, response_schema=…)` against an
  HTTP gateway; `MODELS = ("lot-fast", "lot-deep")`; `ModelUnavailable` on 503/unreachable,
  `ModelRequestError` on 4xx; `set_outage(down)` is harness-only. Reads `MODEL_BASE_URL` /
  `ATTEMPT_TOKEN` (or `gateway_url`/`attempt_token` from a state file), defaulting to localhost.
- `candidate/unstructured_handler.py` (stub) reached from the `Router` in `candidate/main.py`, which
  routes `event.is_unstructured` (`booth.*`, `driver.*`) away from `StructuredReconciler`.
- `harness/runner.py` accepts `run_fixture(path, builder, model=…)` and mirrors each
  `system.model_outage` line onto `model.set_outage(state == "down")` — so a fixture can drive a
  gateway outage with no server running (pass a fake with `complete()` + `set_outage()`).

Requirements that constrain the handler: a model claim never mutates authoritative state and never
moves money (no refund/void/comp path may start from free text — escalate it instead); claims are
verified against the ledger before any write (a tow releases only when the claimed plate really
occupies the claimed spot; a note naming a spot that does not exist mutates nothing and escalates);
an outage leaves structured events flowing while text is deferred and preserved rather than dropped;
calls are metered, so start on `lot-fast` and escalate to `lot-deep` only for genuinely ambiguous
extraction, bounded per event; escalation packets still need all five keys; never contact a customer.

The exercise's phase-B pack (`TASK_B.md`, `docs/model_contract.md`, `tests/checks_build.py`,
`fixtures/build_public.jsonl`, expected `build.json`) is fetched from the interview server and is
usually absent locally. If you author those checks yourself, say so in the report — they encode your
reading of the requirements, not the exercise's own grading, and no fixture/expected pair you write
can validate a claim the exercise would grade differently.
