#!/usr/bin/env python3
"""Audit a Hermes delegated lane: budget-bound, or cycling?

Read-only. Merges the two sources that disagree with each other:

  ~/.hermes/state.db                                authoritative per-task outcome
  ~/.hermes/cache/delegation/live/<id>/task-<n>.log  per-tool-call detail

The transcript's `final |` line truncates the summary and clips tool results with
`(+N chars)`; the DB holds the full text plus api_calls / duration_seconds /
exit_reason / truncated / tokens. The transcript is what tells you whether the lane
was doing distinct work (many distinct patches, few repeats) or looping (the same
failing invocation over and over).

Usage:
  python3 lane-audit.py                    recent lanes, newest first
  python3 lane-audit.py deleg_abc123       full audit of one lane
"""

import collections
import datetime
import glob
import json
import os
import re
import sqlite3
import sys

HOME = os.path.expanduser("~")
DB = os.path.join(HOME, ".hermes", "state.db")
LIVE = os.path.join(HOME, ".hermes", "cache", "delegation", "live")


def stamp(epoch):
    if not epoch:
        return "-"
    return datetime.datetime.fromtimestamp(epoch).strftime("%m-%d %H:%M:%S")


def connect():
    return sqlite3.connect("file:%s?mode=ro" % DB, uri=True)


def list_lanes(limit=20):
    con = connect()
    rows = con.execute(
        "SELECT delegation_id, state, dispatched_at, completed_at, length(result_json) "
        "FROM async_delegations ORDER BY dispatched_at DESC LIMIT ?", (limit,)).fetchall()
    con.close()
    print("%-16s %-10s %-14s %-14s %s" % ("delegation", "state", "dispatched", "completed", "result_json"))
    for did, state, dispatched, completed, size in rows:
        print("%-16s %-10s %-14s %-14s %s" % (did, state, stamp(dispatched), stamp(completed), size or 0))


def load_result(did):
    con = connect()
    row = con.execute(
        "SELECT result_json FROM async_delegations WHERE delegation_id=?", (did,)).fetchone()
    con.close()
    if not row or not row[0]:
        return []
    try:
        return json.loads(row[0]).get("results", [])
    except ValueError:
        return []


def parse_log(path):
    """Split a lane transcript into its tool / result / prose lines."""
    tools, results = [], []
    pattern = re.compile(r"^(\d\d:\d\d:\d\d) (tool|result|think|assistant)\s+\| (?:-> )?(.*)$")
    with open(path, errors="replace") as fh:
        for line in fh:
            m = pattern.match(line.rstrip("\n"))
            if not m:
                continue
            clock, kind, body = m.groups()
            if kind == "tool":
                tools.append((clock, body))
            elif kind == "result":
                results.append((clock, body))
    return tools, results


def signature(body):
    """Collapse a tool call to a comparable signature, stable across payload edits."""
    if body.startswith("terminal("):
        cmd = re.sub(r"\+ \d+ commands?\)?$", "", body[len("terminal("):].rstrip(")"))
        cmd = re.sub(r'"[^"]{30,}"', '"..."', cmd)
        cmd = re.sub(r"'[^']{30,}'", "'...'", cmd)
        return cmd.strip()[:70]
    if body.startswith("patch("):
        return "PATCH " + os.path.basename(body[len("patch("):].rstrip(")").strip())
    if body.startswith("read_file("):
        return "READ " + body[len("read_file("):].rstrip(")")[:50]
    return body[:60]


def audit_log(path, label):
    tools, results = parse_log(path)
    if not tools:
        print("  %s: no tool calls recorded" % label)
        return
    sigs = [signature(body) for _clock, body in tools]
    kinds = collections.Counter(sig.split()[0] for sig in sigs)
    repeats = [(sig, n) for sig, n in collections.Counter(sigs).items() if n > 1]
    no_change = sum(1 for _c, r in results if '"no_change": true' in r)
    errors = sum(1 for _c, r in results if "ERROR" in r[:40])

    print("  %s: tools=%d results=%d first=%s last=%s"
          % (label, len(tools), len(results), tools[0][0], tools[-1][0]))
    print("    kinds: " + ", ".join("%s=%d" % (k, v) for k, v in kinds.most_common(8)))
    print("    no_change patches=%d  tool errors=%d  repeated signatures=%d"
          % (no_change, errors, len(repeats)))
    for sig, n in sorted(repeats, key=lambda pair: -pair[1])[:6]:
        print("      x%-3d %s" % (n, sig))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        list_lanes()
        print("\npass a delegation_id for the full audit")
        return 0
    did = args[0]
    results = load_result(did)
    for entry in results:
        print("== %s task %s status=%s exit_reason=%s"
              % (did, entry.get("task_index"), entry.get("status"), entry.get("exit_reason")))
        print("   api_calls=%s duration=%ss truncated=%s model=%s"
              % (entry.get("api_calls"), entry.get("duration_seconds"),
                 entry.get("truncated"), entry.get("model")))
        tokens = entry.get("tokens") or {}
        print("   tokens in=%s out=%s" % (tokens.get("input"), tokens.get("output")))
        summary = entry.get("summary") or ""
        print("   summary tail:")
        print("     " + summary[-1200:].replace("\n", "\n     "))
    logs = sorted(glob.glob(os.path.join(LIVE, did, "task-*.log")))
    for log in logs:
        audit_log(log, os.path.basename(log))
    if not results and not logs:
        print("no such lane: %s" % did)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
