# Notion API + ntn CLI: exact payloads for the skills mirror

All calls run with the proxy env stripped:

```bash
E="env -u HTTPS_PROXY -u HTTP_PROXY -u ALL_PROXY"
```

`ntn api <path> -X <method> -d '<json>'` is a thin REST wrapper: it authenticates and prints
the raw JSON response. Use it for anything the high-level `ntn pages ...` commands do not
cover (properties, databases, data sources, queries).

## Create the typed skills database

```bash
$E ntn api /v1/databases -X POST -d '{
  "parent": {"type":"page_id", "page_id":"<AI Infra page id>"},
  "database_type": "skills",
  "title": [{"type":"text","text":{"content":"Skills"}}]
}'
```

`database_type` is one of `tasks`, `projects`, `skills`. It creates Notion's canonical
schema and returns `data_sources[0].id` — record that id, everything else keys off it.
Cannot be combined with `initial_data_source`.

Canonical `skills` schema: `Skill name` (title), `Description` (rich_text), `Tags`
(multi_select), `Files` (files), `Created by` (created_by).

## Add versioning columns

```bash
$E ntn api /v1/data_sources/<ds> -X PATCH -d '{"properties":{
  "Category":{"select":{}}, "Source":{"select":{}}, "Version":{"rich_text":{}},
  "Path":{"rich_text":{}}, "File sha":{"rich_text":{}},
  "Page digest":{"rich_text":{}}, "Updated":{"date":{}},
  "Words":{"number":{"format":"number"}}}}
```

Reading a data source (`-X GET`) returns `properties` with each type and any select options —
check it before writing, do not assume names.

## Create one row

```bash
$E ntn pages create --parent data-source:<ds> --json < SKILL.md   # markdown on stdin
```

The row title comes from the frontmatter `title:` of the markdown you feed in. Parse the
returned JSON and take the top-level `id` (the first `id` in the document belongs to
`created_by`, i.e. the bot user).

## Patch columns

```bash
$E ntn api /v1/pages/<row> -X PATCH -d '{"properties":{
  "Skill name": {"title":[{"type":"text","text":{"content":"cron-scheduler"}}]},
  "Category": {"select":{"name":"gbrain"}},
  "Source": {"select":{"name":"hermes"}},
  "Version": {"rich_text":[{"type":"text","text":{"content":"1.0.0"}}]},
  "Description": {"rich_text":[{"type":"text","text":{"content":"..."}}]},
  "Path": {"rich_text":[{"type":"text","text":{"content":"/Users/.../SKILL.md"}}]},
  "File sha": {"rich_text":[{"type":"text","text":{"content":"<sha256>"}}]},
  "Page digest": {"rich_text":[{"type":"text","text":{"content":"<digest>"}}]},
  "Updated": {"date":{"start":"2026-11-05T02:07:00Z"}},
  "Words": {"number":812},
  "Tags": {"multi_select":[{"name":"cron"},{"name":"scheduling"}]}}}'
```

Rules that bite: each rich_text item holds at most 2000 characters (chunk longer text);
`multi_select` silently creates new options, so cap tag count (~6) or the select explodes;
an empty rich_text is `{"rich_text":[]}` rather than an empty string.

## Update a row body in place

```bash
$E ntn pages edit <row> <<'MD'
...full markdown...
MD
```

Replaces the page content and keeps the page id, so Notion's page history is the per-skill
version trail. `--allow-deleting-content` is needed only when the new body drops child pages
or databases.

## Query rows

```bash
$E ntn api /v1/data_sources/<ds>/query -X POST -d '{"page_size":5}'
```

Paginate children with the query string in the path, never as a positional arg:

```bash
$E ntn api '/v1/blocks/<id>/children?page_size=100&start_cursor=<cursor>' -X GET
```

## Discover the API surface

```bash
$E ntn api /v1/databases --spec | python3 -c 'import json,sys; d=json.load(sys.stdin); print(list(d["paths"].keys()))'
```

The spec dump is ~58 KB — always filter it, never dump it into context.

## Trash

```bash
$E ntn pages trash <id> --yes      # one call per page; returns ✔ Page trashed
```

Trashing a parent page does not reliably cascade to a visible state for its children; when a
tree must go, list children and trash bottom-up, then re-list to confirm zero remain.
