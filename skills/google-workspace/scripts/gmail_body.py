#!/usr/bin/env python3
"""Print the readable body of one Gmail message via gws.

Usage:
    python3 gmail_body.py <message-id> [--max-chars N] [--html]

Why this exists: the message walk is the same every time and easy to get subtly wrong.
`format=full` bodies can carry a zero-length text/plain part while the real text sits in
text/html, and gws prints a keyring banner before its JSON. This handles both, plus the
agent-vault MITM CA that gws needs on Max's Mac, so a body read is one command.
"""
import base64
import json
import os
import re
import subprocess
import sys


def _env():
    env = dict(os.environ)
    ca = os.path.expanduser("~/.agent-vault/mitm-ca.pem")
    if os.path.exists(ca):
        env.setdefault("SSL_CERT_FILE", ca)
        env.setdefault("SSL_CERT_DIR", os.path.expanduser("~/.agent-vault"))
    return env


def _json_from(stdout):
    """gws can print `Using keyring backend: ...` before the payload."""
    for opener in ("{", "["):
        i = stdout.find(opener)
        if i >= 0:
            return json.loads(stdout[i:])
    raise SystemExit(f"no JSON in gws output: {stdout[:300]!r}")


def _clean(text):
    text = re.sub(r"<style.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<script.*?</script>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
    text = re.sub(r"</p>", "\n", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = text.replace("&nbsp;", " ").replace("&amp;", "&").replace("&quot;", '"')
    text = text.replace("&#39;", "'").replace("&lt;", "<").replace("&gt;", ">")
    text = re.sub(r"[ \t\r]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    mid = sys.argv[1]
    max_chars = 6000
    if "--max-chars" in sys.argv:
        max_chars = int(sys.argv[sys.argv.index("--max-chars") + 1])

    params = json.dumps({"userId": "me", "id": mid, "format": "full"})
    proc = subprocess.run(
        ["gws", "gmail", "users", "messages", "get", "--params", params],
        capture_output=True, text=True, env=_env(), timeout=120,
    )
    msg = _json_from(proc.stdout)

    headers = {
        h.get("name", "").lower(): h.get("value", "")
        for h in msg.get("payload", {}).get("headers", []) or []
    }

    plain, html = [], []

    def walk(part):
        if not isinstance(part, dict):
            return
        mime = part.get("mimeType", "")
        data = (part.get("body") or {}).get("data")
        if data:
            decoded = base64.urlsafe_b64decode(data + "==").decode("utf-8", "ignore")
            if mime == "text/plain":
                plain.append(decoded)
            elif mime == "text/html":
                html.append(decoded)
        for child in part.get("parts", []) or []:
            walk(child)

    walk(msg.get("payload", {}))

    body = "\n".join(plain).strip()
    if len(body) < 40:  # zero-length text/plain is common on template mail
        body = _clean("\n".join(html))
    else:
        body = _clean(body)

    print(f"Subject: {headers.get('subject', '')}")
    print(f"From:    {headers.get('from', '')}")
    print(f"Date:    {headers.get('date', '')}")
    print("-" * 60)
    print(body[:max_chars])


if __name__ == "__main__":
    main()
