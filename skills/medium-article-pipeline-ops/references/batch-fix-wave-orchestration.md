# Batch fix-wave orchestration & worker frame verification (2026-08-19, 7-article audit wave)

Two lessons from the wave where Max's audit flags (hero overlays, stock body images, inline
lists, inline citations) were fixed across 7 article packages with parallel subagents.

## 1. Worker-reported "frames added" can be DUPLICATES of the hero/overlay asset

The universe package's worker "replaced stock body images with YouTube frames" by copying
`assets/hero-overlay.jpg` to `images/body-frame-1.jpg`, `body-frame-2.jpg`, `body-frame-3.jpg` —
all three files had the SAME sha256 and the same byte size (273319 bytes) as the hero overlay.

Why the gates missed it:
- `medium-structure-gate.py` checks body images are LOCAL paths (no remote stock, no .svg) — it
  PASSES on duplicates because the paths are valid local files.
- The worker's self-report said "img=4, stock=0" — true, but meaningless when 3 of 4 are the
  same picture.

Mandatory orchestrator verification for ANY "N frames added" claim:
```bash
ssh mini 'cd <pkg> && sha256sum images/body-frame-*.jpg assets/hero-overlay.jpg'
```
- N frames must produce N DISTINCT hashes.
- Every frame must ALSO differ from the overlay/hero asset (a frame identical to the hero means
  the worker copied the hero, not a new scene).
- Identical byte sizes across "different" frames = red flag before you even hash.
- If the worker fell back to a thumbnail/overlay copy, redo the extraction yourself (download →
  time-pool → sharpness rank → contact sheet → vision pick) or flag the article as
  unfixable-with-frames. NEVER ship duplicates as "frames".

## 2. Export-only worker wave pattern (avoids push races + deploy cancel race)

When fixing N articles concurrently:
- Workers EXPORT the preview and update version.json/workflow.json, but do NOT commit, push, or
  trigger the Cloudflare deploy.
- The orchestrator, after ALL workers land:
  1. verifies every export (gate PASS output, exported index.html: `grep -c overlay` >= 1,
     `<img` count correct, stock refs == 0, `<ol` where a numbered list is required);
  2. does ONE scoped commit on the mini site repo: `git add -A nextjs/public/medium/<slug>/`
     per slug (stages A/M/D — old removed images must show as D), single `git commit`;
  3. ONE push to main;
  4. ONE `gh workflow run "Cloudflare Pages Fallback Deploy" -R appDevelopment-tech/maxpetrusenko.com --ref main`;
  5. verifies live 200 + body markers + overlay ref for ALL slugs.
- This replaces the documented sam-altman v8 failure mode (concurrent workers auto-cancel each
  other's deploy runs on the concurrency group) with a single deploy of the final state.
- A broken export never reaches the deploy because step 1 happens before the push.

## 3. Frame-selection recipe that worked (contact sheet + vision)

For picking 3 distinct technical frames from a 26-min physics video (used for universe redo):
1. `yt-dlp --extractor-args "youtube:player_client=android" -f "18"` (format 18 is the only one
   that downloads on the android client for many videos; dash formats 403).
2. `ffmpeg -i <v>.mp4 -vf "fps=1/15,scale=1280:-1" -q:v 3 pool/f_%04d.jpg` (~100+ frames).
3. Rank sharpness: PIL `ImageFilter.FIND_EDGES` + `ImageStat.Stat(edges).stddev[0]`, top ~15.
4. Build a 5x3 contact sheet of the top-15 (PIL, filename labels), then `vision_analyze` asking
   for THREE visually DISTINCT technical frames (not near-duplicates, not talking-head closeups).
5. Copy winners to `images/body-frame-N.jpg`, `sha256sum` to confirm distinctness, update the
   article's image refs with alt text describing what each frame ACTUALLY shows (match frame
   content to the adjacent paragraph — e.g. Hoyle-resonance diagram next to the Hoyle passage).
