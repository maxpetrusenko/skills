# Screenshot → code transcription (ground truth for task fixtures)

When Max drops screenshots of the original problem (task08_trees had 11 `images/*.webp`
portraits of the buggy `trees.py`, its traceback, and the CodeSignal challenge text), the
screenshots ARE the source of truth. The pasted conversation describing the session may
describe a modified state — transcribe the images, don't reconstruct from chat snippets.

## Pipeline (in order of reliability, verified 2026-08-05)

1. **macOS Vision OCR — best for dark-theme code.** Swift script
   `scripts/ocr_screenshot.swift` (VNRecognizeTextRequest, .accurate,
   usesLanguageCorrection=false). Prints recognized text top-to-bottom with the editor
   gutter line numbers — which let you pin exact fixture line anchors.
   ```bash
   swift ~/.hermes/skills/software-development/practice-pack-authoring/scripts/ocr_screenshot.swift /tmp/img.png
   ```
2. **tesseract — fallback, garbles code but reads light-theme prose.** Worked on the
   landscape chat screenshot, mangled the editor code (`np.nextafter` → `np nextatter`,
   `ent_left` → `eL`). `tesseract <img> stdout --psm 6`.
3. **aux vision model (vision_analyze) — last resort, flaky.** Summarizes instead of
   transcribing; failed ~50% of calls in the session. When it does work, ask for verbatim
   transcription of a NARROW region. Convert webp first:
   `sips -s format png file.webp --out /tmp/file.png`.

## Cropping for a single line

When a critical line is missed (e.g. the `fit` body hidden behind the terminal panel), crop
+ zoom the region with PIL and OCR the crop:

```python
from PIL import Image
img = Image.open("shot.png")
w, h = img.size
c = img.crop((0, int(h*0.86), w, int(h*0.98))).resize((int(w*3), int(h*0.12*3)), Image.LANCZOS)
c.save("/tmp/zoom.png")
```
Then run the Swift OCR on the crop (it beat tesseract on zoomed crops too).

## Reading phone screenshots of editors

- Tabs at top reveal the repo layout (trees.py, requirements.txt, VERSION.txt, main.sh,
  conftest.py, test_trees.py) — ship minimal versions of those files in the fixture.
- The traceback panel at the bottom pins LINE ANCHORS: `trees.py, line 300, in build_tree`
  and `line 205, in score_split` → the fixture must have `score = score_split(Y, is_left)`
  at line 300 and the assert at 205. Pad/trim blank lines and docstrings to land anchors.
- Gutter numbers may be absolute OR relative (VS Code relative mode) — cross-check against
  a traceback anchor before trusting them.
- Some screenshots are of the Claude/CodeSignal UI (challenge text, chat analysis) — the
  challenge text is itself 1-to-1 README material.

## Cross-checking the diagnosis against the transcript

After transcription, diff what the screenshots show vs what the conversation claimed:
task08's conversation claimed a uniq-based fallback and `ent_left * ent_left` at line 210;
the screenshots showed `np.nextafter(..., dtype=X.dtype)` and `ent_left * ent_right` at
line 209, plus a 4th bug (predict_single missing `np.isnan(val)`) the conversation never
named. When they disagree, the SCREENSHOT wins — and tell Max about the discrepancy in the
handoff so he can confirm the intended state.
