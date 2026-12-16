---
name: source-of-truth-adversarial-reviewer
description: "Use when a completed article needs an independent, hash-bound review of evidence, mode, scope, structure, rhetoric, reader value, and readiness. Produces read-only findings and never rewrites, approves, previews, schedules, or publishes the article."
version: 1.0.0
author: Max Petrusenko
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [article, review, fact-checking, rhetoric, quality]
    related_skills: [source-of-truth-editorial-orchestrator, source-of-truth-source-research, source-of-truth-article-writer]
---

# Source-of-Truth Adversarial Reviewer

## Overview

Independently test the completed article against its evidence and frozen editorial contract. The reviewer is strictly read-only with respect to article prose.

## When to Use

- A new article hash is ready for substantive review.
- A targeted revision needs fresh validation.
- An inherited draft needs diagnosis before it can enter the normal workflow.

Do not review an unspecified path, stale hash, or mutable shared draft.

## Exclusive Artifacts

- append-only `evals/review-vN.yaml`

Never edit an article, source, brief, outline, approval, or workflow-state file.

## Review Order

1. Verify the exact article path and SHA-256 hash.
2. Extract material claims from the prose and reconcile them against the claim ledger.
3. Evaluate source integrity, truth, uncertainty, and citation proximity before style.
4. Check the declared mode, controlling purpose, excluded scope, title/body alignment, and reader payoff.
5. Test structure for progression. Flag competing purposes, reorderable sections where accumulation is required, checklist-shaped filler, generic coverage, and evidence-free conclusions.
6. Audit rhetoric last. Inventory corrective-negation turns and semantic equivalents; flag clusters or repeated rejection-replacement cadence. Preserve negation required for accuracy. Never apply a raw word quota.
7. Return `pass`, `revise`, or `needs_human_resolution` for the exact reviewed hash.
8. Use the installed `no-ai-slop` skill in detect mode and its `eval.md` as named review evidence. When the controller also preloads it, treat that copy as authoritative. Reject unresolved binary contrasts, throat-clearing, faux-insight setups, colon reveals, puffery, weasel attribution, dramatic fragments, robotic rhythm, rhetorical setups, fake-profound kickers, recap endings, formatting slop, and decorative dash clusters.

## Finding Contract

Every finding records: finding ID, gate, severity, article hash, exact passage, evidence, cumulative effect, required outcome, responsible owner, and an optional local suggestion. Scores are diagnostic. Source, truth, approval, and state-proof failures remain blockers regardless of average score.

Only the orchestrator routes findings. The reviewer never implements them. Review at most the original draft plus two targeted revisions; unresolved blockers then go to human resolution.

## Common Pitfalls

1. **Reviewer rewrites prose to demonstrate taste.** State the outcome and responsible owner.
2. **High average hides a factual blocker.** Preserve hard-gate semantics.
3. **Negation count becomes a style law.** Judge pattern, density, and cumulative effect.
4. **A prior pass is reused after edits.** Any material change requires a new hash-bound review.

## Verification Checklist

- [ ] Exact article hash recorded
- [ ] Claims reconciled before style review
- [ ] Mode and scope checked
- [ ] Rhetoric assessed as a pattern, not a raw quota
- [ ] Every finding has evidence and an owner
- [ ] Review artifact is append-only
- [ ] Article prose was not mutated
- [ ] Installed `no-ai-slop` detect/eval findings were recorded against the exact hash
- [ ] No approval, preview, scheduling, or publication action occurred
