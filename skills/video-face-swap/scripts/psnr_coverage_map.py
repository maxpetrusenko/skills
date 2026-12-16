#!/usr/bin/env python3
"""Per-frame coverage map: which spans of a swapped video actually changed?

Computes PSNR between the ORIGINAL segment and the SWAPPED output, frame by frame.
Output ~= input (HIGH psnr_avg) means nothing was swapped on that frame; a real swap
lowers PSNR. Use it to find spans where a face selector silently stopped -- the failure
mode where a run looks successful but only covers part of the clip.

WARNING -- this metric is BLIND to small-face swaps, which is most of the interesting cases.
A ~70 px face in a 1920x1080 frame changes only ~0.3%% of pixels, which leaves psnr_avg ABOVE
the default 44 threshold. The map then prints "NOT SWAPPED" for frames that were swapped, and
reporting that span to the user is a false finding. Use pixel_coverage_map.py instead; keep
this script only for clips where the swapped face is large in every frame.

    python psnr_coverage_map.py original.mp4 swapped.mp4 --start 505 --fps 25
    python psnr_coverage_map.py original.mp4 swapped.mp4 --start 505 --fps 25 --threshold 44

--start is the timestamp in the ORIGINAL video corresponding to the swapped clip's
frame 0 (i.e. the trim start you passed to --trim-frame-start, in seconds).
Requires ffmpeg + ffprobe on PATH; stdlib only.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("original", help="source video (unswapped)")
    ap.add_argument("swapped", help="output video (swapped)")
    ap.add_argument("--start", type=float, required=True,
                    help="seconds into ORIGINAL where the swapped clip begins")
    ap.add_argument("--fps", type=float, default=25.0)
    ap.add_argument("--threshold", type=float, default=44.0,
                    help="psnr_avg above this = frame NOT swapped (default 44)")
    ap.add_argument("--min-run", type=float, default=0.2,
                    help="seconds; runs shorter than this are ignored (default 0.2)")
    args = ap.parse_args()

    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        sys.exit("ffmpeg/ffprobe not on PATH (Homebrew: export PATH=/opt/homebrew/bin:$PATH)")
    for path in (args.original, args.swapped):
        if not os.path.exists(path):
            sys.exit("missing input: %s" % path)

    probe = subprocess.run(
        [ffprobe, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", args.swapped],
        capture_output=True, text=True)
    try:
        duration = float(probe.stdout.strip())
    except ValueError:
        sys.exit("could not read duration of %s" % args.swapped)

    with tempfile.TemporaryDirectory() as tmp:
        log = os.path.join(tmp, "psnr.log")
        subprocess.run(
            [ffmpeg, "-v", "error", "-ss", str(args.start), "-t", str(duration),
             "-i", args.original, "-i", args.swapped,
             "-lavfi", "psnr=stats_file=" + log, "-f", "null", "-"],
            capture_output=True, text=True)
        if not os.path.exists(log):
            sys.exit("psnr produced no stats file - check --start and the inputs")
        rows = []
        with open(log) as handle:
            for line in handle:
                m = re.search(r"n:(\d+).*?psnr_avg:([0-9.]+|inf)", line)
                if m:
                    raw = m.group(2)
                    rows.append((int(m.group(1)),
                                 float("inf") if raw == "inf" else float(raw)))

    if not rows:
        sys.exit("no PSNR rows parsed")

    runs = []
    current = None
    for index, value in rows:
        not_swapped = value > args.threshold
        if current is None or current[2] != not_swapped:
            if current:
                runs.append(current)
            current = [index, index, not_swapped]
        else:
            current[1] = index
    if current:
        runs.append(current)

    print("frames: %d   clip %.2fs @ %.3g fps   psnr_avg > %.1f = NOT swapped"
          % (len(rows), duration, args.fps, args.threshold))
    for first, last, not_swapped in runs:
        seconds = (last - first + 1) / args.fps
        if seconds < args.min_run:
            continue
        print("  t=%7.2f - %7.2f s  %6.2fs   %s"
              % (first / args.fps, last / args.fps, seconds,
                 "NOT SWAPPED" if not_swapped else "swapped"))

    missed = sum(1 for _, value in rows if value > args.threshold)
    print("not-swapped frames: %d / %d (%.1f%%)"
          % (missed, len(rows), 100.0 * missed / len(rows)))
    if missed:
        print("-> a NOT SWAPPED span means the selector dropped the face there;")
        print("   see the reference-mode guidance in SKILL.md")


if __name__ == "__main__":
    main()
