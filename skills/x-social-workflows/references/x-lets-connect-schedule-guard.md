# X let's-connect schedule guard and clean-state recovery

Session: 2026-05-02 Telegram cron repair.

## Problem observed

The dedicated headed browser lets-connect lane was paused, so no fresh lets-connect replies were happening even though other X lanes were active.

- Job: `x-lets-connect-browser-hourly-work-hours`
- ID: `66246e4c03ad`
- Bad state found: `enabled=false`, `state=paused`
- Last good run: 2026-04-30 19:04
- Paused at: 2026-05-01 08:33

User correction: resume the lane and make this automatic daily/hourly. Do not leave schedules paused; prefer retrying from the next scheduled slot/hour.

## Proven fix

1. Resume/update the lets-connect job instead of running an ad-hoc replacement:
   - Desired schedule: `25 8-23 * * *`
   - Desired state: enabled/scheduled
   - Do not immediately force-run unless explicitly requested; let it retry on the next hourly slot.
2. Extend related reply-hour lanes when user asks to extend replying hours. In this session, the active thread-learning followup lane was moved to:
   - `35 8-23 * * *`
3. Clean stale bird/apply state before resuming browser lane:
   - `~/.hermes/state/x_reply_review_queue.json`
   - `~/.hermes/state/x_reply_apply_preview.json`
   - `~/.hermes/state/x_reply_rate_limit.json`
4. Always back up before clearing:
   - `.bak-clean-<UTC timestamp>` suffix.
5. Add/maintain a quiet guard job that checks the main lane and repairs pause/schedule drift.

## Guard job shape

- Name: `x-lets-connect-schedule-guard`
- Desired schedule: `20 8-23 * * *`
- Deliver: `local`
- Toolsets: `cronjob`, `terminal`, `file`
- Behavior:
  - Ensure job `66246e4c03ad` is enabled/scheduled.
  - Restore schedule to `25 8-23 * * *` if drifted.
  - If paused/disabled, resume it.
  - Do not run the X job immediately; retry at next scheduled slot.
  - Do not pause schedules as a recovery mechanism.
  - Clean stale queue/preview/rate-limit only with backups.
  - Final response `NO_REPORT` when nothing changed.

## Verification

After changes, verify with `cronjob list` that:

- `x-lets-connect-browser-hourly-work-hours` is enabled, scheduled, `25 8-23 * * *`.
- `x-lets-connect-schedule-guard` is enabled, scheduled, `20 8-23 * * *`.
- Stale queue/preview files are empty JSON and backups exist.
- `x_reply_rate_limit.json` is absent if expired and backup exists.

## Pitfall

Do not confuse “other X jobs are running” with the lets-connect lane being healthy. Digests, repo/news posts, and notification follow-ups can continue while lets-connect is dead.