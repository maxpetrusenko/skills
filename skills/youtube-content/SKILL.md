---
name: youtube-content
description: "YouTube transcripts to summaries, threads, blogs."
---

# YouTube Content Tool

## When to use

Use when the user shares a YouTube URL or video link, asks to summarize a video, requests a transcript, or wants to extract and reformat content from any YouTube video. Transforms transcripts into structured content (chapters, summaries, threads, blog posts).

Extract transcripts from YouTube videos and convert them into useful formats.

## Setup

```bash
pip install youtube-transcript-api
```

If the active `python3` is a venv without pip or Homebrew Python refuses installs with PEP 668, do not fight the interpreter. Use uv's ephemeral dependency runner:

```bash
uv run --with youtube-transcript-api python SKILL_DIR/scripts/fetch_transcript.py "URL" --timestamps
```

This worked on Max's machine when `/Users/maxpetrusenko/.browser-use-env/bin/python3` had no pip and `/opt/homebrew/bin/python3 -m pip install --user` was blocked as externally managed.

## Helper Script

`SKILL_DIR` is the directory containing this SKILL.md file. The script accepts any standard YouTube URL format, short links (youtu.be), shorts, embeds, live links, or a raw 11-character video ID.

```bash
# JSON output with metadata
python3 SKILL_DIR/scripts/fetch_transcript.py "https://youtube.com/watch?v=VIDEO_ID"

# Plain text (good for piping into further processing)
python3 SKILL_DIR/scripts/fetch_transcript.py "URL" --text-only

# With timestamps
python3 SKILL_DIR/scripts/fetch_transcript.py "URL" --timestamps

# Specific language with fallback chain
python3 SKILL_DIR/scripts/fetch_transcript.py "URL" --language tr,en
```

## Output Formats

After fetching the transcript, format it based on what the user asks for:

- **Chapters**: Group by topic shifts, output timestamped chapter list
- **Summary**: Concise 5-10 sentence overview of the entire video
- **Chapter summaries**: Chapters with a short paragraph summary for each
- **Thread**: Twitter/X thread format — numbered posts, each under 280 chars
- **Blog post**: Full article with title, sections, and key takeaways
- **Quotes**: Notable quotes with timestamps

### Example — Chapters Output

```
00:00 Introduction — host opens with the problem statement
03:45 Background — prior work and why existing solutions fall short
12:20 Core method — walkthrough of the proposed approach
24:10 Results — benchmark comparisons and key takeaways
31:55 Q&A — audience questions on scalability and next steps
```

## Workflow

1. **Fetch** the transcript using the helper script with `--text-only --timestamps`.
2. **Validate**: confirm the output is non-empty and in the expected language. If empty, retry without `--language` to get any available transcript. If still empty, tell the user the video likely has transcripts disabled.
3. **Chunk if needed**: if the transcript exceeds ~50K characters, split into overlapping chunks (~40K with 2K overlap) and summarize each chunk before merging.
4. **Transform** into the requested output format. If the user did not specify a format, default to a summary.
5. **Verify**: re-read the transformed output to check for coherence, correct timestamps, and completeness before presenting.

## Tutorials: read the frames, not just the audio

A transcript alone loses the most valuable part of a tutorial: whatever the presenter put on screen.
Prompt text, model names, settings panels and reference sheets appear as visuals while the narration
just says "and then I paste the prompt in here". Sample the video and OCR the frames before writing
anything up, or the write-up will be fluent and empty.

```sh
yt-dlp --no-warnings -f "bv*[height<=480]+ba/b[height<=480]" -o "<dir>/%(id)s.%(ext)s" \
  --write-auto-subs --sub-langs "en.*" --sub-format vtt --write-info-json "<URL>"
python3 scripts/yt_frames_ocr.py "<dir>/<id>.webm" "<dir>" --every 10 --min-conf 62
```

(`scripts/yt_frames_ocr.py` lives in the youtube-video-pipeline project; it samples a frame every N
seconds, OCRs each with Tesseract and writes `frames_text.json` sorted by how much text a frame
carries, which is the fastest way to find the frames that matter.)

Rules that make this pay off:

- Frame index divided by the sampling interval is the timestamp, so a frame file name locates the
  moment in the transcript (`f_0109.png` at `--every 10` is 18:10). Cross-read the two.
- Read the top ~20 rows of `frames_text.json` first, then open the 5 to 8 richest frames with vision
  and ask for the text VERBATIM, in order, plus the labels of any UI controls. Ask for transcription,
  not summary; a summarised prompt block is worthless for reuse.
- Say in the write-up which lines came from a frame read rather than from speech. A frame read is
  evidence, but it is not the author's words.
- Tesseract on macOS: run it with the working directory set to the frame's folder and pass the bare
  filename; absolute paths fail on this machine.

## Before you summarize: read the description and the metadata

The first paragraph of the answer decides whether the rest is worth reading. Get its material from
`--write-info-json`, not from the transcript alone:

```sh
env HTTPS_PROXY= HTTP_PROXY= ALL_PROXY= \
  REQUESTS_CA_BUNDLE="$HOME/.agent-vault/mitm-ca.pem" \
  SSL_CERT_FILE="$HOME/.agent-vault/mitm-ca.pem" \
  yt-dlp --no-warnings --write-info-json --skip-download "<URL>"
```

- **Clear the proxy variables and point both CA variables at the vault CA.** With the agent-vault
  proxy env still set, yt-dlp dies on `CERTIFICATE_VERIFY_FAILED`; the empty-string assignments are
  what actually disable the proxy (a plain `export` of a CA path alone does not).
- **The description is evidence.** It names the intended audience, the date, the chapter markers
  and every link the presenter pushed (spreadsheet, course, socials). A video whose description
  says "this is about the **Bachelors** degree" cannot be answered as advice for a master's
  student — say that in the first line instead of summarizing a playbook that does not apply.
- **Pull the linked artifact and check it against the user's real situation.** For a Google Sheet,
  `curl -L "https://docs.google.com/spreadsheets/d/<id>/export?format=csv&gid=<gid>"`; then compare
  its keys against the user's actual list with a script, not by eye. "Zero of these keys appear in
  your program" is the most valuable sentence in the write-up, and only a diff can produce it.
- **Influence-content caveat.** Tutorials and "how to X in N months" videos are one person's
  experience, often years stale. Report the claims as claims, verify the numbers that matter, and
  never present the video's timeline as an achievable plan for the user.

## Error Handling

- **Transcript disabled**: tell the user; suggest they check if subtitles are available on the video page.
- **Private/unavailable video**: relay the error and ask the user to verify the URL.
- **No matching language**: retry without `--language` to fetch any available transcript, then note the actual language to the user.
- **Dependency missing**: run `pip install youtube-transcript-api` and retry.
