---
name: video-understanding
description: Use when the user gives a local video file or video URL and wants visual understanding, scene summary, UI/UX walkthrough, timestamped observations, or “what happens in this video” without analyzing every frame.
version: 1.1.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [video, vision, ffmpeg, summarization, media]
    related_skills: [youtube-content, ocr-and-documents]
---

# Video Understanding

## Hard limit: this setup rejects video input to the vision tool

`vision_analyze` / `video_analyze` returns `unknown variant 'video_url'` (or `source is not a
recognized image`) for BOTH a YouTube URL and a local `.mp4`. Reproduced on 2026-09-17 with a
freshly generated 2-second test clip. It is not a permissions problem and retrying does not help,
so never promise a motion-level read of a video.

Frame-level substitute that always works, no API keys, no installs (ffmpeg 7.1.1 + yt-dlp + the
existing vision tool on stills):

```bash
# metadata: title, date, views, duration
yt-dlp --dump-json URL | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['upload_date'],d['view_count'],d['duration'],d['title'])"
# cut points -> shot lengths
ffmpeg -i in.mp4 -filter:v "select='gt(scene,0.3)',showinfo" -f null - 2>&1 | grep -o 'pts_time:[0-9.]*'
# integrated loudness
ffmpeg -i in.mp4 -filter:a ebur128 -f null - 2>&1 | tail -20
# contact sheet every 5s, then read the tiles with the vision tool
ffmpeg -i in.mp4 -vf "fps=1/5,scale=640:-1,tile=4x4" -frames:v 1 sheet.jpg
```

State the limits in the writeup instead of papering over them: scene detect at 0.3 under-counts dark,
low-contrast and dissolve material, contact sheets only sample at the sheet interval so fine cuts come
from scene detect alone, and the LUFS figure is the delivered mix. Blink cadence, breathing and weight
shift cannot be observed this way - mark those inferred, never measured.

## Overview

Hermes does not need native video input to understand most videos. The reliable workflow is:

1. Probe the video with `ffprobe`.
2. Extract representative still frames with `ffmpeg`.
3. Build contact sheets or inspect selected frames with `vision_analyze`.
4. Optionally extract audio, detect whether it is silent/music/speech, and transcribe speech when it matters.
5. Fuse visual evidence, frame timestamps, audio cues, and transcript timestamps into one concise summary.

This gives good coverage without wasting time or tokens on every frame.

## When to Use

Use this skill when the user asks to:

- Understand, summarize, or review a video.
- Identify what is shown on screen over time.
- Analyze a screen recording, demo, UI walkthrough, game clip, camera clip, or generated video.
- Produce timestamped notes or bug reports from a video.
- Compare visual states in a video.
- Extract representative screenshots for further inspection.

Do not use this as the only method when the request depends on exact speech wording, legal evidence, medical/safety judgement, or frame-perfect timing. In those cases, combine this workflow with transcript/audio extraction and clearly state uncertainty.

## Research-First Preflight

Video tooling changes quickly. Before materially changing this skill or choosing a non-default workflow for an important user task:

1. Load `task-preflight-and-live-research` and run `~/.hermes/scripts/skill-preflight` for the exact video task.
2. Query GBrain first, e.g. `gbrain search "video understanding VLM frame sampling transcript ffmpeg"`.
3. Search current external sources. If `web_search` fails with Firecrawl quota/credit errors, rotate immediately to GitHub API, HN Algolia, Reddit public JSON, gstack browser, and X via headed gstack or `bird search`.
4. Use headed gstack browser for at least one high-signal source when current web context matters.
5. Update the LLM Wiki with durable findings before or alongside skill changes. Use a `sources/` page for manual/API/browser research and add a row to `reports/websearch-ledger.md`.
6. Only then patch this skill.

Recent research source: [[2026-04-30-manual-video-understanding-tools-for-hermes]] in the LLM Wiki.

## Primary Tools

Use these tools in this order:

