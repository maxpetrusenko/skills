# Hermes fleet autoupdate watchdog pattern

Session learning: Max wants Hermes updated daily on every machine, but does **not** want noisy reports when everything succeeds.

Known fleet/schedules observed 2026-04-30:

- `macbook-pro` / user `maxpetrusenko`: LaunchAgent `com.hermes.daily-update`, `03:17`.
- `mini` / host `Mac` / user `maxsmacmini`: LaunchAgent `com.hermes.daily-update`, `03:27`.
- `uniclaw` / user `uniclaw`: LaunchAgent `com.hermes.daily-update`, `03:37`.
- `contabo` / host `vmi3203669` / user `root`: crontab `47 3 * * * /root/.hermes/scripts/daily_hermes_update.sh ... # HERMES_AUTOUPDATE`.

Audit script created in-session:

- Local path: `~/.hermes/scripts/hermes_fleet_update_watchdog.py`
- Behavior: read-only; checks SSH reachability, script presence/executable bit, scheduler registration, and latest `~/.hermes/logs/daily-hermes-update.log` success marker.
- Important nuance: ignore `Update available` alone when scheduler/log are healthy; daily updates can lag between upstream commits and next run.

Cron pattern:

```text
name: hermes-fleet-autoupdate-watchdog
schedule: 55 4 * * *
deliver: local
enabled_toolsets: terminal,file,messaging
```

Prompt policy:

- If `failures` is empty: final response exactly `NO_REPORT`, do not call `send_message`.
- If failures exist: send concise Telegram bullets under `Needs attention — Hermes autoupdate`.
- Report missing updater scripts, missing scheduler entries, stale/no-success logs, failed latest update log, or unreachable hosts.
