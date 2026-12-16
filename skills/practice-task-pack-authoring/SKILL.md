---
name: practice-task-pack-authoring
description: Author CodeSignal-style coding practice pack tasks.
---

# Practice Task Pack Authoring

Build or extend progressive coding-practice tasks like Max's pack at
`~/Desktop/anthropic-codesignal-practice` (tasks `01-…`, currently up to `07`).
Each task is a mini CodeSignal problem with levels, worked examples, and tests
that fail until the learner implements each level.

## Pack conventions (learned from the existing pack)

- Task dir: `taskNN_snake_case_name/` with `README.md`, `solution.py`
  (editable skeleton — stubs or intentionally-buggy), `reference_solution.py`
  (clean), `test_*.py`. Task 07 deviates: per-level files `level1.py … level3c.py`
  plus `SOLUTIONS.md`; note deviations in the root pack README.
- Tests load `solution.py` by default and `reference_solution.py` when
  `PRACTICE_USE_REFERENCE=1` is set (module-level `load_class` / `load_plan_step`
  helper using `importlib.util.spec_from_file_location`; the task dir must be
  on `sys.path` for sibling `api.py` imports).
- `pytest.ini` sets `python_files = test_*.py`; run pytest from the pack root with
  the pack venv: `./.venv/bin/pytest` (system python3 has no pytest; the pack root
  has its own `.venv`).
- Default tests target the learner file, so they MUST fail until implemented.
  Reference mode MUST be fully green: `PRACTICE_USE_REFERENCE=1 pytest` → all pass.

## Deliverable shape the user expects

When asked to "extract/add this task", produce the whole package, not a stub:

1. **Tasks to finish** — `solution.py` or per-level files (`level1.py …`) with
   `plan_step` stubs + a docstring pointing at the README level.
2. **Tests** — a test file with a `check()` engine simulator and named tests
   per level (mirror image/README test names when reconstructing).
3. **Solutions doc** — `SOLUTIONS.md`: full reference code per level plus a
   walkthrough (algorithm, key points, traps). Keep the code blocks logically
   identical to `reference_solution.py`.
4. **README.md** — level-by-level spec with worked examples, edge cases, run
   instructions.

## Workflow

1. Inspect the pack: read root README + one existing task fully (all four
   files) to absorb conventions before writing anything.
2. Gather source material: pasted solution code, challenge text, and ANY
   artifacts in the task dir (see `references/reconstruct-from-screenshots.md`
   for OCR of image folders).
3. Build shared `api.py` types first (match the source challenge's field names
   and semantics — e.g. `Request(id, prompt_len, max_tokens, priority,
   prefill_remaining, kv)`).
4. Write the reference implementation, then the stubs, then the tests with a
   trace-based simulator.
5. Verify BOTH modes: reference green, learner file failing on the right tests.
   Verify the solutions doc matches the reference logic
   (`scripts/verify_doc_matches_reference.py`).
6. Update the pack root README (order list + deviations note).

## Verification checklist

- `PRACTICE_USE_REFERENCE=1 pytest taskNN/` → all pass.
- `pytest taskNN/` → learner file fails (all levels unimplemented/buggy).
- `PRACTICE_USE_REFERENCE=1 pytest` (whole pack) → still green; any other
  task failures are pre-existing, confirm before blaming your change.
- Solutions doc logic == reference (AST-normalized comparison).

## Reviewing a user's solution attempt ("does this work for level X?")

When Max pastes a solution and asks whether it satisfies a level, do NOT review
by eye — run his exact code against the real harness:

1. Locate the task with search_files on distinctive identifiers
   (`prefill_remaining`, `view_order`, `load_plan_step`); read the README level
   spec, the tests, and the reference solution so the verdict is grounded in
   the harness, not intuition.
2. Write his code VERBATIM to a temp module in the task dir (`_user_attempt.py`)
   — verbatim, bugs included; fixing them silently invalidates the review.
3. Runner: import the test module, monkeypatch its loader to return his function
   (`t.load_plan_step = lambda level: mod.plan_step`), call each named test,
   print PASS/FAIL. Catch robustly: bare asserts can have an EMPTY str() —
   `msg.splitlines()[0] if msg else type(e).__name__`.
4. For tests with bare asserts (no got/want message), add a direct-view
   diagnostic: construct the EngineView from the test, print his plan vs the
   expected plan (`plan.preempt/decode/prefill`) — the gap IS the diagnosis.
5. Delete the temp files when done. Then, if the learner file was a TODO stub
   (never clobber a user draft), drop in a correct implementation and confirm
   the level's tests go green before reporting.

Pitfalls:
- The test file's `req()` helper defaults `prefill_remaining=prompt_len` even
  for ADMITTED requests in direct-view tests — not engine-realistic (the engine
  sets it to 0 on admission). Factor that in when reasoning about memory.
- A solution can PASS a test by accident (wrong accounting canceling out) —
  verify the accounting, not just the trace.

## Pitfalls

- **Check for supplementary artifacts BEFORE claiming completeness.** The user
  will drop an `images/` folder into the task dir and ask "did you add all the
  tests from the images?" — search for image files first, OCR them, and diff
  test names/levels against what you built.
- **OCR of photos is noisy.** Extract structure (file tree, level titles,
  test names, worked examples, error messages), not exact code. When a detail
  is ambiguous (exact `R()` signatures, step counts), choose the interpretation
  consistent with the visible worked examples and SAY SO in your reply.
- **Expected traces are often wrong by one step** (finish timing, requests
  that complete same-step). Let the simulator's actual trace correct your
  expectations; verify each correction by hand once.
- **Multi-phase plan bugs are subtle**: forgetting to write a field back to
  the plan (`plan.preempt = preempted`), recomputing from stale `view.admitted`
  after pruning, decode lists including requests admitted via prefill in the
  same step. Validate "victim never decodes same step" and "prefilled-this-step
  never decodes this step".
- Level/string comparison bugs: compare `str(level) != "2"`, not `level != 2`,
  when level arrives as a string.
- Don't use `sed` for multi-file edits from this class of work — use `patch`
  (replace_all) to avoid command blocks.

## Support files

- `references/reconstruct-from-screenshots.md` — OCR pipeline (sips webp→png +
  tesseract), what to extract, and the trace-based engine simulator pattern.
- `references/task07-kv-engine-scheduler.md` — task07 semantic model (engine
  lifecycle, Level 3c spec, reference shape) plus the classic bugs in Max's
  attempts (peak-vs-current memory, prefill_remaining/kv conflation, freed per
  eviction = kv+1, PrefillOp-vs-tuple crash, missing growth preemption, etc.).
- `scripts/verify_doc_matches_reference.py` — AST-normalized check that a
  markdown doc's ```python blocks match a reference `.py` (ignores docstrings,
  annotations, arg names).
