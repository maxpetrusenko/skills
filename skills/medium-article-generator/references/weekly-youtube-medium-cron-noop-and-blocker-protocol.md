# Weekly YouTube → Medium cron no-op / blocker protocol

Use when the scheduled Hermes-owned YouTube-to-Medium factory runs but the monitored playlist has no new eligible videos, or an approved Medium draft cannot be scheduled because the visible Medium UI gate is not satisfied.

## Durable pattern

1. Read the weekly runbook and Medium visible UI mutation/reviewer gates first.
2. Query the monitored playlist before liked videos.
3. Skip any YouTube ID that already has an article package under `data/article-workspace/articles/`.
4. If every monitored playlist item already has a package, do **not** create a duplicate package or generic article.
5. Still verify retained public previews for every pending/review/approved package that is expected to remain phone-visible.
   - Use the package-aware preview verifier.
   - Require HTTP 200, `noindex`, exact title, and one unique source/research marker.
6. If liked-video fallback is unavailable without auth, record that as a fallback blocker. Do not infer a new source.
7. For approved Medium drafts, do not inspect or mutate Medium through forbidden hidden paths. If the cron context lacks a permitted visible click/type/paste channel, record `medium_visible_ui_control_missing` before mutation.
8. Write a timestamped `_blocked-weekly-youtube-medium-<timestamp>z/` package with:
   - `workflow.json`: source-selection result, preview-verification proof, approved-draft blocker, Matrix notification decision.
   - `BLOCKER.md`: concise human-readable blocker with the visible UI gate wording.
9. Update the affected approved article package `workflow.json` with the latest blocker attempt so the next run has current state.
10. Stay silent only when there is truly nothing new to report and the configured cron final response suppresses delivery. If a new blocker package or changed proof matters to Max, report it.

## Medium blocker wording

Use this shape when the schedule phase is blocked before mutation:

```text
Surface: visible GStack Medium
Visible state: not inspected in this cron run because Medium visible-ui rules forbid hidden browser/DOM/API/cookie/AppleScript/accessibility inspection and no permitted visible click/type/paste control channel is available to cron.
Blocked before mutation: yes
Needed from Max: Open/log into the Medium draft/submission UI in the visible GStack/Chrome-for-Testing session and provide a permitted visible-browser control path, or explicitly approve fallback automation in a future run.
Forbidden paths not used: yes
```

## Proof commands seen in the working flow

```bash
yt-dlp --flat-playlist --dump-json 'https://www.youtube.com/playlist?list=PLOgmJw9hZGS8'
npm run articles:verify-public-preview -- --package data/article-workspace/articles/<slug> --marker '<unique source marker>'
python3 -m json.tool data/article-workspace/articles/_blocked-weekly-youtube-medium-<timestamp>z/workflow.json >/dev/null
python3 -m json.tool data/article-workspace/articles/<approved-slug>/workflow.json >/dev/null
```

## Pitfall

Do not treat “no new playlist item” as no work if existing review previews can go stale. Preview retention is part of the external proof surface for this factory.