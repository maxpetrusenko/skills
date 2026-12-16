# Daily Agent Schedule and Capacity Digest

Use this when running recurring daily capacity/schedule digests from Hermes cron.

## Purpose

Produce a short, source-backed morning report that helps Max decide what agents can safely run today. This is not a success digest. Report only useful state, blockers, capacity, and actions.

## Required probes

1. Confirm the job is running from the intended host/profile.
   - `date`, `hostname`, `whoami`, `pwd`
   - `hermes status`
   - `hermes cron status`
2. Parse `~/.hermes/cron/jobs.json` directly for exact active/paused counts, `next_run_at`, `last_status`, `last_error`, and delivery errors. CLI output can truncate long job errors.
3. Inspect host capacity.
   - local load/uptime
   - disk free on `/System/Volumes/Data` and `/`
   - agent leases and dispatch status
   - tmux/process lanes if relevant
4. Inspect fleet reachability.
   - Tailscale status
   - bounded SSH probes only where configured
   - HTTP health via manager scripts for prod apps
5. Inspect Social Poster separately.
   - LaunchAgent status/logs for the ticket poller
   - local DB only as local-checkout state, not prod truth
   - prod health endpoint for runtime scheduler and liked-post queue state
6. Check budget signals.
   - `hermes insights --days 1`
   - any local budget/limit note if present
   - manager brain host-budget policy

## Social Poster health pitfall

For `https://social.maxpetrusenko.com/api/health`, prefer `curl` or the manager `fleet-health` script. Python `urllib` may receive a Cloudflare 403 while `curl` returns the real JSON health payload. Do not report Social Poster down until `curl` or the fleet script fails too.

The health JSON is useful, not just a liveness check. Capture:

- schedule drift and registered runtime schedule IDs;
- token refresh failures;
- `xLikedAutopost.enabled`, mode, interval, latest run, queue total, scheduled count, and `nextScheduledAt`.

If the liked-post queue has many queued items but `scheduledCount=0` and `nextScheduledAt=null`, call that out as a queue state needing triage.

## Report shape

Keep it short. Suggested sections:

- Today
- Social poster
- Capacity / lanes
- Budget signals
- Important failures / auth issues
- Recommended actions today
- Sources

Always save a timestamped report under `reports/daily-agent-schedule-and-capacity-digest/` before final response. Final response may be the report itself or a compact pointer plus the most important findings, depending on the job delivery instruction.

## Do not

- Do not use `send_message` from inside a cron final-delivery job when the job wrapper says final response is auto-delivered.
- Do not treat local Social Poster SQLite state as prod truth if prod health is reachable.
- Do not assign broad work to a host whose SSH/capacity probe is denied or stale.
- Do not launch agent swarms when the local Data volume is effectively full.
