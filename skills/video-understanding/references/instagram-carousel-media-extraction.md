# Instagram carousel media extraction notes

Use when a user gives an Instagram carousel/Reel post and asks to learn, summarize, or extract visible media/text.

## Field-tested lane

1. Open the post in the browser first. Browser snapshot often exposes caption text, carousel next/back buttons, visible images, and comments even when media URLs are opaque.
2. Use `yt-dlp` for metadata and carousel items:
   ```bash
   OUT=/tmp/ig-$(date +%Y%m%d-%H%M%S)
   mkdir -p "$OUT" && cd "$OUT"
   yt-dlp --ignore-errors --write-info-json --skip-download '<instagram-url>' | tee ytdlp-info.log
   yt-dlp --ignore-errors -o '%(playlist_index)02d-%(id)s.%(ext)s' '<instagram-url>' | tee ytdlp-download.log
   ```
3. Inspect the playlist `.info.json` for caption/description. Inspect per-item `.info.json` for ids/thumbnails. Instagram carousels may download as a numbered playlist; images may show as thumbnails and video items as mp4s.
4. Probe/downloaded videos with `ffprobe`, then sample each carousel item at multiple proportional timestamps (for short AI-news carousel clips, 4 frames per item worked well: 12%, 38%, 64%, 88%). Write a manifest mapping `slide`, `timestamp`, `source video`, and `frame path`.
5. Build a contact sheet for overview, but if vision on the full sheet fails or small text is unreadable, crop/split by slide row and analyze individual frames. Do not rely on OCR alone; small social-video text often OCRs poorly.
6. Use subagents for non-trivial analysis: one visual extractor, one synthesis/operator-takeaways agent, one artifact-designer agent. Pass caption text, contact sheet path, manifest path, and a warning that social-media claims are unverified.

## Pitfalls

- Treat Instagram captions and slide claims as unverified social-media claims unless separately researched.
- Browser `img` collection may include profile/comment images and unrelated recommendations; distinguish carousel media from page chrome.
- `vision_analyze` can fail or truncate on large contact sheets. Split into row crops or individual frames before giving up.
- If Python Pillow is missing, use ffmpeg/ImageMagick/Chrome screenshot paths instead of stopping.
- Report extraction evidence: number of downloaded carousel items, sampled frames, contact sheet path, and analysis method.
