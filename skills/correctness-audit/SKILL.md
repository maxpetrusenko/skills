---
name: correctness-audit
description: "Use when a check passes but result is wrong; fix the root."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [audit, correctness, verification, pagination, technical-screen, proof]
---

# Correctness Audit (the check passes but it's wrong)

## When to Use

Use when a take-home / technical screen / local stand-in audit is the task, or the customer
(or reviewer) says the result is wrong and "doesn't trust the check that agreed with it"
while the shipped test and check both say pass. Triggers: "audit requirements, data,
pagination, coverage, tests, root causes"; "X agrees with my broken result"; "make the
system able to prove correctness"; "the answer changes based on input shape / page size".

The class of work where your job is NOT to make the test green — it already is — it is to
find the defect the existing verification structurally cannot see, decide what
"correct/complete" has to mean, make the system able to prove it, and honestly refuse when
it can't.

## Iron rules (these are the diff between cause and symptom)

1. **The check must be SOURCE-GROUNDED, not self-consistent.** A check that only verifies
   "every row I already have carries the right fields, and complete=True" cannot catch a
   plan that silently skipped a fifth of the entities. It must re-derive the expected set
   from the *ground truth* (the uploaded input / source of record) and assert the plan
   reproduces it **exactly** (coverage, uniqueness, per-entity completeness, fidelity to a
   chosen config, traceability). If the check receives the source as an argument and
   ignores it, that is the root cause. The ground truth must also arrive through a channel
   INDEPENDENT of the code under test — a human read, a different signal, an oracle that does
   not share the producer's model of the world. A verifier built from the same incomplete
   reference data as the producer agrees with every wrong answer: a batch whose reference set
   was missing an input variant reported "clean" across a sample of its own outputs, because
   the only question it could ask was "does this output contain a KNOWN reference frame?" —
   which is exactly the question the missing variant gets wrong. Two checks agreeing is not
   correctness when both were built from the same blind spot; the defect was visible only by
   looking at the artifact.
2. **Refuse rather than fabricate a plausible number.** For shapes where the answer is
   "this list cannot be read completely / cannot be trusted", RAISE a specific error
   (e.g. `CampaignReadUnverifiableError` with a `shape` reason) instead of returning a
   number. "Coping" does not mean returning a number; at least one input shape's honest
   outcome is refusing to publish, and at least one produces ordinary-looking totals that
   are wrong.
3. **Evidence first, roadmap-before-code.** Form your own view (run the fixtures, read the
   data, count by hand) BEFORE proposing fixes. Write `ISSUES.md` (root cause tied to the
   named symptom) and `ROADMAP.md`, and commit the roadmap on its own BEFORE touching any
   source/test file. A reviewer reads history: "roadmap committed before edits" is a gate.
4. **Fix cause, not symptom; add a regression test per defect.** Each confirmed defect gets a
   test that fails without the fix and passes with it. Prefer one principled fix that covers
   the class (global dedupe, source-grounded check) over special-casing fixture values. No
   hardcoded counts in source. **A test that must override a module-level, env-driven constant has to
   import the module DYNAMICALLY** — set the env var, then `await import('../src/x.js')` at top level of
   the test file. A static `import` is hoisted above the assignment, so the module captures the DEFAULT
   and the test silently exercises the value you meant to replace (the guard being tested is real, the
   override is not). This is the same self-consistency trap in miniature: the test agrees with itself.
5. **Report measured proof, not estimates.** Give the exact `make`/test output, measured
   timings (single-run `time.perf_counter()`), and per-agent timestamps — not a fuzzy
   "about 2 hours". A reviewer of a technical screen cares about the evidence trail and how
   you used the agent, not a duration guess.
6. **A check can be source-grounded and still measured on the WRONG AXIS.** Reproducing the
   reported FAILURE is evidence; reproducing only the conditions you believe cause it is not.
   Measured: a real browser driven through a real mobile-network profile (~1.6 Mbps / 180 ms)
   against the offending files played 41 s with 52-210 s buffered and zero stalls — the emulator
   buffers far ahead, so the constraint that breaks the user's phone never binds. That pass was
   NOT evidence their device works, and reporting it as proof would have closed a real defect.
   When your reproduction declines to reproduce, say that in one line, state the measured
   structural cause instead (here: 2.4-5 Mbps progressive files with no lower rendition for a
   phone to fall back to), and let the user's own environment be the acceptance test. A pass
   you cannot explain is worse than no check, because it launders an open issue as closed.

