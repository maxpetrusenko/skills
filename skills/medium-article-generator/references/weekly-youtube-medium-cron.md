# Weekly YouTube → Medium cron operations

Use this reference for the Hermes-owned recurring factory that turns YouTube sources into reviewable Medium packages, then advances approved drafts only through the visible Medium UI gate.

## Queue discipline

- Primary source is the monitored playlist: `https://www.youtube.com/playlist?list=PLOgmJw9hZGS8`.
- Process at most one new video per run.
- Before drafting, collect every existing YouTube ID already represented under `data/article-workspace/articles/**/workflow.json` and skip duplicates.
- If every playlist item is already packaged, do not create a duplicate package. Record a no-new-source run package under `_blocked-weekly-youtube-medium-<timestamp>/workflow.json` or the current run’s equivalent state.
- If the workflow intentionally falls back to liked videos, record that the playlist was exhausted first and preserve the selected video’s source URL, title, channel, and discovery timestamp.

## Approved-draft lane

When there is no new source, still check approved Medium drafts that are waiting for update/schedule:

1. Verify each public preview externally with `npm run articles:verify-public-preview -- --package <pkg> --marker <unique marker>`.
2. Record the current proof under `workflow.publicPreview.latestExternalVerification`.
3. Before any Medium mutation, read the Medium visible UI gate and proof reviewer gate.
4. If the visible browser is not an already-open GStack/Chrome-for-Testing Medium editor/submission UI, stop before mutation.
5. Record the blocker in both the approved draft’s `mediumDraft.latestScheduleBlocker` and the current run package.
6. Send a Matrix blocker notice. If `matrix:hermes` fails alias resolution, run `hermes send --list matrix --json` and send to the exact Matrix target id with argv-safe quoting so literal `$THREAD_ID` is preserved.

## Visible Medium blocker wording

Use a concrete surface description, not a generic auth/tool failure. Example:

```text
A Google Chrome window is open on Medium Stats/Stories, but the required visible Medium surface is not available: no visible GStack/Chrome-for-Testing editor/submission UI, no Story preview, no Schedule for later picker, no Stories scheduled row. Stopped before mutation. Forbidden fallback paths were not used.
```

## What not to save as a permanent rule

Do not encode transient setup failures like a missing GStack source path, unavailable cua-driver session, missing env var, or a broken local browser daemon as durable facts. Record the current blocker in `workflow.json`; only preserve the recovery pattern if a stable fix is found.
