#!/usr/bin/env python3
"""Rebuild target tokens after a feed generation change (reload / sort switch).

usage:
  python3 rebuild_targets_by_actor.py <targets.tsv> <scan_raw.jsonl> [suffix]

Matches every target row (id|token|name|url|needle) against cards captured in
scan_raw.jsonl (one JSON array of card objects per line) by normalized
(actor, text[:40]). Prints matched rows with the fresh token; unmatched targets
are reported on stderr and omitted. Ids get a suffix (default B) so output can
be appended to the original targets file without shadowing existing rows.
"""
import json, re, sys


def san(s):
    s = re.sub(r"[^\x20-\x7E]", " ", s or "")
    return re.sub(r"\s+", " ", s).strip()


def load_cards(fn):
    out = []
    for line in open(fn, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        arr = None
        for _ in range(2):
            try:
                arr = json.loads(line)
                if isinstance(arr, str):
                    arr = json.loads(arr)
                break
            except Exception:
                arr = None
        if arr is None:
            continue
        for c in arr:
            out.append(c)
    return out


def main():
    tf = sys.argv[1]
    raw = sys.argv[2]
    suffix = sys.argv[3] if len(sys.argv) > 3 else "B"
    cards = load_cards(raw)
    idx = {}
    for c in cards:
        a = san(c.get("actor") or "").lower()
        t = san(c.get("text") or "")[:40].lower()
        if a and (a, t) not in idx:
            idx[(a, t)] = c
    out_lines = []
    for line in open(tf, encoding="utf-8"):
        parts = line.rstrip("\n").split("|")
        if len(parts) < 5:
            continue
        tid, name, needle = parts[0], parts[2], "|".join(parts[4:])
        key = (san(name).lower(), san(needle)[:40].lower())
        c = idx.get(key)
        if c is None:
            sys.stderr.write("MISS %s %s\n" % (tid, name))
            continue
        row = "%s%s|%s|%s|%s|%s" % (tid, suffix, c.get("token"), san(name),
                                    c.get("actorUrl") or parts[3], needle)
        out_lines.append(row)
    sys.stdout.write("\n".join(out_lines) + ("\n" if out_lines else ""))


if __name__ == "__main__":
    main()
