# Canonical LLD problems — the published-spec round

Recipe for the round where the problem comes with a fixed, published specification rather than being
invented live under interruption. Different round, opposite instinct.

## First: which class are you in?

| | Underspecified round | Canonical LLD round |
| --- | --- | --- |
| Requirements | invented live, one complication every 7-10 min | published, numbered, fixed |
| Scope | you negotiate it | given, including an explicit out-of-scope list |
| Scored on | ambiguity handling, architecture, narration | correct design, clean separation, justified trade-offs |
| Recipe | `live-coding-systems-interview.md` | this file |

If the problem has a name that appears on a prep site — Connect Four, Amazon Locker, Elevator, Parking
Lot, File System, Movie Ticket Booking, Logging Service, Rate Limiter, Inventory Management — **find the
canonical statement first and build to it.** The published requirements are the specification and the
published out-of-scope list is a constraint, not a suggestion.

## The scope trap

Inventing domain the spec puts out of scope is a defect, not thoroughness. A problem whose spec lists
*out of scope: payment processing, physical hardware, cameras, UI, reservations* does not want charge
points, daily caps, lost-ticket handling, or camera coverage. Adding them reads as not having read the
spec, and he will say so. Build the smallest thing that satisfies the numbered requirements, then keep
every extension in a list you NAME but do not build.

## The entity filter — the first thing actually scored

Start from the nouns in the requirements and reject most of them.

| Candidate | Verdict | Test |
| --- | --- | --- |
| The external thing being classified (vehicle, package, item) | **enum, not a class** | We never track it or manage its state. One label, not an entity. |
| The resource (spot, seat, compartment, locker) | **class** | Identity plus intrinsic properties only. |
| The record the system creates (ticket, reservation) | **class, immutable** | A session record, not a live object. Data holder, no behaviour. |
| The orchestrator (the lot, the building, the service) | **class** | Owns the collection, the records, the policy. The only public API. |

Rules that follow from the filter:

- **Two enums for two concepts even when the labels match today.** A spot type is not a vehicle type.
  Separate types are what make "this class of vehicle may use that class of resource" a one-line change
  instead of a rewrite of every comparison.
- **A record holds an ID, not an object reference.** Records do not navigate (Law of Demeter).
- **No accessor the requirements did not ask for.** A "list what is available" method is not required, it
  breaks encapsulation, and it is a thing to add when asked — not before.

## Class design

Derive state one row per requirement, then methods. **Two public methods is normal and correct.** Work
top-down from the orchestrator, and for each class answer only: what must this remember, and what
operations must it support.

## The decisions worth defending

The mid/senior differentiators. Say them; do not wait to be asked.

