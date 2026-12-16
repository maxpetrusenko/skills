# Debug-and-fix exercise rounds ("find the bugs in this service")

Recipe for the round where the interviewer hands over one buggy module and asks what is wrong. Usually
served in a shared editor (codeshare.io, CoderPad, a repo branch) with the prompt embedded as the module
docstring and every line numbered. The scoring is diagnosis plus a fix that survives a question, not volume
of code.

## Order of work

1. **Read the whole prompt docstring before the code.** It carries the invariants the bugs violate: units,
   whether amounts can be negative, who updates the source, how many threads, how slow the DB is. Bugs are
   only bugs against stated requirements, and half the planted defects are contradictions of a sentence in
   that docstring. Screenshot crops cut it off at the fold, so scroll or re-capture; never judge line 89
   before reading line 18.
2. **Transcribe the file verbatim with line numbers**, including blank lines. The line refs in the answer
   must match what he sees on his screen, and his follow-ups quote them back.
3. **Enumerate findings in severity order**, not file order: wrong numbers on screen, then staleness after an
   update, then races, then memory/liveness, then style. Each row: original line ref, the mechanism in one
   line, the fix in one line.
4. **Write the fix to a real file, add a self-test, run it.** Project dir, runnable with `python3 <file>`,
   prints a single "all checks passed" line that covers every claim made in the answer.
5. **Hand over two artifacts:** the file path, and a paste-ready condensed snippet. The snippet is the same
   code that ran, trimmed only of tests and comments.

## The money / cache / concurrency bug taxonomy

This family recurs because it is the cheapest way to test senior judgment. Check every item against the
snippet; each has a one-line signature you can name on sight.

| Defect | Signature | Fix |
| --- | --- | --- |
| Truncating rounding | `int(total * 100) / 100` | `Decimal.quantize(CENT, ROUND_HALF_UP)` once, at the boundary |
| Float money | `total += payment.amount` where amount is float | `Decimal(str(amount))` or integer cents end to end |
| Dropped record types | a comment saying refunds/adjustments are skipped while amounts are always positive | refunds subtract, adjustments keep their own sign |
| Fee on a negative balance | `total * 0.9` with no sign check | name it as a product decision, do not silently decide it |
| Cache key missing a dimension | key built from user plus dates but not from the data version | key on `(user, window, source_version)` or move the fetch inside |
| String-prefix invalidation | `k.startswith(f"{user_id}_")` | tuple keys; match `k[0] == user_id` |
| Unbounded cache | plain dict, no TTL, no size cap | OrderedDict LRU plus TTL backstop for a lost webhook |
| Unsynchronized cache | membership test then write, no lock | one coarse lock; keep the slow scan outside it |
| Thundering herd | N threads all miss the same cold key | single-flight: in-flight Event per key, waiters block |
| Invalidation race | delete-only invalidation while a compute is running | per-user generation counter, compare before publish |
| Caches an empty fetch | `[]` in, `0.00` cached for the full TTL | refuse to cache an unverified empty or unversioned result |
| Caller-supplied snapshot | total computed from a list the caller fetched | the intended ceiling; volunteer it rather than defending the polish |
| Naive vs aware datetimes | `payment.timestamp < start_date` | normalize to UTC-aware at ingestion |
| Closed interval on both ends | `ts > end_date` skipped, `== end_date` counted | half-open `start <= ts < end`, else monthly windows double-count |
| Consumed iterator | parameter typed `Iterable` and scanned by one thread | take `Sequence` or `list()` it; a shared generator makes waiters cache 0 |
| Multi-process invisibility | `threading.Lock` plus a per-process dict under gunicorn | shared store plus pub/sub, or version-keyed entries |

## The self-test that makes the answer credible

Assertions, not prose. In one `if __name__ == "__main__"` block, with a fixed clock:

- the arithmetic claim (refund subtracted, adjustment signed, half-cent rounded the stated way);
- per-user isolation, and that a cached value survives a changed argument list (proves caching works);
- invalidation scoping: another user's keys are untouched;
- date-window filtering on both ends;
- LRU cap, by inserting more keys than `max_entries`;
- concurrency: wrap `_compute_total` in a counter plus a sleep, run 20-40 threads, assert the counter is 1
  and every result agrees;
