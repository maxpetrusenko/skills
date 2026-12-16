# 11/10 Application Notes — think-clearly/mjTgkm-h__M (v12→v14)

Moved verbatim from SKILL.md on 2026-08-17 during a size consolidation (SKILL.md hit its 100K limit). These were the "Seventh application" and "Eighth application" case-study entries under the 11/10 section. Keep them here; the SKILL.md carries a one-line pointer.

## Seventh application (2026-08-16, v12→v13, Max's 9.1/10 review, Opus 9.0 PASS)

(a) **Simplification IS an 11/10 lever — "premium" can mean LESS.** Max's review asked to simplify, compress, and CUT, and the piece went 8.8 → 9.0 (no caps, no mustFix, 0% shorts, single not-X-it-is-Y, 0 cascades). Moves that passed: over-precise one-variable diagnostic tables → pattern-read sentence ("Smoke color, density, movement, and pressure are clues about what is burning and how the fire is behaving." — firefighters read a pattern, not one variable); 6 "why smart people get it wrong" mechanisms → 2 clean failure modes (misclassify / the system changes after you touch it, holding incentives + delayed feedback); anecdote → illustrative framing ("A classic 'cobra effect' story describes..." labels it as a story, not settled history); acronym → plain sequence (DART → "The pause before you solve", Deconstruct/Analyze/Recognize/Test kept with NO acronym); binary-comparison section CUT (Ferrari/Toyota/Apple) for premium flow.

(b) **Hero replacement via web search when the video is a talking-head interview.** Scene extraction can yield NO usable non-person diagram frame at all (think-clearly: every selected AND candidate frame was a presenter or off-topic). Search Wikimedia Commons for a rights-safe diagram (verify CC0/PD by grepping the file page; download via `https://commons.wikimedia.org/wiki/Special:FilePath/<exact_filename>`), then compare web vs best frame with mini claude vision (temp-dir A/B/C/D method) AND local OCR (see Web-sourced hero section in SKILL.md for the full recipe).

(c) **Prior audit frame picks can be WRONG even when recorded as replacement picks.** `00-systems-tree.jpg` was recorded as "Systems Thinking 101 tree diagram, 9/10" in the audit reference, but vision (twice) + OCR (zero text) proved it is a presenter talking-head — the swap file was mislabeled. Verify ANY frame claimed to be a diagram with OCR before shipping: text-bearing diagrams OCR, talking heads don't.

(d) When you deliberately cut images from an article, tell Opus in the rating prompt "ignore unreferenced files in the package assets dir — only images referenced in the markdown count" to pre-empt a false frames-unused cap.

(e) The reviewed title/subtitle (Max's 9.7-picked "Most Bad Decisions Start One Step Earlier Than You Think" + payoff subtitle) rated titleClickability 8.5 / subtitle 8.0 — record Opus's higher-scoring candidates in `titleCandidatesForMax` (per item (h)) rather than chasing a swap past Max's pick.

## Eighth application (2026-08-17, v13→v14, Max's 9.4/10 refinement-only review, Opus 9.2 PASS first attempt)

(a) **A Max-directed THIRD pull quote is legal — widen the gate and pre-empt the rater.** Blueprint default is 2 blockquotes, but a Max review can direct one more ("The hardest system to diagnose is the one that supplies your reasons." at the head of the platform section). craft-gates.py check was widened from `bq == 2` to `bq in (2, 3)` with a comment (see 11/10 item 8), and the rating prompt must state the third quote is Max-approved directive wording — not a motif error or duplicate — or a strict rater may flag it.

(b) **Small-refinements-to-approved-piece prompt framing gets a first-attempt PASS.** v14 changed ONLY three things from v13 (which Opus had already rated 9.0 PASS and Max called 9.4/10 publish-ready). The prompt declared verbatim: "v14 contains ONLY Max's three refinements from his latest review — everything else is byte-identical to v13. Judge the refinements on their merits; do not re-litigate unchanged v13 text as a regression." Result: 9.2 PASS, zero caps, zero mustFix, 0 cascades, 0% shorts — and the rater's bestStrengths quoted all three refinements verbatim as the improvements. This is the refinement-only twin of item (j)'s out-of-scope line.

(c) **Diff-verify before rating even for tiny changes:** `diff article-v13.md article-v14.md` returned exactly 3 hunks matching the 3 binding items — seconds of work proving the file matches the spec before paying for the round (item (j) pattern, cheap at small scale).

(d) **Definition-softening wording pattern that satisfied a "too absolute" review:** "Chaotic systems break the link between cause and effect." (asserts causality literally ceases) → "In chaotic systems, cause and effect are too unstable or unclear to diagnose before action is required." (states a diagnostic limit, which logically EARNS the stabilize-first move; Opus called it "the most defensible of the four definitions"). Reusable shape: when a review says a claim is too absolute, re-frame from "X does not happen" to "X is too unstable/unclear to [rely on] before [action]".

(e) Confirms phone-dreams item (b) again: a PASS can carry low clickability (title 7.0 / subtitle 7.5) — record candidates in `titleCandidatesForMax`, never chase a swap past Max's pick.

(f) **A trio of one-line paragraph beats reads as deliberate visual emphasis, not choppy prose** — the mentor/data/time split passed the 0% short-sentence gate because each beat is 15-22 words, and the rater praised "visual weight without stacking short sentences". Separate beats work when each line is a full 15+ word sentence, not fragments.
