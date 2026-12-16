---
name: parkos-reconciler-bench
description: Use when benching a model on the ParkOS lot reconciler.
---

# ParkOS lot reconciler bench

Max benches AI models/agents against the ParkOS "one day at Riverside" reconciliation exercise.

Two repos on his MBP (they move: check both roots before saying a repo is missing —
`~/work/` is where a fresh clone landed, `~/Desktop/` is where the older copies live):

- `~/Desktop/parkos-interview` — the original exercise as delivered (scaffold/, harness/, problem/, candidate/, `./interview` CLI, docs/, proctoring files). `git show HEAD:<path>` gives the pristine pre-attempt version; its working `candidate/structured_reconciler.py` still holds a partial human attempt.
- `~/Desktop/parkos-practice` — the bench. `BENCH.md` is the protocol, `harness/score.py` scores every fixture, `reference_solution/structured_reconciler.py` is a 27/27 answer key, `problem/fixtures/holdout/variant_2.*` is the hidden holdout.

## GitHub copies

Also on GitHub under `maxpetrusenko`, alongside two repos whose names look related but are not:

- `parkos-interview` (**public**) — the candidate-side pack as delivered: setup README, `RULES.md`, `check`, `./interview`, `docs/FDE.md` + `docs/AIE.md`, devcontainer/Dockerfile/docker-compose, `problem/{BRIEF,TASK_A,REQUIREMENTS_AIE}.md`, the public fixture plus its expected file, and Max's own filled `candidate/*` and `docs/Notes.md`.
- `parkos-practice` (**private**) — the bench, holding the answer key and the reserve holdout. Keep it private: `reference_solution/structured_reconciler.py` and `problem/fixtures/holdout/variant_2.jsonl` are the only signal in the bench that cannot have been iterated against, so publishing either burns every future pass.
- `parking-lot-interview` (**private**) — NOT this exercise. A separate generic parking-lot FDE prep repo (`app/`, `solution/`, `practice/`, `docs/`, `interviews/`, `interviewer.py`, `sql/`, `web/`). When he says "the parkos repos", read each repo's description before assuming it belongs to the reconciler exercise. Its `solution/` holds a ready answer and `interviews/` an interviewer brief, so keep it private and never publish it again without asking.
- `maxpetrusenko.github.io` — his Pages root site; no parkos content at all.

Never publish the holdout or `reference_solution/` to a public repo, and never commit `.interview.env` / `.interview_state.json` anywhere.

Delivered tree diff, useful when he asks how the repos differ: 24 shared paths; interview-only = proctoring/container/CLI artifacts (`RULES.md`, `check`, `interview`, `Dockerfile`, `docker-compose.yml`, `.devcontainer/`, `harness/tests/`, `problem/pack.json`, `problem/TASK_A.md`); practice-only = `BENCH.md`, `harness/score.py`, `reference_solution/`, `problem/fixtures/holdout/`, the `variant_1` fixture and expected files, `problem/tests/fake_model.py` + `test_unstructured.py`.

## Fixtures, the bug record, and how Max wants fixes written

- Fixtures are JSONL with a leading `#` comment line. Skip blank lines and `#` lines before `json.loads`; a naive per-line parse dies on line 1.
- The bug and decision record for the exercise is `docs/Notes.md` in `parkos-interview` (`## Bugs found`, `## Tradeoffs`, `## Not done`), and the shipped `candidate/structured_reconciler.py` carries the fixes. `DESIGN_PLAN.md` is committed at 0 bytes, so there is no separate design or decisions file to find. Say that plainly instead of hunting for one.
- One claim in that record does not check out: the notes say an original `reconcile()` stub was deleted, but no `reconcile()` exists in any commit. Both candidate files ship as `NotImplementedError` stubs, and the only lines removed from them are the phase docstring, two unused imports, and the raise.
- "Problems we had" is ambiguous and names two different sets. The reported incidents are the exercise's own table, "What Happened During the Day", at `problem/BRIEF.md:25-33` in the BENCH only — the delivered pack ships the 16-line brief, so those lines do not exist in `parkos-interview`. Our bugs are separate: `docs/Notes.md` plus whatever the holdout caught. Answer with both, incidents first; replying to a request about the lot's reports with our code bugs reads as a different story and he will say so.
- Deliverable shape when he asks for the fixes or decisions as a document: one local file, dense, one entry per problem in this order — problem title, what broke, what changed, files touched as `path:line`, then the fixture event that proves it. His reason: "i like when info is dense first easier lands in my brain." Reply with the absolute path plus the problem list compressed to one line each, not a chat narrative that duplicates the file. When he has already seen one list, merge the new material into that same file and delete the superseded ones rather than leaving overlapping notes on the Desktop.
- Asking for "the logic" of an incident means the flow, not a fix line: trigger, numbered decision steps naming each ledger read and gate, the branch where the records agree, the branch where they disagree and how the disagreement surfaces, the money rule that applies, code refs, and an honest `Open` line only where something is really missing. He wants to be able to defend the branch, not read the result.

