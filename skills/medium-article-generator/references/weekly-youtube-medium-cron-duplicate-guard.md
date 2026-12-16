# Weekly YouTube → Medium cron duplicate guard

Use this when the cron has to decide whether a playlist video already has an article package.

## Correct duplicate proof

A YouTube video is already packaged only when one of these matches the candidate video ID after normalizing to lowercase alphanumerics:

1. Explicit source metadata fields in the package, for example `source.youtubeId`, `source.videoId`, `youtubeId`, or a YouTube URL `v=` / `youtu.be/` / `/embed/` ID.
2. The normalized candidate ID appears in the package slug as the actual YouTube-ID suffix, usually `youtube-...-<normalized-id>`.

## Do not do this

Do not scan the entire `workflow.json` / `version.json` text blob for the normalized video ID. Matrix event IDs, thread IDs, hashes, old review messages, and unrelated audit metadata can contain accidental 8-11 character substrings that look like YouTube IDs. That creates false duplicate matches and can hide a genuinely new playlist item.

## Safe audit shape

When writing a no-op audit package, record:

- playlist URL and fetched item count
- every playlist item with `id`, `title`, `channel`
- for each skipped item, the exact matching package and proof type, not a long fuzzy match list
- `eligibleUnpackagedCount`
- liked-video fallback status, if attempted
- latest preview reverify result, if no new package was created
- approval scan result based only on durable approval fields, not raw prompt text

If no new source exists and no durable approval exists, use `[SILENT]` for the cron delivery after writing the audit JSON.