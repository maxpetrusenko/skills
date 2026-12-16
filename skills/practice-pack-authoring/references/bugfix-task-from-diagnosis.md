# Worked example — task08_trees (bug-fix task from screenshots + pasted diagnosis)

Source session: Max pasted a Claude Code conversation diagnosing 4 planted bugs in a
random-forest implementation ("the issue has bugs from the start"), plus 11 screenshots of
the buggy `trees.py`, its failing tests, and the CodeSignal challenge text. Ask: "add this
to task 8". Target: `~/Desktop/anthropic-codesignal-practice/task08_trees` (was
screenshots-only).

## The 2026-08-05 fidelity lesson

The FIRST attempt reconstructed the fixture from the conversation's code snippets and was
rejected by Max: "this doesnt seem like exact 1 to 1 problem". Why it was wrong:

- The conversation described a MODIFIED state, not the original: it claimed a uniq-based
  fallback block (`hi = uniq[i] + 1` with commented-out `split = ...` lines) and a formula
  `ent_left * ent_left` at line 210.
- The SCREENSHOTS (ground truth) showed: fallback = `np.nextafter(vmin, vmax,
  dtype=X.dtype)`, formula = `ent_left * ent_right` at line 209, and a 4th bug the
  conversation never named — `predict_single` routing `val < tree.split or
  tree.nans_go_left` (missing `np.isnan(val)`), sending EVERY sample left when
  nans_go_left=True.

Rule: the pasted diagnosis is the SOLUTION GUIDE; the screenshots are the CODE. Transcribe
the screenshots (see references/screenshot-to-code-ocr.md) and plant bugs per the
transcript.

## Real bug inventory (exact wrong → right, as shipped)

1. **score_split weighted-entropy formula (line 209):**
   `info_gain = ent_before - (ent_left * ent_right + (1 - w_left) * ent_right)`
   → `info_gain = ent_before - (w_left * ent_left + (1 - w_left) * ent_right)`
   (first term must be `w_left * ent_left`)
2. **Main-path split dtype (~line 293):** `split = rng.uniform(vmin, vmax)`
   → `split = values.dtype.type(rng.uniform(vmin, vmax))` (fixes test_small_features;
   the np.nextafter fallback already used `dtype=X.dtype` — only the main path was wrong)
3. **entropy zero-prob guard (line 185):** add `probs = probs[probs > 0]` after
   `probs = counts / len(Y)` — label gaps (classes {0,2}) → log2(0) → NaN → score_split's
   `assert ent_before > 0` crashes with "score_split should not be called with uniform
   labels" (the authentic traceback at trees.py:205).
4. **predict_single NaN routing (line 90):**
   `if val < tree.split or tree.nans_go_left:` →
   `if val < tree.split or (np.isnan(val) and tree.nans_go_left):`
   (predict_batch already did it right; predict_single disagreed with it).

## Discriminator-test techniques that worked

- **Runtime-recomputed expectation**: test_score_split_uses_weighted_entropy calls
  score_split, then recomputes the CORRECT info gain from the returned partition and
  asserts equality — seed-independent, catches the wrong formula no matter which split rng
  picked.
- **Direct dtype/validity asserts**: `np.asarray(sc.split).dtype == np.float16`, both
  partition sides non-empty.
- **Authentic crash as a test**: 4-class checkerboard with random label noise creates
  label gaps → buggy fit raises the exact AssertionError from the screenshots (100% of
  seeds); reference achieves 0.978–0.995. Accuracy tests on 2-class data did NOT
  discriminate (buggy ≈ reference 0.94) because the always-split tree recovers from bad
  split scores — use data that triggers the crash or a direct score test instead.
- **Narrative match**: with bugs 1–3 fixed (predict_single untouched), exactly 1 test
  fails (the NaN-routing test) — matches the session's "last fix" framing.

## Final task08 pack shape (deviates from the solution.py convention)

`trees.py` (original buggy code, line anchors matched: assert 205, formula 209,
score_split call 300, class Ensemble 308, assert m 333, def fit 341), `reference_trees.py`
(fixed), `tests/test_trees.py` (7 unittest tests, runnable via `python tests/test_trees.py`
per the challenge text OR pytest), `README.md` (the original challenge text transcribed
1-to-1), `SOLUTIONS.md` (wrong→right walkthrough + test→bug map), `conftest.py`,
`requirements.txt`, `VERSION.txt`, `main.sh`. Root README order list updated with the
deviations note.
Verified: reference 7/7 green; buggy 5 failed (every bug class caught) + 2 sanity passed;
bugs 1–3 fixed → 1 failure.

## Pitfalls hit while authoring

- The aux vision model summarized/failed intermittently; tesseract garbled dark-theme
  code; the reliable path was a Swift VNRecognizeTextRequest one-liner (scripts/
  ocr_screenshot.swift).
- Keep the task root on `sys.path` for `tests/` imports (conftest.py at task root + the
  test file inserts its parent's parent).
- Preserve dtype end-to-end: `fit`/`predict` must NOT `np.asarray(X, dtype=float)`.
- Verifying the intermediate bug state (1–3 fixed) overwrote solution.py — restore the
  original buggy file immediately (re-write from known-good content if clobbered).
