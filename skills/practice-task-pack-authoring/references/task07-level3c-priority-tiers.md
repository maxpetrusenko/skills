# task07 Level 3c – Priority tiers (KV Engine Scheduler)

Reconstructed from user photos of the pack README (OCR via `scripts/ocr_vision.swift`)
when `~/Desktop` was TCC-blocked. Full `plan_step` verified against the README
worked example (LOW/MID/HI, `max_work=10`, `kv_capacity=6`).

## api.py types (task07 shared module)

- `Request(id, prompt_len, max_tokens, priority, prefill_remaining, kv)`
- `PrefillOp(id, tokens)`
- `StepPlan(preempt, decode, prefill)` — list fields with `field(default_factory=list)`
- `EngineView(step, max_work, kv_capacity, waiting, admitted)` — `waiting` in
  arrival order; `admitted` in admission order (last = most recently admitted)

## Level 3c rules (priority tiers)

Larger `priority` number = more urgent. Builds on Level 3b eviction.

1. **Victim selection**: lowest priority first; ties → most recently admitted (LIFO).
2. **Preemption for growth** (before decoding): if `sum(r.kv) + len(admitted) >
   kv_capacity` (each decode grows +1 slot, memory held through the step), evict
   victims in victim order until the remaining admitted can all decode.
3. **Decodes**: remaining admitted, in `view.admitted` order. Victims never decode —
   a plan that both preempts and decodes the same request is rejected.
4. **Admission order**: stable sort of `waiting` by descending priority (arrival
   order breaks ties). Stop at the first candidate that doesn't fit the work budget.
   Only a memory shortfall triggers eviction.
5. **Preemption for admission**: candidate fits work budget but not memory → evict
   admitted requests of strictly lower priority (victim order) as needed. If even
   evicting every strictly-lower-priority request wouldn't suffice, evict NO ONE
   and stop admitting. Each eviction frees `kv + 1` slots (its slots + the decode
   slot it would have grown into) and refunds 1 unit of work budget.
6. Append to `plan.preempt` in eviction order.

Memory semantics: held for the duration of the step; a request that finishes this
step still occupies (and grows) its slots during the step, reclaimed afterwards.

## Worked example (`max_work=10`, `kv_capacity=6`)

LOW (prompt 2, max_tokens 3, priority 0), MID (2, 3, 1), HI (2, 3, 2); HI arrives step 2.

- Step 0: prefill MID(2), LOW(2) — priority wins over queue order.
- Step 1: decode MID, LOW.
- Step 2: HI evicts LOW only (suffices; MID keeps its slot even though lower
  priority). decode MID | prefill HI(2). → `preempt=[LOW], decode=[MID], prefill=[HI(2)]`
- Steps 3-6: MID and HI finish; LOW re-enters waiting with `prefill_remaining=4`
  (= kv 3 + 1), re-prefills and finishes.

## Verified implementation

```python
from api import EngineView, PrefillOp, StepPlan


def plan_step(view: EngineView) -> StepPlan:
    """See "Level 3c - Priority tiers" in the README."""
    plan = StepPlan()
    capacity = view.kv_capacity

    # Admission order; last = most recently admitted (LIFO tiebreak).
    admitted = list(view.admitted)

    def used_slots(rs):
        return sum(r.kv for r in rs)

    def victim_order(rs):
        """Lowest priority first; ties broken by most recently admitted."""
        return sorted(rs, key=lambda r: (r.priority, -admitted.index(r)))

    # --- 1. Preemption for growth (before decoding) -------------------------
    # Every admitted request must fit its decode (+1 slot) during the step.
    while admitted and used_slots(admitted) + len(admitted) > capacity:
        victim = victim_order(admitted)[0]
        admitted.remove(victim)
        plan.preempt.append(victim.id)

    # --- 2. Decodes: remaining admitted, in view.admitted order -------------
    decodes = list(admitted)
    work_used = len(decodes)  # each decode = 1 unit

    # --- 3. Admission: highest priority first -------------------------------
    # Stable sort by descending priority -> ties keep arrival order.
    for cand in sorted(view.waiting, key=lambda r: r.priority, reverse=True):
        remaining = view.max_work - work_used
        if remaining <= 0:
            break
        chunk = min(cand.prefill_remaining, remaining)
        # Memory held during the step: current kv + decode growth + prefills so far.
        current = used_slots(admitted) + len(decodes) + sum(p.tokens for p in plan.prefill)

        if current + chunk <= capacity:
            plan.prefill.append(PrefillOp(id=cand.id, tokens=chunk))
            work_used += chunk
            continue

        # Memory shortfall -> evict strictly-lower-priority requests, victim order.
        evictable = victim_order([r for r in admitted if r.priority < cand.priority])
        freeable = sum(r.kv + 1 for r in evictable)  # kv + skipped decode growth
        if current + chunk - freeable > capacity:
            break  # even evicting everyone wouldn't suffice -> evict none, stop
        for victim in evictable:
            if current + chunk <= capacity:
                break
            admitted.remove(victim)
            decodes.remove(victim)      # victim does no decode this step
            work_used -= 1               # refund its decode work
            current -= victim.kv + 1     # frees slots + its would-be decode slot
            plan.preempt.append(victim.id)
        plan.prefill.append(PrefillOp(id=cand.id, tokens=chunk))
        work_used += chunk

    plan.decode = [r.id for r in decodes]
    return plan
```

## Traps

- `plan_step` returns the plan only; it must NOT mutate request objects. The test
  harness applies `plan.preempt` (evicted request re-enters waiting with
  `prefill_remaining = kv + 1`) and updates `kv` from decode/prefill ops.
- The level3c.py stub imports only `EngineView, StepPlan` — add `PrefillOp`.
- Chunked prefill: `chunk = min(prefill_remaining, remaining)` (Level 2 rule).
  If a test demands full-fit-only admission, it's a one-line change.
- Don't recompute from stale `view.admitted` after pruning (it still includes
  victims) — track the shrinking local list.
