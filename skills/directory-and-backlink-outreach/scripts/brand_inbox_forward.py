#!/usr/bin/env python3
"""Forward brand-domain inbound mail into a real mailbox, and file it where it gets read.

Context: hello@tantrastudio.app and hello@miamicontactimprov.com receive through Resend's
receiving API (apex MX -> inbound-smtp.us-east-1.amazonaws.com). Nothing in that path
forwards anything, so mail arrives and then sits invisible until something reads it. This
script is that something: it pulls unseen inbound messages and re-sends each one, in full,
to a real inbox.

Two phases, because Gmail indexes a new message with a delay of roughly a minute:

  1. forward - Resend re-send, then poll the outbound row until `last_event` leaves
     sent/queued, so a forward is PROVEN delivered rather than assumed from the 200.
  2. file - land the copy in a tab that gets read. Gmail classifies these forwards into
     CATEGORY_FORUMS, which puts them in the Forums tab and effectively hides them. Matched
     by the RFC822 Message-ID Resend returns (a subject search is ambiguous - it also hits
     the original), then labelled CATEGORY_PERSONAL + IMPORTANT + "Brand Inbox" and stripped
     of CATEGORY_FORUMS/CATEGORY_UPDATES. Gmail filters are not available to this token
     (settings.basic is not granted) but messages.modify is, so the script files its own mail.
     A message that is not indexable yet stays on the pending list and is retried next tick.

State: ~/.hermes/state/business-inbox/forwarded.json - {"ids": [...], "pending_label": [...]}.
Separate from the watcher's seen.json on purpose: "announced to Max" and "copied into a
mailbox he reads" are different facts, and one file for both makes one path suppress the other.

Noise filter: messages we generated ourselves (app notifications, self-addressed inbound
tests) are skipped, or every tick re-forwards our own tooling chatter.

Cron: `brand-inbox-forward`, every 15m, no_agent. Silent when there is nothing to do.
"""

from __future__ import annotations

import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import business_inbox_watch as w  # noqa: E402

FORWARD_TO = os.environ.get("BRAND_INBOX_FORWARD_TO", "max.petrusenko@gmail.com")
STATE = pathlib.Path.home() / ".hermes/state/business-inbox/forwarded.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
BRAND_LABEL_NAME = "Brand Inbox"
STUCK_AFTER_MIN = 60

# Senders that are us: app-generated notifications and our own inbound test sends.
SELF_SENDERS = ("hello@tantrastudio.app", "hello@miamicontactimprov.com",
                "hello@maxpetrusenko.com", "studio@maxpetrusenko.com")
TEST_SUBJECT = re.compile(
    r"\btest\b|inbound (verify|loop|capability|path|watcher)|delivery proof|"
    r"post-verification|please verify this lands", re.I)

BANNER = (
    "Forwarded from the {to} brand inbox (Resend receiving API).\n"
    "Reply-To is set to the original sender so you can answer directly - note that a reply "
    "then comes FROM your personal Gmail and shows your real name to them. If the sender is a "
    "customer-facing Tantra contact, ask Hermes to reply from hello@tantrastudio.app instead, "
    "so the brand stays anonymous.\n"
    + "-" * 68 + "\n"
)


# ---------------------------------------------------------------- state

def load_state() -> dict:
    try:
        d = json.loads(STATE.read_text())
        d.setdefault("ids", [])
        d.setdefault("pending_label", [])
        return d
    except Exception:
        return {"ids": [], "pending_label": []}


def save_state(ids: set, pending_label: list) -> None:
    STATE.write_text(json.dumps({"ids": sorted(ids)[-2000:],
                                 "pending_label": pending_label[-200:]}, indent=1))


# ---------------------------------------------------------------- gmail filing

def _gws(*args: str) -> str:
    """Call the gws CLI and return raw stdout (it prints a keyring banner first)."""
    out = subprocess.run(["gws", *args], capture_output=True, text=True, timeout=90).stdout
    return out.split("\n", 1)[1] if out.startswith("Using") else out


def brand_label_id() -> str | None:
    """Resolve the label by NAME - label ids are per-account, never hardcode one."""
    try:
        for lab in json.loads(_gws("gmail", "users", "labels", "list",
                                   "--params", '{"userId":"me"}')).get("labels", []):
            if lab.get("name") == BRAND_LABEL_NAME:
                return lab["id"]
    except Exception:
        pass
    return None


def label_in_gmail(message_id: str, label_id: str | None) -> str:
    """One filing attempt. Returns labeled | not-indexed | ambiguous | no-gws."""
    if not shutil.which("gws") or not message_id:
        return "no-gws"
    add = ["CATEGORY_PERSONAL", "IMPORTANT"] + ([label_id] if label_id else [])
    try:
        hits = json.loads(_gws("gmail", "users", "messages", "list", "--params",
                               json.dumps({"userId": "me",
                                           "q": f"rfc822msgid:{message_id}"}))).get("messages", [])
    except Exception:
        return "not-indexed"
    if not hits:
        return "not-indexed"
    if len(hits) > 1:
        return "ambiguous"
    try:
        _gws("gmail", "users", "messages", "modify", "--params",
             json.dumps({"userId": "me", "id": hits[0]["id"]}), "--json",
             json.dumps({"addLabelIds": add,
                         "removeLabelIds": ["CATEGORY_FORUMS", "CATEGORY_UPDATES"]}))
        return "labeled"
    except Exception as e:
        return f"label-failed"


