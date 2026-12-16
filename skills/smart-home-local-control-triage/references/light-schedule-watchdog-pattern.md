# Light Schedule + Watchdog Pattern

Use this when Max says scheduled lights did not turn on, or asks for a monitoring service that checks whether they actually turned on.

## Durable Lessons

- Distinguish **06:30 AM** from **18:30 / 6:30 PM** explicitly. Existing dashboard labels may say “6:30” while the stored schedule is `18:30`; inspect the underlying config before assuming morning coverage exists.
- The mini/maxiclaw is the smart-home executor, but user LaunchAgents on macOS only run when the relevant GUI user launchd domain is active. After reboot/logout, the dashboard scheduler, user LaunchAgents, and mini-side Hermes cron/gateway may all be down even though SSH still works.
- Do not depend on one in-process Node/dashboard scheduler for critical lights. Pair dashboard schedules with an out-of-process fallback path.
- BLE `write_ok`, `connected`, or helper `done` logs are command-delivery evidence only. They are not physical-state proof.

## Investigation Checklist

1. Check whether the mini dashboard is alive:
   ```bash
   ssh maxiclaw 'lsof -nP -iTCP:3037 -sTCP:LISTEN || true'
   ssh maxiclaw 'curl -m 5 -sS http://127.0.0.1:3037/api/status || true'
   ```
2. Check GUI launchd availability before loading user LaunchAgents:
   ```bash
   ssh maxiclaw 'launchctl print gui/$(id -u) >/dev/null 2>&1; echo gui_domain=$?'
   ```
   If this fails, do not assume plists will load; use a main-Mac Hermes cron or system LaunchDaemon fallback instead.
3. Inspect the actual schedule config, not UI labels:
   ```bash
   ssh maxiclaw 'python3 - <<"PY"
   import json
   p="/Users/maxsmacmini/.openclaw/workspace/light-dashboard/data/house-light-config.json"
   data=json.load(open(p))
   for alias, dev in (data.get("devices") or {}).items():
       for s in dev.get("schedules") or []:
           if s.get("enabled"):
               print(alias, s.get("time"), s.get("action"), s.get("id"), s.get("label"))
   PY'
   ```
4. Check fallback/Hermes cron state on mini, but remember mini cron may also be down if the mini profile/gateway did not restart.

## Robust Implementation Shape

### Schedule

- Add explicit dashboard schedules for both desired windows, e.g. `06:30` and/or `18:30`.
- Prefer an id that encodes AM/PM clearly, e.g. `house-morning-on-0630`, not just `six-thirty`.
- Back up `house-light-config.json` before edits.

### Fallback Runner

- Use an existing robust “turn known lights on” script if present, even if historically named for evening, and add a clearer wrapper:
  ```bash
  /Users/maxsmacmini/.hermes/scripts/house_lights_morning_on.sh
  ```
  with:
  ```bash
  #!/usr/bin/env bash
  set -euo pipefail
  exec /Users/maxsmacmini/.hermes/scripts/house_lights_evening_fallback_on.sh
  ```
- Install a mini LaunchAgent only if the GUI launchd domain is active or Max can keep the mini logged in.
- Also install a main-Mac Hermes cron fallback that SSHs to mini, because the main Mac Telegram/Hermes delivery path is usually more reliable when mini GUI services are dead.

### Watchdog

A good watchdog is single-shot and bounded; run it every 1–5 minutes from launchd or Hermes cron. It should:

1. Read `house-light-config.json` and find due enabled `action: on` schedules after a grace window.
2. Check dashboard health.
3. For API-backed lights, verify actual state from Home Assistant/Matter readback where possible.
4. For BLE-only lights, record `command_write_ok_unverified` rather than claiming “on.”
5. Retry once per schedule event through the strongest existing path.
6. Deduplicate alerts by `YYYY-MM-DD:<alias>:<schedule_id>:<action>`.
7. Alert Max if still not verified.

Useful state labels:

- `verified_on`
- `verified_off`
- `unavailable`
- `accepted_but_unavailable`
- `command_write_ok_unverified`
- `command_failed`
- `dashboard_down`
- `ha_down`
- `unknown_no_state_source`

Only `verified_on` should be phrased as “actually on.”

## Alerting Pattern

When mini Telegram/gateway is disconnected, create a local/main-Mac probe script that SSHs to mini, reads watchdog JSON/JSONL, and uses Hermes cron delivery from the main Mac. Keep quiet when there are no new alerts; emit concise Telegram text only on new failures.

## Pitfalls

- Do not treat `launchctl bootstrap gui/501 ...` as available just because SSH works; after reboot/logout the GUI domain may not exist.
- Do not keep retrying dashboard API if `:3037` is down; run the direct fallback script and alert about dashboard health.
- Do not claim physical success for BLE devices unless Max confirms or a real sensor/camera/API state source verifies it.
- Avoid hiding AM/PM in labels. Store explicit `06:30` and `18:30` schedules when both are desired.
