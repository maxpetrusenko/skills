# Quiet self-heal delivery and large-state triage

Field note from a self-heal/continuity sweep.

## When the job itself must notify Max

A channel directory entry is not enough proof that delivery works. A host can still have a target cached in `~/.hermes/channel_directory.json` while the platform adapter is disabled or credentials are commented out.

Use this sequence for report-worthy quiet watchdog findings:

1. Inspect local evidence first: `hermes cron list --all`, `hermes cron status`, `hermes gateway status`, recent `~/.hermes/logs/{gateway.error.log,errors.log,agent.log}`, and recent cron output files.
2. If delivery matters, verify targets and platform config separately:
   - `hermes send --list <platform> --json` proves target discovery only.
   - `hermes status --all` and `.env`/config inspection prove whether the platform is configured.
   - A real `hermes send --to <target> "..."` is the delivery proof.
3. If real send fails, do not claim the notification was sent. Include the send error in the cron final response so the scheduled delivery destination still receives the failure report.

Common failure shape:

```text
hermes send --list telegram --json   # shows telegram:183258200
hermes status --all                  # Telegram ✗ not configured
hermes send --to telegram:183258200 "..."
# hermes send: Platform 'telegram' is not configured.
```

Interpretation: cached Telegram target exists, but Telegram delivery is unavailable on this host. Fix config or move Telegram-targeted cron jobs to a working target.

## Large cron state files

`~/.hermes/cron/jobs.json` can exceed file-tool safety limits. Do not burn a turn trying to read the whole file after `hermes cron list --all` already gave the operational view.

Preferred pattern:

```bash
python3 - <<'PY'
from pathlib import Path
import json, datetime
jobs=json.loads((Path.home()/'.hermes/cron/jobs.json').read_text())
if isinstance(jobs, dict) and 'jobs' in jobs:
    jobs=jobs['jobs']
print('jobs_total', len(jobs))
for j in jobs:
    enabled = j.get('enabled', True)
    last = j.get('last_run') or {}
    err = last.get('error') if isinstance(last, dict) else None
    if not enabled or err:
        print(j.get('id'), j.get('name'), 'enabled=', enabled, 'error=', str(err or '')[:200])
PY
```

This gives the signal without loading 100KB+ of JSON into the conversation.

## Disk repairs inside quiet self-heal

Keep repairs boring and user-owned. Good candidates: `~/.cache/pre-commit`, old package-manager caches, and clearly disposable build caches. Avoid broad deletes, sudo, or killing long-lived services.

If `uv cache prune` says the cache is in use or appears to hang behind long-lived `uvx` services, stop after a bounded timeout and report it. Do not force `uv` cache cleanup in unattended cron unless Max explicitly approved that risk.
