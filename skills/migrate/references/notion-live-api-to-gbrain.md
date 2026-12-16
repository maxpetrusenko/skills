# Notion live API → GBrain migration audit notes

Use this reference when auditing or repairing a Notion-to-GBrain import from the live Notion API (not a Notion UI export).

## Session-proven failure mode

A Notion importer used `slug = normalized_title + first_8_chars(page_id)`. This was not collision-safe: Notion pages created in the same database can share the same first 8 UUID chars. Duplicate titles such as `pg`, `meeting`, or `Medium` silently overwrote earlier markdown files.

Observed impact in Max's workspace on 2026-04-30:
- Live Notion search: 5,841 pages + 53 databases.
- Existing raw Notion markdown before repair: 5,667 files.
- 81 old-slug collision groups; 249 pages in collision groups.
- 168 missing raw markdown files explained by old-slug collisions.
- GBrain was searchable and embedded, but incomplete.

## Required collision check

After collecting Notion metadata, compare page IDs to raw files using the frontmatter `notion_page_id`, not filenames alone.

Checks to run conceptually:
- live Notion page count from `/v1/search` filtered to pages
- manifest page count
- raw markdown files with unique `notion_page_id`
- GBrain page/chunk/embedding counts
- collision groups under the current slug algorithm
- live pages with `last_edited_time` newer than manifest/import
- fetch errors and whether they are content gaps or low-signal old pages

## Slug rule

Use a collision-resistant page slug. A readable and stable pattern that worked:

```python
def slugify(title: str, page_id: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", title.lower()).strip("-")[:80] or "untitled"
    compact_id = page_id.replace("-", "")
    return f"{s}-{compact_id[:8]}-{compact_id[-8:]}"
```

When rewriting an existing page whose slug changes, remove the old stale path for the same `notion_page_id` before writing the new file, or GBrain may keep duplicate pages.

## Token priority for Max's setup

Prefer the explicit OpenClaw/Hermes Notion integration over generic older Notion secrets:
1. `HERMES_NOTION_API_KEY`
2. `NOTION_OPENCLAW_TOKEN`
3. `notion_openClaw_token`
4. `NOTION_TOKEN`
5. `NOTION_API_KEY`

For Doppler on Max's machine, the relevant project/config is usually `api_keys/dev` and sometimes `api_keys/dev_personal`.

## Handling slow/bad pages

Huge old pages may timeout or return transient 502s. Do not let a handful of bad pages block repair of thousands of good pages.

Useful importer controls:
- shorten HTTP timeout and attempts during bulk repair
- keep a manifest of previous fetch errors
- allow `NOTION_SKIP_PREVIOUS_ERRORS=1` for a repair pass, then retry the error pages one by one with longer timeouts

## Post-repair verification

Minimum verification after repair:
- `gbrain stats` shows expected page/chunk increase.
- Embedded count equals chunk count or stale embedding pass completed.
- Search probes for high-signal Notion titles return raw Notion pages.
- Doctor/health warnings are interpreted correctly: raw content can be usable even when graph/timeline coverage is still 0.

If graph/timeline matters, run extraction after the content import:

```bash
gbrain extract links --source db
gbrain extract timeline --source db
```

## Output wording

Report Notion import status with separate claims:
- accessible in Notion API
- raw markdown coverage
- GBrain import count
- embedding/search usability
- graph/timeline usability

Do not collapse these into a single vague “done”; each can be true or false independently.
