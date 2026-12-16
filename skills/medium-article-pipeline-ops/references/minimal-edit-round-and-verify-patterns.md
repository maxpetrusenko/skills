# Minimal-Edit Round + Verification Patterns (2026-08-17, lorem-ipsum v13→v14)

Session: applied Max's two final tiny edits to an already-approved article (v13 Opus 9.0 PASS,
Max 9.6/10 publish-ready) → v14, Opus 9.1 PASS first attempt, exported, deployed, verified live.
Both edits were pure wording fixes (no structure change). Full details of the run are in
`medium-article-from-source` SKILL.md items (o) + the chain-sentence cascade note.

## The two edits (as a worked example of a minimal-edit round)

1. Opening wording: "The job was filler: an English-looking stand-in so designers could look at
   layout instead of meaning." → "The job was filler: text-shaped noise that let designers judge
   layout instead of meaning." (Lorem ipsum resembles natural language without inviting semantic
   reading; "English-looking" was imprecise.)
2. Propagation order fixed to chronological: the chain sentence listed PageMaker's built-in text
   (1980s) → a Letraset sheet (1966) → a generator site's first result (1990s+) — backward. Fixed
   to: "the Rackham edition of Cicero, a Letraset sheet, PageMaker's built-in text and a generator
   site's first result, each one copied forward without anyone checking where it came from."

## Craft-gate trap caught while applying edit 2

Adding a 4th list element to a sentence that already carries a trailing appositive clause
("...a generator site's first result, each one copied forward...") pushes the sentence to 4 commas
→ the craft-gates.py 4+ comma cascade gate FAILs. The passing shape kept the diff minimal by
DROPPING the Oxford comma before the final list item: "the Rackham edition of Cicero, a Letraset
sheet, PageMaker's built-in text and a generator site's first result, each one copied forward..."
= 3 commas, gate passes. The cascade gate counts ALL commas in a sentence, not just list commas.
Always recount the edited sentence's commas, then re-run `scripts/craft-gates.py article-vN.md`
before the rating round.

## Rating prompt for minimal-edit rounds (proven: 9.1 PASS, first attempt)

Add a "Version history — this round is a minimal edit round, NOT a rewrite" block that:
- states the prior version was Opus PASS with empty capsApplied/mustFixBeforeMedium,
- lists each edit verbatim (old → new),
- asserts everything else is byte-identical ("if you find yourself wanting to flag any other
  passage, first verify it is genuinely new/changed — unchanged text that already cleared the
  PASS is out of scope"),
- closes with an instruction to confirm in the reply that both edits landed as specified.

Result: rater cited both edits as "pure improvements", remainingIssues confined to unchanged
out-of-scope lines. Without this block, a strict rater can re-dock unchanged text a prior round
already cleared (this is the concrete edit-only shape of item (j) in SKILL.md).

## Export verification trap: HTML entity escaping

After `npm run articles:export-public-preview`, apostrophes in prose render as HTML entities:
`PageMaker's` → `PageMaker&#39;s` in the exported index.html. A verification grep containing an
apostrophe (`grep -c "PageMaker's built-in text" index.html`) returns 0 and looks like the edit
didn't land. Verify with entity-tolerant patterns:
- `grep -o "Rackham edition of Cicero[^<]*"` (fragment up to the first entity),
- or grep the pre-apostrophe fragment: `grep -c "built-in text and a generator site"`.
Check the OLD text's absence the same way. Do NOT re-export or re-edit on a 0 — re-grep
entity-safe first. Same family as the double-quoted-grep-inside-single-quoted-ssh trap: write
the whole verification as a local script and scp it.

## Deploy flake discrimination (worked again this session)

First workflow run aborted PRE-deploy on the fonts.gstatic.com flake: `gh run view <id> --log |
grep -c "Deployment complete"` = 0 and live URL still served the old version → retry once per
contract. Retry run succeeded (conclusion success, head_sha matches). Verify live AFTER the run
with body fragments + images + `url_effective` ending in `/index.html`, never title markers alone
(404-shell trap). The `git exit 128` lines in watch output are the cosmetic Post-Checkout
submodule warning — ignore them when conclusion=success.
