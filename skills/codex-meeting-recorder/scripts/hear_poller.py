#!/usr/bin/env python3
"""Pull rolling audio chunks from a remote Mac, transcribe with whisper.cpp, append text.

Env overrides (defaults in brackets):
  HEAR_REMOTE  [uniclaw@192.168.1.205]  ssh target of the capture Mac (admin account)
  HEAR_RDIR    [/tmp/hear/incoming/]   remote chunk dir
  HEAR_LOCAL   [~/hear/incoming]       local mirror dir
  HEAR_OUT     [~/hear/transcript.txt] append-only transcript
  HEAR_MODEL   [~/.cache/ci-whisper/ggml-small.bin]
  HEAR_CHUNK   [15]                    target-side segment seconds

Usage:
  python3 hear_poller.py          # loop forever (background process)
  python3 hear_poller.py --once   # one rsync + transcribe pass, then exit

Use --once inside a live turn: a passive poller does not put text in chat, so when
the user asks "what did it say", run one pass and paste the new lines yourself.

Each line written is "<file stamp>  <text>"; silence and whisper hallucination
tokens are dropped. A chunk is only transcribed once it is closed (a newer chunk
exists) and its bytes match a full segment, because rsync happily copies a
half-written wav and a premature 'done' mark loses that speech forever.
"""
import json
import os
import re
import subprocess
import sys
import time

REMOTE = os.environ.get("HEAR_REMOTE", "uniclaw@192.168.1.205")
RDIR = os.environ.get("HEAR_RDIR", "/tmp/hear/incoming/")
LOCAL = os.path.expanduser(os.environ.get("HEAR_LOCAL", "~/hear/incoming"))
OUT = os.path.expanduser(os.environ.get("HEAR_OUT", "~/hear/transcript.txt"))
STATE = os.path.expanduser("~/hear/done.json")
WCLI = os.environ.get("HEAR_WCLI", "/opt/homebrew/bin/whisper-cli")
MODEL = os.path.expanduser(os.environ.get("HEAR_MODEL", "~/.cache/ci-whisper/ggml-small.bin"))
CHUNK_S = float(os.environ.get("HEAR_CHUNK", "15"))
ONCE = "--once" in sys.argv

# full segment size: 16 kHz mono s16, less ~2% for encoder flush at file start
FULL_BYTES = 16000 * 2 * CHUNK_S * 0.95
MIN_AGE = 5.0

# whisper emits these on near-silence; they are not speech
JUNK = re.compile(r"^(you|thank you\.?|thanks\.?|\(.*\)|\[.*\]|\.|,|-)+$", re.I)

os.makedirs(LOCAL, exist_ok=True)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
done = set(json.load(open(STATE))) if os.path.exists(STATE) else set()


def transcribe(path):
    r = subprocess.run([WCLI, "-m", MODEL, "-f", path, "-nt", "-l", "en"],
                       capture_output=True, text=True, timeout=300)
    return " ".join(r.stdout.split()).strip()


def max_db(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "volumedetect",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"max_volume: (-?[\d.]+) dB", r.stderr)
    return float(m.group(1)) if m else -99.0


def ready(path, newest):
    """True only for a closed, fully written chunk."""
    if newest:            # segment muxer still writing it
        return False
    if os.path.getsize(path) < FULL_BYTES:
        return False      # truncated rsync copy; will be re-fetched
    return time.time() - os.path.getmtime(path) >= MIN_AGE


def pass_once():
    subprocess.run(["rsync", "-az", "-e", "ssh -o BatchMode=yes",
                    f"{REMOTE}:{RDIR}", LOCAL + "/"], capture_output=True)
    files = sorted(f for f in os.listdir(LOCAL) if f.endswith(".wav"))
    newest = files[-1] if files else None
    new_lines = []
    for name in files:
        if name in done or not ready(os.path.join(LOCAL, name), name == newest):
            continue
        path = os.path.join(LOCAL, name)
        try:
            if max_db(path) < -60:   # digital silence = wrong tap or denied permission
                done.add(name)
                continue
            text = transcribe(path)
        except Exception as exc:     # keep the loop alive; log and move on
            print("ERR", name, exc, flush=True)
            continue
        done.add(name)               # only after the text is safely in hand
        if not text or JUNK.match(text):
            continue
        stamp = name.replace("q_", "").replace(".wav", "")
        with open(OUT, "a") as fh:
            fh.write(f"{stamp}  {text}\n")
        print(f"{stamp}  {text}", flush=True)
        new_lines.append(f"{stamp}  {text}")
    json.dump(sorted(done), open(STATE, "w"))
    for name in files[:-40]:
        try:
            os.remove(os.path.join(LOCAL, name))
        except OSError:
            pass
    return new_lines


if ONCE:
    pass_once()
else:
    while True:
        pass_once()
        time.sleep(6)
