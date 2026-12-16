# Live-coding / system-design interview under interruption

Recipe for the class of round where the candidate builds a small system live while an interviewer
keeps changing the requirements. Not a LeetCode round: what is scored is ambiguity handling,
architecture, narration, and whether the candidate keeps correctness while using AI tooling fast.

## Shape of the round

- Opens deliberately underspecified. Typically one sentence, e.g. "build an AI parking attendant"
  or "build an agent that can operate a parking lot". No requirements up front. The first scored
  behaviour is what the candidate asks before typing.
- The interviewer injects one realistic complication every 7-10 minutes: new entity types, capacity
  limits, duplicate handling, persistence, a frontend consumer, concurrent requests, pricing change,
  authorization, auditability, idempotency, a provider timeout, a malformed tool call.
- The interviewer also challenges design decisions to see whether the reasoning holds under pressure:
  "why can't the LLM just calculate the fee", "why do we need another table", "can you make every
  operation agentic", "couldn't we just send the whole DB to the model", "let's add five more agents".
- They do not correct wrong answers. They want to watch the candidate debug and reason out loud.

## Scoping protocol: ask three, assume the rest out loud

The first scored behaviour is scoping, and the failure mode is over-asking. Reciting a discovery
questionnaire ("who is the user? where is it? what payment methods? how many operators?") hands the
design back to the interviewer, burns the clock, and signals an inability to decide. Most of those
answers would not change a single line of code.

The rule: **ask only the questions whose answer forks the architecture, then pick defaults for
everything else and say them out loud.** An assumption is a cheap, reversible decision that invites
correction; a question is an expensive one you make them answer. Stating assumptions beats silence
because a wrong assumption gets caught in seconds instead of at minute 85.

The transition sentence:

> "I'm going to ask three things that change the structure, then state my assumptions so you can
> correct me as I go. Everything I don't ask about, I'm picking a sensible default for."

Questions that fork (adapt the domain):

| Question | What it forks |
| --- | --- |
| Who consumes the system — an internal operator typing prose, an end user on a kiosk/form, or both? | How much of the surface is language versus structure; the system prompt and the tool granularity. Biggest fork. |
| What is the money/accounting basis, and what is the rounding? | The pricing core, which is the part that must be exactly right. Per-minute versus per-hour versus per-session changes the math function, not a constant. |
| Does the domain accept the extreme entity (oversize vehicle, hazardous item, unregistered actor) and what is the hard physical limit? | The vocabulary itself: a new enum member, a new compatibility row, a new attribute, a new rejection path. |

Everything else — site type, operating hours, equipment age, uptime, reliability posture — changes the
DEFAULTS, not the architecture. State those as assumptions and keep building.

Two more rules that carry this section:

- **Every number is either cited or marked as an assumption.** Say "standard is roughly X" only when X
  has a source; otherwise say "I'd assume X and check it". Bluffing a number you cannot source is worse
  than naming the source you would check. Keep an explicit "what is not settled" list — a confident
  wrong figure costs more than an honest gap.
- **Distinguish config from architecture out loud.** "That's a config value, noting it, still building"
  is a strong sentence. Knowing which questions are cheap is itself the skill being scored.

## What the system can actually KNOW about the physical world

A high-value distinction in any system with a real-world counterpart: separate what is **transactional**
from what is **inferred**, and say which is which.

- Facts: a session opened, a session closed, one open session per resource, enforced by a constraint.
- Projection: wherever things currently are. This is DERIVED from the facts unless per-unit telemetry
  exists, and most sites do not have it.

The trap is conflating a gate-level sensor with per-unit state. A camera or counter at the entrance
knows something arrived; it does not know which unit it took. Say that out loud and split "do we have
cameras?" into its two different jobs before answering.

