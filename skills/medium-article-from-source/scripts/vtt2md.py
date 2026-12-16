#!/usr/bin/env python3
"""Convert yt-dlp VTT captions to a clean transcript.md with [MM:SS] markers.

Handles BOTH caption formats yt-dlp emits:
  - manual clean tracks (en-en): one cue per line, no inline tags, no dupes
  - auto/live tracks (en, en-orig): inline <c> word timestamps + rolling mirror
    cues (every sentence appears 2-3x: tagged cue + clean mirror)

Usage:
  python3 vtt2md.py input.vtt output.md [--title "Video Title"] [--url https://...] [--id videoId]

Design notes (from the 2026-08-16 amazon-inflate-prices run):
  - The en-orig/en auto tracks were CROSS-CONTAMINATED with a different video's
    transcript on that run. Always sanity-check the output's first lines against
    the video title before building an article (see medium-article-from-source
    SKILL.md "YouTube caption fetching" section).
  - Paragraph breaks on pauses > ~1.2-1.5s give readable chunks that still map
    to claim timestamps.
"""
import argparse
import re
import sys

CUE = re.compile(r"(\d{2}):(\d{2}):(\d{2})\.\d{3}\s+-->\s+")
TAG = re.compile(r"<[^>]*>")

def clean_text(s: str) -> str:
    s = TAG.sub("", s)
    s = s.replace("&gt;", ">").replace("&lt;", "<").replace("&amp;", "&").replace("&#39;", "'")
    s = re.sub(r"\s+", " ", s).strip()
    return s

def parse_cues(path: str):
    """Return [(start_seconds, text)] for either VTT format."""
    lines = open(path, encoding="utf-8").read().splitlines()
    cues = []
    i = 0
    while i < len(lines):
        m = CUE.match(lines[i])
        if m:
            h, mi, s = int(m.group(1)), int(m.group(2)), int(m.group(3))
            start = h * 3600 + mi * 60 + s
            i += 1
            buf = []
            while i < len(lines) and lines[i].strip() and not CUE.match(lines[i]):
                buf.append(lines[i])
                i += 1
            text = clean_text(" ".join(buf))
            if text:
                cues.append((start, text))
        else:
            i += 1
    return cues

def dedupe(cues, window=4):
    """Drop rolling mirrors: a cue that is a substring of the previously kept
    text (or vice versa) within `window` seconds is the same sentence twice."""
    kept = []
    for start, text in cues:
        if not text:
            continue
        if kept and abs(start - kept[-1][0]) < window:
            if text in kept[-1][1]:
                continue
            if kept[-1][1] in text and len(text) > len(kept[-1][1]):
                kept[-1] = (start, text)
                continue
        kept.append((start, text))
    return kept

def to_paragraphs(cues, pause=1.3):
    paras = []
    cur = ""
    cur_start = cues[0][0] if cues else 0
    prev = cues[0][0] if cues else 0
    for start, text in cues:
        if cur and (start - prev > pause):
            paras.append((cur_start, cur.strip()))
            cur = text
            cur_start = start
        else:
            cur = (cur + " " + text).strip()
        prev = start
    if cur:
        paras.append((cur_start, cur.strip()))
    return paras

def fmt(sec: int) -> str:
    m, s = divmod(sec, 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("vtt")
    ap.add_argument("out")
    ap.add_argument("--title", default="")
    ap.add_argument("--url", default="")
    ap.add_argument("--id", default="")
    args = ap.parse_args()

    cues = parse_cues(args.vtt)
    kept = dedupe(cues)
    paras = to_paragraphs(kept)

    out = ["# Transcript", ""]
    if args.title:
        out.append(f"Source: {args.title}")
    if args.url:
        out.append(f"URL: {args.url}")
    if args.id:
        out.append(f"videoId: {args.id}")
    out += ["", ""]
    for start, text in paras:
        out.append(f"[{fmt(start)}] {text}")
        out.append("")
    open(args.out, "w", encoding="utf-8").write("\n".join(out))

    words = sum(len(p.split()) for _, p in paras)
    print(f"cues_in={len(cues)} kept={len(kept)} paragraphs={len(paras)} words={words}")
    print(f"wrote {args.out}")
    print("SANITY CHECK: first 200 chars should match the video topic, not a different video.")
    print(paras[0][1][:200] if paras else "(no cues)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
