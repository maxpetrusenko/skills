# YouTube Medium cron: no-new-source quiet path

Use this when the scheduled YouTube-to-Medium run has no new source to process.

## Required proof before returning `[SILENT]`

1. Read `docs/hermes/weekly-youtube-medium-article.md` first.
2. Check the monitored playlist before liked videos:
   - `yt-dlp --flat-playlist --dump-json 'https://www.youtube.com/playlist?list=PLOgmJw9hZGS8'`
3. Compare each playlist video ID against existing article packages under `data/article-workspace/articles/`.
   - Use package metadata/workflow/source files when present.
   - Count real article packages, not `_blocked-*` packages, as duplicate proof. Blocker packages are useful history, but they are not finished article packages.
   - If the ID is already represented by a real article package, skip it.
4. If every playlist item is already packaged, probe liked-video fallback auth rather than assuming it works:
   - Check whether `YTDLP_COOKIES_FILE` or `YOUTUBE_COOKIES_FILE` is set.
   - Check the standard local cookie paths.
   - Try the authenticated mechanism available in this runtime, but do not print secret values.
   - If browser-based auth probing is unavailable because the browser tool needs setup or disk/cache repair, do not turn that into a new article blocker by itself. Use the deterministic cookie/env/`yt-dlp` probes as the auth proof, and record the browser-tool setup issue only if it changes the source-selection outcome.
5. If liked videos are blocked and a current blocker package already records the same condition, the cron delivery can be exactly:
   - `[SILENT]`

## When to notify instead of silence

Notify/report normally when any of these change:

- A new playlist video appears.
- Liked-video auth starts working and yields a new eligible video.
- The blocker changed materially, for example a different auth failure, a tool output that points to a new fix, or the monitored playlist becomes unreadable.
- An article package, public preview, or Medium draft was created or modified.

## Pitfall

Do not create another package from a playlist video whose YouTube ID is already present. The duplicate guard beats the desire to produce work. A quiet verified no-op is better than polluting the article workspace.