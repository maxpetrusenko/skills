# Medium gate prose-repair quick reference (2026-08-28)

Concrete per-failure fixes for the three executable draft gates, from the `youtube-collapse-of-ai-XaamBu5ohVw` run. Complements `anti-slop-and-storytelling-gate-gotchas-2026-08-28.md` (which documents the gotchas) — this is the FIX side.

## storytelling_abuse_lint.py

Run: `python3 .../medium-writing/scripts/storytelling_abuse_lint.py <article-vN.md>`. It emits JSON: `blockers[]` (empty = pass), `counts{}` (`shortSentenceRatio`, `shortSentenceRuns`, `essayGluePivots`), `examples{}` (per-category matching lines). Thresholds that BLOCK: glue pivots > 2 (GLUE_LIMIT is actually 2, not 6), `shortSentenceRatio` >= 0.10, `shortSentenceRuns` >= 1.

- **essayGluePivots — the regex is `\b(That is|This is|This is why|The point is)\b`, and it matches the substring "this is" INSIDE a compound phrase.** The innocent "The one useful thing to come out of all of THIS IS that ..." tripped it. Fix: dodge the substring — a colon ("The useful thing to come out of it: ..."), "which is", or "it is" all clear it. Watch for "That is why" (also matches "That is").
- **shortSentenceRatio** — keep <10%. Lengthen any sentence <=10 words ("Amazon turned the same instinct into a game." -> "...into a game of rankings."). The example of a flagged 6-8-word sentence is the #1 ratio-killer across a draft.
- **shortSentenceRun** — no 3+ consecutive sentences <=10 words. Merge a choppy run into one connective sentence ("Amazon tore down the usage leaderboard. UBS saw the throttling. And Ford learned the lesson..." -> "Amazon tore down the usage leaderboard, UBS saw the throttling, and Ford learned the lesson in the costliest way.").
- **A subtitle written as 3 short sentences is an automatic run.** Make it 2 balanced sentences (~14-18 words each) instead of 3 short ones.

## medium-structure-gate.py — negation / antithesis false positives

The `NEG_ANTITHESIS` check flags corrective negation, but the matcher is naive and fires on legitimate prose too:
- "not ... but/yet/rather/instead" INCLUDING temporal "not...yet" and "no...yet": "the work could not be done with AI instead" and "no human has built it yet" both FAIL.
  Fix by rephrasing AFFIRMATIVE, not by adding a caveat inside the negation: "why the work still demanded a person", "because the next one still has to come from a person".
- Comma-form "not X, it is Y" also fails; rephrase to "not X; the companies were doing Y" (semicolon) or drop the antithesis entirely.
- The standalone word "honestly"/"honest" trips `HONEST_FRAME` anywhere in the body — even adverbial ("how honestly it can correct").
- PASS can still be lenient if version.json is absent (skips hero-overlay + video-source body-frame checks) — a video-source article MUST declare `youtubeId` + `heroOverlay {text, asset, position:"center"}` in version.json or the pass is cosmetic.

## anti_slop_check.py

Output JSON: `sha256`, `word_count_body`, `em_dashes`, `glue_pivots`, `source_framing_refs`, `issues[]` (empty = pass). `word_count_body` is the Medium word count — it ran 1876 → 1960 across the title/hedge edits; it is a SOFT target (1500-1900; Max 2026-08-28: "wordcount is not a big issue... the must is to tell beautiful story"). 0 `source_framing_refs` needed — the draft is decentered fully (no "this interview / the video says").

## Sources-list ↔ inline-citation consistency

The reviewer flags a mismatch when the `## Sources` list names a different publisher than the inline link actually used for a precise figure. Example caught: Chegg's ~17% pop cited inline to CNBC but the Sources list carried Investopedia. Keep the Sources entry pointing at the SAME URL you cite at the claim, or the trust score drops and the reviewer calls it a citation inconsistency.

## Strict-grader (gpt-5.6-luna, via delegation) bounded-language hedge set

The grader keeps sending "revise" on categorical/synthetic essays and will always find one more over-generalization. Hedges that moved evidenceDiscipline UP this run (use these, then STOP at the revision budget — draft + <=2 revisions, then surface to Max rather than looping):
- "in the cases we can see"
- "a similar pattern is emerging in pockets of other industries" (not "across industries")
- "as current systems stand" (not "AI cannot make the next thing")
- "wherever the market has run the numbers so far" (not "you passed")
- "what may be the biggest pile in corporate history" (not "the biggest")
- "within that logic" / "the logic of the bet is that" (frame a thought-experiment, don't assert it)
- "isolated to the documented ... cases"

Cross-model review lane = `delegate_task` with the delegation backend pinned to gpt-5.6-luna — a genuine SECOND model (distinct from the orchestrator's cheap model), so it IS a valid independent review even in a session whose own model is weak. After each revise round the article hash changes → the new scorecard is against the PRE-revise hash; note that honestly, don't claim the new file is what the grader scored.

## Local preview gotcha

`render_standalone_preview.py` is HERO-ONLY: it renames the hero to `hero.jpg`, drops the body images, and prints a cosmetic "h1: MISSING". For a faithful image-complete preview, render `article-vN.md` with python-markdown (`markdown.markdown(src, extensions=["extra","nl2br"])`) into an HTML shell with relative `assets/...` image paths — verify by counting `<img` tags (expect hero + N body).
