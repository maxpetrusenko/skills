---
name: coding-agent-delegation
description: Orchestrate external AI coding agents (Claude Code, Codex, OpenCode) from Hermes terminal. Covers CLI setup, auth, PTY/TUI patterns, print-mode delegation, background sessions, PR reviews, parallel worktrees, and cross-provider routing. Load this when delegating coding tasks to any external autonomous coding agent.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [coding-agent, delegation, claude-code, codex, opencode, terminal, orchestration, pr-review]
    related_skills: [hermes-agent, subagent-driven-development, systematic-debugging]
---

# Coding Agent Delegation

## Overview

Use this umbrella skill when orchestrating external autonomous coding agents from Hermes terminal — Claude Code (Anthropic), Codex (OpenAI), or OpenCode (open-source). Covers installation, authentication, interaction patterns (PTY/TUI vs print-mode), background sessions, PR reviews, parallel worktrees, and provider routing.

For spawning Hermes-native subagents, use `subagent-driven-development`. For in-session planning vs execution, use `plan` or `writing-plans`.

## Shared Patterns

### When to Use External Coding Agents vs Hermes Subagents

| Use case | Tool |
|----------|------|
| Quick bounded coding task (single file, small fix) | External coding agent via `terminal` |
| Multi-step feature requiring iteration and human review | External coding agent with PTY/tmux |
| Long-running autonomous work with progress monitoring | External coding agent in background mode |
| Spawning parallel workers across repos | External coding agent with worktrees |
| In-session planning without execution | `plan` skill |
| Full implementation with subagent-per-task handoff | `subagent-driven-development` |

### Key Rule: Always use `pty=true` for Interactive TUI Sessions

All three coding agents (Claude Code, Codex, OpenCode) are interactive terminal/TUI apps. Without `pty=true` in the terminal call, they hang waiting for terminal input. Only `opencode run` and `claude -p` / `codex exec` (non-interactive modes) work without PTY.

## Authentication

All three agents need auth before use:

```bash
# Claude Code
claude auth login --console   # API key billing
claude auth status --text

# Codex
codex auth login              # OAuth via codex CLI
# Or set OPENAI_API_KEY env var

# OpenCode
opencode auth login           # OAuth or API key
opencode auth list            # verify
```

For Hermes-managed Codex OAuth, use `hermes auth add openai-codex`. Standalone Codex CLI may use `~/.codex/auth.json` independently.

## PTY/TUI Orchestration

All interactive sessions require tmux for reliable orchestration:

```bash
# Start a named tmux session
tmux new-session -d -s <name> -x 140 -y 40

# Send commands
tmux send-keys -t <name> 'claude' Enter

# Monitor
tmux capture-pane -t <name> -p -S -50

# Send follow-up
tmux send-keys -t <name> 'Fix the auth module' Enter

# Exit (Ctrl+C or kill)
tmux send-keys -t <name> $'\x03'
tmux kill-session -t <name>
```

### Claude Code PTY Notes

Claude Code presents two dialogs on first launch:
1. **Workspace trust** — default "Yes, I trust this folder" → just Enter
2. **Permissions bypass** (only with `--dangerously-skip-permissions`) — default is "No, exit" → must Down then Enter to accept

```bash
# Robust pattern for permissions bypass
tmux send-keys -t claude-work 'claude --dangerously-skip-permissions "your task"' Enter
sleep 4 && tmux send-keys -t claude-work Enter          # trust dialog
sleep 3 && tmux send-keys -t claude-work Down && sleep 0.3 && tmux send-keys -t claude-work Enter  # permissions
```

After first trust acceptance for a directory, the trust dialog won't recur.

### OpenCode PTY Notes

- Do NOT use `/exit` — it opens an agent selector dialog. Use Ctrl+C (`\x03`) to exit.
- Enter may need to be pressed twice to submit in the TUI.
- Interactive sessions: `opencode` with `background=true, pty=true`
- Non-interactive: `opencode run '...'` (no pty needed)

### Codex PTY Notes

Codex requires being inside a git repository — it refuses to run outside one. For scratch work:

```bash
cd $(mktemp -d) && git init && codex exec 'Build a snake game'
```

## Print/Exec Mode (Non-Interactive, Preferred for Most Tasks)

```bash
# Claude Code print mode
claude -p 'Add error handling to API calls in src/' --allowedTools 'Read,Edit' --max-turns 10

# Codex exec mode
codex exec 'Add dark mode toggle to settings'

# OpenCode run mode
opencode run 'Add retry logic to API calls and update tests'
```

