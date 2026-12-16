#!/usr/bin/env python3
"""Scan agent transcript layers for a term, newest last.

Answers "did an agent draft/send/approve something about <term>" when the message
never reached a WhatsApp/Telegram store. Read-only; prints snippets, never secrets.

Usage:
    scan-agent-transcripts.py <term> [--days N] [--max-snippet N] [--roots DIR[,DIR...]]

Defaults: --days 30, roots ~/.claude/projects, ~/.codex, ~/.hermes/cache/delegation.
Walked files are filtered by MTIME first, so a shallow window stays fast on the
large transcript trees (~/.claude/projects holds thousands of jsonl files).
"""
import argparse
import json
import os
import sys
import time

DEFAULT_ROOTS = [
    "~/.claude/projects",
    "~/.codex",
    "~/.hermes/cache/delegation",
]


def text_of(record):
    """Pull the human-readable text out of a transcript record, whatever shape it has."""
    msg = record.get("message") or record
    content = msg.get("content") if isinstance(msg, dict) else None
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict):
                parts.append(item.get("text") or item.get("content") or "")
            elif isinstance(item, str):
                parts.append(item)
        return " ".join(p for p in parts if isinstance(p, str))
    if isinstance(content, str):
        return content
    for key in ("text", "output", "summary", "result"):
        if isinstance(msg, dict) and isinstance(msg.get(key), str):
            return msg[key]
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("term")
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--max-snippet", type=int, default=600)
    ap.add_argument("--roots", default=",".join(DEFAULT_ROOTS))
    args = ap.parse_args()

    term = args.term.lower()
    cutoff = time.time() - args.days * 86400
    rows = []
    scanned = 0

    for root in [os.path.expanduser(r) for r in args.roots.split(",") if r.strip()]:
        if not os.path.isdir(root):
            continue
        for dirpath, _dirs, files in os.walk(root):
            for name in files:
                if not name.endswith((".jsonl", ".json", ".txt", ".md")):
                    continue
                path = os.path.join(dirpath, name)
                try:
                    if os.path.getmtime(path) < cutoff:
                        continue
                    handle = open(path, encoding="utf-8", errors="ignore")
                except OSError:
                    continue
                scanned += 1
                with handle:
                    for line in handle:
                        if term not in line.lower():
                            continue
                        record = None
                        try:
                            record = json.loads(line)
                        except Exception:
                            pass
                        if isinstance(record, dict):
                            body = text_of(record)
                            role = (
                                (record.get("message") or {}).get("role")
                                if isinstance(record.get("message"), dict)
                                else None
                            ) or record.get("type") or "?"
                            ts = record.get("timestamp") or record.get("ts") or ""
                        else:
                            body, role, ts = line, "raw", ""
                        if term not in (body or "").lower():
                            continue
                        snippet = " ".join((body or "").split())[: args.max_snippet]
                        rows.append((str(ts), str(role), path, snippet))

    rows.sort()
    print(f"scanned {scanned} files in the last {args.days} days; {len(rows)} matching records")
    if not rows:
        print(
            "zero hits — widen --days before concluding the term never appears; "
            "also try the identifier's variants (handle, phone, lowercase form)"
        )
    for ts, role, path, snippet in rows:
        print(f"\n--- {ts} [{role}] {path}")
        print(f"    {snippet}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
