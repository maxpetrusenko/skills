# Daily agent schedule and capacity digest

Use this reference when a scheduled cron job asks for Max's daily agent schedule/capacity digest, or any similar fleet/cron/social-poster status report.

## Read order

1. Establish live host/time with `date`, `hostname`, and the computer name.
2. Check Hermes scheduler health first:
   - `hermes cron status`
   - `hermes cron list --all`
   - parse `~/.hermes/cron/jobs.json` for exact machine-readable state.
3. Use `jobs.json` field names, not guessed aliases:
   - enabled/paused: `enabled` and `state`
   - due time: `next_run_at`
   - previous run: `last_run_at`
   - result: `last_status`, `last_error`, `last_delivery_error`
   - schedule: `schedule_display` or `schedule.display`
   A common mistake is reading `next_run`/`last_run` or only `status`; that can make active jobs look undated or paused jobs look active.
4. Reconcile counts against `hermes cron status`/`hermes cron list --all`. If JSON parsing and CLI disagree, report the disagreement instead of inventing certainty.
5. For Social Poster, use the production health endpoint as the high-signal read-only source before touching local DBs or containers:
   - `https://social.maxpetrusenko.com/api/health`
   Pull: database status, `schedules.dbEnabledCount`, `schedules.runtimeRegisteredCount`, `runtimeRegisteredScheduleIds`, `drift`, token refresh summary, and `xLikedAutopost` queue state.
   Convert `xLikedAutopost.queue.nextScheduledAt` from epoch seconds to local time.
6. Inspect local capacity and lanes:
   - process table for Hermes/Codex/Claude/OpenCode/gstack/social-poster lanes
   - `tmux ls`
   - `hermes insights --days 2` for usage/token signals
   - disk, load, memory (`df -h`, `uptime`, `vm_stat` on macOS)
7. Inspect known hosts:
   - `tailscale status --json` for online/offline/last seen
   - short read-only SSH probes where allowed
   - if SSH is denied by a forced recovery shell or key policy, report that as a probe/auth limitation, not host downtime.
8. Check local notes only if present, especially `/Users/maxsmacmini/Documents/maxpetrusenko/codex limits.md`. If absent, say missing briefly.

## Output shape

Keep the digest short and source-backed:

- status line with host, date, and whether Hermes gateway/scheduler is healthy
- due-today task list with times and last status
- Social Poster schedule + liked-post queue state
- per-host availability table
- capacity/token budget signals
- failures/stale queues/auth blockers
- 3-5 recommended actions

Use exact commands or file paths only when they help Max follow up. Do not dump full cron prompts, full process lists, or raw JSON unless there is a blocker that needs it.

## Pitfalls

- Do not use `send_message` from a scheduled digest when delivery is handled by the cron job. Final response is the report.
- If the prompt says `[SILENT]` for no news, still report when there are failures, stale queues, disk pressure, auth blockers, or capacity risks.
- Social Poster local repo or SQLite reads may fail from macOS privacy/TCC or path differences. Prefer production health for status; only treat local read failure as a local-inspection limitation.
- A Tailscale peer being online proves network presence, not usable SSH or agent capacity.
- Disk pressure on the mini is a first-class capacity signal. Very low free space can break Hermes sandboxes, Playwright/gstack, SQLite writes, and cron output.