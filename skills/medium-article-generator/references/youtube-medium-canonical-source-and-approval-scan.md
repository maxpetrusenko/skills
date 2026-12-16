# YouTube→Medium canonical source and approval scan

Use this when a cron run needs to decide whether to create the next package or advance an approved draft.

## Duplicate guard

Do not scan the entire `workflow.json` body for any 11-character YouTube-looking token and treat every hit as the package source. Many packages include historical `skippedCandidates`, approval-scan summaries, blocker logs, and runbook excerpts. Those can mention most of the playlist and cause false duplicate matches.

Preferred order:

1. Read package `workflow.json` and `version.json`.
2. Accept source IDs only from canonical fields:
   - `workflow.source.youtubeId`
   - `workflow.source.videoId`
   - `workflow.source.url` / `workflow.source.sourceUrl`
   - equivalent `version` source fields
   - normalized YouTube ID embedded in the article package slug, if the package is not `_blocked-*`
3. Use raw full-file regex matches only as investigative clues.
4. Before skipping a playlist item, name the source package that owns that exact canonical ID.

## Approval scan

For Medium update/schedule, accept only durable approval evidence:

- `approvedAt`
- `approval.status = approved`
- `approval.status = manually_approved_by_max_in_matrix_thread`
- `approved = true`
- an explicit package approval artifact such as `approval-and-medium-blocker.json`

Ignore plain strings like `APPROVE`, `approved`, or `Reply APPROVE...` inside old notification instructions, blocker files, or Matrix message text unless a proven watcher has already converted the decision into durable workflow metadata.

## Scheduling eligibility

A durable approval is not enough. Skip Medium mutation if the current Medium state is already one of:

- `scheduled_on_medium`
- `live_on_medium_verified`
- `already_live_on_medium_not_scheduled`

If no new playlist source and no newly approved unscheduled package exist, the correct cron result is usually silent or a blocker/status artifact, not a new review notification.