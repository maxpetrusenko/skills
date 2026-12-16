# Character sheet and plate pipeline (Max, youtube-video-pipeline)

Turns real photos into (a) alpha cut-outs, (b) a character sheet, (c) a layout plate, and (d) a
12 s scene from images, with no generation and no spend. Repo: `~/Desktop/Projects/youtube-video-pipeline`.

## 1. Cut-outs — Apple Vision, offline

`tools/cutout.swift` (build: `swiftc -O tools/cutout.swift -o tools/cutout`) uses
`VNGeneratePersonSegmentationRequest(qualityLevel: .accurate)` + `VNDetectFaceRectanglesRequest`.
It emits `<prefix>_person.png` (whole figure, alpha) and `<prefix>_head.png` (head+shoulders) and
prints one JSON line: input, size, mask_size, face_norm, mask_coverage_pct.

```
./tools/cutout "/Users/maxpetrusenko/Desktop/Me - Shots/Me/Face/IMG_2644.JPG" review/ref/cutouts/max_2644 --expand 2.6
```

- Coverage near 40-50% of frame on his portraits is normal (close shots).
- No face found is normal on the body shots: `face_norm` comes back `[]` and no `_head.png` is written.
- The head crop is clamped by `ch = max(fh*4.2, cw*1.25)`; if the rect clamps to the whole image the
  source photo was already a head-and-shoulders frame, which is fine — check `mask_coverage_pct`, not size.
- Verify the mask before using it: composite it on flat mid-grey and look at hair edges and holes.

## 2. Sheet and plate build

`scripts/build_mic_scene.py` (PIL + ffmpeg) writes:

- `review/character_sheet_max.png` — panels on a checkerboard so the alpha is visibly real, room
  palette, and the numbered "feed the generator" list. Panel numbering must match the list; a
  mismatch is the defect reviewers catch first.
- `review/scene_max_mic_16x9.png` / `_9x16.png` — chest-up plate on a REAL frame of Max's room
  (`review/ref/lr_frames/f_2.png`, extracted from his locked-off `IMG_2638.MOV`), subject graded warm,
  lamp rim light on the left, cast shadows, mic prop bottom-centre, caption bar in the safe area.
- `review/layout_sheet_max_mic.png` — main frame + bubble + the geometry rules read off his three
  reference frames.
- `review/bubble_max.png` — 340 px circle, white ring, soft drop shadow (a hard white ring alone
  disappears over light video).
- `review/layout_bubble_12s.mp4` — the combined look: 12 s push-in with the bubble overlaid.

Measured bubble geometry: centre at 92.6% x / 12.7% y, width 12% of frame width, top-right, never
over the face. Keep the upper-right quadrant of the plate free of the subject so the overlay lands
clean.

## 3. Pitfalls (all hit for real)

- **A path that globs but will not open is usually U+202F.** macOS screenshot names use a NARROW
  NO-BREAK SPACE before AM/PM. `cp "Screenshot 2026-09-18 at 10.27.08 AM.png"` fails while
  `Screenshot*10.27.08*.png` matches. Copy with a glob or match on codepoints, never retype the name.
- **Say what the plate is.** A composited cut-out on a room frame is a COMPOSITION MOCK. It will not
  survive a lighting-match critique. Label it in the artifact itself and let the generator do the
  photoreal pass; the plate fixes geometry, scale, headroom and the empty quadrant.
- **Do not fake a prop and call it a mic.** A drawn mic reads as a UI icon. Keep it small, dark,
  mostly out of frame, and label it as reserving the position.
- **ffmpeg needs `-loop 1` on EVERY still input.** A second `-i` without it ends the graph after one
  frame (overlay fails, exit 234). Use `-loop 1 -t <secs> -i` per image and `-filter_complex`.
- **iPhone `.MOV` frames cannot be written as mjpeg** ("Non full-range YUV is non-standard"). Extract
  to PNG (`-pix_fmt rgb24`) instead of `.jpg`.
- **Verify a caption bar numerically, not by eye.** Compare the same y band inside the bar's x range
  against a strip outside it: inside should be far darker (60 vs 98-121 on these plates). Vision
  review claimed the bar was missing on the vertical panel; the numbers proved it was there.