- the invalidation race: block the compute on an Event, invalidate from the main thread, release, assert the
  cache is still empty and the next call recomputes.

Quote the printed line in the answer. That line is what converts "I think this is thread-safe" into "forty
threads, one source pass".

**A harness that passes on the buggy file proves nothing.** Run it against the buggy module first and confirm
EVERY assertion fails with the number you intend to quote, then run it against the fix. Two ways this goes
wrong silently: the harness snapshots state AFTER the wait instead of before it, so a genuine stale-publish
race passes; and an expectation written from memory contradicts the domain (a refund against a zero balance
leaves a negative entry, it does not leave nothing), so the check asserts the wrong thing. A check that proves
the wrong thing is worse than no check, because its output looks like evidence.

## Answer shape Max uses (locked 2026-11-09)

Four beats per bug, 15 to 25 seconds of speech, then stop talking. What the code does, where it goes wrong,
what happens, how I'd fix it. The pause after the fix clause is what makes them ask the next question
instead of moving on to the next candidate.

Three registers carry the same content. Pick one per bug and never blend, because blending is what reads as
memorized.

| Register | When | Shape |
| --- | --- | --- |
| A, direct and technical | default, first pass over the list | one clause per line ref, then the fix as its own clause: "line 26 we insert, line 27 we read the cache, we return the balance from before the insert. The fix is drop the entry, then read." |
| B, root cause | only when they ask why, or ask him to slow down | mechanism first, line refs inside it: "the write and the read disagree. We insert at 26, then 27 answers from a cache that never heard about it." |
| C, business impact | money bugs only, top one or two | the wrong number first, then the line: "1000 against 1500. Line 27 returns the cached balance after line 26 wrote the entry." |

Bans in this round:

- No severity adjective standing alone. "This is critical because it affects reliability" is a zero-point
  sentence. Grade it out of the draft every time.
- No menu of candidate causes, no architecture lecture, no restating the prompt.
- An answer without a line number and a fix is not an answer, whatever else it contains.
- Numbers over adjectives: the wrong balance, the missing entry, the one-cent gap.

Round-level close: reproduce the failure, add a regression test, apply the smallest fix, rerun. For races,
test under simultaneous requests because a sequential test never shows them.

## Line-by-line walkthrough format

He asks for this next ("walk through line by line") and it is a rehearsal of what he says out loud, so the
shape is fixed:

- group consecutive lines into segments and head each with the range (`56-65`, `73-85`); do not list every
  line number separately;
- three columns of thought: what the line does, why it is there, and the one sentence he says in the room
  (mark the sentence, quotable, no hedging);
- mark the deliberate ordering decisions out loud — generation bumped before delete, `Event.set()` outside
  the lock, slow work outside the critical section — because those are the lines an interviewer probes;
- close with "likely probes and your answers", four to six, each pairing a hostile question with the honest
  ceiling.

## The lock question, answered properly

"What lock do here" wants all four parts:

1. the exact object: a plain non-reentrant `threading.Lock`, and why not `RLock` (nothing re-enters, so a
   future nesting mistake deadlocks in tests instead of corrupting state);
2. the exact set protected: the cache dict, the generation map, the in-flight map — and nothing else, no
   caller data, no network;
3. every site that takes it, with line refs, and the statement that each critical section is dict-sized;
4. the races it kills, enumerated one line each (lost update on invalidation, torn read-modify-write,
   thundering herd, LRU corruption), then what it does not cover — multi-process workers, and consistency of
   the source data itself.

## The ceiling paragraph

End with what is still wrong, ranked, and volunteer the design smell unprompted: caching an answer derived
from a caller-supplied list makes the lock irrelevant to freshness. Keep the list honest but out of the diff:
shared cache across workers, replication lag defeating an invalidation, prefix-sum or bisect indexing instead
of a full rescan per window, a sync lock inside an async route, and no hit/miss metrics to answer the next
"totals look wrong" report.
