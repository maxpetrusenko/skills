---
name: agent-teams-exec
description: Use when spawning Agent Teams, teammates or parallel subagents on the mini, when a spawn is denied with a ticket, or before any GUI, browser, repo-write or GPU step that parallel agents share. Guidance only; the fleet scheduler enforces.
---

# agent-teams-exec

Guidance layer. Runtime enforcement (hooks, `fleet` CLI, leases, waker) is authoritative and wins over anything here. Detail: `docs/fleet/scheduler-core.md`, `scheduler-enforcement.md`, `gui-leases.md` in the manager repo.

## When to use what

- One bounded job, or independent reads: a single worker (`implementer`, `researcher`, `codebase-explorer`, `reviewer`, `verifier`).
- Agent Team: 2 to 4 teammates that need a shared task list and messages, each owning a distinct file set or question. Not for one-file edits or serial work.
- Max 2 teams of 2 teammates plus 1 standalone worker at once. More work queues; it does not run faster.
- Team tools (`TaskCreate` and friends) depend on the model and `CLAUDE_CODE_ENABLE_TODO_TOOLS=1` (set on the mini). If they are missing, say so; do not fake a team.

## Admission is automatic

A PreToolUse hook on `Agent` gates every spawn. Do not call `fleet admit` yourself and do not wrap spawns.

If the spawn is denied with a ticket:
1. The task is pending. It is not running and not done. Do not report it done.
2. Do not spawn it again, do not do its work another way, do not start a standalone `claude -p`.
3. Keep working on independent tasks and coordinating existing teammates.
4. Run `fleet ticket wait <id>` as a background Bash (no tokens while it waits; it exits when a slot is reserved).
5. When it exits (or you see "READY"), re-issue exactly the same spawn (same name, description, prompt start).

## Leases (wrap only the GUI step, never the session)

| Need | Use |
|---|---|
| Pointer, keyboard, focus, clipboard | the wrappers: `cua-driver` (already gated on the mini), `fleet-gui run -- cmd` for sign-in and mover scripts |
| Keep Max's screen | Max runs `desktop-reserve [2h]` / `desktop-release`; agents must not take desktop while it is set |
| Chrome lane | `ab-lane` takes `browser:<port>[:<lane>]`; profile-wide: `fleet-browser profile <name> -- cmd`; Playwright: `fleet-browser lane <lane> -- cmd`; account key is taken when the registry row has `account` |
| Headless browser (gstack, headless Playwright) | no lease; keep to 3 at a time |
| Write to a repo | `fleet-repo claim <repo> --worktree [--name N]`, `fleet-repo release`; read-only needs no claim |
| Batch TTS or big local LLM | `fleet-gpu run [--weight 1\|2] -- cmd`; earshot per-reply TTS is never gated |
| Heavy build or test | `fleet lease run heavy-build -- cmd` (one at a time) |

Children inherit `FLEET_LEASE_OWNER`, so a wrapper inside a wrapper does not deadlock. Exit 75 means busy: wait or report `waiting_*`, do not bypass (`FLEET_GUI=off`, `BIZOPS_LIMITS=off` are for Max and drills only). uniclaw is excluded: it keeps its own typing lock and `johto-type-fields`.

## Naming and cleanup

- Name every worker `project-task-worker` (for example `manager-sched-docs-writer`). The name is the ticket key and shows in the status page.
- One owner per file set; claim before writing.
- Finish the team: when work is done, stop the teammates and end the lead. Idle teammates free their slot; a lead left idle can hold units until it exits.
- Release leases you took with `fleet lease release`; `fleet reap` clears dead holders (stale pid, no signal to live processes).

## Measured limits (mini, 16 GB, 10 cores, benchmark 2026-12-05; fixes deployed 12-06, not yet re-measured)

| Workload | Sustainable |
|---|---|
| `claude -p` workers, 1 subagent each | 4 concurrent (3 right after the gate closed); 150 to 358 tasks/h at n=1..4 |
| Agent Teams | 2 teams x 2 teammates + 1 standalone worker, 34 to 40 s, no tickets |
| Headless browsers | 3 (about 75 MB blank page, assume 200 to 300 MB real) |
| Desktop / GUI | 1 at a time, 0.2 s handoff |
| heavy-build | 1, plus up to 2 light workers |
| gpu-tts | 3 parallel Kokoro calls fine alone; do not stack with 4+ workers |
| Hard caps | `llm-worker` 5, active teams 3, one team at most 3 units, disk floor 15 GB (P1) |

Baseline load on the mini is already high (load1 7 to 16), so the gate may close for up to about 90 s; a ticket then resolves on its own.

## Operator commands

`fleet status [--json|--html]`, `fleet queue [--all]`, `fleet prio <id> P0|P1|P2`, `fleet pause|resume|cancel <id>`, `fleet ticket list|wait|cancel <id>`, `fleet lease status`, `fleet desktop reserve [--until 2h]|release|status`, `fleet reap`, `fleet --host mini <args>` from pro.
Status page: https://macbook-pro-5.tail3d8fc4.ts.net:8443/r/fleet-status-maxiclaw.html (rewritten every tick).
Priorities: P0 critical comms and monitors, P1 build and drafting, P2 research and background.

## Host modes

- mini: `enforce`. Spawns can be ticketed.
- pro: `advisory`. Spawns always pass and are counted; the would-be decision goes to `state/sched/logs/advisory.jsonl`. Do not rely on pro to throttle you; stay within the limits above anyway.
- No waker on pro: tickets there advance only when someone runs `fleet ticket wait`.

## BizOps

Same controls, separate lane. BizOps jobs are bounded `claude -p` or shell steps started by cron or the Claude Tasks executor, not Agent Teams. They go through `cron-run-guard --class P0|P1|P2` and `bizops-lease`, which see the same desktop lease and Max's reservation. Do not run BizOps work as a team teammate, and do not edit BizOps-owned files from a team task.
