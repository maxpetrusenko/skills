# Course media sourcing — public-safe stills from intimate video

When building/refreshing the online course page (`site/sessions/tantra-online-course.html`), the course demo videos are *intimate*: the model disrobes as practice begins. The routine lesson stills and the `module`-title cards differ in safety and suitability. This recipe gets reproducible, safely markable images out of the source library at `/Users/maxpetrusenko/Desktop/Tantra/course/`.

> Everything here is only invoked when sourcing course imagery. The safety gate below is the reason to read this file.

## Source layout

- `/Users/maxpetrusenko/Desktop/Tantra/course/modules/<NN - Name>/` — the actual `.mp4` files (10 modules, 57 videos total).
- `/Users/maxpetrusenko/Desktop/Tantra/course/_edit_analysis/cards/*.png` — one branded title card per module/lesson (1928x1080, black bg + logo + module title). **These are clean to use** (no nudity) but read as title cards, not footage.
- `/Users/maxpetrusenko/Desktop/Tantra/course/_edit_analysis/manifest.json` — per-module `description`/`long_description`. Source of truth for module titles, NOT for safe imagery.

## Step 1 — decide what type of frame you need

- **Showcase cards (3):** real hands-on footage preferred, but only a *specifically safe* frame (see gate).
- **Gallery tiles:** the genuinely safe frames are **fully-clothed instructor teaching/desk shots** ("How to Work with Tantra", FAQ, marketing lessons) — these are unambiguously public-safe. A draped-demo (towel covering hips/genitals, only upper back or shoulders exposed) is borderline and better avoided.
- **Title cards:** always safe fallback if no clean footage exists for a module.

## Step 2 — extract a clean frame from the source video

Do NOT screenshot the playing video — the media-player window bakes in the title bar, control strip, and timeline, and those are unusable for a marketing tile. Always `ffmpeg`-grab a fresh frame from the `.mp4`:

```bash
cd "/Users/maxpetrusenko/Desktop/Tantra/course/modules/3 - Tantric Massage for Men"
ffmpeg -v error -ss 3 -i "Lesson 6 - Lingam Relaxing.mp4" -frames:v 1 -q:v 2 -y /tmp/ts_frames/shot.jpg
```

Sample several timestamps (2/4/8/30/60s) — the early seconds are usually an establishing/draped shot; later seconds disrobe. Probe dimensions first: `sips -g pixelWidth -g pixelHeight shot.jpg` (or `ffprobe` the source) to know whether the canvas is 16:9 (`1928x1080`) or a portrait lesson (`612x1080`).

**Portrait content pillarboxed in a 16:9 canvas:** some lessons are shot vertical-social-style but stored in a 1928x1080 canvas — the content is a centered vertical strip with dark bars. Extract a timestamp, then check if it's genuinely full-bleed; if pillarboxed it will crop badly at 16:9 — discard that lesson, don't fight it.

## Step 3 — the SAFETY GATE (mandatory)

Vision-verify EVERY frame before it goes on a public page. Ask: "is this public-preview-safe for a massage course marketing page — fully clothed instructor, NO nudity, NO lingerie, NO exposed intimate anatomy, NO explicit/sexual content? Brief description." A strict gate also checks framing: head/face fully in frame, not edge-cropped.

Known failure frames to reject: nude oiled body, black-latex/lingerie/BDSM-strap rooms, a partially exposed hip/buttock even when draped, a topless client. The demo lessons frequently disrobe — do not assume an early timestamp is safe; verify the actual pixels.

## Step 4 — crop + rasterize for the tile

Raw captures are ~3000px wide; use PIL (handles the narrow no-break space in the screenshot filenames) for reproducible crops:

```python
from PIL import Image
im = Image.open('/tmp/ts_frames/shot.jpg').convert('RGB')
im = im.resize((1600, 900), Image.LANCZOS)   # 16:9 for .show-card
im.save('m3-lingam.jpg','JPEG',quality=82,optimize=True)
```

- **16:9 showcase tiles** (`aspect-ratio:16/9`): resize to 1600x900.
- **portrait instructor frames** crop badly at 16:9 (head cut). For talking-head shots keep a taller ratio — 4:3 (`aspect-ratio:4/3`) or 3:2 — and re-crop the source portrait to match: `ffmpeg -i x.jpg -vf "crop=612:459:0:20"` (612-wide source → 459 tall for 4:3). `crop=ih*16/9:ih` fails on a 612x1080 portrait (width cannot exceed source), so always pass explicit WxH.
- After any crop, re-check the DOM-rendered ratio (`getBoundingClientRect().width/height`) — the vision reviewer will misread the ratio from a screenshot; DOM measurement is authoritative.

## Naming + location

Keep the used images in `site/assets/session-imgs/course/` (flat, lowercase kebab: `m3-lingam.jpg`, `m2-marketing.jpg`). Delete unused source captures (the title-card JPGs from prior iterations) before committing, so only referenced assets ship. `grep -oE 'course/[a-z0-9_-]+\.jpg' site/sessions/tantra-online-course.html | sort -u` lists exactly what's referenced.

## Pitfalls that cost time

- **Screenshot-playback chrome** (title bar / control bar / timestamp) must be removed — ffmpeg-grab, never screenshot.
- **A demo-frame that passes a loose "clothed" check can still fail the strict gate** (e.g. draped but hip/buttock partially exposed). Run the strict framing+safety gate, not a lenient one.
- **Vision reviewers misreport aspect ratio** from a screenshot (call a 4:3 tile "16:9" or "widescreen"). Trust `getBoundingClientRect()` geometry, and confirm each source image independently if a reviewer keeps flagging ratio.
- **Screenshots of a playing video carry narrow no-break spaces in the filename** — shell `ls`/`cp` with a literal quoted string fails; use Python `glob` to copy them into the site assets.
- **Pillarboxed canvases** crop badly — reject the lesson, don't re-crop.
