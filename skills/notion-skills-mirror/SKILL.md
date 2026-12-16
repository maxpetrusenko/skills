---
name: notion-skills-mirror
description: Use when mirroring agent skills into a Notion database.
version: 2.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [notion, skills, sync, ntn]
    related_skills: [notion, hermes-agent-operations]
---

# Mirror agent skills into Notion

## When to Use

Load when asked to publish, back up, index, or update agent skills in Notion, when the
skills database looks stale, or when adding a new skill root to the mirror.

## Shape: one database, never a page tree

Max's spec: skills live in a **single Notion database with a title column named `Skill name`**
so the table can be filtered, sorted and carry versioning columns. Nested child pages in
category folders are the wrong shape — do not rebuild them, and migrate back to a database
if one is found.

Target: **AI Infra → Skills** (a typed Notion `skills` database, table view)

```
database     53f24bf2-c324-4267-944c-ee6dd0ff2375
data source  a491d668-0382-4f19-8dbe-3ec91202825c     # property PATCH + row parent use THIS
AI Infra     40e272b5-6797-806d-8396-cde011cc7f07     # parent page for the database
```

Columns: `Skill name` (title) · `Category` (select) · `Source` (select) · `Version` ·
`Updated` (date) · `Words` (number) · `Description` · `Tags` (multi_select) · `Path` ·
`File sha` · `Page digest`.

Script: `~/.hermes/scripts/notion_skills_sync.py`. State:
`~/.hermes/state/notion_skills_sync.json` (row id + render digest per skill).

## Commands

```
python3 ~/.hermes/scripts/notion_skills_sync.py --dry        # what would sync, by source/category
python3 ~/.hermes/scripts/notion_skills_sync.py --limit 2    # smoke test (2 rows)
python3 ~/.hermes/scripts/notion_skills_sync.py              # full, resumable, skips unchanged
python3 ~/.hermes/scripts/notion_skills_sync.py --only hear  # one skill
python3 ~/.hermes/scripts/notion_skills_sync.py --prune      # trash rows for deleted skills
python3 ~/.hermes/scripts/notion_skills_sync.py --force      # rewrite every row
```

Union of roots, deduped by skill name (first root wins): `~/.hermes/skills` (hermes),
`~/.agents/skills` (agents), `~/.hermes/hermes-agent/skills` (git-hermes),
`~/.claude/skills` (claude). ~575 unique names on this Mac. Two CLI calls per new row
(create + property patch) at ~0.26 rows/s → a cold full run is 35-40 min: start it with
`background=true, notify=true`; a foreground call dies at the 300s tool timeout.

## Procedure

1. **Discover** every `SKILL.md` under the roots; key by frontmatter `name` or directory
   basename, lowercased; first root wins. Category = the first path segment below the root,
   `general` when the skill sits at the root itself.
2. **Render the row body**: drop the frontmatter, add one provenance line
   (`source · file path · sha`), then the SKILL.md body verbatim. Redact secrets
   (sk-, gh[pousr]_, xox, AKIA, Bearer, `*_KEY=`/`*_TOKEN=`) before anything leaves the box.
3. **Create the row** with `ntn pages create --parent data-source:<ds> --json`, markdown on
   stdin; the title comes from the `title:` in the frontmatter you feed it.
4. **Patch the columns** with `ntn api /v1/pages/<row> -X PATCH -d '{"properties":{...}}'`.
   Title column = plain skill name; Category is a select — never prefix the title with it.
5. **Update in place** for an existing skill: `ntn pages edit <row>` with markdown on stdin,
   then re-patch the properties. Never create+trash inside a database — the row's page
   history IS the version trail, and trashing destroys it.
6. **Prune** rows whose skill disappeared with `ntn pages trash <id> --yes` under `--prune`.
7. **Verify against Notion**, not the state file: query the data source, count rows, read a
   row's properties, and audit for empty titles.

## Pitfalls that cost a rebuild

- **`ntn pages create --content` takes markdown text, not a file path.** Passing a path
  writes the path string into the page body. Feed markdown on **stdin** instead; `--content`
  also breaks on multi-line strings (argv).
- **`ntn pages create --json` output leads with `created_by.id`.** A naive `"id":"<uuid>"`
  regex captures the *user* id, every later call 404s with "Could not find page with ID",
  and the parent looks empty. Parse the JSON and take the top-level `id`.
- **`ntn pages edit` never sets the title from frontmatter — only `pages create` does.** A
  page first created with a body that has no frontmatter stays **untitled**, which reads as
  "the page is missing" to the user. Rename via
  `ntn api /v1/pages/<id> -X PATCH -d '{"properties":{"title":{"title":[{"type":"text","text":{"content":"Name"}}]}}}'`
  and audit every bulk-create for empty titles afterwards.
- **Database id ≠ data source id.** Rows are created under `--parent data-source:<ds>` and
  properties are patched at `/v1/data_sources/<ds>`, not at `/v1/databases/<db>`.
  With the 2026 API, `database_type` and `initial_data_source` are mutually exclusive.
- **`ntn api` query params go inside the path.** `/v1/blocks/<id>/children?page_size=100`
  works; `page_size=100` as a positional argument prints a usage error and the JSON parse
  fails with a misleading "bad response".
- **Clear the proxy env for every ntn call** (`env -u HTTPS_PROXY -u HTTP_PROXY -u ALL_PROXY`);
  with the Vault proxy set, calls fail 407.
- **Fold YAML block scalars.** Claude skills use `description: >-` with indented lines; a
  line-oriented parser stores the literal `>-` and the row shows that instead of the text.
- **Hash the rendered row, not the source file.** If the skip-check keys on SKILL.md's bytes,
  a parser or layout fix never reaches Notion because the file did not change. Store
  `sha256(rendered markdown)`.
- **"Failed to execute public API request" is usually transient, not a content bug.** On a
  long run a handful of rows fail with that generic message at any size; retry each name with
  `--only <name>` and it succeeds. If the row *was* created before the failure was recorded,
  query the data source by title and trash the orphan first, otherwise the retry adds a
  duplicate row. Finish with `--only <name> --force` for rows whose property patch failed.
- **`--json`/listing output is not proof of structure.** Counting what you wrote proves
  nothing; list children / query the data source and compare to the discovered skill count.

## Verification

```
# row count + real property values
ntn api /v1/data_sources/<ds>/query -X POST -d '{"page_size":5}' | python3 -m json.tool
# empty-title audit: print titles of every row and eyeball the count
ntn api /v1/databases/<db> -X GET | python3 -c "import json,sys; d=json.load(sys.stdin); print([x['name'] for x in d['data_sources']])"
```

A good row: `Skill name` = the plain skill name, Category/Source/Tags filled, Version and
Words plausible, `Updated` = this run, body = the SKILL.md text with code fences intact and
secrets redacted. See `references/notion-ntn-api-notes.md` for the exact API payloads.
