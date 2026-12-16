---
name: x-bookmarks-prefilter-trust-2026-06-09
source: x-bookmark-learning-scan-local run 2026-06-08 23:06:09 UTC (host: macbook-pro)
hermes_skill: autonomous-ai-agents/agentic-tool-watch
session: 20260609-030900-x-bookmark-learning
type: workflow-pattern
---

# Trust the `x-bookmark-learning-scan` pre-runner filter

## What the pre-runner does

`x_bookmark_learning_scan_cron.py` runs before the agent and emits
JSON with at minimum:

- `fetched`: total bookmarks pulled from the X bookmark lane.
- `included`: bookmarks the pre-runner kept after its first filter
  (drops obvious noise, retweets of self, link-only, broken t.co).
- `actionable`: bookmarks the pre-runner thinks are worth the
  parent agent's attention — usually 0-2 per run.
- `top_topics`: dominant topic clusters.
- `items[]`: the actionable set, fully resolved (no t.co, media
  URLs filled in, quoted tweets expanded).

The `actionable` count is the genuine work queue. Everything else
in `included` is "kept in case Max wants to scan it later," not
"must be classified by the agent."

## The pattern

When `actionable` is exactly 1, treat that one item as the only
target for the parent turn. Do not re-classify the full batch
(`fetched` / `included`). The pre-runner has already done that
work; re-doing it burns parent context on items the runner
explicitly triaged away, and produces a noisier report.

When `actionable` is 0, the pre-runner is signaling "no learning
target this run." The parent should report `[SILENT]` or a
one-line "no actionable bookmarks" and exit, not invent work.

When `actionable` >= 2, the parent should process all of them but
in priority order (highest `momentum` × `agent_relevance` first).

## Why this matters

`x-bookmark-learning-scan-local` runs as a cron job in unattended
mode (no user present). The cron contract is:

1. Process actionable items.
2. Patch owning skills when proven learning surfaces.
3. Update state and emit a Telegram-friendly report.
4. Do not over-process.

Re-classifying items the runner filtered out is the most common
violation. It is the kind of silent budget burn that the cron
owner only notices when a morning summary says "0 installs, 0
skill updates" but a parent transcript shows 40 minutes of
re-classification work. Both can be true, and the second is the
real problem.

## Field-tested example (2026-06-09)

Input from the pre-runner:
- `fetched: 50, included: 3, actionable: 1, top_topics: ["agent-orchestration"]`
- One actionable item: `elorm_elom`'s `loops!` directory (the
  four-field kickoff catalog).

Parent actions:
1. Researched the actionable item, verified it is closed-source
   web content (404 on GitHub and `/api/loops`), extracted the
   prompt shape.
2. Wrote a focused reference under this skill
   (`references/elorm-loops-kickoff-format-2026-06-09.md`).
3. Logged the other two `included` items in the run report's
   `skipped_or_filtered` with one-line reasons
   (`mvanhorn` link-only, `steipete` doctrine already covered).
4. Skipped re-classifying the remaining 47 `fetched` items. The
   pre-runner had already dropped them, and a sample inspection
   confirmed the drop was correct (mostly low-engagement
   thread-dweller bookmarks, off-topic news, and a credit-farm
   bypass that was already blocked as
   `byesu-unofficial-api-proxy` in `state.json`).
5. Called `learned_writer.py` with
   `facts=1, skills-updated="autonomous-ai-agents/agentic-tool-watch"`,
   producing `Signal ratio: 100.00% (2 useful / 2 total)`.

Total parent time: small. Total durable update: one reference
file with a portable prompt shape that fits Max's existing
agent-orchestration skills.

## When NOT to trust the filter

- The pre-runner is broken (no JSON, partial JSON, all items
  have `risks: []` despite obvious supply-chain red flags, the
  raw file is missing). In that case, fall back to direct
  `bird bookmarks list` or `~/.hermes/state/x-bookmarks/` shell
  inspection and re-classify. Report the pre-runner failure in
  the report.
- The pre-runner is too aggressive and dropped an item Max
  recently bookmarked. This is rare; if it happens twice in a
  row, patch the pre-runner rather than re-classifying inline.
