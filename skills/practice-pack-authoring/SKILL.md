---
name: practice-pack-authoring
description: Use when authoring or drilling Max's coding practice packs. Add a task, add a fixture+expected pair, or solve a rep against the pack's own checks.
---

# Practice / Benchmark Pack Authoring

Use when Max pastes a solved challenge (often from a chat with an AI or judge) and wants it extracted into one of his local drill packs — e.g. "extract this task in task 7 (readme + tests)", "add task N", "make this a level", "add readme + tests". Also use when he points at one of his drill repos and asks whether a model can solve it, or asks for another rep (see "Drilling an existing pack" below).

## Step 0 — Locate the pack first (don't assume)

Max keeps several task packs with DIFFERENT formats:

- `~/Desktop/anthropic-codesignal-practice` — CodeSignal-style drills. Tasks are `taskNN_<name>/` containing `README.md`, `solution.py`, `reference_solution.py`, `test_*.py`. Full format detail: references/anthropic-codesignal-practice.md
- `~/Desktop/Projects/harness-bench/tasks` — harness-style tasks `NN-<name>/` with `task.json`, `oracle.sh`, `verify.sh` (different shape; read its README before touching)
- `~/Desktop/parkos-practice` — self-graded fixture pack: `scaffold/` (events, ledger, decisions, context, tools) + `candidate/main.py:build(ctx)` + `problem/fixtures/*.jsonl` with `problem/fixtures/public_expected/*.json` and `problem/tests/checks_core.py`. Adding a task here means a NEW fixture + expected pair, never a README. Contract, traps and the variant recipe: references/reconciliation-core-drill.md

If the target pack isn't obvious, find it via `ls -lat` on recently modified dirs or `find` for `task*/level*` directories — do not guess the location.

## Step 1 — Study the newest existing task before writing anything

Read the most recently added task in the pack and mirror it exactly:
- File names, the loader/env-var toggle pattern
- README structure (terse, progressive `## Level N` sections, worked example with concrete numbers, edge cases)
- Test conventions and how pytest is configured (pytest.ini)

## Step 2 — Build the task

Standard shape (CodeSignal pack):
1. `README.md` — task title, API/inputs, progressive levels, a concrete worked example, edge cases, run commands.
2. `solution.py` — the candidate-editable file. For bug-fix storyline tasks: ship the submitted/buggy version verbatim so tests fail until fixed (pack convention, see task06/07).
3. `reference_solution.py` — the clean correct implementation. `PRACTICE_USE_REFERENCE=1` selects it.
4. `test_*.py` — pytest tests that load solution.py by default, reference with the env var. BOTH must pass against reference.
5. Shared API modules (e.g. `api.py`) used by solution/reference need the task dir on `sys.path` inside the test — `importlib spec_from_file_location` does NOT add the dir automatically. Copy the loader from templates/test_loader.py.
6. Update the pack root README's task-order list.

### Bug-fix tasks authored from a pasted diagnosis conversation

