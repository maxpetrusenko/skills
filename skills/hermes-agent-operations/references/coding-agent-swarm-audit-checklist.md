---
title: Coding agent swarm audit checklist
source_session: 2026-06-04
scope: Comparing a local Hermes/OpenClaw/Codex/Claude setup against an OpenClaw-style one-person coding factory
---

# Coding agent swarm audit checklist

Use this when Max asks whether “we have something like this set up for coding” after sharing an agent-swarm / OpenClaw / Codex / Claude Code workflow.

## Target architecture to extract from the source

Summarize the source workflow into concrete capabilities before auditing local state:

1. Orchestrator/runtime layer: OpenClaw, Hermes, Mission Control, or another controller.
2. Worker CLIs: Codex, Claude Code, Gemini/reviewer tools, `gh`, package manager, test runners.
3. Isolation model: git worktrees, branch naming, per-agent workspace, per-agent auth/config.
4. Execution model: tmux sessions, Hermes background processes, OpenClaw subagents/tasks, Kanban workers, or cron jobs.
5. Registry: active task JSON/SQLite/Markdown ledger containing task id, branch, worktree, session, status, PR/checks.
6. Monitor loop: deterministic script/cron that checks sessions, PRs, CI, reviews, screenshots, and notifies only on actionable states.
7. Definition of done: PR created, synced to base, CI passing, reviews passed, screenshots included for UI changes, ready-to-merge notification.
8. Proactive intake: meeting notes, error trackers, git logs, customer requests, Linear/GitHub issues.

## Local audit probes

Run bounded probes; do not read or print secrets.

```bash
# Versions / availability
for c in hermes openclaw codex claude gh tmux git node npm pnpm; do
  printf '%-12s' "$c"; command -v "$c" || true
done
hermes --version 2>/dev/null || true
openclaw --version 2>/dev/null || true
codex doctor 2>/dev/null | sed -n '1,180p' || true
claude --version 2>/dev/null || true
gh --version 2>/dev/null | head -2 || true
tmux -V 2>/dev/null || true

# Hermes orchestration state
hermes profile list 2>/dev/null || true
hermes kanban boards list 2>/dev/null || true
hermes kanban stats 2>/dev/null || true
hermes kanban assignees 2>/dev/null || true
hermes cron list --all 2>/dev/null | sed -n '1,220p' || true

# OpenClaw orchestration state
openclaw agents list --bindings 2>/dev/null | sed -n '1,220p' || true
openclaw cron list 2>/dev/null | sed -n '1,220p' || true
openclaw tasks list 2>/dev/null | sed -n '1,220p' || true
openclaw status 2>/dev/null | sed -n '1,220p' || true

# Live execution / isolation
(tmux list-sessions 2>/dev/null || true)
find ~/Desktop/Projects ~/.hermes ~/.openclaw -maxdepth 5 \
  \( -name active-tasks.json -o -name 'run-agent.sh' -o -name '*clawdbot*' -o -name '*worktree*' \) \
  -print 2>/dev/null | head -200
```

For Git worktrees, prefer repo-local checks rather than a broad expensive filesystem crawl:

```bash
# run inside candidate repos
git worktree list --porcelain
```

## Classification language

Use a three-way classification, not a vague yes/no:

- **Ready:** the loop exists and is exercised: registry + launcher + isolated worktrees + monitor + PR/CI/review gates + notification.
- **Partially ready:** runtimes and agents exist, but one or more critical loops are manual or ledger-only.
- **Not wired:** tools may be installed, but no durable dispatch/monitor/review loop exists.

When reporting, separate:

- **Capabilities present** — installed/authenticated tools, named agents, subagent config, Kanban availability, Mission Control/ledger, GitHub/CI access.
- **Currently active** — live tmux sessions, running workers, non-empty registries, cron monitors, queued tasks.
- **Missing automation** — launcher, registry, monitor loop, PR creation, AI reviews, screenshot gates, Telegram-ready notification.
- **Next build slice** — the smallest concrete piece to close the gap.

## Pitfalls

- Do not treat installed CLIs as a working swarm. A coding factory requires a durable loop and proof of execution.
- Do not treat a dashboard/ledger as orchestration unless it can actually dispatch/monitor workers.
- Do not persist one-host setup failures as general facts. Capture the audit pattern and setup fix, not the transient absence of a binary or credential.
- Do not print credential files. For auth, use status/doctor commands with redacted output only.
- If the user asks to stop “last job” before auditing, list scheduled/background jobs, pause the most recently active relevant enabled job, then verify it is paused before moving on.
