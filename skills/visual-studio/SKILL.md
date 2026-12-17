---
name: visual-studio
version: 0.2.0
description: Unified visual production guide for stills, infographics, diagrams, social post graphics, explainers, animated GIFs, HyperFrames videos, and terminal or UI replays. Runs a 4-line director pass, defaults to sparse AI stills via subscription Gemini or GPT image, escalates to local HTML/SVG or HyperFrames renders for motion or exact math, and inspects every output before shipping.
metadata:
  hermes:
    tags: [visual, video, image, diagram, director, storyboard, hyperframes, explainer, infographic]
---

# Visual studio

This is the sole loaded visual skill across all agent runtimes. Older visual skills stay on disk inside `~/Desktop/Projects/skills/skills/` as backend tools only and do not get loaded into runtime skill folders (`references/inventory.md`).

Reference files inside `references/` hold deep rules and commands.

- `references/director-pass.md` - 4-line preflight template and clip beat rules
- `references/mode-still.md` - Mode 1 sparse prompt recipe, aspect ratios, and defect checklist
- `references/mode-code.md` - Mode 2 backend CLI commands, `@fontsource` paths, and host guards
- `references/house-rules.md` - Light warm paper palette, typography, and conflict resolutions
- `references/render-owners.md` - Render ownership table and pro/maxiclaw/uniclaw limits
- `references/review-gate.md` - Five ship checks, repair cap, and `earshot` Opus rubric
- `references/inventory.md` - Runtime consolidation and archived backend skills
- `references/experiment-2026-11-18.md` - Benchmark results comparing director plus HyperFrames vs `explainer-visuals`

## 1. Director pass (4 lines before rendering)

Write these 4 lines before generating any still, diagram, GIF, or video (`references/director-pass.md`).

1. Intent - One sentence stating what the viewer takes away, or `NO_IMAGE` when no visual adds clarity.
2. Hero object - One physical visual metaphor that carries the message, never a box grid or rounded card grid.
3. Locked facts - Exact verbatim numbers and strings copied from the source text. Never round figures or invent spec tags.
4. Mode pick - Choose Mode 1 (sparse AI still) by default, or Mode 2 (local code render) only when a trigger requires it.

## 2. Mode 1 - Sparse AI still (default)

Mode 1 is the default for all stills (X and LinkedIn hero graphics, blog covers, explainer graphics, and concept diagrams). It supports two approved shareable styles, both built from concise 4-to-6-sentence prompts on subscription Gemini `image-generator` or GPT image (zero paid API keys, light surface, zero purple/badges/emoji):

- **Style A - Editorial cutaway (default)** - Light warm paper (`#F7F5EF` or `#FAF8F4`), dark ink (`#181818`), 1 accent (`#C85A32` or `#1E5B70`), physical cutaway metaphor, strictly under 70 words across the canvas with 40%+ empty space.
- **Style B - Educator whiteboard** - Clean off-white whiteboard surface (`#FAFAFA`), left-to-right marker zones, charcoal/red/blue/green dry-erase markers (zero purple), crisp arrows and labels for architecture flows, mental models, engineering fixes, and Mermaid-to-sketch explainers.
- **Prompt budget** - Write 4 to 6 plain sentences. Never use 500-word slide templates.
- **Density and aspect** - Keep editorial stills under 70 words (max 3 to 4 short callouts, each number printed once, zero doubled headers). Pick `16:9` for wide link or X cards, `4:5` for vertical feed posts, or `1:1` for square frames.

Read `references/mode-still.md` for both 4-to-6-sentence prompt recipes and the AI defect checklist.

## 3. Mode 2 - Local code render (motion, replays, exact math)

Mode 2 costs about 3 to 7 min and 1.2M to 2.5M tokens. Escalate to Mode 2 ONLY when at least one trigger applies.

- Motion earns its place as an MP4 or GIF (digits typing, linear axis race, or multi-beat product demo).
- A real UI or terminal replay is needed (never draw fake app UI inside an AI still).
- Exact byte counts, math proportions, or multi-row telemetry cannot tolerate AI raster drift.
- Retired `earshot` `src/explain-*.ts` HTML cards are never used for user visual asks, Orca chats, or shareable explainers. Use Mode 1 plus `--visual-file <abs-path>` instead.

Invoke backend tools directly from disk in `~/Desktop/Projects/skills/skills/` instead of loading extra top-level visual skills into runtime folders.

- HTML/SVG still or CSS-animated GIF/MP4 - Run `~/Desktop/Projects/skills/skills/epic-infographics/scripts/{check,render,animate}.mjs` with light and warm scene-native styles (`cutaway`, `editorial`, `naturalist-plate`, `retro-print`, `hand-drawn`, `park-poster`, `isometric-world`). Approved shareable poster/infographic format whenever exact computed geometry, structured multi-callout explainers, or CSS MP4/GIF animation is needed; keep social hero stills lean when possible.
- Video, kinetic type, or post clip - Run `~/Desktop/Projects/skills/skills/post-media/template/node_modules/.bin/hyperframes` (v0.9.33) and `/Users/maxpetrusenko/.local/bin/post-media`.
- Real UI screenshot - Capture a tight element screenshot with Playwright.
- Orca and `earshot` visuals - Never use retired `earshot` `src/explain-*.ts` HTML cards, and never let `orca-chat-visuals` draw dense hand-coded SVG box walls (Section 5).

Check `df -h ~` on maxiclaw first and never render there under 2 GB free. Run one render at a time on pro. Read `references/mode-code.md`, `references/render-owners.md`, and `references/house-rules.md`.

## 4. Review gate (before shipping)

Inspect every rendered PNG (or 3 sampled frames for MP4 or GIF) with vision before handing back (`references/review-gate.md`).

1. Word count and phone legibility - Confirm social stills stay under 70 words and read clearly at 390 px width.
2. Character-for-character fact audit - Match every digit, unit, and label against source text. Catch rounded percentages, invented version tags, duplicated callouts, and identical before/after diff panels.
3. Two-second squint test - Hide the headline, eyebrow, and footer. Confirm the hero object alone still shows what changed or what matters.
4. House rules check - Verify warm paper, clean typography, no dark mode, no purple on light paper, no badges, no status pills, no emoji, and no dashes in copy.
5. Motion check - Run `ffprobe` on every MP4 or GIF to check pixel dimensions and clip duration at the target fps.

Allow at most 2 repair passes. If checks still fail, stop and report the exact blocker rather than shipping broken media.

## 5. Orca chats and `earshot`

Follow this flow for any visual in an Orca chat or `earshot` reply.

1. Generate a Mode 1 sparse still via `visual-studio` first and verify it against all 5 checks in `references/review-gate.md`.
2. When using `earshot`, pass the verified image path to `earshot run --format auto --visual-file <abs-path>`. Never pass `--visual` manually and never use retired `earshot` `src/explain-*.ts` HTML cards.
3. When not using `earshot`, display the verified Mode 1 PNG via `orca-chat-visuals` `<img src="...">`. Never let `orca-chat-visuals` draw dense hand-coded SVG box walls.

## 6. Hand-off

Report these items when finishing a visual task.

- Absolute paths of every final PNG, MP4, GIF, or sampled frame.
- Mode used (Mode 1 or Mode 2) plus backend script when Mode 2 ran.
- Word-count result and character-for-character fact audit verdict.
- Any checks that could not run, with host or tool blockers named plainly.

Attach finished media alongside social drafts. Do not commit heavy MP4s to git unless Max asks. Benchmark numbers live in `references/experiment-2026-11-18.md`.
