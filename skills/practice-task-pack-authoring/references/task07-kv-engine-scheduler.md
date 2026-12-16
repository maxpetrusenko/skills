# Task 07 — KV Engine Scheduler (levels 1 … 3c)

Location: `~/Desktop/anthropic-codesignal-practice/task07_kv_engine_scheduler/`
Run: `./.venv/bin/pytest task07_kv_engine_scheduler/` (pack venv).
Spec: README.md levels; reference: `reference_solution.py` + SOLUTIONS.md.

## API (api.py)

- `Request(id, prompt_len, max_tokens=1, priority=0, prefill_remaining=None, kv=0)` —
  `__post_init__` defaults `prefill_remaining` to `prompt_len`.
- `PrefillOp(id, tokens)`; `StepPlan(preempt: List[str], decode: List[str], prefill: List[PrefillOp])`.
- `EngineView(step, max_work, kv_capacity, waiting: Tuple, admitted: Tuple)` —
  `waiting` is arrival order, `admitted` is admission order (last = most recently admitted).
- `priority`: larger = more urgent. KV slots: one per prefilled input token + one per decoded output token.

## Engine lifecycle (what the harness actually does — test_kv_engine_scheduler.py)

- A request leaves `waiting` and enters `admitted` ONLY when a PrefillOp brings its
  `prefill_remaining` to 0 (lines ~123-142). So admitted requests always have
  `prefill_remaining == 0` in a real engine view.
- Prefill completion: `kv += op.tokens`, `generated = 1` (first output token).
- Each decode: `kv += 1`, `generated += 1`; finishes when remaining decodes hit 0 and is
  dropped from `admitted` (its kv is reclaimed).
- Preemption: engine discards the victim's kv (`v.kv = 0`) and sets
  `v.prefill_remaining = prompt_len + generated` (saved tokens count toward re-prefill),
  then returns the victim to `waiting` at its ORIGINAL arrival position.
- Harness validation that rejects plans: duplicate preempt/decode ids; `preempt ∩ decode`
  (a victim must not decode the same step); decode/preempt of non-admitted requests;
  `work = len(decode) + sum(prefill tokens) > max_work`; for level != 2, prefill must be
  the FULL `prefill_remaining` (no chunking); end-of-step `sum(r.kv) <= kv_capacity`.
- Memory model: CURRENT usage = `sum(r.kv)` — not peak. Each decode scheduled this step
  reserves 1 more slot per admitted request.

## Level 3c spec (README:164-202)

1. Victim selection: lowest priority; ties by most recently admitted (later index in the
   admission-ordered list).
2. Preemption for growth: while `sum(kv) + len(admitted) > kv_capacity`, preempt victims
   in that order — BEFORE decoding.
3. Decodes: all remaining admitted, in admission order.
4. Admission: stable sort of `waiting` by `-priority` (arrival order breaks ties); STOP at
   the first candidate that can't be admitted.
5. Preemption for admission: if work fits but memory doesn't, evict strictly-lower-priority
   victims (lowest first) until it fits — but ONLY if evicting ALL of them would suffice
   (all-or-nothing: check `kv_used - lower_kv + prefill > kv_capacity → break` BEFORE
   evicting anyone). Each eviction: remove victim from `plan.decode`, `kv_used -= victim.kv + 1`,
   `work_used -= 1` (refund its decode work). Append to `plan.preempt` in EVICTION order.

## Reference shape (reference_solution.py `plan_level3c`)

- `admitted = list(view.admitted)`; growth-preemption loop with `_select_victim_index`
  (min priority, `candidates[-1]` for the recency tiebreak).
- `plan.decode = [r.id for r in admitted]`; `work_used = len(decode)`;
  `kv_used = sum(r.kv) + len(decode)`.
- `for candidate in sorted(view.waiting, key=lambda r: -r.priority):` skip if already
  preempted; `break` on work overflow; on kv overflow run the all-or-nothing check then the
  evict loop; then `PrefillOp(id, candidate.prefill_remaining)`, `work_used += prefill`,
  `kv_used += prefill`.

## Classic bugs seen in Max's attempts (each verified against the harness)

1. **Stateful `step()` instead of stateless `plan_step(view)`** — the harness owns all state;
   the planner must be pure per-step and return `StepPlan(preempt/decode/prefill)`, never a
   dict of strings.
2. **Conflating `kv` (slots held) with `prefill_remaining` (work remaining)** — e.g.
   `prefill_remaining += 1` per decode to track KV growth. Consequences: finished requests
   are never removed (removal keeps `prefill_remaining > 0` forever), and preempted requests
   stall (their `decode_remaining` gets zeroed and never restored).
3. **Peak-based memory** (`prompt_len + max_tokens`) instead of current `kv` — that is Level 3a
   logic; 3b/3c switched to current usage.
4. **Freed-per-eviction is `victim.kv + 1`** (its slots + the ONE slot its decode would have
   grown into) — NOT `kv + decode_remaining + 1` (invents memory, stops evicting too early)
   and NOT `1` (ignores the victim's actual kv, evicts too many).
5. **`plan.prefill` must be PrefillOp objects** — tuples `(id, tokens)` crash the harness with
   `AttributeError: 'tuple' object has no attribute 'id'/'tokens'`.
6. **Missing preemption-for-growth** — only evicting during admission fails
   test_l3c_lowest_priority_victim (got `[] ['HI','LOW','MID']` vs `['LOW','MID'] ['HI']`).
7. **No `max_work` check** — harness asserts `work <= view.max_work`.
8. **Re-prefill size must be `candidate.prefill_remaining`** (for a preempted victim that is
   `prompt_len + generated`), never bare `prompt_len` — the harness asserts
   `op.tokens == target.prefill_remaining` for level != 2.
9. **Tie-break admission by `r.id` string** instead of a stable `-priority` sort over the
   arrival-ordered `waiting`.
10. **Admission must STOP at the first non-admittable candidate** — no skipping ahead to a
    lower-priority request that happens to fit.
11. **Remove victims from the local `admitted` list as they're evicted** — otherwise later
    candidates double-evict and accounting goes stale.
12. A solution can PASS a test by accident (wrong accounting canceling out) —
    test_l3c_eviction_not_sufficient passed for the wrong reasons; always verify the
    accounting, not just the trace.

## Test-harness quirks

- `load_plan_step(level)` loads `level{level}.py` (or `reference_solution.py` when
  `PRACTICE_USE_REFERENCE=1`); expects `module.plan_step`.
- The test file's `req()` helper defaults `prefill_remaining=prompt_len` even for ADMITTED
  requests in direct-view tests — not engine-realistic (engine sets it to 0 on admission).
- Several tests use bare asserts (no got/want message) — build direct-view diagnostics
  (construct the EngineView, print `plan.preempt/decode/prefill` vs expected) to see the gap.
- `check()` traces: `"N: preempt X | decode Y | prefill Z(k) | finished W"` — order in
  `plan.preempt` matters (it's joined into the trace).
