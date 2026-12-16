# YouTube → Medium cron source selection and auth notes

Use this when the weekly Hermes cron is asked to create one Medium article package from the next eligible YouTube source.

## Durable workflow lesson

Before spending work on transcripts, frames, writing, or ratings, build a source-selection proof:

1. Read `docs/hermes/weekly-youtube-medium-article.md` first.
2. Query the monitored playlist before liked videos.
3. Enumerate existing package YouTube IDs from `data/article-workspace/articles/**/{overview.md,version.json,workflow.json,sources/youtube/transcript.md}`.
4. Skip playlist items whose YouTube ID already appears in an article package.
5. Only fall back to liked videos if there is a cron-readable auth path.
6. If no eligible source remains, write a blocker package/update with exact selection evidence instead of regenerating a duplicate article.

## Liked-video fallback preflight

Liked videos are private. Treat auth as a hard preflight, not a late explanation.

Acceptable auth proofs:

- `YTDLP_COOKIES_FILE` or `YOUTUBE_COOKIES_FILE` points to a readable cookies file usable by `yt-dlp --cookies`.
- `yt-dlp --cookies-from-browser <browser>` returns liked-video entries, not just a generic YouTube shell.
- GStack/browser session visibly shows an authenticated YouTube account and the liked playlist entries.
- YouTube Data API credentials are present and can list liked/playlist items without printing secret values.

Non-proofs:

- `playlist?list=LL` returning a 200 page with only YouTube shell/navigation.
- Browser opened to YouTube but showing `Sign in`.
- Cookie import command ran but imported zero/unusable cookies.
- Secret names exist in docs but are missing from the cron environment.

## Blocker artifact shape

When source selection blocks the run, persist the blocker under the article workspace, for example:

```text
data/article-workspace/articles/_blocked-weekly-youtube-medium-YYYY-MM-DD/
  BLOCKER.md
  workflow.json
```

Include:

- playlist URL, item count, and returned IDs/titles/channels
- already-packaged IDs and their package paths
- liked-video fallback attempts and exact auth blocker
- required fix: add a new playlist item or provide cron-readable YouTube auth
- note whether Matrix/Hermes notification was attempted or intentionally skipped by the current delivery contract

This blocker is better than creating a duplicate article from an already-processed video.