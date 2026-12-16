---
name: prism
description: "Use when applying Prism-style structural analysis to code, strategy, designs, documents, or other artifacts. Umbrella for domain discovery, dynamic lens scans, three-way WHERE/WHEN/WHY analysis, full adversarial multi-pass analysis, and self-aware constraint reflection."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [analysis, prism, structural-analysis, reflection, lenses]
    related_skills: []
---

# Prism Structural Analysis

## Overview

Prism is a family of structural analysis workflows for finding what ordinary review misses: hidden constraints, conservation laws, artifact-specific lenses, temporal failure modes, and the gaps created by the analysis itself.

Use this umbrella instead of separate Prism micro-skills. Pick the mode that matches the depth needed, then follow the corresponding reference file if exact legacy wording matters.

## When to Use

- The user asks for Prism, deep analysis, structural analysis, a cognitive lens, or a conservation law.
- The artifact could be code, architecture, product strategy, writing, research, design, business positioning, or any other inspectable object.
- Ordinary pros/cons, linting, or code review is not enough; the user wants a different angle.
- You need to explicitly expose what the analysis maximized, sacrificed, and still cannot see.

Do not use Prism for simple factual lookup, routine debugging, or fast edits where the user clearly wants execution rather than analysis.

## Mode Selection

### Discover domains first

Use when the user does not know what angles are worth investigating. Discover all genuinely different domains through which the artifact could be inspected, including non-obvious domains like user psychology, regulation, pedagogy, operational cost, or competitive positioning. Do not analyze yet; output domains and why each matters.

Legacy details: `references/prism-discover.md`.

### Scan with a dynamic lens

Use when the user wants one strong artifact-specific analysis. First generate the optimal analytical lens for this artifact, then execute it. Check `.prism-history.md` if present so prior constraint reports influence the new lens.

Legacy details: `references/prism-scan.md`.

### Three-way orthogonal analysis

Use when one lens may be too narrow and productive disagreement is valuable. Run independent WHERE, WHEN, and WHY operations, then synthesize disagreements.

- WHERE: structural archaeology — layers, fault lines, dead patterns, hidden dependencies.
- WHEN: temporal simulation — phase changes, timing failures, delayed consequences.
- WHY: structural impossibility — why the artifact cannot satisfy all constraints simultaneously.

Legacy details: `references/prism-3way.md`.

### Full adversarial multi-pass

Use for maximum depth on important artifacts. Design a custom analysis pipeline, execute chained passes, force an adversarial self-correction pass, then synthesize final findings with confidence and concrete next actions.

Legacy details: `references/prism-full.md`.

### Reflect on analysis constraints

Use when the user needs constraint transparency or when the analysis itself might be misleading. Analyze the artifact, then analyze your own output: what it hid, what it optimized for, what it sacrificed, and what future analysis should investigate. Persist useful constraint reports to `.prism-history.md` when operating in a project.

Legacy details: `references/prism-reflect.md`.

## Standard Output Shape

1. Name the selected Prism mode and why.
2. State the artifact boundary and assumptions.
3. Execute the mode without mixing phases prematurely.
4. Surface the conservation law or structural invariant.
5. List concrete implications or bugs.
6. Include uncertainty and blind spots.
7. If reflection was used, add a constraint transparency report.

## Common Pitfalls

1. **Doing generic review.** Prism should produce structural invariants, hidden constraints, or adversarial insights, not ordinary observations.
2. **Letting phases contaminate each other.** For 3-way and full modes, keep passes independent until synthesis.
3. **Skipping constraint transparency.** If the task asks for reflection or maximum depth, analyze what your analysis concealed.
4. **Overusing Prism.** If the user wants a quick command, patch, or factual answer, execute directly.
5. **Forgetting project history.** `prism-scan` and `prism-reflect` can use `.prism-history.md` as growth memory.

## Verification Checklist

- [ ] Selected the appropriate Prism mode.
- [ ] Preserved independence between phases where required.
- [ ] Produced a synthesis, not just a list.
- [ ] Named constraints, tradeoffs, or conservation laws.
- [ ] Included blind spots or next investigations for deep modes.
