# Recursive walk of a personal note store

For asks where the answer is scattered across a page, its toggles, its child pages and its screenshots. The CLI path (`ntn api <path>`) is preferred over raw curl when it carries the user's own read scope, since an integration token may not see every page.

```python
import json, subprocess

def api(path):
    out = subprocess.run(["ntn", "api", path], capture_output=True, text=True)
    try:
        return json.loads(out.stdout)
    except Exception:
        return {}   # one bad block must not kill the whole walk

def walk(pid, depth=0, save_dir=None):
    d = api(f"/v1/blocks/{pid}/children?page_size=100")
    for b in d.get("results", []):
        t = b["type"]
        v = b.get(t) or {}
        if "rich_text" in v:
            txt = "".join(x.get("plain_text", "") for x in v["rich_text"])
        elif t in ("child_page", "child_database"):
            txt = v.get("title", "")          # titles live here, NOT in rich_text
        else:
            txt = ""
        print("  " * depth, f"[{t}]", txt[:120], b["id"], b.get("created_time", "")[:10], b.get("last_edited_time", "")[:10])
        if t in ("toggle", "column_list", "column", "bulleted_list_item") and depth < 3:
            walk(b["id"], depth + 1, save_dir)
```

Pitfalls:

- A generic text extractor that only reads `rich_text` prints child pages as blank lines, so the whole tree looks empty while it is actually full.
- Toggles, columns and column lists carry their content as children. Recursing is what turns "this section is empty" from a guess into a fact.
- Cap the depth. Personal pages nest several levels and the transcript fills fast.
- Dump the walk to a temp file and grep it when you only need one section.

## Timestamps are the recency signal

Every block carries `created_time` and `last_edited_time`:

- `created_time` = when the item was added. Sort by it descending to see what the user cared about most recently and what has sat untouched for years.
- `last_edited_time` on a list item is usually when it was marked off or annotated.
- Getting both per item turns a flat list into a dated timeline of intent.

## Images are evidence

```python
v = b["image"]
u = (v.get("file") or {}).get("url") or (v.get("external") or {}).get("url")
```

- Notion-hosted URLs are signed and expire in roughly an hour: download immediately.
- `os.makedirs(dest, exist_ok=True)` **before** the first download. Otherwise the first `open()` raises `No such file or directory` and a loop that swallows errors reports "downloaded 0" while looking successful.
- The caption is usually blank; run the file through `vision_analyze` and read the actual content (a product photo, a store shelf, an order screenshot) — it routinely names the exact model or edition the text does not.

## Search when titles are unhelpful

```bash
ntn api -X POST /v1/search -d '{"query":"...","page_size":40,"sort":{"direction":"descending","timestamp":"last_edited_time"}}'
```

Broad term searches return planning pages, checklists and trackers that never mention the subject by name in the title. When live search still misses nested content, reconcile against the local import mirror of the workspace before giving up.

## Interpreting a personal list

- Check for a done-convention (`+`, `✅`, a checked toggle) and for any legend. If none exists, report which items carry the mark and that the meaning is inferred — misreading it inverts "already bought" and "still wanted".
- Lists belonging to different people can live under one page. Check the parent before attributing a list to the subject of the search.
- Items added in a tight cluster right before a date are the strongest statement of what that person wanted that year; items created years ago and never touched are context, not current intent.