- `actionable` count is suspiciously stable at 0 across many
  runs. The filter may be mis-calibrated; sample a few
  `fetched` items manually before trusting the next 0.

### Sustained zero-actionable streak protocol

Field-tested on 2026-06-09: pre-runner reported
`fetched: 50, included: 0, actionable: 0` for **9 consecutive
runs** in one day (03:06–07:36 UTC). Last truly actionable run
was 2026-05-03, over a month earlier. Raw bookmark pool
byte-count was identical across all 9 runs (71,603 B) — the
pool genuinely had not refreshed, the filter was not lying.

Correct response (what worked, what to repeat):

1. **Honor the filter** — do not re-classify the 50 items.
   Re-classifying burns the parent turn budget on items the
   runner already triaged. The reference's main pattern holds.
2. **Sample the top 5–10 `fetched` items by engagement**
   (`likes + retweets*2 + replies`) to confirm the zero is real
   and not a calibration bug. Read with `read_file` (not
   `cat | python` — see tirith guard) or a small script written
   to `/tmp/inspect_bookmarks.py`.
3. **Inspect the `learning_scan_ledger.jsonl` tail** for the
   actionable-streak length and the timestamp of the last
   non-zero run. This is the durable signal that distinguishes
   "filter working, no fresh bookmarks" from "filter broken,
   hiding things."
4. **Call `learned_writer.py` with `useless_scans: 1`** so the
   signal-ratio counter records the no-op. The tracker's
   `LOW SIGNAL — consider tuning or pausing this job` warning
   is the auto-surfaced maintenance signal. Pass `--facts 0`
   and an empty `--skills-updated` / `--brain-pages` list —
   the per-run `useless_scans: 1` is the only signal a 0-actionable
   run produces, and conflating it with `--facts 0` is the
   correct shape (the tracker divides `total_items = facts +
   len(skills) + len(pages)`). For `--input-tokens` /
   `--output-tokens`, pass `0` rather than a guess: this cron
   is unattended and did not invoke a model in any meaningful
   way, and a guessed 100k+ input number makes the tracker's
   `tokens_per_item` denominator explode on a zero-items run.
5. **Surface a maintenance suggestion in the report** with
   three concrete options for Max:
   - `hermes cron pause x-bookmark-learning-scan-local` until
     new bookmarks appear.
   - Widen the pre-runner's `actionable` criterion (config
     edit, requires Max approval — never inline in an
     unattended run).
   - Switch the cadence from 30 min to a longer interval
     (e.g. every 4–6 h) so the same idle pool costs less.
6. **Do NOT** modify the cron, the pre-runner, or the
   scheduler config from inside this skill's unattended run.
   Per operating rule #4, generic unattended cron runs
   propose; they do not apply.
7. **Do NOT** silently emit `[SILENT]`. The tracker call
   already records the no-op; suppressing the report hides
   the streak from morning summaries. The right output is a
   compact "pre-runner says 0, here's why I trust it, here's
   the streak" report — short, not silent.

Streak thresholds (provisional, refine as more data accrues):

| Consecutive `actionable: 0` runs | Default parent action |
|----------------------------------|------------------------|
| 1–2                              | Honor filter, normal report, `useless_scans: 1` |
| 3–5                              | Same + sample top-engagement items + cite streak in report |
| 6+                               | Same + add a one-line "consider pause/backoff" maintenance suggestion. Do not auto-pause. |
| 10+ in one day OR 100+ lifetime in ledger | Same as 6+ but emit `⚠️` line in the report body. The `learned_writer.py` `LOW SIGNAL` warning will already have fired; the report's `⚠️` makes the streak visible in the morning summary even if the tracker output isn't being read. Still do not auto-pause. |
| 30+ (≈ one day at 30-min cadence with no fresh bookmarks) | Maintenance suggestion becomes "strong recommend pause" — emit a `⚠️` line in the report, do not auto-pause. |

### Pool staleness at the source (third diagnostic dimension)

The streak table above mixes three distinct failure modes that
produce the same `actionable: 0` signal:

1. **Filter working, no fresh Max bookmarks** — pool is real,
   pre-runner is dropping the right items.
