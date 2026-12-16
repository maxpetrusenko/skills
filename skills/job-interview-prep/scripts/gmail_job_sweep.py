#!/usr/bin/env python3
"""Sweep a job pipeline out of Gmail with the `gws` CLI.

Answers two questions in one run:
  1. what job mail arrived in the window (date, sender, subject, snippet)
  2. did he already answer each employer (per-domain `in:sent` check)

Usage:
  python3 gmail_job_sweep.py --days 60
  python3 gmail_job_sweep.py --days 45 --only terminal kforce e2
  python3 gmail_job_sweep.py --sent kforce.com silverxis.com
  python3 gmail_job_sweep.py --days 60 --json

Requires `gws` on PATH, authenticated for the main account.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys

QUERY_SETS = {
    "ats": (
        'icims OR greenhouse OR lever OR ashby OR workable OR smartrecruiters '
        'OR myworkday OR "your application" OR "thank you for applying"'
    ),
    "stage": (
        '"next steps" OR interview OR referral OR "offer letter" OR rate '
        'OR availability OR recruiter OR "status update"'
    ),
}

NOISE = (
    "newsletter", "substack", "medium.com", "alexfinn", "aisecret", "digitalocean",
    "langfuse", "nexo", "kucoin", "doordash", "appsumo", "alibabacloud", "braintrust",
)


def gws(args: list[str]) -> str:
    proc = subprocess.run(["gws", *args], capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError((proc.stderr or proc.stdout).strip()[:400] or "gws failed")
    return proc.stdout


def list_ids(query: str, limit: int) -> list[str]:
    out = gws([
        "gmail", "users", "messages", "list", "--params",
        json.dumps({"userId": "me", "q": query, "maxResults": limit}),
    ])
    try:
        return [m["id"] for m in json.loads(out).get("messages", [])]
    except json.JSONDecodeError:
        return []


def meta(mid: str) -> dict:
    raw = gws([
        "gmail", "users", "messages", "get", "--params",
        json.dumps({
            "userId": "me", "id": mid, "format": "metadata",
            "metadataHeaders": ["From", "Subject", "Date"],
        }),
    ])
    data = json.loads(raw)
    hdrs = {h["name"].lower(): h["value"] for h in data.get("payload", {}).get("headers", [])}
    return {
        "id": mid,
        "thread": data.get("threadId"),
        "date": hdrs.get("date", "")[:31],
        "from": hdrs.get("from", ""),
        "subject": hdrs.get("subject", ""),
        "snippet": (data.get("snippet") or "").replace("\n", " ")[:90],
    }


def domain_of(from_header: str) -> str:
    m = re.search(r"@([A-Za-z0-9.-]+)", from_header or "")
    return m.group(1).lower() if m else ""


def sweep_sent(domains: list[str], days: int, limit: int = 5) -> list[dict]:
    rows = []
    for dom in domains:
        ids = list_ids(f'in:sent ({dom}) newer_than:{days}d', limit)
        row = {"domain": dom, "sent": len(ids), "newest": ""}
        if ids:
            row["newest"] = meta(ids[0])["subject"][:70]
        rows.append(row)
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description="Sweep job mail and sent-state out of Gmail via gws.")
    ap.add_argument("--days", type=int, default=60)
    ap.add_argument("--only", nargs="*", default=[], help="employer/domain keywords to add as queries")
    ap.add_argument("--sent", nargs="*", default=[], help="domains to check in:sent for (default: senders found)")
    ap.add_argument("--limit", type=int, default=40, help="max ids per query")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if not shutil.which("gws"):
        print("gws not found on PATH — install/authenticate the google-workspace CLI first", file=sys.stderr)
        return 2

    seen: dict[str, dict] = {}
    queries = dict(QUERY_SETS)
    for kw in args.only:
        queries[f"keyword:{kw}"] = kw

    try:
        for name, q in queries.items():
            for mid in list_ids(f"({q}) newer_than:{args.days}d", args.limit):
                if mid in seen:
                    continue
                row = meta(mid)
                blob = (row["from"] + row["subject"]).lower()
                if any(n in blob for n in NOISE):
                    continue
                row["query"] = name
                seen[mid] = row
    except RuntimeError as exc:
        print(f"gws error: {exc}", file=sys.stderr)
        return 1

    days = args.days
    domains = args.sent or sorted({d for d in (domain_of(r["from"]) for r in seen.values()) if d})
    try:
        sent = sweep_sent(domains, days)
    except RuntimeError as exc:
        print(f"gws error on sent check: {exc}", file=sys.stderr)
        sent = []

    if args.json:
        print(json.dumps({"inbound": list(seen.values()), "sent": sent}, indent=2))
        return 0

    print(f"INBOUND ({len(seen)} messages, {days}d)\n")
    for row in sorted(seen.values(), key=lambda r: r["date"], reverse=True):
        print(f"  {row['date']:<32} {row['from'][:42]:<42} {row['subject'][:66]}")
        if row["snippet"]:
            print(f"  {'':<32} {row['snippet']}")

    print(f"\nSENT STATE ({len(domains)} senders checked)\n")
    for row in sent:
        mark = "yes" if row["sent"] else "NO"
        print(f"  {mark:<3} {row['domain']:<32} {row['sent']} sent   {row['newest']}")

    unanswered = [r["domain"] for r in sent if not r["sent"]]
    if unanswered:
        print("\nno sent mail found for: " + ", ".join(unanswered))
    return 0


if __name__ == "__main__":
    sys.exit(main())
