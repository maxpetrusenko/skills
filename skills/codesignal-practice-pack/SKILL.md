---
name: codesignal-practice-pack
description: Use for CodeSignal practice pack task authoring.
---

# CodeSignal Practice Pack Authoring

The pack lives at `/Users/maxpetrusenko/Desktop/anthropic-codesignal-practice`
(it is NOT a git repo). Each task is a directory `taskNN_<slug>/` with:

- `README.md` — task spec in progressive levels (`## Level 1`, `## Level 2`,
  ...), concrete requirements per level, a worked example, edge cases at the end.
- `solution.py` — what the learner edits. Either a stub returning an empty
  result with `# TODO: your code here` (matches the original CodeSignal level
  stubs), or a deliberately buggy implementation whose failures the tests
  surface (task06 pattern).
- `reference_solution.py` — the correct implementation, loaded when
  `PRACTICE_USE_REFERENCE=1`.
- `test_<task>.py` — pytest tests. The SAME test file targets BOTH files.
- Optional `api.py` / support modules for multi-file tasks.

The root `README.md` has an "Order" list that must be updated when adding a
task (note if the task ships extra files like `api.py`). pytest.ini:
`python_files = test_*.py`, `addopts = -q`.

## Test loader pattern

```python
import os, sys, importlib.util
from pathlib import Path

_TASK_DIR = str(Path(__file__).parent)
if _TASK_DIR not in sys.path:
    sys.path.insert(0, _TASK_DIR)   # required for `from api import ...`

def load_module():
    filename = "reference_solution.py" if os.getenv("PRACTICE_USE_REFERENCE") else "solution.py"
    path = Path(__file__).with_name(filename)
    spec = importlib.util.spec_from_file_location(f"{path.parent.name}_{filename}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

module = load_module()
```

## Authoring workflow

1. Read the source material FIRST — task brief, README, and any `images/`
   folder the user drops in. The user WILL verify that tests from reference
   images are all included; check coverage before claiming completion.
2. Extract ALL levels and test names from the source. For photo screenshots,
   OCR locally — vision-model descriptions of photos are often truncated:
   ```bash
   mkdir -p /tmp/t7ocr && cd <task>/images
   for f in *.webp; do base=$(echo "$f" | sed 's/ /_/g; s/(//g; s/)//g; s/\.webp$//')
     sips -s format png "$f" --out "/tmp/t7ocr/$base.png" >/dev/null 2>&1; done
   for f in /tmp/t7ocr/*.png; do echo "== $f =="; tesseract "$f" -; done
   ```
   Treat OCR as noisy: trust worked examples and test names that are
   internally consistent; re-derive ambiguous numbers from the traces.
   For EXACT code transcription (bug-fix fixtures), tesseract garbles dark-theme code —
   use macOS Vision OCR instead: `practice-pack-authoring` has
   `scripts/ocr_screenshot.swift` and `references/screenshot-to-code-ocr.md` (reads code
   + editor gutter line numbers).
3. Implement `reference_solution.py` FIRST, then write tests against it, then
   stub `solution.py`.
4. Verify BOTH modes and report exact counts:
   ```bash
   PRACTICE_USE_REFERENCE=1 pytest taskNN_*/   # must be all green
   pytest taskNN_*/                            # should fail until implemented
   PRACTICE_USE_REFERENCE=1 pytest             # full pack stays green
   ```
   Pre-existing failures in OTHER tasks' default mode are normal (their
   solution.py files are intentionally buggy) — confirm they are not yours.

## Trace-based simulator pattern

For multi-step engine/scheduling tasks, don't test plan outputs in isolation —
simulate the engine: build the view each step, call the plan, validate
budgets, apply preempt/prefill/decode, record a trace line
(`"1: preempt B | decode A | prefill C(2) | finished A"`), compare the full
trace to expected. Validation should reject: max_work exceeded, kv exceeded,
victim decoded same step, duplicate ids, chunked prefill in non-chunked
levels. Cap the loop (~60 steps) so a broken plan can't hang the suite.

## Pitfalls

- **String vs int level comparison**: if levels are passed as `"2"`,
  `if level != 2:` is always True (str != int). Compare `str(level) != "2"`.
- **Hand-computed traces are unreliable** — the author's trace predictions
  were wrong 5+ times in the KV task; the simulator was right every time. When
  a trace mismatches, correct the EXPECTED list from the simulator's output
  (after verifying the semantics), don't "fix" the implementation to match a
  hand-computed belief.
- **Missing plan field assignment**: a function may compute a list (e.g.
  evicted victims) and never assign it to the plan (`plan.preempt = ...`).
  Before returning, check every local list is written to the plan.
- **Same-step admission candidates must not decode**: after appending a
  candidate during admission, do not recompute the decode list from the final
  admitted list — it will include the just-prefilled request, which decodes
  only next step.
- **Optional tuple fields**: if a check() helper expects 5-tuples but tests
  pass 4-tuples (default priority), tolerate variable lengths instead of
  unpacking strictly.
- **Do not silently ship a partial task**: claiming "task done" when only one
  level was covered triggered a correction. If source images exist, read them
  before declaring coverage complete.

## References

- `references/kv-engine-scheduler-task.md` — the 5-level KV engine scheduler
  task (Levels 1/2/3a/3b/3c semantics, worked examples, trace conventions) as
  reconstructed from the source screenshots. Reuse for any LLM-scheduling
  drill.
