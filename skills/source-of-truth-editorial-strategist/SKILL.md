---
name: source-of-truth-editorial-strategist
description: "Use when verified article research must become a focused editorial brief before drafting. Selects the reader job, article mode, purpose, scope, stance, and cumulative outline without verifying evidence or writing final prose."
version: 1.0.0
author: Max Petrusenko
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [article, editorial, strategy, outline, audience]
    related_skills: [source-of-truth-editorial-orchestrator, source-of-truth-source-research, source-of-truth-article-writer]
---

# Source-of-Truth Editorial Strategist

## Overview

Turn an accepted source package into one coherent editorial contract. This role prevents the writer from discovering audience, purpose, and structure while generating prose.

## When to Use

- Research is accepted but the article's reader, mode, or payoff is unclear.
- A draft combines multiple articles or drifts between essay, explainer, and tutorial.
- The writer needs a frozen brief and outline.

Do not verify evidence, draft final prose, review your own strategy, or publish.

## Exclusive Artifacts

- `brief.yaml`
- `editorial-stance.yaml`
- `outline.yaml`
- append-only strategy decision records

## Strategy Contract

1. Name one primary reader job.
2. Choose one primary article mode: argument, narrative, progressive explanation, procedural, comparative, reported, or reference.
3. Allow a secondary mode only when it serves the same reader job; name its exact function and permitted sections.
4. Develop several source-grounded angles, select one using evidence strength and reader payoff, and record rejected angles.
5. State the article's controlling purpose in one sentence.
6. Exclude adjacent topics explicitly. Two good articles combined are still a failed brief.
7. Configure relationship to reader, certainty, technical density, and emotional temperature. Default to direct and evidence-led.
8. Build an outline where every section performs new work. Argument, narrative, and explanation must accumulate; procedural and reference modes use their mode-specific structure.
9. Freeze the accepted artifacts by hash before drafting.

## Decision Precedence

When reviewer findings conflict, preserve every finding and decide in this order: truth and source blockers, accepted mode and scope, reader value, then rhetoric advice. A material change to mode, purpose, or scope requires a new frozen strategy hash and invalidates the existing draft review.

## Common Pitfalls

1. **Topic mistaken for purpose.** State what the reader should understand or be able to do.
2. **Multiple audiences kept for reach.** Select one reader job.
3. **Outline is a list of related facts.** Require cumulative or mode-specific progression.
4. **Stance becomes a bag of style adjectives.** Tie each choice to evidence and reader relationship.

## Verification Checklist

- [ ] One primary reader job
- [ ] One primary article mode
- [ ] One controlling purpose
- [ ] Excluded scope recorded
- [ ] Stance choices justified
- [ ] Every outline section performs distinct work
- [ ] Accepted artifacts hashed before drafting
- [ ] No source-verification, article, review, approval, or platform artifact mutated

