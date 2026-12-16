# Hermes autoupdate: safe gateway restarts

Session signal: Max disliked autoupdate restarting the Hermes gateway while other sessions/daemons were hot. Treat this as an operational preference and workflow rule for Max's machines.

## Field-tested pattern

For scheduled autoupdate scripts on Max's fleet:

1. Run the concrete repo-backed entrypoint, usually:
   ```bash
   ~/.hermes/hermes-agent/venv/bin/hermes update --yes
   ```
   `--yes` avoids cron/launchd hanging on config migration or stash prompts.
2. Capture `git rev-parse HEAD` before and after the update.
3. If the revision did not change, do not restart anything.
4. If the revision changed and the gateway is running, do not hard-restart it automatically. Queue/record a safe restart instead:
   ```bash
   ~/.local/bin/maintctl request gateway-restart \
     --reason "Hermes updated <oldrev>-><newrev>; restart gateway when safe"
   ```
5. Notify Max that the restart was skipped/queued, e.g. with macOS `osascript` notification on local Macs.
6. Only force an immediate gateway/daemon restart when Max explicitly asks, the system is broken without it, or you have notified him that a hard restart is required.

## Local code policy observed 2026-05-01

A local patch to `hermes_cli/main.py` can make `hermes update` skip gateway restart unless:

```bash
HERMES_UPDATE_RESTART_GATEWAY=1 hermes update
```

This is a local safety override, not guaranteed upstream behavior.

## Pondering/spinner face preference

For Max's Hermes UI, thinking/pondering spinner faces should be happy or neutral. Avoid sad/frowny/annoyed faces like `(｡•́︿•̀｡)`, `(´･_･`)`, or `ಠ_ಠ` in `KAWAII_THINKING` or skin `thinking_faces`.

## Verification checklist

- `bash -n ~/.hermes/scripts/daily_hermes_update.sh`
- `python -m py_compile agent/display.py hermes_cli/main.py` when patching source
- `hermes update --check`
- `hermes gateway status` before/after, verifying the PID was not unexpectedly replaced
- `maintctl queue` or `maintctl status` to verify the safe restart request exists when queued

## Pitfalls

- Upstream `hermes update` may still auto-restart gateways after code updates. Check current code before assuming local policy exists.
- `hermes update` can seed config defaults and prompt for migration; scheduled scripts should use `--yes` unless interactive handling is intentional.
- A running gateway may keep old code after an update. That is acceptable under Max's policy if work is active; queue/notify rather than killing hot sessions.
