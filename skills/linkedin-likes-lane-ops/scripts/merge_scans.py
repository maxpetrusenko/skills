#!/usr/bin/env python3
"""Merge per-step scan_step.js outputs (one JSON array per line) into one array.

usage: python3 merge_scans.py out.json in1.txt [in2.txt ...]
Dedupes by componentkey token. Prints the unique card count.
"""
import json
import re
import sys

def clean(s):
    """Strip lone surrogates the browser may emit (emoji halves)."""
    if not isinstance(s, str):
        return "" if s is None else s
    s = s.encode("utf-8", "ignore").decode("utf-8")
    return re.sub(r"[\ud800-\udfff]", "", s)

def main():
    out_path = sys.argv[1]
    cards, seen = [], set()
    for fn in sys.argv[2:]:
        for line in open(fn, encoding="utf-8"):
            line = line.strip()
            if not line:
                continue
            try:
                v = json.loads(line)
                if isinstance(v, str):
                    v = json.loads(v)
            except Exception:
                continue
            for c in v:
                tok = c.get("token") or ""
                if not tok or tok in seen:
                    continue
                seen.add(tok)
                for k in ("text", "actor", "actorUrl", "state"):
                    c[k] = clean(c.get(k))
                cards.append(c)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(cards, f, ensure_ascii=True)
    print(f"merged {len(cards)} unique cards -> {out_path}")

if __name__ == "__main__":
    main()