1. **Relational versus intrinsic state — the best one to open with.** Is this a property of the entity,
   or a relationship the system manages? Reservation/occupancy is *relational* ("a record references this
   resource"), so the orchestrator owns it and the entity gets no flag. Contrast: in the locker problem
   occupancy is *physical* (the package really is in there), so it belongs on the entity. Both are
   defensible; naming which one and why is the point. A flag on the entity *plus* a set on the orchestrator
   is two places to keep in sync and two ways to be wrong.
2. **The external noun is a label, not a class.**
3. **A map keyed by id, because the lookup is by id.** Say the performance argument is irrelevant at this
   scale, and give the measured numbers if you have them — knowing an optimisation does not matter is
   itself the judgment.
4. **Records hold ids, not references.**
5. **Integer minor units, never float.** A float that cannot represent 0.1 exactly compounds into a wrong
   invoice.
6. **No query method the spec did not ask for.**
7. **Separate enums per concept.**

## Complexity

Give the table. Claim is usually O(n) with O(1) membership tests, release is O(1), the price is O(1),
memory is O(resources + open records). Say out loud that n is small and no index is needed — reaching for
an optimisation nobody asked for is the wrong instinct, and naming that is a point.

## Trace one scenario end to end

One entry, one exit with a duration that exercises the rounding rule, then the two failure paths, printing
state after every step. This catches bugs before the interviewer does and it is the cheapest credibility
available.

## Edge cases to state unprompted

- capacity exhausted — and **change no state** on the rejection path
- null / blank identifier
- unknown identifier
- already-used identifier — **the same error as unknown**; a separate used-set is a refinement nobody asked for
- double release
- rounding boundaries: exactly one unit, one unit minus a millisecond, one unit plus a millisecond, zero duration
- a rate or amount that is not a whole minor unit

## Extensions they will ask — name them, do not build them

**Adding a level (multi-floor).** Insert a level entity between orchestrator and resource. The record does
not change at all, because it already stores a resource id. Allocation stays "iterate levels, first
available" unless asked otherwise; allocation *strategies* are where a Strategy pattern would go, and only
then.

**Per-class pricing.** A single rate becomes a map from class to rate, and the calculation takes the class
(which the record already carries). That is the whole change. Reach for a strategy interface only for
genuinely complex rules — a three-entry map does not need one.

**Concurrency.** Two callers can both read the same free resource and both claim it; the window is between
the check and the write. Simplest correct answer: serialize the claim. Higher concurrency: an atomic
check-and-add with retry. With a real store: `SELECT ... FOR UPDATE`, or better a unique index on open
records — an application-level check races between the read and the write, and an index does not.

## Grade expectations

- **Junior** — can break it down and ship something working. Resource, record, orchestrator appear. Entry
  claims and returns a record; exit charges and releases. Rejects full and invalid. Needing hints on where
  pricing lives is fine.
- **Mid** — clean separation with no guidance, the external noun recognised as a label rather than a
  class, the three edge cases handled, and the design questions ("why a map", "why is pricing here and not
  on the record") answerable without prompting. One extension discussed.
- **Senior** — boundaries obvious without deliberation, trade-offs volunteered rather than extracted,
  edge cases found by the candidate rather than the interviewer, and for every extension the simple
  solution first followed by the conditions that would justify a pattern.

## Deviations from the published reference

If the implementation deliberately differs from the reference listing, write the deviations down with the
reason, so they read as judgment rather than typos. Three recurring good ones:

1. **Inject the clock.** The reference calls the wall clock inline; injected time is what makes the
   rounding boundary testable without sleeping.
2. **Order the release so the failure mode is recoverable.** Delete the customer-facing record before
   freeing the resource (or the reverse) — whichever makes a crash leak a resource (recoverable) instead of
   double-charging a customer (a dispute). In memory the order is cosmetic; the moment it is a store write,
   the order IS the design.
3. **Fix a boundary the reference gets wrong.** See below.

## Prove a claimed spec contradiction by execution

When you think the reference contradicts itself, **run its own formula and show the number.** Do not assert
it from reading. Worked case: a round-up rule whose prose charges one unit for any partial unit, but whose
code computes whole units first and increments only when the remainder is greater than zero — so it returns
*a zero charge at exactly zero elapsed*. Running the formula produces the number; that number is then a
talking point instead of an opinion, and volunteering it reads as care. It is the kind of detail an
interviewer remembers.

## Render the architecture diagram as a real image

When he asks for an "architecture image" he means a file he can open. ASCII is only for inside a chat reply.

1. Author ONE self-contained HTML file: fixed pixel width and height, inline CSS, dark background, flex
   rows of labeled boxes, arrows as plain characters between rows. Badge the removable boundary layer and
   put a legend at the bottom.
2. Render at 2x:

```
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --disable-gpu \
  --hide-scrollbars --force-device-scale-factor=2 --window-size=W,H \
  --screenshot="$PWD/architecture.png" "file://$PWD/architecture.html"
```

3. **Vision-check the PNG before handing it over**, asking specifically about clipped text, boxes outside
   the frame, overlap, and whether the legend rendered. Vision misreads small letter-spaced all-caps badge
   text — if it misreads yours, the text is genuinely ambiguous at that size; widen the spacing or change
   the word so it agrees with the legend.
4. Keep the HTML beside the PNG so the diagram stays editable, and give the absolute path in the reply.

Layers worth drawing, top to bottom: the clients, the language boundary (badged as removable), the tool
layer, the deterministic core with the hot path highlighted, and the state layer with its constraint named.
Draw the hardware/integration edge OUTSIDE the main flow, because that placement is the design claim.

## Deliver it as two folders: ready + practice

He asks for this explicitly — "1 solution ready and 1 with just tips on what to solve" — and the reason
matters: he wants to TYPE the answer himself with an AI assistant, not read yours. One working repo does
not give him a rep.

```
solution/                        practice/
  parking_lot.py    ~140 lines     parking_lot.py    stubs + numbered TODOs
  test_*.py         32 tests       test_*.py         byte-identical copy
  README.md                        TIPS.md           hints, no code
  LLD.md                           README.md         how to work + AI starter prompt
```

Rules that make the harness actually work:

- **The test file is byte-identical in both folders.** Copy it; do not write a second one. Green has to
  mean the same thing on both sides, and it is the only thing that makes "compare yours with the
  reference" meaningful.
- **Tests use the public API only.** No importing module-level tables, no private-attribute assertions,
  no touching the internal sets. Assert behaviour (re-entering returns the same resource id) rather than
  internals (the occupied set equals ...). Any correct implementation must pass, not only the reference
  one — a suite that only your implementation satisfies tests the wrong thing.
- **The stub must fail on `NotImplementedError`, not `ImportError`.** Keep every public name the tests
  import — enums, exception classes, dataclasses, signatures — so the file loads cleanly and the first run
  is red for the right reason. Verify the failure text names the TODO.
- **Pure-data types can be given outright.** A record dataclass has no design left in it and its field
  names ARE the contract. Leave the TODOs where the thinking is: the entity filter, the claim path, the
  release order, the rounding boundary.
- **`TIPS.md` carries requirements and hints, never code.** Six numbered requirements, the out-of-scope
  line, then hints mapped to the TODOs. Also give him the work ORDER and the boundary cases to check
  (exactly one unit must be one unit, not two) — that is the hint that saves the most time. Tell him to
  read it once and close it before opening the stub; naming that is what makes it a harder, more useful
  rep than a guided walkthrough.
- **Ship the AI-assistant prompts.** He is coding this with Cursor/Copilot, so include the prompt that
  makes that productive: the test file is the spec, do not modify it, implement ONE TODO at a time and run
  the tests after each, flag anything out of scope. Add the second pass, which is worth more than the
  first: review the finished implementation as the interviewer — what would you probe, what is
  over-engineered, what edge case is untested.
- **Keep the ready answer small,** and keep any extended version (tool layer, agent loop) in its own
  folder with a line saying which one to lead with in the room.

Verify with four checks, not one:

```bash
pytest solution/ -q     # GREEN
pytest practice/ -q     # RED on purpose — count the failures and confirm the reason is NotImplementedError
pytest tests/ -q        # any pre-existing suite stays GREEN after the restructure
python -m <entrypoint>  # any runnable demo still runs
```
