---
name: video-segment-editing
description: "Use for cutting/compiling per-subject videos with ffmpeg."
---

# Video segment editing & per-subject compilation (ffmpeg)

Class of task: take a source video, map its timeline, select keep/cut segments (usually split by the person/subject shown), and compile them into one or more output videos. Common for Max's tantra/energy-work content: cut close-up face portraits, keep the energy-work / body-reaction shots, and produce one video per person.

## Tools that work (this Mac)
- `ffmpeg`/`ffprobe` are homebrew-installed (`/opt/homebrew/bin/ffprobe`). Probe first:
  `ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 <src>`
  plus stream dimensions/fps via `-show_entries stream=width,height,r_frame_rate`.
- Download the source with `yt-dlp` directly (homebrew-installed), NOT the youtube-downloader skill's script — that script's default output dir `/mnt/user-data/outputs` does not exist on macOS and its `pip install --break-system-packages yt-dlp` is fragile. Run:
  `yt-dlp -f bestvideo+bestaudio/best --merge-output-format mp4 -o "%(title)s.%(ext)s" -o <target-dir> <url>`

## Procedure
1. Probe the source (duration, codec, size, fps).
2. Sample the timeline into contact sheets for vision-based scene/person mapping:
   `ffmpeg -v error -i <src> -vf "fps=1/N,scale=320:-1,tile=6x4" -frames:v 1 sheet_<k>.jpg`
   One sampled frame = N seconds. Tile read order is row-major, top-left = earliest. Cover the full video with multiple 24-frame sheets (each ≈ N*24 s).
3. Map sample index -> time deterministically: cell c in sheet k (0-based sheet, 1-based cell) ≈ (k*24 + c) * N seconds. Do NOT trust drawtext timestamps — they are unreliable (see pitfalls).
4. Classify each sample via vision_analyze: ask for a COMPACT per-line table (`person + shot-type`) so the read stays terse and reliable.
5. Do a dedicated people-ID pass BEFORE locking the split: extract the clear portrait/interview frames at 540p and read them to enumerate every distinct person by identity keys (hair length/color, glasses, facial hair, clothing). The user will correct the subject count, so don't collapse people early.
6. Confirm the deliverable with the user before rendering: how many videos, and what counts as keep vs cut. The user's default for this content: cut the tight close-up face portraits, keep the wide energy-work / on-mat body-reaction shots and abstract energy visuals; split by person. '1 video [per person] is good.
7. Cut each keep segment to its own clip, keeping intermediate clips in a `_segments/` dir plus a manifest so re-cuts are cheap:
   `ffmpeg -y -v error -i <src> -ss <S> -t <dur> -vf scale=1920:1080 -c:v libx264 -preset fast -crf 20 -c:a aac -b:a 192k -pix_fmt yuv420p <out>`
   Place `-ss` AFTER `-i` for frame-accurate cuts (decodes from start; fine for short clips). When the user wants the cut to END on a specific frame/object (e.g. "end on the woman's hand"), confirm the endpoint by grabbing the final frame and vision-checking it: `ffmpeg -y -v error -sseof -0.1 -i <out>.mp4 -frames:v 1 -vf scale=480:-1 end.jpg`, then vision_analyze. If the intended frame sits a beat before the stated second, end a hair earlier to land on it. See `templates/compile_segments.py` for the full scaffold.
8. Concat per subject:
   `ffmpeg -y -v error -f concat -safe 0 -i list.txt -c copy <out>.mp4`
   Write ABSOLUTE paths in the concat list (`file '/abs/.../clip.mp4'`). ffmpeg resolves `file '...'` lines relative to the LIST file's directory, so a relative path in a list stored under `_segments/` resolves to `_segments/_segments/...` and dies with 'Impossible to open'. If copy concat fails (mismatched timebases), fall back to re-encoding the concat with `-c:v libx264 -preset fast -crf 20 -c:a aac -pix_fmt yuv420p`.
9. Downscale to 1080p by default (source is often 4K) for viewable, fast output. Tell the user the resolution and offer to re-render at source res.

## Pitfalls
- ffmpeg `drawtext=%{pts\:hms}` on an image-sequence input renders useless timestamps (e.g. 0.00→0.92 across all frames instead of real time), because the filter re-times the sequence. Anchor times by frame ORDER + the known sampling interval; never read times off a drawtext label. When you need real per-frame timestamps, add `showinfo` to the filter chain and parse `pts_time` off stderr — that yields exact decoder timestamps in the same pass, and beats both a drawtext label and index/fps arithmetic (index divided by average fps drifts several frames across a scan window).
- Vision face-ID is NOT reliable for per-second person attribution across a long clip — especially documentary footage where people lie down, eyes closed, faces occluded, and subjects interleave (A's round, then B, then A again). Never present an auto-split as certain. Flag the uncertain region, keep segment clips + a manifest, and invite per-timestamp re-slots.
- Don't enumerate people from one terse read: the same person recurs in different shots/angles and a long-haired vs short-haired vs glasses read can mislabel. Confirm identity from the sharp portrait close-ups, not the wide mat shots.
- 'Fix leftovers' (dropped/orphaned shots) means route them into the correct person's group once you have one, not the bin. If a shot shows only the facilitator or neither labelled subject, give that group its own video rather than dropping it.
- Prefer a single continuous take over a spliced compilation for a per-subject output unless the user explicitly asked to combine multiple windows. This content gets rejected as 'a compilation of many' when chopped from several source windows; the user usually wants the subject's footage as one unbroken run. When you must re-split a file you already trimmed in place, rebuild the pre-trim full version by re-concatenating its original segment clips, then cut from that — never re-derive from the already-cut output.
- `ffprobe -show_entries frame=...` walks frames to END OF FILE, not to the last value you named in the query. Bound every frame-level probe with `-read_intervals "%+21"`, or a probe that looks instant scales with file length and a whole-library pass takes hours.
- When the cut points come from a detector run over a whole library rather than from watching one source, use `video-library-batch-trimming` instead — the batch mechanics there (copy vs re-encode, contiguous-run detection, verify-each-output) are what keep a wrong detector from destroying files.

- When the user corrects you (e.g. 'there are 2 men' → 'there are 3 men + women'), trust them and re-do the people-ID pass; the correction wins over your vision read.
