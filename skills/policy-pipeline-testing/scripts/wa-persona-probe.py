#!/usr/bin/env python3
"""Probe the LIVE wa-*-loop.sh persona/payload builder.

Why this exists: a harness that rebuilds a prompt in its own words tests the
harness. This extracts the REAL python heredoc out of the deployed loop script
and executes it, so the payload it prints is the payload that ships. Use it to
prove the assembled prompt actually contains the facts the lane must not deny
(see the SKILL.md pitfall on a sliced policy context).

Usage (on the host that runs the loop, e.g. the mini):
    python3 wa-persona-probe.py                 # build payloads, report presence
    WA_PROBE_SEND=1 python3 wa-persona-probe.py # also call the API, print drafts

Never prints the API key. Read-only: it writes only a temp payload file.
Run it after ANY change to the persona file, the appended context docs, or the
loop script, BEFORE the next customer gets a reply.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

SCRIPT = os.path.expanduser("~/.hermes/scripts/wa-cli-loop.sh")
ENV = os.path.expanduser("~/.hermes/.env")

# Fixture messages: one per guardrail. A bogus jid simply yields no history.
CASES = [
    ("en", "5513981243055@s.whatsapp.net",
     "Can I see how the course looks like before buying it?"),
    ("en", "5513981243055@s.whatsapp.net",
     "I'm interested in the tantra course. Lingam and yoni techniques"),
    ("pt", "5511999999999@s.whatsapp.net",
     "Oi, quanto custa o curso online de tantra?"),
    ("en", "15550001111@s.whatsapp.net",
     "How much for a session in Ubud? And how many shibari lessons are there?"),
]

# Strings that must be present in the assembled system prompt.
MUST_HAVE = ["Tantra Online Course", "$49", "$300", "NEVER quote", "Never say"]


def extract_builder():
    """Pull the payload-builder heredoc out of the deployed script."""
    lines = open(SCRIPT).read().splitlines()
    start = None
    for i, line in enumerate(lines):
        if line.strip().startswith('python3 - "$TMP"'):
            start = i + 1
            break
    if start is None:
        sys.exit("could not find the payload-builder heredoc in " + SCRIPT)
    for j in range(start, len(lines)):
        if lines[j].strip() == "PY":
            return "\n".join(lines[start:j])
    sys.exit("unterminated heredoc in " + SCRIPT + " (did the PY marker change?)")


def api_key():
    for line in open(ENV):
        m = re.match(r"^DEEPSEEK_API_KEY=(.+)$", line.strip())
        if m:
            return m.group(1).strip().strip('"')
    sys.exit("no DEEPSEEK_API_KEY in " + ENV)


def send(payload):
    r = subprocess.run(
        ["curl", "-s", "-m", "60", "https://api.deepseek.com/chat/completions",
         "-H", "Content-Type: application/json",
         "-H", "Authorization: Bearer " + api_key(),
         "-d", json.dumps(payload)],
        capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
        ch = d["choices"][0]
        u = d.get("usage", {})
        print("   DRAFT:", ch["message"]["content"].replace("\n", " "))
        print("   finish_reason:", ch.get("finish_reason"))
        print("   usage: prompt=%s hit=%s miss=%s out=%s" % (
            u.get("prompt_tokens"), u.get("prompt_cache_hit_tokens"),
            u.get("prompt_cache_miss_tokens"), u.get("completion_tokens")))
    except Exception as exc:  # noqa: BLE001 - report the raw body, do not raise
        print("   API ERROR:", exc, r.stdout[:300])


BUILDER = extract_builder()
DEEP = "--send" in sys.argv or os.environ.get("WA_PROBE_SEND") == "1"

for lang, chat, text in CASES:
    tmp = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
    tmp.close()
    sys.argv = ["builder", tmp.name, chat, text, "DUMMY", lang]
    exec(compile(BUILDER, "<builder>", "exec"), {"__name__": "__main__"})
    payload = json.load(open(tmp.name))
    os.unlink(tmp.name)
    system = payload["messages"][0]["content"]
    print("\n" + "=" * 78)
    print("LANG=%s  IN: %s" % (lang, text))
    print("system chars=%d  (~%d tokens)" % (len(system), len(system) // 4))
    for probe in MUST_HAVE:
        print("   %s %s" % ("OK " if probe in system else "MISSING", probe))
    if DEEP:
        send(payload)
