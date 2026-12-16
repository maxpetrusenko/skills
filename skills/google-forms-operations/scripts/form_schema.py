#!/usr/bin/env python3
"""Dump a Google Form's questions, entry ids, options and required flags.

Usage: python3 form_schema.py <saved.html | https://docs.google.com/forms/d/e/<id>/viewform>
Stdlib only. Output: JSON on stdout.
"""
import json
import re
import sys
import urllib.request

TYPES = {0: "short text", 1: "paragraph", 2: "radio", 3: "dropdown", 4: "checkboxes",
         5: "linear scale", 7: "grid", 8: "section header", 9: "date", 10: "time"}
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"}


def fetch(src):
    if src.startswith("http"):
        req = urllib.request.Request(src, headers=UA)
        return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    with open(src, encoding="utf-8", errors="ignore") as fh:
        return fh.read()


def parse(page):
    m = re.search(r"FB_PUBLIC_LOAD_DATA_ = (.*?);</script>", page, re.S)
    if not m:
        raise SystemExit("no FB_PUBLIC_LOAD_DATA_ found - not a live form page (sign-in wall or 404?)")
    info = json.loads(m.group(1))[1]
    out = {"description": (info[0] or "").strip(), "questions": []}
    for item in info[1]:
        title = re.sub(r"<[^>]+>", "", str(item[1] or "")).strip()
        qtype = item[3]
        if qtype == 8:
            out["questions"].append({"title": title, "type": "section header"})
            continue
        entry, options = None, []
        try:
            entry = item[4][0][0]
            options = [o[0] for o in item[4][0][1]]
        except (IndexError, TypeError):
            pass
        q = {"title": title, "type": TYPES.get(qtype, qtype), "required": bool(item[2])}
        if entry:
            q["entry"] = entry
        if options:
            q["options"] = options
        out["questions"].append(q)
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    print(json.dumps(parse(fetch(sys.argv[1])), indent=2))