| Telemetry | Knows the individual unit? | Transactional or inferred? | What it changes |
| --- | --- | --- | --- |
| The session record only | Yes, by construction | Transactional — it IS the record | Default. Derive availability from open sessions. |
| Entrance/exit counter | No | Inferred | A reconciliation number only: "40 open sessions, counter says 42". A nightly diff, never a live feature. |
| Plate/ID camera at the gate | No | Transactional for the session, blind to the unit | Makes identity-first entry natural, which is why the public API should be identity-first (nobody types an internal id). |
| Per-unit sensor (presence) | Yes | Transactional for presence | A SECOND writer for the same fact. Now you must reconcile "sensor says occupied" against "no open session", and false positives are real. |
| Overhead vision across N units | Yes, in groups | Inferred | Cheapest true per-unit state, at the cost of lighting, occlusion, and edge-straddling. Drives reconciliation, not billing. |

**The line that scores:** "The only hard facts are that a session opened and a session closed.
Everything else is a projection I reconcile against whatever sensors exist. That is why a sensor never
writes a charge."

## Hardware access: what you actually get

In the exercise there is no hardware. In the field you almost never get direct hardware access either,
and saying so confidently is the point.

| Access model | What you get | What it changes | Ask |
| --- | --- | --- | --- |
| Software only (the exercise) | A prompt and a time limit | Nothing. The adapter boundary is the answer. | — |
| Integration surface (cloud REST/webhook) | Events, eventually | The clean case. Build the receiver for it. | "Is there an API, and is it push or poll?" |
| On-prem controller, no API | CSV export, serial port, or a shared drive | You write an adapter and own reconciliation. The common real case. | "What's the export format, and how often does it run?" |
| Reader/credential layer only | One-way, unencrypted legacy card reads | You are reading credentials, not receiving events. Name the modern replacement. | "Is the reader layer legacy or the supervised modern protocol?" |
| Retrofit | You bolt new capture onto existing machinery | You own install risk, life-safety codes, and the incumbent's warranty. | "Who owns the equipment, and will they let us touch it?" |
| Vendor owns the hardware | Whatever the incumbent licenses | Lock-in becomes an architectural constraint, not a procurement one. | "Who is the incumbent, and do we have their interface docs?" |

The answer to "do you have direct access to the hardware": "No, and I would not want it in the
critical path. I put an adapter at the edge, everything above it talks to the domain, and the hardware
becomes swappable." Same isolation argument as keeping the model out of the money path, one layer out.

## Documents a deployment needs, and which one is always missing

You will not produce these live. Naming them, and naming which one never exists at the customer, is
the signal.

| Document | When | Note |
| --- | --- | --- |
| Interface contract | Before writing the adapter | Vendors often gate it. |
| Site survey | Before any physical claim | First thing to ask for. |
| Network / data-flow diagram | Before deploying | **Often missing.** Threat-model it yourself. |
| Data retention note | Before storing personal data | **Usually missing, and nobody asks.** Raise it unprompted — fastest way to read as senior. |
| Payment-scope declaration | Only if card data is in scope | Defines whether you are in a cardholder environment. |
| SLA / uptime commitment | Before go-live | Contractual; procurement owns it. |
| Acceptance test plan | Before sign-off | You write it; nobody else will. |
| Runbook + rollback | Before handoff | **Almost always missing**, and it is the real deliverable. |
| Policy document for the rules that touch money | Before the money code | Grace, rounding, caps, overrides, who may waive. The customer owns the policy, not you. |

## FR/NFR discipline

When asked for requirements, do not write features. Two tables, and both must be checkable against the
code.

Functional requirements: `id | one-line requirement | where in the CODE (real function or file) |
DONE / PARTIAL / NOT BUILT`. Deriving every FR from a function that exists is what keeps the doc and the
code honest, and the DONE/PARTIAL/NOT BUILT column is the honest answer to "what did you not build".
Anything not wired up is marked as a seam, not as done.

