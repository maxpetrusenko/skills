---
name: source-of-truth-editorial-orchestrator
description: "Use when creating or revising a substantive article from transcripts, notes, interviews, datasets, drafts, or web research. Coordinates source capture, editorial strategy, drafting, independent review, bounded revision, and an approval-safe handoff without publishing."
version: 1.0.0
author: Max Petrusenko
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [article, editorial, orchestration, research, approval]
    related_skills: [source-of-truth-source-research, source-of-truth-editorial-strategist, source-of-truth-article-writer, source-of-truth-adversarial-reviewer]
---

# Source-of-Truth Editorial Orchestrator

## Overview

Own workflow state, routing, budgets, gates, and stopping decisions. Specialists own their artifacts. The orchestrator validates and routes; it does not research claims, choose the article's editorial purpose, write prose, or silently override reviewer findings.

## When to Use

- Generate a source-grounded article from raw material.
- Rework an existing draft whose provenance or quality is uncertain.
- Coordinate research, strategy, writing, and review without shared-draft races.
- Produce a reviewable local article package before any platform action.

Do not use for a one-paragraph rewrite, a social post, or publication-platform mutation.

## Artifact Ownership

| Owner | Exclusive artifacts |
| --- | --- |
| Orchestrator | `run.yaml`, `state.json`, `handoff.md`, approval records |
| Source & Research | `sources/`, `source-manifest.yaml`, `research/`, verification fields in `claim-ledger.yaml` |
| Editorial Strategist | `brief.yaml`, `editorial-stance.yaml`, `outline.yaml`, strategy decisions |
| Article Writer | `article-vN.md`, writer revision notes |
| Adversarial Reviewer | append-only `evals/review-vN.yaml` |

Never allow two agents to mutate the same artifact. Preserve all article versions and reviews.

## Deterministic Run Sequence

1. Create a run ID, immutable input manifest, and state `intake`.
2. If an existing draft lacks inspectable provenance, copy it into the run as `article-v0-unverified.md`. Quarantine it; never treat it as an accepted writer artifact.
3. Invoke `source-of-truth-source-research`. Parallelize only independent, explicitly bounded research questions.
4. Validate the source manifest, research pack, and claim ledger. Require at least 20 unique, inspected external sources: 2 X, 2 Reddit, 2 LinkedIn, 4 specialist forums, 5 official/primary, and 5 independent expert/research/reporting sources, with at least 3 sources that challenge or limit the thesis. The supplied transcript/source does not count. Stop as `research_insufficient` on a missing total, class minimum, access blocker, provenance gap, or unresolved high-risk claim.
5. Invoke `source-of-truth-editorial-strategist`. Require one primary mode, one reader job, one selected purpose, excluded scope, stance, and cumulative outline.
6. Freeze the accepted strategy artifacts and record their SHA-256 hashes.
7. Invoke `source-of-truth-article-writer` with only accepted source and strategy artifacts and preload `no-ai-slop` for its final minimum-effective edit.
8. Hash the draft and invoke `source-of-truth-adversarial-reviewer` independently with `no-ai-slop` in detect mode.
9. Route blockers to their owners: truth to Source & Research, mode or scope to Editorial Strategist, prose to Article Writer.
10. Permit at most two targeted article revisions. Stop earlier on pass or plateau. A strategy reset is a new run decision, not a hidden third rewrite.
11. End at `ready_for_preview`, `needs_human_resolution`, or a named blocker.

## Gates

- Source, truth, approval, and state-proof failures are hard blockers; scores cannot average them away.
- Community and social sources are discovery signals, not sole verification for material factual claims.
- A new factual claim introduced during revision returns to Source & Research.
- Every material article change creates a new hash and invalidates prior review and approval.
- The reviewer is read-only and can pass only the exact hash it reviewed.
- Human approval records must bind run ID, article path, article hash, timestamp, and scope.
- No specialist receives publication credentials or publishing tools. This workflow stops before preview export or platform mutation.

## Delegation budgets (learned in cron runs)

Every delegated specialist gets a hard tool-call cap (25 to 70), a named single output file, and a rule to write a skeleton of that file within the first 6 to 15 calls and update it every few findings. Unbudgeted reviewers and ledger writers burned 250 calls and wrote nothing. Hand over verified facts (for example `exact_quote` values already checked) and forbid re-verifying them. After each return, check the file on disk and parse it. A summary alone proves nothing. Writer revisions should be local edits: assert each old string occurs once, apply in memory, and diff against the parent so only the findings' hunks change.

## Completion Report

Report run ID, terminal state, artifact paths and hashes, sources used, unresolved findings, revision count, approval status, and exactly what was not verified.

## Common Pitfalls

1. **Orchestrator becomes a super-writer.** Route work to the exclusive owner.
2. **Agents chat instead of producing contracts.** Require versioned artifacts and validate fields.
3. **Parallel writers produce incoherent prose.** Parallelize research questions only.
4. **Review mutates the draft.** Reviewer records findings; writer creates the next version.
5. **Approval survives a changed draft.** Invalidate approval whenever the article hash changes.

## Verification Checklist

- [ ] One owner per artifact
- [ ] Deterministic stage order recorded
- [ ] Unverified input draft quarantined as v0
- [ ] At most two article revisions
- [ ] Reviewer never edited article prose
- [ ] Exact reviewed article hash recorded
- [ ] No publish or scheduling action occurred
- [ ] Approval, if any, binds the exact final hash
