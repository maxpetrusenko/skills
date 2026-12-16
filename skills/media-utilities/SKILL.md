---
name: media-utilities
description: "Use when working with small media utility workflows: GIF search/download, YouTube transcript extraction and transcript-to-content transforms, or audio spectrogram/feature visualization."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [media, gifs, youtube, transcripts, audio, spectrograms]
    related_skills: [video-understanding, songwriting-and-ai-music]
---

# Media Utilities

## Overview

This umbrella consolidates small media tool workflows that are useful but too narrow as separate top-level skills: Tenor GIF search, YouTube transcript/content extraction, and audio visualization with songsee.

Use specialist media skills when the task is clearly broader: `video-understanding` for visual analysis of videos, `songwriting-and-ai-music` for writing/generating music, and `spotify` for playback/library control.

## When to Use

- User wants a reaction GIF or asks to search/download a GIF.
- User shares a YouTube URL and wants a transcript, summary, chapters, quotes, thread, or blog post derived from transcript text.
- User wants a spectrogram, mel/chroma/MFCC/loudness/tempogram visualization, or audio feature image from an audio file.

## GIF Search Lane

Requires `TENOR_API_KEY`, `curl`, and `jq`. Prefer small preview formats for chat delivery.

```bash
curl -s "https://tenor.googleapis.com/v2/search?q=thumbs+up&limit=5&key=${TENOR_API_KEY}" \
  | jq -r '.results[].media_formats.gif.url'

URL=$(curl -s "https://tenor.googleapis.com/v2/search?q=celebration&limit=1&key=${TENOR_API_KEY}" \
  | jq -r '.results[0].media_formats.gif.url')
curl -sL "$URL" -o celebration.gif
```

Useful formats: `gif`, `tinygif`, `mp4`, `tinymp4`, `webm`, `nanogif`. Use `contentfilter=medium` or `high` when the GIF will be sent to a mixed audience.

See `references/gif-search--absorbed-skill.md`.

## YouTube Transcript Lane

Use when transcript text is enough or when a visual video analysis is not needed. For visual content, pair with `video-understanding`.

```bash
python3 scripts/youtube-content--fetch_transcript.py "https://youtube.com/watch?v=VIDEO_ID"
python3 scripts/youtube-content--fetch_transcript.py "URL" --text-only
python3 scripts/youtube-content--fetch_transcript.py "URL" --timestamps
python3 scripts/youtube-content--fetch_transcript.py "URL" --language tr,en
```

If Python packaging is blocked by PEP 668 or the active venv lacks pip, use uv:

```bash
uv run --with youtube-transcript-api python ~/.hermes/skills/media/media-utilities/scripts/youtube-content--fetch_transcript.py "URL" --timestamps
```

Workflow: fetch transcript, validate it is non-empty and expected language, retry without `--language` if needed, chunk long transcripts, then transform into requested format.

See `references/youtube-content--absorbed-skill.md` and `references/youtube-content--output-formats.md`.

## Audio Visualization Lane

Install songsee with Go:

```bash
go install github.com/steipete/songsee/cmd/songsee@latest
```

Examples:

```bash
songsee track.mp3
songsee track.mp3 -o spectrogram.png
songsee track.mp3 --viz spectrogram,mel,chroma,hpss,selfsim,loudness,tempogram,mfcc,flux
songsee track.mp3 --start 12.5 --duration 8 -o slice.jpg
cat track.mp3 | songsee - --format png -o out.png
```

Output images can be inspected with `vision_analyze` for automated audio report generation.

See `references/songsee--absorbed-skill.md`.

## YouTube Frame Harvesting Lane (card / course art)

Use when a page needs stills and there is no poster set: turn a reference video into
16:9 art at two sizes (hero 1600x900, card 640x360).

```bash
# 1. what the video is, even when the video itself is gated
yt-dlp --skip-download --print '%(title)s|%(duration)s|%(channel)s' "https://www.youtube.com/watch?v=ID"
curl -s "https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=ID&format=json"   # title + author without cookies
# 2. download small, only what you need
yt-dlp -f 'bv*[height<=720]+ba/b[height<=720]/b' --merge-output-format mp4 -o src.mp4 "URL"
# 3. frames: ONE FILE PER FRAME, or ffmpeg picks the ANIMATED webp encoder and dies
ffmpeg -y -i src.mp4 -vf "fps=1/$((dur/12)),scale=1280:-2" -f image2 -c:v libwebp -q:v 84 -frames:v 12 frames/hero-%02d.webp
# 4. triage them all in ONE look: contact sheet + vision_analyze
ffmpeg -y -i src.mp4 -vf "fps=1/$((dur/12)),scale=320:-2,tile=4x3:padding=4:color=0x111110" -f image2 -c:v libwebp -frames:v 1 contact-sheet.webp
# 5. cut a corner watermark/overlay over it
ffmpeg -y -i frames/hero-04.webp -vf "crop=iw*0.74:ih*0.76:x=0:y=ih*0.14,scale=1600:900:force_original_aspect_ratio=increase,crop=1600:900" -f image2 -c:v libwebp out.webp
```

Pitfalls that cost time:

- **Multi-frame `%02d.webp` output fails with `WebPAnimEncoderAssemble() failed ... Cannot allocate memory`.** ffmpeg defaults to `libwebp_anim` (one animated file) unless you force the still muxer: `-f image2 -c:v libwebp`. Symptom to recognise: the frames dir holds 2-3 files for a clip that should yield 12.
- **Scene-change frames are mostly intro/talking-head/branding.** `select='gt(scene,0.35)'` surfaced the presenter on a phone and a "5-Day Accelerator / FREE COURSE" promo slide. An even `fps=1/N` grid gives usable teaching stills; scene detection is a bonus pass, never the only one.
- **Triage with a contact sheet, not one vision call per frame.** `tile=4x3` renders 12 frames in one image; ask the model for per-cell content (rope/subject visible, text overlay, face, explicit) and it returns the cell numbers worth keeping. Cell order is left-to-right, top-to-bottom, so cell k maps to frame k.
- **Age-gated videos still give art.** `yt-dlp` answers `Sign in to confirm your age` and alternate `--extractor-args youtube:player_client=tv|web_safari|ios` may not help, but `i.ytimg.com/vi/<id>/maxresdefault.jpg` (fallback `sddefault`/`hqdefault`; check the HTTP code AND a >5 KB size, YouTube serves a 120-byte placeholder for missing sizes) needs no cookies, and oEmbed still returns the title and channel.
- **YouTube thumbnails are often not course art.** They carry the creator's own big typography, so use them for the module tile they name, never as a page hero, and keep them out of a paid surface where a competitor's branding would read as ours. Record source video, channel, timestamp and a rights note per still.

See `references/youtube-content--absorbed-skill.md` for transcript-side work.

## Verification Checklist

- [ ] Required API key/tool/dependency checked before use.
- [ ] Downloaded media/transcript/audio visualization file exists and is non-empty.
- [ ] YouTube transcript language/timestamps are stated when relevant.
- [ ] For generated images/GIFs, final response includes a usable URL/path or MEDIA attachment.
