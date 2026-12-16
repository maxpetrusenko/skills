# Composable Skill Substrate

Reusable primitive for designing skills, subagents, and workflows as composable units.

## Use

Load this skill when turning repeated agent behavior into a reusable skill or when refactoring large prompt workflows into smaller units.

## Core Shape

```text
unit -> inputs -> local reasoning -> child units -> state owner -> effects -> proof gate -> output
```

## Files

- `SKILL.md` - runtime instructions for agents.
- `templates/composable-unit.md` - copyable schema.
- `references/react-substrate-principles.md` - React-to-agent mapping.
- `examples/hermes-x-post-learning-unit.md` - filled golden example.
- `examples/prompt-blob-to-unit.md` - bad prompt blob converted into units.
- `scripts/validate_unit.py` - parsed YAML and semantic validator.
- `tests/invalid-empty-fields.md`, `tests/invalid-kind.md`, `tests/invalid-adversarial-todo.md`, `tests/invalid-high-risk-no-approval.md`, `tests/invalid-weak-approval.md`, `tests/invalid-vague-command.md`, `tests/invalid-spoofed-approval.md`, `tests/invalid-thread-truth.md`, `tests/invalid-destructive-proof-command.md`, `tests/invalid-mutating-neighbor-commands.md`, `tests/invalid-conversation-truth.md`, `tests/invalid-prose-approval-evidence.md`, `tests/invalid-compound-proof-command.md`, `tests/invalid-redirection-proof-command.md` - negative fixtures.
- `scripts/run_100_eval.py` - packaged 100 positive plus adversarial eval.

## Verify

```bash
python3 scripts/validate_unit.py examples/hermes-x-post-learning-unit.md
! python3 scripts/validate_unit.py tests/invalid-kind.md
python3 scripts/run_100_eval.py --out-dir /tmp/composable-skill-substrate-eval
```

## Status

Polished authoring primitive with examples, parsed YAML validation, structured high-risk approvals, approval-pointer checks, read-only proof-command validation, GraphQL file-query rejection, structural-signature eval diversity, shipped-example validation, and mutation-based adversarial evals. Not yet runtime-enforced by Hermes routing.
