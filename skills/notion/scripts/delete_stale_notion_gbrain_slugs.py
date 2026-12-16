#!/usr/bin/env python3
"""Find/delete stale pre-repair Notion raw slugs from GBrain.

Use after repairing a Notion importer from old slugs like:
  raw/notion-live/<title>-<first8>
to canonical collision-safe slugs like:
  raw/notion-live/<title>-<first8>-<last8>

Safety rule: a stale old slug is only a candidate if the old markdown file is absent
and the canonical new markdown file exists. Run --dry-run first.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys


def slug_title(title: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "-", (title or "Untitled").lower()).strip("-")[:80] or "untitled"


def old_slug(title: str, page_id: str) -> str:
    compact = page_id.replace("-", "")
    return f"raw/notion-live/{slug_title(title)}-{compact[:8]}"


def new_slug(title: str, page_id: str) -> str:
    compact = page_id.replace("-", "")
    return f"raw/notion-live/{slug_title(title)}-{compact[:8]}-{compact[-8:]}"


def load_items(inventory: pathlib.Path | None, manifest: pathlib.Path | None):
    if inventory:
        data = json.loads(inventory.read_text())
        return [x for x in data.get("items", data if isinstance(data, list) else []) if x.get("object") == "page"]
    if manifest:
        data = json.loads(manifest.read_text())
        out = []
        for x in data:
            pid = x.get("page_id") or x.get("id")
            title = x.get("title") or pid
            if pid:
                out.append({"id": pid, "title": title, "status": x.get("status")})
        return out
    raise SystemExit("Provide --inventory or --manifest")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--kb", default=str(pathlib.Path.home() / "Desktop/Projects/max/living-knowledgebase"))
    ap.add_argument("--inventory", help="Notion inventory JSON with items[] from /v1/search")
    ap.add_argument("--manifest", help="Importer manifest JSON fallback")
    ap.add_argument("--exclude-title", action="append", default=["Vault"])
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    kb = pathlib.Path(args.kb)
    excluded_titles = {x.casefold() for x in args.exclude_title}
    items = load_items(pathlib.Path(args.inventory) if args.inventory else None, pathlib.Path(args.manifest) if args.manifest else None)

    candidates = []
    seen = set()
    for it in items:
        pid = it.get("id") or it.get("page_id")
        title = it.get("title") or pid
        if not pid or not title or title.casefold() in excluded_titles:
            continue
        old = old_slug(title, pid)
        new = new_slug(title, pid)
        if old == new:
            continue
        if not (kb / f"{old}.md").exists() and (kb / f"{new}.md").exists() and old not in seen:
            seen.add(old)
            candidates.append(old)

    if args.dry_run:
        print(json.dumps({"candidates": len(candidates), "sample": candidates[:25]}, indent=2))
        return 0

    deleted = missing_or_noop = errors = 0
    for slug in candidates:
        proc = subprocess.run(["gbrain", "delete", slug], text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        out = (proc.stdout or "").lower()
        if proc.returncode == 0 and "deleted" in out:
            deleted += 1
        elif proc.returncode == 0 or "not found" in out or "no page" in out:
            missing_or_noop += 1
        else:
            errors += 1
            print(f"ERROR deleting {slug}: {proc.stdout}", file=sys.stderr)
    print(json.dumps({"candidates": len(candidates), "deleted": deleted, "missing_or_noop": missing_or_noop, "errors": errors}, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
