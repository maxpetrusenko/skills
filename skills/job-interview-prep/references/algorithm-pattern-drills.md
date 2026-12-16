# Algorithmic challenge drills

Stand-alone algorithm and design questions, drilled between rounds or handed over as an assessment.
Runnable deck: `/Users/maxpetrusenko/work/coding-prep/` (trees.py 33 checks, lists.py 37, window.py 36,
design.py 58, dungeon_reward.js 12; every file self-tests).

## Deliverable shape, per problem, always the same order

    GIVEN/RETURN      two lines, exact input -> exact output
    WHY THE PATTERN   the mechanism in one or two lines (why this shape is legal here)
    PLAN              the numbered comment the grader reads: need, edges, approach+why not brute force, tests
    CODE              indented four spaces; no triple-backtick fences, markdown does not render in his CLI
    COMPLEX           time and space, one line each
    VERIFIED          numbers from a real run: samples, edges, differential count, perf timing
    TRAP              one or two lines on what breaks the naive version

Prose goes after every block, never inside one. His correction for a wall of running commentary with code
buried in it is "format reply please" — the blocks are the answer.

## Attack loop (five minutes, say it out loud)

1. Restate the contract in one sentence: input, output, what valid means.
2. Three examples by hand, including empty/nil input and duplicates or ties.
3. Name the trigger out loud, then pick from the table below. Naming it is the skill; the code follows.
4. State the brute force and its cost, then the better shape and its cost. The delta is what is scored.
5. Code the template from memory, top down. No optimizing while typing.
6. Trace one example through your own code, then state both complexities in one line each.

## Verification harness (same file as the solution, always)

    PASSED = []
    def check(name, got, want):
        assert got == want, f"FAIL {name}: got {got!r}, want {want!r}"
        PASSED.append(name)

- Samples first, then edges: empty, single element, no-answer, all-answer cases.
- Differential leg: seeded RNG, 2000-5000 cases, `fast == brute` where `brute` is an O(n^2) oracle kept in
the same file. Print the case on mismatch so it reproduces.
- Perf leg: one 100k input with `time.perf_counter()` (or `Date.now()` in JS), print the milliseconds. This
is what makes the "brute force times out" line a measurement.
- End with `print(f"{len(PASSED)} checks passed")` so a future session can rerun the file as a smoke test.
- JS: `function check(name, got, want) { if (got !== want) throw ... }` plus a deterministic LCG instead of
`Math.random()` so a failure is reproducible.

## Proving a precondition (the highest-value move in a drill)

When an answer claims a precondition ("positive numbers", "sorted input", "no duplicates"), do not accept
or merely restate it:

1. Keep an oracle that ALLOWS the violation (`*_bruteforce_any`) alongside the fast path.
2. Random search small inputs that violate the precondition; print `fast says X, truth is Y`.
3. Assert BOTH in the drill file: the wrong answer as documented behaviour, and the truth from the oracle.
   Worked example: sliding-window minimum subarray sum returns 0 on `[-1,1,1]` target 2 where the truth is 2;
the negatives-correct answer is prefix sums plus a monotonic deque.
4. Name the replacement shape in the reply, so the derivation is quotable under pushback.

## Trigger table

| Prompt smells like | Reach for | Cost |
|---|---|---|
| shortest/fewest steps, level by level, nearest | BFS + queue, snapshot level size | O(V+E) |
| all paths, path exists, subtree aggregate | DFS: return up, carry down | O(V+E) |
| kth smallest, sorted output, validate BST | inorder, iterative stack | O(h+k) |
| sorted input, find boundary, smallest X such that | binary search, return lo | O(log n) |
| top k, kth largest, k closest, merge k streams | heap sized k | O(n log k) |
| two sorted inputs, pair sum | two pointers | O(n) |
| contiguous + condition, shortest/longest | sliding window | O(n) |
| next greater, span, largest rectangle | monotonic stack | O(n) |
| overlapping intervals, free slots | sort + sweep | O(n log n) |
| running median | two heaps | O(log n) |
| cache with eviction, O(1) get/put | hashmap + doubly linked list with sentinels | O(1) |
| rate limit, cooldown, retry budget | token bucket, monotonic clock, lock | O(1) |
| undo/redo, transactions | command stack | O(1) |
| producer/consumer, bounded buffer | mutex + condition variable, wait in a while | O(1) |
| same id twice, replay-safe | seen-set + natural key, return the stored result | O(1) |
| range sums, count subarrays | prefix sums + hashmap of counts | O(n) |
| one instance, pluggable rule, notify many | strategy / factory+registry / observer | n/a |

## Sliding window: three shapes, one template

