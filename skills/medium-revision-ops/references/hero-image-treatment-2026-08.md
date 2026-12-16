# Hero Image Treatment — deterministic pipeline (learned 2026-08-19)

Max's vibe for heroes/thumbnails: **dark / imperfect / cinematic**. The photograph
does NOT need to be pristine — it provides feeling; typography provides hierarchy.
Recipe: low-res real photo → aggressive crop → slight blur → warm desaturation →
dark gradient → film grain → tiny typography. AI upscalers are NOT wanted
(plasticky skin). This file records what was proven and researched in the iodine
article session.

## Proven workflow: pull frames from the source video

The article's source video (YouTube) is the best source of NEW imagery when Max
says "different images" — cropping the same thumbnail again is NOT new.

```bash
# 1. Download (default client 403s on some videos; android client works)
yt-dlp --extractor-args "youtube:player_client=android" -f 18 -o video.mp4 <url>

# 2. Extract one frame per 4s
ffmpeg -y -v error -i video.mp4 -vf "fps=1/4" -q:v 3 frame-%03d.jpg

# 3. Contact sheet for scene discovery (~every 48s = NR%12==1), then vision_analyze
montage $(ls frame-*.jpg | awk 'NR%12==1') -tile 8x5 -geometry 160x90+2+2 \
  -background black overview.jpg
# vision_analyze prompt: "This is a contact sheet of N frames from a video about X,
# sampled every ~48s. List the distinct SCENES ... I'm looking for a strong
# standalone hero candidate — a visually striking frame that is NOT the <known>
# thumbnail."

# 4. Extract the chosen scene at its timestamp
ffmpeg -ss <seconds> -i video.mp4 -frames:v 1 -q:v 2 cand.jpg
```

Pitfalls:
- `montage` may emit a ghostscript `gs` error but STILL write the output file —
  check `ls` before assuming failure.
- Frame numbering: frame-NNN at 4s spacing → timestamp = (NNN-1)*4 seconds.
- Scene-scan threshold approach (PIL fingerprint diff) over-segments videos with
  text overlays; the montage contact-sheet + vision route is more reliable.

## Deterministic treatment commands (ImageMagick)

Core grade (subject-right crop → cinematic dark):
```bash
magick INPUT -crop 860x720+420+0 +repage -resize 1200x630^ -gravity center \
  -crop 1200x630+0+0 +repage -colorspace Gray -colorize 10% -fill '#b28d68' \
  -tint 26 -blur 0x0.6 -attenuate 0.09 +noise Gaussian \
  -size 1200x630 'gradient:rgba(0,0,0,0)-rgba(10,8,6,0.9)' -gravity south \
  -compose multiply -composite OUT.png
```
Variants that worked:
- negative-space angle: crop LEFT 60% (subject hugs right edge) + stronger blur
  (0x1.4), grain 0.11 — the "photo occupies 35-50% of the frame" editorial trick.
- tight detail: crop the drop/hand moment (e.g. 640x600+330+90) + less blur.
- soft analog: heavy blur 0x3, `-brightness-contrast -4x-18 -vignette 0x18`,
  warm tint `#b79672` — faded warm film look.
- full editorial 16:9: 1200x675 canvas for cards, typography added after.

Typography via PIL (deterministic, never AI-rendered text):
- Fonts on macOS: `/System/Library/Fonts/Supplemental/Georgia.ttf` (serif) and
  `/System/Library/Fonts/SFNS.ttf` (sans). Labels small-caps + thin rule line;
  headline Georgia; brand line SFNS.
- Article-lane card copy (iodine article): `PUBLIC HEALTH / IODINE` label,
  headline `A tiny dose can travel a supply chain.`, brand `MAXPETRUSENKO.COM`.
  NEVER Tantra Studio / SOMATIC PRACTICE on the article lane.

## Satori + resvg OG cards (proven working)

1200x630 OG/social cards with deterministic typography:
```bash
mkdir -p /tmp/card-test && cd /tmp/card-test
npm init -y && npm i satori @resvg/resvg-js
```
- satori@0.29.0 + @resvg/resvg-js@2.6.2 verified. Render JSX-ish markup → SVG →
  resvg → PNG. Template = TS/JSX under version control, agent-driveable.
- **SFNS.ttf (variable font) breaks satori's opentype parser** — use
  `/System/Library/Fonts/Supplemental/Arial.ttf` or Georgia instead.
- Module resolution follows the script location: run the render script from the
  dir where `node_modules` lives (or copy the .mjs there).
- Cloudflare Edge: use `@resvg/resvg-wasm`; locally `@resvg/resvg-js`.

## AI edit-stack ranking (research 2026-08-19, full report on Desktop)

`~/Desktop/Projects/ai-image-treatment-stack-report.md` — full setup commands.
Ranking for constrained edits (outpaint negative space, remove distractions)
when the deterministic pipeline isn't enough:

1. ComfyUI + ICEdit — 9.0/10. Local/offline, API + JSON workflows, preserves
   identity. **Blocker: required Flux Fill dev assets are NON-COMMERCIAL
   licensed** — needs separate license for publishing.
2. Krita + krita-ai-diffusion — 8.5/10. Human-in-the-loop canvas edits; safest
   for real-practitioner preservation; ComfyUI underneath.
3. InvokeAI — 7.8/10. Designer-first canvas.
4. FireRed-Image-Edit — 7.3/10. Apache-2.0 but ~30GB VRAM, no Apple MPS docs.
5. Flux Kontext + ComfyUI — 6.8/10. dev model non-commercial.

Nothing diffusion-related was installed on Max's Macs as of 2026-08-19.
ComfyUI setup: clone to `~/Desktop/Projects/oss/ComfyUI`, venv, Manager +
ComfyUI_essentials + ComfyUI-Easy-Use, ICEdit official custom node, export API
JSON from UI → `POST http://127.0.0.1:8188/prompt` with `{"prompt": <api json>}`,
then websocket/history loop for output.

## Hard rules

- AI decides composition; deterministic code renders ALL typography.
- Never publish an AI edit that changes a real person's face/hands/pose without
  visual review (identity preservation gate).
- Keep the untouched source image; record crop/filter params with the output.
