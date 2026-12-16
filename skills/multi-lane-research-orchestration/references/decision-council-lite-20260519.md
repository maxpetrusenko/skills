# Decision Council Lite Pattern (2026-05-19)

## Source session

Max asked Hermes to try a LinkedIn-promoted Claude skill called `llm-council`. The downloaded artifact contained a single `SKILL.md` that implements:

- 5 advisors: Contrarian, First Principles, Expansionist, Outsider, Executor
- 5 anonymous peer reviewers
- chairman synthesis
- default HTML report + markdown transcript artifacts

Hermes ran the pattern on the decision: should Max/Hermes adopt the skill as-is, port it, or ignore it?

## Durable lesson

Do not treat synthetic multi-persona agreement as objective rigor. The useful primitive is smaller:

> force structured disagreement before synthesis, then tie the synthesis to evidence gaps, next action, and kill criteria.

For Max/Hermes, the full 5+5+chairman flow is usually too much ceremony. Hermes already has delegate_task, review lanes, multi-lane orchestration, and cross-modal review. Port the primitive, not the package.

## Recommended default: council-lite

Trigger only when there is a real decision or tradeoff with stakes, uncertainty, or strategic consequence.

Default lanes:

1. Contrarian / failure lane
   - What is wrong, brittle, wasteful, self-deceptive, or likely to fail?
2. Executor lane
   - What is the fastest viable action? What blocks execution Monday morning?
3. Evidence auditor / assumption stripper lane
   - What must be true? What facts would change the decision? What should be checked before debate continues?

Default output:

```text
Decision:
Dissent:
Assumptions:
Evidence gaps:
Fastest next action:
Kill criteria:
```

## Escalation

Use a fuller council only for expensive or strategic decisions where synthetic dissent is worth the token/latency cost.

Escalation options:

- 5-lane council when domain coverage matters.
- Anonymous peer review when advisor outputs are meaningfully different and quality-ranking matters.
- HTML/transcript artifacts only when the result needs to be shared, audited, or compared over time.

## Adoption gate

Before creating or expanding a durable `decision-council` skill, compare council-lite against:

- existing delegate_task/cross-modal review;
- a single contrarian review pass;
- direct tool/source verification.

Track whether it:

- changed the decision;
- surfaced disconfirming evidence;
- reduced rework;
- produced actionable dissent rather than plausible theater;
- justified token/time cost.

Kill criteria: if council-lite mostly restates obvious objections or adds latency without changing action, do not promote it.

## Safety / quality cautions

- Prefer external evidence/tool checks over synthetic disagreement whenever facts are retrievable.
- Do not let “five advisors agree” become a proxy for truth.
- Avoid default HTML/report generation in terminal workflows.
- Inspect downloaded third-party skills for provenance, license, prompt-injection surface, artifact leakage, hidden dependencies, and maintenance burden before borrowing structure.