1. `terminal`
   - Run `ffprobe` for duration, resolution, frame rate, codecs.
   - Run `ffmpeg` to extract frames and audio.
   - Run small Python scripts to build contact sheets or organize output.

2. `vision_analyze`
   - Analyze contact sheets for broad scene understanding.
   - Analyze individual frames for detailed OCR, UI state, objects, or visual questions.

3. `read_file` / `write_file` / `search_files`
   - Read generated manifests and transcript files.
   - Save timestamped observations or reports when useful.

4. `web_extract` / `browser` / `youtube-content` skill when the input is a web video
   - For YouTube, first try transcript extraction with the `youtube-content` skill.
   - If visual content matters, download or capture frames when allowed and technically possible.
   - Operational path: try `yt-dlp --skip-download --write-info-json --write-auto-subs --sub-lang en` for metadata/transcripts; if download is permitted, use `yt-dlp -o "$OUT/input.%(ext)s" URL`; if auth/cookies are required or download is disallowed, use browser screenshots or ask for a local file. Respect ToS/privacy; do not bypass access controls.
   - For Google Flow shared video pages, see `references/google-flow-shared-video.md`: try the direct `https://labs.google/fx/api/og-video/shared/<uuid>` MP4 endpoint first, then fall back to opening the page and inspecting `<video>` / `flow-content.google` signed URLs, then run the normal frame/contact-sheet pipeline.
   - For Instagram carousel posts, see `references/instagram-carousel-media-extraction.md`: combine browser caption/snapshot extraction with `yt-dlp` playlist download, per-item frame sampling, contact sheets, row/individual-frame fallbacks, and subagent synthesis. Treat viral social claims as unverified unless separately researched.

5. Optional transcription tools
   - Local: `faster-whisper`, `whisper`, or platform-provided STT if available.
   - If none are installed, still analyze visuals and say audio was not transcribed.

6. Optional current ecosystem tools discovered in 2026-04 research
   - `PySceneDetect` (`Breakthrough/PySceneDetect`) for better shot/scene boundaries than raw ffmpeg scene thresholds.
   - `SentrySearch` (`ssrajadh/sentrysearch`) for local semantic video search with Gemini Embedding or Qwen3-VL embeddings plus ChromaDB; useful for large archives or “find the moment where…” tasks.
   - Qwen/MLX local lane: check Qwen3-VL/Qwen2.5-VL support through `mlx-vlm`, GGUF, or ComfyUI-QwenVL when the user wants local/offline video analysis.
   - `StreamingVLM` (`mit-han-lab/streaming-vlm`) for long-running or effectively infinite streams; heavy runtime, not default.
   - NVIDIA `video-search-and-summarization` blueprint for production-scale video RAG/search, not quick one-off analysis.

## Quick Workflow

Given `VIDEO=/path/to/video.mp4`:

```bash
ffprobe -v error -show_entries format=duration:stream=index,codec_type,codec_name,width,height,r_frame_rate -of json "$VIDEO"
```

Create a working directory:

```bash
OUT="/tmp/video-understanding-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$OUT/frames"
```

Check prerequisites before doing work:

```bash
command -v ffprobe >/dev/null && command -v ffmpeg >/dev/null
python3 - <<'PY'
try:
    import PIL
    print('pillow ok')
except Exception:
    raise SystemExit('Pillow missing; install in a venv or use python3 -m pip install Pillow')
PY
```

Extract uniform representative frames across the full duration, not just the first segment. Prefer the bundled helper because it writes a timestamp manifest:

```bash
python3 ~/.hermes/skills/media/video-understanding/scripts/sample_video_frames.py \
  "$VIDEO" "$OUT/frames" --count 24 --width 960
```

Read `$OUT/frames/manifest.json` or `$OUT/frames/manifest.csv` before making timestamp claims.

If the helper is unavailable, use ffprobe duration and explicit `-ss` timestamps. Avoid naive `fps=1/5 -frames:v 24` for long videos: that only covers the first ~120 seconds.

For scene-change sampling as an additional pass:

