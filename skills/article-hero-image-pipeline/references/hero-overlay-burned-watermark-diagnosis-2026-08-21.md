# Hero overlay diagnosis and frame rebuild (verified 2026-08-21, time-disappears article)

Symptom: Max reports "article still has 2 overlays" on a hero that vision_analyze says has ONE clean headline.
Root cause found: the source video frame had a small burned-in CHANNEL EMBLEM/WATERMARK in the bottom-right
corner (SciOne golden emblem), underneath the composited headline. Two visual layers on one image — but the
text itself was never doubled.

## Diagnosis order (do all three before believing "it's clean")

1. **Vision-analyze the deployed file**, not just the HTML. Ask explicitly: count every text/logo/emblem/
   watermark, including corners; quote exact text; say whether the headline appears once or more.
2. **Pixel-level ghost detection** to rule doubled text out/in (PIL + numpy on a machine that has them, e.g. mini):
   - Take the text band (white/bright pixels), compute self-correlation at horizontal offsets dx=1..16.
   - A doubled/ghosted text shows a self-similarity peak at the ghost offset; smooth monotonic decay means single.
   - Note: the same analysis proved the headline itself was clean — which is why text-only checks passed.
3. **Crop-zoom the corners at 2x** and vision-analyze each suspicious corner. The watermark that reads as a
   "second overlay" may be tiny, dark, and cut off (a 65x58px golden emblem in a 1400x933 hero). A whole-image
   vision pass can describe it as "partial emblem, unidentifiable" — the crop zoom is what makes it actionable.

Also render the LIVE page in a real browser and screenshot it (scrapling screenshot on an open dynamic session,
or browser tool) — this shows what the reader actually sees vs what the asset file contains. The H1 title on
the page is webpage text, NOT an image overlay; do not count it.

## Finding the exact source frame in the source video

The hero is usually a CROP of a 16:9 video frame (e.g. 1400x933 = 3:2 from a 1280x720 frame), so naive
thumbnail matching fails. Workflow that worked:

1. Download the video (yt-dlp; on 403 use `--extractor-args "youtube:player_client=web,android"`, format 18 = 360p fallback).
2. Build contact sheets with ffmpeg and let vision find the scene by description:
   - coarse: `ffmpeg -i v.mp4 -vf "fps=1/20,scale=240:-1,tile=12x12" -frames:v 1 sheet.jpg` (whole video)
   - then zoom windows around hits: `fps=1/3,scale=320:-1,tile=5x8` over a 120s window
   - Ask vision: "find the frame showing [scene]; give grid position row/col and approximate time."
3. Extract candidate times full-res: `ffmpeg -ss <t> -i v.mp4 -frames:v 1 -q:v 2 out.jpg`.
4. Verify the match with vision (same scene? watermark-free?). Histogram/row-profile pixel matching gave many
   false positives; the contact-sheet vision pass was the reliable locator.

## Rebuilding the hero cleanly (PIL)

- **Never stretch 16:9 -> 3:2 by resizing.** Crop WIDTH to 3:2 (keep height, cut sides evenly), then resize.
- **Remove letterbox bars first**: scan rows for brightness (row_bright < threshold) to find top/bottom black
  bars, crop to the picture area before the 3:2 crop.
- Composite exactly ONE headline: white fill + black stroke (stroke ≈ font_size/14), centered horizontally,
  vertically ~38% from top. Arial Bold via `/System/Library/Fonts/Supplemental/Arial Bold.ttf`.
- Verify the rebuilt file with the configured vision model (this session: Luna via auxiliary.vision): exactly
  one text overlay, no emblem, no letterbox, no distortion. Report md5 + dims + the verification quote.

## Pitfalls

- vision_analyze can 400 with `unknown variant 'image_url', expected 'text'` on some JPEGs — convert to PNG
  (PIL `im.convert('RGB').save(out.png)`) and retry; this is a payload quirk, not a broken vision backend.
- "Clean headline" vision results do NOT cover burned-in corner watermarks. The corner check is a separate step.
- Matching frames by raw histogram is unreliable for a scene whose hero is a crop of a larger frame — prefer
  vision over contact sheets, then extract + verify.
- If the rebuild's source frame is 360p, upscaling to 1400x933 is soft/low-res. Acceptable for verification;
  flag the quality tradeoff when reporting.