7. **COVERAGE MUST INCLUDE THE USER-VISIBLE ENVELOPE, NOT JUST THE OUTPUT.** A suite can be fully
   green — and a live gate too — while the user still cannot use the thing, because every assertion
   checks the CONTENT of the result and nothing measures the ENVELOPE it has to arrive inside. Three
   misses of this class, all silent: (i) **latency** — putting a network/model call on a path that used
   to answer instantly converts a 0ms decision into a user-visible timeout, and the suite STUBS the
   dependency so nothing sees the new wall-clock cost (measured: a turn that returned canned copy in
   under a second began waiting on a provider; the client gave up at its own budget and the user got an
   error); (ii) **rollout windows** — a gate that runs either side of a container/process restart can
   never observe the restart, and requests raced against the swap hang while every check stays green;
   (iii) **attribution** — if the service logs nothing per request, a user-reported failure can never be
   diagnosed after the fact, only guessed at. So: bound every external call you place on the user's path
   (a timeout that degrades to the deterministic answer, never to nothing), add ONE structured line per
   request (outcome, latency, decision id — no PII), and assert the envelope in the gate (worst-case turn
   under the client's own budget). Adding latency to a critical path is a correctness change, not a
   performance detail.

8. **A probe is only as good as its TARGET. A check whose selector or scope matches nothing — or
   matches too much — reports a pass that carries no information, and raises no error doing it.**
   Three measured forms, all of which look like a green suite:
   (a) **A dead selector after a render-branch change.** When a flag selects WHICH branch renders,
   flipping it silently retires every class the old branch emitted, and both the style rule and the
   spec keep targeting them: here the "you are here" accent stopped applying to the row being
   watched (the only row in the list without it) and the token spec read a selector that matched
   nothing at all. Nothing fails on a selector with zero matches, so the check just quietly stops
   checking — the most expensive kind of green. Before flipping such a flag, grep the STYLES and the
   TEST tree for every selector the retiring branch emitted, and give the new branch its own
   equivalent assertions rather than assuming the old ones still observe it.
   (b) **Scope.** A count taken page-wide instead of inside the container under test folds in a
   sibling surface — a page-wide image count included the sidebar, so four correct rows measured as
   fourteen and a working rail read as a failure. Never compare a page-wide count against a
   per-container row count; select the containers, then filter within them.
   (c) **The representation of the asserted value.** An assertion on the wrong representation of a
   CORRECT value fails a working design: the accent computed to `lab(...)` in Chromium while the
   assertion matched `rgb(...)`. Assert the property that encodes the intent (here the ring's
   `0px 0px 0px 2px` geometry) or read the value from its owner, and treat a red whose only
   difference is format as an instrument defect before reporting a product defect. Same family: an
   element that is off-screen or lazily loaded has no rendered size yet — assert its EXISTENCE for
   every item and its loaded dimensions only for the ones the surface has actually rendered.
   (d) **The branch the probe never selected.** A stateful artifact — a tab switcher, view-as presets,
   a permission-derived menu — is routinely checked only on the selection it opens with, which is
   usually the single hand-written branch. Measured: a "one left menu" builder derived its groups from
   a permission list while the admin group was appended by a separate hardcoded path, so the DEFAULT
   view rendered perfectly and every account rendered through the permission path (the owner, and
   staff holding only an action permission) produced an EMPTY menu. Enumerate the artifact's own
   fixture set — every tab, every account/preset it defines — print what each resolves to, and report
   the count you checked. And when the artifact has BOTH a builder and hand-written frames, drive the
   frames THROUGH the builder: a hand-written frame can display a state the builder cannot produce, and
   the demo then lies about the thing you are verifying.
   Driving recipe for a local single-file mock (open it over `file://`, read the DOM, enumerate the
   fixtures): `review-handoff-and-runtime-proof` → "is this built? about a mock or prototype".

9. **A green check must still account for its CORPUS: what did it actually read, and is that what gets
   SERVED?** Two symmetric failures, both silent, both cheap to catch.
   (a) **Vacuous green — the check read nothing.** Measured: an SEO gate matched its exclude list against
   the ABSOLUTE path, so a CI run scanning `<repo>/.vercel/output/static` had every file excluded by the
   `.vercel`/`output` entries and reported 0 errors / 0 warnings / 0 infos with exit 0, while 122 real
   findings sat behind it. Match excludes against the path RELATIVE to the scan root, and make every run
   print its corpus size (`scanning 196 html file(s)`) — a passing run whose log carries no scan line and
   whose report is 0/0/0 is evidence of nothing. Prove it by running the same command over the same
   directory with a known-good copy of the checker and comparing counts.
   (b) **The check graded a corpus that is never served.** Measured: a dir-mode check graded
   `site/team/*.html` — real files, correct canonicals — while every `/team/*` URL was rendered at
   runtime by a Pages Function over the app, so 23 live pages declared no canonical and the files it
   read were dead artifacts. When the surface is generated (function / edge / SSR), a file scan grades
   the wrong corpus: add a live check that asks production instead — enumerate the roster from the hub's
   own links and assert each page is 200, declares a self-canonical, and appears in the sitemap. Grade
   static pages from files, runtime-served pages from the wire.
   A gate that cannot FAIL is worthless; its twin is worse — a gate that cannot PASS (a required path the
   repo does not contain) trains everyone to ignore a permanently red check, so delete or fix it the day
   it appears.

## Workflow

1. Read the assignment + the repo. Write the assignment's real acceptance criteria
   (from the customer/email, not just the README). Load any existing audit/take-home skill.
2. Capture baseline: run every gate (`make test/verify/audit`, etc.) BEFORE edits; save the
   raw output to `artifacts/baseline_*.txt` so before/after is provable.
3. Run parallel read-only audit lanes (delegate_task) — one per facet: requirements/"what
   complete means", data/identity-count, pagination shapes, coverage-check defects, test
   coverage, root-cause-vs-symptom. Save each lane's raw log to `transcripts/agents/`.
4. Do your own evidence: script the fixtures (distinct counts, null/blank keys, page-size
   dependence). Compare lane findings to your own; trust your run over an agent's claim.
5. Write `ISSUES.md` + `ROADMAP.md`; commit ROADMAP alone before any source edit.
6. Implement confirmed fixes; add regression tests; run full gates; capture proof; fill
   `DECISIONS.md` and `SUBMISSION.md` (or the repo's equivalent). A multi-minute suite belongs in the
   BACKGROUND with a completion notification, read once when it finishes — a foreground wait that
   exceeds the tool's cap returns nothing and the run's output is lost, and re-issuing sleeps to wait
   for it wastes the turn.
7. If a second agent is editing the same repo, isolate your canon (see pitfalls).

## Pitfalls (see references/pagination-completeness-traps.md for the full set)

- **`str(None)` / `str("")` collapse identity.** Keying an entity on `str(row["id_field"])`
  turns missing values into the literal `"None"`/`""`, merging N distinct entities into one.
- **Per-page dedupe misses cross-page duplicates.** Dedupe must span the WHOLE read, or the
  result depends on page size (a company straddling a page boundary is delivered twice).
- **Offset pagination over an unstable order silently drops + duplicates.** The reader often
  cannot detect it (terminates cleanly, ordinary totals); only a source-grounded check can.
  A reader-side "page mixes already-seen rows with new rows == unstable ordering" detector
  is robust; an order-by-row-id detector is NOT (ids may be legitimately out of order).
- **Reading the check as a pass.** `[false, "... is campaigned 8 times, expected 4"]` is a
  REJECTION; the count is the injected defect (a "campaigned twice" plan has 4+4=8 for that
  entity). Verify with the before/after (`[true, ...]` before, `[false, ...]` after).
- **Concurrent-agent collision.** If another thread edits the same repo, snapshot its
  in-progress files (`cp` to a `concurrent-thread-*/` dir), commit your canon, and prefer the
  design that is robust on the REAL data over one that overfits to synthetic test data. Do
  not `reset --hard`/delete; move incompatible files or branch to isolate.
- **A CLIENT-side timeout message is not the server — three witnesses tell you which it is.** "The
  reply took too long", "request timed out", "gateway timeout" means the CALLER gave up, so the service
  may never have been reached. Before touching the feature, line up: the container's start time
  (`docker ps` → `Up <n> minutes`; a rollout recreates it and requests raced against the swap hang), the
  per-request log line (absent = you were logging nothing, which is itself the finding), and the store's
  signature of a request that never landed (a thread whose ONLY message is the first outbound greeting —
  no inbound recorded). Report "how did this pass CI?" by naming the envelope gap and the evidence that
  separates client/proxy/rollout from server logic — never by re-reading the green suite, and never by
  "fixing" the feature first.
- **When your OWN verification fails, decide whether the artefact or the CHECK is wrong before
  reporting anything.** Three ways a file-level check produced a false failure in one session, each
  of which looked like a broken artefact: (i) reading the object size from a `HEAD` that returned no
  usable `content-length` left the last-byte range untested — take it from the `Content-Range` of a
  1-byte GET instead; (ii) counting stall/`waiting` events from time zero flagged the normal start-up
  buffer fill, so every healthy file reported one stall — count only AFTER playback begins;
  (iii) a 1 MB probe window was smaller than the file's `moov`/`mdat` layout, so a perfectly valid
  faststart file looked unfaststarted. Fix the CHECK and re-run before telling anyone the thing is
  broken — a false failure costs the same trust as a false pass.
- **A FALSE FAILURE HAS A THIRD SOURCE: YOUR HARNESS RAN STALE CODE.** Beyond a bad check and a bad
  artifact, the runner can simply not be executing what you changed. A browser/e2e suite whose config
  serves a production build reports your fix as still broken whenever no fresh build was made first —
  and the tell is oddly specific: the failure lands in the exact assertion you just wrote, while an
  assertion that failed BEFORE your change now passes. Build then test, in that order, in one command
  list. Same family, and worth stating once: **a test that builds its own config (its own env, its own
  fixtures) structurally cannot validate the config that is actually deployed** — it agrees with itself,
  so a wrong production value is invisible to a fully green suite. When a check and reality disagree
  about a value that lives outside the repo, read the LIVE value (the running process's own environment)
  rather than re-reading the test. **And before diagnosing a red spec as caused by YOUR change, check
  the base revision** — a spec that asserts on a labelled control (`button "Submit for review"`) is
  broken by the branch's OWN redesign of that control, so the lane was already red and the fix is to
  re-target the assertion at the new hook, not to chase a phantom regression. Compare against
  `git show <base>:<spec>` and the file the spec exercises before touching product code.

- **A MODEL-BACKED GATE THAT ANSWERS NOTHING MUST FAIL, NOT PASS.** Parsing a classifier's JSON and
  computing `Boolean(parsed.flag)` turns a well-formed response that carries no verdict
  (`{"result":"clean"}`, `[]`, `"clean"`, a truncated reply) into a clean pass — the same
  fail-open shape as a check built from incomplete reference data, except the thing that passed is a
  human review. Require the explicit fields (`typeof parsed.a !== 'boolean' || typeof parsed.b !==
  'boolean'` → fail closed) and keep "the model answered but said nothing" a DIFFERENT failure label
  from "the call failed", because they need different fixes.
- **A fail-closed gate's REASON is part of the mechanism — carry the provider's own words.** The
  reviewer reads that string: `classifier_error: Your credit balance is too low …` is actionable,
  while a bare `classifier_error` makes an account-level outage (unfunded key, revoked key, rate
  limit) indistinguishable from a genuinely ambiguous item, and every item lands in human review
  forever with nothing to explain why. Classify the failure (401/403 unauthorized, 429 rate limited,
  bad_response) and attach a truncated provider message.
- **Probe the provider ONCE before believing a model-backed check works.** Two cheap facts: list the
  provider's models to confirm the id you hard-coded exists, then make one REAL call. A valid-looking
  model id on an unfunded key yields a gate that flags everything forever while every unit test with
  an injected client stays green. A model id borrowed from a config default set for other features is
  not evidence that it is valid, and "the tests pass" is not evidence the check can run.

- **A sequential suite cannot see an invariant that only holds under concurrency — prove the write path with parallel writers.** When you migrate state from one blob row to a normalized set of tables, the write becomes `DELETE the scope, INSERT everything` inside one transaction, and the blob's accidental safety disappears: two overlapping saves are both legal under READ COMMITTED (the second's DELETE cannot see rows the first has not committed), so its INSERT re-inserts ids that now exist and dies on a duplicate key — for a user, a lost action with a 500. Every existing test passes because tests write one at a time, and a fire-and-forget `save()` awaited nowhere means the overlap is not even a code path you can point at. Prove it with the real store, not a mock: fire N concurrent requests through the public surface (10-16, node is fine where a bot filter blocks scripted clients), count non-2xx and the slowest turn, then fix and re-run the same probe — a before/after on the same harness is the evidence; "the suite is green" is not. Fix BOTH writers, because they cover different processes: a per-key lock inside the transaction (`pg_advisory_xact_lock(<app_key>, <tenant_id>)`) for a second container or an agent, and one in-process FIFO chain that coalesces every un-awaited save (writing the live object, so the last pass is a complete snapshot) for everything inside this process. Also check the pool size — a 4-connection pool turns serialized writers into visible multi-second stalls, which is the symptom users report while the logs look clean.

## References

- `references/pagination-completeness-traps.md` — the specific correctness traps (offset
  drift, identity collapse, per-page dedupe, shape-specific reader refusal detectors,
  benign-replay-vs-stall, source-grounded check contract), with worked session evidence.
