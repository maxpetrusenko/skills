# Safe Hermes Autoupdate Restart Guard

Use when scheduled `hermes update --yes` appears to interrupt Telegram/gateway sessions despite an outer wrapper intending to defer restarts.

## Failure pattern

- Gateway logs show inbound Telegram work continuing for hours, then `Received SIGTERM — initiating shutdown` during the daily update window.
- `daily-hermes-update.log` says `✓ Service restarted` even though the wrapper later checks gateway status and tries to queue a safe restart.
- Root cause: `hermes update --yes` performs its own internal gateway restart before the wrapper's post-update safe-restart logic runs.

## Guard pattern

1. Patch/wrap the scheduled update command:

```bash
HERMES_UPDATE_SKIP_GATEWAY_RESTART=1 "$HERMES_HOME/hermes-agent/venv/bin/hermes" update --yes
```

2. Verify the installed Hermes source honors the env var around the update command's auto-restart block. Expected behavior:

```python
skip_gateway_restart = os.getenv("HERMES_UPDATE_SKIP_GATEWAY_RESTART", "").strip().lower() in {"1", "true", "yes", "on"}
if skip_gateway_restart:
    print("Gateway restart suppressed by HERMES_UPDATE_SKIP_GATEWAY_RESTART; wrapper must queue/checkpoint a safe restart.")
    # skip internal gateway restart path
```

3. After update, if `git rev-parse HEAD` changed and the gateway is running, queue a safe restart through `maintctl request gateway-restart ...` or notify Max instead of direct restart.

## Verification

- `python -m py_compile hermes_cli/main.py`
- `grep -n 'HERMES_UPDATE_SKIP_GATEWAY_RESTART' ~/.hermes/scripts/daily_hermes_update.sh ~/.hermes/hermes-agent/hermes_cli/main.py`
- Next scheduled run should log the suppression line and should not emit `Received SIGTERM` in gateway logs during active Telegram work.

## Reporting

When explaining a lockup, separate:

- gateway adapter health
- active session/model/tool lockup
- scheduled update/restart signals
- user-visible delayed send/reply behavior

Do not claim “gateway was down” just because replies were absent; a single active Telegram session can be wedged while polling remains alive.
