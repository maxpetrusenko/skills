---
name: image-vision-verification
description: Use when vision-verifying images — cleanliness, scene, text.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [vision, image-verification, ai-images, qa, ocr, gemini]
    related_skills: [macos-screenshot-ocr, medium-article-generator]
---

# Image Vision Verification

## When to Use
- A task asks to vision-verify/gate-check images on disk: cleanliness (text, watermarks, AI deformities), scene match, click-worthiness — e.g. Medium article hero/section images before publishing.
- `vision_analyze` is missing from your toolset (text-only subagent), errors, or returns truncated/garbage analysis, and the image is local — use the REST fallback stack below.
- A vision model's claim needs settling against ground truth (OCR + zoomed crops).
- A source video needs triaging for usable, **person-free** frames (no author face, no body/hands)
  inside a talking-head piece — e.g. picking Medium article images from a YouTube source.

Verify images on disk with a vision model: cleanliness (no text/pseudo-text, no watermarks, no AI deformities), scene match against an expected description, and click-worthiness. Works when `vision_analyze` is available AND when it isn't (text-only subagent, tool missing, flaky aux model) — the fallback stack calls a vision LLM directly over REST with zero external Python deps (stdlib urllib).

## The gate (what to check on every image)

1. **text** — any readable letters/numbers/words anywhere; garbled pseudo-text counts as text too (worst offender: screens, meters, labels, papers, receipts).
2. **watermark** — visible watermark/logo stamps.
3. **deformities** — extra/missing fingers, wrong limb counts, floating/detached objects, melting/duplicated body parts, broken anatomy.
4. **scene match** — does it show the expected scene? (yes/partial/no + notes). State the expected scene IN the prompt so the model judges, not guesses.
5. **language match** — foreign-language text (e.g. Cyrillic receipt on an English-article image) = fail even when the scene is right.

## Fallback stack (when vision_analyze is unavailable)

