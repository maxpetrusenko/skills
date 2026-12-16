# Notion medium tracker + source-pack extraction (2026-08-25)

Max wants the unscheduled article pipeline tracked in a Notion page so he doesn't lose articles. This is the canonical write/recon recipe for that tracker, driven through the `notion_api` MCP tools (the `openClaw` integration).

## The tracker

- **Page** ("the medium page"): `6d5d0af8-a0b9-4618-a071-81652bd3c0e5` — `https://app.notion.com/p/maxpetrusenko/6d5d0af8a0b94618a07181652bd3c0e5`
- **Data source (the DB child on that page)**: `52ef8d3f-d097-4e53-a0e7-a0773ff1758b`
- Search query to locate it: `mcp__notion_api__API_post_search` with query "Medium". Many false positives (projects workspace "Medium" rows are in **Invoices** and **Log Work** DBs — NOT the article tracker). The tracker is the data source whose rows carry the article columns below.
- **The page + DB must be shared with the `openClaw` integration.** Until Max shared the page, `query_data_source` 404'd. After sharing (Notion → ... → Connect to "openClaw"), it worked.

## Schema (property → type)

Name (title) · Article Link (url) · youTubeID (rich_text) · youTubeLink (url) · youTubeTranscriptLink (url) · Medium Title (rich_text) · articleRating (rich_text) · Content (rich_text) · Status (select; seen options Draft/Review/Done) · Draft Link (url) · gDriveArticleLink (url) · deprecateLink · Publish Date (date) · Approved (number) · imageLink · imgID · Assign (people) · errorMessage · Last Updated (date).

All the `youTube*` columns already exist and are empty — they're the "YouTube column" Max wants populated. No need to add a duplicate.

## Notion API gotchas (bit me this session)

1. **Two ids per database, and they differ.** A page's `parent` carries BOTH `data_source_id` (new 2025-09-03) AND `database_id` (legacy), and they are NOT the same value. Grab the wrong one and `retrieve_a_database` 404s. Rule: `query_data_source` / `update_a_data_source` take the **data_source_id**; `retrieve_a_database` / `post_page` (parent) use the **database_id**. Parse the parent object by reading BOTH fields, not `parent[parent.type]`.
2. **`retrieve_a_database` 404'd on `52ef8d3f`** even after the page was shared, while `query_data_source` worked. Treat `query_data_source` as the reliable read/verify path for this tracker; don't burn retries on `retrieve`.
3. **Schema edits are blocked.** `update_a_data_source` (adding a column, editing a property) returned `403 restricted_resource` — the `openClaw` integration has read + query + create-page (row insert) scope but NOT data-source schema-edit scope. So you CANNOT add a new column via API. If Max asks to "add a column," don't promise it — populate existing columns (the `youTube*` ones) and pack the extra metadata (review/research/tags/overview/status) into `Content`, or tell him to grant the integration schema-edit/share permission. Verify write capability with a dry read before claiming a schema change will land.

## Write path: MCP is READ-ONLY, use `ntn`

The `notion_api` MCP tools can READ but any PATCH/POST-write returns `403 restricted_resource`.
Real writes go through the `ntn` CLI on the main Mac, authed as Max himself (`ntn whoami` shows
a `person`, NOT the read-only `openClaw` bot):
- Set a row's fields: `printf '{"properties":{...}}' > /tmp/p.json && ntn api "/v1/pages/<PAGE_ID>" -X PATCH -d @/tmp/p.json`. On success it returns the page JSON with `last_edited_time`; confirm the field is populated.
- Create a row (insert): `ntn api "/v1/pages" -X POST -d @payload.json` with `{"parent":{"database_id":"<DB_ID>"},"properties":{"Name":{"title":[{"text":{"content":"..."}}]},...}}`. Use the database_id (legacy) for the create parent, not the data_source_id.
- **Trash a page:** do NOT PATCH `{"archived":true}` — `/v1/pages/{id}` rejects `archived` (400 validation_error). Use `ntn pages trash <PAGE_ID> --yes`. (Run it bare, not piped through a python parse — it prints a confirmation line, not JSON.)
- The `ntn` CLI can genuinely time out when called from inside `execute_code`'s subprocess; run the PATCH/POST loop directly from the bash `terminal` (write payload files, loop in bash) — that is reliable.

## No "Scheduled" status option — use Publish Date

The `Status` select has ONLY `Done / Draft / Review / To do / Won't do`. There is NO
`Scheduled` option, so you cannot mark a scheduled article as Scheduled. For the Medium-scheduled
queue, populate the exposed **`Publish Date`** date field with the scheduled ISO timestamp
(and set Status to Done only when actually published). Never hunt for a non-existent
"Scheduled" select value.

## The published-vs-draft signal

The per-package `workflow.json` `mediumDraft.status` is UNRELIABLE — many rows say
"not_created_waiting_for_max_approval" even after the article is live on Medium. The authoritative
"already published" check is Medium's profile RSS feed, but it caps at 10 items. Read
`https://medium.com/feed/@max.petrusenko` (RSS 2.0 = `<item>` elements, not Atom `<entry>`)
for the published set; the Medium profile HTML page is bot-blocked (403). Match published items to
their Notion rows by title (Medium may retitle — match on distinctive substring) and treat a
near-match as published; package `status` flags only when they WERE the ones that actually ran.

## Per-article source-pack extraction (the "dispatched agents" pattern)

Packages are canonical on the **mini**: `~/Desktop/Projects/social-poster/data/article-workspace/articles/<slug>/`. Each has:

- `overview.json` → `title`, `subtitle`, `slug`
- `sources/youtube/*.en.vtt` → the **real** YouTube video id is the filename prefix (e.g. `tz23g-uxcga.en.vtt` → `tz23g-uxcga`). The slug's trailing token is often **wrong-cased** (see pipeline pitfall), so derive the id from the package, never the slug. Fallback: `research/source-manifest.json`.
- `evals/rating-vN.json` (highest N) → rating score.
- `reports/article-quality-review-<slug>.md` → review snippet.
- `sources/source-notes.md` (or `research/source-*.md`) → research notes.
- `version.json` / `workflow.json` / `overview.md` → state.

Fan-out recipe (matches Max's "this runs as dispatched agents"): split the batch into leaf subagents (~6 × 4 articles), one SSH into the mini per agent, each returns a JSON array `{slug, title, subtitle, video_id, video_url, transcript_path, rating, review_snippet, research_snippet, tags, status, preview_link}`. Give each agent the exact per-slug base data (title / preview URL / 3 tags / status) so it only gathers the package-derived fields. Consolidate, then write rows (post_page) with `parent: {database_id}` and properties: Name (title), Article Link (preview), youTubeID (video_id), youTubeLink (video_url), youTubeTranscriptLink (transcript_path), Medium Title (title), articleRating (rating), Status (select Draft/Review), Content (packed review/research/tags/overview/status block).