Print/exec mode skips all interactive dialogs — ideal for automation and scripting. Always set `--max-turns` in print mode to prevent runaway loops.

## Background Sessions (Long Tasks)

```bash
# Start Claude Code in background
terminal(command="claude -p 'Refactor the auth module'", workdir="~/project", background=true)

# Start Codex in background
terminal(command="codex exec --full-auto 'Refactor auth'", workdir="~/project", background=true, pty=true)

# Start OpenCode in background
terminal(command="opencode", workdir="~/project", background=true, pty=true)

# Monitor
process(action="poll", session_id="<id>")
process(action="log", session_id="<id>")

# Send input if needed
process(action="submit", session_id="<id>", data="yes")
```

## PR Reviews

```bash
# Claude Code PR review
cd /path/to/repo && git diff main...feature-branch | claude -p 'Review for bugs, security, style'

# Claude Code from PR number
claude -p 'Review this PR' --from-pr 42 --max-turns 10

# Codex PR review
REVIEW=$(mktemp -d) && git clone https://github.com/user/repo.git $REVIEW
cd $REVIEW && gh pr checkout 42 && codex review --base origin/main

# OpenCode PR review
opencode pr 42   # interactive
opencode run 'Review this PR vs main. Report bugs and test gaps.'   # one-shot
```

For safe isolation, clone to a temp directory before reviewing.

## Parallel Worktrees

```bash
# Create worktrees for parallel issue fixing
git worktree add -b fix/issue-78 /tmp/issue-78 main
git worktree add -b fix/issue-99 /tmp/issue-99 main

# Launch agents in each worktree
terminal(command="claude -p 'Fix issue #78' --max-turns 10", workdir="/tmp/issue-78", background=true)
terminal(command="codex exec 'Fix issue #99'", workdir="/tmp/issue-99", background=true, pty=true)

# After completion, push and create PRs
gh pr create --head fix/issue-78 --title 'fix: ...'

# Cleanup
git worktree remove /tmp/issue-78
```

## Provider Routing (OpenCode-Specific)

OpenCode supports multiple providers. For Max's setup, priority is:
1. **MiniMax via local gateway** (free, fast): `openai/qwen3:8b` or `openai/gemma4`
2. **Z.AI** (already authed): `zai/glm-4-6`
3. **Anthropic Sonnet** (limited free tier)

```bash
export OPENAI_API_KEY="..."
export OPENAI_BASE_URL="https://llm.maxpetrusenko.com/v1"
opencode run 'Task description' --model openai/qwen3:8b
```

For automated PR pipelines with OpenCode, see `references/pr-pipeline-architecture.md`.

## Slash Commands Reference

| Agent | Interactive Commands |
|-------|---------------------|
| Claude Code | `/review`, `/security-review`, `/plan`, `/compact`, `/model`, `/help` |
| Codex | No slash commands in exec mode; interactive mode has `/goal` support |
| OpenCode | Tab (switch agents), Ctrl+P (command palette), Ctrl+C (exit) |

## Common Pitfalls

1. **No `pty=true` for TUI sessions** → agent hangs
2. **Codex outside git repo** → refuses to run; use `mktemp -d && git init` for scratch
3. **OpenCode `/exit`** → opens agent selector; use Ctrl+C
4. **`--dangerously-skip-permissions` default is "No"** → must Down+Enter for Claude Code
5. **No `--max-turns` in print mode** → runaway loops possible
6. **Stale auth tokens** → verify with `claude auth status`, `opencode auth list`
7. **PATH resolves wrong binary** → use explicit path (`$HOME/.opencode/bin/opencode`) when needed

## Sub-skill Details

### Claude Code
Full reference: the `claude-code` skill covers print-mode deep-dive, structured JSON output, JSON schema extraction, MCP integration, hooks, Claude Code-specific slash commands, worktree patterns, and cost optimization.

### Codex
Full reference: the `codex` skill covers exec patterns, `/goal` machinery, `--full-auto` vs `--yolo` flags, worktree parallelism, batch PR reviews, and background session management.

### OpenCode
Full reference: the `opencode` skill covers auth patterns, TUI keybindings, session resumption, provider routing, automated PR pipeline architecture, and verification smoke tests.

When a task specifically involves one agent's unique capabilities, load that sub-skill for detailed reference. When orchestrating generically or choosing between agents, use this umbrella.