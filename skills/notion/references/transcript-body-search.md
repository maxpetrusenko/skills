# Notion transcript/body search pitfalls — Bee/ambient conversation case

Use this when Max asks for a conversation/transcript/ambient note that may live in Notion, GBrain's Notion mirror, Bee, or an imported page body.

## Core lesson

Notion search is title/property-biased. It can miss the useful text when the relevant evidence is inside page body blocks, nested toggles, child blocks, or imported transcript pages with generic titles.

## Better search order

1. **Search obvious titles/properties first**, but treat misses as weak evidence:
   - `mcp_notion_api_API_post_search` for terms like person/client/project/product.
   - If a candidate page appears, immediately retrieve both page properties and block children.
2. **Enumerate recent pages sorted by `last_edited_time`** when the user gives a time window or says the transcript was recently visible/imported.
   - Use Notion `/v1/search` with `filter.object=page`, `sort.timestamp=last_edited_time`, `direction=descending`, `page_size=100`.
   - Print title, page ID, created time, last edited time, and parent database/source.
3. **Recursively expand body blocks** for any candidate page:
   - `Retrieve block children` on the page ID.
   - For each block with `has_children=true` — especially toggles, child pages, synced blocks, callouts, headings — retrieve its children too.
   - Extract all `plain_text` from block-specific `rich_text` fields, not just paragraph blocks.
4. **Inspect relevant data sources/databases** when titles are generic:
   - Enumerate data sources and look for transcript-ish schemas: `Date`, `Created`, `Notes`, `Content`, `Transcript`, `Audio`, `URL`, `Files & media`, `Client`, `Project`.
   - Query likely data sources with date filters/sorts rather than relying on global title search.
5. **Cross-check GBrain mirror only after live Notion candidates**:
   - GBrain raw Notion pages may show `_No block content visible to integration._` for inaccessible/private bodies; do not treat that as proof the content does not exist in Notion.

## Bee / ambient transcript handoff checks

If the conversation may come from Bee:

- Check the active Bee CLI binary/auth context (`bee status`, or `npx --yes @beeai/cli status` only if no installed `bee` is available).
- If Bee CLI is unauthenticated locally, look for the durable ingestion lane instead of repeatedly calling Bee:
  - local references may document `bee stream --json --types new-utterance` → remote sqlite.
  - query the documented remote DB only if SSH target/credential is available and approved for read-only inspection.
- Do not hard-code stale SSH aliases; resolve from manager docs or `.ssh/config` and verify with a harmless command before querying DBs.

## Reporting standard

Separate these in the final report:

- **Verified source found** — exact Notion URL/page ID, block/toggle name, DB row ID, or transcript artifact path.
- **Context found but not transcript** — e.g. project page with Mike/Chinola/links/photos but no transcript body.
- **Blocked lanes** — e.g. Bee CLI auth missing, SSH key/alias missing, integration cannot read body blocks.
- **Narrow next ask** — ask for only the missing capability/artifact: Bee login, page URL, Google Photos access, or remote read-only transcript query.

## Pitfalls

- Do not summarize from a project/context page as if it is the transcript. If the page only has links or notes, label it context.
- Do not claim Bee data is absent just because the local CLI is unauthenticated or not installed; that only proves the local lane is unavailable.
- Avoid broad filesystem walks under huge app/cache directories unless bounded by path, file size, and mtime — they time out and add little signal.