2. **Pool itself is stale** — `bird` is returning the same
   fixed set of 50 bookmarks it returned yesterday (and the day
   before, and the day before). The newest `createdAt` in the
   pool is days or weeks old, even though Max is actively
   bookmarking.
3. **Pool is fresh but `--new-only --mark-seen` has saturated**
   — the pre-runner is fetching real, recent bookmarks, but
   every one of them is already in `seen_ids.json` from a prior
   run. `--new-only` correctly drops them, the report says
   `Included: 0 (new only)`, and the cron is doing its job.

These are not the same fix. (1) just means the cron is idle and
backing off cadence or pausing is fine. (2) means the bookmark
lane itself is not refreshing — possibly bird cookie drift, a
Max-side X bookmark UI regression, or a pagination bug in the
pre-runner. Backoff won't help (2); it just costs less while the
real bug persists. (3) is **healthy** — it is the most common
state once a pool has been processed for a few weeks, and it
needs no maintenance suggestion at all.

How to distinguish them on a 0-actionable run:

- **Pool date range.** Read the most recent pool file (e.g.
  `~/.hermes/state/x-bookmarks/bookmarks-YYYYMMDD-HHMMSS.json`)
  with `read_file` and compute `min` and `max` of the `createdAt`
  field. If `max` is more than ~2 days before "now," the pool
  is stale at the source. Cite the date range in the report
  body so the morning summary reader can see it at a glance.
- **Pool byte-identity across recent cron runs.** `md5` the last
  3–5 pool files in the same directory. Identical hashes mean
  `bird` returned the same body. Different hashes but the same
  date range still point at source staleness (a bookmark was
  added/removed at the boundary but the body otherwise didn't
  change). This is faster than the date-range check for "is the
  pool frozen right now."
- **Lifetime ledger vs. current streak.** A long lifetime
  (`>100 zeros`) plus a young day (`<10 zeros today`) means the
  streak is dominated by historical zero-runs, not today's
  activity. The streak-threshold table can still be applied, but
  the more useful framing is "this cron has been idle for
  weeks; the question is whether today finally broke the
  pattern."
- **Pool ∩ seen_ids.json intersection.** For the saturated
  (state 3) case, intersect the pool's `id` set with the seen
  ledger. Read both with `read_file` (not `cat | python` —
  tirith guard) and compute the set difference:

  ```python
  import json
  from pathlib import Path
  seen = set(json.load(open(Path.home() / '.hermes/state/x-bookmarks/seen_ids.json'))['ids'])
  data = json.load(open('/path/to/bookmarks-YYYYMMDD-HHMMSS.json'))
  pool_ids = {str(t.get('id','')) for t in data}
  print(len(pool_ids - seen), 'new of', len(pool_ids))
  # 0 new of 50  →  saturated-pool idle (state 3), no action
  # >0 new of 50 →  pool has fresh items, classifier filtered them
  # 50 new of 50 →  seen ledger was reset / pre-runner started fresh
  ```

  Field-tested on 2026-06-11: 4 different MD5s in the last 4
  hours of pool files, head item 2 days old, 9-of-last-10 runs
  zero-actionable — but `len(pool_ids - seen) == 0`, the seen
  ledger had 181 IDs and intersected the 50-item pool at 100%.
  Correct response: "healthy lane, idle tick, no maintenance
  suggestion." The streak-threshold table's maintenance
  suggestions are only appropriate for state (1) or state (2);
  applying them to state (3) hides the fact that the lane is
  actually working.

- **Pitfall: `seen_ids.json` is a dict, not a list.** The
  on-disk shape is `{"ids": ["2042...", "2042...", ...]}`,
  not a bare JSON array. The example code block above is
  correct (`set(json.load(open(...))['ids'])`), but a naive
  `seen = set(json.load(open(...)))` silently returns a
  set of the top-level *keys* — usually 1 key (`"ids"`) —
  which makes `len(pool_ids - seen)` report `50` and
  mis-diagnose the state as (1) or (2) instead of saturated.
  Field-tested on 2026-06-11 02:06 UTC: a first diagnostic
  pass reported `seen_size: 2, pool - seen: 50`, which would
  have triggered the "classifier over-matched" branch
  incorrectly. Re-reading the file with `read_file` showed
  the dict wrapper; the corrected diagnostic returned
  `seen_size: 181, pool - seen: 0` and the lane was clearly
  state 3. The lesson: when writing a fresh pool-staleness
  probe, always inspect the file's top-level shape with
  `read_file` first, then key in on the right container. Do
  not trust a single counter when the data format is
  unfamiliar.