```bash
ffmpeg -hide_banner -loglevel error -i "$VIDEO" \
  -vf "select='gt(scene,0.30)',scale=640:-1" \
  -vsync vfr -frames:v 30 \
  "$OUT/frames/scene_%04d.jpg"
```

Build a contact sheet with the helper script if available, or with Pillow:

```bash
python3 ~/.hermes/skills/media/video-understanding/scripts/make_video_contact_sheet.py "$OUT/frames" "$OUT/contact_sheet.jpg"
```

If you extracted more than ~30 frames or UI text is small, split into multiple contact sheets and inspect important frames individually at higher resolution. Contact sheets are for overview, not precise OCR.

Then call `vision_analyze` on the contact sheet:

Prompt pattern:

```
Analyze this contact sheet from a video. Describe what happens over time, note visible text/UI, identify scene changes, and call out uncertainty. Return timestamped-ish observations based on frame order.
```

If the contact sheet reveals important frames, inspect those individual frame files with `vision_analyze` for more detail.

## Sampling Strategy

Pick the sampling strategy based on the video type:

### Short clips under 60 seconds

- Extract 1 frame per second, capped around 30-60 frames.
- Use a contact sheet first.
- Inspect key frames individually if needed.

### 1-10 minute videos

- Start with 16-32 uniform samples.
- Add scene-change frames if there are cuts or slides.
- If it is a screen recording, use denser sampling around UI transitions.

### Long videos

- First use transcript/chapter metadata if available.
- Sample around chapter boundaries or every 30-60 seconds.
- Summarize in passes: overview first, then zoom into requested sections.

### UI/screen recordings

- Use higher resolution frames (`scale=1280:-1`) if OCR/UI text matters.
- Ask `vision_analyze` specifically for visible text, state changes, clicks, errors, buttons, and navigation.

### Security/camera footage

- Use broad sampling first, then denser windows around motion or events.
- Avoid overclaiming identities, intent, or exact causality from low-quality frames.

## Audio and Transcript

Use audio even when speech does not matter if the user asks “what do you see/hear”, “understand the video”, or “combine them”. First detect whether the audio track is meaningful:

```bash
ffmpeg -hide_banner -i "$VIDEO" -af volumedetect -vn -sn -dn -f null /dev/null 2>&1 | tee "$OUT/audio-volume.txt"
```

This does not classify music vs speech, but it catches silent/near-silent clips and gives a rough loudness signal.

If speech matters, extract audio:

```bash
ffmpeg -hide_banner -loglevel error -i "$VIDEO" -vn -ac 1 -ar 16000 "$OUT/audio.wav"
```

Try local transcription if installed. Prefer timestamped formats (`srt`, `vtt`, or `json`) when the user asks for a timeline:

```bash
if command -v whisper >/dev/null; then
  whisper "$OUT/audio.wav" --model base --output_dir "$OUT" --output_format srt
else
  python3 -m whisper "$OUT/audio.wav" --model base --output_dir "$OUT" --output_format srt
fi
```

or with faster-whisper if available via a local helper/script. Plain `.txt` is okay for rough content, but it loses timestamp evidence.

If no transcription tool is available, say that the visual summary excludes speech/audio. Do not invent dialogue.

### Fuse audio + visual evidence

When both frame samples and audio/transcript exist, align them by timestamps:

1. Read `$OUT/frames/manifest.csv` for sampled visual timestamps.
2. Read transcript timestamps (`.srt`, `.vtt`, or `.json`) if generated.
3. For each important visual moment, add matching audio/transcript context from the same time window.
4. Separate observations:
   - Visual: objects, UI, motion, composition.
   - Audio: music/silence/sound effects/speech tone.
   - Transcript: exact words only if transcribed.
5. State what was not analyzed, e.g. “audio was present but not transcribed” or “speech could not be separated from music”.

## Advanced Lanes

### Better scene boundaries with PySceneDetect

Use this when the video has real cuts, lectures, films, demos with transitions, or the user asks for chapter-like segmentation.