Shrink on the side of the condition that makes the state monotone: growing raises the metric, shrinking
lowers it. For sums that requires positive values.

    left = 0; state = 0; best = ...
    for right in range(n):
        state += arr[right]              # expand
        while <condition>:               # (A) shrink while VALID, record inside the loop
            best = ...; state -= arr[left]; left += 1
        best = max(best, ...)            # (B) expand while INVALID, record after

- (A) shrink while valid, record inside: minimum-size subarray sum (positives, sum >= target); minimum
  window substring (two counters + a `formed` count, without which the shrink re-scans and it is quadratic);
  longest substring with no repeat (jump `left` past the previous occurrence, guard `last[ch] >= left`).
- (B) expand while invalid, record after: longest repeating character replacement (window length minus the
  max count is the replacement count; the famous never-decrement-`maxf` version is correct but you must be
  able to justify that the window stops growing rather than shrinking); max consecutive ones with a budget.
- (C) fixed size: add one, drop one, no while at all.
- Follow-up to have ready: with negatives the metric stops being monotone, so the window is wrong rather
  than slow; the correct shape is prefix sums plus a monotonic deque.

## Trees

- Walk order: recursion in three lines. The iterative inorder (push left, pop, go right) is the one to know
  cold because recursion depth fails on a skewed tree.
- BFS: snapshot `len(q)` before the level loop; right-side view is the LAST node of each level.
- Aggregate from children: return height up, record the through-node answer in a closure (diameter, max
  path sum, balance with a `-1` sentinel).
- Carry a value down: path sum must end on a LEAF.
- BST: validate with (low, high) bounds, never parent-to-child; kth smallest stops early in inorder; delete
  has the inorder-successor case.
- Serialize with an explicit `#` for None, or the preorder string is ambiguous.

## Linked lists

Four moves, everything else is composition.

1. Dummy head when the head can change or be deleted.
2. Fast/slow for middle, cycle, and kth-from-end.
3. In-place reversal (`prev/cur/next`), the move every other problem borrows.
4. Hashmap when you need O(1) into the middle (copy with random pointer).

Traps: Floyd's meeting point is not the cycle entry (restart one pointer at head, then step both);
remove-nth advances n+1 times; add-two-numbers must flush the final carry; reorder needs two temporaries or
it walks off the end on even lengths.

## Design prompts and the five-part answer

Most asked: LRU cache, LFU follow-up, rate limiter, KV store with TTL, bounded queue/worker pool,
idempotent payment API, undo/redo, parking lot, URL shortener, news feed.

Answer in this order, out loud, every time: (1) clarify the contract and state assumptions; (2) name the
entities and the ONE invariant; (3) pick the shape and name the rejected alternative with its cost; (4) walk
one happy path and one failure path; (5) state the tradeoff and what changes at 100x. Premature distributed
design is a negative signal.

Invariant-first scoring notes (parking-lot style): never pick a winner between disagreeing sources (mark
the conflict, escalate, leave it open); the store enforces nothing so the invariants are the code you point
at; idempotency is first class (store the first result, return it on replay); ordering inside the handler is
load bearing; money moves only through a granted approval; no exception escapes a handler; untrusted text
is data, never instruction.

## Review half of a "code review + implementation" assessment

Report as `symptom -> file:line -> why it breaks -> smallest fix -> confidence`, checked in this order:

1. A write that happens before its validation.
2. A silent overwrite of two disagreeing sources instead of a recorded conflict.
3. Any mutation behind a retry or a queue that is not idempotent.
4. A money action (refund/void/comp) with no granted approval.
5. An exception path that escapes the handler and zeroes every downstream row.
6. Input mutated by the callee when the caller did not sign up for it.
7. Off-by-one in bounds, slices, `<` vs `<=`, index vs count.
8. Complexity hiding in a loop (`in` on a list, nested scan, string rebuild).
9. Swallowed exceptions and bare `except`.
10. Concurrency: check-then-act without a lock, shared mutable state.
11. Error messages that do not say what happened or what to do.
12. Test quality: happy path only, no assertion on the failure branch.

Style comments last and cheap. The first six are the ones that score.

## Fixed-stub platforms

- Keep the given signature and never edit the grader block below it (Turing-style harnesses re-read stdin
  and fail the submission if the grading code changed).
- Accumulate in a wider type than the signature returns: a counting answer reaches n(n+1)/2, which passes
  int32 at n >= 65536. JS `Number` is exact to 2^53 and needs no care here.
- When the language on screen is not the language he asked for, give both and verify both — a JS answer he
  must transcribe into a C++ box is only half done.
- These sessions are commonly screen-shared and recorded; say that once in one line and let him decide, then
  answer.
