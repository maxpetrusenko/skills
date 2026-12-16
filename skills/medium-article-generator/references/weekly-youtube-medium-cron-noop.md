# Weekly YouTube → Medium cron no-op pattern

Use this reference when a scheduled Hermes cron run finds no new eligible YouTube source but still needs to prove the factory is healthy.

## Trigger

- Job is the Hermes-owned YouTube → Medium article factory.
- Primary playlist is checked first.
- Every playlist video already has an article package under `data/article-workspace/articles/`.
- No manual source override is present.

## Correct behavior

1. Snapshot the playlist with video ID, title, channel, URL, package slug, and `skipped_existing_package` status.
2. Do not create a new article package from liked videos unless authenticated liked-video access is actually available.
3. Verify all current review/approved public previews externally:
   - clean URL returns HTTP 200
   - page contains `noindex`
   - page contains the final title
   - page contains one unique source/research marker
4. If an approved Medium draft is waiting to be scheduled, re-check the Medium visible UI rules before any mutation. In a cron context with no permitted visible-control channel, record `schedule_blocked_visible_ui_control_missing` and do not use browse CLI, CDP, DOM/API, cookie inspection/import, AppleScript, accessibility dumps, Playwright/Puppeteer, direct HTTP mutation, or extra Medium windows/tabs without same-turn Max approval.
5. Write a timestamped blocker package, for example `_blocked-weekly-youtube-medium-YYYY-MM-DD-HHMMz/`, with `workflow.json` and `BLOCKER.md`.
6. Notify Matrix only if something changed: new package, changed blocker, failed preview, repaired preview, or new review request. If nothing changed and all proofs pass, return exactly `[SILENT]` so cron does not spam Max.

## Proof shape for `workflow.json`

```json
{
  "status": "no_new_eligible_source_all_public_previews_verified_medium_schedule_visible_ui_blocked",
  "sourceSelection": {
    "playlistItems": [
      {
        "id": "VIDEO_ID",
        "title": "Video title",
        "channel": "Channel",
        "url": "https://www.youtube.com/watch?v=VIDEO_ID",
        "package": "existing-package-slug",
        "status": "skipped_existing_package"
      }
    ],
    "newArticlePackage": {
      "created": false,
      "reason": "All monitored playlist items already have article packages."
    }
  },
  "publicPreviewVerification": {
    "status": "all_current_review_previews_verified",
    "packages": [
      {
        "package": "slug",
        "url": "https://www.maxpetrusenko.com/medium/slug/",
        "title": "Final title",
        "marker": "Unique source marker",
        "status": "verified_http_200_noindex_title_marker"
      }
    ]
  },
  "forbiddenMediumPathsUsed": false
}
```

## Do not capture as durable blockers

Missing local repos, absent YouTube auth env, or unavailable liked-video access are setup state, not permanent workflow facts. Record them in the run package only when they affect that run.
