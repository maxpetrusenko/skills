---
name: autonomous-coding-agents
description: Umbrella for delegating software work to external autonomous coding CLIs such as Codex, Claude Code, OpenCode, and Kanban-specific coding lanes.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [autonomous-agents, codex, claude-code, opencode, delegation, coding]
---

# Autonomous Coding Agents

Use this when Hermes should delegate implementation, review, or repo exploration to an external coding agent process rather than doing every command in the parent session.

## Choose the right lane

- **Codex CLI**: use for OpenAI Codex-backed implementation/review lanes, especially isolated worktree work.
- **Claude Code CLI**: use when Claude Code is installed/configured and the task benefits from its repo-editing workflow.
- **OpenCode CLI**: use for OpenCode-based feature work or PR review.
- **Kanban Codex lane**: use when a Hermes Kanban worker is assigning a single isolated implementation card to Codex while Hermes remains the orchestrator.

## Parent responsibilities

1. Pass a self-contained prompt: repo path, branch/base, constraints, tests, expected artifact, and what not to touch.
2. Use isolated worktrees or clearly separated branches for agents that edit code.
3. Require the child agent to return verifiable handles: changed files, test output, commit/PR URL, or report path.
4. Verify results yourself before telling the user work is complete.
5. Keep secrets out of delegated prompts unless the user explicitly authorized that agent/environment.

## Standard delegation workflow

1. Inspect repo state and decide whether external delegation is warranted.
2. Prepare a bounded task prompt with acceptance criteria and verification commands.
3. Start the CLI in a tracked process/session; for long work use tmux/background process with completion notification.
4. Poll/read the final report, then inspect diffs and run checks locally.
5. Integrate or reject the child output; do not blindly trust its self-report.

## Pitfalls

- Do not spawn an external agent just to run one command.
- Do not let multiple agents edit the same branch/files without coordination.
- Do not report success from the child summary alone; verify real filesystem/git/test state.
- If credentials, browser sessions, or paid APIs are needed, confirm scope before handing access to an external CLI.


## Absorbed narrow skills

- `claude-code` → see `references/claude-code--absorbed-skill.md`; use this umbrella for the class-level workflow.
- `codex` → see `references/codex--absorbed-skill.md`; use this umbrella for the class-level workflow.
- `opencode` → see `references/opencode--absorbed-skill.md`; use this umbrella for the class-level workflow.
- `kanban-codex-lane` → see `references/kanban-codex-lane--absorbed-skill.md`; use this umbrella for the class-level workflow.
