# Video frame triage — finding no-person / no-author frames (2026-08-27)

Class of task: a source YouTube video is mostly a talking head (author on camera), but an article
needs clean NON-PERSON frames (diagrams, charts, screenshots, text cards, B-roll). The recurring
Medium failure was author-face frames shipping because the pipeline screened AFTER extraction with
a vision model, with no deterministic face gate. This is the fix: a cheap-to-expensive **funnel**
that runs a mechanical face gate BEFORE any vision model, so the expensive model only ever judges
a ~25-30 frame shortlist.

Worked example: Big Think interview "Your brain wasn't built to hold this much information"
(videoId `t0qq9R__XiQ`, 19:26). Result: 583 frames sampled on a 2s grid, 481 dropped by the face
gate (author's face / any person), 102 no-person survivors, deduped to 30 distinct graphics
segments, vision model judged only those 30. Best finds: a "Sleep cycle" hypnogram chart at 12:14,
a 3-panel dopamine/addiction montage at 06:36, and the "How to reclaim your attention" checklist
card (shown ~6x across timestamps — dedupe correctly treats those as the SAME graphic, pick one).

## The funnel (order matters)

1. **Dense sample** the whole video on a grid (2s default): `cv2.VideoCapture`, seek via
   `cap.set(CAP_PROP_POS_FRAMES, idx)`, step = round(fps * interval).
2. **Mechanical face gate** — YuNet DNN (OpenCV `FaceDetectorYN`). Discard ANY frame that
   detects a face. This is the non-negotiable hard rule and must run first. Score threshold ~0.55
   is a good balance for talking heads (catches profile/turned faces without over-pruning graphics).
3. **Sharpness** — Laplacian variance on grayscale, keep the sharpest per segment.
4. **Dedupe** — perceptual hash (downsample 16x16, binarize by mean) + Hamming distance
   (~40/256) AND a temporal gap (~12s) to group a repeated graphic across timestamps into one
   segment; pick the sharpest representative per segment. Without dedupe, one checklist card or
   one chart that recurs 6 times becomes 6 near-identical candidates.
5. **Contact sheet** — OpenCV montage of thumbnails with `MM:SS` labels. This is the "watch the
   whole video in one glance" move; lets a human pick timestamp regions instantly.
6. **Vision model** on the ~survivors only (see `scripts/frame_funnel.py` + the parent skill's
   verification gates). Ask each: any person/face/body/hands? describe the visual; rate 0-10.

## OpenCV on macOS (this build) — the trap and the fix

- `opencv-python-headless` 5.0 does **NOT** expose `cv2.CascadeClassifier` at all, and
  `cv2.data.haarcascades` directory **exists but is empty** (no XMLs bundled). Downloading Haar
  XMLs is useless. Do not waste time here.
- The working detector is **`cv2.FaceDetectorYN`** (YuNet). It needs a model ONNX file; fetch it
  once (cached, ~232KB):
  `https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx`
- Usage: `det = cv2.FaceDetectorYN_create(model,"",(320,320),0.55,0.3,5000)`; per frame
  `det.setInputSize((w,h)); _, faces = det.detect(bgr_frame)`. `faces` is `None` or an Nx15 array:
  cols 0-3 = x,y,w,h; cols 4-13 = 5 facial landmarks; col 14 = score. `len(faces) > 0` ⇒ has a face.
- The harmless `setPreferableTarget Targets are not supported by the new graph engine for now`
  warning is expected; ignore it.
- Env note (not a product rule — just setup): this Mac's `browser-use-env` python has PIL but no
  cv2. Install into an isolated venv: `uv venv /tmp/ff-venv && uv pip install --python
  /tmp/ff-venv/bin/python opencv-python-headless numpy`.

## yt-dlp 403 trap

`yt-dlp` with the default client returns HTTP 403 on many videos. Add
`--extractor-args "youtube:player_client=android,web_safari"` and a low resolution format
(`-f "bv*[height<=360]+ba/b[height<=360]"`). 360p is plenty for article frames.

## Don't ship these

- ANY frame with a face or person body **or hands** — the hard rule is no author, no person, no
  partial body. An over-the-shoulder shot where a head silhouette is in the foreground is a fail
  even though the "subject" isn't the author. (This exact case shipped once: the vision worker had
  been delegated the pick but its environment lacked claude, so it never vision-verified.)
- A frame whose "visual" is just dark text on black (title cards, credits, end cards) — low value.
- The same graphic repeatedly (dedupe handles it, but if you select manually, pick ONE copy).
- Substance/edgy imagery (e.g. the cocaine montage) — clean and on-topic but flag it for review
  before publishing.

## Files in this session

- `scripts/frame_funnel.py` — re-runnable whole funnel (sample → face gate → dedupe → contact
  sheet → shortlist.json). Self-contained; downloads the YuNet model if missing.
