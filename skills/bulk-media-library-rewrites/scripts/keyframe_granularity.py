#!/usr/bin/env python3
"""Report ffmpeg copy-path cut granularity: keyframe timestamps and the gap between them.

Usage:
    keyframe_granularity.py FILE [FILE ...]
    cat list.txt | keyframe_granularity.py -

`-ss N -i in -c copy` snaps DOWN to the previous keyframe, so the modal gap between
keyframes here is the quantization of every copy-path cut for that file. A large spread
means GOP length is irregular and the copy path is not predictable for this library.

Only the first 60 s of each file is read, which is enough to see the pattern.
"""
import collections
import os
import shutil
import subprocess
import sys

FFPROBE = shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe"
WINDOW_SECONDS = 60


def keyframes(path, limit=40):
    """Keyframe presentation timestamps in the first WINDOW_SECONDS of the video."""
    proc = subprocess.run(
        [FFPROBE, "-v", "error", "-select_streams", "v:0",
         "-read_intervals", "%%+%d" % WINDOW_SECONDS,
         "-show_entries", "frame=key_frame,pts_time",
         "-of", "csv=p=0", path],
        capture_output=True, text=True,
    )
    pts = []
    for line in proc.stdout.splitlines():
        parts = line.split(",")
        if len(parts) == 2 and parts[0] == "1":
            try:
                pts.append(float(parts[1]))
            except ValueError:
                continue
            if len(pts) >= limit:
                break
    return pts


def report(path):
    name = os.path.basename(path)[:56]
    if not os.path.exists(path):
        print("%-58s MISSING" % name)
        return
    pts = keyframes(path)
    if len(pts) < 2:
        print("%-58s <2 keyframes in %ds; cannot infer" % (name, WINDOW_SECONDS))
        return
    gaps = [round(b - a, 3) for a, b in zip(pts, pts[1:])]
    modal_gap, modal_n = collections.Counter(gaps).most_common(1)[0]
    spread = max(gaps) - min(gaps)
    flag = "  <- irregular" if spread > 0.1 else ""
    print("%-58s first=%-22s gap=%.3fs x%d spread=%.3fs%s"
          % (name, pts[:3], modal_gap, modal_n, spread, flag))


def main(argv):
    paths = argv
    if paths == ["-"]:
        paths = [line.strip() for line in sys.stdin if line.strip()]
    if not paths:
        sys.exit(__doc__)
    for path in paths:
        report(path)
    print()
    print("The modal gap is the quantization of a `-c copy` cut. A large spread means GOP")
    print("length is irregular and the copy path is not predictable for this library.")


if __name__ == "__main__":
    main(sys.argv[1:])
