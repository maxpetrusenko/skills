# Social Poster weekly YouTube to Medium cron

Use when the recurring Hermes job creates one Medium article package from YouTube and stops at review.

## Source-selection order

1. Read `docs/hermes/weekly-youtube-medium-article.md` in `social-poster` first.
2. Check monitored playlist before liked videos: `https://www.youtube.com/playlist?list=PLOgmJw9hZGS8`.
3. Process at most one new video per run.
4. Skip a video if its YouTube ID already has a real package under `data/article-workspace/articles/`.
5. Use liked videos only after the monitored playlist has no eligible item.

## Duplicate detection

Do not use broad grep over all article-package text. Prior `_blocked-*` packages and workflow logs can mention every playlist item, and generated packages can mention other playlist IDs in historical notes. That creates false positives.

Use structured source identity instead:

- `workflow.json`: `source.videoId`, `source.url`, or equivalent source fields.
- `version.json`: `sourceUrl` or matching source metadata.
- `overview.json`, if present: explicit source URL/ID fields.
- `sources/youtube/metadata.json` or `sources/youtube/info.json`: top-level `id`, `webpage_url`, or `original_url`.
- Package slug only as supporting evidence, not the sole proof.

Ignore `_blocked-*` packages when deciding whether a video is already article-packaged.

## If no eligible source exists

Write or update:

```text
data/article-workspace/articles/_blocked-weekly-youtube-medium-YYYY-MM-DD/
  BLOCKER.md
  workflow.json
```

Record:

- playlist URL and item count,
- each skipped video ID/title/channel and the exact package that already owns it,
- liked-video fallback attempts,
- missing auth/cookie dependencies,
- `articleGeneration.attempted=false`,
- `publicPreview.attempted=false`,
- Matrix notification status.

## Liked-video auth checks

Check for cron-readable cookies before claiming liked videos are empty:

- `YTDLP_COOKIES_FILE`,
- `YOUTUBE_COOKIES_FILE`,
- `~/.config/yt-dlp/cookies.txt`,
- `~/Library/Application Support/yt-dlp/cookies.txt`,
- `yt-dlp --cookies-from-browser chrome`,
- `yt-dlp --cookies-from-browser brave`,
- signed-in state in GStack browse if available.

If browser-cookie decryption fails, record the exact failure as an auth blocker. Do not hard-code the tool as broken.

## Matrix notification fallback

The runbook asks for `hermes send --to matrix:hermes`, but that alias may not resolve. If it fails:

1. Run `hermes send --list matrix --json`.
2. Choose the current `hermes / topic ...` Matrix target.
3. Send via the fully qualified target ID.
4. Store primary failure and fallback success in `workflow.json`.

## Stop state

If blocked at source selection, do not create a draft, public preview, or Medium draft. The deliverable is the blocker package plus notification.