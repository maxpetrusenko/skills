# Absorbed skill: youtube-content

Use when the user shares a YouTube URL or video link, asks to summarize a video, requests a transcript, or wants structured content from transcript text.

## Setup

```bash
pip install youtube-transcript-api
```

If pip is unavailable or Homebrew Python blocks global installs with PEP 668, use uv:

```bash
uv run --with youtube-transcript-api python ~/.hermes/skills/media/media-utilities/scripts/youtube-content--fetch_transcript.py "URL" --timestamps
```

## Helper script

```bash
python3 ~/.hermes/skills/media/media-utilities/scripts/youtube-content--fetch_transcript.py "https://youtube.com/watch?v=VIDEO_ID"
python3 ~/.hermes/skills/media/media-utilities/scripts/youtube-content--fetch_transcript.py "URL" --text-only
python3 ~/.hermes/skills/media/media-utilities/scripts/youtube-content--fetch_transcript.py "URL" --timestamps
python3 ~/.hermes/skills/media/media-utilities/scripts/youtube-content--fetch_transcript.py "URL" --language tr,en
```

## Workflow

1. Fetch transcript with timestamps when timestamps matter.
2. Validate non-empty output and language.
3. Retry without `--language` if no matching transcript.
4. Chunk transcripts over ~50K chars before summarizing.
5. Transform into chapters, summary, thread, blog post, or quotes.
6. Verify coherence and timestamp accuracy before presenting.
