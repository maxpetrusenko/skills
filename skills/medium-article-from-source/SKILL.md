---
name: medium-article-from-source
description: Compatibility router for writing, revising, repurposing, or preparing a Medium article from a transcript, article, interview, notes, pasted text, URL, or topic. Route article work through the shared V6 framework and the operational pipeline; do not draft from this router alone.
---

# Medium Article From Source

This skill owns source intake and routing. It does not copy or redefine the article
editorial framework.

## Canonical authority

Before drafting, resolve and read the shared framework in full:

```text
Path.home() / "Desktop/Projects/medium-automation/FRAMEWORK.md"
```

On the current host this resolves to
`/Users/maxpetrusenko/Desktop/Projects/medium-automation/FRAMEWORK.md`. The framework
is the only source for article purpose, research, prose, title/subtitle, Medium
formatting, semantic review, and readiness. Do not copy its rules here or revive
rules from dated references.

Load `medium-writing` and the installed `no-ai-slop` workflow for their current
review behavior. Load `medium-article-pipeline-ops` for export, preview, state,
deployment, and approval operations. Load `medium-revision-ops` when an existing
package is being changed. Load `medium-article-generator` when the request uses
the local generator or article corpus.

## Source workflow

1. Read the supplied material completely. Record provenance and missing portions in
   private working notes. For audiovisual sources, inspect frames or timestamps when
   a claim depends on them; never describe unseen footage.
2. Identify the reader, the unresolved question, and the observations, claims,
   examples, and uncertainties that can answer it. Keep the angle provisional while
   research is in progress.
3. Research beyond the supplied material. Inspect original pages and evidence suited
   to each claim. Keep a compact evidence ledger and a research delta describing what
   the research added, corrected, or ruled out. Narrow the article when evidence is
   insufficient.
4. Choose the structure the material needs: explanation, reported story, practical
   guide, comparison, narrative, or another defensible form. Draft connected,
   specific prose with inline links where claims require support.
5. Finalize the title and optional H3 subtitle after the evidence and body are
   settled. Treat visuals as a separate production step; record provenance,
   permission, captions, and crop for supplied or generated assets.
6. Run unslop followed by a semantic prose review. The semantic reviewer must read
   all reader-facing text, including title, subtitle, headings, captions, and closing,
   and report exact passages plus direct rewrites for any rejected-premise pairs,
   concealed question-and-answer reveals, repetition, or dramatic sentence stacks.
7. Hand the exact final file to pipeline operations for V6 formatting proof, preview,
   hash, and deployment checks. Keep text readiness, asset readiness, preview
   readiness, and Medium transfer readiness as separate states.

## V6 routing boundary

The V6 framework supersedes earlier article controllers. Active article work has no
source-count quota, angle scorecard, minimum word floor, TL;DR or `Direct answer:`
block, teaser or fear-title requirement, paradox or corrective-contrast exception,
required rhetorical ending, automatic score target, or old blockquote/title-heading
format. A reviewer may report observations or a score, but the work is not rewritten
to chase a number. Formatting follows the framework's H3 subtitle, inline-code,
fenced-block, simple-list, and no-table contract.

Do not route drafting through dated title examples, top-performer templates, named
technique lists, or old canonical-rule references. Those files are historical
evidence at most, not active specifications.

## Source and asset helpers

Use the local source helpers only for the operation they document:

- `scripts/vtt2md.py` or `scripts/vtt2md_live.py` for transcript capture.
- `references/video-frame-capture-ocr-selection.md` and
  `references/youtube-source-capture.md` for frame retrieval and OCR selection.
- `references/image-audit-and-web-hero-workflows-2026-08-16.md` for asset audit and
  replacement work when a visual is requested.
- `references/source-retrieval-fallback-chain.md` when the supplied source cannot be
  retrieved through the normal path.

These helpers do not override the framework's evidence, prose, or image rules.

## Delivery and authorization

Return the article separately from a short editorial note describing research gains
and unresolved limits. Keep ledgers, review artifacts, source-access details, and
internal status outside published copy. Never claim a finished article is published
or scheduled from a local draft or preview. Medium mutation, scheduling, and public
deployment require explicit authorization for the exact article and final hash.
