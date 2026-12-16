# x-bookmark lane pause/resume policy — field-tested 2026-06-12

## When this reference applies

The x-bookmark-learning-scan cron reports `actionable: 0` for an extended period. The pre-runner JSON alone is ambiguous: it can be a healthy idle (Max hasn't bookmarked anything) or a fetcher regression (bird is returning cached 50 IDs). This reference captures the disambiguation and pause/resume policy actually used, the field-tested signals, and the durable state file the next session should consult.

Companion to `x-bookmark-filter-bug-fix-2026-06-11.md` (which fixes "false zero-actionable from a broken filter") and `x-bookmark-lane-saturated-idle-decisions-2026-06-12.md` (the broader STATE 3 decision matrix).

## Field-tested disambiguation signals

Both signals are non-invasive (no cron or script changes), and either can be probed from a single unprivileged shell call:

### Signal 1: pool-file mtime

`ls -lt ~/.hermes/state/x-bookmarks/ | head -15`

- If the most recent `bookmarks-*.json` was rewritten within the last ~90 minutes AND has the same content hash for many hours, the fetcher is alive but Max's bookmark stream genuinely hasn't changed.
- If the mtime is also stale (>90 min old), the fetcher is stuck and needs a cookie/profile/restart triage before any pause decision.

### Signal 2: one-shot `bird bookmarks` probe

```bash
bird --chrome-profile "Profile 2" --plain bookmarks --count 5 --json
```

- A live endpoint returns Max's actual current top-5 (which may overlap the pool if Max hasn't bookmarked in days).
- A stale endpoint returns nothing, an auth error, or a 401/403.

Field-tested 2026-06-12: bird returned the actual top-5, with the #1 item being the @HowToAI_ Medium-paywall post at `createdAt: Wed Jun 10 04:32:07 +0000 2026`. The pool's "newest" is the same item at the same timestamp. The fetcher is healthy; Max has not bookmarked since 2026-06-10.

## Smart gate (preferred) vs. hard gate

Per skill rule 18:

- **Smart gate** (preferred): pause when `learned_writer` signal ratio is < 5% across the last 10 runs (~10 h on the hourly cron). Ties the decision to actual yield rather than wall-clock.
- **Hard gate**: pause after 72 h of continuous STATE 3. 48 h is too aggressive (long weekend without X activity would falsely trigger pause/resume churn). "Indefinite heartbeat" is also wrong (the lane can drift into permanent zero-actionable without anyone noticing a real fetcher regression).
- When in doubt, prefer the smart gate.

Field-tested 2026-06-12: smart gate fired at 0% signal ratio across last 10 runs. Hard gate would also fire within ~48 more hours. Smart gate was decisive.

## Pause command (cron stays registered)

```bash
~/.hermes/hermes-agent/venv/bin/hermes cron pause x-bookmark-learning-scan-local
~/.hermes/hermes-agent/venv/bin/hermes cron list --all | grep -A6 x-bookmark-learning-scan-local
# Expect: [paused]  Schedule: 6,36 0-7,23 * * *   Next run: 2026-06-12T23:06:00-04:00
```

The cron stays registered with the original schedule. Auto-resume logic only needs to flip the cron back to `active` when a new bookmark is detected; it does not need to re-register the schedule.

## Auto-resume vs. manual-resume

- **Auto-resume (default)**: when paused, the cron schedule remains registered but execution is skipped. Resume automatically the first run that observes `included > 0`. Implementation: a one-line wrapper that runs the pre-runner, checks `included`, and resumes the cron if it's still paused.
- **Manual-resume variant**: if Max prefers explicit control, swap auto-resume for manual-only and surface the paused state in the morning summary until he un-pauses. Use this if Max's quiet nights ever need an explicit wakeup.

Field-tested 2026-06-12 default: auto-resume. The morning-ratings-summary cron (the other half of the pair) will surface the pause to Max on the next morning run, so the cost of staying paused is one human-visible status line per day, not silent drift.

## Durable state location

`~/.hermes/state/x-bookmarks/pause_state.json` — JSON record of:

- which cron was paused
- gate decision (smart/hard, window, ratio, verdict)
- diagnostic snapshot (verdict, fetcher health, pool ∩ seen, newest/oldest createdAt, mtime, last nonzero)
- disambiguators actually run (mtime check, one-shot bird probe)
- paused_at, paused_by, cron_status_after_pause, cron_schedule_preserved, next_run_if_resumed
- auto_resume_policy, manual_resume_command

Next session reads this file first; if `state == "paused"`, it skips the heavy probe and only runs the auto-resume check on the next hourly tick.

## Pitfalls

- **Don't pause on a single zero-actionable run.** The 2026-06-11 filter bug fix and the new `--mark-seen` guard mean the filter is now trustworthy; pauses should be gated on streaks, not single runs.
- **Don't pause without a one-shot bird probe first.** Pool-file mtime alone can be misleading if the fetcher is alive but Max is genuinely idle. A 2-second `bird bookmarks` call disambiguates without modifying anything.
- **Don't hard-delete the cron schedule.** `hermes cron remove` re-registration is more failure-prone than pause/resume. The cron stays registered; only its `active` flag flips.
- **Don't poll `bird bookmarks` more than once per disambiguation event.** Repeated probes burn rate-limit budget and don't add information.
- **Don't assume "fetcher healthy + Max idle" is the steady state.** It's a Saturday-morning pattern for Max's habit, but a weekday-Monday pattern of 24+ hours of `actionable: 0` plus 50 fresh `createdAt` IDs in the pool would point at a different cause (e.g. the bookmark filter regression on a new topic). The disambiguators handle both cases.
- **Don't claim "I paused the cron" without writing the durable state file.** The next session needs the gate decision, the diagnostic snapshot, and the disambiguator results to decide whether to auto-resume or stay paused. Without `pause_state.json`, the next session will re-run all probes from scratch and might re-pause a different job by mistake.

## Verbatim 2026-06-12 pause sequence

```text
1. pre-runner: fetched=50 included=0 actionable=0  (canonical STATE 3 signature)
2. pool_staleness_diagnostic.py
   STATE 3 (saturated, healthy idle): pool ∩ seen == 100%
   pool newest: 2026-06-10 04:32:07 UTC  (2.0 d old)
   pool file mtime: 0 min (fetcher alive)
3. bird --chrome-profile "Profile 2" --plain bookmarks --count 5 --json
   top-1 = @HowToAI_ Medium paywall, same createdAt as pool
   fetcher is live; Max genuinely hasn't bookmarked in ~2 d
4. signal ratio across last 10 runs: 0% (smart gate fires at < 5%)
5. hermes cron pause x-bookmark-learning-scan-local
   → [paused]  Schedule: 6,36 0-7,23 * * *   Next run: 2026-06-12T23:06:00-04:00
6. wrote ~/.hermes/state/x-bookmarks/pause_state.json
7. learned_writer.py --facts 0 --skills-updated "" --brain-pages "" --useless-scans 1
```

This is the durable, re-runnable form. Field test the next morning: the morning-ratings-summary cron should still run and surface a one-line "x-bookmark-learning-scan-local is paused (smart-gate, 0% signal last 10 runs)" status, while the hourly scan stays silent.