Non-functional requirements: `id | target | how you MEASURE it | what breaks if you ignore it`. Use
measured numbers from the practice repo rather than generic figures. Include the ones candidates omit:
correctness of money, idempotency, concurrency, auditability of every money event, degraded mode with
the provider fully down, cost per request, and time-to-first-useful-answer.

**Verify both tables against the code before you present them, every time.** Grep each symbol the FR
table names and confirm it lives in the file the table claims; grep the error codes the doc cites and
confirm those exact strings exist; run the test file the doc names and check the count it claims is
real; and grep the repo for every measurement you quote, because a number that appears only in the doc
is a number you invented. A path or filename drift is the most common defect and it makes the whole
table look fabricated.

**Then map the hot path, because that is the design question behind the FR list.** Of the functions the
system calls most, usually exactly one mutates state — and that single fact places every guard:

| | read | pure compute | write |
| --- | --- | --- | --- |
| example | check availability | calculate the fee | assign the resource |
| repeat-safe | yes, naturally | yes — same inputs, same result | no — needs the duplicate guard |
| must never | lie about availability | produce a non-reproducible number | assign something already taken |
| guards | none | injected clock, integer cents | every guard lives here |

The rule: **reads can be generous, computes must be pure, writes get every guard.** Reads being generous
is deliberate — one returned field that answers the likely follow-up deletes a model round trip, and at
seconds per hop that beats any cleverness inside the function. Effort belongs where the invariants are,
not where the volume is: the most-called function is the safest to get wrong, and the least-called one is
the one that cannot be. Said out loud it also reframes "how does this scale" correctly — the read path
scales horizontally, the write path scales by staying narrow.

## One vocabulary across every layer

The same enum almost always appears in three places: the code, the persistence constraints, and the
docs. Changing it must touch all three, and a constraint-rejection test is what proves the constraint is
live — insert a bogus value and assert it is rejected.

When the layers disagree, fix the SOURCE and re-verify. Do not let a doc canonicalize a mismatch by
writing it up as "two encodings of the same idea" — an interviewer will spot it, and a reader will
trust it.

## The five-phase time budget

| Minutes | Phase |
| --- | --- |
| 20 | Deterministic core: domain model, state, fee math, in-memory store |
| 20 | Expose the core as agent tools plus the tool-calling loop |
| 20 | Survive ambiguity under interruption |
| 15 | Architecture discussion: evolve the toy into the production shape |
| 15 | Deliberate debugging plus communication |

When behind, cut scope, never verification. Cutting the money math or the loop guard is the only
change that makes the whole exercise a failure.

## The one sentence that carries the round

> **LLM = intent and orchestration. Code = state transitions, invariants, authorization, money, and
> correctness.**

The prompt-to-tool boundary is where this gets proven: the model decides *which* operation is
meant; the code decides whether that operation is *valid*.

## Why does a deterministic system need AI at all?

This is the question an interviewer opens with, and defending the AI is the wrong answer. Agree with the
premise, then bound where the model earns its keep.

The model does exactly two jobs, both at the boundary:

1. **Interpret** — unstructured human input becomes a structured tool call.
2. **Narrate** — structured facts become a sentence a human can act on.

Between those two boundaries there is no model at all. Then justify it in order of strength:

- **The interface is language, not a button panel.** A kiosk cannot handle "the barrier ate my ticket"
  or "is my validation applied". Those are phone calls today. Language is the one surface that cannot be
  written as a lookup table.
- **The core is written once; the variance is per-customer.** The domain is solved; what consumes the
  engineer's time is that every site has a different backend, tariff policy, exemption list, and
  exception rules. One deterministic core plus a language layer absorbs that per deployment instead of
  forking the codebase. That is the real business case: one core, N deployments.
- **The exceptions are a long tail.** Most traffic is an identity, a duration and a rate. The rest —
  lost tickets, misreads, exemptions, disputes, contractors, event validation — is where every support
  call comes from. Code handles the common case; the model handles the tail without hundreds of
  branches that each need their own ticket.

