# Quiet Mini/X Watchdogs and Fleet Autoupdate Reporting

Session: 2026-04-30 Telegram control-plane tuning.

## What changed

Max corrected the reporting policy for periodic ssh-mini/X job monitoring:

- Do **not** report routine successful X jobs.
- Report only when something broke, did not work, or needs attention.
- Also report genuinely useful skill/workflow discoveries that can make Hermes self-improve faster.
- Daily Hermes autoupdate should be verified across every known machine, but `Update available` by itself is not report-worthy if the daily updater is healthy.

This is a workflow preference, not just a memory item. Future scheduled monitor jobs should be quiet by default and send Telegram only for actionable exceptions or useful self-improvement discoveries.

## Implemented pattern

Two local scripts were created under `~/.hermes/scripts/` on the main Mac:

- `mini_update_probe.py`
  - SSHes to alias `mini` using a login shell.
  - Collects recent mini Hermes session file changes, recent skill file changes, and mini cron job statuses.
  - Maintains a local baseline at `~/.hermes/state/mini_update_report_state.json`.
  - Emits compact JSON with `problem_cron_jobs`, `new_or_changed_sessions`, and `new_or_changed_skill_files`.

- `hermes_fleet_update_watchdog.py`
  - Read-only fleet audit for Hermes daily autoupdate.
  - Checks main Mac, `mini`, `uniclaw`, and `contabo`.
  - Verifies update script exists, is executable, scheduler exists at the expected staggered time, and latest update log has a success marker.
  - Reports failures only; ignores `Update available` by itself when the daily schedule/log is healthy.

Cron jobs created on the main Mac:

- `ssh-mini-hourly-updates` (`52fb831c9e03`): hourly, `deliver=local`, calls Telegram only when report-worthy.
- `hermes-fleet-autoupdate-watchdog` (`97e140581c60`): daily at `04:55`, `deliver=local`, calls Telegram only if autoupdate is broken/missing/stale/unreachable.

## Quiet cron delivery pattern

For watchdog jobs that should not spam Telegram:

1. Set `deliver=local`, not `deliver=telegram` or `deliver=origin`.
2. Enable `messaging` toolset.
3. In the job prompt:
   - If no report-worthy condition exists, final response exactly `NO_REPORT` and do **not** call `send_message`.
   - If report-worthy, call `send_message(target="telegram", message=...)`, then final response exactly `SENT`.
4. Explicitly define what is not report-worthy, e.g. routine successful X actions and transient `Update available` notices.

This avoids “successful cron sludge” while still notifying Max for failures.

## Known fleet schedule

- Main Mac / MacBook Pro: LaunchAgent at `03:17`.
- mini / maxiclaw: LaunchAgent at `03:27`.
- uniclaw: LaunchAgent at `03:37`.
- Contabo: root crontab at `03:47`.

Use read-only verification first. Do not restart gateways or run updates casually if active agents are present; use the maintenance coordinator on hosts where available.

## Pitfalls found

- `cronjob` scripts must be relative to `~/.hermes/scripts/`; absolute paths are rejected.
- macOS `launchctl print` shows schedule fields as integers (`"Hour" => 3`, `"Minute" => 17`), not zero-padded strings like `03:17`; watchdog parsers need to handle that.
- Linux `contabo` has no `zsh`; use `bash -lc` there.
- `hermes --version` may say “Update available” later the same day even when the daily updater ran successfully; treat the updater schedule/log as source of truth for brokenness.
- Mini can have cron-level failures even when X jobs themselves are mostly fine; inspect structured `last_status`, `last_error`, and `last_delivery_error`, not raw job prompts.
- **A local Tailscale outage must not blind the probe (2026-09-21 22:05Z).** The main Mac (MacBook Pro 3) had `BackendState: Stopped` with `WantRunning: false`; `ssh mini` (alias → tailnet `100.121.158.120`) timed out and `mini_update_probe.py` returned `mini_reachable: false` even though the mini was up. The mini sits on the SAME LAN as the main Mac (`maxiclaw.local` → `192.168.1.206`), and the ssh alias still supplies user `maxsmacmini` + key when the host is overridden, so `ssh -o HostName=maxiclaw.local mini` works during a tailnet outage. `mini_update_probe.py` now walks targets tailnet → `maxiclaw.local` → `192.168.1.206` and reports `ssh_target`; force a leg with `HERMES_MINI_SSH_TARGET=tailnet|lan|auto`.
- **Restarting Tailscale on the main Mac:** `open -a Tailscale` alone does not reconnect — the menu-bar app restores its stored `WantRunning: false` and the daemon goes back to `Stopped` within seconds even after a `tailscale up`. What works: quit the app (`osascript -e 'quit app "Tailscale"'`), then `tailscale up --timeout=25s` via `/Applications/Tailscale.app/Contents/MacOS/Tailscale`, then verify `BackendState: Running` + a `TailscaleIPs` entry. The homebrew CLI is a different version (1.98.5 vs the app daemon 1.98.10) and only warns about the mismatch; prefer the app binary.

