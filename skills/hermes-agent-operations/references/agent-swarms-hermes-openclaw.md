---
title: Agent swarms in Hermes and OpenClaw
source_session: 2026-04-29
scope: Hermes delegate_task, spawned Hermes processes, OpenClaw multi-agent routing/subagents/cron
---

# Agent swarms in Hermes and OpenClaw

Use this reference when Max asks how to run swarms/agents across Hermes or OpenClaw, or when comparing which runtime should own a multi-agent workflow.

## Grounding shortcuts

When Firecrawl/web_search is quota-blocked, use direct docs endpoints and local checkouts:

```bash
# Hermes local/current docs and code
hermes --version
git -C ~/.hermes/hermes-agent fetch --quiet origin main
git -C ~/.hermes/hermes-agent show origin/main:website/docs/user-guide/features/delegation.md | sed -n '1,270p'
git -C ~/.hermes/hermes-agent show origin/main:hermes_cli/config.py | sed -n '848,892p'

# OpenClaw docs index and markdown pages
python3 - <<'PY'
import urllib.request
for u in [
  'https://docs.openclaw.ai/llms.txt',
  'https://docs.openclaw.ai/concepts/multi-agent.md',
  'https://docs.openclaw.ai/tools/subagents.md',
  'https://docs.openclaw.ai/tools/multi-agent-sandbox-tools.md',
  'https://docs.openclaw.ai/automation/standing-orders.md',
  'https://docs.openclaw.ai/automation/cron-jobs.md',
]:
    print('\n###', u)
    print(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent':'Mozilla/5.0'}), timeout=20).read(4000).decode('utf-8','replace'))
PY
```

## Hermes lanes

### 1. `delegate_task`: bounded in-turn subagents

Use for quick parallel reasoning, research, code review, independent probes, and context isolation within the current parent turn.

Key properties from current Hermes docs/code:
- Subagents start with a fresh conversation; they know only what is passed via `goal` and `context`.
- Only final summaries return to the parent context.
- Batch mode defaults to 3 concurrent children via `delegation.max_concurrent_children` or `DELEGATION_MAX_CONCURRENT_CHILDREN`.
- `delegate_task` is synchronous and not durable. Interrupting the parent interrupts active children.
- Leaf children cannot call `delegate_task`, `clarify`, `memory`, `send_message`, or `execute_code`.
- Nested orchestration is opt-in: pass `role="orchestrator"` and raise `delegation.max_spawn_depth` above the default `1`. Supported depth is clamped to 1-3.
- Cost scales multiplicatively. Width 3 / depth 3 can create up to 27 leaf agents.

Useful config shape:

```yaml
delegation:
  max_iterations: 50
  child_timeout_seconds: 600
  max_concurrent_children: 3
  max_spawn_depth: 1
  orchestrator_enabled: true
  reasoning_effort: ""
  model: ""      # empty = inherit parent
  provider: ""   # empty = inherit parent
  inherit_mcp_toolsets: true
  subagent_auto_approve: false
```

For nested orchestration:

```yaml
delegation:
  max_spawn_depth: 2
  max_concurrent_children: 3
  orchestrator_enabled: true
```

Then instruct the parent to spawn an orchestrator child explicitly, not just generic workers.

### 2. Spawned Hermes processes: durable-ish independent agents

Use when work should outlive the current turn or needs a fully independent process.

```bash
# One-shot
hermes chat -q 'Research X and write results to ~/reports/x.md' -Q

# Interactive via tmux
 tmux new-session -d -s agent1 -x 120 -y 40 'hermes'
 tmux send-keys -t agent1 'Do the task and persist artifacts under ~/reports' Enter
 tmux capture-pane -t agent1 -p

# Code agents should use isolated worktrees
hermes -w
```

For recurring autonomous wakeups, use Hermes cron instead of spawning ad-hoc long-running agents.

## OpenClaw lanes

### 1. Persistent multi-agent routing

OpenClaw's native multi-agent model is closer to a persistent agent crew. Each agent has its own workspace, `agentDir`, session store, auth profiles/config, persona/bootstrap files, routing bindings, and optional sandbox/tool policy.

Core commands:

```bash
openclaw agents list --bindings
openclaw agents add researcher --workspace ~/.openclaw/workspace-researcher --non-interactive
openclaw agents add builder --workspace ~/.openclaw/workspace-builder --non-interactive
openclaw agents bind --agent researcher --bind telegram:research
openclaw agent --agent researcher --message 'Summarize the docs'
```

Do not reuse `agentDir` across agents. Auth is per-agent; if credentials must be copied, copy only portable static API-key/token profiles, not OAuth refresh tokens casually.

### 2. OpenClaw subagents

OpenClaw has background sub-agent runs spawned from an existing agent run. They use session keys like `agent:<agentId>:subagent:<uuid>`, are tracked as background tasks, and announce completion back to requester chat.

Slash surface:

```text
/subagents list
/subagents kill <id|#|all>
/subagents log <id|#> [limit] [tools]
/subagents info <id|#>
/subagents send <id|#> <message>
/subagents steer <id|#> <message>
/subagents spawn <agentId> <task> [--model <model>] [--thinking <level>]
```

Underlying tool: `sessions_spawn`.

Important details:
- Native subagents default to isolated context; `context: "fork"` copies/forks current transcript and should be used sparingly.
- Defaults can live under `agents.defaults.subagents.model`, `.thinking`, and `.runTimeoutSeconds`.
- `sessions_spawn` does not take delivery params; delivery should happen from the spawned run or via session/message tools.
- Discord currently has the strongest persistent thread-bound subagent flow.

### 3. OpenClaw standing orders + cron

Best for autonomous programs. Put durable authority/scope in workspace `AGENTS.md`, then schedule with `openclaw cron`.

OpenClaw workspace bootstrap files include `AGENTS.md`, `SOUL.md`, `TOOLS.md`, `IDENTITY.md`, `USER.md`, `HEARTBEAT.md`, `BOOTSTRAP.md`, and `MEMORY.md`.

Cron facts:
- Runs inside Gateway.
- Jobs persist at `~/.openclaw/cron/jobs.json`.
- Runtime state is in `~/.openclaw/cron/jobs-state.json`.
- Run history is `~/.openclaw/cron/runs/<jobId>.jsonl`.
- Isolated cron sessions are fresh and clean up tracked browser/process state where possible.

Example:

```bash
openclaw cron add \
  --name 'Daily repo triage' \
  --cron '0 9 * * 1-5' \
  --tz 'America/New_York' \
  --session isolated \
  --message 'Execute Daily Repo Triage per standing orders. Verify results and report summary.' \
  --announce
```

## Recommendation heuristic

- Hermes `delegate_task`: bounded, in-turn, high-context-control parallelism.
- Spawned Hermes/tmux/worktrees: independent/durable local agent processes.
- Hermes cron: recurring autonomous Hermes wakeups.
- OpenClaw multi-agent: persistent named agents, channel routing, per-agent identity/state/tooling.
- OpenClaw subagents: chat-native background child runs and thread-bound supervision.
- OpenClaw standing orders + cron: durable autonomous programs.

For Max's current setup, the clean split is: Hermes as sharp operator/orchestrator for bounded delegation; OpenClaw as persistent multi-agent runtime for named crews and channel/cron-driven autonomy.
