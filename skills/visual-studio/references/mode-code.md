# Mode 2 - Local code render

Mode 2 renders visuals through deterministic local HTML, SVG, Playwright, and HyperFrames pipelines.

## Cost and trigger gate

Mode 2 costs about 3 to 7 min and 1.2M to 2.5M tokens, compared to Mode 1's ~25s and ~15k tokens. Do not start Mode 2 unless at least one of these triggers holds.

1. Motion earns its place as an MP4 or GIF (digits typing in, linear axis race, or multi-beat product flow).
2. A real UI or terminal replay is needed (never fake UI inside a raster AI image).
3. Exact byte counts, ratios, or multi-row telemetry cannot tolerate AI glyph drift.

Do not use Mode 2 to recreate retired `earshot` `src/explain-*.ts` HTML cards or `orca-chat-visuals` dense SVG box walls. Orca chats and `earshot` default to a verified Mode 1 sparse still passed via `--visual-file <abs-path>` or `<img src="...">`.

All backend tools stay archived on disk inside `~/Desktop/Projects/skills/skills/` and are invoked directly rather than loaded into runtime skill folders.

## HTML/SVG stills and CSS animations (`epic-infographics`)

Pick one light or warm scene-native style from `~/Desktop/Projects/skills/skills/epic-infographics/references/design-languages/` (`cutaway`, `editorial`, `naturalist-plate`, `retro-print`, `hand-drawn`, `park-poster`, `isometric-world`). Skip `dark-glass`, `blueprint`, and flat `swiss` unless Max asks. Drop purple chart slots (`#9268B8` in `hand-drawn.md`, `#7B5397` in `cutaway.md`).

- Approved shareable cutaway plates - Keep `epic-infographics` cutaway/editorial HTML+SVG plates (`02-epic-infographics.png` style) as an approved shareable poster/infographic format when exact math proportions, structured numbered callouts, or CSS MP4/GIF animation is wanted; keep social hero stills lean when possible.

Run preflight geometry checks before rendering (`--preset` accepts `square`, `story`, `wide`, `og`, `a4`, `tall`, or pass `--width` and `--height`).

```bash
node ~/Desktop/Projects/skills/skills/epic-infographics/scripts/check.mjs input.html --width 1080 --height 1350 --json
```

Render a PNG still (`--scale` defaults to `2`).

```bash
node ~/Desktop/Projects/skills/skills/epic-infographics/scripts/render.mjs input.html output.png --width 1080 --height 1350 --scale 2
```

Render a deterministic CSS animation to MP4 or GIF plus a 4x2 contact sheet for visual review (`--fps` defaults to `30`, `--hold` defaults to `1`).

```bash
node ~/Desktop/Projects/skills/skills/epic-infographics/scripts/animate.mjs input.html output.mp4 --width 1080 --height 1350 --fps 30 --hold 1 --sheet sheet.png
```

## Video and post clips (`post-media` and `hyperframes`)

Use the repo-bundled `hyperframes` binary (v0.9.33) because `npx hyperframes` fails offline, and use the `post-media` CLI symlinked at `/Users/maxpetrusenko/.local/bin/post-media`.

```bash
/Users/maxpetrusenko/.local/bin/post-media new <slug> --from post.json
/Users/maxpetrusenko/.local/bin/post-media render <slug> --formats feed
/Users/maxpetrusenko/.local/bin/post-media stills <slug> --formats still-feed,still-wide
```

Direct HyperFrames commands inside a composition directory (`~/Desktop/Projects/skills/skills/post-media/template/node_modules/.bin/hyperframes`).

```bash
~/Desktop/Projects/skills/skills/post-media/template/node_modules/.bin/hyperframes check --json
~/Desktop/Projects/skills/skills/post-media/template/node_modules/.bin/hyperframes snapshot --at 4.4
~/Desktop/Projects/skills/skills/post-media/template/node_modules/.bin/hyperframes render --quality looks -o out.mp4
```

Note that `snapshot --at <t>` writes two PNGs (the requested timestamp frame and an end frame). Inspect the first PNG.

## Bundled `@fontsource` fonts

Copy `.woff2` files from `~/Desktop/Projects/skills/skills/post-media/template/node_modules/@fontsource/*/files/*.woff2` into local `assets/fonts/` and declare `@font-face` rules so offline renders never fall back to system fonts. Bundled families are `fraunces`, `dm-sans`, `newsreader`, `source-sans-3`, and `ibm-plex-mono`. Reject Inter, Roboto, and Arial.

## Real UI screenshots and retired reply cards

- UI screenshots - Capture tight element bounds with Playwright and a subtle hairline border.
- Retired `earshot` HTML cards and Orca SVG box walls - Never use retired `earshot` `src/explain-*.ts` HTML cards, and never let `orca-chat-visuals` draw dense hand-coded SVG box walls. In Orca chats and `earshot`, generate a Mode 1 still, pass the 5-point vision gate, and attach it with `earshot run --format auto --visual-file <abs-path>` or `orca-chat-visuals` `<img src="...">`.

## Host safety guards

- maxiclaw low-disk guard - Run `df -h ~` before any render. Never render on maxiclaw when free disk is under 2 GB.
- pro swap guard - The fleet load guard denies heavy commands when memory or swap hits 60% or higher (swap above 0.5 GB of 1 GB counts as 100%). Run one render at a time on pro.
