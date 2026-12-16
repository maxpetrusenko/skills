# Intro replacement recipe (cut platform intro + brand card)

Goal: for each downloaded course video, drop the platform's logo/intro and lead with a branded card (logo + wordmark + module + lesson). Requires re-encode; see the GOP/timebase pitfall in SKILL.md.

## 1. Detect the intro cut point (luma jump, not motion)

Sample ~20s at 1fps as gray raw (no numpy needed — parse via PIL `Image.frombytes`):

```bash
ffmpeg -hide_banner -loglevel error -ss 0 -t 20 -i "$SRC" -vf fps=1,scale=160:90 -f rawvideo -pix_fmt gray - out.raw
```

Per frame compute mean luma (`Image.histogram()`) and the inter-frame diff. Card frames are near-black (luma < 30); content is bright (≥ 50, often 100+).

Content starts at the first 1fps frame where `luma[i] >= 35 AND luma[i] - luma[i-1] >= 15`. Scan from index 1; if frame 0 is already bright → cut = 0. Videos with a long/static intro (constant dark luma, e.g. PlayList reels that stay ~14-26) or content-from-0 talking heads have no boundary → cut = 0 (prepend card, no trim).

Do NOT use an inter-frame motion threshold — the card's fade-in animation spikes diff (~10-13 at 1-2s) and falsely cuts early.

## 2. Build the brand card (PIL)

Full-res canvas (e.g. 1928x1080), dark bg (#0d0e10), amber accent (#fec76f). White logo on transparent from a black-on-white source: `alpha = 255 - luminance`, put that as the `A` channel on a pure-white RGBA image (the black-line zen-circle logo inverts cleanly this way).

Layout that avoids clipping (learned the hard way): keep the bottom title line ≥ 5-8% above the bottom edge; start the logo around ~y=150, then wordmark below it, thin amber divider, module title (small caps), then lesson title. Tighten vertical spacing so the lesson title sits within the frame. Save then **vision-check the card** before mass-producing for dozens of videos.

## 3. Render the intro to a segment matching the SOURCE params

Probe each source (width/height/fps/SAR/audio_rate/channels) — do not assume all are 1928x1080/60/240:241/48000/2. Render the card as a short (~3.5s) silent clip with a fade-in:

```bash
ffmpeg -loop 1 -i card.png -f lavfi -i anullsrc=r=$ARATE:cl=$CH -t 3.5 \
 -vf "fade=t=in:st=0:d=0.5,scale=$W:$H,format=yuv420p,setsar=$SAR" \
 -r $FPS -c:v libx264 -profile:v main -level:v 4.2 -crf 19 -pix_fmt yuv420p \
 -c:a aac -b:a 192k -ar $ARATE -ac $CH -shortest intro.mp4
```

## 4. Concat intro + trimmed source (filter-complex, re-encode)

```bash
ffmpeg -i intro.mp4 -i "$SRC" -filter_complex \
 "[0:v]setpts=PTS-STARTPTS,fps=$FPS,setsar=$SAR[v0];[0:a]asetpts=PTS-STARTPTS[a0];\
  [1:v]trim=start=$CUT,setpts=PTS-STARTPTS,fps=$FPS,setsar=$SAR[v1];[1:a]atrim=start=$CUT,asetpts=PTS-STARTPTS[a1];\
  [v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" \
 -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p \
 -c:a aac -b:a 192k -r $FPS out.mp4
```

Verify the output duration = intro_len + (source_len - CUT), and view the intro->content transition strip (frames at 0,1,2,3,4,5,6,7s) to confirm no black flash or logo residue.

## Parallel + disk notes

Run the per-video encode across ~3 workers (`ThreadPoolExecutor`, each worker is ffmpeg subprocess). Encode is the long pole (multi-hour for 4h of footage at veryfast) — run in background. A full `_edited` copy roughly doubles media footprint; check free disk first and route heavy output to a 4TB external `/Volumes/4TB/<Course>/` via rsync. Build cards for ALL videos first with PIL, then the batch script only shells to ffmpeg (no runtime PIL dependency).
