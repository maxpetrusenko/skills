---
name: video-editing
description: "Use when cutting a source video into per-subject clips."
---

# Video Editing: Map, Slice, Stitch

Cut a source video into segments (by person, by shot type, by scene) and assemble the kept segments into one or more output videos. The workflow is: probe the source, map the whole timeline, confirm the keep/cut plan with the user, extract subclips, and concatenate per output.

## Workflow

1. Probe the source before editing.
   - `ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 in.mp4` for length.
   - `ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,duration -of default=noprint_wrappers=1 in.mp4` for resolution/fps.
   - Pick an edit fps and do frame math in whole frames so segment boundaries stay clean.

2. Build a timed contact sheet to see the whole video at once.
   - One frame every 2s, tiled: `ffmpeg -v error -i in.mp4 -vf "fps=1/2,scale=480:-1,tile=6x4" -frames:v 1 sheet.jpg` (6x4 grid = 24 frames = ~48s).
   - Loop the `-i` per window for longer videos (e.g. `-start_number` on an extracted frame set, or one sheet per 48s).

3. vision_analyze each sheet. Ask it to: report each cell's shot type AND which subject it features, and describe each subject's distinguishing features (hair, glasses, facial hair, clothing) so you can tell subject A from subject B across frames. Reading subject identity and shot-type per cell ON THE SAME PASS is most reliable.

4. Derive real time from FRAME ORDER, not from any burned-in timestamp.
   - With `fps=1/2`, cell N (1-based, row-major) = (N-1) * 2 seconds.
   - Sanity-check the last cell lands near the probed duration; if not, the sampling rate or the timestamp source is off.

5. CONFIRM the plan with the user BEFORE any cut. This class of work is heavy and the user expects a confirm gate before render.
   - Get the KEEP definition explicitly: "drop only tight close-up faces / keep wider energy-work shots" vs "keep only abstract/energy visuals, drop all human shots" are very different deliverables. Ask, don't assume.
   - Present the keep/cut windows and the per-subject block windows, and get a go (or the user's exact seconds) before rendering.

6. Extract each kept block to an intermediate clip. Re-encode for frame-accurate cuts:
   - `ffmpeg -ss <start> -to <end> -i in.mp4 -c:v libx264 -crf 18 -preset fast clip.mp4`.
   - Do NOT use `-c copy` for segment boundaries that must land on exact frames — it keeps packets and can start mid-frame at non-keyframe cuts. Re-encode when the cut point matters.
   - KEEP the intermediate clips. Per-subject grouping from vision is approximate; keeping clips turns a mis-assigned block into a 2-minute re-cut instead of a full re-scan.

7. Concatenate each subject's clips in order.
   - `ffmpeg -f concat -safe 0 -i list.txt -c copy out.mp4` where list.txt is `file 'clipA.mp4'` lines.
   - PITFALL (path resolution): the concat demuxer resolves each `file '...'` path RELATIVE to the list file's directory. If the list sits in a subdir and you write `subdir/foo.mp4`, it looks for `subdir/subdir/foo.mp4`. Use ABSOLUTE paths in the list (or place the list in the same dir and use bare filenames).
   - Re-encode instead if encoders/params differ across clips.

8. Verify before reporting done: each output exists, plays, and has the expected duration/segments. Name outputs by subject so the user can tell them apart.
   - If the clip must END on a specific frame (a hand close-up, or cut before a face appears), extract the real final frame with `ffmpeg -v error -sseof -0.1 -i out.mp4 -frames:v 1 -vf "scale=480:-1" end.jpg` and vision-check it — the desired frame is often ~0.5s before the nominal `-to`, so don't trust that value alone.

## Pitfalls

- Do NOT trust `drawtext=...text='%{pts\:hms}'` for timestamps on an image-sequence / `fps` input — it can render bogus values (e.g. 0.000, 0.040, ... 0.920 instead of real clock time). Get real time from frame ORDER times the sampling factor, or label cells by position. This is the single most time-wasting FFmpeg trap in contact-sheet mapping.
- Do NOT deliver a per-subject split built purely on vision subject-matching. Face/shape matching across a long video is unreliable when people are lying down, eyes closed, or back to camera, and in transition frames; automatic assignment WILL put a few seconds on the wrong subject. Confirm the subject-block boundaries with the user before rendering and keep intermediates so corrections are cheap.
- When acquiring the SOURCE, always pass `-o` to a real local directory. The youtube-downloader skill's default output `/mnt/user-data/outputs/` is a Linux/container path and does not exist on macOS — use `yt-dlp -f "bestvideo+bestaudio/best" --merge-output-format mp4 -o "%(title)s.%(ext)s" <url>` with the installed binary (e.g. /opt/homebrew/bin/yt-dlp) and an explicit output dir.

## Handoff note

For a per-subject (per-person) deliverable, the job is only done when each subject has a playable video and the user has confirmed the subject assignments. Provide the segment map in the reply so the user can point at any mis-assigned second.
