#!/usr/bin/env python3
"""Overlap-merging VTT -> transcript.md for YouTube auto-captions (sliding-window mirrors).

Usage: vtt_merge_autocaptions.py input.vtt output.md "Title" "URL" VIDEOID

Raw auto-caption cues repeat the tail of the previous cue; chaining with a plain
join duplicates every sentence. This script appends only each cue's non-overlapping
tail (largest k where previous text ends with the new cue's first k words),
keeps each appended piece's timestamp, then paragraph-splits on gaps > 1.3s.
"""
import re, sys

VTT, OUT = sys.argv[1], sys.argv[2]
TITLE = sys.argv[3] if len(sys.argv) > 3 else ""
URL = sys.argv[4] if len(sys.argv) > 4 else ""
VID = sys.argv[5] if len(sys.argv) > 5 else ""

CUE = re.compile(r"(\d{2}):(\d{2}):(\d{2})\.\d{3}\s+-->")
TAG = re.compile(r"<[^>]*>")

def clean(s):
    s = TAG.sub("", s)
    s = (s.replace("&gt;", ">").replace("&lt;", "<").replace("&amp;", "&")
          .replace("&#39;", "'").replace("&quot;", '"'))
    return re.sub(r"\s+", " ", s).strip()

lines = open(VTT, encoding="utf-8").read().splitlines()
cues = []
i = 0
while i < len(lines):
    m = CUE.match(lines[i])
    if m:
        h, mi, s = map(int, m.groups())
        start = h * 3600 + mi * 60 + s
        i += 1
        buf = []
        while i < len(lines) and lines[i].strip() and not CUE.match(lines[i]):
            buf.append(lines[i]); i += 1
        text = clean(" ".join(buf))
        if text:
            cues.append((start, text))
    else:
        i += 1
print(f"raw cues: {len(cues)}")

pieces = []  # (start, appended_text)
for start, text in cues:
    if not pieces:
        pieces.append((start, text)); continue
    running = " ".join(p[1] for p in pieces)
    pw = [w.lower() for w in running.split()]
    nw = [w.lower() for w in text.split()]
    k = 0
    for kk in range(min(len(pw), len(nw)), 0, -1):
        if pw[-kk:] == nw[:kk]:
            k = kk
            break
    if k > 0:
        rem = text.split()[k:]
        if rem:
            pieces.append((start, " ".join(rem)))
    else:
        if text in running:
            continue
        pieces.append((start, text))
print(f"pieces: {len(pieces)}")

paras = []
cur = None
prev_start = None
for start, text in pieces:
    if cur is None:
        cur = [start, text]; prev_start = start; continue
    if start - prev_start > 1.3:
        paras.append(cur); cur = [start, text]
    else:
        cur[1] = cur[1] + " " + text
    prev_start = start
if cur:
    paras.append(cur)

def fmt(sec):
    m, s = divmod(int(sec), 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"

out = ["# Transcript", ""]
if TITLE: out.append(f"Source: {TITLE}")
if URL: out.append(f"URL: {URL}")
if VID: out.append(f"videoId: {VID}")
out += ["", ""]
for start, text in paras:
    out.append(f"[{fmt(start)}] {text}")
    out.append("")
open(OUT, "w", encoding="utf-8").write("\n".join(out))
total = sum(len(t.split()) for _, t in paras)
print(f"paragraphs: {len(paras)} words: {total}")
if paras:
    print("FIRST:", paras[0][1][:200])
    print("LAST:", paras[-1][1][:200])
    print("LAST_START:", fmt(paras[-1][0]))