**Volunteer the disqualifying case.** If the system is fully automated, has a fixed price list, and has
no human in the loop, no model belongs in it — a scheduled job, a table and a state machine are correct,
and saying so before being asked is what makes the recommendation credible. Naming where your own
component should not be used scores higher than defending it everywhere.

**The acceptance criterion that falls out of it: the AI must be removable.** Delete the model layer and
the business still runs correctly; it only loses the ability to explain itself and to parse messy input.
If removing the model breaks correctness, the model is in the wrong place. That is also why the NFRs can
carry hard numeric targets instead of aspirations.

## Build order that survives interruptions

1. Domain first, and make it deterministic: entities, compatibility rules, fee math, an injected
   clock so fees are reproducible in tests. Nothing in this layer imports the model layer.
2. Tool schemas second. Schemas carry enums so an invalid argument cannot be expressed, and the
   runtime still validates because a schema is advisory.
3. The loop third: send schemas, execute the choice, append the result, repeat until answer or ceiling.
4. Failure paths fourth. They are the half of the loop that actually matters and the half most
   candidates skip under time pressure.
5. Verify live, in front of the interviewer, before claiming anything works.

## Non-negotiables in the design

- **Few, coarse tools.** Roughly one tool per question a real operator asks. Do not expose two
  near-duplicate methods (a lookup and a near-synonym): that is a coin flip the model has to win on
  every turn. If a coarse tool can answer a likely follow-up in the same call, fold it in — one
  fewer model hop is a second of the user's life.
- **Errors are data.** Every tool returns `{"ok": true, ...}` or `{"ok": false, "error": {code, ...}}`.
  A traceback teaches the model nothing, so it improvises. Unknown tool, malformed JSON, missing
  argument, and domain violation all become coded payloads.
- **Money is computed in code, in integer cents**, and tested across the hour boundary, the daily
  cap, and the surcharge. A model that is 99.9% right about billing is a liability.
- **Three guards on the loop**: a max-step ceiling, a repeat guard that aborts after N identical
  calls, and a per-step trace. "It should work" is not an answer to "how do you know it terminated".
- **Idempotent exits.** A retried check-out must return the original result with an
  `already_retrieved` flag, not raise. Retries are normal traffic; raising turns a retry into a
  customer stuck at a barrier. Keep the closed record reachable by identity so the second call can
  report the no-op instead of "not found".
- **Availability claims must distinguish "full" from "not suitable for this thing".** Two different
errors, two different messages, because the operator's next action differs. A caller that cannot tell
"no room" from "no room for you" will make the wrong decision.

## Architecture answers to have ready

- **Double-booking**: a partial unique index on the open session per resource. Application checks race
  under concurrency; an index does not. Name the index, do not just say "a transaction".
- **Persistence**: integer cents, timestamps stored UTC, an append-only events table with an
  idempotency key, and the open-session uniqueness expressed as a real constraint.
- **Frontend updates**: one-way event flow — event to API, DB transaction, publish, SSE or WebSocket,
  client. Prefer SSE for one-way dashboard events; reach for WebSocket only when the client
  genuinely needs bidirectional realtime.
- **Sensor/webhook feed**: validate, dedupe on an idempotency key, bounded retry with backoff,
  dead-letter the failures, and answer the sensor fast. Sensors retry; they will double-fire.
- **Framework judgment**: do not open with a framework. Say out loud that a raw tool-calling loop
  keeps the orchestration visible, and name the conditions that would justify a workflow runtime
  (long-lived, branching, resumable, human-in-the-loop). That demonstrates judgment instead of
  framework enthusiasm.
- **Two entry points, one domain.** A human surface (prose in, tools out) and a machine surface
  (webhook in, queued) both land on the same domain service. Say that the domain does not know or care
  which door the request came through.

## Latency numbers to push back with

Measure them in the practice repo rather than quoting generic figures, then reuse them:

