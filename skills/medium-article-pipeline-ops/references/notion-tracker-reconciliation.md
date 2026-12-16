# Notion tracker reconciliation (Medium pipeline)

The Notion board Max reads for "is it scheduled / published" is data source `52ef8d3f-d097-4e53-a0e7-a0773ff1758b` (database `6d5d0af8-a0b9-4618-a071-81652bd3c0e5`), ~230 rows.

## Fields

- `Name` (title)
- `Status` (select) — options seen: `Done`, "Won't do", `Draft`, `Review`, `To do`, `''`
- `Publish Date` (date)
- `Medium URL` (rich_text) — the actual medium.com permalink, fills in only when published
- `youTubeID` (rich_text)
- `Medium Title` (rich_text)
- `Article Link` (url) — the maxpetrusenko.com preview
- `Content` (rich_text) — freeform dump: TITLE / TAGS / STATUS / RATING / VIDEO / TRANSCRIPT / REVIEW / RESEARCH
- `articleRating` (rich_text), `Draft Status` (select, mostly empty — NOT the schedule marker)

## READ path — Notion MCP works

Query via `API_query_data_source` with data_source_id. Large result sets paginate and spill to `~/.hermes/cache/spillover/call_*.txt` as **double-escaped JSON** — decode with `json.loads(json.loads(raw)["result"])`. Do NOT re-request data already on disk.

**Alternative READ when the Notion MCP tools are unavailable:** curl the board with the automation's OWN token from `medium-automation/.env` — `POST /v1/databases/<NOTION_DATABASE_ID>/query` with `Authorization: Bearer $NOTION_TOKEN`, `Notion-Version: 2022-06-28`. This is the READ route that also works when the MCP data_source is not shared with this integration.

**Gotcha — the `ntn` CLI cannot READ this data source.** `ntn` runs as Max's personal `person` integration, which is not granted this data source: `/v1/data_sources/<id>/query` (and `/v1/databases/<id>/query`) return `404 Could not find data_source` / `Invalid request URL`.
`ntn` is the WRITE path only. The two READ routes are the Notion MCP `API_query_data_source` and the curl-with-`NOTION_TOKEN` call above; never try to READ the board through `ntn`.

## WRITE path — Notion MCP is READ-ONLY

`API_patch_page` returns `403 restricted_resource` on every write (the openClaw integration token is read-only). Writes go through the **`ntn` CLI** at `/opt/homebrew/bin/ntn`, which is authed as Max's own `person` user (verify with `ntn whoami` — must show a person named Max Petrusenko, NOT the `openClaw` bot).

Write syntax:
```bash
# select field
printf '{"properties":{"Status":{"select":{"name":"Done"}}}}' > /tmp/p.json
ntn api "/v1/pages/<page_id>" -X PATCH -d @/tmp/p.json

# date field
printf '{"properties":{"Publish Date":{"date":{"start":"2026-09-10T01:13:00"}}}}' > /tmp/p.json
ntn api "/v1/pages/<page_id>" -X PATCH -d @/tmp/p.json
```
Always write the payload to a temp file (`-d @file`) rather than inline — inline JSON in shell breaks on quotes/escapes.

## CREATE rows — `ntn api /v1/pages` POST

Only do this when Max explicitly approves creating the missing rows ("update the rows"; a multi-row write is a structural change — confirm first). Syntax:
```bash
cat > /tmp/cp.json <<EOF
{"parent":{"database_id":"6d5d0af8-a0b9-4618-a071-81652bd3c0e5"},
 "properties":{"Name":{"title":[{"text":{"content":"<Title>"}}]},
   "Medium Title":{"rich_text":[{"text":{"content":"<Title>"}}]},
   "youTubeID":{"rich_text":[{"text":{"content":"<VID>"}}]},
   "Article Link":{"url":"<preview-url>"},
   "Publish Date":{"date":{"start":"<ISO-datetime>"}}}}
EOF
ntn api "/v1/pages" -X POST -d @/tmp/cp.json
```

