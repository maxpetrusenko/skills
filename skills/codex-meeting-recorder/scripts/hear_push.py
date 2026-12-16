#!/usr/bin/env python3
"""Host side of the remote hear lane, built to run as a no_agent cron job.

Pulls rolling chunks from the capture Mac, transcribes them with local whisper.cpp,
labels the speaker side, appends to one transcript file, and prints ONLY the new
lines so a `no_agent` cron job delivers them verbatim. Empty stdout sends nothing,
so it is quiet when nothing was said.

Chunk naming contract with the target-side starter:
  q_*.wav  = far side, ScreenCaptureKit system-audio tap (what the Mac plays)
  m_*.wav  = near side, your own voice, ffmpeg avfoundation

Env overrides (defaults in brackets):
  HEAR_REMOTE  [uniclaw@192.168.1.205]  ssh target (admin account)
  HEAR_RDIR    [/tmp/hear/incoming/]   remote chunk dir
  HEAR_LOCAL   [~/hear/incoming]       local mirror
  HEAR_OUT     [~/hear/transcript.txt] append-only transcript
  HEAR_STATE   [~/hear/push_state.json]
  HEAR_WCLI    [/opt/homebrew/bin/whisper-cli]
  HEAR_MODEL   [~/.cache/ci-whisper/ggml-small.bin]
  HEAR_FFMPEG  [/opt/homebrew/bin/ffmpeg]

Wire it once, then leave it alone:
  cronjob(action='create', name='hear-push', schedule='every 1m', no_agent=True,
          script='hear_push.py', deliver='telegram:<chat_id>', enabled_toolsets=[])
Verify real delivery through ~/.hermes/cron/executions.db: `delivery_outcome` must be
`delivered` for the run that carried text; `suppressed` means the script printed nothing.
"""
import difflib
import json
import os
import re
import subprocess
import time

REMOTE = os.environ.get("HEAR_REMOTE", "uniclaw@192.168.1.205")
RDIR = os.environ.get("HEAR_RDIR", "/tmp/hear/incoming/")
LOCAL = os.path.expanduser(os.environ.get("HEAR_LOCAL", "~/hear/incoming"))
TRANSCRIPT = os.path.expanduser(os.environ.get("HEAR_OUT", "~/hear/transcript.txt"))
STATE = os.path.expanduser(os.environ.get("HEAR_STATE", "~/hear/push_state.json"))
WCLI = os.environ.get("HEAR_WCLI", "/opt/homebrew/bin/whisper-cli")
FFMPEG = os.environ.get("HEAR_FFMPEG", "/opt/homebrew/bin/ffmpeg")
MODEL = os.path.expanduser(os.environ.get("HEAR_MODEL", "~/.cache/ci-whisper/ggml-small.bin"))

JUNK = re.compile(r"^(you|thank you\.?|thanks\.?|\(.*\)|\[.*\]|\.|,|-|so far\.?|okay\.?|mm+\.?)+$", re.I)
SILENT_DB = -70.0        # a chunk below this counts as silence
SILENT_ALERT_RUN = 8     # consecutive silent chunks before shouting (~1 min at 8 s chunks)
ALERT_THROTTLE = 1800
MIN_BYTES = 200000       # smaller copy is still being written


def load_state():
    try:
        s = json.load(open(STATE))
    except Exception:
        s = {}
    s.setdefault("offset", os.path.getsize(TRANSCRIPT) if os.path.exists(TRANSCRIPT) else 0)
    s.setdefault("seen_chunks", [])
    s.setdefault("prev_text", {})
    s.setdefault("silent_run", 0)
    s.setdefault("last_alert", 0)
    s.setdefault("last_push", 0)
    return s


def save(s):
    json.dump(s, open(STATE, "w"))


def vol(p):
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", p, "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.search(r"max_volume: (-?[\d.]+) dB", r.stderr)
    return float(m.group(1)) if m else -99.0


