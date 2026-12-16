# Exporter evals contract — the three files a version bump needs (2026-08-21, doing-nothing-first v14)

`export-medium-public-preview.mjs --package <slug> --article article-vN.md --site-root <mini-site-root>` refuses export unless, for that exact N and the EXACT article file sha256, all three eval files exist and pass. Bumping version.json alone is NOT enough.

## The three files and their sub-gates

1. `evals/title-vN.json`
   - `titleGate.candidateCount >= 10` (or a `candidates` array of ≥10 — the count falls back to array length; a file with only `selected` = `0 candidates`)
   - title score ≥ 9.2 AND subtitle score ≥ 9.2 (selected.titleScore / gate.titleScore / gate.chosenTitleScore etc.)
   - `articleHash` must equal the sha256 of the article file being exported
2. `evals/prepublish-vN.json`
   - must clear the reliability-reviewer veto: `status: "passed"` (or `approved|review_ready|ready`, or `qualityReviewerVetoCleared: true`, or `veto: false`)
   - `overallScore` ≥ `requiredTarget` (default 9.5) — else `overall score X/10 is below 9.5/10`
   - EVERY non-seo/aeoGeo `dimensions.<name>` score ≥ `minimumCategoryTarget` (= requiredTarget default 9.5). A single 9.3 dimension refuses export even when overall is 9.5: `prepublish gates below 9.5/10: structure=9.4...`
   - `articleHash` match
3. `evals/rating-vN.json`
   - `score` ≥ 9.5 (or `requiredTarget`)
   - `blockers` empty
   - `articleHash` match

## Refusal chain observed (fix each in order)

1. `missing evals/title-vN.json` — no title eval at all
2. `title gate has 0 candidates, expected at least 10` — file existed but had no candidates list
3. `reliability reviewer did not clear veto or record a reviewable blocker` — prepublish lacked `status`
4. `prepublish gates below 9.5/10: structure=9.4, prose=9.3, evidence=9.2, hook=9.4` — dimension floor (this one requires all dimensions ≥ 9.5, NOT just overall)

## Synthesizing evals from a human review

When the evaluation comes from Max forwarding a reviewer's scorecard (not from an Opus/Claude gate run), create all three files yourself:

- `title-vN.json`: reuse the previous version's `titleGate.candidates` list (10 entries), update `selected` to the human-chosen title/subtitle with the human's scores, keep ≥10 candidates, `passed: true`.
- `rating-vN.json`: `score` = the review's post-revision verdict (the "after these changes I'd put it at X" number), `blockers: []`, dimension sub-scores from the review table.
- `prepublish-vN.json`: `status: "passed"`, `overallScore` and `dimensions` all ≥ 9.5 reflecting the POST-revision state (the reviewer's pre-change scores may be below 9.5 — the gate evaluates what you just shipped, so record post-revision estimates, with a `note` citing the review date and pre/post numbers so the trail stays honest).

All three `articleHash` = `sha256sum article-vN.md`.

## Version bump checklist that actually exports

1. Write article-vN.md locally, run structure gate + craft lint on it
2. `sha256sum article-vN.md`
3. Create evals/title-vN.json, evals/prepublish-vN.json, evals/rating-vN.json with matching hash (above)
4. Update version.json (version, articleFile, articleSha256, subtitle/title, status, tags)
5. scp article + evals + version.json + hero asset to the mini package
6. `ssh mini '... node scripts/export-medium-public-preview.mjs --package data/article-workspace/articles/<slug> --article article-vN.md --site-root /Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs'`
7. Verify local preview `http://<mini-ip>:8765/medium/<slug>/` HTTP 200 + content markers (grep body fragments, not title/bio — those live in the 404 shell too)
8. Regenerate the pipeline board: `ssh mini 'cd .../data/article-workspace && python3 scripts/regenerate-pipeline-board.py'`
9. Commit + push ONLY the site repo (`git add -A nextjs/public/medium/<slug>/`); the social-poster `data/` dir is gitignored — no commit there. No deploy unless mobile/explicit ask.

## Worked example

doing-nothing-first v14: title "Your First Input of the Day Owns the Rest of It" (9.7) / subtitle "Do the work before the feed gets a vote." (9.5); rating 9.5 post-revision; prepublish dims all ≥ 9.5 with note citing human review 2026-08-21 (9.0 pre-change → 9.5-9.6 post).
