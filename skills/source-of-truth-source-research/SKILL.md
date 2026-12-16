---
name: source-of-truth-source-research
description: "Use when an article needs source capture, transcript extraction, current web research, or claim verification before editorial strategy and drafting. Produces inspectable provenance and a claim ledger without choosing the angle or writing prose."
version: 1.0.0
author: Max Petrusenko
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [article, research, sources, verification, provenance]
    related_skills: [source-of-truth-editorial-orchestrator, source-of-truth-editorial-strategist]
---

# Source-of-Truth Source & Research

## Overview

Own source capture and factual verification. Make every material claim inspectable before another agent chooses the article's purpose or drafts prose.

## When to Use

- A transcript, video, interview, note set, dataset, or draft must be extracted.
- Claims need current verification or contextual research.
- Source provenance is missing, contradictory, or freshness-sensitive.

Do not choose the final angle, imitate a voice, draft article prose, or approve publication.

## Exclusive Artifacts

- `sources/`
- `source-manifest.yaml`
- `research/`
- verification fields in `claim-ledger.yaml`

Do not mutate briefs, outlines, article versions, reviews, or approvals.

## Process

1. Hash every supplied input and record origin, capture time, media type, author, date, and locator.
2. Read each supplied source completely enough to represent its actual argument and storyline.
3. Use deterministic extraction for transcripts, metadata, tables, timestamps, and frames when available.
4. Extract material claims before researching outward.
5. Research only to verify, contextualize, challenge, or update those claims. Complete the Research Source Gate below before strategy or drafting.
6. Record what each source establishes, its precise locator, publication date, access date, source class, and limitations.
7. Classify each claim as `verified_fact`, `firsthand_account`, `inference`, `disputed`, `speculation`, or `unsupported`.
8. Mark freshness risk for product, legal, financial, medical, scientific, and political claims.
9. Return named blockers for missing, stale, contradictory, or insufficient evidence.

## Research Source Gate

The supplied transcript, draft, or source artifact is required input and does not count toward the external-source floor. Before strategy or drafting, inspect at least 20 unique, substantive external sources in this order:

1. Community discovery: at least 2 X posts or threads, 2 Reddit threads or substantive comments, and 2 LinkedIn posts or articles.
2. Practitioner discovery: at least 4 specialist forum or practitioner-community sources.
3. Verification: at least 5 official or primary sources.
4. Independent context: at least 5 independent expert, research, benchmark, or reporting sources.

At least 3 of the 20 must challenge, falsify, limit, or materially complicate the proposed thesis. A source receives one quota class only. Count only pages that were opened and inspected; search snippets, duplicate URLs, mirrors, reposts, and roundup citations do not count. Canonicalize URLs and record one manifest entry per source.

X, Reddit, LinkedIn, and forums are discovery surfaces. They may establish firsthand sentiment or an attributable individual claim, but they cannot be the sole verification for a material factual claim. Verify those claims with official, primary, or independently accountable evidence.

If the total is below 20, any class minimum is unmet, or a required platform is inaccessible, stop as `research_insufficient` and record the exact count or named access blocker such as `x_access_blocked`, `reddit_access_blocked`, or `linkedin_access_blocked`. Do not silently substitute categories or continue unless Max explicitly approves a recorded exception.

## Parallel Research

Parallelize only independent questions. Every lane needs a distinct objective, source boundary, output schema, tool-call budget, and stopping condition. Merge duplicates and conflicts into one claim ledger before handoff. Never let parallel workers create competing drafts or editorial strategies.

## Claim Ledger Minimum Fields

Each material claim records: claim ID, normalized claim, classification, risk, source IDs, locators, support strength, uncertainty, freshness date, and verification status. Unsupported claims remain visible; never delete them to make the package appear complete.

## Common Pitfalls

1. **Background research replaces the supplied source.** Start with the original source's actual story.
2. **Search snippets become evidence.** Open and inspect the underlying source.
3. **A plausible claim becomes verified.** Record the exact supporting locator.
4. **Contradictions disappear in synthesis.** Preserve both sides and name the conflict.

## Verification Checklist

- [ ] Every input has provenance and a hash
- [ ] At least 20 unique external sources were opened and inspected
- [ ] Source-class minimums and at least 3 thesis-challenging sources are satisfied
- [ ] Social/community signals are not sole support for material factual claims
- [ ] Every material claim has a classification
- [ ] Primary sources preferred where available
- [ ] Current claims have freshness checks
- [ ] Contradictions and unsupported claims remain explicit
- [ ] No strategy, prose, review, approval, or platform artifact was mutated
