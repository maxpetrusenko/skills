#!/usr/bin/env python3
"""Live funnel probe: does the deployed agent ANSWER, or does a scripted branch
replace the user's question with the next canned prompt?

Use after any deploy that touches an intake/routing funnel. The scripted live
gates walk by question id and a fixed answer map, so they cannot see an extractor
swallowing a phrase; this drives real conversations at the live endpoint instead.

Usage:
  python3 live-funnel-probe.py --endpoint https://app.example.com/api/public/chat \\
      --origin https://app.example.com \\
      --canned "what would you like to get" --canned "which city will you be in" \\
      --canned "best number to reach you on"

  # or point it at a JSON file: [{"name": "...", "lines": ["...", "..."]}]
  python3 live-funnel-probe.py --conversations conversations.json --canned-file canned.txt

Exit code 1 when any question-shaped turn came back as a canned prompt (i.e. the
agent dropped the user's question), 0 when every turn was answered.

Notes:
- Send a browser-like User-Agent. Edge WAFs answer a default python-urllib agent
  with 403, which reads like an auth failure instead of a block.
- Visitor ids are prefixed so the synthetic traffic is recognisable in the store.
"""

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request

UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
)

QUESTION_SHAPE = re.compile(
    r"^(?:what|what's|whats|when|where|why|how|can|could|would|will|is|are|do|does|am|should|may|might|tell me|explain|describe|which|who)\b",
    re.I,
)

DEFAULT_CONVERSATIONS = [
    {
        "name": "booking-then-questions",
        "lines": [
            "I want to book a session in Ubud",
            "will it hurt?",
            "am I allowed to say no at any point?",
            "do I need to be flexible?",
        ],
    },
    {
        "name": "hesitation",
        "lines": [
            "I am looking for a session in Ubud",
            "I am a bit nervous about this",
            "can we go slow?",
        ],
    },
    {
        "name": "bare-slot-answers",
        "lines": [
            "I would like to book something",
            "Ubud",
            "yes",
        ],
    },
    {
        "name": "help",
        "lines": ["I want a session in Ubud", "can I talk to a human?"],
    },
]


def looks_like_question(text):
    return "?" in text or bool(QUESTION_SHAPE.match(text.strip()))


def is_canned(reply, markers):
    low = reply.lower().replace("\u2019", "'")
    for marker in markers:
        if marker.lower() in low:
            return marker
    return ""


def post(endpoint, origin, payload, timeout=90):
    headers = {
        "Content-Type": "application/json",
        "User-Agent": UA,
        "Accept": "application/json",
    }
    if origin:
        headers["Origin"] = origin
    request = urllib.request.Request(
        endpoint, data=json.dumps(payload).encode(), headers=headers, method="POST"
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode()), ""
    except urllib.error.HTTPError as exc:
        body = exc.read().decode()[:200]
        return {}, f"HTTP {exc.code} {body}"
    except Exception as exc:  # noqa: BLE001
        return {}, str(exc)


def version_markers(body):
    return {k: v for k, v in body.items() if "version" in k.lower() and v}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--endpoint", default="https://app.tantrastudio.app/api/public/chat")
    parser.add_argument("--origin", default="https://tantrastudio.app")
    parser.add_argument("--visitor-prefix", default="hermes-funnel-probe")
    parser.add_argument("--canned", action="append", default=[])
    parser.add_argument("--canned-file")
    parser.add_argument("--conversations")
    parser.add_argument("--pauses", type=float, default=0.0)
    args = parser.parse_args()

    markers = list(args.canned)
    if args.canned_file:
        with open(args.canned_file) as handle:
            markers += [line.strip() for line in handle if line.strip()]
    if not markers:
        print("NOTE: no --canned markers given; every turn will read as 'answered'.")

    conversations = DEFAULT_CONVERSATIONS
    if args.conversations:
        with open(args.conversations) as handle:
            conversations = json.load(handle)

    dropped = 0
    seen_versions = set()
    for conversation in conversations:
        visitor = f"{args.visitor_prefix}-{conversation['name']}-{int(time.time())}"
        print("=" * 96)
        print(f"{conversation['name']}   visitor={visitor}")
        print("=" * 96)
        for index, message in enumerate(conversation["lines"]):
            body, error = post(
                args.endpoint,
                args.origin,
                {"visitorId": visitor, "latest_message": message, "turn_id": f"{visitor}-{index}"},
            )
            if error:
                print(f"  [{index}] {message!r} -> ERROR {error}")
                continue
            reply = str(body.get("message") or "")
            marker = is_canned(reply, markers) if markers else ""
            verdict = "ANSWERS THE QUESTION" if not marker else f"DROPPED THE QUESTION (canned: {marker!r})"
            if marker and looks_like_question(message):
                dropped += 1
            versions = version_markers(body)
            seen_versions.update(f"{k}={v}" for k, v in versions.items())
            handoff = bool(body.get("whatsappUrl"))
            print(f"\n  [{index}] visitor: {message!r}")
            print(
                f"      questionId={body.get('questionId')!r} "
                f"handoffStatus={body.get('handoffStatus')!r} handoff={handoff} -> {verdict}"
            )
            print(f"      reply: {reply[:380]}")
            if args.pauses:
                time.sleep(args.pauses)
        print()

    if seen_versions:
        print("version markers seen:", ", ".join(sorted(seen_versions)))
    else:
        print("version markers seen: (none — the build may predate the marker)")
    print(f"questions dropped by a canned reply: {dropped}")
    return 1 if dropped else 0


if __name__ == "__main__":
    sys.exit(main())
