# Hero Overlay: Single-Instance Check and Repair (2026-08-21)

Max's rule: article heroes carry EXACTLY ONE text overlay. A hero with three text
instances — a baked-in source video title card ("HOW TO KILL A UNIVERSE" from a
Veritasium frame) plus the hook "THE UNIVERSE IS RIGGED" drawn twice — was the
trigger. The duplicated hook lines came from an earlier PIL compositing run that
drew the overlay twice (second line sat ~75px lower than the first, at a
different x span — easy to miss visually).

## Detection — use OCR, never the vision model

`vision_analyze` is unreliable for counting text instances: it disagreed with
itself across runs (reported 3, then 2, and described a single stroke outline as
"two instances"). Ground truth on macOS = Vision framework OCR.

- `scripts/hero-ocr.swift` (social-poster on the mini) — compiled once to
  `scripts/bin/hero-ocr`:
  `swiftc -O scripts/hero-ocr.swift -o scripts/bin/hero-ocr`
  Prints `OCR count: N` and one `TEXT: <string>` per recognized line.
- `scripts/check-hero-overlay.mjs --image <path|URL> --expect "TEXT"` — the
  gate. Fails unless OCR count == 1 AND the recognized text contains the
  expected hook (normalized, accents-tolerant: it matched "ÚNIVERSE" misreads).
- Wired into `verify-medium-public-preview.mjs` as an opt-in flag:
  `--hero-overlay "THE UNIVERSE IS RIGGED"` fetches `${publicUrl}assets/hero-overlay.jpg`
  and runs the check. Keep it opt-in: other articles use different hero
  treatments (no-overlay heroes, band styles) and would fail a blanket gate.
- Negative test pattern: point `--expect` at a DIFFERENT string (e.g. the baked
  card title) and confirm the check throws — proves it can't be satisfied by
  the wrong text.

## Repair recipe (PIL)

1. Crop out the baked top-band text (e.g. `crop((0, 110, w, h))`).
2. Locate the duplicated overlay lines. Dense-bright-row detector helps:
   rows with `mean(rgb) > 200` and `>5%` of width bright form bands — but it
   OVERFLAGS hand/panel glows, so confirm bands with OCR before patching.
   IMPORTANT: OCR the ORIGINAL image first to get true text bounds; the bright
   detector alone mis-attributes which bands are text (it missed the second
   overlay line, which sat inside a full-width glow band).
3. Erase the whole text zone generously (blur radius ~110 + brightness 0.35 +
   contrast 0.8 over the band) — a narrow band that stops short leaves a
   legible remnant at the bottom edge (exactly what happened on the first
   attempt; OCR caught it at y≈236-302).
4. Redraw ONE centered line, white fill + black stroke, bold sans
   (`Arial Bold.ttf` on macOS; stroke pass first at +2px wider, then fill
   pass), `anchor="mm"`.
5. OCR-verify: count must be 1 and text must match. Also re-run the dense-band
   detector to confirm no band in the top ~10% (baked-title guard).

## Why the check exists

Max: "there has to be a check for 1 overlay only". Without OCR the duplicated
line survived the pipeline's "overlay verified: true" flags — the old state
claimed verified while carrying 3 text instances. The check is now part of the
verification flow (opt-in per article with an overlay hero).
