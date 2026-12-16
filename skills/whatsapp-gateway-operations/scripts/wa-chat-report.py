#!/usr/bin/env python3
"""Conversation report for a wacli store — read-only, no messages sent.

Usage: python3 wa-chat-report.py [db] [window_days]
  db          default ~/.wacli/wacli.db on the gateway host
  window_days default 7

Prints each chat active in the window with last-activity time, contact name,
and inbound/outbound balance. Look for: inbound > outbound (unhandled lead),
huge outbound/inbound ratios (long threads worth a transcript check).

NOTE: ts column is Unix UTC. Loop log timestamps are LOCAL (EDT on the mini) —
align before correlating with wa-cli-loop.log (see SKILL.md live-audit notes).
"""
import sqlite3
import datetime
import os
import sys

DB = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else "~/.wacli/wacli.db")
DAYS = float(sys.argv[2]) if len(sys.argv) > 2 else 7.0

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
now = datetime.datetime.now(datetime.timezone.utc).timestamp()
cut = int(now - DAYS * 86400)

rows = db.execute(
    """SELECT chat_jid, chat_name,
              MAX(ts) as last_ts,
              SUM(CASE WHEN from_me=0 THEN 1 ELSE 0 END) as inbound,
              SUM(CASE WHEN from_me=1 THEN 1 ELSE 0 END) as outbound
       FROM messages WHERE ts > ?
       GROUP BY chat_jid ORDER BY last_ts DESC""",
    (cut,),
).fetchall()
print(f"chats active in {DAYS:g}d: {len(rows)}")
for r in rows:
    last = datetime.datetime.fromtimestamp(r["last_ts"], datetime.timezone.utc).strftime("%m-%d %H:%M")
    name = (r["chat_name"] or "")[:18]
    flag = ""
    if r["inbound"] and r["outbound"] is None:
        flag = "  <-- NO REPLY EVER"
    elif r["inbound"] and r["outbound"] == 0:
        flag = "  <-- inbound, zero outbound"
    elif r["outbound"] and r["inbound"] == 0:
        flag = "  <-- outbound only (own number / broadcast?)"
    print(f'{r["chat_jid"][:24]:24s} | {name:18s} | last {last} | in {r["inbound"]} out {r["outbound"]}{flag}')
