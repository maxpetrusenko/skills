# Google Flow shared video URLs

Session pattern from 2026-04-30.

When the user provides a URL like:

`https://labs.google/fx/tools/flow/shared/video/<uuid>`

Operational workflow:

1. Try the direct Open Graph video endpoint first. For a shared URL ending in `<uuid>`, fetch:

```bash
VID="<uuid>"
PAGE="https://labs.google/fx/tools/flow/shared/video/$VID"
MEDIA="https://labs.google/fx/api/og-video/shared/$VID"
OUT="/tmp/video-understanding-flow-$VID"
mkdir -p "$OUT"
curl -LfsS -H 'User-Agent: Mozilla/5.0' -H "Referer: $PAGE" "$MEDIA" -o "$OUT/video.mp4"
file "$OUT/video.mp4"
```

This endpoint can return `video/mp4` directly even when browser navigation to the shared page falls through to Google sign-in. Also check `https://labs.google/fx/api/og-video/thumbnail/shared/$VID` if a poster/thumbnail is enough.

2. If the direct OG endpoint fails, open the shared page in browser/gstack. It may render a playable video without requiring sign-in. Inspect the page for the actual media URL:

```js
Array.from(document.querySelectorAll('video')).map(v => ({
  src: v.currentSrc || v.src,
  poster: v.poster,
  duration: v.duration,
  w: v.videoWidth,
  h: v.videoHeight,
  paused: v.paused,
  currentTime: v.currentTime
}))
```

Then download the returned `https://flow-content.google/video/...` URL with `curl -LfsS` while the signed URL is still fresh.

3. Run the standard video-understanding pipeline:

```bash
ffprobe -v error -show_entries format=duration:stream=index,codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate -of json "$OUT/video.mp4" > "$OUT/ffprobe.json"
python3 ~/.hermes/skills/media/video-understanding/scripts/sample_video_frames.py "$OUT/video.mp4" "$OUT/frames" --count 8 --width 960 > "$OUT/sample_result.json"
python3 ~/.hermes/skills/media/video-understanding/scripts/make_video_contact_sheet.py "$OUT/frames" "$OUT/contact_sheet.jpg"
ffmpeg -hide_banner -i "$OUT/video.mp4" -af volumedetect -vn -sn -dn -f null /dev/null 2> "$OUT/audio-volume.txt" || true
```

4. Analyze the contact sheet with `vision_analyze`; if that returns empty, a transient provider error, or truncates, open the contact sheet as `file://...` in browser and use browser vision. For multiple Flow clips, browser-vision contact-sheet analysis may be more reliable than repeated `vision_analyze` calls.
5. Use the frame manifest for timestamps. For 8s Flow clips, 8 uniform samples usually means one frame per second at centers such as 0.5s, 1.5s, ...
6. Check audio stream presence separately. Flow/Veo videos may include audio even when the user's ask is visual; do not imply speech/audio content unless analyzed.

Observed caveat:

- Shared Flow/Veo outputs may include a small bottom-right `Veo` watermark even when the prompt text says “no logos/no watermarks.” Call that out explicitly when visible.
