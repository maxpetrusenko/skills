# Source-frame screening and faithful captions

Use this recipe when a video article needs a source frame or when a candidate image
could identify a presenter. It is an asset-screening aid, not an article structure or
prose contract. The shared V6 framework controls attribution, captions, and the
decision to include a visual.

## Screen before selecting

1. Download only the source material needed for the candidate window. On the mini,
   check available disk space first and use the configured `yt-dlp`/`ffmpeg` paths.
2. Extract a candidate pool at a useful interval and run the configured face-screen
   workflow before choosing frames. Do not promise a face-free frame by looking at a
   thumbnail or a small sample.
3. If no suitable frame exists, record that result and choose a relevant licensed or
   generated visual when the article needs one. A generated concept image remains
   generated; never caption it as footage from the source.
4. Vision-check the chosen asset for subject relevance, faces or presenter windows,
   logos, baked-in text, crop, sharpness, and caption accuracy. Preserve the source
   file and record the selection reason.

Example screening commands:

```bash
yt-dlp --extractor-args "youtube:player_client=android" -f "18" --no-playlist -o /tmp/<id>.mp4 <url>
ffmpeg -v error -i /tmp/<id>.mp4 -vf "fps=1/15,scale=960:-1" -q:v 4 /tmp/pool/f_%04d.jpg -y
swiftc -O scripts/facecount.swift -o /tmp/facecount
/tmp/facecount /tmp/pool > faces.txt
```

## Attribution and revision safety

Credit distinctive ideas, disputed statements, and reported experiences where the
framework requires it. Remove redundant source recap only when the passage adds no
reader value; do not erase attribution to make borrowed reporting sound firsthand.
Write alt text and captions for the image actually selected, not for the topic the
worker hoped it represented.

After a revision, re-read the final Markdown and re-hash the package. Concurrent
workers can replace article files or assets between export and state updates. Never
export a file whose hash, selected assets, and review artifact disagree; restore the
review boundary and report the collision before continuing.
