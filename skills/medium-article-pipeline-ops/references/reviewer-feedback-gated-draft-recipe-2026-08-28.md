# Applying reviewer feedback to a GATED draft (not a package) — 2026-08-28

When the reviewer feedback arrives as prose (the "8.9/10, here's what to change for 11/10"
style chain) and the article is a FRESH gated draft with NO pipeline package (no
version.json, no evals/, no deploy), the workflow is: apply the feedback to the article
file, then re-run ALL THREE gates and re-render the preview. Two techniques below keep
the gates green through a feedback-driven rewrite, and one tool-usage gotcha bites.

## The three gates you must re-run after applying feedback
```
python3 ~/.hermes/skills/content-publishing/anti-slop-prose-check/scripts/anti_slop_check.py <article.md>
python3 ~/.hermes/skills/content-publishing/medium-article-pipeline-ops/scripts/medium-structure-gate.py <article.md>   # exit 0 = pass
python3 ~/.hermes/skills/content-publishing/medium-article-pipeline-ops/scripts/medium-image-face-gate.py <article.md> --facecount /tmp/facecount
```
All three must PASS before the article is considered gate-clean. Structure-PASS does NOT
imply image-face PASS (they are separate gates) and neither implies anti-slop clean.

## Technique 1 — fold bold scannability anchors INTO their paragraph
Reviewer feedback often asks for scannability (bold section anchors: "the evolutionary
trap", "the engagement loop", "the predictability loop"). If you write them on their OWN
line:
```
**The engagement loop.**
The loop has four moves...
```
the anti-slop gate reports `short_standalone_paragraphs: 3` (the counter wants 0). Fix:
fold the anchor into the start of the first line of the paragraph:
```
**The engagement loop.** The loop has four moves, and none of them requires a sinister operator...
```
This preserves the scannability the reviewer wanted AND clears the short-standalone
paragraph flag. Verified this session: standalone = 3 flagged; folded = 0.

## Technique 2 — don't let a scope cut drop you below the word floor
The reviewer's #1 recurring directive is "cut the scope-drifting section" (this session:
the Unrestricted Warfare paragraph). Cutting a whole paragraph to satisfy the reviewer
DROPS the body word count below the 1,600 floor (observed: 1637 → 1371). The gates still
report PASS (structure/image) and anti-slop issues stays [] because under-target length
is a soft floor, not a hard fail — but the article ends up thin.

Recovery that works, and does NOT violate the reviewer directive: rebuild the words as
CONCRETE SCENE TEXTURE, not new claims and not padding. The reviewer specifically said
"build around the PNAS evidence" and "make the predictability loop the central model" —
so expand THOSE sections with lived detail (the phone, the thumb, the 30-second
de-escalation, the deer/Fear-relief-fear-relief rhythm), and add connective mechanism
sentence(s) that restate the model you kept. This lands the count back in band (1371 →
1637) without re-adding the thing the reviewer told you to cut. Re-check word count with
`anti_slop_check.py` `word_count_body` after the expansion. Target: 1,600-1,700.

## Gotcha — `facecount` takes a DIRECTORY, not a single file
`/tmp/facecount /path/hero.jpg` returns empty output + exit 1. It must be given a
directory: `mkdir -p facedir && cp hero.jpg facedir/ && /tmp/facecount facedir` →
`hero.jpg	0`. The `medium-image-face-gate.py` script already passes a dir; this only
bites when you run the binary manually.

## Gotcha — PNAS / Medium article URLs 403 to curl is EXPECTED, not a dead link
Both PNAS and Medium block curl with 403 by design (anti-bot). Do NOT treat the 403 as
"citation broken". Verify the DOI resolves via Crossref instead:
`curl -s "https://api.crossref.org/works/<doi>"` → check the returned title/authors/year
matches the claim. This session confirmed Rathje 2021 (10.1073/pnas.2024292118) and Brady
2017 (10.1073/pnas.1618923114). Crossref 404 or a WRONG title = real problem.

## Local preview renderer for a non-package draft
A gated draft in a temp workspace has no hosted/deployed URL. To give Max a "URL to
view", render a standalone HTML next to the article + hero:
`python3 scripts/render_standalone_preview.py <article.md>` → writes `preview.html`
(relative hero ref, so the image renders from the same dir). It's a viewable artifact,
not a deploy — say so plainly. If Max wants a real hosted preview, wire the pipeline
package + Cloudflare deploy separately.

## Re-render + re-check after EVERY edit (the stale-check trap)
AFTER any article edit, re-render the preview AND re-run all three gates. The renderer's
health-check literals go stale: this session the preview reported FAIL because the check
still looked for the OLD TLDR text and the REMOVED Unrestricted Warfare link — the
article had changed, the checks hadn't. When you update the article, update the check
literals on the same pass and re-run, or you'll chase a phantom failure.

## Recording the title-candidate set
The pipeline discipline wants >= 10 scored title candidates in `evals/title-vN.json`
before export. For a non-package gated draft, still write one so the record exists:
generate 10-15 candidates, run each through the deterministic title gate (no connective /
no frame-opener / no trailing ! / no trailing paren / no source-tag / no em-dash), score
them, sort, and write `evals/title-v1.json` with the ranked set + top_pick. Keep Max's own
title in the candidate list and report its score honestly. He explicitly asks "how many
titles did you consider / is it recorded somewhere?" — so the file must exist and the
count must be defensible, not "the title you pasted".
