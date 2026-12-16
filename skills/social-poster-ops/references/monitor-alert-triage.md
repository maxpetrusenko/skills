# Social-poster monitor alert triage

## Wrapper wake events vs real app faults

- `queue_total_count` is a lifetime `count(*)` over `posts.dedup_key like 'x-like:%'` (confirmed in `src/app/api/health/route.ts`). Because `~/.hermes/scripts/social-poster-monitor.sh:84-95` prints it even on `status: ok` and `cron/monitor.py` hashes exact output bytes, any +1/+2 queue insertion wakes the agent as a change event, not an app outage.
- `post_detail: skipped, monitor cannot reach DB` is a hardcoded stub in `social-poster-monitor.sh:86`, not evidence of a DB connection failure. Check `database.integrity` in `/api/health`.
- Before dismissing a count alert, take a read-only snapshot and verify `/api/health` (`status: ok`, `database.integrity: ok`, `schedules.drift: 0`, `tokenRefresh.failed: 0`), `post_targets` (`status not in ('published','pending')` in the last 24h), and newly queued rows' content + `scheduled_at`.

## Duplicate scheduler workers & slot collisions

- `src/lib/scheduler.ts:54-55` keeps interval/timer handles module-scoped (unlike `RECOVERED_FLAG` on `globalThis` at lines `43-44`). Across Next.js module reloads, two `x-like` workers fire ~4-5s apart (`paired token refresh sweep` / `X liked autopost`), each capable of importing a candidate (`limit` is per sweep) and hitting `findNextXLikedAutopostSlot` slot TOCTOU when `existingSlots` is snapshotted before insert.
- Duplicate `[scheduler] duplicate cron suppressed` lines confirm multiple init chains; that cron guard does not deduplicate interval workers.
- Without a `scheduledCount` cap, duplicate ticks build multi-day queues toward `X_LIKED_AUTOPUBLISH_MAX_SLOT_DAYS_AHEAD = 30` (`src/lib/x-liked-autopost-queue.ts:12`), causing time-sensitive drafts to publish days late.

## Gate, content, and publish-proof checks

- At deployed `sha-dd73005a` / `sha-f030a0a8`, the old deterministic verbatim/first-person regex checks were removed (`x-liked-autopost-writer.ts:670`) and the reviewer step is skipped (`x-like:reviewer` = `skipped`), making source-voice rules prompt-only. Predict X failures on scheduled rows with `x_post_gate.py check --kind original --phase publish --smm` (filtered to `"ts"` runtimes); `voice_lint` runs on `phases: ["publish"]`, so omitting `--phase publish` misses bullets, colons, em-dashes, and AI-tells.
- Flag queued drafts that copy the source author's first-person voice, include dead reply CTAs (`repo in the reply` when `externalUrls: []` — `buildXLikedPlatformPostContent` creates a first comment only when `externalUrls` is non-empty), or start with refusal sentinels (`SKIP|REVIEW_NEEDED|CANNOT|NO_POST`).
- `latestRun.status` reflects only the newest drafting attempt, not publish health: `partial_failure` (e.g., X blocked by `voice_lint` while LinkedIn published) and no-candidate silence (`0 posted, N skipped` leaves `latestRun` frozen with no `pipeline_runs` row) are invisible to `latestRun.status`.
- Check published tweets via `post_targets.platform_post_id` → `https://cdn.syndication.twimg.com/tweet-result?id=<id>&token=a`:
  - Check `note_tweet` before calling a >280-char post truncated (syndication `text` is compat preview ~279 chars).
  - Check both `mediaDetails` and `quoted_tweet.mediaDetails`; for video sources, `mediaUrlsByPlatformId` targets LinkedIn only while X posts text + source URL (`shouldEmbedSourceVideo`).
  - Measure copy ratio with `difflib.SequenceMatcher(..., autojunk=False)` (`autojunk=True` under-reports similarity on sequences >=200 chars).
  - A `published_at` earlier than `scheduled_at` with `trigger='api'` (`publish:twitter`/`publish:linkedin_personal`) indicates an early manual/API publish, not a scheduler clock bug.

## DB & repo query traps

- `dedup_cache` column is `key`, not `dedup_key` (`dedup_key` is only on `posts`). Check `dedup_cache` timestamps against `pipeline_runs` before crediting a deploy for stopping a cycling candidate (claims can be written out-of-band).
- `pipeline_runs.started_at`, `posts.created_at`, and `posts.published_at` mix seconds and milliseconds — normalize (`CASE WHEN col > 100000000000 THEN col/1000 ELSE col END` for `started_at`; `1000000000000` for `posts.*`) and compare formatted `datetime(...)` strings rather than `> strftime('%s', ...)` (SQLite sorts TEXT above INTEGER).
- Run `x-like` source URL extraction from `json_extract(json_extract(steps,'$[0].output'),'$.sourceUrl')` (`$[1]` is `gbrain-context`).
- Check "is a fix in flight?" cheaply via `git clone --filter=blob:none --no-checkout <url> sp-repo` + `git log --all --oneline --not main -- <paths>` plus unauthenticated GitHub pulls API; never run `git grep` inside a blobless clone from cron (on-demand blob fetches time out).
- Recommended monitor fix (never edit during read-only runs): drop `queue_total_count` from the hashed output, probe `https://smmagent.app/api/health` directly (`--noproxy '*' --retry 3`), and alert on failed `post_targets`, duplicate `scheduled_at`, `scheduledCount` growth, and brand `image_post` missed slots.
