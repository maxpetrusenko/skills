# Claude Code / Claw Code team and observer patterns

Source: delegated no-extract inspection of:
- `/Users/maxpetrusenko/Desktop/Projects/claudeCodeSrc.zip`
- `/Users/maxpetrusenko/Desktop/Projects/claw-code-main.zip`

Date: 2026-05-03

## Claude Code patterns

Targeted files included coordinator mode, AgentTool, TeamCreateTool, SendMessageTool, teammate mailbox, task management, swarm/in-process teammate helpers, plan/explore agents, and agent summary service.

Observed patterns:
- explicit coordinator mode: parent delegates research, implementation, and verification; parent synthesizes and communicates;
- async workers are task objects with IDs, status, abort controller, result/error, progress, messages, pending messages, output path, and lifecycle;
- `SendMessage` steering is queued and delivered at safe tool/turn boundaries, not injected arbitrarily mid-run;
- stopped/evicted agents can be resumed from transcript/output state;
- unified priority queue separates user input, task notifications, system messages, and orphaned permissions;
- lightweight agent summaries run periodically without tools and avoid overlap;
- visible steerable worker panel exposes status/progress and steering affordances;
- teams combine task lists, owners, mailbox messaging, idle notifications, and shutdown/control messages;
- permission requests bubble to the leader/controller;
- explore/plan/verification roles are separated from implementation.

Hermes implication:
- model parent as controller, not worker;
- model workers/observers as task objects with IDs, status, output, logs, cancellation, and queued steering;
- observer remains advisory/read-only by default;
- steering should be queued at safe checkpoints;
- parent must synthesize worker findings into concrete follow-up instructions.

## Claw Code patterns

Targeted files included Rust runtime conversation/hooks/config/prompt/plugins/tools/commands and reference_data snapshots for AgentTool/team memory.

Observed patterns:
- role-based `Agent` tool creates subagent ID, output markdown, manifest JSON, running status, and a named background thread;
- subagent roles have explicit system prompt and tool allowlists: Explore, Plan, Verification, guide/statusline/default;
- runtime PreToolUse/PostToolUse hooks can observe, deny, or modify tool feedback;
- plugin manifests include permissions, lifecycle, hooks, tools, and commands;
- layered standing orders/config discovery loads user/project/local instructions with budgets;
- slash commands expose status/config/memory/diff/session/plugin/agents/skills/debug surfaces;
- background workers should not drop stdout/stderr; use managed lifecycle/logging instead;
- self-improvement exists more as audit/proposal scaffolding than safe autonomous mutation.

Hermes implication:
- observer-sidecar can be implemented as hook-like feedback: PreToolUse only for narrow guardrails, PostToolUse for most observations;
- delegated workers need manifests and recoverable outputs;
- self-improvement should produce proposed patches with provenance, not silently mutate prompts;
- standing orders should separate human-authored rules from observer-generated proposals.

## Operational rule

Observer recommends. Parent decides. Parent either applies the recommendation, queues steering at a checkpoint, stops/replans, or records why it ignored the note.