1. **Probe API keys first** — send a tiny 10-token request to each candidate provider. 401 = invalid key, 400 with "credit balance too low" = no credit. Never assume which provider works; re-probe each session. (Observed 2026-08-14 on Max's machine: medium-automation/.env `OPENAI_API_KEY` = 401 invalid, `ANTHROPIC_API_KEY` = 400 no credit, `GOOGLE_AI_API_KEY` = worked.) Load keys programmatically from `.env` (partition on `=`, strip quotes); never print values.
2. **Gemini 2.5 Flash REST** — `generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=KEY`, body `{"contents":[{"parts":[{"text": prompt},{"inline_data":{"mime_type":"image/jpeg","data": base64}}]}], "generationConfig":{"temperature":0,"maxOutputTokens":4096,"responseMimeType":"application/json"}}`. Returns JSON directly. Ready-to-run script: `scripts/vision_verify.py`.
3. **OCR cross-check for text** — run macOS Vision OCR (see `macos-screenshot-ocr` skill) on the full image. **OCR is the arbiter for "is there text":** vision models gloss over small/pseudo text; OCR reads it. When they disagree on text, OCR wins; vision wins for scene description.
4. **Zoomed crops for ambiguity** — crop regions with `sips -c <H> <W> --cropOffset <y> <x> src --out dst` (fractional math on the known pixel dims), upscale to ~1800px, then OCR + targeted question ("how many browser tabs?", "any text on these papers?") on the crop. Settles tab counts, pseudo-text, and small-text disputes.
5. **Write verdicts to JSON** — article pipeline shape: `per_image[{file, clean, shows_expected_scene, verdict, issues}]`, `hero_click_rating` (1–10), `all_pass`. Medium pipeline location: `<article>/artifacts/images/verification.json`.

## Video-frame triage (find no-person / no-author frames)

When the image source is a **video** (usually a talking-head YouTube piece) and the article needs
person-free frames (diagrams, charts, screenshots, B-roll), don't eyeball the whole video with a
vision model. The author-face failures that kept shipping came from screening AFTER extraction with
a vision model and no deterministic face gate. Run a cheap-to-expensive **funnel** so the vision
model only ever judges a ~25-30 frame shortlist:

1. Dense-sample the video (2s grid) via `cv2.VideoCapture`.
2. **Mechanical face gate first** — discard ANY frame that detects a face. This is the hard rule
   and must run before any vision model. Use **`cv2.FaceDetectorYN`** (YuNet) — see the OpenCV trap
   below.
3. Sharpness score (Laplacian variance), keep the sharpest per segment.
4. Dedupe: perceptual hash + Hamming distance + a temporal gap, so a chart/card that recurs across
   timestamps becomes ONE segment, not N near-identical candidates.
5. Build a timestamped **contact sheet** (the "watch the whole video in one glance" move).
6. Vision-rank only the survivors; ask each: any person/face/body/hands? describe the visual; rate
   0-10.

Ready-to-run: `scripts/frame_funnel.py`. Full method + this build's OpenCV/YuNet specifics:
`references/video-frame-no-person-triage.md`. Videos that 403 on `yt-dlp`: add
`--extractor-args "youtube:player_client=android,web_safari"`.

**OpenCV trap (opencv-python-headless 5.0 on macOS):** `cv2.CascadeClassifier` is NOT exposed and
`cv2.data.haarcascades` exists but is empty — downloading Haar XMLs is useless. Use
`cv2.FaceDetectorYN` with the YuNet ONNX (fetch from opencv_zoo once, ~232KB, cached). `faces` from
`detect()` is `None` or Nx15 (bbox cols 0-3, landmarks 4-13, score col 14); `len(faces) > 0` ⇒ face.

## Pitfalls

- **`vision_analyze` reporting `media file not found` for a path that plainly exists is a PATH problem, not a missing file — fix it by COPYING, never by asking the user to re-send.** Two causes, both silent: (i) the file sits under a TCC-protected directory (`~/Desktop`, `~/Documents`, `~/Downloads`) that the tool's process cannot read, even though `ls` from your own shell lists it fine; and (ii) your literal filename does not match the real one, because macOS screenshot names carry a NARROW NO-BREAK SPACE (U+202F) before `AM`/`PM` — a hand-typed `"… 12.15.10 PM.png"` with an ordinary space fails while the file sits right there. Settle which with `ls -la <glob>`, then glob and copy rather than typing a name: `i=0; for f in ~/Desktop/Screenshot*12.15*.png; do i=$((i+1)); cp "$f" /tmp/shots/shot$i.png; done` — quote `"$f"`, because an unquoted `$(ls …)` word-splits on the spaces and copies nothing while printing `cp: <word>: No such file or directory` per fragment. Analyse from the copied path.
- **When the user says they already sent an image and a desktop-wide search finds nothing, search their project folders before asking again.** Reference material gets moved into a named folder almost immediately (a design-reference directory, a client project dir), so `find ~ -maxdepth 4 -type f \( -iname '*.png' -o -iname '*.jpg' \) -mtime -2` plus the Trash settles it in one pass. Ask for a re-send only after that comes back empty — and when several screenshots arrive at once, read them all before deciding what they ask for: they are usually one design spec split across views (list, detail, player), and the per-view notes only make sense together.
- **Gemini truncates long structured output** mid-string with `finishReason: MAX_TOKENS` (it can cut the JSON before closing braces and the parse looks fine at a glance). Fix: `maxOutputTokens` 4096, retry once on MAX_TOKENS, add "Do NOT truncate your JSON; close all braces" to the prompt, and verify saved results end in `}` before trusting them.
- **A FULL-PAGE browser capture is rejected as an `unsupported image`, and the error blames the FORMAT — it is the DIMENSIONS.** A Playwright full-page screenshot of a scrolling app is ~1170×13000 px (one long page at 3x); the API answers `400 … You have uploaded an unsupported image. Please make sure your image is valid and has one of the following formats: webp, png, jpeg, and gif` even though the file is a perfectly valid PNG. Do not re-encode into a different format — SLICE it into viewport-sized crops and read those: `ffmpeg -hide_banner -loglevel error -i page.png -vf "crop=1170:2800:0:<OFFSET>,scale=760:-1" -q:v 4 slice.png` (`sips` crops too, but `sips -c` is CENTRE-based with no plain y-offset flag, so ffmpeg is the tool for a slice at a known offset). Get the real height first with `sips -g pixelWidth -g pixelHeight`, then pick offsets from it. **Read SEVERAL slices, never just the first:** on a 13,000 px page the top slice is header and hero, and the thing you were asked to find (a search box, a filter bar, a named control) is usually in the middle. Concluding "there is no search input" from slice one is a false negative that one more crop avoids — and it is the kind of wrong answer the user then has to argue you out of.
- **Vision models contradict OCR on text** — trust OCR for text presence; trust vision for scene/aesthetics.
- **A vision model is not a diff — never use one to decide WHETHER a region changed.** It produces both failure modes: false negatives at low resolution (calling a swapped face "identical to the original") and false positives on labelled comparison grids (naming the wrong panel as changed). Vision describes WHAT is present; measurement decides IF it changed. Crop the same box from both images and compute mean-absolute difference plus the % of pixels moved beyond a threshold — an untouched region sits at `0.00%`, a real local edit moves ~10-40% of the box, and near-100% means you compared different frames. Verify frame alignment first, then trust the number over any model's prose. **Match the box to the size of the edit you expect:** that 10-40% band assumes the box is tight on the edit. A small local edit — a ~50 px face in a 1920x1080 frame — moves only ~0.1% of a full-frame box and is indistinguishable from encode noise at that scale, so a full-frame box reports a real edit as "unchanged". A tiny nonzero percentage (~0.1-0.2%) is therefore a genuine edit seen through too large a box, not "no change": shrink the box onto the feature and re-measure before concluding anything. `video-face-swap` ships `scripts/verify_swap_regions.py` for this.
- **Vision models FABRICATE text on textured surfaces** (proven 2026-08-14 re-verify): Gemini 2.5 Flash "read" 音量/ト/B1/garbled squiggles on a machine face that contained zero text — OCR found nothing at 1x/1.5x/3x zooms, and a skeptical re-prompt retracted everything to NONE. A first-pass "I see text" claim is NOT evidence. Settle it: OCR the full image + quadrant crops + tight 3x-zoomed regions (PIL LANCZOS upscale). Zero hits across zooms ⇒ no readable text.
- **Skeptical re-prompt for disputed text claims** — "Vision models often hallucinate text on textured surfaces. Only report text if you are HIGHLY confident you can read it — transcribe it exactly. Ignore reflections, highlights, shadows, dust, film grain, and button shapes. Any letters/digits ANYWHERE, including faint/partial? Transcribe or write NONE." (temperature 0.) Cannot transcribe ⇒ hallucination.
- **Flag text only if OCR detects it, OR the vision model transcribes it exactly on the skeptical pass** — a model that names shapes but cannot transcribe them is pattern-matching grain, not reading text. (Case study: `references/generated-image-vision-verification.md` → "Re-verify pass".)
- **Garbled pseudo-text rule** — an image passes the text gate only if OCR detects nothing AND no model reads words from it. Illegible handwriting-*texture* on papers passes; crisp pseudo-text (e.g. "NaOWeCIH B0SH" style) fails.
- **Tiny UI chrome exception** — address-bar text on a generated laptop screen is acceptable IF OCR detects nothing; flag it in issues, don't fail the image.
- **Tolerant JSON parsing** — models sometimes wrap output in ```json fences; strip them.
- **Time budget** — 4 images × (vision + OCR + possible crops) ≈ several minutes of API + swift compile time; run in background and poll.
- **Forbidden-content checks must cover ON-SCREEN content, not just the physical scene** — when the expected scene says "software tool icons, NO literal hand tools," zoom into the laptop screen/toolbar and enumerate icons individually. A regeneration can relocate the forbidden content: 2026-08-16 case — the image was regenerated to remove a workbench full of hand tools, but the new laptop-screen toolbar's FIRST icon literally depicted a silver wrench crossed with a black hammer. Rest of scene was perfect (greyed-out skipped folder icon + cursor, dark room). Verdict FAIL (literal_tools) despite clean text/watermark/deformity gates. See `references/regenerated-literal-tools-case-2026-08-16.md`.
- **Scene claims: settle with consistent independent zoom passes; don't apply the text-hallucination skepticism to them** — the wrench/hammer was confirmed by 3 independent passes (full image + 2 zoomed crops) with consistent, detailed, color-specific descriptions (silver wrench, black hammer, red badge). That consistency settles a SCENE claim as real content. (Inverse of the text rule where OCR arbitrates regardless of model consistency.) Ask the targeted question at each zoom ("Is the first icon literally a hand tool?") rather than relying on the free-form description.
- **Bbox-guided crops for regenerations; never reuse fixed crop fractions across attempts** — composition shifts between regenerations, so a crop recipe that worked on attempt 2 can miss attempt 3's toolbar. Two-step: (1) ask Gemini for normalized bboxes (0..1, top-left origin) of the screen AND the specific object row — NAME the exact objects in the prompt ("the row of four colored geometric icons"); the model returned `toolbar_bbox: null` when asked generically and answered correctly once the icons were named; (2) derive sips crop fractions from the returned bbox, crop, upscale to ~1800px, then run the targeted icon-enumeration probe + OCR. The screen bbox also tells you where the desk/foreground starts for the out-of-screen probe. Ready-to-run: `scripts/verify_bbox_crops.py`.
- **Gemini truncates short bbox/location JSON at small max_tokens** — a bbox-only response got cut mid-array at 512 tokens and once at 1024; use max_tokens 2048+ for any structured-location response. Same truncation pitfall as long output, but hits earlier because the array IS the whole payload (the model spends tokens on formatting before the numbers).
- **Two zoom passes returning DIFFERENT text values for the same region = hallucination tell** — attempt-3 pass: wide crop read "92%", tight crop read "10%" for the same screen, OCR zero. Inconsistent transcriptions across independent zooms are strong fabrication evidence; run the skeptical re-prompt, and only a skeptical-pass exact transcription WITH an OCR hit counts as real text. (Contrast: a CONSISTENT read across zooms is exactly what the text rule warns against — still needs OCR to settle.)
- **Probe the surrounding scene for relocated forbidden content, not just the screen** — after a FAIL-for-literal-tools regeneration, check the whole image: enumerate the icons individually AND take a desk/foreground crop asking "any physical hand tool (wrench, hammer, screwdriver)?" Attempt 3's desk probe returned laptop/cable/desk only → no relocated tools; verdict flipped to PASS. Resolution recorded in `references/regenerated-literal-tools-case-2026-08-16.md`.
- **verification.json: recompute `all_pass` after ANY per-image edit, and expect sibling-subagent concurrency** — easy miss: flip one per-image verdict to fail but leave `all_pass: true` (happened 2026-08-16; caught on re-read). When parallel subagents each verify one image and all write the same verification.json, re-read the file immediately before your write (patch tool warns if a sibling wrote first — that warning means re-read and reconcile, not blind overwrite) and re-read once more after patching to confirm both changes coexist.

- **Judge a TREATMENT on a paired sheet, and let the look overrule the numbers — never one tile.**
  When the question is whether to apply something to a whole set (brightening, colour, crop, an
  overlay), build ONE image of pairs — original left, treated right, six or more rows — and ask the
  model to rule per row AND overall, and explicitly which column it prefers **at use size** and
  whether any row got worse. A single tile cannot answer this: the sample you happened to open always
  looks fine. It catches the two real failure modes. First, a treatment that improves every measured
  number while still reading worse: a gamma + shadow-floor + saturation lift moved six dark samples
  from mean luminance 6-9 to 62-68, a large objective gain, and review still preferred the untouched
  originals — grey background, lost silhouette, visible blotching on the darkest two. Second, a
  per-row compliment coexisting with an overall rejection: here four of six rows read "improved" and
  the verdict was still the original column, because at thumbnail size the clean black silhouette
  beats a lifted, flatter frame. The OVERALL verdict decides; report the per-row detail beneath it.
  When a treatment loses, the pattern that usually reads instead adds INFORMATION rather than tone —
  type over the image — and the same review hands back the refinements that make it shippable (align
  the text blocks to one baseline, larger type, stronger gradient, keep an accent badge from
  competing with the title). Ask for those refinements in the first pass rather than shipping a
  concept and re-reviewing it.
- **A provenance claim about an asset is a claim: never write a COUNT of what exists without
  re-measuring it.** A reference document (or a report) that states "N items are missing" is read by
  every later session as fact — one such line claimed seven lessons had no still while a cross-check
  found the set complete. If a number is in the deliverable, it came from a command you ran in that
  same session, and the command is quoted beside it.

## Support files

- `scripts/vision_verify.py` — runnable verifier: key probe → Gemini full-image analysis → OCR cross-check → optional zoomed crops → results JSON. Edit `IMGDIR`/`EXPECTED`/`ENV` and run.
- `scripts/verify_bbox_crops.py` — bbox-guided verifier for REGENERATED images: full-image structured pass → Gemini normalized-bbox request (max_tokens 2048+) → 2 zoomed icon-row crops derived from the bbox → targeted icon-enumeration + desk/foreground probe → OCR cross-check → results JSON. Edit `IMG`/`ENV`/`EXPECTED`/`ROW_NAMER` and run (stdlib only).
- `references/generated-image-vision-verification.md` — 2026-08-14 case study (4 Medium article images: pass/fail decisions, provider quirks, sips crop math, verification.json schema).
- `references/regenerated-literal-tools-case-2026-08-16.md` — 2026-08-16 case: regenerated image failed for literal hand tools hiding INSIDE the scene (wrench+hammer app icon on laptop toolbar), icon-enumeration crop prompts, verification.json all_pass + sibling-concurrency lesson. Includes the attempt-3 resolution (PASS: pure geometric icons, bbox-guided crops, desk probe).
- `scripts/frame_funnel.py` — re-runnable video-frame funnel: dense sample → YuNet face gate → sharpen/dedupe → timestamped contact sheet → shortlist.json. Finds no-person frames in a talking-head source. Self-contained (downloads YuNet ONNX if missing); needs `opencv-python-headless` + `numpy`.
- `references/video-frame-no-person-triage.md` — 2026-08-27 method + worked example (Big Think `t0qq9R__XiQ`): the funnel order, OpenCV/YuNet specifics for opencv-python-headless 5.0, yt-dlp 403 workaround, and what-not-to-ship (head silhouettes, hands, dark text cards, recurring graphics, substance imagery).
