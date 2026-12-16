# Vertical improvement lane

Source: Max correction, 2026-05-02: worthy commands should improve the operating lane, not only complete the surface task.

## Rule

For a worthy command, run two lanes:

1. **Parent execution lane**: complete the user's requested task with proof and verification.
2. **Vertical improvement lane**: in parallel or immediately after, search prior attempts/origins, inspect current workflow/subagent behavior, and propose or safely patch improvements.

This is future-proofing. The system should get better while doing real work.

## Trigger

Use when the ask is:

- non-trivial
- recurring
- operationally important
- likely to reveal workflow drift
- related to Hermes/subagents/cron/browser/social workflows/research/deployments
- a correction from Max
- a failure diagnosis or postmortem
- a command that touches durable state or user-visible side effects

Skip or keep tiny for obvious one-liners where the improvement lane would be noise.

## Parent lane duties

- Execute the requested task.
- Preserve speed and completion.
- Keep action proof, verification proof, and diagnosis separate.
- Do not let meta-work block the main task unless it prevents immediate failure.

## Improvement lane duties

- Search prior sessions, memory, manager docs, skills, and current artifacts for origins/tries.
- Inspect how the current lane/subagent/tooling behaved.
- Identify reusable improvements: prompt patch, skill patch, manager runbook, script, test, cron prompt change, or memory update.
- Patch immediately when safe and in scope.
- If patching is risky or broad, return exact patch suggestions and evidence.

## Output shape

```text
Task result:
- action_proof=<path/id/url/sha/log>
- verification=<passed|partial|failed>

Vertical improvement:
- origins_checked=<sessions/files/skills>
- improvement=<what changed or should change>
- changed=<paths/slugs/memory entries>
- remaining=<one next repair if any>
```

## Subagent pattern

When useful, delegate one bounded subagent:

```text
Goal: Inspect prior attempts/origins and current workflow behavior for <task>. Recommend one or more durable improvements. Do not perform user-visible side effects. Return concise patch suggestions and evidence.
```

Parent decides what to patch and verifies writes.

## Pitfalls

- Do not turn every tiny request into a ceremony.
- Do not bury the task result under meta-analysis.
- Do not let subagents claim side effects without verifiable handles.
- Do not save transient task progress as memory.
- Do not forget prior origins: search before inventing a new doctrine.