# ---------------------------------------------------------------- resend

def send(key: str, payload: dict) -> dict:
    req = urllib.request.Request(
        "https://api.resend.com/emails",
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                 "User-Agent": "Mozilla/5.0"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            return json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        return {"_error": f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:300]}"}
    except Exception as e:
        return {"_error": str(e)}


def delivered_status(key: str, email_id: str, tries: int = 6) -> tuple[str, str]:
    """Poll the outbound row until it leaves sent/queued, so a forward is PROVEN.

    Also returns the RFC822 Message-ID, which the file step needs to find the Gmail copy.
    It is NOT in the send response - POST /emails returns only {"id": ...} - so it has to be
    read back from the outbound row, and this is the row we are already polling.
    """
    for _ in range(tries):
        d = w.api(f"/emails/{email_id}", key) or {}
        ev = d.get("last_event")
        if ev and ev not in ("sent", "queued"):
            return ev, (d.get("message_id") or "")
        time.sleep(5)
    d = w.api(f"/emails/{email_id}", key) or {}
    return (d.get("last_event") or "unknown"), (d.get("message_id") or "")


def minutes_old(iso: str) -> float:
    try:
        t = datetime.fromisoformat(iso.replace(" ", "T"))
        if t.tzinfo is None:
            t = t.replace(tzinfo=timezone.utc)
        return (datetime.now(timezone.utc) - t).total_seconds() / 60
    except Exception:
        return 0.0


# ---------------------------------------------------------------- main

def main() -> int:
    key = w.resend_key()
    if not key:
        print("brand-inbox-forward: NO RESEND KEY - cannot read inbound (checked env, Doppler, .env.local)")
        return 0

    st = load_state()
    done, pending = set(st["ids"]), list(st["pending_label"])
    ids_before, pending_before = set(done), len(pending)

    listing = w.api("/emails/receiving?limit=100", key)
    if "_error" in listing:
        print(f"brand-inbox-forward: could not read the inbound inbox - {listing['_error']}")
        return 0

    msgs = [m for m in listing.get("data", [])
            if any(d in ",".join(m.get("to") or []) for d in w.DOMAINS)]

    queue = []
    for m in msgs:
        if m.get("id") in done:
            continue
        frm = (m.get("from") or "").lower()
        if any(s in frm for s in SELF_SENDERS) or TEST_SUBJECT.search(m.get("subject") or ""):
            done.add(m.get("id"))
            continue
        queue.append(m)

    lines = []
    for m in queue:
        mid = m.get("id")
        to_addr = ",".join(m.get("to") or [])
        subject = m.get("subject") or "(no subject)"
        r = send(key, {
            "from": "Brand Inbox <hello@tantrastudio.app>",
            "to": [FORWARD_TO],
            "reply_to": m.get("from") or FORWARD_TO,
            "subject": f"[{to_addr}] {subject}"[:200],
            "text": (BANNER.format(to=to_addr)
                     + f"From:    {m.get('from', '')}\n"
                     + f"To:      {to_addr}\n"
                     + f"Date:    {m.get('created_at', '')}\n"
                     + f"Subject: {subject}\n"
                     + "-" * 68 + "\n\n"
                     + w.body_of(mid, key)),
        })
        if "_error" in r:
            lines.append(f"FAILED   {m.get('from', '')[:36]} | {subject[:52]} | {r['_error'][:110]}")
            continue
        status, rfc_id = delivered_status(key, r.get("id", ""))
        lines.append(f"{status.upper():9}{m.get('from', '')[:34]} | {subject[:52]}")
        done.add(mid)
        if rfc_id:
            pending.append({"message_id": rfc_id, "subject": subject,
                            "at": datetime.now(timezone.utc).isoformat()})
        # Persist per message, not once at the end: a crash after the sends but before the
        # final save re-sends the whole batch next tick. That happened once and produced
        # seven duplicate pairs in the target mailbox.
        save_state(done, pending)

    # Filing pass - also retries anything Gmail had not indexed on an earlier tick.
    label_id = brand_label_id()
    still_pending, filed = [], 0
    for e in pending:
        res = label_in_gmail(e.get("message_id", ""), label_id)
        if res == "labeled":
            filed += 1
        else:
            e["last_attempt"] = res
            still_pending.append(e)

    save_state(done, still_pending)
    forwarded = len(done) - len(ids_before)
    if not lines and not filed and not (queue or pending_before != len(still_pending)):
        stuck = [e for e in still_pending if minutes_old(e.get("at", "")) > STUCK_AFTER_MIN]
        if stuck:
            print(f"brand-inbox-forward: {len(stuck)} forwarded message(s) could not be filed "
                  f"into Gmail (still only in the Forums tab): "
                  + "; ".join(e.get('subject', '')[:50] for e in stuck[:5]))
            return 0
        return 0  # nothing to do - stay silent

    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    print(f"brand-inbox-forward {stamp}: {forwarded} forwarded, {filed} filed -> {FORWARD_TO}")
    if lines:
        print("\n".join(lines))
    if still_pending:
        print(f"  awaiting Gmail indexing (retried next tick): "
              + "; ".join(f"{e.get('subject','')[:40]} [{e.get('last_attempt')}]"
                          for e in still_pending[:5]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
