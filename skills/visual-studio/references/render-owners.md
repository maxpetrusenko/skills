# Who renders what, and where

| Job | Mode | Owner or backend path | Entry command |
| --- | --- | --- | --- |
| Hero still, blog cover, editorial cutaway, concept diagram | Mode 1 | Subscription Gemini `image-generator` or GPT image | 4-to-6-sentence sparse prompt (`references/mode-still.md` Style A) |
| Educator whiteboard explainer, flow, Mermaid-to-sketch | Mode 1 | Subscription Gemini `image-generator` or GPT image | 4-to-6-sentence whiteboard prompt (`references/mode-still.md` Style B) |
| HTML/SVG cutaway infographic or CSS-animated MP4/GIF | Mode 2 | `~/Desktop/Projects/skills/skills/epic-infographics/scripts/` | `node .../{check,render,animate}.mjs` |
| Post video and still from `post.json` | Mode 2 | `/Users/maxpetrusenko/.local/bin/post-media` | `post-media render <slug>`, `post-media stills <slug>` |
| Hand-built HyperFrames clip or still | Mode 2 | `~/Desktop/Projects/skills/skills/post-media/template/node_modules/.bin/hyperframes` (v0.9.33) | `hyperframes check --json`, `snapshot --at <t>`, `render --quality looks -o out.mp4` |
| Retired `earshot` reply cards | Retired | `~/Desktop/Projects/earshot` `src/explain-*.ts` | Never use; generate a Mode 1 still and pass `--visual-file <abs-path>` |
| Real UI screenshot | Mode 2 | Playwright from target repo | Tight element capture |
| Statistical plot fallback | Mode 2 | Python `matplotlib` or `plotly` | Only when scene-native SVG is unsuitable |
| AI video footage | Hermes lane | `ai-video-production`, `director-prompts`, `duo-motion-direction` | Hermes on maxiclaw (Seedance, Veo) |

## Host placement and guards

- maxiclaw - Run `df -h ~` first. Never render there when free disk is under 2 GB (checked 2026-11-18 at ~1 GB free on a 228 GB disk).
- pro - Local renders work, subject to the fleet load guard. Memory or swap pressure at 60% or higher blocks heavy commands (swap over 0.5 GB of 1 GB triggers 100%). Run one render at a time.
- uniclaw - Needs Chrome and `ffmpeg` installed (`hyperframes browser ensure`) before rendering video.
- Mode 1 stills and Opus review runs use subscription sessions with zero GPU load.

## HyperFrames build notes

- `snapshot --at 4.4` writes two PNGs (requested timestamp and end frame). Inspect the first file.
- Run the bundled CLI at `~/Desktop/Projects/skills/skills/post-media/template/node_modules/.bin/hyperframes` (v0.9.33). `npx hyperframes` fails offline.
- Copy `.woff2` files from `~/Desktop/Projects/skills/skills/post-media/template/node_modules/@fontsource/*/files/*.woff2` into `assets/fonts/` and declare `@font-face` rules.
- Apply `text-wrap: balance` to prevent single orphan words on the last line of headlines.
