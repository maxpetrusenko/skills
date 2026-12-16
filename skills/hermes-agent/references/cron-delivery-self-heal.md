# Cron delivery self-heal notes

Field-tested on Max's Mac mini, 2026-05-05.

## Symptom

Cron jobs complete but the gateway logs repeated delivery failures such as:

- `no delivery target resolved for deliver=telegram`
- `no delivery target resolved for deliver=origin`

This can block or mark jobs unhealthy even when the underlying job work succeeded.

## Safe bounded response

1. Inspect before editing:
   ```bash
   hermes cron status
   hermes cron list --all
   tail -100 ~/.hermes/logs/gateway.error.log
   ls -lt ~/.hermes/sessions/session_cron_<job_id>_*.json 2>/dev/null | head
   ```
2. Back up cron config before any manual patch:
   ```bash
   ts=$(date +%Y%m%d%H%M%S)
   cp ~/.hermes/cron/jobs.json ~/.hermes/cron/jobs.json.bak-self-heal-delivery-$ts
   ```
3. If the job itself is fine but only delivery target resolution is broken, change only the affected job(s) from `deliver=telegram` or `deliver=origin` to `deliver=local`, and clear stale `last_delivery_error` fields if present.
4. Verify:
   ```bash
   hermes cron status
   hermes cron list --all
   grep -i "delivery\|failed to send\|no delivery target" ~/.hermes/logs/gateway.error.log | tail -50
   ```

## Telegram-specific follow-up

If Telegram is supposed to work, do not assume the bot is configured just because the gateway is running. Check `~/.hermes/.env` for real `TELEGRAM_*` entries, verify the bot with Telegram Bot API if needed, and confirm Hermes can discover the target with the messaging/send-message list tool. A missing Telegram platform config or missing discovered DM can both produce target-resolution failures.

## Safety rules

- Do not create new cron jobs during a self-heal sweep.
- Do not resume paused public/social automation jobs unless context strongly proves the pause was accidental.
- Treat `deliver=local` as a fallback, not a root-cause fix. Report that Telegram/origin delivery still needs restoration.
- If auxiliary/session-search calls hit provider 429s during the sweep, record the rate-limit as a provider-routing issue rather than mislabeling it as cron failure.
