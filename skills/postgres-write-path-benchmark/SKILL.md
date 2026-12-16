---
name: postgres-write-path-benchmark
description: Use when proving what a DB write path really writes.
---

# Proving a write path

A write path's own return value ("wrote 4 rows") is a claim about the code. Assert
against the database's physical state instead, or you are only testing that the code
agrees with itself.

## Which rows were written: ctid

`ctid` is a row's physical address, and PostgreSQL moves it on every physical write
(an UPDATE is a delete+insert in MVCC). Snapshot `select id, ctid from <table> where
<tenant>` before and after; the changed ctids are exactly the rows touched —
same-value updates included, which a content diff cannot see.

```js
const map = (rows) => new Map(rows.map((r) => [String(r.id), r.ctid]));
// touched = keys whose ctid changed, appeared, or disappeared
```

Assert both directions: an unchanged save must move **nothing**, and a one-row
mutation must move **exactly that row**. A whole-state rewrite fails both.

## How many rows: pg_stat_database deltas

Stopwatches are for wall clock only. `pg_stat_database` (`tup_inserted`, `tup_updated`,
`tup_deleted`) is the objective counter — but a backend flushes pending stats only on
its next command after a ~1s interval, or on exit. Two consequences:

* Run **each shape in its own process**, so the counters are flushed at exit.
* Read before/after in a *different* process (`psql -tAc`), never inside the measured one.

If a counter reads zero when you expect thousands, that is the flush window, not a bug.

## Concurrency: count survivors, don't reason about locks

When a path claims to be safe under concurrency, have N processes each write one row in
one transaction, then count the distinct rows that reached the database
(`select count(*) ... where type='<marker>'`).

A delete-then-insert-everything path scores **1 of N** — each writer deletes the rows
the others just wrote. A row-level path scores N of N. Wipe the marker rows between
shapes, or counts accumulated from earlier runs make the number meaningless.

## Row-level incremental writes: the parts that bite

* **Seed the baseline from the read that already happens.** With a per-request store,
the tracker belongs to the store and is seeded on load; two writers must not share one.
* **Advance the baseline only after commit.** Marking rows clean before the transaction
lands means a failed write silently never re-sends them.
* **`SET col = excluded.col` in a multi-row upsert.** Inline bound values assign the
*first* row's value to every conflicting row in the chunk — passes a one-row test,
corrupts a chunk.
* **Dedupe keys within an upsert chunk.** Duplicate keys in one statement raise
`21000: ON CONFLICT DO UPDATE command cannot affect row a second time`, failing the
whole write.
* **Hash the row with sorted keys, dates to ISO.** jsonb returns in its own key order,
so an unsorted hash reports every row as changed, forever.
* **Expect the singleton to be genuinely dirty.** A doc-level `updatedAt` bumped on
save means that row changes every pass. That is data, not a bug — say so in the test
instead of chasing a zero-write assertion.
* **Measure the hash.** Content-comparing a 10MB document can cost more than the write
it avoids; check the cost before calling the design done.
