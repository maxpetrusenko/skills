# Multi-Agent Packaging Contest: title + subtitle + hero as ONE funnel (verified 2026-08-21)

Session: iodized-salt article. Max wanted title+subtitle+hero updated as a package and SPECIFIED the
lane-split + blind-judge structure below. It ran 3 lanes in parallel (gpt-5.6-luna), judge picked a
winner in ~1 min total. Reusable as-is for any article where the current package may already be good.

## Core principle: the four layers are one funnel, not independent assets

- hero stops the scroll -> title creates the strongest unanswered question ->
  subtitle increases specificity/stakes WITHOUT resolving -> first paragraph pays it off.
- Each layer must do a DIFFERENT job; no element may reveal the central mechanism
  (the "reveal") before the click. Reveal leakage is a hard penalty.
- Do not optimize title, subtitle, and image independently. Judge the whole package.

## Lane split (parallel subagents, each with a lane override)

- Lane 1 — PRESERVE + IMPROVE: start from the existing package, assume it may already be strong.
  Small edits only; include an explicit "KEEP ORIGINAL" option if the original wins.
- Lane 2 — EXTERNAL IMAGE + OVERLAY: find a REAL licensable image URL FIRST (Unsplash/Wikimedia),
  let the best visual influence the title/subtitle, test 3-5 overlay texts but recommend NONE if the
  image is stronger clean. Prefer authentic photography over generated art when the article has a
  concrete object/history.
- Lane 3 — FRESH CONCEPT: ignore the current package entirely; build from the article's emotional
  hook, surprise fact, and reveal structure. If no real image fits the concept, write a
  production-ready generation brief (NEVER generate without approval).
- Lane 4 — JUDGE (after lanes return): compare all packages blind on the rubric. Pick ONE winner
  or a hybrid. "Do not reward novelty" is explicit — challengers must beat the original, not differ.
- Fallback — GENERATE: only if the judge says no real/original image clears the bar.

## Reusable lane prompt skeleton (pass to every lane)

"You are the editorial packaging agent for a long-form article. Your job is to choose the strongest
title + subtitle + hero image + optional hero overlay text as ONE coherent package. Read the full
article first. Do not assume the current title, subtitle, or image is good. Identify: the article's
true thesis, the most surprising concrete fact/story, the emotional hook, what the reader should
not know before clicking, the single visual object or scene that best represents the article
without explaining it. Optimize for clickability, shareability, mystery, credibility, and payoff.
Avoid generic clickbait and do not reveal the central mechanism too early.

Produce: the original package scored /10; 3 improved variants; 1 deliberately different challenger;
best hero concept; whether to use original image, find a real image, or generate one; final winner
with reasoning; confidence 0-100.

Hard rules: do not put the answer/reveal in title, subtitle, or overlay unless the article's value
is the explanation rather than the mystery. Prefer concrete nouns, specific numbers, anomalies,
human-scale scenes over abstractions. Avoid title/subtitle redundancy. Avoid generic phrases
('what you need to know', 'the truth about', 'this changes everything'). If using a real image,
return the direct/source URL and license. If no real image or existing image is strong enough,
write a production-ready image-generation brief. Judge the package as it would appear in a
Medium/social feed, not as isolated prose."

## Scoring rubric (weights — stops agents giving everything 9.5)

- Scroll-stop / CTR 25% | Curiosity gap / mystery 20% | Article payoff accuracy 20% |
  Hero-title coherence 15% | Shareability / memorability 10% | Credibility / non-clickbait 10%
- Penalize: reveal leakage, generic clickbait, duplicated messaging between layers, misleading
  visuals, packages that only make sense after reading.
- Mandatory judge question: "Does the image reveal too much?" — for reveal-driven articles this
  single question matters more than any other.

## Pitfall: vision-verify EVERY candidate image, including subagent picks

Lane 2's winning pick ("child with bread in bright kitchen", Wikimedia CC BY 2.0) looked perfect on
paper and scored 93/100 self-rated. Independent vision_analyze of the actual JPEG killed it: the
child's face is cropped out, the white spread on the bread reads as SUGAR/frosting, no salt in
frame — a generic lifestyle crop that could fit a parenting or sugar article. The judge then scored
it 57/100 (below the original 60).
Rule: a subagent's image recommendation is a HYPOTHESIS. Download the actual file, run
vision_analyze, and let the judge see the vision findings before deciding. Descriptions and slugs
lie; pixels don't.

## Session outcome (worked example, iodized salt)

- ORIGINAL (dropper + IODINE overlay): 60/100. Reveal check: FAILS — the word "IODINE" on the hero
  gives away the answer pre-click; clinical/drug-adjacent.
- WINNER: Lane 1 variant A — keep title, subtitle upgraded ("...reached millions through something
  people already used every day"), hero = warm farmhouse salt shakers (Unsplash 4-AW5dcysAY),
  NO overlay. 83.5/100.
- Lane 3 fresh concept (factory nozzle, Swiss 1920s): 78.5/100 — strong but needs generation and
  cleverer than clickable.
- Lane 2 (child image): 57/100 — sunk by the sugar-read.
- The subtitle change in the winner was judged an IMPROVEMENT, not a wash: "reached millions" adds
  historical/public-health scale and avoids repeating the title's "kitchen" image.
- Both lanes 2 and 3 self-scored 93/100; the judge's cross-lane scoring is what matters. Never
  trust lane self-scores.

## Deployment after the judge (fast path — see maxpetrusenko-site skill for full runbook)

- Single-article packaging change on maxpetrusenko.com = direct edit of the static mirror:
  `nextjs/public/medium/<slug>/index.html` (title/subtitle live here as plain HTML) + swap
  `assets/hero-overlay.jpg` (overlay text is BAKED INTO the JPEG, not HTML — replacing the file
  removes the overlay). Update the `<img alt>` too.
- Portrait stock photos need a 16:9 center crop before use: `sips -c <h> <w> --cropOffset <y> 0 in.jpg --out out.jpg` then vision-verify the subject stayed in frame.
- Worktree clean-ship: `git worktree add /tmp/ship-<name> origin/main`, edit, commit, checkout main
  in the worktree + ff-merge, deploy from the worktree (branch MUST be `main` or wrangler ships a
  PREVIEW alias), verify with `wrangler pages deployment list | grep Production`, then
  `git push origin main` (deploy only moves the local ref — without the push, the next origin
  deploy rolls the change back).
- Local `main` can be a stale divergent line (force-push history). Before resetting it, verify
  content parity: `git log --oneline origin/main..main` empty + `git ls-tree origin/main <path>`
  for the files the divergent commits touched. origin/main is truth; the worktree pattern avoids
  touching the divergent local main at all.
- Sync source-of-truth: the mini (social-poster `data/article-workspace/articles/<slug>/`)
  holds `article-medium.md` — update its subtitle + hero image + alt so the next pipeline export
  doesn't clobber the change. The export script (`scripts/export-medium-public-preview.mjs`) is
  GATED on `evals/title-vN.json` with 10+ candidates and score thresholds — for a single article
  that already shipped a preview, direct mirror edit is the fast path.
