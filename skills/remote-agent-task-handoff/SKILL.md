---
name: remote-agent-task-handoff
description: "Use when handing work to an agent on another host."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [handoff, kanban, delegation, remote-hosts, orchestration]
    related_skills: [kanban-workflows, multi-host-hermes-orchestration, hermes-agent-operations]
---

# Remote agent task handoff

## Trigger

- "hand this off to active agent Hermes", "queue it for ops", "get the agent to do it", "run an agent on this".
- Any delegation whose work depends on repos, credentials, build caches or permissions that live on a
  DIFFERENT host from the session that received the request.

This skill is the PLUMBING of a cross-host handoff: which host owns the card, making dispatch actually
happen, and proving a worker picked it up. Decomposition strategy, lane routing and worker lifecycle
duties live in the kanban orchestration umbrella — read that too when the handoff needs more than one
card. Full commands and the briefing template: `references/remote-host-handoff.md`.

## Standing rules

1. **Create the card on the host that owns the work, never as a description on the local board.** A
   card the local dispatcher can claim cannot reach repos that only exist elsewhere, and a handoff
   written up in prose is not a handoff. Decide the owning host first (where the repo, the credential,
   the toolchain, the gbrain engine or the canonical artifact lives).
2. **A card in `ready` is not a card being worked.** Before reporting the handoff as done, check the
   target board for a status past `ready` AND `hermes kanban runs <id>` for a claim plus heartbeats.
   Nothing dispatching means every card sits `ready` forever, which reads as "queued" in a report and
   is actually "this will never happen".
3. **Read the target host's `kanban.dispatch_in_gateway` before assuming the gateway will claim the
   card.** When it is `false`, nothing dispatches unless the standalone `hermes kanban daemon` runs, and
   that daemon refuses to start while a gateway process is up unless given `--force` (the documented
   acknowledgement of the two-dispatcher race, not a workaround).
4. **The standalone dispatcher is a foreground process, not a service.** It is reaped by a host reboot
   and nothing supervises it. Say that explicitly in the handoff instead of implying the queue is
   durable; a silent "it'll get picked up" is the failure this rule exists to prevent.
5. **Assign only to profiles that exist on the target host.** Rosters differ per host and an unknown
   assignee is silently never spawned, so an unassigned-looking card can be one that can never run.
6. **Brief the card like a worker with zero context, then comment the traps.** Absolute host-local
   paths for every repo/tool/reference dir, the canonical artifacts to read first, which supplied
   reference material is OUT of scope, and the environment facts it would otherwise rediscover mid-run
   (a PATH addition a wrapper needs, credential or broker gating, hash-matched approvals, which
   workspace survives completion). Comment right after creating the card — the body is read once at
   spawn, the comment sits beside the run.
7. **Author for re-runs and durability.** An idempotency key makes the same handoff repeatable without
   duplicate cards; JSON output is how the task id is captured for linking and attaching; an attachment
   is how a reference doc crosses hosts; the created-by field records who delegated. The default
   scratch workspace is DELETED on completion — deliverables must be written into a real repo or a
   named directory.
8. **Gate a follow-up card with a parent link, do not bundle sequential work into one card.** "Add the
   check, then fix what it found" is two cards: the child starts `todo` and promotes itself when the
   wiring card is done. That preserves the checkpoint the user asked to inspect, and the fix cannot
   run against a check that does not exist yet.
9. **Report the state you can prove.** "The card exists and the dispatcher is up" and "the worker is on
   it (claim + heartbeat, pid, start time)" are different sentences; use the second only with the run
   evidence, and name anything that must still be done by hand (a reboot will not restart dispatch).
