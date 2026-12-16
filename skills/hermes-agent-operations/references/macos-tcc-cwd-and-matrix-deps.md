# macOS TCC on agent cwd + Matrix platform deps (field note, 2026-09-10)

## Symptom cluster: every terminal/search_files call in a session is crippled

Observed in a bounded agenttrace cron audit on Max's MacPro:

```
shell-init: error retrieving current directory: getcwd: cannot access parent directories: Operation not permitted
chdir: error retrieving current directory: getcwd: cannot access parent directories: Operation not permitted
```

and, for the `search_files` tool:

```
{"total_count": 0, "error": "Search failed: rg: [Errno 2] No such file or directory: 'shell-init: error retrieving current directory: ...'"}
```

Counts in `~/.hermes/logs/gateway.error.log` on 2026-09-10: 14 getcwd lines, 10 rg `No such file or directory` failures, 7 `File search failed while running ripgrep`, 2 `read_file` failures, and one 180s terminal timeout on a Desktop-wide gbrain scan. Baseline earlier in the month was 1-6/day, so this was a regression spike.

## Root cause

macOS TCC (Privacy & Security) denies the gateway process access to the protected folders
Desktop / Documents / Downloads. The Hermes gateway runs as:

```
/Users/maxpetrusenko/.hermes/hermes-agent/venv/bin/python -m hermes_cli.main gateway run --replace
```

and `~/.hermes/config.yaml` sets the agent terminal cwd to `cwd: /Users/maxpetrusenko/Desktop/Projects`.
Every spawned shell therefore inherits an unreadable cwd: bash cannot resolve it (`getcwd` EPERM,
surfaced as the shell-init warning) and ripgrep fails to open `.` so `search_files` returns 0 results
with an error instead of searching.

Proof commands (read-only):

```bash
ls ~/Desktop          # -> ls: Operation not permitted
ls ~/Desktop/Projects # -> ls: Operation not permitted
ls ~/Downloads        # -> ls: Operation not permitted
ls ~/.hermes          # -> fine
/bin/pwd              # -> resolves only after `cd ~`
```

## Fixes

1. Preferred: grant Full Disk Access to the venv python that runs the gateway
   (System Settings > Privacy & Security > Full Disk Access > + > `Cmd+Shift+G` >
   `/Users/maxpetrusenko/.hermes/hermes-agent/venv/bin/python`). Requires a GUI session and a
   gateway restart **from a separate shell** (`hermes gateway restart` is blocked from inside the
   gateway process by design).
2. Quick mitigation without TCC: change config `cwd` (config.yaml, currently
   `/Users/maxpetrusenko/Desktop/Projects`) to a non-protected path such as `~`.

## Audit workaround until fixed

- Prefix terminal commands with `cd ~ &&` so the shell has a resolvable cwd; relative paths still fail.
- Treat `search_files` as unavailable in affected sessions; use `terminal` + `grep -r` with absolute paths.
- Never conclude "no matches" from a `search_files` result that carries an `error` field — that is a
  TCC failure, not an empty result set.

## Matrix platform dependency rot (same session)

```
WARNING tools.lazy_deps: Feature 'platform.matrix' unavailable: pip install failed: ... setuptools/dist.py
WARNING hermes_plugins.matrix_platform.adapter: Matrix: required packages not installed (mautrix[encryption]==0.21.1, aiosqlite==0.22.1, asyncpg==0.31.0, aiohttp-socks...)
ERROR   gateway.run: Platform 'matrix' is registered but adapter creation failed (check dependencies and config)
WARNING gateway.run: No adapter available for matrix
```

Recurs 1-2x/day at every gateway start since ~2026-08-25. `pip show` confirms all four packages are
MISSING from the venv (lost in a venv rebuild). Manual repair, needs explicit go-ahead because it is a
package install into the Hermes venv:

```bash
~/.hermes/hermes-agent/venv/bin/python -m pip install "mautrix[encryption]" aiosqlite asyncpg aiohttp-socks
```

Impact was limited: no cron job has `deliver: matrix` (32 jobs: 18 local, 13 origin, 1 telegram), so the
breakage only kills manual/low-signal sends to the `#Monitoring` room, not scheduled delivery.

## Related low-severity startup noise

- `ERROR tools.checkpoint_manager: Git command failed: git reflog expire --expire=now --all (rc=128) fatal: not a git repository: '/Users/maxpetrusenko/.hermes/checkpoints/store'`
  (same for `git gc`) — the checkpoint store directory exists but is not an initialized git repo, so
  checkpoint maintenance silently no-ops. Re-init or ignore.
- Discord home channel sends fail with `403 Forbidden (error code: 50001): Missing Access` for channel
  `1504201068484235308` (config.yaml `allowed_channels`) since 2026-09-08, 1-2x/day — bot lost channel
  access; re-invite or fix permissions.
