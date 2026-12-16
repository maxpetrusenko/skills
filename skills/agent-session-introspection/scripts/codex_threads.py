#!/usr/bin/env python3
"""Summarize Codex thread history from ~/.codex/sessions rollout JSONL files.

Usage:
  python3 codex_threads.py                # all sessions under ~/.codex/sessions
  python3 codex_threads.py --since 2026-08-01
  python3 codex_threads.py --grep bali    # only threads mentioning keyword
  python3 codex_threads.py --latest 10    # N most recent threads

Reads ~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl (one JSON object per line).
Prints per thread: timestamp, cwd/source, first real user message (topic), last message.
"""
import argparse
import glob
import json
import os
import re
import sys

def extract_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(c.get("text", "") for c in content if isinstance(c, dict))
    return ""

def parse_rollout(path):
    meta = {"cwd": "?", "source": "?"}
    msgs = []
    try:
        with open(path) as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    j = json.loads(line)
                except Exception:
                    continue
                p = j.get("payload", {})
                if not isinstance(p, dict):
                    continue
                t = p.get("type")
                if t == "session_meta":
                    meta["cwd"] = p.get("cwd", "?")
                    meta["source"] = p.get("source", "?")
                elif t in ("chat_message", "user_message", "agent_message"):
                    txt = extract_text(p.get("content", "")).strip()
                    if txt:
                        msgs.append((p.get("role", ""), txt))
    except Exception as e:
        return None, f"ERR {e}"
    return (meta, msgs), None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", help="only files newer than YYYY-MM-DD")
    ap.add_argument("--grep", help="only threads whose messages contain keyword (case-insensitive)")
    ap.add_argument("--latest", type=int, help="only the N most recent threads")
    args = ap.parse_args()

    base = os.path.expanduser("~/.codex/sessions")
    paths = sorted(glob.glob(os.path.join(base, "*", "*", "*", "rollout-*.jsonl")) +
                   glob.glob(os.path.join(base, "*", "*", "rollout-*.jsonl")))
    if args.since:
        paths = [p for p in paths if os.path.basename(p)[8:18] >= args.since]
    if args.latest:
        paths = paths[-args.latest:]

    results = []
    for path in paths:
        data, err = parse_rollout(path)
        if err or not data:
            continue
        (meta, msgs), _ = data, None
        if not msgs:
            continue
        topic = next((t for r, t in msgs if r == "user"), "(none)")
        # skip desktop bootstrap boilerplate
        if topic.startswith("<recommended_plugins>") or topic.startswith("<app-context"):
            topic = next((t for r, t in msgs if r == "user" and not t.startswith("<")), "(none)")
        blob = " ".join(t.lower() for _, t in msgs)
        if args.grep and args.grep.lower() not in blob:
            continue
        results.append((path, meta, topic, msgs[-1][1]))

    for path, meta, topic, last in results:
        print(f"{'='*70}\n{os.path.basename(path)[8:60]} src={meta['source']} cwd={meta['cwd']}")
        print(f"  TOPIC: {topic[:280]}")
        print(f"  LAST:  {last[:200]}")

if __name__ == "__main__":
    main()
