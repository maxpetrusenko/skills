# Lorem Ipsum 11/10 Restructure Run (2026-08-16)

Slug `youtube-lorem-ipsum-mystery-kl1pdqzqhm4` (Rabbit Hole, "The Lorem Ipsum Mystery"). Package on the MINI: `/Users/maxsmacmini/Desktop/Projects/social-poster/data/article-workspace/articles/<slug>/`. Started from article-v9 (rating 8.0 in state, v9 rating file itself said 9.3/no blockers), ended at article-v11, Opus 9.5 PASS.

## Blueprint mapping (11/10 on a history/mystery essay)

- **Spine:** "Defaults carry history whether anyone checks it or not." Landed paragraph two.
- **Cold open:** the page-break scene — 1914 Rackham Loeb edition of Cicero, page 36 ends mid-word (`Neque porro quisquam est qui do-`), next page begins `lorem ipsum quia dolor sit amet, consectetur, adipisci velit`. Mystery first, definitions after.
- **Early transfer (section 2):** "Every product carries a default nobody chose" — boilerplate setting / onboarding default / AI system prompt inherited from a demo.
- **Compressed ladder:** Letraset/Farey/Mosley evidence folded into one section; 1500s-folklore labor argument kept tight (half-hour to set a metal page; Updike's 1922 *Printing Types* shows only real quotations + the Catiline line).
- **Named model:** "the provenance test" — coined from the spine itself, not the source's framework. Question: "who chose this, and when, and under what pressure?" 3 examples: 1500s guess inside McClintock's correction letter; lipsum.com history blurb becoming the copied text; Laura's PageMaker typos becoming the standard.
- **Paradox ending (single allowed not-X-it-is-Y):** "The real danger was never the nonsense in the mockup. It is the authority that arrives once a default has been copied long enough."
- **2 pull quotes:** thesis line ("Every default has provenance...") + test line ("When a default feels neutral, ask one question...").
- **Headings:** "The word too rare to be gibberish" / "Every product carries a default nobody chose" / "Why the 1500s story never worked" / "The 1966 sheet had a designer's fingerprints" / "The provenance test".
- Bio with links (canonical line), read-next to Global Wealth article (pre-existing, outside RSS window — see pipeline-ops pitfall), Sources block including transcript note for Mosley-2025 (video at 22:05).

## Gate progression

- **v10:** Opus 9.4 PASS, no caps, titleClickability 8.2 (title "The Most Copied Nonsense Text on Earth Has Receipts" = "opaque payoff — receipts of what?"), 3 remainingIssues: two epigrammatic section closers, a triadic sentence trio ("Letraset made... PageMaker turned... Web templates froze..."), meaning-out/meaning-in reversal worked 3×.
- **v11 (fix round, task treated remainingIssues as binding):** cleared all three + adopted Opus's title candidate A ("The Weird Text in Every Design App Was Born on Page 36 of a 1914 Book" — personal relevance + concrete curiosity gap + specificity). Result **9.5 PASS**, titleClickability 9.2, subtitleClickability 9.0, `remainingIssues: []`, `mustFixBeforeMedium: []`, capsApplied []. Fixes: epigram closers → concrete checkable statements; triad merged into two sentences; reversal kept exactly once (the ending).
- Ratings persisted as `evals/rating-v10.json` + `evals/rating-v11.json` (each with articleHash).
- Final article sha256 `c6b08e5aae08fa2cfb4029fbd9e0d1b76863e3fb12483a57fb7867a677334198`; exported `index.html` sha256 `2e7bf5bad9e6ca61bded59448d7a7fd08da1837faeb5a63b777d564426a74be6`.

## Export + deploy sequence that worked (no WIP collisions this run)

```bash
# on mini
cp article-v11.md article-medium.md
cd /Users/maxsmacmini/Desktop/Projects/social-poster && export PATH=/usr/local/bin:$PATH
npm run articles:export-public-preview -- --package data/article-workspace/articles/<slug> --article article-v11.md --site-root /Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs --allow-low-rating
# verify exported: title marker, 2 <blockquote>, both images, bio link, sha256

# commit ONLY your slug dir (repo has other agents' WIP everywhere)
cd /Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs
git add public/medium/<slug>/ && git commit -m 'chore: <slug> preview v11' && git push origin main

# from the main Mac
gh workflow run 'Cloudflare Pages Fallback Deploy' -R appDevelopment-tech/maxpetrusenko.com --ref main
gh run list -R appDevelopment-tech/maxpetrusenko.com --limit 3   # grab YOUR run id (multiple workers deploy concurrently)
gh run watch <id> -R appDevelopment-tech/maxpetrusenko.com --exit-status
```

## Verification gotcha (see pipeline-ops pitfall)

First live curl after deploy returned 200 + correct `<title>` + bio link but `<h1>` "This page does not exist." — the 404 shell carries the article's SEO metadata. Grep BODY fragments (mid-article sentence, h1, final paradox) + images + confirm `url_effective` ends in `/index.html`. Settles within minutes; refetch.

## v13 review round (2026-08-17): Max 9.4/10 review applied → Opus 9.0 PASS

Max's 9.4/10 review of the v12 live preview, applied as the binding spec (see SKILL.md rating-prompt extras (k)-(n) for the generalized lessons):

1. Compress the historical middle: 1500s-story section ~20% (non-Laura prose 142→109 words, -24%; section total 239→201, -16%). Labor-test evidence stated fast: "Setting a page in metal type took the better part of half an hour, so fake body copy made little economic sense; specimen books before the 20th century overwhelmingly used real text." Proper-noun weight reduced: "Daniel Berkeley Updike"→"Updike", second Latin quotation (Quousque tandem abutere) dropped, "Colin Orchard"→"a publicity design manager".
2. Laura section kept verbatim (do-not-cut).
3. Irony made explicit as bold mid-section line: "The correction was right. The story inside the correction was not. Both spread together."
4. Uncertainty foregrounded: "Farey's account points to James Mosley, and the caveat comes first: the account is secondhand…" + "By Farey's account" qualifiers.
5. Provenance test tightened to "who chose this, when, and what problem were they solving at the time?"
6. Final sentence exact: "The real danger was never the nonsense in the mockup. It is the authority that arrives once a default has been copied long enough."
7. Visual artifact: no 1914-spread/Letraset frame existed (pool deleted, video unavailable); OCR of the selected pool (`scripts/batch_ocr.swift`) proved 01-mcclintock-correction.jpg IS the authentic "Lorem Oopsum" correction article → moved from the 1966 section to the McClintock section with caption "as shown in the source video". Nothing fabricated.

Result: **9.0 PASS** (down from v11's 9.5 — verdict pass + empty caps + empty mustFix = pass, no v14 round per contract), titleClickability 8.5, subtitleClickability 8.0, cascadeCount 0, speculativeHedging none, remainingIssues 3× all rater-self-cleared ("clears the epigram gate", "acceptable", "fine if the source supports it"). Note: same title scored 9.2 in v11 — clickability is rater-run variant.

Final article sha256 `b039ee6ffa21108fdd629ac6af3e8d917e6a497af1e2477eb3a222bcd3204358`; exported `index.html` sha256 `be3c05bc8de573d7188d375fe4091b78667310cedb1fa7b26e067039c3a6f6d1`. Deploy: commit `7088d7d`; first workflow run 31985041563 FAILED on fonts.gstatic.com flake (log: "Failed to fetch font file from https://fonts.gstatic.com/…") → retried once, run 31985141217 succeeded with head_sha matching. Live verified 200 → `/index.html`, H1 + final paradox + irony line + provenance + both images + bio link, no 404 shell. version.json/workflow.json/overview.md bumped to v13, status `preview_deployed_waiting_max_schedule_approval`.

## State updates (version.json / workflow.json on the mini, v11 round)

version.json: version 11, articleFile article-v11.md, title/subtitle = final, status `preview_deployed_pending_medium_approval`, rating/consensusRating 9.5, articleSha256 final, publicPreview.externalVerification {httpStatus 200, containsTitle final, method curl-after-deploy}. workflow.json: append iterations v10/v11 with statuses, ratings block {consensus 9.5, v10/v11 sub-ratings, articleFile, articleHash}, proofGates.publicPreview deployed, publicPreview.deployment {workflowRun id, verifiedAt}. overview.md frontmatter: title/subtitle/status/rating 9.5 + tags from workflow.json approvedTopics (Design, Typography, Internet Culture, History, Product Design).
