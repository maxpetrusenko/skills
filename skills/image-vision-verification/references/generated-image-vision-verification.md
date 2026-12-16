# Generated-Image Vision Verification — case study & provider quirks (2026-08-14)

Session: vision-verify 4 AI-generated Medium article images (x-hermes-analyst article). Verdicts written to
`artifacts/images/verification.json`. All analysis done WITHOUT `vision_analyze` (text-only subagent).

## Provider quirks (re-probe each session — these change)

- `OPENAI_API_KEY` (medium-automation/.env): 401 `invalid_api_key` on `gpt-4o-mini`. Structurally valid-looking key (`sk-proj-…`), dead.
- `ANTHROPIC_API_KEY`: 400 `Your credit balance is too low to access the Anthropic API` — key valid, no credit.
- `GOOGLE_AI_API_KEY`: worked for `gemini-2.5-flash` generateContent REST.
- Lesson: probe every candidate with a 10-token request before building the pipeline; classify by error body
  (401 vs 400 "credit balance"), not by key prefix.
- Anthropic image message shape (for when credit returns): `{"type":"image","source":{"type":"base64","media_type":"image/jpeg","data": b64}}` inside content parts.

## Gemini 2.5 Flash REST pattern (works, zero deps)

```
POST https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=KEY
{"contents":[{"parts":[{"text": PROMPT},
  {"inline_data":{"mime_type":"image/jpeg","data": <base64>}}]}],
 "generationConfig":{"temperature":0,"maxOutputTokens":4096,"responseMimeType":"application/json"}}
```
- `responseMimeType: application/json` forces structured output.
- TRUNCATION BUG: with maxOutputTokens 1000, gemini-2.5-flash returned JSON cut mid-string with
  `finishReason: MAX_TOKENS` — hero + synthesis + price-of-fix responses all ended mid-sentence, and the
  truncated string was saved to disk as if complete. Fix: 4096 tokens + retry on MAX_TOKENS + "close all braces" in prompt + verify `results` end with `}`.
- Responses occasionally wrapped in ```json fences — strip before json.loads.

## The verification prompt (structured verdict keys)

description (2–3 objective sentences), has_text (bool), text_samples (list), has_watermark (bool),
deformities (list of specific artifacts), scene_match (yes/partial/no), scene_notes.
Always inject: `EXPECTED SCENE: "…"` — the model judges match against it instead of guessing.

## sips crop math (zoomed analysis)

Source 2752×1536. Fractional crop: `sips -c <ch> <cw> --cropOffset <oy> <ox> src --out dst` where
cw=W*wf, ch=H*hf, ox=W*xf, oy=H*yf. Crops stay at native res (~2752px region) — plenty for OCR + zoomed vision.
Used to settle: (a) hero browser-tab count — crop upper-center 0.55W×0.45H at (0.225W, 0.12H);
(b) synthesis paper text — three side-by-side desk crops.

## OCR as arbiter — the key finding

macOS Vision OCR (accurate mode, full image) is the reliable text detector. Vision models gloss over small
text; OCR reads it. This session OCR caught the FAIL the vision model under-flagged:
- `section-price-of-fix.jpg`: OCR read `GAS METER`, `10090 m`, `waranrdba.`, `berine t`, `Resona toat`,
  `NaOWeCIH B0SH` + Cyrillic `КВИТАНЦИЯ ПОКАЗАНИЯ ОПЛАТЕ` (receipt) — clear readable + pseudo text → FAIL.
- `hero-three-tabs.jpg`: OCR found NOTHING while Gemini read "google.com" in address bars on zoom → passed
  as tiny UI chrome exception.
- `section-synthesis.jpg`: OCR nothing; Gemini read "handwritten Korean script" on center-desk papers →
  passed (illegible handwriting-texture acceptable; note in issues).
- `section-skipped-tools.jpg`: clean pass, zero issues, scene_match yes (hand reaching past one wrench to
  pick an identical one beneath = "skipped tool" visual).

## verification.json schema (article pipeline)

```json
{"per_image": [{"file": "...", "clean": true, "shows_expected_scene": true,
  "verdict": "one sentence", "issues": ["..."]}],
 "hero_click_rating": 7, "all_pass": false}
```
- hero_click_rating guidance: night-scene analyst desk w/ glowing laptop = solid moody hero → 7/10.
- all_pass=false whenever ANY image fails; pipeline should block publish on readable text.

## Runtime notes

- Total wall time for 4 images (vision + OCR + 4 crops): several minutes — run as background process and poll.
- `swift` one-shot OCR script compile takes ~10–20s per invocation; reuse a single /tmp/ocr.swift.
- python3 on this box has no pip module — use stdlib urllib only (no `requests`).

## Re-verify pass (regenerated image) — vision-model text HALLUCINATION

2026-08-14 re-verify of `section-price-of-fix.jpg` after regeneration (previous FAIL: GAS METER / Cyrillic receipt / garbled pseudo-text). Result: PASS — clean, blank unmarked dial, scene correct.

- Gemini 2.5 Flash on a permissive prompt "found" text on the machine face: 音量 / ト / B1 / garbled squiggles above the buttons — ALL hallucinations. macOS Vision OCR found NOTHING at any zoom.
- Skeptical re-prompt (temperature 0) made the model retract every claim to NONE and confirm "blank unmarked dial". The retraction is the tell: a real text claim survives skepticism, a hallucination folds.
- Protocol that resolved it: PIL (Pillow) quadrant crops (top/bottom/left/right) + tight region zooms (right 30–45% where the risky object sits), LANCZOS upscale 1.5–3x, accurate-mode OCR on every crop, then skeptical vision re-prompt.
- OCR script detail: set `usesLanguageCorrection = false` — with correction ON the recognizer "fixes" garbled pseudo-text into real words, creating false confidence in BOTH directions.
- Rule that would have saved time: flag text only if OCR detects it, OR vision transcribes it EXACTLY on the skeptical pass. A vision model that names shapes but can't transcribe them is pattern-matching grain.
- verification.json discipline: when re-verifying ONE image, leave sibling `per_image` entries untouched (parallel subagents may own them); update generated_at/method/all_pass; add `found_text: []` per entry.
- /tmp hygiene: sibling subagents share /tmp — name scripts uniquely (`gv_<articleid>.py`), never reuse generic names like `gemini_vision.py` (a sibling overwrote ours mid-run).
