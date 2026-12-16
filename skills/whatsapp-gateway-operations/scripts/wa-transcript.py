#!/usr/bin/env python3
"""Transcript dump for wacli chats — read-only, no messages sent.

Usage: python3 wa-transcript.py [db] <chat-jid...>
  db (optional, first arg if it exists / ends in .db) default ~/.wacli/wacli.db
  chat JIDs from wa-chat-report.py output; without JIDs, dumps every chat
  active in the last 72h.

Prints chronological last-10 per chat with AGENT/CLIENT markers. Spot-check:
rapid AGENT replies (burst spam), repeated identical scripted replies
(LLM misroute), "voice note couldn't make it out" nudges (audio lane), old
gateway artifacts (Hermes "📬 No home channel" rows = historical noise).
"""
import sqlite3
import datetime
import os
import sys

args = sys.argv[1:]
DB = os.path.expanduser("~/.wacli/wacli.db")
if args and (args[0].endswith(".db") or os.path.exists(args[0])):
    DB = args.pop(0)

chats = args

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row


def ts_str(t):
    return datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime("%m-%d %H:%M")


if not chats:
    cut = int(datetime.datetime.now(datetime.timezone.utc).timestamp() - 72 * 3600)
    rows = db.execute(
        "SELECT DISTINCT chat_jid FROM messages WHERE ts > ? ORDER BY ts DESC", (cut,)
    ).fetchall()
    chats = [r["chat_jid"] for r in rows]

for chat in chats:
    msgs = db.execute(
        "SELECT ts, from_me, text, msg_id FROM messages WHERE chat_jid=? ORDER BY ts DESC LIMIT 10",
        (chat,),
    ).fetchall()
    if not msgs:
        print(f"\n### {chat}: no messages")
        continue
    name = db.execute("SELECT chat_name FROM messages WHERE chat_jid=? LIMIT 1", (chat,)).fetchone()
    print(f"\n### {chat} ({name['chat_name'] if name else ''})")
    for m in reversed(msgs):
        who = "AGENT" if m["from_me"] else "CLIENT"
        txt = (m["text"] or "").replace("\n", " ")[:110]
        print(f"  {ts_str(m['ts'])} {who:6s} {txt}")
