# Max house routing

House routing and constraints when `epic-infographics` runs inside `visual-studio` or `post-media`. Run the five-line director pass in `visual-studio` before building, then follow the matching route below.

## Code-rendered images, videos, and GIFs

1. Pick ONE light or warm scene-native design language from `references/design-languages/`: `cutaway`, `editorial`, `naturalist-plate`, `retro-print`, `hand-drawn`, `park-poster`, `isometric-world`. Skip dark-ground languages (`dark-glass` `#0B0E17`, `blueprint` `#123A66`) unless Max explicitly asks. Drop purple or violet slots on light paper (`hand-drawn` `--chart-4` `#9268B8` and `cutaway` `--chart-5` `#7B5397`). Avoid flat/high-slop styles (`swiss`, `corporate-clean`, `neo-brutalist`) unless requested.
2. Build computed inline SVG where drawn objects carry the data. Never arrange data as a symmetric grid of rounded cards on a flat minimalist background.
3. Unslop all on-screen copy (no em/en dashes, no emojis, headline under nine words, exact numbers copied from the source text, phone-legible sizing at 390 px width).
4. Run `node scripts/check.mjs` on the HTML file with its preset and fix every error before rendering.
5. Render multi-beat social videos or GIFs through HyperFrames (`hyperframes` or `post-media`, defaulting to `1080x1350` for feed posts and `1600x900` for link cards). Render single-file stills or single-scene animations directly with `scripts/render.mjs` or `scripts/animate.mjs`.

## Prompt-generated raster images

Use this route only for concept hero artwork or illustrated editorial scenes via Gemini `image-generator` or GPT image on a subscription session (zero paid API keys). Never use prompt-generated raster images for exact numbers, logs, or timing values.

1. Run Steps 1-6 first (audience, goal, story angle, physical data-carrying metaphor, canvas preset) and pull the exact palette plus texture and composition tokens from ONE design language file to draft a scene-native brief.
2. Generate the image through the subscription tool, never with an API key.
3. Inspect the render against the three anti-slop gates from Step 11 (no-text squint test, template test, flat-ground test) plus the two-second test in `visual-studio` before shipping.
