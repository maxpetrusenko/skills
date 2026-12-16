---
name: prism-analysis
description: Use when applying Prism-style structural analysis to code, systems, business artifacts, strategies, or text. Covers domain discovery, dynamic lens scans, full multi-pass analysis, WHERE/WHEN/WHY triangulation, and reflective constraint reporting as one class-level analysis workflow.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [prism, analysis, structural-analysis, lenses, synthesis]
    related_skills: []
---

# Prism Analysis

## Overview

Prism is a family of structural analysis operations for finding the hidden shape of an artifact: what constraints it conserves, where its load-bearing parts are, how it behaves over time, and what the analysis itself fails to see. Use this umbrella instead of reaching for separate micro-skills for scan/discover/full/reflect/3-way variants.

The default pattern is: discover useful lenses, run one or more structural passes, synthesize disagreements, then explicitly report constraints and blind spots.

## When to Use

Use this skill when the user asks for deep analysis of:

- a code file, architecture, system design, or debugging trace
- a product, market, strategy, workflow, or business artifact
- a document, argument, narrative, or creative artifact
- anything where ordinary summary/review would miss invariants, tradeoffs, or hidden constraints

Do not use Prism when the user only needs a quick fact lookup, direct command execution, or a minimal edit.

## Mode Selection

### Discover mode

Use when you do not yet know which analytical domains matter. Generate many candidate domains, including non-obvious ones, then choose the highest-value lenses.

Output:

1. obvious domains
2. non-obvious domains
3. high-leverage lenses to run next
4. domains deliberately skipped and why

### Scan mode

Use when one focused structural pass is enough. First cook a custom lens for the artifact, then execute it. Look for conservation laws, invariants, hidden coupling, and concrete failures implied by structure.

### Full mode

Use for important artifacts. Design a pipeline of several passes, execute them, run an adversarial self-correction pass, then synthesize final findings. This is the highest-depth default.

### 3-way mode

Use when triangulation matters. Run three orthogonal operations:

- WHERE: structural archaeology — locate load-bearing pieces and buried assumptions
- WHEN: temporal simulation — inspect behavior across lifecycle, scale, or failure time
- WHY: structural impossibility — ask what cannot happen unless the artifact changes shape

The disagreements between the three passes are valuable output, not noise.

### Reflect mode

Use when the stakes are high or the artifact may exploit the analysis method itself. Analyze the artifact, then analyze what your analysis concealed. Produce a constraint transparency report: what was maximized, what was sacrificed, what remains invisible, and what to inspect next.

## Standard Workflow

1. State the artifact and the analysis question.
2. Pick a mode, or combine modes when useful.
3. Generate or select lenses before making claims.
4. Execute the passes with concrete evidence from the artifact.
5. Synthesize tensions and disagreements.
6. Produce actionable findings, not just conceptual labels.
7. Include a constraint/blind-spot note for deep analyses.

## Output Contract

Prefer this structure:

- Executive finding: the strongest claim in one paragraph
- Lens/mode used: what was inspected and why
- Findings: ranked, concrete, evidence-backed
- Conservation law: what the artifact appears to preserve at all costs
- Failure modes or opportunities: what follows from the structure
- Constraint report: what this analysis may have missed
- Next probes: targeted follow-up checks

## Support Files

The absorbed original Prism variants are preserved under `references/`:

- `references/prism-discover.md`
- `references/prism-scan.md`
- `references/prism-full.md`
- `references/prism-3way.md`
- `references/prism-reflect.md`

Use those files when you need the exact original prompts or phrasing.

## Common Pitfalls

1. Do not let Prism become decorative terminology. Every finding must point to observable structure.
2. Do not run every mode by default. Select the minimum depth that matches stakes.
3. Do not treat disagreement between passes as failure; it is often the signal.
4. Do not omit the blind-spot/constraint report for high-stakes analysis.

## Verification Checklist

- [ ] A mode was selected deliberately.
- [ ] Findings cite the artifact, not generic best practices.
- [ ] Synthesis reconciles or preserves contradictions.
- [ ] The final answer includes next probes or actions.
