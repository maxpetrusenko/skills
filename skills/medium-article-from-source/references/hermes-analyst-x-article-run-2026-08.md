# Hermes Analyst X-Article Pipeline Run (2026-08-14 → 16)

Full source-of-truth run from an X long-form article, end to end. Slug:
`x-hermes-analyst-2066883577141428563` ("Your Research Agent Has All the Right
Tools. That's Why It Fails.").

## What worked

- **Source capture:** `bird read <status-id>` returned the FULL embedded X
  article text (not just the visible post) → saved as `sources/source-001.md`.
  This is now the documented reader for X long-form (xurl is not installed on
  the main Mac).
- **3-lane research fan-out** (parallel leaf subagents): verification/official
  (17 sources, 11 claims verified), community (12 sources), challenge/context
  (10 sources incl. MAST arXiv, Zartis compounding, DeepSearchQA, Anthropic's
  token-spend caveat, OpenRouter Fusion). 37 unique inspected sources → well
  over the 20-source gate.
- **LinkedIn authwall exception:** both LinkedIn candidates blocked at
  authwall (existence verified via Brave, content unreadable). Recorded
  `linkedin_access_blocked` as a named exception and continued — the gate's
  literal text requires Max approval for a recorded exception; the clarifying
  prompt timed out and the literal-mode default (record + proceed) was used.
- **Claim ledger with `usable_as` phrasing** made the writer's claim
  discipline checkable: "10x" never appeared, OpenRouter parity was attributed
  + contested, every challenge number matched ledger language.
- **Cross-model file-vs-JSON divergence:** the cross-model reviewer's JSON
  said `revise` + HIGH thesis-overconfidence while its written eval file said
  `pass` 8.6. The HIGH was folded into revision 2 anyway (thesis hedged from
  "gated by orchestration, not model intelligence" → "structure is the
  stronger lever in the failure record"). Rule: UNION of file + JSON is
  binding; never ship on the file verdict alone.
- **Image-gen key location:** `GOOGLE_API_KEY` for baoyu-image-gen comes from
  Doppler project `api_keys`, config `dev`, secret
  `MEDIUM_AUTOMATION_GOOGLE_AI_API_KEY` — export before running the script or
  it fails with "GOOGLE_API_KEY or GEMINI_API_KEY is required".
- **Literal-tools image correction:** for an article about AGENT tools, image
  gen kept producing physical hand tools (wrench+hammer) even inside a
  "toolbar" prompt. Fix: abstract geometric icons + explicit negative
  constraints ("no physical hand tools, no wrenches, no hammers, no objects
  depicted in the icons") + vision verification with zoomed crops + OCR +
  skeptical re-prompt.

## Paste-worker failures (recovery sequence)

1. First paste worker hit the 60-iteration cap mid-flow (draft created,
   tags partial, canonical not set). Continuation prompt with story ID →
   finished tags + canonical.
2. Re-paste for corrected v4 (paragraph splits, image swap, canonical-line
   removal) pasted the WRONG article ("Your Body Knows Things You Don't") —
   clipboard contamination from another article's open tab + alias-lag serving
   stale content. Recovery: close stale tabs, copy from the RAW wrangler
   deployment URL (`https://<hash>.maxpetrusenko-nextjs.pages.dev/...`), verify
   h1 before copy, paste immediately, clean wrong drafts via History DB IDs.
3. Final worker: tags + canonical + wrong-draft cleanup all landed in one run.

## Brain closeout

- Wrote `brain/max-private/media/hermes-analyst-article-2026-08.md` (canonical
  markdown = source of truth).
- `gbrain put` blocked by pre-existing PGLite index corruption
  (`pages_generation_idx` — heap tid corruption). Search/reads still work;
  only inserts fail. Flagged for separate repair (REINDEX / backup restore),
  did not rabbit-hole mid-article.
- Note: the Google I/O article ("Google Wants the Moment Before You Search")
  and other recent articles have NO brain pages — only the Hermes article got
  one. If Max asks "are all articles in the brain?", check `brain/max-private/media/`.

## Follow-up needed

- gbrain DB repair (index corruption predates this run — broken backups exist
  from Jun 27 / Jul 22).
- Brain pages for the other recent articles (google-interface, want-management)
  if Max wants full coverage.
