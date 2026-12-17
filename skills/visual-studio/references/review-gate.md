# Review gate

Every visual produced in Mode 1 or Mode 2 passes through vision inspection and these 5 checks before hand-off.

## Five mandatory checks

1. Word count and 390 px phone legibility - Confirm social stills carry fewer than 70 words, keep at least 40% empty canvas, and remain crisp when scaled down to 390 px wide. Key code-rendered text stays at least 28 px on a 1080 canvas.
2. Character-for-character fact audit - Compare every digit, percentage, unit, and technical name against source text. Reject rounded figures (such as `99.985%` turned into `99.98%`), invented spec tags (such as `SYSTEM SPEC V1.2`), repeated callouts, and identical before/after diff panels.
3. Two-second squint test - Cover the headline, eyebrow, and footer. Confirm a viewer can point at the hero object and state what changed or what matters within two seconds. If not, fix the composition rather than tweaking colors.
4. House rules check - Verify warm paper canvas (`#F7F5EF` or `#FAF8F4`), dark ink (`#181818`), and 1 accent. Reject dark mode, purple on light paper, badges, status pills, emoji, and dashes in on-screen copy.
5. Motion check (MP4 and GIF) - Run `ffprobe` to check pixel dimensions and duration at the target fps. Inspect 3 sampled frames (or the 4x2 `--sheet` PNG from `animate.mjs`) at phone size and confirm the final hold frame reads cleanly as a standalone still.

## Repair loop

Allow at most 2 repair passes. In Mode 1, rewrite only the specific failing sentence in the prompt, or switch to Mode 2 if exact numbers or text refuse to render cleanly. In Mode 2, update layout HTML or CSS and re-run `check.mjs` or `hyperframes check --json`. If checks still fail after 2 passes, stop and report the blocker.

## Automated Opus rubric (earshot and benchmark suites)

When scoring `earshot` reply cards or multi-fixture benchmarks, run `scripts/explain-score.ts` inside `~/Desktop/Projects/earshot`. It evaluates `<name>.png`, `<name>-bare.png`, and `<name>.input.txt` against Gate 1 (bare image) and 8 scored areas (1 to 10, minimum 8 to pass).

```bash
cd ~/Desktop/Projects/earshot
pnpm tsx scripts/explain-score.ts <dir> --json > scores.json
```

Report scores per image without averaging, and treat a 1-point shift as run-to-run variance. Exit code 2 indicates the subscription `claude -p --model opus` session is unavailable.
