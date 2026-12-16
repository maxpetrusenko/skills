# Pending-table reconciliation — Max's 4-field format + stale-state traps (2026-08-21)

## Max's format (verbatim ask: "format 1name, link, 3 tags, 4 status")

For each pending (not published, not scheduled) article, show EXACTLY four fields in order:
1. name (Max's current title)
2. link he can READ (hosted preview, verify 200 via curl)
3. three tags
4. status / what blocks it (ready to schedule, ready_for_preview, needs deploy,
   needs human resolution, needs review, unrated, etc.)

Group by readiness (ready → nearly ready → blocked) if helpful, but every entry
keeps the same 1-2-3-4 shape. Do not add extra columns or commentary around entries.

## Reconciliation recipe (verified this session)

1. **Medium stories page is AUTHORITATIVE for scheduled state.** Use the
   scheduled list Max pastes from `medium.com/me/stories?tab=posts-scheduled`
   (or the mini's logged-in Chrome via the computer_use AX lane). Local
   version.json status is stale and must NOT drive the scheduled/unscheduled split.
2. **Renamed-title trap:** local version.json can carry the OLD title while the
   article is already scheduled under a NEW title. Observed 2026-08-21:
   - fusion: local "Europe's Fusion Bet Is Finally Becoming an Engineering Problem"
     → Medium scheduled "A Fusion Reactor Has to Survive Tuesday Morning" (Dec 8 3:52 PM)
   - iodine: local "The Easiest Way to Make the World Smarter..."
     → Medium scheduled "The Easiest Way to Make the World Smarter Was Already in Your Kitchen" (Dec 8 3:15 PM)
   Both still showed `preview_deployed_waiting_max_schedule_approval` locally.
   When matching local packages to the scheduled list, substring-match BOTH
   directions on normalized lowercase titles, and trust the Medium-side title
   over the local one. A mismatch here reports a scheduled article as pending.
3. **RSS excludes published items:** `curl -s --max-time 20
   "https://medium.com/feed/@max.petrusenko"` → items live in the feed are
   PUBLISHED, not pending (observed: "A Million Tokens Is Useless Without a
   Memory Economy", "Scientists Have Confirmed What the Body Already Knew").
4. **Preview liveness check per link:**
   `curl -s -o /dev/null -w "%{http_code}" -L --max-time 15 <preview-url>` → 200.
   All pending previews verified 200 this session.

## Tags sourcing (NOT reliably stored)

Search in order, take the first hit:
- `version.json` → `tags` (most packages DO NOT have it)
- `workflow.json` → `approvedTopics` or `tags`
- `overview.json` → `tags`
- `metadata.json` → `tags`

Most packages have NO stored tags at all (only ~4 of 24 in the 2026-08-21 sweep:
physics, time-disappears, work-religion-money, brainwashing). When empty, propose
3 tags from the article's topic and say they are proposed — never claim stored.
Do not block the report on missing tags.

## Sweep command shape (worked)

```bash
ssh mini "cd /Users/maxsmacmini/Desktop/Projects/social-poster/data/article-workspace/articles && python3 - <<'PY'
import json, os, glob
# per package: version.json status/title, then tags from the search order above
PY"
```

Notes: the preview URL pattern is `https://www.maxpetrusenko.com/medium/<slug>/`.
The mini workspace is canonical for newer packages; `preview-manifest.json` may
not exist in the workspace — verify preview URLs against the site pattern instead.