- In-process tool call: sub-millisecond. The tools are free.
- One model round trip: roughly one to ten seconds depending on model and provider, measured across the
  SAME code and task by changing one environment variable. Every extra agent hop costs that, per turn.
- Therefore: fewer and coarser tool calls, and no model in any hot loop.

The spread across models on identical code is also the argument that model choice is configuration, not
architecture — which is a stronger line than naming a vendor.

Pushing back on a per-second-repricing or "make every operation agentic" request: name the cost with
that number, offer the deterministic alternative, and hand the decision back with a question. Agreeing
without resistance, or refusing without an alternative, both score badly.

## Debug narration, when something breaks on camera

Five sentences, in order, and never go quiet:

1. "It failed. Here is the exact result it returned."
2. "That is my error channel, so the loop did the right thing and did not crash."
3. "The reason is X, which means Y."
4. "The fix is Z. I am re-running the same query, because a fix without the same reproduction is a guess."
5. "Same query, now it returns W."

The pattern worth saying out loud: determine whether the failure is orchestration or domain state by
calling the underlying tool directly first. If that succeeds, the problem is isolated to the agent loop.

## Standing up the scaffold fast, on his machine

    mkdir -p ~/work/<name> && cd ~/work/<name>
    uv venv .venv --python 3.13
    uv pip install -q --python .venv/bin/python -r requirements.txt
    git init && git add -A && git commit -m "scaffold"   # commit before code, so a wrong turn is one checkout
    .venv/bin/python -m pytest tests -q
    .venv/bin/python -m uvicorn app:app --port 8010

- **Build in `~/work`, call `.venv/bin/python` explicitly.** `~/Desktop` can be unreadable from the shell, and
  `python3` on PATH may belong to some other tool's venv — an implicit interpreter picks up the wrong packages
  and the failure looks like a code bug.
- **Prove the port is free before using it.** Ask for a status code first; on a machine running a local
  container stack the default ports are often already serving something else, and `redis-cli ping` answering
  PONG can mean a container's Redis, not the one you intend to write to. Prefer 8010/6380-class ports and say
  which service owns what.
- **Put dependencies in `requirements.txt` and install with `-r`.** A one-line install that also spells a server
  binary inside it is refused by the long-lived-process guard, and the whole command never runs; installing
  from a file stays one short-lived command.
- **`psycopg_pool` cannot reopen a closed pool.** A module-global pool closed on shutdown raises "pool has
  already been opened/closed and cannot be reused" on the next startup, which presents as a test-ordering bug.
  Create it inside a FastAPI `lifespan` handler, stash it on `app.state.pool`, close it in the `finally`.
- **A DB check constraint surfacing as a 500 is a handler bug.** Validate the same rule in the handler and
  return 400, keeping the constraint as the second line of defence. `TestClient` re-raises server exceptions,
  so the test sees a traceback rather than a status code — a second reason the handler owns the user-facing error.
- **Quote a live smoke run, not just green tests.** Start the server, create over HTTP, follow the redirect
  with headers, replay the idempotency key, then count rows in psql. Tests prove a code path; the smoke run
  proves entry points, ports and the real database.
- **When he asks "what's my dev setup", inventory it in one call** — silicon, RAM, free disk, local services and
  their ports, running containers, installed and missing CLIs — then say what will bite him today. Guessing
  produces commands that collide with something already running.

## What gets scored

Python engineering; tool implementation; LLM tool calling; agent orchestration; state management;
architecture; SQL and data modelling; JavaScript/frontend integration; debugging; reliability;
autonomous ownership; AI-native development with a coding assistant; stakeholder communication;
willingness to push back on a bad requirement.

The risk is almost never conceptual architecture. It is execution friction under a screen share while
talking and being interrupted. Rehearse typing, narrating, and absorbing an interruption at once.

Two of those dimensions — raw speed and how well the AI tooling was used — are not observable in a
transcript. A transcript-based scorer must return "not observable" for them rather than inventing a
number; if it does not, discount those two rows.