```bash
python3 -m pip install 'scenedetect[opencv]'
scenedetect -i "$VIDEO" detect-content list-scenes save-images -o "$OUT/scenes"
```

Prefer a venv/`uvx`/project environment over global installs when this is more than a one-off.

Still keep uniform sampling for UI/screen recordings because scene detection can miss slow state changes.

### “Find the moment where…” over a video archive

If the user has many videos or wants semantic search rather than one summary, evaluate SentrySearch before building custom indexing:

```bash
git clone https://github.com/ssrajadh/sentrysearch /tmp/sentrysearch
# Check README and install instructions before running.
```

The useful pattern is: chunk/index video, embed clips, query with text, then trim/extract the matching interval. Current research found Qwen3-VL embedding support for local mode and Gemini embedding support for cloud mode.

### Local/offline VLM analysis

When the user explicitly wants local/offline video understanding, first inspect current Qwen/MLX support rather than assuming old LLaVA tooling:

- `mlx-vlm` on Apple Silicon.
- Qwen3-VL / Qwen2.5-VL GGUF or ComfyUI-QwenVL wrappers.
- Model RAM/VRAM requirements before installing anything heavy.

### Long-running streams

For continuous streams or long videos where contact sheets are too lossy, research and consider `mit-han-lab/streaming-vlm`. Treat it as a heavy optional runtime. Do not make it a dependency for ordinary Hermes video summaries.

### Production-scale video RAG

For large live/archive corpora with summarization and Q&A, inspect NVIDIA's `video-search-and-summarization` blueprint. This is architecture guidance, not a quick CLI dependency.

## Output Format

Default output should be compact and useful:

```
Video understanding summary

Source: /path/to/video.mp4
Method: ffprobe + N sampled frames + contact-sheet vision analysis [+ audio loudness/speech transcript if used]

What happens:
- ...

Visible text / UI:
- ...

Timeline:
- Start: ...
- Middle: ...
- End: ...

Uncertainty:
- ...
```

For bug reports from screen recordings:

```
Observed behavior:
Expected behavior:
Steps inferred from video:
Evidence frames:
Likely issue:
Confidence:
```

## Common Pitfalls

1. Do not claim to have watched every frame unless you actually extracted/processed every frame.
2. Do not infer audio dialogue from visuals alone.
3. Contact sheets can hide small UI text. Inspect individual frames at higher resolution when text matters.
4. Scene-change detection misses slow UI transitions. Use uniform sampling for screen recordings.
5. Uniform sampling misses brief flashes/errors. If the user asks about a specific event, sample more densely around that timestamp.
6. Video URLs may require auth, cookies, or may prohibit download. Use browser screenshots or ask for a local file if necessary.
7. Always report the method and sample count so the user knows how much confidence to place in the result.
8. Do not install heavyweight VLM stacks just because they are interesting. Research current repos first, check hardware and user goal, then choose the smallest lane that satisfies the task.
9. If web_search fails, do not stop at the failed backend. Rotate to GitHub API, HN Algolia, Reddit JSON, gstack browser, X/bird, or official docs and capture that fallback in the wiki.
10. Generated-video prompts may say “no logos/no watermarks,” but outputs can still include provider marks such as a bottom-right `Veo` watermark. Report what is visible, not what the prompt requested.

## Verification Checklist

- [ ] `ffprobe` succeeded or the video metadata limitation is reported.
- [ ] For non-trivial/current-tooling decisions, preflight/live research ran or was explicitly skipped as unnecessary.
- [ ] GBrain and LLM Wiki were checked before creating/patching durable workflow knowledge.
- [ ] Frames were actually extracted and counted.
- [ ] A contact sheet or selected frames were analyzed with `vision_analyze`.
- [ ] If speech matters, transcript was attempted or the lack of transcript is stated.
- [ ] Final answer distinguishes observed evidence from inference.
- [ ] Timestamps are approximate unless generated from exact frame times.
