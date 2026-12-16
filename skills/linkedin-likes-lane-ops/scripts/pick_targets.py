#!/usr/bin/env python3
"""Build targets.tsv (id|token|name|url|needle) for the LinkedIn likes lane.

Reads candidates.jsonl produced by filter_cards.py (unliked + topical + not
in likes.jsonl skip list), keeps the first MAX_N rows, and assigns ids.

usage: python3 pick_targets.py <candidates.jsonl> <targets.tsv> [MAX_N]
"""
import json
import re
import sys

MAX_N_DEFAULT = 17

def san(s):
    s = re.sub(r"[^\x20-\x7E]", " ", s or "")
    return re.sub(r"\s+", " ", s).strip()

def main():
    cand_path = sys.argv[1]
    out_path = sys.argv[2]
    max_n = int(sys.argv[3]) if len(sys.argv) > 3 else MAX_N_DEFAULT
    rows = []
    with open(cand_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except ValueError:
                continue
    # de-dup by token
    seen = set()
    picks = []
    for r in rows:
        tok = r.get("token") or ""
        if not tok or tok in seen:
            continue
        seen.add(tok)
        if not (r.get("unliked") and r.get("topical") and not r.get("skip")):
            continue
        if not r.get("actorUrl"):
            continue
        picks.append(r)
        if len(picks) >= max_n:
            break
    with open(out_path, "w", encoding="utf-8") as out:
        for i, r in enumerate(picks, 1):
            tid = f"r2-{i:02d}"
            tok = r["token"]
            name = san(r.get("actor") or "")
            url = r["actorUrl"]
            needle = san(r.get("text") or "")
            out.write(f"{tid}|{tok}|{name}|{url}|{needle}\n")
    print(f"PICKED {len(picks)} / cap {max_n} (from {len(rows)} candidates)")

if __name__ == "__main__":
    main()