- **Pool date is young AND MD5s differ AND intersection == 0**
  → state 3 (saturated). Cite `len(pool_ids - seen) = 0`,
  pool date range, and 2+ distinct recent MD5s in the report.
  No maintenance suggestion needed.
- **Pool date is old OR MD5s are identical** → state 2
  (pool-stale). Add a pool-refresh diagnostic to the
  maintenance-suggestion block (cookie drift / bird pagination
  / Max's bookmark UI), not just a "consider pause."
- **Pool date is young AND intersection > 0** → state 1
  (filter working, classifier over-matched). Sample the
  filtered-out items, then apply the streak table.

Field-tested on 2026-06-10: 16 consecutive zeros, lifetime
ledger 178/200 zeros (89%), but the day's zeros so far were
only 2 — so the **lifetime** row was the one that fired, not
the **10+ in one day** row. The pool date range was
`Fri May 15 → Wed May 27` while "now" was `2026-06-10`, i.e.
**the pool itself had not refreshed in ~14 days**. The right
maintenance suggestion in the report was therefore a
**pool-refresh diagnostic** (cookie drift / bird pagination /
Max's bookmark UI) sitting alongside the standard
pause/backoff options, not a "consider pause" alone. A pure
pause would have hidden a real lane bug under cron silence.

When citing pool staleness in the report, include:

- `pool_newest = max(createdAt)`, `pool_oldest = min(createdAt)`
- `age_days = (now - pool_newest) / 1d` rounded
- Whether the **lifetime** row fired, the **in-one-day** row
  fired, or both
- For state 3: `len(pool_ids - seen)` and at least 2 of the
  recent pool-file MD5s, so the reader can see the saturation
  evidence in one glance.

Use the same `read_file` (not `cat | python`) and `search_files`
(not `ls | awk`) shapes as the rest of this skill; the tirith
guard will block `cat | python` even on bookmark JSON.

Field-tested on 2026-06-09: 14 consecutive 0-actionable runs in one day (00:06–08:36 UTC), 172 total in `learning_scan_ledger.jsonl`. The 14-in-one-day / 172-lifetime combination fell between the 6+ and 30+ rows and would have produced a "consider pause" report that under-stated the streak's severity. The new 10+ in one day OR 100+ lifetime row says: when a single day has accumulated 10+ idle runs OR the lifetime counter crosses 100, treat it like the 6+ row plus an explicit `⚠️` marker in the report body. Tracker `LOW SIGNAL` is the backend signal; the `⚠️` in the report is the front-end signal. Both should fire together so a morning summary shows the streak even if the tracker output isn't being read.

The streak count comes from a quick `tail` over
`~/.hermes/state/x-bookmarks/learning_scan_ledger.jsonl`. Do
not add a new ledger file; the existing one is sufficient.

What NOT to add to this skill:

- Auto-pause logic in the pre-runner. Pause is a cron-config
  decision, not a learning-worker decision.
- A separate "streak tracker" — the existing JSONL is the
  ledger; reading its tail is enough.
- A widening of the `actionable` criterion here. That is a
  pre-runner change, not a skill change, and it is the
  config-edit case operating rule #4 protects against.

## Bottom line

`actionable` is the queue. `included` is the staging area.
`fetched` is the raw pull. Process in that order, with the
agentic-tool-watch smell test in mind: if the report says
"0 installs and 0 skill updates," the parent must show that
every actionable candidate was blocked, unsafe, redundant,
or low-value — or keep working before reporting. A saturated
pool (`len(pool_ids - seen) == 0` with a young pool date) is
the boring-but-honest exception: it is the most common state
once a pool has been processed for a few weeks, and the
parent's job is to report it compactly, not invent work.
