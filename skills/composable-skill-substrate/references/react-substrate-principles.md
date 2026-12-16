# React Substrate Principles For Agents

## Source Lesson

React became durable because it gave developers a stable compositional grammar:

- components as the unit;
- UI as a tree;
- props as explicit inputs;
- state with ownership;
- render as calculation;
- commit as host mutation;
- effects as boundary crossings;
- rules that keep the system analyzable.

The transferable lesson:

```text
Durable platforms win less by having the best implementation at one moment, and more by giving people a grammar they can safely compose everywhere.
```

## Agent Mapping

| React | Agent substrate |
| --- | --- |
| component | skill, subagent, workflow unit |
| props | task, context, constraints |
| render | plan, reasoning, artifact draft |
| commit | file edits, tool calls, external actions |
| state | memory, repo docs, task plan, runtime progress |
| lifted state | manager brain, GBrain, source docs, parent workflow |
| effects | sends, posts, deploys, deletes, migrations, secret access |
| rules of hooks | skill invocation and tool-use constraints |
| tree | parent workflow composing child units |

## Practical Consequences

### Skills

Skills should be predictable units, not prompt dumps. A strong skill has:

- specific trigger phrases;
- a bounded job;
- clear inputs;
- explicit side-effect rules;
- references/templates for progressive disclosure;
- proof gate before completion.

### Subagents

Subagents should receive complete inputs and return bounded outputs. The parent agent should own shared state, final commits, and side effects.

### Workflows

Workflows should make the tree visible:

```text
parent workflow
  child: research
  child: plan
  child: implement
  child: verify
  child: review
```

Each child can be swapped without rewriting the whole system.

### Memory

Treat durable memory like lifted state. Do not let every child mutate it independently. The parent decides what becomes durable after verification.

### Effects

Tool calls are commits. External writes are effects. Keep them observable, gated, and verified.

## Readiness Ladder

| Level | State |
| --- | --- |
| 0 | idea only |
| 1 | note exists |
| 2 | template exists |
| 3 | skill exists and can be loaded |
| 4 | skill is used in one real workflow |
| 5 | routing or linting enforces it |

This skill reaches level 3. Level 4 requires using it on a real workflow. Level 5 requires Hermes or registry enforcement.

