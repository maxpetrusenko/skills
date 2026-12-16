# Gateway cron + LCM lock self-heal field note

Field-tested during a scheduled OpenClaw-style self-heal/continuity sweep on Max's macOS Hermes host.

## Symptom cluster

- `hermes-lcm` plugin load warnings: `Failed to load plugin 'hermes-lcm': database is locked`.
- Large WAL/shm files for `~/.hermes/lcm.db` and/or `~/.hermes/state.db`.
- Gateway is healthy, but another scheduler/ticker process is also firing cron jobs.
- A stale interactive Hermes process may hold open handles on `lcm.db` for days.

## Safe diagnosis sequence

1. Load `hermes-agent` plus this operations skill before changing Hermes services.
2. Inspect Hermes cron state:
   - `hermes cron list --all` or `hermes cron status` when available.
   - Check paused/error jobs and delivery errors, but do not autonomously resume social/external jobs.
3. Inspect gateway and duplicate tickers with macOS-native tools:
   - `launchctl print gui/$(id -u)/ai.hermes.gateway`
   - `launchctl print-disabled gui/$(id -u) | grep -i hermes`
   - `ps aux | grep -i '[h]ermes.*cron\|[h]ermes.*gateway'`
   - `ls ~/Library/LaunchAgents | grep -i hermes`
4. If `hermes doctor --fix` is safe for the task, run it once. It can migrate config and attempt WAL checkpoints, but it will not resolve a live process holding SQLite locks.
5. Identify DB holders:
   - `lsof ~/.hermes/lcm.db ~/.hermes/lcm.db-wal ~/.hermes/state.db ~/.hermes/state.db-wal 2>/dev/null`
   - For a suspicious PID: `ps -p <PID> -o pid,ppid,etime,stat,tty,command` and `lsof -p <PID>` filtered to `.hermes`, `lcm.db`, `state.db`, logs, cwd.

## Bounded repairs

- If a duplicate LaunchAgent ticker is firing `hermes cron tick` while `ai.hermes.gateway` is active, disable the ticker rather than creating more cron plumbing:
  - `launchctl bootout gui/$(id -u) ~/Library/LaunchAgents/<ticker>.plist`
  - `launchctl disable gui/$(id -u)/<ticker-label>`
  - Verify disabled state and that `ai.hermes.gateway` remains running.
- If a stale interactive Hermes TTY process holds `lcm.db`, report it and recommend closing/restarting that terminal session. Do **not** kill a user TTY session from an autonomous cron sweep unless context explicitly says it is safe.
- Do not resume X/social automation jobs just because they show an old error; if paused intentionally, leave them paused.

## Verification

- `hermes cron status` shows gateway scheduler active and a next run time.
- `launchctl print gui/$(id -u)/ai.hermes.gateway` shows a live PID.
- Duplicate ticker label is disabled or absent.
- Recent logs no longer show new `database is locked` warnings after the stale DB holder exits and `hermes doctor --fix` is rerun.

## Reporting rule for scheduled sweeps

For quiet self-heal jobs, only notify externally when something failed, required intervention, or a meaningful repair was made. Keep the report factual: issue, action taken, current status, recommended follow-up.