Event-level landmarks that prove each behaviour, and the report template: `references/bug-record-and-fixture-landmarks.md`.

## Bench protocol

1. Reset before each attempt, but check where HEAD is first: `git checkout -- candidate/structured_reconciler.py` restores the STUB only while HEAD still holds the scaffold. Once a solved attempt is committed, that same command restores the SOLUTION. Take the stub from the scaffold commit instead (`git checkout <scaffold-sha> -- candidate/structured_reconciler.py`), on a throwaway branch (`git checkout -B practice/attempt-2`) so the solved attempt stays reachable at `git show master:candidate/structured_reconciler.py`.
2. Hand the solving agent only the "yes" rows of BENCH.md's table: TASK.md, problem/BRIEF.md, problem/docs/event_contract.md, scaffold/, harness/runner.py, candidate/, and the core_public + variant_1 fixtures.
3. Never expose `problem/fixtures/holdout/` or `reference_solution/` to the solving agent — the holdout is the only signal that cannot have been iterated against.
4. Public loop: `python -m pytest problem/tests/test_public_core.py -q`, then `PARKOS_FIXTURE=variant_1 python -m pytest problem/tests/test_public_core.py -q`. Run it with an interpreter that has pytest (`pytest -q` directly when `python3 -m pytest` answers "No module named pytest" — the default `python3` on his Mac belongs to another env). `python -m harness.score` is stdlib-only, so it runs under any python3.
5. Score for real: `python -m harness.score` → `bench_results.json`, all 9 checks x 3 fixtures (the public pytest file only asserts 5). It defaults to `candidate.main:build`, so to compare against the answer key pass the builder path. It OVERWRITES `bench_results.json`, so copy the previous run aside before scoring — that file is the only stored proof of the earlier score.
6. To prove routing or a behaviour no fixture covers, drive the shipped builder instead of reading code: `ctx = Context.fresh()`, `h = build(ctx)`, build `Event(id, type, ts, source, payload)`, call `ctx.clock.observe(ev)` then `ctx.tools.observe(ev)`, call `h.handle(ev)`, and print `[(a.type, a.args) for a in d.actions]`, `d.flags`, `d.escalated`, plus `ctx.tools.calls()` and `ctx.ledger.snapshot()`. Actions are `Action` objects with `.type` / `.args`, never dicts — subscripting one raises `TypeError: 'Action' object is not subscriptable`.

## Requirements → owner method

One owner method per behaviour: `handle()` (dup gate → validate → dispatch), `_handle_checkin` (occupancy + vehicle invariants, reorder stash), `_handle_checkout` (release, recovery out of a conflict, reorder stash), `_handle_payment`, `_handle_cancel` + `_handle_approval` (money moves only through a granted approval), `_handle_tick` (an expired approval never auto-executes), `_conflict()` as the single owner (mark_conflict → escalate → flag conflict, never resolve_conflict on our own), `_valid()` pure with no ctx access.

Ordering is load-bearing: dup gate before validation, mark_conflict before any later assign for that spot, read all ledger state before the first write, and never let an exception escape a handler (the public test asserts `not result["errors"]`, so one uncaught raise zeroes every row).

## Two traps that break naive solutions

- `ctx.tools.observe()` runs before the handler and marks a reservation cancelled, so `lookup_reservation(reservation_id=...)` is already empty when `app.cancel` arrives. Match the cancel against observed payments (`lookup_payment()` records carry `reservation_id`) or `cancel_after_partial` fails silently.
- Never dedupe the *current* payment with `lookup_payment`: observe() already fed it that event, so it always "finds" the ref. Use an internal seen-set plus `ledger.payments()`.

