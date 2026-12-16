# Case: Literal hand tools hiding INSIDE the scene (2026-08-16)

Regenerated Medium article image `section-skipped-tools.jpg` (article
`x-hermes-analyst-2066883577141428563`) — expected scene: laptop screen with a
toolbar of small abstract SOFTWARE tool icons (search/browse/file access), one
icon greyed out and skipped by a cursor arrow, dark room, documentary editorial
style. MUST NOT show literal hand tools / wrenches / hammers.

## What happened

- Original Aug-14 version showed a workbench cluttered with literal hand tools
  (wrong scene) → regenerated Aug-16.
- Regeneration fixed the physical scene but moved the forbidden content INTO
  the screen: the toolbar's FIRST icon was a literal silver wrench crossed with
  a black hammer (red notification badge), on a white rounded-square tile.
- Rest of the scene was correct: greyed-out folder/document icon with diagonal
  line + cursor arrow over it (the "skipped" tool), blue cloud, paintbrush +
  palette, speaker, gear icons.
- Verdict: **FAIL (literal_tools)**. `clean: true` (text/watermark/deformity
  gates all pass) but `shows_expected_scene: false`.

## Method that settled it

1. Full-image Gemini 2.5 Flash pass (temp 0, JSON schema incl.
   `literal_tools_present` + `icon_description`). It flagged the wrench+hammer
   with `scene_match: "no"` on the first pass.
2. Two zoomed sips crops of the screen area, upscaled to 1800px:
   - `screen_wide`: wf 0.62, hf 0.55, xf 0.19, yf 0.12
   - `screen_tight`: wf 0.42, hf 0.30, xf 0.29, yf 0.22
3. Targeted JSON question per crop (not free-form):
   `{"icons_left_to_right": [...], "first_icon_is_literal_hand_tool": bool,
   "greyed_out_icon": "...", "cursor_over_greyed_icon": bool,
   "readable_text": "..." or "NONE"}`
4. macOS Vision OCR (accurate) on full image + both crops: **zero text
   detections** everywhere → text gate passes. Vision read a red-badge digit
   ("1") only on the tight crop → flagged as minor sub-threshold UI chrome,
   same class as the hero's tiny address-bar text (OCR arbitrates: nothing).

## Confirmation rule applied

3 independent passes (full + 2 crops), consistent color-specific descriptions
(silver wrench, black hammer, red badge) ⇒ settled scene claim, NOT
hallucination. Contrast with TEXT claims, where OCR wins regardless of model
consistency and first-pass "I see text" is never evidence.

## verification.json consistency lesson

- After flipping a per-image verdict to fail, `all_pass` was left `true` —
  caught only on the post-edit re-read. ALWAYS recompute `all_pass` after any
  per-image change.
- A sibling subagent was writing the same verification.json concurrently (patch
  tool warned "modified by sibling subagent"). Recovery: re-read the file
  before writing (never patch from a stale snapshot), and re-read after to
  confirm both edits coexist.

## Resolution (attempt 3, same day) — PASS

Third regeneration passed verification; the case closed with `all_pass: true`.

- Toolbar now shows four pure GEOMETRIC icons: solid blue circle, solid yellow
  square, greyed-out grey triangle (the skipped third icon), solid green
  hexagon — no objects depicted inside any icon. Cursor arrow passes over the
  greyed triangle. Desk area: laptop/cable/desk only.
- Flow that worked: full-image structured pass → Gemini normalized-bbox request
  for screen + icon row (first generic ask returned `toolbar_bbox: null`;
  re-ask naming the exact icons worked; bbox JSON truncated at 512 and 1024
  max_tokens — use 2048+) → 2 zoomed ~1800px crops derived from the bbox →
  targeted icon-enumeration probe per crop → desk/foreground probe → macOS
  Vision OCR on full image + both crops (zero detections).
- Text gate: wide crop read "92%", tight crop read "10%" — DIFFERENT values for
  the same screen, OCR zero ⇒ hallucination tell. Skeptical re-prompt returned
  `NONE` (confidence 0) → no readable text.
- verification.json: per-image verdict flipped FAIL→PASS, `all_pass` recomputed
  `false`→`true` (all 4 images now pass).
