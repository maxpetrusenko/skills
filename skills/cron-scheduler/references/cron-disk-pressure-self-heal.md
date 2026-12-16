# Cron disk-pressure self-heal

Use this when a cron/self-heal sweep sees `No space left on device`, gateway state writes failing, or file tools timing out from disk pressure.

## Durable pattern from 2026-06-05

A Hermes self-heal sweep found the root volume effectively full (`~118-241MiB` free) and gateway logs showed live failures writing channel/runtime state. A bounded safe repair recovered about 2GiB without touching active services:

1. Verify the pressure first:
   ```bash
   df -h / "$HOME"
   df -i / "$HOME"
   du -sh "$HOME/.hermes" "$HOME/.hermes"/* 2>/dev/null | sort -h | tail -25
   du -sh "$HOME/.cache" "$HOME/.cache"/* "$HOME/.npm" "$HOME/.npm"/* "$HOME/Library/Caches" 2>/dev/null | sort -h | tail -25
   ```
2. Prefer cleanup targets that are clearly redundant and local-only. In this case, `~/.hermes/state-snapshots/<timestamp>-pre-update/state.db` was a duplicate pre-update snapshot of the live Hermes session DB, while the lightweight config/auth/cron snapshot files were still useful.
3. Delete only the bulky duplicate file, not the entire snapshot directory:
   ```bash
   snap="$HOME/.hermes/state-snapshots/20260604-072703-pre-update/state.db"
   [ -f "$snap" ] && rm -f -- "$snap"
   df -h / "$HOME"
   ```
4. Patch that snapshot's `manifest.json` so future agents know the large DB snapshot was intentionally removed and lightweight files were retained.
5. Re-run `hermes cron status`, summarize active/paused/failed jobs from `~/.hermes/cron/jobs.json`, and verify `hermes gateway status`.

## Pitfalls

- Do not hard-restart gateways merely because disk is tight; first create enough free space for logs/state writes, then decide whether a maintenance window is needed.
- Do not delete live `~/.hermes/state.db`, auth files, `.env`, `jobs.json`, pairing files, or current sessions as a cron repair.
- `uv cache prune` can hang on `.cache/uv/.lock`; do not loop. If it times out, report it and choose a different bounded target.
- Root-owned npm cache entries may block normal-user cleanup. Report/admin-clean them rather than using sudo in unattended cron.
- Treat environment setup errors (`uvx` missing from PATH, missing credentials) as setup issues unless the durable fix is a stable resolver/config step.

## Reporting shape

For report-worthy disk repairs, include:

- issue: exact free space and any observed write failures
- action: exact path(s) removed or pruned
- current status: free space after repair, cron/gateway status
- follow-up: larger cleanup or service conflict triage if still needed
