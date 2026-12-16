# Pagination / Completeness Correctness Traps

Condensed from a worked correctness-audit session (local stand-in for a paginated
account-upload campaign builder). This is the domain knowledge that turns "the check passes
but the answer is wrong" into a concrete, testable defect list.

## The traps (each produced a confirmed defect)

### T1 — `str(None)` / `str("")` collapses distinct entities
Keying an entity on `str(row["company_id"])` (or any field) turns `None` into the literal
`"None"` and `""` into `""`. N distinct companies that lack an id all collapse to ONE
pseudo-entity. Symptom: "a few entries I cannot tell apart (one customer or two)".
Fix: identity key = the authoritative id field when present and non-empty; otherwise fall
back to a uniquely-per-row key (the row's own id). Never `str()` a nullable field.

### T2 — Per-page dedupe misses cross-page duplicates
Dedupe must span the WHOLE read, not each page. A company whose rows land on two different
pages is delivered twice when dedupe is page-scoped. Symptom: "companies came back twice".
Consequence: the plan becomes **page-size dependent** (same input, different page size →
different row/deliverable counts). Fix: accumulate a global seen-set keyed on the identity
key across the entire read. Page-size invariance is a strong regression test.

### T3 — Offset pagination over an unstable order silently drops AND duplicates
When the source pages by offset over a result set with no stable total ordering (a table
being written to, or a view that rotates), pages can overlap (duplicate) and gap (omit).
Symptom: "the rerun never came back / I don't trust the number". The result terminates
cleanly with ordinary-looking totals — the "looks fine but is wrong" trap.

### T4 — THE key rule: a check that is not source-grounded cannot catch the class
A coverage check that only verifies the plan against ITSELF (each already-listed row has the
required fields, `complete=True`) passes a plan that is missing a fifth of the entities, has
a duplicated entity, or uses the wrong config. It must re-derive the expected entity set from
the uploaded source (the ground truth passed in) and assert **exact** correspondence:
coverage (no missing/extra), uniqueness (each entity once), per-entity completeness (all
required asset types), config fidelity (the selected brand kit/template), and traceability
(every deliverable maps to a real source row).

## Reader vs check: who detects what

| Incident shape | Reader behavior | Detector | Why |
|---|---|---|---|
| Normal pager | handle | cursor advances by page_size, terminates | healthy baseline |
| Duplicate-page pager (each page served twice) | handle | whole-read global dedupe recovers the exact set | benign replay |
| Stalled cursor (never advances past X) | REFUSE | same offset sent >2 times | non-advancing-cursor |
| Cursor wraps to an earlier offset | REFUSE | next offset < max requested so far | rewinding-cursor |
| Truncated but no continuation cursor | REFUSE | `truncated=True and next_cursor is None` | truncated-without-cursor |
| Reordering / unstable order | REFUSE | a page contains BOTH already-seen AND new rows | unstable-ordering |
| Silently-short (stops early, reports complete) | returns plan; CHECK rejects | source-grounded check does coverage mismatch | reader cannot detect |

Key nuance: the reader CANNOT detect the silently-short or the reordering shape from the
loader contract alone (both terminate cleanly with a monotonic cursor). Only the
source-grounded check can prove the read is incomplete.

## Detector design warnings

- **Row-id order is NOT a safe ordering signal.** Real uploads may interleave rows whose ids
  are not globally increasing (e.g. "unresolved import" rows scattered at high/low ids). An
  "order by row-id" detector false-positives on a correct-but-scrambled upload and refuses
  it. Prefer the page-mixing detector (T above): a page carrying both already-seen rows and
  new rows means the snapshot moved.
- **Benign replay vs stall.** A duplicate-page pager returns the same offset twice (replay)
  then advances; a stall returns the same offset forever. Distinguish by a per-offset
  send-count: allow ≤2 sends per offset, refuse on the 3rd. That accepts the replay and
  catches the stall, without flagging either on the normal pager.

## Reading the audit output (before/after)

- `[false, "company X is campaigned 8 times, expected 4"]` is a REJECTION. The "8" is the
  injected defect: a "campaigned twice" damaged plan has 4 original + 4 duplicate = 8 for
  entity X. A complete campaign has exactly 4 per entity (one per asset type). Baseline
  returns `[true, ...]` for the same case — that is the bug being demonstrated.
