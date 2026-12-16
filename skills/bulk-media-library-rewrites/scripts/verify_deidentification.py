#!/usr/bin/env python3
"""Verify that a library's metadata no longer carries real names.

Derives the person list from the SOURCE tree by grammatical position, then scans the
SHIPPED tree's text fields, path fields and directory names for survivors. A check whose
name list comes from the replacement map is circular and will report zero survivors over
live residue; this one re-derives instead.

Usage:
    verify_deidentification.py --source SRC --shipped OUT [--map MAP.tsv] [--dirmap DIRMAP.tsv]

SRC   originals tree, holding <module>/<program>/metadata.json
OUT   shipped tree, holding metadata.json plus a _meta/_index.jsonl ledger
Exit status is 1 if anything survives, 0 if clean. Read-only.
"""
import argparse
import collections
import json
import os
import re
import sys

# the cue words a person name follows or precedes, including misspellings seen in real corpora
AFTER = ["by", "with", "featuring", "model", "models", "mode", "and", "from"]
BEFORE = ["teaches", "teach", "discusses", "shares", "demonstrates", "explains",
          "shows", "guides", "walks", "covering", "presents"]

WORD = r"[A-Z\u00c0-\u024f][\w\u00c0-\u024f'\u2019-]*(?:\s+[A-Z\u00c0-\u024f][\w\u00c0-\u024f'\u2019-]*)?"


def load_rows(tree):
    rows = []
    for dirpath, _dirs, files in os.walk(tree):
        if "metadata.json" not in files:
            continue
        try:
            with open(os.path.join(dirpath, "metadata.json")) as fh:
                data = json.load(fh)
        except (OSError, ValueError):
            continue
        for row in data if isinstance(data, list) else [data]:
            if isinstance(row, dict):
                row.setdefault("__dir", os.path.relpath(dirpath, tree))
                rows.append(row)
    return rows


def derive_names(rows):
    """Person-like tokens in the SOURCE, by grammatical position. No map is consulted."""
    counts = collections.Counter()
    for row in rows:
        for field in ("title", "title_clean", "program_title", "program_description",
                      "description", "human_title"):
            text = row.get(field)
            if not isinstance(text, str):
                continue
            for cue in AFTER:
                for m in re.finditer(r"(?i)\b" + cue + r"\s+(" + WORD + r")', text):
                    counts[m.group(1).strip("'\u2019")] += 1
            for cue in BEFORE:
                for m in re.finditer(r"(" + WORD + r")\s+(?i:" + cue + r")\b", text):
                    counts[m.group(1).strip("'\u2019")] += 1
            for m in re.finditer(r"(" + WORD + r")['\u2019]s\b", text):
                counts[m.group(1)] += 1
    return counts


def map_names(path):
    names = set()
    if not path or not os.path.exists(path):
        return names
    with open(path) as fh:
        for line in fh:
            if line.startswith("#") or "\t" not in line:
                continue
            left = line.split("\t", 1)[0].strip()
            if left:
                names.add(left)
    return names


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True)
    ap.add_argument("--shipped", required=True)
    ap.add_argument("--map")
    ap.add_argument("--dirmap")
    ap.add_argument("--text-fields", default="title,title_clean,program_title,program_description,description,human_title,author")
    ap.add_argument("--path-fields", default="module,program,local_rel,local_path,local_path_aligned")
    args = ap.parse_args()

    src = load_rows(args.source)
    out = load_rows(args.shipped)
    ledger_path = os.path.join(args.shipped, "_meta", "_index.jsonl")
    ledger = []
    if os.path.exists(ledger_path):
        with open(ledger_path) as fh:
            ledger = [json.loads(l) for l in fh if l.strip()]
    corpus = out + ledger

    derived = derive_names(src)
    known = map_names(args.map)
    mine = {n for n, c in derived.items() if c >= 2}
    unknown = sorted(n for n in mine if n.lower() not in {k.lower() for k in known})

    print(f"source rows {len(src)}  shipped rows {len(out)}  ledger rows {len(ledger)}")
    print(f"names derived from source: {len(mine)}  in map: {len(known)}  NOT in map: {len(unknown)}")
    for name in unknown:
        print(f"  !! unmapped person: {name}  ({derived[name]} mentions)")

    rx = {n: re.compile(r"(?<![A-Za-z0-9])" + re.escape(n) + r"(?![A-Za-z0-9])", re.I)
          for n in sorted(mine | known, key=len, reverse=True)}

    fail = []

    print("\n-- text fields (must be 0) --")
    text_fields = args.text_fields.split(",")
    hits = collections.Counter()
    examples = {}
    for name, pattern in rx.items():
        for row in corpus:
            for field in text_fields:
                value = row.get(field)
                if isinstance(value, str) and pattern.search(value):
                    hits[name] += 1
                    examples.setdefault(name, (row.get("__dir"), field, value[:160]))
    for name, count in hits.most_common():
        print(f"  !! {name}: {count} rows   e.g. {examples[name]}")
    print(f"  survivors: {sum(hits.values())}")
    if hits:
        fail.append(f"text survivors: {dict(hits)}")

    print("\n-- path fields (must be 0) --")
    path_fields = args.path_fields.split(",")
    phits = collections.Counter()
    for name, pattern in rx.items():
        for row in corpus:
            for field in path_fields:
                value = row.get(field)
                if isinstance(value, str) and pattern.search(value):
                    phits[name] += 1
    for name, count in phits.most_common():
        print(f"  !! {name}: {count} rows")
    print(f"  survivors: {sum(phits.values())}")
    if phits:
        fail.append(f"path survivors: {dict(phits)}")

    print("\n-- program directories on disk (must be 0) --")
    dirs = sorted({str(r.get("module") or "") + "/" + str(r.get("program") or "")
                   for r in ledger if r.get("program")})
    bad = [(d, n) for d in dirs for n, pattern in rx.items() if pattern.search(d)]
    for directory, name in bad:
        print(f"  !! {directory}  ({name})")
    print(f"  {len(dirs)} dirs checked, {len(bad)} name-bearing")
    if bad:
        fail.append(f"name-bearing dirs: {[d for d, _ in bad]}")

    print("\n-- file count reconciliation (source vs shipped) --")
    def count_mp4(root):
        return sum(1 for _dp, _dn, fs in os.walk(root) for f in fs if f.lower().endswith(".mp4"))
    n_src, n_out = count_mp4(args.source), count_mp4(args.shipped)
    print(f"  source {n_src} mp4   shipped {n_out} mp4   delta {n_src - n_out}")
    if n_src != n_out:
        fail.append(f"mp4 delta {n_src - n_out}: a matching index hides a dropped file")

    print("\n-- RESULT --")
    if fail:
        print("FAILED")
        for item in fail:
            print(f"  - {item}")
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
