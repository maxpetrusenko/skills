# Notion → GBrain bulk import/audit notes

Session-derived workflow from Max's Notion/OpenClaw workspace audit (2026-04-30). Use when asked whether Notion has been fully pulled into GBrain or when repairing a Notion bulk import.

## Environment and secrets

- Prefer CLI + Doppler over MCP for this workflow when requested.
- Store/use the OpenClaw/Hermes Notion integration under Hermes-specific names, not just generic Notion names:
  - `HERMES_NOTION_API_KEY`
  - `NOTION_OPENCLAW_TOKEN`
- Keep token output redacted. Verify with `/v1/users/me` or `/v1/search` before trusting an old token.

## Coverage audit shape

1. Build live Notion inventory via paginated `/v1/search`.
2. Count object types separately:
   - pages
   - databases/data_sources
3. Compare live pages against importer manifest and raw markdown frontmatter IDs.
4. Expected invariant after a healthy page-content import:
   - `live_pages - fetch_errors == raw_unique_notion_page_ids`
   - raw duplicate Notion page IDs should be 0
   - manifest records should cover every live page
5. Then check GBrain usability:
   - `gbrain stats`
   - `gbrain doctor --json`
   - keyword search probes against known text
   - hybrid `gbrain query` probes against known page titles/concepts

## Critical slug-collision pitfall

Do not generate raw Notion slugs from `title + first_8_chars(page_id)` only.

In Max's workspace many database-derived pages share the same first 8 UUID characters. That caused title-family collisions such as `pg`, `meeting`, `Medium`, `Bstock`, and `Vendor Share File`, silently overwriting earlier raw markdown pages.

Safer slug shape:

```text
normalized-title + first_8_compact_page_id + last_8_compact_page_id
```

When repairing old imports, remove/replace stale old-path files when a page is rewritten under the collision-resistant slug.

## Hierarchy and Obsidian usability repair

A raw page-content import can be complete but still feel unusable in Obsidian if parent/subpage structure is missing. After the content coverage invariant passes, generate a local hierarchy/index pass from the live inventory/manifest without making more Notion API calls:

- create a top-level `wiki/sources/notion-structure.md` index
- shard large trees under `wiki/sources/notion-structure/tree-*.md`
- create per-subtree pages under `wiki/sources/notion-structure/pages/*.md`
- create database structure pages under `wiki/sources/notion-structure/databases/*.md`
- add managed `## Notion hierarchy` sections to raw Notion pages with parent/child links
- canonicalize raw filenames to the collision-safe slug so Obsidian wikilinks point at existing notes

In Max's 2026-04-30 run, this covered 5,893 visible nodes: 5,840 pages and 53 databases, while excluding the exact failed `Vault` page at user request.

## Stale GBrain slug cleanup after slug repair

`gbrain import --fresh` updates/imports pages but may not remove old slugs that no longer exist on disk. After changing a Notion slug scheme, GBrain can contain both stale old slugs and canonical new slugs. This pollutes retrieval.

Safe cleanup pattern (or use the packaged helper `scripts/delete_stale_notion_gbrain_slugs.py` with `--dry-run` first):

1. Recompute deterministic old slugs from the old scheme.
2. Only delete an old slug if:
   - the old markdown file does not exist on disk, and
   - the canonical new markdown file does exist, and
   - the page is not in an explicit exclusion list such as `Vault`.
3. Run `gbrain delete <old_slug>` for those candidates.
4. Separately remove accidental non-canonical imports if a directory was imported from the wrong root, e.g. bare `notion-structure/...` or root-level report slugs when the canonical slug should start with `wiki/...`.
5. Verify with `gbrain stats` and search probes for both canonical pages and representative old-slug queries.

## Fetch failures

Large/old Notion pages may timeout or produce transient 502s while fetching child blocks. Keep fetch errors explicit in the manifest and do not count them as imported.

For repair runs, it can be useful to skip known bad pages so the rest of the import finishes, then retry important failures individually with longer timeouts/page-size fallback. If the user explicitly excludes a failed page like `Vault`, record that exclusion in the audit and do not keep treating it as an actionable gap.

## Manager/continuity update

After a successful audit/repair, update Hermes manager too, not just the wiki report. On Max's machine the stable reference is usually `~/.hermes/manager/reference/gbrain-gstack.md`. Include only redacted secret locations/names, importer script paths, coverage baseline, known fetch failures/exclusions, verification commands, and the next-time sync shortcut. Re-import the manager page into GBrain and verify search. Log a continuity action for the manager update.

## GBrain interpretation

A complete raw Notion archive is not the same thing as a curated knowledge graph.

After raw import:

- Good: keyword/semantic retrieval can work if all chunks are embedded.
- Weak: `gbrain extract all --source db` may create 0 links and 0 timeline entries if raw Notion pages lack canonical wikilink/timeline patterns.
- Report this plainly: usable as searchable archive/RAG; not yet clean curated graph/timeline.

## Report artifacts to preserve

For future audits, write a concise report into the brain/wiki with:

- live Notion page/database counts
- manifest status counts
- raw markdown count and unique Notion page ID count
- GBrain page/chunk/embed stats
- fetch-error list and any user-directed exclusions
- hierarchy/index generation status when parent/subpage usability matters
- stale slug cleanup counts after any slug-scheme repair
- search probes and outcomes, including hierarchy-aware probes
- graph/timeline status
- exact importer patches or script path
