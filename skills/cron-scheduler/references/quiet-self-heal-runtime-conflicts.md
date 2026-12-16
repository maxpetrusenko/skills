# Quiet self-heal: runtime conflicts and bounded repairs

Use this reference for unattended OpenClaw/Hermes-style self-heal sweeps that inspect cron, gateway, delivery, and disk health.

## Telegram polling conflicts

Symptom in logs:

- `Telegram polling conflict (1/5)`
- `Conflict: terminated by other getUpdates request; make sure that only one bot instance is running`
- Followed by `Telegram polling resumed after conflict retry 1/5`

Interpretation:

- If the gateway keeps recovering, this is not a delivery outage by itself.
- The likely root is another process/service using the same bot token, but do not assume which one without token/process evidence.
- A colocated OpenClaw/Hermes gateway is suspicious evidence, not proof.

Bounded cron response:

1. Report the conflict with exact log lines/count/window.
2. Check service/process inventory and whether another gateway is running.
3. Do **not** stop/restart gateways from an unattended cron sweep unless the job explicitly grants that maintenance authority and hot sessions are drained.
4. Recommended follow-up: use a maintenance window to disable/migrate the duplicate poller or give it a separate Telegram token.

## Disk cleanup during self-heal

If disk is critically low, one safe repair is allowed: clear user-owned caches that are obviously non-essential. Keep it bounded and verify before/after with `df -h`.

Pitfalls:

- `npm cache clean --force` may verify a different npm cache path than the large one shown by `du` if `npm_config_cache` or service env points elsewhere.
- Direct removal of `~/.npm/_cacache` can fail if earlier sudo/global npm work left root-owned entries.
- In unattended cron, do not escalate with sudo or delete broad directories. Report the blocked path/owner and the exact safe admin follow-up.

Suggested report shape:

- issue: low disk, current free space
- action taken: specific cache command/removal attempted
- current status: before/after space, any blocked root-owned path
- follow-up: admin cleanup or cache pruning list

## Public/social paused jobs

Paused public-write jobs with explicit safety reasons should stay paused during self-heal. Treat a paused job with a concrete reason like `readback mismatch`, `doubled text`, `auth surface failed`, or `reply_deleted_post_submit` as a protected hold, not something to resume.

Report the exact paused reason and latest output path; do not rerun public-write lanes from watchdog cron.