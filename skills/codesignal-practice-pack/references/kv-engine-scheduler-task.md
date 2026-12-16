# KV Engine Scheduler — 5-Level Task (task07)

Reconstructed from CodeSignal challenge screenshots (task "Filesystem with Unit
Tests", actually an LLM KV-engine scheduler) during task07 authoring, Aug 2026.
Original file layout seen in screenshots: `api.py`, `engine.py`,
`level1.py`/`level2.py`/`level3a.py`/`level3b.py`/`level3c.py`,
`tests/test_scheduler.py`, `main.sh`, `test.sh`, `pytest.ini`. Tests run per
level via `./test.sh 1|2|3a|3b|3c` or `./test.sh 3b test_name`.

## Domain model

- Prefill = process prompt (costs `prompt_len` work, done in parallel) and
  produces the FIRST output token. Decode = one output token, costs 1 work,
  sequential per request.
- A request: `waiting` -> `admitted` when its prefill is scheduled ->
  finished after producing `max_tokens` output tokens.
- `Request(id, prompt_len, max_tokens, priority, prefill_remaining, kv)`;
  `prefill_remaining` starts = `prompt_len`.
- `EngineView(step, max_work, kv_capacity, waiting, admitted)`; `waiting` is
  arrival order; `admitted` is admission order (last = most recently admitted).
- `StepPlan(preempt, decode, prefill)`; `PrefillOp(id, tokens)`.
- Peak KV usage of a request = `prompt_len + max_tokens - 1` (one slot per
  prefilled input token + one per decoded output token).
- On eviction: save already-generated output tokens — victim's
  `prefill_remaining` becomes `prompt_len + generated_tokens` (it re-prefills
  the prompt plus tokens it had generated), `kv = 0`, returns to waiting at
  its ORIGINAL arrival position, does not prefill or decode that step.
- A request that completes prefill in step N decodes starting step N+1
  (no same-step prefill+decode of a new admission).

## Level semantics (as implemented in reference_solution.py)

- **L1 Basic scheduling**: decode ALL admitted (order of view.admitted); then
  waiting prefills, arrival order, full prompt each, stop at first that
  doesn't fit max_work. No kv.
- **L2 Chunked prefill**: priority 1 = decodes (only admitted with
  prefill_remaining == 0), 2 = already-started prefills (admitted with
  remaining > 0, oldest first), 3 = waiting prefills chunked
  `min(remaining, budget)`. A partial prefill moves the request to admitted
  and it stays there ("partial prefill keeps it admitted the whole time").
  No kv.
- **L3a KV-aware admission**: decode all admitted; prefill oldest waiting,
  admit only if `sum(peaks of admitted) + peak(candidate) <= kv_capacity`;
  stop at first that doesn't fit (no skip-ahead). No chunking in L3.
  Worked example (max_work=10, kv=6): A(2,2)->peak 3, B(4,2)->peak 5,
  C(2,2)->peak 3. Trace: 0: prefill A(2); 1: decode A | finished A;
  2: prefill B(4); 3: decode B | finished B; 4: prefill C(2);
  5: decode C | finished C.
- **L3b Preemption**: while `sum(r.kv) + len(admitted) > kv_capacity`
  (each decode grows by 1 slot), pop MOST RECENTLY admitted into
  `plan.preempt`; decode survivors; then admit waiting prefills oldest first,
  stop at first that fails work or kv (`kv_used` includes decode growth).
  Victims in waiting are skipped via `if req.id in preempted: continue`.
  Worked example (max_work=10, kv=6): A(2/2), B(4/2), C(2/2).
  Trace: 0: prefill A(2), B(4); 1: preempt B | decode A | prefill C(2) |
  finished A; 2: decode C | finished C; 3: prefill B(5); 4: decode B |
  finished B. (B(5) = 4 prompt + 1 generated token.)
- **L3c Priority tiers**: larger priority = more urgent.
  Victim selection = lowest priority, ties by most recently admitted.
  Preemption for growth = like 3b but with that victim order.
  Admission order = highest priority first (stable sort by -priority so
  arrival order breaks ties), stop at first that can't be admitted.
  Preemption for admission = if candidate fits work but not memory, evict
  strictly-lower-priority victims (victim order) until it fits, but ONLY if
  evicting EVERY strictly-lower request would suffice; otherwise evict no one
  and stop admitting. Each eviction frees `victim.kv + 1` (its slots plus the
  slot its decode would have grown into) and refunds 1 work unit; a victim
  never decodes the same step (plan with same id in preempt and decode is
  rejected by the engine). Append to plan.preempt in eviction order.
  Worked example (max_work=10, kv=6): LOW(prio 0), MID(1), HI(2), all
  prompt 2 / max 3; HI arrives step 2. Trace: 0: prefill MID(2), LOW(2);
  1: decode MID, LOW; 2: preempt LOW | decode MID | prefill HI(2) |
  finished MID; 3: decode HI; 4: decode HI | finished HI; 5: prefill LOW(4);
  6: decode LOW | finished LOW.

## Test names seen in source screenshots

L1: test_readme, test_exact_budget, test_head_of_line, test_instant_finish,
test_decode_pressure, test_staggered_idle. L2: test_readme (W 2/4, X 13/2,
Y 3/2 with max_work=8: `0: prefill W(2), X(6)`; `1: decode W | prefill X(7)`;
`2: decode W, X | prefill Y(3) | finished X`; `3: decode W, Y | finished W, Y`),
test_partial_holds_slot. L3b: test_varied. Engine raises `SchedulingError`
with messages like `max_work exceeded: {total_tokens} > {self.max_work}`;
tests capture candidate stdout and use `R(id, arrival, prompt_len,
max_tokens, priority)` + `expected` trace lists.

## Two classic L3b bugs (also good gotcha material)

1. `admitted.pop` without parens — bound method; `victim.id` raises
   `'builtin_function_or_method' object has no attribute 'id'`.
2. Recomputing `plan.decode`/`work_used` from `view.admitted` after
   preemption re-admits the victim; build decode from the pruned list only.
