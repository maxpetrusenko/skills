# 2026-05-04 X Bookmark Experiment Fleet Lane

Session learning for multi-host Hermes orchestration.

## Trigger

Max asked to review X bookmarks through the regular learning/websearch/ticket/brain lane, install useful Hermes-related tools manually now, then automate here and on minis.

## Useful pattern

1. Treat the main Mac as the X-authenticated/source-control host.
2. Do source-first research from bookmark-derived repos before install decisions.
3. Write a safe allowlist installer locally, not ad-hoc SSH commands.
4. Run the installer locally first and inspect a JSON report for failures.
5. Copy the installer to workers and run with host-local paths.
6. Schedule quiet recurring cron jobs on each host with staggered minutes.
7. Update manager brain and the governing skill reference after verification.

## Scripts created

- `~/.hermes/scripts/hermes_bookmark_experiment_installer.py`
- `~/.hermes/scripts/hermes_bookmark_experiment_installer_cron.py`

The installer is intentionally narrow:

- clone/pull explicit allowlist into `~/Desktop/Projects/hermes-experiments`;
- install only isolated venv/build lanes;
- never overwrite live `~/.hermes/hermes-agent`;
- never symlink a fork as `hermes`;
- never start public services.

## Worker results

- `maxiclaw`: report `/Users/maxsmacmini/.hermes/reports/hermes-experiments/bookmark-experiment-installer-20260504-115351.json`, failures 0.
- `uniclaw`: report `/Users/uniclaw/.hermes/reports/hermes-experiments/bookmark-experiment-installer-20260504-115404.json`, failures 0.

## Automation created

- Local: `hermes-bookmark-experiment-installer-local`, Mondays `17 5 * * 1`.
- maxiclaw: `hermes-bookmark-experiment-installer`, Mondays `27 5 * * 1`.
- uniclaw: `hermes-bookmark-experiment-installer`, Mondays `37 5 * * 1`.

## Alias correction

The old `mini` SSH alias failed DNS resolution from the MacBook. `maxiclaw` worked. A fleet skill-sync script still had `HOSTS=(mini uniclaw contabo)`, causing sync noise and failed push/prewarm steps. Patch host lists to `maxiclaw` after live SSH verification and copy the patched script to workers that also run it.

Verification command shape:

```bash
for h in maxiclaw uniclaw; do
  ssh -o BatchMode=yes -o ConnectTimeout=8 "$h" 'zsh -lc '\''printf "%s %s\n" "$(hostname)" "$HOME"'\'''
done
```

## Pitfalls

- Do not copy X cookies to minis just to harvest bookmarks. Keep bookmark harvesting on a GUI/user-session host or use reports/snapshots as the worker input.
- Do not expose web control-plane tools by default. Build-only is a valid outcome until Max explicitly approves service exposure.
- Do not install Hermes forks over live Hermes. Forks go into isolated venvs and should be invoked by full path only.
