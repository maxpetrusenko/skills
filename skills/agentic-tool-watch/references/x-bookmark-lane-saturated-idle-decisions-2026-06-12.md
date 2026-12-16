# X Bookmark Lane — Saturated Idle Decisions (2026-06-12)

Field-tested policy captured after a 16-day span where the x-bookmark-learning cron returned `actionable: 0` on every run while the pre-runner kept reporting `fetched: 50, included: 0`. This file is the durable, opinionated reference for what to do in that exact state, so the next session does not re-derive it from the pre-runner JSON.

## State summary

The lane reached a steady-state of:

- `fetched: 50` (bird returned 50)
- `included: 0` (all 50 IDs are in `seen_ids.json`)
- `actionable: 0` (nothing new to classify)
- `learned_writer` signal ratio: 0 % over multiple consecutive runs
- Pool `createdAt` range: `Wed May 27` → `Sat Apr 25` (newest bookmark 16 days old)
- Pool file mtime: 0 min (rewritten on every cron tick)
- Pool-file md5: stable across the last 5+ files (same 50 items)
- `seen_ids.json` size: 181 IDs (50 most-recent pool + 131 aged-out items, see `x-bookmark-filter-bug-fix-2026-06-11.md`)

`pool_staleness_diagnostic.py` correctly reports `STATE 3 (saturated, healthy idle)`.

## Two questions this state forces

### Q1: Is the fetcher healthy or stale?

**The pre-runner JSON does not answer this.** Both a healthy fetcher and a stale one produce `fetched: 50, included: 0` when the underlying bookmark stream is stable.

Two non-invasive signals disambiguate:

1. **Pool-file mtime.** If `bookmarks-*.json` is rewritten on every cron tick (mtime < 90 min old) AND the content hash is stable, the fetcher is hitting the live endpoint on schedule. The stable hash + fresh mtime combination is the canonical "fetcher alive, content unchanged" signal.

2. **One-shot `bird bookmarks` probe.** Run `bird --chrome-profile <profile> bookmarks --count 5 --json` once outside cron, diff against the pool. Outcomes:
   - Returns IDs that overlap the pool → live endpoint, content is stable because Max genuinely has not bookmarked anything new.
   - Returns an auth error, 401/403, or empty list → fetcher is stale, recommend cookie/profile check on the next user-attended run.
   - Returns IDs that do NOT overlap the pool → Max has bookmarked something new since the last cron run; the `--new-only` filter should pick it up next pass.

The fix for "fetcher healthy but `learned_writer` says LOW SIGNAL" is **not** to fiddle with the fetcher. It is to record the disambiguation in the run output and let the pause/heartbeat policy below decide whether to keep ticking.

### Q2: Pause the cron, or keep it as a heartbeat?

**Default policy:** neither "pause on a wall-clock guess" nor "run forever as a passive heartbeat" is right. Use a two-gate rule.

#### Hard gate (wall-clock)

Pause after **72 hours of continuous STATE 3** (pool saturated, `actionable: 0`).

- 48 h is too aggressive: a long weekend without X activity falsely triggers pause/resume churn. The cron would ping-pong pause↔resume every weekend.
- 72 h covers one typical Max gap (a focus block of work where he doesn't bookmark) plus a real "I haven't bookmarked in a while" signal that warrants pausing.
- "Indefinite heartbeat" is also wrong: a real fetcher regression (auth drift, profile cookie expiry) can mask itself as STATE 3 forever, and no one notices because every run says "all good."

#### Smart gate (yield-based, preferred)

Pause when `learned_writer` signal ratio is **< 5 % across the last 10 runs** (~10 hours on the hourly cron). This ties the decision to actual yield rather than wall-clock, and it adapts to different cron cadences without manual tuning.

When in doubt, prefer the smart gate.

#### Resume rule

When paused, leave the cron schedule registered but skip execution. Auto-resume on the first run that observes `included > 0` (Max bookmarked something new and the pre-runner sees a new ID). Manual-only resume is an acceptable variant if Max wants explicit control — surface the paused state in the morning summary until he un-pauses.

#### What to record in durable state

When the lane reaches the pause decision point, write the chosen gate + the disambiguation result (fetcher healthy vs stale) into the run output so the next session does not re-ask. Format:

```
STATE 3, fetcher healthy (pool mtime 0 min, top-50 unchanged for 16 d because Max hasn't bookmarked)
Pause gate: smart (signal ratio < 5 % over last 10 runs)
Action: continue hourly idle; auto-pause after smart gate fires
```

## Field-tested evidence (2026-06-12)

- Pool `createdAt` newest: `Wed May 27 19:23:44 +0000 2026`
- Pool `createdAt` oldest: `Sat Apr 25 15:33:11 +0000 2026`
- Pool-file md5 of last 5 snapshots: all distinct (rewritten on every tick) but content is the same 50 items
- `seen_ids.json` shape: `{"ids": [...]}` (dict, not bare list)
- `pool_staleness_diagnostic.py` verdict: `STATE 3 (saturated, healthy idle)`
- `learned_writer` output: `Signal ratio: 0.00% (0 useful / 1 total)` with `⚠️ LOW SIGNAL — consider tuning or pausing this job`

## What NOT to do in this state

- **Do not rewrite the pre-runner, the cron schedule, or the `seen_ids.json` filter.** The bug-fix from 2026-06-11 already made all three correct.
- **Do not prune `seen_ids.json` to "force the cron to see new items."** The forward-only recovery (already documented) works. Pruning left 27 `misc` items permanently in the unseen set, which would re-introduce the same zero-actionable loop.
- **Do not run a one-shot `bird bookmarks` probe without first asking the user.** When the user drops an out-of-band question, answer the question and propose the probe as a follow-up — do not preemptively run it. The user controls the lane.
- **Do not declare the lane "broken" based on `learned_writer`'s `LOW SIGNAL` warning alone.** The warning is exactly correct — the lane *is* low-yield right now. The right response is the pause policy, not a panic edit.

## Related references

- `references/x-bookmark-filter-bug-fix-2026-06-11.md` — the three stacked bugs that produced the prior 14-day false `actionable: 0` streak. All fixed.
- `references/x-bookmarks-prefilter-trust-2026-06-09.md` — the original pool-staleness diagnostic spec.
- `scripts/pool_staleness_diagnostic.py` — the ready-to-run diagnostic.
- `references/elorm-loops-kickoff-format-2026-06-09.md` — the prompt-catalog / kickoff-template class, relevant when STATE 3 hides a "no installable CLI surfaced" signal.