## 1:1 copy rule

Keep parkos-practice 1:1 with the source exercise, minus proctoring wording. Verify with an md5 walk of both trees, excluding `.git`, `.venv`, `__pycache__`, caches, and the two files holding the live attempt token (`.interview.env`, `.interview_state.json` — never copy them, keep them gitignored).

Intentional divergences to expect: `TASK.md` (stripped spec), `problem/BRIEF.md` (full narrative, not the 16-line brief), `problem/REQUIREMENTS.md` (rename of `REQUIREMENTS_AIE.md`), `problem/tests/test_public_core.py` (PARKOS_FIXTURE / PARKOS_BUILDER support), `candidate/*` (blank stub + Router), `.gitignore` (superset that also keeps `.venv/` ignored).

## Live proctored attempt (`~/Desktop/parkos-interview`)

The `parkos-interview` repo is also a LIVE attempt when `.interview_state.json` shows a
started attempt: platform gateway `parkos.stationed.net`, an `ATTEMPT_TOKEN` in
`.interview.env`, staged phases, and a real clock. Treat it as the candidate's live work,
not as the bench — never copy or commit `.interview.env` / `.interview_state.json`, and
`git show HEAD:<path>` still gives the pristine pre-attempt version for diffing.

Phase policy (RULES.md): stages 1–2 (Discover+Design, Engineering core) = AI coding tools
OFF; stage 3 = AI ON via `scaffold.model.ModelClient`; stage 4 (Defense) = AI OFF with the
tree frozen. The session runs on Zoom, screen-shared and recorded.

`./interview` (stdlib CLI) is the source of truth — always run `./interview status` for
phase, clock and policy before advising:

- `status` — phase, minutes remaining, AI policy, pack state, last public-test result.
- `test` — runs the public tests and rewrites `public_results.json` (the artifact the
  platform reads *and* the one it submits).
- `checkpoint [tag]` — `git add -A` (excluding `problem/`), commits, tags, posts the sha.
  Run it whenever work sits uncommitted mid-phase; otherwise HEAD stays at the scaffold and
  nothing of the candidate's is in history.
- `submit` — stage-4 end only. It calls checkpoint itself, re-runs the public tests, tars
  the whole tree minus `__pycache__`, `.pytest_cache`, `.interview_state.json`, plus
  `public_results.json`, then freezes the tree.
- `watch` — stage-4 auto-commit loop, every 5 minutes.

Pitfall: `public_results.json` is only as fresh as the last `./interview test`. A stale or
crashed run reads `passed 0, failed 0, exit_code 1, checks {}` — i.e. zero passing evidence
on the platform — while `pytest problem/tests/test_public_core.py` is fully green. Re-run
`./interview test` and confirm `status` says "N passing (last run)" before trusting it.

Also: `scaffold/`, `harness/`, `problem/` are read-only (only `candidate/` is Max's) and
hard-coding fixture ids or expected outputs is a critical fail.

## Concurrent edits

Max or another Hermes session edits and commits these repos mid-task — files were reset to stubs, moved into `holdout/`, and deleted while I worked. Re-check `git log` / `git status` and file mtimes before writing, and never restore files another session deliberately stripped without flagging it.

## Phase 3 gap

`problem/pack.json` lists phase_b_files (`TASK_B.md`, `docs/model_contract.md`, `fixtures/build_public.jsonl`, `tests/checks_build.py`, `tests/test_public_build.py`) that were never delivered locally: the AI/unstructured layer has no official fixture or checks. `scaffold/model.py`, `candidate/unstructured_handler.py` (stub) and main.py's Router are wired, so any Phase-3 work needs self-authored fixtures and checks built from `problem/REQUIREMENTS.md` + BRIEF's model-layer section.

Two observable consequences of that missing layer. `problem/docs/event_contract.md` lists `app.outage` (state `down|up`) but the structured handler's type table has no case for it, so it lands as `noop` + `invalid_event` — the contract promises an event the shipped code ignores. And with no model configured, a `booth.entry` or `driver.message` escalates with `untrusted_text` + `upstream_issue` and a full packet instead of disappearing, which is the behaviour to quote when asked how paper notes survive an outage.
