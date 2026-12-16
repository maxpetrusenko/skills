# Weekly YouTube Cron State and Silent Reporting

Use this reference when the recurring YouTube-to-Medium job finds no new eligible source but still needs to preserve proof.

## Durable pattern

When the monitored playlist has only already-packaged videos:

1. Re-fetch the playlist live with `yt-dlp --flat-playlist --dump-json "https://www.youtube.com/playlist?list=PLOgmJw9hZGS8"`.
2. Compare each YouTube ID against existing `data/article-workspace/articles/*/workflow.json` packages.
3. Write a run-level blocked package under `data/article-workspace/articles/_blocked-weekly-youtube-medium-<date>-<time>z/` with:
   - `workflow.json` containing playlist items, skip reasons, liked-video fallback status, preview verification, Medium scheduling status, and notification decision.
   - `BLOCKER.md` as the short human-readable operator note.
4. Update `data/article-workspace/youtube-medium-playlist-state.json` so `lastCheckedAt`, `liveItemCount`, `latestKnownItems`, skipped IDs, and `lastRun.blockerFile` do not go stale.
5. If a previously review-ready package still has a public preview blocker, refresh that package's `workflow.json.publicPreview.latestExternalVerification` with a current external HTTP probe and append a current-run blocker.
6. Do not create a filler article. Do not mutate Medium. Do not send Matrix just to repeat a known no-new-source condition.

## Reporting rule

If there is genuinely no new actionable user-facing event, return exactly `[SILENT]` for cron delivery. The run should still leave filesystem proof in the blocked package and updated state files.

Report normally only when something changed that Max should act on, for example:

- a new review-ready article exists;
- a public preview that was previously blocked is now live;
- Medium draft/schedule state changed;
- a blocker changed in kind or requires a different action from Max.

## Medium-visible UI constraint reminder

For approved drafts, scheduling remains blocked unless the visible Medium editor/submission UI is reachable through the permitted visible GStack/Chrome path. Do not use browse CLI/CDP/DOM/API/cookie/AppleScript/accessibility/Playwright/direct HTTP fallback without same-turn approval.