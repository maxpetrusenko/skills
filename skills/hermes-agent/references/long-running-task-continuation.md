# Long-running task continuation

Use this reference when a Hermes task is likely to hit context compression, tool-call iteration pressure, or gateway timeout before completion.

## Trigger signs

- The user says to continue after compaction or a max tool-calling warning.
- The task has 5+ tool calls plus verification, browser checks, and reporting.
- The work spans multiple classes: code edits, config changes, skill updates, status reports, and live service verification.
- The next step is still obvious and safe, but the parent turn is getting crowded.

## Preferred pattern for Max

1. Keep moving; do not ask for permission just because the task is long.
2. Split bounded independent pieces into subagents when available.
3. For durable work, spawn a background/tmux Hermes process or use cron/webhook rather than keeping all work in the foreground parent loop.
4. Write a concise checkpoint report before risky continuation or when a hard iteration warning appears.
5. Save stable user preference in memory, but encode workflow lessons in the relevant class-level skill too.
6. If increasing runtime budget, use Hermes config commands and verify the file afterwards:

```bash
~/.hermes/hermes-agent/venv/bin/hermes config set agent.max_turns 90
~/.hermes/hermes-agent/venv/bin/hermes config set delegation.max_iterations 75
~/.hermes/hermes-agent/venv/bin/hermes config set agent.gateway_timeout 2400
```

These values affect new sessions/restarted gateway processes more reliably than the current already-running turn.

## Gateway/network restart drain rule

For Max's machine/fleet, treat gateway restarts, network restarts, VPN/Tailscale changes, and daemon reloads as coordination events, not casual cleanup.

Before restarting Hermes gateway, OpenClaw gateway, network services, Tailscale/VPN, launchd/systemd jobs, or anything that may interrupt active agents:

1. Check for active foreground/background work first:
   - Hermes/process tool background sessions
   - `tmux ls` panes running Hermes/Codex/Claude/OpenClaw
   - relevant `ps` rows for `hermes`, `run_agent`, `gateway`, `openclaw`, `codex`, `claude`
   - cron jobs or scheduled tasks if the change touches gateway/scheduler
2. If active work exists and the restart is not urgent/safety-critical, queue the maintenance item instead of doing it immediately.
3. If restart/network interruption is needed, notify active agents/sessions to save progress/checkpoint first. For tmux agents, send a concise message asking them to write status, commit/stash if appropriate, and pause before restart.
4. Prefer graceful drain/restart over kill/restart. Record what was restarted and why.
5. For bigger network changes, create/append a small maintenance note with affected agents, requested checkpoint time, and restart result.

A future improvement worth building is a small "hot daemon"/maintenance coordinator that tracks active agent sessions, accepts queued restart requests, broadcasts checkpoint notices, waits for acknowledgements/timeouts, then performs safe restarts.

## Session lesson: Mission Control status compiler, 2026-04-30

The foreground agent finished a large edit/verify/report loop but hit the max tool-calling warning near the end. Useful sequence:

- Updated memory compactly by replacing an overlapping existing preference rather than adding a new oversized entry.
- Increased Hermes long-task config with `hermes config set`.
- Verified the changed `config.yaml` via direct file read because Python `yaml` was unavailable on the system Python.
- Marked the active todo complete.
- Wrote a human-readable report under the project `reports/` directory before final response.

Pitfall: if memory is near its char cap, replace or compress an existing overlapping entry instead of trying to add a new one.