CREATE traps:
- **Pre-write each row's payload to its OWN file (Python `json.dumps`), then POST in a bash loop over the files.** Do NOT `echo "$payload" > file` inside the loop — `echo` mangles quotes and ntn returns `Invalid JSON from stdin`. The reliable loop is `for f in /tmp/pf_*.json; do ntn api /v1/pages -X POST -d @"$f"; done`.
- **POST inside the execute_code kernel subprocess can hang / timeout.** Run POSTs directly from the bash terminal shell (write per-row payload files, loop in bash), not `subprocess.run(...)` in the code kernel.
- **A POST /v1/pages that returns `"id":"3d12..."` IS the page id — but ntn's response ALSO contains the `created_by` user id (`37b272b5-...`). A naive grep on `"id":` catches the user id first.** Grep for the page-dropped id (starts `3d12` / `3c72` / `3e37`) or parse `properties.Name` to confirm. After a test create, re-query and check for DUPLICATE rows by title; trash extras with `ntn pages trash <id> --yes` — **`PATCH -d '{"archived":true}'` fails (400 "body.archived should be not present")**, archiving requires the trash subcommand.
- If a row already exists under a DIFFERENT title (e.g. "Oligarchy Is Worse Than You Think" vs "...Because It Looks Like Pa…"), a strict equality match misses it. Skip creation and just confirm the existing row already has the needed fields (youTubeID / Article Link may already be set even under the longer title).

## Traps

- **Status select has NO `Scheduled` option.** For articles scheduled on Medium but not yet published, populate the **`Publish Date`** field, not Status. Never invent a `Scheduled` select value.
- **`ntn` datetime gotcha**: pass the FULL ISO datetime (`2026-09-10T01:13:00`). Do NOT append `T00:00:00` when the datetime is already complete — the PATCH returns an empty body and a `while read` loop silently iterates with no result. Verify one page first: parse the response with `json.loads` and assert `properties["Publish Date"]["date"]["start"]` is set.
- Medium article permalinks return **403** to curl (bot wall) even when live. Do not treat a 403 as "not published" — an item present in Medium's RSS feed is definitively published even if its HTML 403s.
- Only the last ~10 items show in RSS (`<item>`, RSS-2.0). Parsing with an Atom parser (looking for `<entry>`) silently returns 0. RSS confirms recent/live only, not the full back-catalogue.

## Matching a scheduled/published Medium article to a Notion row

Key = **youTubeID**, not title. Medium's FINAL title often differs from the local package title (e.g. scheduled "Why Does My Life Feel Fake?" vs package "Modern Life Feels Fake…"), so title matching is unreliable.

1. Pull the LIVE playlist IDs: `yt-dlp --flat-playlist --print "%(id)s" "https://www.youtube.com/playlist?list=PLOgmJw9hZGS8"` (47 videos).
2. Video IDs can contain leading `-`/`_` and be 10-11 chars, so extracting them from a package slug with a fixed-width regex is buggy. Instead test **substring membership**: for each known video ID, check its normalized (strip non-alnum, lowercase) form appears in the normalized slug.
3. Build the Notion lookup as normalized youTubeID → row(s).
4. If no row matches by youTubeID OR by title overlap, the article genuinely has no Notion row. Do NOT auto-create it — that's a multi-row structural write; confirm with Max first and which fields to fill (Name, Medium Title, youTubeID, Publish Date).

## Published vs scheduled, ground truth

- **Published** (RSS-confirmed) → set `Status=Done` AND fill `Medium URL` with the real permalink.
- **Scheduled** (in Medium's Scheduled queue, has a datetime, not in RSS) → set `Publish Date` only; leave Status alone unless it's genuinely Draft/Review.
- **Pending** (package status `preview_deployed_waiting_max_schedule_approval` / `not_created_waiting_for_max_review_approval`) → leave as-is; these are genuinely not yet scheduled.

Note: package `workflow.json` `status` / `mediumDraft.status` fields are STALE — e.g. a package says `not_created` even when its article is published (Max may publish manually outside the automation). Always reconcile against the live Medium scheduled queue / RSS, not the package status flags.

## Max's delivery format — when he asks for "ALL" articles/links

Max gets terse when presented with a partial or prose-wrapped list ("thats not all", "table view please"). When he asks for "all the titles + links", "table view", or "give me the full list":
- Deliver the COMPLETE set as a **flat table** (one row per article: schedule/publish date + title + URL), never a prose paragraph or a filtered subset of what changed.
- Enumerate the WHOLE queue (e.g. all 47 playlist items or all scheduled stories), not just the ones that moved.
- A real table (date | title | link) is preferred over bulleted title→link lines — that is what he means by "table view".
- If he pastes the Medium Scheduled queue verbatim, reconcile it into Notion and show the reconciled table, don't just echo the paste back.
