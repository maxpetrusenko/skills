#!/usr/bin/env python3
"""Compile per-subject videos from a source by keep/cut segments (ffmpeg).

Adapt for each job:
  - SRC: source video (relative to cwd or absolute)
  - PEOPLE: dict label -> list of (start_s, end_s) keep segments
  - OUT_DIR / resolution

Keeps intermediate clips in a _segments/ dir and writes a manifest. Re-cuts are
ONE command: move a segment's clip into the other person's list and re-run concat.
"""

import subprocess, os

SRC = "/path/to/source.mp4"
OUT_DIR = os.path.dirname(os.path.abspath(SRC))
SEG = os.path.join(OUT_DIR, "_segments")
os.makedirs(SEG, exist_ok=True)

# label -> [(start_s, end_s), ...]; keep segments only (close faces / undesired shots excluded)
PEOPLE = {
    "person1": [(0, 10)],
    "person2": [(10, 20)],
}

def cut(seg, label):
    s, e = seg
    p = os.path.join(SEG, f"{label}_{s:03d}-{e:03d}.mp4")
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", SRC, "-ss", str(s), "-t", str(e - s),
           "-vf", "scale=1920:1080", "-c:v", "libx264", "-preset", "fast", "-crf", "20",
           "-c:a", "aac", "-b:a", "192k", "-pix_fmt", "yuv420p", p]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"FAIL {label}_{s}-{e}: {r.stderr[-200:]}")
        return None
    return p

def concat(paths, outfile):
    lst = os.path.join(SEG, "_list.txt")
    with open(lst, "w") as f:
        for p in paths:
            f.write(f"file '{p}'\n")
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst,
           "-c", "copy", outfile]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:  # copy concat failed (timebase mismatch) -> re-encode
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst,
               "-c:v", "libx264", "-preset", "fast", "-crf", "20",
               "-c:a", "aac", "-pix_fmt", "yuv420p", outfile]
        r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode == 0

for label, segs in PEOPLE.items():
    paths = [p for p in (cut(s, label) for s in segs) if p]
    outfile = os.path.join(OUT_DIR, f"{label}.mp4")
    if paths and concat(paths, outfile):
        print(f"OK {outfile} ({len(paths)} segs)")

with open(os.path.join(OUT_DIR, "energy-wave-manifest.txt"), "w") as f:
    for label, segs in PEOPLE.items():
        f.write(f"{label}: " + ", ".join(f"{s}-{e}" for s, e in segs) + "\n")
