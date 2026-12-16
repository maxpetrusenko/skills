# Weekly YouTube → Medium cron blockers

Use this reference for scheduled Hermes runs that combine source discovery, public preview proof, Matrix review notices, and post-approval Medium scheduling.

## No new eligible source

When the monitored playlist has no unprocessed YouTube IDs:

1. Record the playlist title/count, checked IDs, and package slug for each duplicate in a run-level blocker package under `data/article-workspace/articles/_blocked-weekly-youtube-medium-<timestamp>/workflow.json`.
2. Attempt liked-video fallback only if authenticated discovery is available. If YouTube says login/cookies are required, record `likedVideosFallback.status = blocked_auth_needed` and do **not** create an article from a guessed topic.
3. Mark package creation as skipped, not failed, when every playlist item already has a package.

## Approved draft scheduling blocker

If approved Medium drafts exist but the current cron cannot prove the visible Medium editor/submission UI:

1. Re-read the Medium visible UI gate and proof reviewer before any Medium mutation.
2. Probe only allowed visible surfaces. If `computer_use` cannot see `Google Chrome for Testing` or `GStack Browser`, record the visible-state failure exactly.
3. Verify existing public previews again with `npm run articles:verify-public-preview` and record HTTP 200, final title, and source marker proof in each approved package.
4. Update each approved package's `workflow.json` with `mediumDraft.latestScheduleBlocker`, `mediumDraft.proofReviewer`, and a phase entry for the current cron preflight.
5. Send a Matrix blocker notice. If `matrix:hermes` alias fails, list Matrix targets and send to the exact project operational target using Python/Node argv so literal `$THREAD_ID` is not shell-expanded.
6. Do not use hidden Medium mutation fallbacks unless Max explicitly approved that fallback in the same turn.

## Matrix proof to preserve

Record these fields in the run-level package and affected article packages:

- `matrixNotification.status`
- `sentAt`
- exact `target`
- `chatId`
- literal `threadId`
- `messageId`
- `messageFile`
- whether mirroring succeeded
- alias failure, if any
