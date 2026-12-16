---
name: composable-skill-substrate
description: This skill should be used when the user asks to "make this agent workflow composable", "turn this into a primitive", "design a skill substrate", "refactor prompt blobs into skills", "create a reusable agent workflow", or apply the React substrate lesson to Hermes skills, plugins, subagents, or agent architecture.
version: 0.1.0
author: Max Petrusenko
license: MIT
platforms: [linux, macos, windows]
risk: low
source: local
metadata:
  hermes:
    tags: [skills, agents, composition, substrate, workflows]
    related_skills: [skill-development, subagent-driven-development, agent-learning-loop, verification-before-completion]
---

# Composable Skill Substrate

Use this skill to design skills, subagents, and workflows as composable units instead of large prompt blobs.

The model comes from the React lesson: durable systems win when they create a stable grammar others can safely compose. For agents, the grammar is:

```text
unit -> inputs -> local reasoning -> child units -> state owner -> effects -> proof gate -> output
```

## Core Primitive

Treat every skill, subagent, and workflow as a `Composable Skill Unit`.

```yaml
unit: <stable unit name>
kind: <skill | subagent | workflow>
purpose: <one job>
inputs:
  user_ask: <task>
  required_context: [<files, docs, source pointers>]
  allowed_tools: [<tool names>]
  constraints: [<boundaries>]
  approvals_required:
    - effect: <git | external message | prod/deploy | secret/auth | scheduled job>
      granted_by: <Max | user | human approver | approval broker>
      evidence: <thread, message, broker, ticket, or approval record>
state_owner:
  durable_truth: <repo docs, manager brain, skill registry, external source>
  runtime_progress: <thread log or local artifact>
  external_state: <source system of record>
children:
  - name: <child unit>
    job: <bounded job>
    input_contract: [<inputs>]
    output_contract: [<outputs>]
effects:
  file_writes: []
  git: []
  external_messages: []
  deploys_or_prod: []
  secrets_or_auth: []
  scheduled_jobs: []
proof_gate:
  commands: [<read-only proof commands>]
  artifacts: [<paths or records>]
  live_checks: [<current-state checks>]
  review: <review gate>
  blocked_if_missing: [<missing proof blockers>]
output:
  primary_artifact: <artifact>
  summary_shape: <fields returned>
  handoff: <handoff content>
```

## When To Use

Use this before:

- creating a new skill;
- refactoring an existing skill;
- decomposing a multi-agent workflow;
- designing Hermes plugins or skill bundles;
- turning repeated agent behavior into a reusable primitive;
- reviewing whether an agent system is a substrate or just a feature.

Do not use this for one-off answers, tiny shell checks, or ordinary code edits unless the work is becoming a reusable agent workflow.

## Workflow

### 1. Name The Unit

Name one unit with one job.

Good:

```text
skill: pr-feedback-responder
job: turn resolved PR comments into concise maintainer replies
```

Bad:

```text
skill: do-github-and-tests-and-docs-and-release
```

If the name needs "and", split it.

### 2. Define Inputs

List only the inputs the unit needs to reason locally:

- user ask;
- target repo or path;
- relevant docs or runbooks;
- tools allowed;
- constraints and approval gates;
- evidence already gathered.

Avoid ambient context. If another unit needs it too, lift it into a shared state owner.

### 3. Assign State Ownership

Decide where truth lives.

Use this mapping:

| State | Owner |
| --- | --- |
| source code and tests | target repo |
| task plan and handoff | repo docs or output artifact |
| durable workflow knowledge | manager brain or skill registry |
| runtime progress | thread, session log, Hermes state |
| user approval | explicit message or broker record |
| external side effect proof | live CLI/API/browser evidence |

Never leave durable truth only in chat.

### 4. Compose A Tree

Represent the workflow as a tree of units.

```text
workflow
  research-source
  plan-slice
  implement-slice
  verify-slice
  review-output
```

The parent owns shared state and decides what gets committed. Children receive bounded inputs and return bounded outputs.

### 5. Mark Effects

Classify every boundary operation as an effect:

- file write;
- Git commit or push;
- email, post, DM, reply;
- deploy, migration, production write;
- purchase, payment, secret access;
- cron, automation, scheduled job.

Effects require explicit gates. Higher-risk effects require approval and proof.

### 6. Define Proof Gate

Every unit needs a proof gate before completion.