def asr(paths):
    if len(paths) == 1:
        target = paths[0]
    else:
        lst = "/tmp/_hearjoin.txt"
        with open(lst, "w") as fh:
            for p in paths:
                fh.write(f"file '{p}'\n")
        target = "/tmp/_hearjoin.wav"
        subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0",
                        "-i", lst, "-ac", "1", "-ar", "16000", "-y", target], capture_output=True)
    r = subprocess.run([WCLI, "-m", MODEL, "-f", target, "-nt", "-l", "en"],
                       capture_output=True, text=True, timeout=240)
    return " ".join(r.stdout.split()).strip()


def tail_beyond(prev_text, full_text):
    """Only what was said after the previous chunk: overlap stitch, no repeats."""
    if not prev_text:
        return full_text
    sm = difflib.SequenceMatcher(None, prev_text, full_text, autojunk=False)
    m = sm.find_longest_match(0, len(prev_text), 0, len(full_text))
    if m.size < 12:
        return full_text
    return full_text[m.b + m.size:].strip()


def main():
    s = load_state()
    os.makedirs(LOCAL, exist_ok=True)
    subprocess.run(["rsync", "-az", "-e", "ssh -o BatchMode=yes -o ConnectTimeout=6",
                    f"{REMOTE}:{RDIR}", LOCAL + "/"], capture_output=True, timeout=90)

    files = sorted(f for f in os.listdir(LOCAL) if f.endswith(".wav"))
    seen = set(s["seen_chunks"])
    appends, alerts = [], []

    for f in files:
        if f in seen:
            continue
        p = os.path.join(LOCAL, f)
        side = "YOU" if f.startswith("m_") else "OTHER"
        if os.path.getsize(p) < MIN_BYTES:
            continue
        seen.add(f)
        try:
            level = vol(p)
        except Exception:
            level = -99.0
        if level < SILENT_DB:
            s["silent_run"] = s.get("silent_run", 0) + 1
            continue
        s["silent_run"] = 0
        idx = files.index(f)
        prev = files[idx - 1] if idx > 0 else None
        prev_path = os.path.join(LOCAL, prev) if prev else None
        same_side_prev = bool(prev_path) and os.path.getsize(prev_path) >= MIN_BYTES and \
            prev.startswith("m_") == (side == "YOU")
        try:
            full = asr([prev_path, p]) if same_side_prev else asr([p])
            text = tail_beyond(s["prev_text"].get(side), full)
            s["prev_text"][side] = full[-400:]
        except Exception:
            continue
        text = text.strip(" .,")
        if len(text) < 8 or JUNK.match(text):
            continue
        stamp = f.split("_", 1)[1].replace(".wav", "")
        appends.append(f"{stamp}  [{side}]  {text}")

    if s["silent_run"] >= SILENT_ALERT_RUN and time.time() - s["last_alert"] > ALERT_THROTTLE:
        s["last_alert"] = int(time.time())
        alerts.append(
            f"HEAR LANE MUTED: {s['silent_run']} consecutive silent chunks. "
            "Check the audio device on the capture Mac (headset offline / mic blocked), then restart capture."
        )

    if appends:
        with open(TRANSCRIPT, "a") as fh:
            for ln in appends:
                fh.write(ln + "\n")

    out = []
    if os.path.exists(TRANSCRIPT) and os.path.getsize(TRANSCRIPT) > s["offset"]:
        with open(TRANSCRIPT) as fh:
            fh.seek(s["offset"])
            chunk = fh.read()
            s["offset"] = fh.tell()
        out = [ln.strip() for ln in chunk.splitlines() if ln.strip()]

    if out:
        s["last_push"] = int(time.time())
        print("HEARD:")
        for ln in out[-12:]:
            print(ln)
    for a in alerts:
        print(a)

    s["seen_chunks"] = sorted(seen)[-600:]
    save(s)


if __name__ == "__main__":
    main()
