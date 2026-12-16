# YouTube source capture: transcript + frames (worked 2026-08-16, tap-water/WcHWQnoE95w)

## Transcript fetch (yt-dlp, main Mac)

Command that worked:

```bash
/opt/homebrew/bin/yt-dlp --skip-download --write-auto-subs --sub-langs 'en' --sub-format vtt -o '/tmp/<slug>-%(id)s' 'https://www.youtube.com/watch?v=<id>'
```

- PITFALL: `--sub-langs 'en.*'` requests ~13 language variants in one shot → HTTP 429 Too Many Requests on the first download and the whole run errors out. Retry with just `'en'` (or `'en-orig'`) — succeeds immediately. 429 is transient; narrow the request, don't add sleep loops.
- Output: `<id>.en.vtt`, ~250KB for a 26-min video.

## VTT → clean transcript.md conversion

YouTube auto-sub VTT has three structural traps:

1. Each cue block repeats its text twice: once with inline `<00:00:01.600><c>word</c>` timing tags, once clean. Take the LAST non-empty line without `<` (the clean duplicate).
2. Sentences are fragmented across cue blocks — naive per-cue output reads as broken fragments.
3. HTML entities: `&gt;&gt;` for speaker-turn markers (`>>`); decode with `html.unescape`.

Conversion recipe (worked after two failed attempts):

- Parse cue blocks (blank-line separated). Extract timestamp + text; prefer the clean duplicate line; strip `<[^>]+>` if needed; `html.unescape`; collapse whitespace; drop exact-duplicate consecutive cues.
- Flowing merge: append each cue to a running string; hard paragraph break when the gap to the previous cue is > 4.0s; re-split any paragraph > ~45 words at sentence boundaries (`re.split(r'(?<=[.!?])\s+', p)`).
- Emit `[MM:SS] text` prefix per paragraph so the Claim-by-Claim verification map can grep timestamps.
- Result for a 26-min video: ~5,000 words / ~140 paragraphs.
- Also save a per-cue timestamped variant (`transcript-ts.md`) as the grep target.

Failed attempts (don't repeat):

- Attempt A: merged every cue until sentence-ending punctuation → collapsed the whole video into 87 giant run-on paragraphs.
- Attempt B: paragraph break whenever the previous cue ended with punctuation → 141 tiny one-line paragraphs.
- Working: gap-based hard breaks (>4s pause) + 45-word sentence-boundary re-split.

## Video frames for article assets (when no source frames exist)

- Download a low-res sample first: `yt-dlp -f 'best[height<=480]' -o '/tmp/vid.%(id)s.%(ext)s' '<url>'` (~93MB, ~20s at 480p).
- Extract frames at transcript scene timestamps: `ffmpeg -y -loglevel error -ss HH:MM:SS -i /tmp/vid.mp4 -frames:v 1 -q:v 3 frame-<ts>.jpg` in a loop.
- VERIFY frames are real content, not black: PIL grayscale average brightness (7 candidates came out 28-69; reject < ~15).
- Rename descriptively (`frame-01-bottles-table.jpg`) and reference in the article as `assets/<name>.jpg` — the export script renders `![alt](assets/...)` as `<figure><img>` automatically (line ~118 of export-medium-public-preview.mjs).
- When no vision tool is available to verify frame CONTENT, pick timestamps from the transcript's scene descriptions and verify only brightness.

## Legacy lint note

Older packages may contain craft-lint reports about sentence shape, punctuation,
quotes, or corrective phrasing. Those reports are historical diagnostics. Use the
shared V6 framework and its required semantic review for current article decisions;
do not force a fixed quote count, sentence metric, or rhetorical exception to make a
new article resemble an old gate run.

## Rolling LIVE captions (feature-length videos) — worked 2026-08-17, american-war-machine/T0oqR_IimvA (3h13m)

The tap-water recipe above (clean-duplicate line + gap-based merge) FAILS on a different caption format: rolling live captions. This is the format feature-length docs (3h+) get. Failure signature: output of ~63K words / 4.2K one-line paragraphs with heavy overlap for a video whose real speech is ~35K words.

Why the old recipe fails: each cue block alternates a TAGGED line holding the FULL sliding caption window (word-level `<c>` timestamps) and a CLEAN mirror line holding only the FIRST display line of that window. "Prefer the clean duplicate" therefore concatenates truncated windows — every paragraph repeats the tail of the previous one.

Working fix: `python3 scripts/vtt2md_live.py <vtt> transcript.md --title ... --url ... --id ...`
- Parse the TAGGED lines (strip `<[^>]+>`, html.unescape, join the window).
- Overlap-strip consecutive windows: longest suffix of the previous normalized text (regex-stripped to `[a-z0-9 ]`) that is a prefix of the current window; drop that prefix; threshold ≥ 8 normalized chars.
- Flush to the next paragraph when accumulated text > 45 words; paragraph timestamp = first window's start. No gap-based merging — rolling captions have no gaps.
- Linear dedupe: drop a sentence identical (whitespace/lowercased) to the previous sentence, which kills "put in. put in. put in." artifacts.
- Worked numbers: 9.7K cues → 35.7K words / 832 paragraphs. Sanity: words ≈ duration_sec × 3 (~180 wpm).

Pipeline implications of a 3h+ source:
- CHECK DURATION FIRST: `yt-dlp --skip-download --print "%(duration)s" <url>` — before trusting any word-count-based sanity check.
- Frame extraction MUST be transcript-timestamp-targeted (grep the [MM:SS] markers for section keywords); full-video scene detection on 3h yields thousands of frames.
- One subtitle track only (`en-<hash>`) is normal for these videos — there is no manual `en-en` to fall back to; the live converter is the path.