Examples:

- file exists and matches template;
- tests or lint pass;
- CLI output confirms state;
- browser screenshot verifies UI;
- `gh` confirms PR/CI state;
- secret scan returns no sensitive values;
- reviewer/subagent approves;
- user-facing artifact is saved in the right output path.

If proof cannot run, output the exact missing proof instead of claiming done.

### 7. Return A Stable Output

Each unit returns one clear artifact:

- Markdown plan;
- patch;
- review findings;
- verified command output summary;
- prompt for another agent;
- memory proposal;
- handoff.

Avoid mixed outputs that require the caller to parse intentions.

## Design Checks

Before calling a unit polished, answer:

1. Can another agent use it without reading unrelated memories?
2. Is the unit small enough to reason about locally?
3. Is the state owner explicit?
4. Are side effects named and gated?
5. Are child units optional and replaceable?
6. Is there a copyable template?
7. Is there a proof gate?
8. Does it create reusable grammar, not just a one-off feature?

If two or more answers are no, keep refining.

## Resources

Load only the resource needed for the current task:

- `templates/composable-unit.md` - load when creating a new unit from scratch.
- `references/react-substrate-principles.md` - load when explaining the React-to-agent substrate analogy.
- `examples/hermes-x-post-learning-unit.md` - load when converting research/social-source work into reusable learning.
- `examples/prompt-blob-to-unit.md` - load when refactoring a vague prompt blob.
- `scripts/validate_unit.py` - run on any proposed concrete unit.
- `tests/invalid-empty-fields.md`, `tests/invalid-kind.md`, `tests/invalid-adversarial-todo.md`, `tests/invalid-high-risk-no-approval.md`, `tests/invalid-weak-approval.md`, `tests/invalid-vague-command.md`, `tests/invalid-spoofed-approval.md`, `tests/invalid-thread-truth.md`, `tests/invalid-destructive-proof-command.md`, `tests/invalid-mutating-neighbor-commands.md`, `tests/invalid-conversation-truth.md`, `tests/invalid-prose-approval-evidence.md`, `tests/invalid-compound-proof-command.md`, `tests/invalid-redirection-proof-command.md` - run after validator changes.
- `scripts/run_100_eval.py` - run after validator or schema changes.

## Validation

Run the validator on any proposed unit before calling it reusable:

```bash
python3 scripts/validate_unit.py examples/hermes-x-post-learning-unit.md
! python3 scripts/validate_unit.py tests/invalid-kind.md
python3 scripts/run_100_eval.py --out-dir /tmp/composable-skill-substrate-eval
```

Minimum pass:

- all top-level fields present;
- `inputs`, `state_owner`, `effects`, `proof_gate`, and `output` have required subfields;
- at least one named child exists;
- proof commands are not empty.

Semantic pass:

- YAML parses through PyYAML or Ruby Psych, not regex;
- `kind` is `skill`, `subagent`, or `workflow`;
- durable truth is not chat/thread/session-only;
- durable truth names a persistent owner such as repo docs, registry, brain, database, artifact, or external source;
- high-risk effects require a real approval field;
- high-risk approvals must be structured mappings tied to each effect class;
- high-risk approval evidence must include a pointer shape such as `thread://...`, a URL, ticket ID, message ID, broker record, or approval record;
- proof commands are concrete, read-only, and not placeholders;
- destructive or mutating proof commands such as force pushes, `git reset`, `git clean`, `sed -i`, `sed --in-place`, release deletes, mutating `curl`, curl output writes, deploys, migrations, `curl | bash`, shell chaining, redirection, command substitution, `rg --pre`, git output writes, and nested `ssh` mutations are rejected;
- `gh api graphql` proof commands must use inline read-only query fields; file-loaded queries such as `query=@file.graphql` and GraphQL mutations are rejected;
- durable truth cannot be chat, thread, session, or running-thread truth;
- weak approvals such as `yes` and vague proof commands such as `do the thing` are rejected;
- TODO/TBD/FIXME/fake/vibes/lorem text is rejected;
- adversarial fixtures fail as expected.
- static validation checks pointer shape, not whether the referenced approval record exists; live proof still has to verify the pointer when executing the unit.

## Output Shape

When applying this skill, return:

```text
Unit:
Tree:
State owner:
Effects:
Proof gate:
Output:
Readiness:
Next use:
```