When Max pastes an agent session that diagnosed planted bugs ("issue has bugs from the
start") and says "add this to task N", build the pack FROM THE SCREENSHOTS — they are the
original code — and treat the diagnosis conversation as the SOLUTION GUIDE, not the source
(worked example: `references/bugfix-task-from-diagnosis.md`, task08_trees):

1. Transcribe the screenshots FIRST (they are ground truth; the pasted conversation may
   describe a MODIFIED state — task08's session described a uniq-based fallback that never
   shipped; the screenshots showed np.nextafter + a predict_single NaN-routing bug, and the
   formula was `ent_left * ent_right` at line 209, not the conversation's `ent_left *
   ent_left`). Reconstructing from conversation snippets alone produced a fixture Max
   rejected ("this doesnt seem like exact 1 to 1 problem"). Use
   `scripts/ocr_screenshot.swift` (macOS Vision OCR — reads code AND editor gutter line
   numbers; tesseract garbles code). Full workflow: `references/screenshot-to-code-ocr.md`.
2. Pin line anchors from tracebacks visible in the screenshots (e.g. `trees.py:205` =
   score_split assert, `:300` = score_split call) and pad/trim the fixture so those exact
   line numbers land — the solver will see the same traceback.
3. Extract the exact buggy lines AND the corrected lines. Plant the
   buggy variants verbatim in `solution.py`; `reference_solution.py` = the same file with
   only the fixes applied. Keep the two files byte-identical except the planted bugs
   (tempting "improvements" to the reference change the failure set and invalidate tests).
2. Write discriminator tests, not hardcoded-expectation tests:
   - Recompute the correct value at runtime (e.g. expected info gain = the true formula
     evaluated at the split the function returned) so the test is seed-independent and
     catches the wrong formula.
   - Assert dtypes/validity directly: `np.asarray(split).dtype == np.float16`,
     `values.min() < split < values.max()`, both partition sides non-empty.
   - For accuracy tests, MEASURE reference vs buggy across configs and pick one with a
     clean gap, then set the threshold between (task08: ref 0.910 vs buggy 0.495 at
     max_depth=10, n_trees=12 → assert ≥ 0.85).
3. Match the conversation's narrative: with bugs 1..N-1 fixed, the failure count should
   equal the number the conversation reported remaining (task08: fixing bugs 1–3 left
   exactly the 2 fallback failures). Verify via the /tmp copy-patch-run-restore pattern.
4. Preserve dtype end-to-end: if the task tests float16 preservation, `fit`/`predict`
   must NOT `np.asarray(X, dtype=float)` — that silently destroys the dtype under test
   (caught mid-task08; both solution and reference must keep `np.asarray(X)`).
5. Ship `SOLUTIONS.md` with the wrong→right walkthrough (the pasted diagnosis IS the
   solution doc — include a test→bug-class map) plus the supporting files seen in the
   source screenshots (`conftest.py`, `requirements.txt`, `VERSION.txt`, `main.sh`).

## Step 3 — Verify BOTH modes (non-negotiable)

```bash
cd <pack-root> && source .venv/bin/activate
PRACTICE_USE_REFERENCE=1 python -m pytest <task_dir>/   # must be all green
python -m pytest <task_dir>/                            # fails ONLY on intended gaps/bugs
PRACTICE_USE_REFERENCE=1 python -m pytest               # full pack stays green
```

Also verify each planted bug is caught INDEPENDENTLY — patch one bug, run, restore, then the next — so the first error doesn't mask the rest.

## Drilling an existing pack (the solving side)

When Max points at one of his drill repos and asks whether a model can solve it, or asks for
another rep, the deliverable is the implemented candidate plus the checks' own output — never a
plan or a walkthrough of what you would write:

```bash
cd <pack> && source .venv/bin/activate
python -m pytest -q                                                    # public rows
PARKOS_FIXTURE=variant_1 python -m pytest problem/tests/test_public_core.py -q
python -m harness.run_public                                           # table + public_results.json
python -m harness.runner problem/fixtures/core_public.jsonl            # every decision + final ledger
```

- The pytest rows are a SUBSET of the graded checks. Call the harness's own check function
directly over a runner result (`run_core_checks(result, expected)`) to see every row, then report
the full list with per-row pass/fail — the unasserted rows are exactly what the hidden holdout
reads, so a green pytest run is not evidence the exercise is solved.
- To prove the unasserted rows, author a NEW `fixtures/<name>.jsonl` +
`fixtures/public_expected/<name>.json` pair (this is the pack's task shape). Derive the expected
file from the WRITTEN RULES in the brief, not from your implementation's output — expected
copied from your own run only proves self-consistency, and a row that then fails is the signal
you want.
- Report the result as a row table plus the two or three judgment calls you made where the rules
were silent; never "all green" without the counts and the fixture names behind them.
- A pack can be assembled into a BENCH for grading models (`BENCH.md`, `harness/score.py`, a
`reference_solution/`, a hidden `problem/fixtures/holdout/`). `harness/score.py`'s FIXTURES table
is then the authority for which fixtures exist, which are solver-visible, and where the expected
files live — the holdout moves OUT of `public_expected/`. Score the answer key by importing it
(`from reference_solution.structured_reconciler import StructuredReconciler`) in a throwaway
script, never by dropping it into `candidate/`: the stub must stay blank between attempts, and
anything you leave in `candidate/` silently becomes the next attempt's starting point.
- Max will ask you to make the derived pack a 1:1 copy of the source exercise repo it came from
("check again we completed copying 1:1 from the original exercise"). Prove it with hashes, not
file counts: `scripts/compare_repos_1to1.py <source> <pack>` prints MISSING / DIFFERS / EXTRA,
and each line then gets classified as intentional (rename with identical md5, stripped proctoring
wording, bench extra, deliberately blanked stub) or a real gap. Never copy token/credential files
(`.interview.env`, `.interview_state.json`) — grep the source tree for the token pattern first and
add those paths to the pack's `.gitignore` instead.

## Pitfalls

- Tests import solution.py by default: if solution.py is intentionally buggy, assert the failure set is exactly the intended tests (e.g. the level-N preemption tests), not everything.
- Dataclass field ordering in shared API types: non-default fields (kv_capacity, max_work) must come before fields with defaults.
- Whole-plan assertions work when plan/op types are dataclasses (`plan == StepPlan(...)`).
- Multi-file tasks: `sys.path.insert(0, task_dir)` must run BEFORE `from api import ...` in the test module.
- Test resumed-request semantics via `prefill_remaining`, not `prompt_len`.
- Verification safety: NEVER bundle destructive cleanup (`rm /tmp/...`) into the same command as verification — the CLI approval gate blocks compound commands containing destructive ops when no user is present. Keep verification commands read-only; leave temp backups in /tmp (harmless) or clean up in a separate call.
- Variant testing (e.g. bug-2-only): copy the file to /tmp, patch, run, restore with `cp` — keep the original safe and diff-confirm the restore.
- Screenshot transcription: aux vision models summarize instead of transcribing code —
  do NOT reconstruct the fixture from the pasted conversation's snippets alone (that was
  the 2026-08-05 task08 rejection: the conversation described a modified state). The
  screenshots are the source of truth: transcribe them with `scripts/ocr_screenshot.swift`
  (macOS Vision OCR, accurate level, usesLanguageCorrection=false) which reads code AND
  the editor gutter line numbers; tesseract garbles dark-theme code. If vision_analyze
  fails on webp, convert first with `sips -s format png <file>.webp --out /tmp/<file>.png`
  and retry. Crop+zoom (PIL, 2.5–3x LANCZOS) a region for a single line when OCR or the
  vision model misses it. Details: references/screenshot-to-code-ocr.md.
- Supporting files in screenshots (conftest.py, requirements.txt, VERSION.txt, main.sh)
  are part of the upstream repo layout — include minimal versions so the task dir mirrors
  the source material, but keep them trivial (no hidden logic).
- **Another session may restructure the pack while you are working in it.** A stub you just
  implemented gets blanked, or `reference_solution/`, `BENCH.md`, `harness/score.py`, a `holdout/`
  dir appears — Max works these packs in parallel. Before acting on context from earlier in the
  session, re-read `git log -1` (the commit message is the fastest statement of intent),
  `git status --short`, and the mtimes of the files you touched. Never "restore" your version over
  a deliberate reset or re-add files another session removed on purpose; report the divergence and
  continue from the current tree.
