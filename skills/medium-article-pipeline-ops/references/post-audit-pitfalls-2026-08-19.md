# Post-audit pitfalls — 2026-08-19 second review wave

Max's second review of the 7-article batch surfaced five recurring failure modes that the
blocking structure gate alone does not catch. Audit checks below match live-HTML verification.

## 1. Hero overlays get CLAIMED but not RENDERED

Workers repeatedly reported "added text overlay" while the live hero was a plain photo with
no visible text. Affected: ai-world-war, time-disappears, oil-crisis, smarter (all failed).

- The exporter renders `![alt](src)` as a bare `<figure><img>` — nothing enforces overlay text.
- Verification must check the RENDERED ASSET, not the alt attribute or the worker's claim.
- Recipe: download the hero image, then OCR-lite or pixel-check for text (PIL: crop the
  overlay band and check ink density, or run `tesseract` if available). Report honestly if
  you cannot verify text rendering.
- Max verbatim: "i still dont see text overlays on any of the articles."

## 2. Video-source articles prefer REAL YouTube FRAMES as heroes over stock photos

Max rejected the Wikimedia datacenter photo for ai-world-war: "youtube has much better
frames for it."

- For any article whose source is a video, extract frames with yt-dlp/ffmpeg (low-res
  download, PIL FIND_EDGES sharpness rank, no faces — crop person/webcam pips).
- Prefer the best technical frame; only fall back to stock photos or generated images.

## 3. Inline "1. 2. 3. ..." inside one paragraph is NOT a Medium list

time-disappears rendered `1. <strong>What is...</strong> ... 2. ... 3. ...` inside a single
`<p>`. The exporter only creates `<ol>/<li>` from real markdown list items.

- Reviewers explicitly asked for "a proper Medium list".
- The markdown must use separate list lines.
- Live verification must grep for `<ol` / `<li`, not the literal "1." text.

## 4. "honest" frame vs factual use — judgment list (audited)

The live-audit regex flags both rhetorical and factual uses. Only the rhetorical frame gets
rewritten; keep the factual/scientific calibrations.

Banned (rewrite):
- "here is my honest opinion" / "to be honest"
- "the honest position/answer/reading"
- "honest core of it"

KEPT (factual / scientific calibration):
- "A turn limit keeps the loop honest"
- "a leader can be honest"
- "the honest claim has to stay narrower"
- "the physically honest version"

## 5. "how you do one article you do all" (Max steering rule)

Any structure/voice/hero fix discovered on one article must be applied across the WHOLE
thread's articles, not just the flagged one. When Max flags article N, dispatch a sweep
covering all live packages in the same class, or explicitly report which were skipped and why.
