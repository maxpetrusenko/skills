#!/usr/bin/env python3
"""Build a Google Forms prefill URL.

Usage:
  python3 prefill_url.py <form viewform URL> <values.json>

values.json maps either a question title or `entry.<id>` to a value. A title is resolved to its
entry id through the form's own schema, and a list value becomes repeated params (checkboxes).
"""
import json
import sys
from urllib.parse import urlencode

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from form_schema import fetch, parse  # noqa: E402


def build(url, values):
    schema = parse(fetch(url))
    by_title = {q["title"]: q["entry"] for q in schema["questions"] if q.get("entry")}
    params = [("usp", "pp_url")]
    unresolved = []
    for key, value in values.items():
        entry = key if str(key).startswith("entry.") else by_title.get(key)
        if not entry:
            unresolved.append(key)
            continue
        entry = entry if entry.startswith("entry.") else f"entry.{entry}"
        if isinstance(value, list):
            params.extend((entry, str(v)) for v in value)
        else:
            params.append((entry, str(value)))
    sep = "&" if "?" in url else "?"
    return url.split("?")[0] + sep + urlencode(params), unresolved


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    url, values = sys.argv[1], json.load(open(sys.argv[2]))
    prefill, unresolved = build(url, values)
    print(prefill)
    if unresolved:
        print("UNRESOLVED (no such question): " + ", ".join(unresolved), file=sys.stderr)
