---
name: youtube-thumbnail-generation
description: "Use when auto-generating a YouTube thumbnail. Model makes the art, code draws the text."
---

# YouTube thumbnail generation (model art + code text)

## Core rule

A diffusion model never draws the words. Text is code from a fixed string. Every hosted "AI thumbnail"
product renders text inside the image model — that is why they misspell, and misspelling is a 100%
failure on the one element the viewer reads. Reference bar: Nate Herk's "Anthropic Engineer Explains"
tile — two real cut-out faces, direct eye contact, dark gradient plate, matched red/green pills, one
short line, correct spelling.

## Pipeline (see research/07-thumbnails.md for dated prices, evidence, sources)

1. Record a deliberate 3-second "thumbnail take" (face to lens). Score frames: ffmpeg `fps=4` dump ->
   OpenCV Laplacian variance (keep top 15%) -> MediaPipe Face Landmarker blendshapes. Hard-reject
   `jawOpen > 0.5` or `eyeBlink > 0.4`; rank gaze-at-camera and expression after sharpness.
2. Matte locally with **BiRefNet** (MIT, $0). rembg is fine but pass `-m birefnet-general` — upstream made
   the **CC BY-NC** `bria-rmbg` the default in Aug 2026. Fallback: `fal-ai/bria/background/remove` $0.018/img.
   **Never self-host BRIA RMBG-2.0 weights on a monetized channel.**
3. Generate the plate with a **paid** image API (Gemini 3 Pro Image $0.134, Ideogram 4.0 $0.03-0.10).
   Prompt template: `prompts/07-thumbnail-plate-prompt.md`. The prompt asks for the reserved text zone to
   stay empty and forbids people — the face always comes from the real video frame.
4. Reject any plate that contains glyphs: OCR the reserved zone (PaddleOCR/Tesseract, Apache-2.0).
   This gate is what keeps "AI slop" off the channel.
5. Compose in code: `schemas/thumbnail-spec.schema.json` is the contract; render with Satori (MPL-2.0)
   -> resvg (Apache-2.0), Remotion still (free for <=3-person companies), or Pillow.
6. Export 1280x720 JPEG q85 for the API (**`thumbnails.set` caps at 2 MB**, scope `youtube.upload`,
   50 units) and 3840x2160 q85 for Studio.
7. Append `{videoId, variantId, variantHash, swappedAt}` to a ledger, then join it to the
   YouTube Analytics API metrics `videoThumbnailImpressions` / `videoThumbnailImpressionsClickRate`
   (scope `yt-analytics.readonly`) by date. The metrics do NOT record which variant was live — the join
   is the feedback loop.

## Hard rules

- Headline **2-4 words**, min font = 0.10 x canvas height, weight >=700, tracking -0.02em, line-height 0.95.
  Pills: <=6 chars, matching radius/padding/font across a pair.
- Contrast: white text + `rgba(0,0,0,0.55)` blurred underlay or a 2-3 px dark stroke; assert >=4.5:1.
  Never rely on the plate being dark enough.
- Reserve the text zone **before** placing the cutout; never overlay text on a face's eyes; keep 40 px
  gutters and leave the bottom-right 150x56 box empty (duration chip).
- Max ~5 elements. Restraint is the difference between the reference tile and slop.
- Licence leak check: FLUX `[dev]` local weights are **non-commercial** (the hosted FLUX API is fine).
  Google's free tier trains on uploads (`Used to improve our products: Yes`) — paid key only for Max's face.
- A/B: YouTube Studio **Test & Compare** grades on **watch time**, not CTR, is desktop-only, and is
  **not exposed via any API**. Changing the title/thumbnail mid-test cancels it. Under ~800 impressions
  per variant the result is mostly "Inconclusive" — at that volume, spend effort on layout discipline.

## Files

- `~/Desktop/Projects/youtube-video-pipeline/research/07-thumbnails.md` — full analysis, dated prices, security verdicts, sources.
- `.../prompts/07-thumbnail-plate-prompt.md` — the plate prompt template + post-generation gates.
- `.../schemas/thumbnail-spec.schema.json` — composition JSON Schema (validated example in the research doc, section 7.2).
