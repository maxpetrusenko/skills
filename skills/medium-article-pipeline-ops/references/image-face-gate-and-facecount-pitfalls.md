# Image no-face gate + facecount pitfalls (2026-08-25)

The `scripts/medium-image-face-gate.py` gate ENFORCES Max's "every image no-face"
rule by running Apple Vision facecount itself on the hero + every body frame.
Built and validated on the "Work" article; the pitfalls below are what bit during
implementation and use.

## How facecount.swift actually works (read before writing a gate around it)

- It takes a **directory**, not individual files: `facecount <dir>`.
- It scans ONLY `*.jpg` in that dir (`f.hasSuffix(".jpg")`), so **non-jpg assets
  are ignored unless converted first** (use `sips -s format jpeg <in> --out <tmp>.jpg`).
- Prints one line per jpg: `<filename>\t<faceCount>` (tab-separated). Non-jpg files
  produce NO line; unreadable ones produce `<name>\tERR`.
- Zero-face check: `grep -c $'\t0$' faces.txt`.

## Gate implementation pitfall — you MUST stage copies, not just record filenames

My first draft of the gate set `screen_map[r] = basename(dest)` in the `.jpg`
branch but never actually copied the file into the temp screening dir. facecount
therefore ran on an EMPTY dir and returned nothing -> every frame read as
"no-facecount-result". Fix: `shutil.copy(p, dest)` (or convert via sips) for each
local asset into ONE temp dir, then run facecount once on that dir. A gate that
"remembers filenames" but doesn't stage the bytes is silently vacuous.

## The critical insight: facecount==0 is NOT "clean"

Apple Vision facecount detects **faces only**. It does NOT catch watermarks,
logos, readable text, or people whose faces are too small/undetected. On the Work
video, **133/556 frames were facecount-0**, yet vision-check showed they were:
- watermarked (Kinolibrary, Bekaar Films, "Rick88888888" overlays),
- text/logo-heavy (a WeWork facade with the logo, Sony/Coca-Cola billboards with a
  burned-in timestamp, a Russian news-article screenshot, a pomodoro-timer tablet),
- or person-containing (ancient Greek vase-painting figures, harvest workers).

So a genuinely usable no-face frame needs BOTH `facecount==0` AND a **vision pass**
confirming no logos / no readable text / no watermark / no human figure. A frame
that only passes facecount is not a clean hero/body candidate. Add a vision check
(one `vision_analyze` per candidate, or a quick montage) before accepting it.

## Presenter-driven source: "real source frame" vs "no-face" is a real conflict

For a talking-head essay video, the on-topic body frames show the presenter — a
large **central face** that cropping cannot remove (observed: `02-calvin-work-virtue`
and `06-personal-burnout` were the same presenter-at-desk shot). The facecount-0
B-roll is watermarked/text/person-heavy, so no clean no-face source replacement
exists. This is a genuine rule conflict between "video-source body images must be
real source frames" and "no-face on EVERY image."

Resolution (per the skill's own rule — surface, do NOT wave through):
1. If the source yields a clean no-face frame, use it (hero especially).
2. If it can't, **surface it plainly and let Max pick**. Reasonable options:
   - scope the no-face rule to the HERO (its original intent was avoiding a
     talking-head hero) and accept presenter body frames,
   - generate concept body images (breaks the real-source-frame rule),
   - trim the face-bound image slots.
   Recommend the HERO-scoped option for talking-head essays — the presenter IS the
   content there. Never fabricate a "clean" rating to clear the gate.
