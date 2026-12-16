---
name: kanban-workflows
description: "Umbrella for Hermes Kanban orchestration and worker execution: decomposing work into cards, routing lanes, avoiding temptation traps, and completing worker lifecycle duties."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [kanban, orchestration, workers, task-routing]
---

# Kanban Workflows

Use this when operating Hermes Kanban as either an orchestrator or a worker.

## Orchestrator lane

- Decompose outcomes into bite-sized cards with clear acceptance criteria.
- Route implementation to the correct lane instead of doing everything in the controller.
- Keep the board honest: one owner per card, visible blockers, and no hidden side work.
- Verify worker output before moving cards to done.

## Worker lane

- Read the card, acceptance criteria, and linked context before editing.
- Make the smallest complete change that satisfies the card.
- Run the requested checks, report exact outputs, and surface blockers early.
- Do not expand scope just because adjacent work is visible.

## Codex lane

When a Kanban worker wants a Codex implementation lane, use the autonomous coding-agent pattern: pass a self-contained prompt, isolate worktree/branch state, and verify child output before closing the card.

## Verification checklist

- [ ] Board/card state reflects reality.
- [ ] One lane owns each active task.
- [ ] Acceptance criteria are testable.
- [ ] Worker output includes artifacts and real verification output.


## Absorbed narrow skills

- `kanban-orchestrator` → see `references/kanban-orchestrator--absorbed-skill.md`; use this umbrella for the class-level workflow.
- `kanban-worker` → see `references/kanban-worker--absorbed-skill.md`; use this umbrella for the class-level workflow.
