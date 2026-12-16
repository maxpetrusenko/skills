# Frame Funnel: find NO-author / no-face frames mechanically (2026-08-27)

Use when a source video is mostly talking-head but you need clean non-person frames
for article images, or whenever the no-face rule kept shipping author-face frames
because a worker eyeballed a big pool by hand. The funnel is: dense sample -> YuNet
face gate -> sharpness rank -> perceptual dedupe -> contact sheet -> vision shortlist.
Only the ~20-50 survivors ever reach the vision model, so it's ~10x cheaper and the
face check is mechanical (never eyeballed).

## Why this beats scene detection + manual screen
- ffmpeg scene detection finds almost NO cuts in a talking-head lecture (1 cut in a
  37-min video). A 2s grid samples the whole duration instead.
- The old flow extracted a huge pool then hand-screened every frame -> author faces
  kept sneaking through. A YuNet face GATE drops any frame with a person BEFORE any
  model or deploy sees it.

## Stage 1 — dense sample + YuNet face gate + sharpness (Python + OpenCV)
Prereq: `uv venv /tmp/framefunnel-venv --python 3.13 && uv pip install --python /tmp/framefunnel-venv/bin/python opencv-python-headless numpy`
PREREQ GOTCHA: opencv-python-headless 5.0 bundles NO Haar cascade XMLs and has NO
`cv2.CascadeClassifier` (the `cv2/data` dir exists but is empty of .xml). Do NOT
download haarcascades. Use the DNN face detector `cv2.FaceDetectorYN`:
```bash
curl -sL -o /tmp/yunet.onnx "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx"
```
```python
import cv2, json, os
cap = cv2.VideoCapture(VIDEO); fps=cap.get(cv2.CAP_PROP_FPS); n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
det = cv2.FaceDetectorYN_create("/tmp/yunet.onnx","",(320,320),0.55,0.3,5000)
step = max(1,int(round(fps*2)))          # 2s grid
for idx in range(0,n,step):
    cap.set(cv2.CAP_PROP_POS_FRAMES, idx); ok,f = cap.read()
    if not ok: continue
    h,w = f.shape[:2]; det.setInputSize((w,h))
    _,faces = det.detect(f)                 # BGR 3-channel
    if faces is not None and len(faces)>0: continue   # drop any face
    cv2.imwrite(f"{OUT}/t-{int(idx/fps):05d}s.jpg", f)
    lap = cv2.Laplacian(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),cv2.CV_64F).var()
    results.append({"t":round(idx/fps,2),"file":..., "sharp":float(lap)})
```
Run result (2026-08-27, `t0qq9R__XiQ` Big Think, 19:26): 583 sampled, 481 dropped as
face frames, 102 no-face survivors.

## Stage 2 — dedupe into distinct graphics segments + contact sheet
Group survivors into runs by (a) time gap <= ~12s AND (b) perceptual hash hamming
distance <= ~40 of 256 bits (downscale to 16x16 grayscale, binarize by mean). Pick the
sharpest member per run -> collapses 102 -> 30 distinct segments (the "How to reclaim
your attention" card repeated 6x at different timestamps is correctly collapsed to one
candidate). Build a timestamped contact sheet with cv2 (resize to 320 wide, putText
`MM:SS` on a 26px black bar, `cv2.hconcat` rows of 6 + `vconcat`). One glance shows the
whole video's visual arc.

## Stage 3 — vision-rank ONLY the shortlist
Send the ~20-50 survivors (not 500) to vision_analyze with a structured prompt:
does it contain a person/face/body/hands; is it a diagram/chart/text/graphic; rate
visual interest 0-10 AND rank for the article's topic keywords. No-face + on-topic +
sharp => winner.

## Face-gate precedents (the no-face rule, settled)
- A cinematic hero with a MAN'S BACK to camera plus a small distant family = **0 faces**
  -> PASSES facecount/gate. Backs-of-heads and tiny distant figures are not detected as
  frontal faces.
- A **webpage screenshot** of a source article (in-focus person photo + headline/byline
  text) = a face IS detected -> FAILS the no-face gate. Reject it as a body image; keep
  it only as an unreferenced provenance/citation asset, or cite the study as a linked
  text source instead. Never "crop" a talking-head into a body image.

## macOS filename gotcha
Desktop screenshots like `Screenshot 2026-08-27 at 4.11.03 PM.png` can contain a
**non-breaking space (U+202F)** — a typed/space path or `cp "…PM.png"` fails with
"No such file or directory" even though `ls` shows it. Copy via glob / python:
`glob.glob("/Desktop/Screenshot*4.11*")` then `shutil.copy`; or `os.listdir` and match
the exact base name.

## No-cv2 / no-numpy fallback (proven 2026-08-27, oligarchy-paperwork v14)
When `cv2` and `numpy` aren't installed in the mini's default python, skip OpenCV entirely and use the
**same Apple Vision `facecount` binary the gate uses** plus PIL-only sharpness:

```bash
# build the facecount binary once (it's the sibling of medium-image-face-gate.py)
scp ~/.hermes/skills/content-publishing/medium-article-pipeline-ops/scripts/facecount.swift mini:/tmp/
ssh mini 'export PATH="/opt/homebrew/bin:$PATH"; swiftc -O /tmp/facecount.swift -o /tmp/facecount'
# extract a 2s grid over the relevant window: ffmpeg -ss <t> -t <dur> -vf "fps=1/2,scale=640:-1" -q:v 3 out/f_%03d.jpg
```

GOTCHAs:
- **`facecount <dir>` runs on a DIRECTORY, not a single file** — pass the whole frames folder (`/tmp/facecount /tmp/frames/`), output is `filename\t<count>` (one per line). It does not accept a file arg, so to screen a handful of pulled-down candidates, copy them into a temp dir and run it on that dir.
- `cv2`/`numpy` absent → can't use `cv2.FaceDetectorYN` or `cv2.Laplacian`. Sharpness fallback is PIL-only: `im.filter(ImageFilter.FIND_EDGES)` then `stdev(im.getdata())` (or `statistics.pstdev`). This matches the gate's documented "PIL FIND_EDGES stddev" cheap fallback. (Note `Image.getdata` is deprecated in Pillow 14 → use `get_flattened_data` if available.)
- Apple Vision facecount detects frontal human faces; a **historical political cartoon with illustrated figures (e.g. the 1890 Keppler "Bosses of the Senate" trust giants) counts as 0 faces** — it passes the no-face gate even though it depicts people, which is exactly right for a "robber barons were visible" section. Illustrated/period figures are acceptable; a real photo of the presenter is not.
- Always confirm the chosen frame is actually ON-TOPIC (vision_analyze it) — the Gilded Age window of a talking-head video contains website-screenshots and b-roll that aren't about the section. Pick the frame that matches the section's claim, and reword the alt/caption to describe the real image, not the topic you wish it showed.

## Deliverables
- `/tmp/ff-out/index.json` (survivors w/ t + sharp), `/tmp/ff-out/shortlist.json`
  (1 per segment), contact sheet `/tmp/ff-contact.jpg`, `/tmp/ff-shortlist/*.jpg`.
- It's an incremental screen, not a publish decision. Copy winners into the package's
  `assets/` and wire them (re-export + redeploy — see the Re-export rule).
