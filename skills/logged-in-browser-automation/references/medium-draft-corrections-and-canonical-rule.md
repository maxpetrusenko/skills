# Medium draft corrections: canonical-line ban, paragraph splits, image metaphor (2026-08-16)

Session: Hermes Analyst article ("Your Research Agent Has All the Right Tools. That's Why It
Fails.") from @0xJeff's X article — full source-of-truth pipeline run + Medium paste.

## What Max corrected (verbatim signals)

1. "when article was generated this text was appended 'This story originally appears at
   maxpetrusenko.com.' dont append it for any article."
   → Hard rule: the canonical-origin line is BANNED from copy-source body for every article.
   Canonical is set only in the Medium editor Advanced-settings panel. The shared builder
   template (`templates/medium-copy-source-builder.py`) was patched to stop emitting it.

2. "for tools image generation used not agents but create literal tools. thats incorrect."
   → Section image for "the agent skipped its tools" showed literal hand tools (wrench +
   hammer). The correct image is abstract SOFTWARE tool icons (geometric shapes, one greyed
   out, cursor passing over). Max's word "tools" in the article means agent tools (search,
   browsing, file access), NOT workshop hardware.

3. "some paragraphs are too long."
   → Pipeline drafts ship 200-300 word single-block sections. Split at natural thought
   boundaries before building copy-source. The v4 fix: 13 → 19 paragraphs, lint still
   passed, word count unchanged.

## Image metaphor fix loop (3 attempts, what worked)

- Attempt 1: "engineer's workbench covered with unused hand tools" → literal wrenches. FAIL.
- Attempt 2: "laptop screen showing row of small abstract software tool icons... one greyed
  out" → STILL put a literal crossed wrench+hammer as the first icon. FAIL — adding "tool"
  to the prompt invites literal tools even inside "software" context.
- Attempt 3: "row of four abstract geometric app icons (circles squares triangles, no
  objects, no tools, no wrenches, no hammers, no physical items), the third icon greyed
  out with a small cursor arrow, absolutely no text, no letters, no numbers, no labels, no
  badges, no physical hand tools anywhere in the image" → PASS.
- Lesson: explicit negative constraints beat implied positives. Verify with full-image
  vision + 2 zoomed crops of the icon/toolbar area + macOS Vision OCR (accurate mode) +
  desk-area probe (tools can relocate OUTSIDE the screen). Skeptical re-prompt: vision
  models hallucinate text/tools on textured surfaces; conflicting crop reads ("92%" vs
  "10%") with OCR-zero → re-prompt returned NONE, accepted.

## Pipeline facts from this run

- Image-gen key: `GOOGLE_API_KEY`/`GEMINI_API_KEY` required; fetch
  `doppler secrets get MEDIUM_AUTOMATION_GOOGLE_AI_API_KEY --plain -p api_keys -c dev`
  and export. (First 4-image batch silently failed with "GOOGLE_API_KEY or GEMINI_API_KEY
  is required" — the article dir has no .env, the key is not in the medium-automation
  project's default doppler context; it lives in the `api_keys` project, `dev` config.)
- The paste worker hit the 60-iteration cap THREE times on one article (paste → cont1 →
  cont2). Each continuation prompt stated exactly which PASSes were already done, gave the
  story ID from Chrome History (`/submission?redirectUrl=.../edit` rows identify the just-
  created draft), and continued from the first unfinished PASS. Tags were verified as
  exactly-5-chips; one worker mis-added "ProductivityHealth" as a mangled 5th tag (chip
  corruption) — fixed by a continuation that removed and re-added the tag.
- After content corrections, re-paste = fresh new-story from the corrected copy-source,
  verify, then delete the old draft. Old draft ID 93f39d6b2a6f deleted only after the new
  draft (with correct paragraphs, correct image, no canonical line) was verified.

## Wrong-article paste from clipboard/tab contamination (2026-08-16 recovery)

The v4 re-paste worker pasted the WRONG article into the fresh story — it rendered "Your
Body Knows Things You Don't" instead of the target "Your Research Agent Has All the Right
Tools..." and also carried the removed canonical-origin line (stale clipboard from an open
Body-Knows tab). Root causes: (a) clipboard contamination — an earlier article's copy-source
was still in the clipboard or the worker clicked Copy on the wrong tab; (b) the
want-mgmt-previews ALIAS can serve stale HTML for a few seconds after redeploy, so a worker
fetching the alias right after deploy can copy the previous article's content.

Recovery + prevention pattern (verified working in the recovery worker):
1. Diagnose first: `osascript ... get title of every tab` on the mini to see what's open
   (stale article tabs, "New story" tabs), and curl the copy-source from the RAW deployment
   URL `https://<hash>.maxpetrusenko-nextjs.pages.dev/...` (NOT the alias) to confirm h1 +
   paragraph count + absence of the canonical line.
2. Close stale article tabs (other articles' previews, "New story" tabs) before dispatching.
3. In the worker prompt: copy from the RAW deployment URL, FIRST verify the h1 matches the
   target title, then click "Copy as HTML", then paste IMMEDIATELY with no other Cmd+C in
   between.
4. After paste, verify the title in the editor is the target article BEFORE tags/canonical.
5. Clean up wrong drafts found via the Chrome History DB (`urls` table, filter
   `medium.com/p/`): check each mystery ID's editor; if the title is not the target, delete
   it. Keep the old correct draft until the new paste is verified.
6. Symptom signature: worker reports NOT_FORMATTED with a DIFFERENT article's title in the
   fresh story — that means the copy step failed, not the paste step; re-copy from the raw
   URL, don't just re-paste.

## Source-of-truth pipeline numbers (for reuse expectations)

- 3 research lanes: 37 unique sources inspected (11 official, 6 independent, 3 X, 3 Reddit,
  4 forums, 10 challenge/context). LinkedIn class minimum unmet (2 authwall-blocked) →
  recorded exception (literal-mode default).
- Strategy: knowledge-test architecture, decentered source, hook-only title.
- Draft v1 1606w → adversarial revise (9 minors, no blockers) → v2 1560w → adversarial
  PASS + cross-model hedge (thesis overconfidence: "gated by orchestration, NOT model
  intelligence" softened to "structure is the stronger lever in the failure record") → v3
  1627w final → v4 formatting revision (paragraph splits, image swap).
- Lint gate: storytelling_abuse_lint.py must pass 0 blockers; glue pivots ≤6 tolerated;
  em dashes 0 except frozen subtitle.
