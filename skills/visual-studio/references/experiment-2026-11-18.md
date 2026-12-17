# Experiment - director pass plus HyperFrames against explainer-visuals

Date 2026-11-18. This benchmark tested whether the director pass and HyperFrames route produces better explainer images than the existing `explainer-visuals` route.

## Setup

- Fixtures (`earshot` `test/fixtures/explain/`) - `gate-threshold`, `orca-timeline`, `perf-illustrative`. Reply text served as ground truth for every image.
- Arm A - `explainer-visuals` renders from the prior `earshot` round (390 px wide at 2x, 780 px).
- Arm B - Director pass (`DIRECTOR.md`) plus one HyperFrames scene per fixture, 1080x1350, light theme, Fraunces, DM Sans, IBM Plex Mono. Stills captured at the hold frame alongside a 4.8 to 5.6 s clip.
- Scorer - Both arms used `earshot` `explain-score.ts`, Gate 1 on the bare image, then `claude -p --model opus` against the 8 of 10 bar and the same reference PNGs.
- Iteration cap - Arm B ran at most 3 rounds (Arm A's `earshot` loop also ran 3). Rounds 2 and 3 fixed issues named by the scorer.

## Scores (overall, out of 10)

| Fixture | A (explainer-visuals) | B round 1 | B round 2 | B round 3 (final) |
| --- | --- | --- | --- | --- |
| gate-threshold | 6 (7 in the earlier earshot round) | FAIL gate 1, shows "needs 0.55" after "prints three decimals" | 7 | 8 |
| orca-timeline | 8 | 7 | 8 | 8 |
| perf-illustrative | 7 | 7 | 8 | 8 |

Gate 1 (two-second test) passed 3 of 3 for Arm A. Arm B passed 2 of 3 in round 1 and 3 of 3 afterwards. Round 3 ran only for `gate-threshold`, while `orca-timeline` and `perf-illustrative` ended at round 2.

## Verdict

Director plus HyperFrames scored higher or equal on all 3 fixtures, by 2, 0, and 1 points after iteration. That margin sits inside the plus or minus 1 point noise seen across repeated runs of the same image on a 3-fixture sample. The result is slightly better, not proven.

The director pass produced the gain, not video.

- Show the bug state next to the fix (`orca-timeline` red outline on the wrong grey bar). The judge penalized Arm A for omitting the bug state.
- Drop marks that imply data absent from the reply (such as the fading waveform in `perf-illustrative` that looked like playback time).
- Name the first look and test it bare (the green 9, the green bar, the short marker).

Two parts did not help.

- HyperFrames as a still renderer matched the quality of `earshot` templates at higher manual setup cost (hand-coded layout, manual bare variant, no exact-string code pipeline).
- Motion helped only in `gate-threshold` (digits typing in and the 9 landing) and the `perf-illustrative` bar race. `orca-timeline` is a static state comparison that works as a still.

Arm B also ran on a larger canvas (1080x1350 vs 780 px wide), which left extra margin for density scores (not a controlled variable). Arm A keeps one clear advantage because it generates exact strings and numbers straight from code, whereas Arm B numbers were typed manually.

Keep `explainer-visuals` as the generator for automated reply cards, require the director pass before rendering, and reserve Mode 2 HyperFrames for multi-beat social posts or motion mechanisms.

## Files

`~/Desktop/Projects/media/visual-studio-experiment/`

- `arm-a-explainer-visuals/*.png`
- `arm-b-director-hyperframes/*.png`, `*-bare.png`, `*.mp4`
- `scores/A.json`, `B.json` (round 1), `B2.json`, `B3.json`
- `source/DIRECTOR.md`, `build.mjs` (final), `build.r1.mjs`

## Caveats

- Clip frames were spot-checked at one mid moment (`gate-threshold` at 2.0 s). The other clips checked `ffprobe` size and duration only because frame extraction on pro hit the fleet load guard.
- Arm A was not re-rendered. Its existing final render was re-scored.
