# Todo-count sweep (2026-08-20): the live playlist is the source of truth

Session: Max asked "how many articles are todo" for the Medium pipeline. The
queue JSON said 8 playlist items; the LIVE YouTube playlist had grown to 15.
The answer must be computed from live sources, never from generated snapshots.

## Why the generated files lie

- `youtube-medium-playlist-queue.json` (`generatedAt 2026-08-15`) reported
  `totalCurrentPlaylist: 8` and statuses "missing_article" for items that were
  actually published (Arthur Brooks / IY-UW2gmnVI) or had live packages
  (lorem-ipsum, sam-altman, think-clearly). Snapshot only.
- `kanban-state.json` (`updatedAt 2026-08-16`) is fine for the review board,
  useless for publish status.
- Main-Mac `medium-automation/articles/*/version.json` lags the mini: same slug
  can be v3 locally and v8 on the mini (body-thinks), or v8 local vs v3 mini
  (google-interface). The mini article-workspace is canonical for version/status.
- The mini workspace holds ~50 packages vs 15 playlist videos — it is a SUPERSET
  of the playlist, not a 1:1 mirror. Counting packages ≠ counting the backlog.

## The three live sources (in order)

1. LIVE playlist feed (authoritative enumeration):
   `curl -s "https://www.youtube.com/feeds/videos.xml?playlist_id=PLOgmJw9hZGS8"`
   parse `<yt:videoId>` + `<title>` per `<entry>`.
2. Medium RSS (authoritative published set):
   `curl -s "https://medium.com/feed/@max.petrusenko"` — parse `<item>` titles.
3. Mini package state — slugs in the workspace don't always match the queue's
   slug, so fuzzy-match by videoId. Sweep:
   `ssh mini 'for d in /Users/maxsmacmini/Desktop/Projects/social-poster/data/article-workspace/articles/*/; do python3 -c "...print(slug|version|consensusStatus|mediumDraft.published|mediumDraft.scheduled|mediumDraft.storyId|rating)"; done'`

## Scheduled-story detection

- Local record exists: `mediumDraft.storyId` set in version.json AND/OR
  workflow.json (sam-altman: storyId 2e12448a3322). Check BOTH files — they can
  disagree; the dig pattern `mediumDraft.<key>` on each of version.json /
  workflow.json / state.json in one ssh is the fast way.
- NO local record but scheduled: Max schedules manually on the stories page and
  local files keep `storyId: null` (seven-dimensions, Sep 15). Trust the last
  verified stories-page snapshot; flag the date as stories-page-only.
- `mediumDraft.scheduledAt` in version.json can be the ORIGINAL schedule date,
  not the current one (sam-altman file says 2026-08-18; stories page later
  showed Sep 22). Never report a date from the file alone.

## Classification recipe

todo = live-playlist items − RSS-published − locally/manually scheduled.
Buckets for the report:
- published (in RSS)
- scheduled (storyId present, or known manual schedule)
- ready-pending-approval (preview deployed 200 + gate passed; give Max the
  readable preview links, one per article)
- needs-work (needs_human_resolution, unrated/no preview)

Report the count per bucket first, then the links for the ready bucket.
