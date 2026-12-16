# Course video re-branding pipeline (PandaVideo / App Sell)

Apply the Tantra Studio brand card to downloaded course videos: cut each video's own vendor intro, prepend the brand card. Proven on Tantric Awakening (57 videos, 10 modules); reusable on the closerconnection.online course.

## 1. Download

- Real host: `https://b-vz-e7a9e9bc-988.tv.pandavideo.com.br/<VIDEOID>/playlist.m3u8` (the `player-vz-` / `vod-` hosts give 6s stubs).
- `yt-dlp -y --no-warnings --merge-output-format mp4 -f 'bv*+ba/b' -o <ABS_OUTPUT> <url>`
- Build output paths with Python subprocess, never a bash function (bash drops a function's first arg here).
- Sources are mixed: 1928x1080/60fps (landscape, SAR 240:241) and 612x1080/30fps (portrait, SAR 135:136). Probe each file with ffprobe before editing.

## 2. Dedupe module videos

Collect every `?v=<UUID>` across all module paste files into one set. A video is new for a module iff its UUID is absent from every OTHER paste. Module lesson lists re-show earlier modules' videos — dedupe those out (the first paste that introduces the id is the module it belongs to).

## 3. Detect the intro cut point

Intro cards are near-black static frames; content is brighter. Sample the first ~20s at 1fps as raw gray, compute per-frame mean luma, cut at the first frame where `luma >= 35 AND luma - prev_luma >= 12`.

- Use LUMA, not motion: a motion threshold trips on the card's fade-in animation and over-cuts (a 5s Yoni card was cut at 1s with motion; luma gives 5s).
- cut = 0 when the video opens already-bright (talking-head intros) or is a long static reel (Playlist) — just prepend the card, no trim.

## 4. Build the brand card

Dark card `#0d0e10`; zen-circle logo (white-on-transparent from `~/Desktop/Projects/tantraStudio/assets/logos/logo-hands.png`); "TANTRA" white / "STUDIO" amber (#fec76f) in Helvetica Neue 112px; amber divider; module title (muted uppercase 44px) + lesson title (white 58px); all centered at 1928x1080. Render 3.5s with a fade-in only, plus a silent stereo track (anullsrc) at the source's sample rate so concat audio matches.

## 5. Render + concat (re-encode)

Match the intro encode to the source (width/height, fps, audio rate/channels, `profile:v main -level:v 4.2`), then concat with filter_complex (intro fade-in; source trimmed at cut) and re-encode:

```
ffmpeg -i intro.mp4 -i source.mp4 \
 -filter_complex "[0:v]fps=F,setsar=1/1[v0];[0:a]asetpts=PTS-STARTPTS[a0];[1:v]trim=start=CUT,setpts=PTS-STARTPTS,fps=F,setsar=1/1[v1];[1:a]atrim=start=CUT,asetpts=PTS-STARTPTS[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" \
 -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p \
 -c:a aac -b:a 192k -r F -movflags +faststart out.mp4
```

`setsar=1/1` (slash form) is mandatory — see the SAR pitfall.

## 6. Verify

For every output confirm `ffprobe -v error -select_streams v:0 -show_entries stream=sample_aspect_ratio -of csv=p=0` returns `1:1`, AND format duration ≈ `3.5 + source_dur - cut` (±1s), AND a contact-sheet frame at ~3.6s shows clean content with no vendor logo between the card and content.

## PITFALLS

- **setsar colon form breaks playback**: ffmpeg `setsar` takes `n/d`, NOT the `n:d` ffprobe reports. `setsar=240:241` silently becomes SAR `240:1` → horizontal scanlines ("only lines"). The frames decode fine and ffprobe still reports a valid file + correct duration, so a duration-only check misses it. Always check `sample_aspect_ratio == 1:1`.
- **GOP ~6s blocks stream-copy trim**: `-ss` + `-c copy` lands on the previous keyframe and cannot cut a 2-5s card — re-encode to cut.
- **Delegation must embed the exact video ID**: a subagent brief that says "the Module N intro" without the UUID returns nothing (it hunts local files instead). Put the full id + download URL inside the task.

## Reference runbook paths

- Edited set `~/Desktop/tantra/course/_edited/<Module N - Title>/<Lesson>.mp4`; originals `~/Desktop/tantra/course/modules/...`; pipeline + cards `~/Desktop/tantra/course/_edit_analysis/` (batch_render.py, manifest.json, cuts.json, cards/).
- 4TB destination `maxiclaw:/Volumes/4TB/<course>/`; `rsync -a` (NOT `--info=progress2` — old macOS rsync errors on it).
