# Versioned article revision workflow (medium-automation)

Verified 2026-08-14 on the google-interface article (youtube-google-interface-reality-9oq5vaybgv0),
two revision rounds: 8.6 -> 9.2 via external reviewer feedback.

## When to use

Max pastes a reviewer's feedback (dimension tables, per-section notes, ranked title options)
and asks to get the article to 10/10 / apply the feedback. This is a REPO WORKFLOW task, not
a free rewrite: every change goes through the versioned artifact chain.

## Step 1 — Find the latest version

- Latest draft = highest `article-vN.md` in `articles/<slug>/`.
- `version.json`'s `articleFile` LAGS (was stale at v3 while v6 was current on 2026-08-14). Trust the files.
- `article-medium.md` must stay byte-identical to the latest article file (repo convention;
  writer-note asserts `article_medium_byte_identical: true`).

## Step 2 — Reconcile the review against the RIGHT version

- Reviews may quote lines that only exist in an EARLIER version (e.g. "temporary workbench"
  was v3; reviewer also still saw the old title). Search the corpus for quoted phrases before
  concluding the reviewer hallucinated.
- Restore still-on-thesis lines from older versions when the reviewer praised them explicitly.
- Preserve: verified claim set, source caveats, epistemic calibration ("That interpretation is
  mine: Google does not state it..."), checklist, images, links.

## Step 3 — Apply edits + promote

```bash
cd /Users/maxpetrusenko/Desktop/Projects/medium-automation
cp articles/<slug>/article-vN.md articles/<slug>/article-vN+1.md
# edit article-vN+1.md
cp articles/<slug>/article-vN+1.md articles/<slug>/article-medium.md
shasum -a 256 articles/<slug>/article-vN+1.md articles/<slug>/article-medium.md  # must match
```

## Step 4 — Gates

```bash
python3 skills/medium-writing/scripts/storytelling_abuse_lint.py articles/<slug>/article-vN+1.md
npm test
```

- Lint must print `passed: true`, 0 blockers. Tolerated floor: because=0, not-but=0,
  rather-than<=1, short_standalone_paragraphs<=1, adjacent_one_sentence_runs=0.
- `npm test` = 20-test runner incl. contract tests that assert prompt wording
  (e.g. `/40-60 word direct answer/`) — keep the concept phrase in prompts when renaming labels.

Metric commands (writer-note verification block):

```python
import re
text = open('articles/<slug>/article-vN+1.md').read()
lint_words = len(re.findall(r"[A-Za-z0-9]+(?:['-][A-Za-z0-9]+)?", text))
print("lint_word_count:", lint_words)
print("shell_word_count:", len(text.split()))
print("because_count:", len(re.findall(r"\bbecause\b", text, re.I)))
print("not_but_count:", len(re.findall(r"\bnot\b[^.]{0,80}\bbut\b", text, re.I)))
print("rather_than_count:", len(re.findall(r"rather than", text, re.I)))
print("surface_count:", len(re.findall(r"\bsurface\b", text, re.I)))
print("supplies_count:", len(re.findall(r"\bsupplies\b", text, re.I)))
```

## Step 5 — writer-note-vN.yaml

Required fields: version, article_slug, writer_role, status
(`self_review_complete_not_approval`), parent {file, sha256}, review_input {file, verdict,
score, findings}, revision_scope {verified_claim_set_preserved, new_claims_added: false,
changes list}, outputs {article, medium_copy, sha256}, verification block, and the standard
assessment line: "Self-review only. This note does not grant editorial, trust, prepublish,
Medium-mutation, scheduling, or publication approval."

## Step 6 — Bump metadata

- `overview.md`: title, subtitle, rating, consensusRating, article pointer.
- `version.json`: version, articleFile, title, subtitle, rating, consensusRating,
  consensusStatus, `mediumFlow.latestArticle`.
- Keep `mediumMutationStatus` at `blocked_until_max_approval`. NEVER publish from a revision
  run; publishing is an explicit Max gate.

## Label rename playbook (e.g. "Direct Answer" -> "TL;DR")

When renaming a content-block label across the generation pipeline, change ALL of these or the
pipeline goes inconsistent (formatter emits old label while raters check new wording):

- `api/src/jobs/generators/formatter.js` — the injected visible label
- `api/src/lib/prompt-pack.js` + `api/src/articles/streamlined.js` — generation instructions
- `api/src/ai/presets/rating.js` — rating criteria AND hard-fail wording
- `skills/medium-writing/SKILL.md` — writing requirements, score caps, checklist
- `FRAMEWORK.md`, `SKILLS.md` — docs

Keep the CONCEPT phrase ("direct answer") inside prompt wording so contract tests
(`tests/contracts/source-of-truth-framework-contract.test.js` asserts `/40-60 word direct
answer/`) still match without editing the test. Verified: `npm test` 20/20 green after rename.

Pitfall: "Direct Answer" as a visible label reads as AI-slop / SEO scaffolding — it was
literally removed from requirements in Jan 2026 because it caused "GEO Critical" labels
(TASKS.md), and a reviewer flagged it as killing essay tension. Human-native labels (TL;DR)
are the preference. Keep the 40-60 word extractable summary after the title for AEO, just
label it humanly.

## Reviewer-feedback style notes (from the 8.6 -> 9.2 rounds)

- Adopt the reviewer's top-ranked title/subtitle verbatim when clearly better; title states
  tension in plain English, subtitle explains mechanism without repeating title.
- "That interpretation is mine" style epistemic framing earns credibility — keep it.
- When a review says a section drifts toward ANOTHER thesis (e.g. coding-agent evaluation in
  an interface article), compress the generic paragraph 30-40% and re-anchor to the central
  thesis ("the IDE itself becomes an intent-resolution interface").
- Unattributed stats: attribute explicitly ("Fireship cites Google reporting...") + caveat
  ("company-reported and I could not verify it in Google's primary material").
- Trust/responsibility sections: keep — reviewer said "the interface earns more influence only
  by carrying more responsibility" is exactly right.
- Checklist sections that shift genre (analysis -> product memo): trim 20-30%, keep only items
  tied to the thesis (First surface, Evidence, External signal, Confirmation, Exit), drop
  generic agent-product items (State, Cost, Rollback).
- Final lines: echo the title's contrast verbatim ("...owning what happened after you
  searched... before you need to search at all.") — mirror structure lands harder.
- Visual+text double-explanation (image caption AND paragraph both explain the same overlay):
  cut the paragraph, let the caption do the work.
