# Reconstructing tasks from screenshots + trace-based simulators

## OCR pipeline for photo/screenshot source material

When the user drops an `images/` folder (photos of a challenge UI) and expects
the task + tests reconstructed from them:

```bash
# 1. Convert webp (or any format) to png for tesseract
mkdir -p /tmp/t7ocr && cd /path/to/task/images
for f in *.webp; do
  base=$(echo "$f" | sed 's/ /_/g; s/(//g; s/)//g; s/\.webp$//')
  sips -s format png "$f" --out "/tmp/t7ocr/$base.png" >/dev/null 2>&1
done

# 2. OCR each, strip blank lines
tesseract /tmp/t7ocr/preview.png - 2>/dev/null | sed '/^\s*$/d'
# psm 4 helps on UI screenshots; upscale first for small text:
#   sips -Z 2400 in.png --out in_big.png
```

Notes:
- tesseract + PIL + `sips -s format png` are available on Max's Mac
  (`/opt/homebrew/bin/tesseract`).
- Vision-model analysis of photos returns truncated prose; OCR gives raw text.
- **Extract structure, not exact code**: task title, level titles and their
  rule lists, worked examples (request tables + step traces), test names
  (e.g. `test_decode_pressure`, `test_staggered_idle`, `test_partial_holds_slot`),
  the file tree (reveals per-level files: `level1.py … level3c.py`), and
  engine validation messages (e.g. `max_work exceeded: {total} > {max}`).
- Photos are noisy: treat exact numbers/signatures as hypotheses. Choose the
  interpretation consistent with the visible worked examples, verify by
  running your simulator, and tell the user which details were reconstructed.

## Trace-based engine simulator pattern

For scheduling/state-machine tasks, tests should SIMULATE the engine instead
of just unit-testing the plan function. Sketch:

```python
def check(level, max_work, kv_capacity, requests, expected, max_steps=60):
    fn = load_plan_step(level)          # per-level loader (see SKILL.md)
    pending = sorted([(arr, Request(...)) for rid, arr, pl, mt, prio in requests],
                     key=lambda x: x[0])
    waiting, admitted, trace = [], [], []
    generated = {}                      # output tokens produced so far
    remaining_decodes = {}              # max_tokens - generated
    step = 0
    while pending or waiting or admitted:
        if step > max_steps: raise AssertionError("did not finish")
        # arrivals; idle steps emit "N:"
        ...
        plan = fn(EngineView(step=step, max_work=..., kv_capacity=...,
                             waiting=tuple(waiting), admitted=tuple(admitted)))
        # VALIDATE (mirror the engine's errors):
        #  - work = len(decode) + sum(prefill tokens) <= max_work
        #  - no preempt id also decoded this step
        #  - prefill targets exist, tokens <= prefill_remaining
        #  - chunked prefill (tokens < remaining) only allowed in chunked levels
        # APPLY:
        #  - preempt: kv=0; prefill_remaining = prompt_len + generated;
        #    return to waiting at ORIGINAL arrival position (sort by arrival_pos)
        #  - prefill: kv += tokens; move waiting->admitted on ANY prefill op;
        #    on completion, generated = 1 (prefill emits first token),
        #    remaining_decodes = max_tokens - generated
        #  - decode: kv += 1; generated += 1; remaining_decodes -= 1;
        #    finished when <= 0 (remove after the step)
        # TRACE: "N: preempt X | decode A, B | prefill C(2) | finished D"
        ...
    assert trace == expected
```

Key engine semantics that make traces correct (from the KV-scheduler task):

- Prefill produces the **first** output token; a request finishes after
  `max_tokens` tokens, so decodes after prefill = `max_tokens - 1`.
- Peak KV usage = `prompt_len + max_tokens - 1` (conservative admission bound).
- A preempted victim returns to waiting with
  `prefill_remaining = prompt_len + generated_tokens` (it must re-prefill the
  prompt plus already-generated tokens) and does NOT prefill/decode that step.
- `admitted` list order = admission order; "most recently admitted" = last
  element; LIFO eviction pops from the end.
- A request that completes prefill in step N decodes at step N+1, never the
  same step.
- Finished requests' KV is reclaimed after the step, so admission checks in
  later steps don't see them.

## Verify by running, not by reasoning

Expected traces are frequently wrong by one step (same-step finishes, victims
still holding slots during the step they exit). Write your best guess, run the
simulator, and let the actual trace correct the expectation — then hand-verify
each correction once. Treat simulator output as ground truth once the budget
and no-double-schedule validations pass.
