# SoundVista stale Mission Control stop — 2026-07-01

## Context

Max said: “On one of the projects Hermes got stuck. Unstuck it and stop it. For sound vista.”

The loaded SoundVista runbook pointed at `/Users/maxpetrusenko/Desktop/Projects/SoundVista/soundvista`, but that path no longer existed locally. The active-looking item was in Mission Control, not a live worker.

## Checks that mattered

- Process scan for SoundVista/Hermes/npm/react-scripts/node dev-server terms.
- Hermes background process list.
- tmux sessions.
- Listening ports likely to be React/Vite/dev servers.
- Hermes cron list, launchctl, and crontab filtered for SoundVista.
- Mission Control files:
  - `mission-control/runs/run_20260501T201120367Z_soundvista-design-alignment.md`
  - `mission-control/tasks/by-project/soundvista-design-alignment.md`

## Resolution pattern

1. Verify there is no live project-specific worker or scheduled job.
2. Patch the Mission Control run top-level status from `active` to `stopped-stale`.
3. Add a top-level `Status: stopped-stale` to the by-project task if absent.
4. Add a compact stop note with UTC timestamp, evidence, and result.
5. Refresh Mission Control dashboard state:

```bash
cd /Users/maxpetrusenko/Desktop/Projects/mission-control
node scripts/refresh-dashboard --skip-remote
node scripts/collect-status --quiet --skip-slow
```

6. Verify generated state contains `stopped-stale` for both run and task.

## Pitfall

Do not restart or kill the global Hermes gateway for this class of request when the evidence shows only stale Mission Control state. Stop the specific live worker if one exists; otherwise update the ledger and verify the UI state.