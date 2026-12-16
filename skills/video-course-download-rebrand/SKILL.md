---
name: video-course-download-rebrand
description: Use for paywalled video course download and re-brand.
---

# Video Course Download + Re-brand

Class of task: acquire a paywalled video-course's videos, name them, and prepend a branded intro card to each while cutting the vendor's own intro. Reusable across sibling courses on the same App Sell / Bubble platform.

## 1. Extract video IDs
- Login-gated Bubble/AppSell SPA returns a shell; real content only behind auth. Get the module/lesson page HTML via user pastes (`~/.hermes/pastes/*.txt`), not by scraping the URL.
- Extract embedded video IDs with regex `\?v=<uuid>` (uuid = 8-4-4-4-12 hex). Dedupe across all pastes (a lesson appears 2-3x per paste in hidden container variants — same id, no extra videos).
- YouTube-via-Plyr embeds are separate: download with yt-dlp of the youtube URL/id, not the platform.

## 2. Download (PandaVideo)
- REAL stream host: `b-vz-<libid>.tv.pandavideo.com.br`. NOT `player-vz-` (embed page) nor `vod-` (serves 6s stubs).
- Per id: `yt-dlp --no-warnings --merge-output-format mp4 -f 'bv*+ba/b' -o <ABS_OUT> "https://b-vz-<libid>.tv.pandavideo.com.br/<ID>/playlist.m3u8"`. No auth token needed when the full URL is known.
- PITFALL: bash functions drop their first arg in this agent environment — build `-o` output paths with Python `subprocess.run([...])`, never a bash function.
- Verify each: file exists, size > 2MB, and `ffprobe -v error -show_entries format=duration` > 30s (rejects the 6s stub). Retry once, else mark FAILED.

## 3. Rename
- Derive module + lesson titles from the paste headings (module folder after `N - `; lesson = filename). Keep a `Lesson N` prefix so files sort in order.

## 4. Intro-cut detection
- Intro cards are near-black static frames (mean luma ~2-20); content is brighter (luma ~50-165).
- Sample the first ~20s at 1fps, grayscale 160x90, via ffmpeg piped to rawvideo; read frames with PIL (numpy is NOT in the Hermes sandbox).
- cut = first frame where luma >= 35 AND luma >= prev + 12. If frame 0 is already bright (talking-head, no card) OR luma stays constant/dark (static reel) -> cut = 0 (prepend the card, nothing to trim).
- PITFALL: detect by the LUMA jump, NOT inter-frame motion. Card fade-ins / logo animation produce motion spikes (~8-13) that false-trigger a motion threshold and cut too early. The content boundary is a large luma jump.
- Batch the detection across all videos, print per-file cut + luma profile, then spot-check outliers with vision before baking cut values.

## 5. Brand card (PIL)
- Build a PNG at the SOURCE resolution (probe source W/H/fps/SAR first). Stack: logo / wordmark / divider / module name (uppercase, muted) / lesson title (white).
- Black-on-white logo -> white-on-transparent: `alpha = 255 - luminance` per pixel.
- Keep the whole group vertically centered with safe margins — the lesson title must NOT clip the bottom edge (crop it, not the design).
- Brand tokens live in the project skill (dark bg, accent color, logo path, font). The card should use the client's real brand, not a placeholder.

## 6. Render intro to a matched clip
- Probe source video+audio params: width, height, r_frame_rate, sample_aspect_ratio, h264 profile/level, aac sample_rate + channels.
- `ffmpeg -loop 1 -i card.png -f lavfi -i anullsrc=r=<AR>:cl=<CH> -t 3.5 -vf "fade=t=in:st=0:d=0.5,scale=<W>:<H>,format=yuv420p,setsar=<SAR>" -r <fps> -c:v libx264 -profile:v main -level:v 4.2 -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -ar <AR> -ac <CH> -shortest intro.mp4`
- A hard cut card->content is fine; add a fade-out only if you want it to fade to black first.

## 7. Concatenate (MUST re-encode)
- Single `-filter_complex concat`: intro scaled to source params + source trimmed at the cut.
- PITFALL: you CANNOT stream-copy (`-c copy`) this. Source GOP is ~6s, so `-ss N -c copy` fast-seeks to a keyframe (lands at 0 for a <6s cut and does NOT trim); the concat demuxer with `-c copy` inflates/handles timestamps wrong (huge bogus duration). Full re-encode is required.
- Output: `-c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k`. (Note: crf 20 at same resolution roughly preserves source size.)
- Validate output duration == 3.5 + (source_duration - cut) within ~1s; also check a completed file's first frames with vision (brand card 0-3.5s, no vendor logo, content after).
- Parallelize with 2-3 ThreadPoolExecutor workers (Apple Silicon); run as a background job — it is a multi-hour full re-encode of the whole library.

## 8. Storage
- Heavy media belongs on the mini 4TB `/Volumes/4TB` (this Mac fills fast), not the local disk. Mirror the module-folder structure.
- PITFALL: this Mac's default rsync 2.6.9 REJECTS `--info=progress2` (prints usage, exit 1) — use plain `rsync -a`, no progress flag.
- PITFALL: the mini's zsh globs `*.mp4` in an ssh one-liner ("no matches found") — count with `find ... -type f` (no name pattern), and get size with `du -sh`.

## 9. Verify final
- Per-module file counts sum to the total; each file ffprobe-valid (returns a duration); sizes and durations match the expected 3.5 + source - cut.

## Reuse
- Same pipeline applies to sibling courses on the same platform (App Sell / Bubble + PandaVideo). Record the pipeline + course locations in the brain project page so agents discover it.
- Copyable code (PIL card generator, exact ffmpeg probe/render/concat, remote-count): `references/intro-card-and-concat-templates.md`.