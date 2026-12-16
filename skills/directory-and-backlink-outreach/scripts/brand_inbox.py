"""Read the brand-domain inboxes (one address per DOMAINS entry in business_inbox_watch.py).

Why this exists: a brand address has NO mailbox behind it. Inbound routes through Resend
receiving (apex MX -> inbound-smtp.us-east-1.amazonaws.com) and the message then sits in the
Resend API until something reads it. "I didn't get an email" therefore means nothing forwards,
not that delivery failed. The scheduled watcher (business_inbox_watch.py / cron
`business-inbox-watch`) is a NOTIFIER, not an inbox browser: it dedupes against seen.json and
prints nothing when there is no NEW mail, so it can never answer "where is my email".

Install: lives in ~/.hermes/scripts/ next to business_inbox_watch.py (which owns the key
resolution and the DOMAINS list). Reuses that module deliberately - the Doppler CLI itself
fails on this host (TLS hijack on api.doppler.com) and the local-token API path is the one
that validates.

Usage:
  brand_inbox.py                    list newest 25 messages (every brand domain)
  brand_inbox.py --domain tantra    filter by substring of the To: address
  brand_inbox.py --read <id>        print one full message body
  brand_inbox.py --new              only messages not in the watcher's seen.json
  brand_inbox.py --action           only messages whose SUBJECT matches ACTION words

  --action matches the subject only; a real action item can hide behind a bland subject, so
  read --read <id> before dismissing a message.
"""

from __future__ import annotations

import argparse
import pathlib
import sys

for _p in (pathlib.Path(__file__).resolve().parent,
           pathlib.Path.home() / ".hermes/scripts"):
    if (_p / "business_inbox_watch.py").exists() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import business_inbox_watch as w  # noqa: E402


def listing(key: str) -> list[dict]:
    d = w.api("/emails/receiving?limit=100", key)
    if "_error" in d:
        raise SystemExit(f"could not read the inbox: {d['_error']}")
    msgs = d.get("data", [])
    return [m for m in msgs if any(dom in ",".join(m.get("to") or []) for dom in w.DOMAINS)]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain", default=None, help="substring of the To: address")
    ap.add_argument("--read", default=None, metavar="ID", help="print one full message")
    ap.add_argument("--new", action="store_true", help="only unseen messages")
    ap.add_argument("--action", action="store_true", help="only ACTION-word subjects")
    ap.add_argument("--limit", type=int, default=25)
    a = ap.parse_args()

    key = w.resend_key()
    if not key:
        raise SystemExit("NO RESEND KEY (checked env, Doppler, .env.local) - inbox unreadable")

    if a.read:
        print(w.body_of(a.read, key))
        return 0

    msgs = listing(key)
    if a.domain:
        msgs = [m for m in msgs if a.domain in ",".join(m.get("to") or [])]
    if a.new:
        seen = w.load_seen()
        msgs = [m for m in msgs if m.get("id") not in seen]
    if a.action:
        msgs = [m for m in msgs
                if any(word in ((m.get("subject") or "")).lower() for word in w.ACTION_WORDS)]

    print(f"{len(msgs)} message(s)")
    for m in msgs[: a.limit]:
        to = ",".join(m.get("to") or [])
        subj = (m.get("subject") or "(no subject)")[:95]
        print(f"- {m.get('created_at', '')} | {to} | {m.get('from', '')[:55]} | {subj}")
        print(f"    id={m.get('id', '')}")
    if len(msgs) > a.limit:
        print(f"...and {len(msgs) - a.limit} more (raise --limit)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
