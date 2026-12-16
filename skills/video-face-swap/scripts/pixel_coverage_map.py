#!/usr/bin/env python3
"""Per-frame coverage map by PIXEL DELTA: which spans of a swapped video actually changed?

Compares the ORIGINAL segment against the SWAPPED output frame by frame and reports the
percentage of pixels that moved beyond a threshold, per sampled frame.

WHY NOT PSNR: a swap on a small face barely moves global PSNR. A ~70 px face in a 1920x1080
frame changes roughly 0.3%% of pixels, which leaves psnr_avg ABOVE 44 dB -- so a
PSNR-threshold coverage map reports frames that WERE swapped as "NOT SWAPPED". Pixel delta
has no such blind spot at any face size. (psnr_coverage_map.py is the large-face-only
predecessor; prefer this script.)

    python pixel_coverage_map.py original.mp4 swapped.mp4 --start 505 --every 10
    python pixel_coverage_map.py original.mp4 swapped.mp4 --start 505 --every 10 --clusters

--start is the timestamp in the ORIGINAL video corresponding to the swapped clip's frame 0
(the --trim-frame-start you used, converted to seconds).

Reading the output, per sampled frame:
    0.00%%          nothing moved -- this frame was not swapped
    0.01 - 0.5%%    a small / wide-shot face was swapped (a real, tiny edit)
    > 0.5%%         a medium or large face was swapped

CALIBRATION: before reporting a coverage gap to anyone, confirm the metric registers a frame
you already know was swapped. If every sampled frame reads 0.00%%, suspect a wrong --start or
mismatched inputs rather than concluding the whole clip failed -- the script says so too.

Requires ffmpeg + ffprobe on PATH and numpy (the FaceFusion venv has it):
    ~/faceswap/facefusion/.venv/bin/python pixel_coverage_map.py ...
"""
import argparse
import shutil
import subprocess
import sys

try:
    import numpy as np
except ImportError:
    sys.exit("numpy required - run with the FaceFusion venv python, e.g. "
             "~/faceswap/facefusion/.venv/bin/python")

PIXEL_THRESHOLD = 12  # per-channel delta that counts as "moved"; drops encode noise


def run_ffmpeg_exporter(ffmpeg, path, start, every, width, height):
    """Stream sampled frames of `path` as raw rgb24 on stdout, one per read."""
    base = [ffmpeg, "-v", "error"]
    if start:
        base += ["-ss", str(start)]
    base += ["-i", path,
             "-vf", "select=not(mod(n\\,%d))" % every,
             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    # ffmpeg 9 renamed -vsync to -fps_mode; try modern first, fall back.
    for mode in (["-fps_mode", "passthrough"], ["-vsync", "0"], []):
        proc = subprocess.Popen(base[:-1] + mode + [base[-1]],
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        if proc.poll() is None:
            return proc
    sys.exit("could not start ffmpeg frame exporter for %s" % path)


def column_clusters(mask):
    """Contiguous column ranges containing changed pixels -> count of moved regions."""
    cols = mask.sum(axis=0)
    clusters, current = [], None
    for index, count in enumerate(cols):
        if count:
            current = [index, index] if current is None else [current[0], index]
        elif current is not None:
            if current[1] - current[0] >= 3:
                clusters.append(tuple(current))
            current = None
    if current is not None and current[1] - current[0] >= 3:
        clusters.append(tuple(current))
    return clusters


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("original", help="source video (unswapped)")
    ap.add_argument("swapped", help="output video (swapped)")
    ap.add_argument("--start", type=float, required=True,
                    help="seconds into ORIGINAL where the swapped clip begins")
    ap.add_argument("--every", type=int, default=10,
                    help="compare every Nth frame (default 10; higher = faster)")
    ap.add_argument("--fps", type=float, default=25.0, help="frame rate for time labels")
    ap.add_argument("--min-run", type=float, default=0.2,
                    help="seconds; spans shorter than this are not listed (default 0.2)")
    ap.add_argument("--clusters", action="store_true",
                    help="also report how many separate regions moved (counts faces)")
    args = ap.parse_args()

    ffmpeg, ffprobe = shutil.which("ffmpeg"), shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        sys.exit("ffmpeg/ffprobe not on PATH (Homebrew: export PATH=/opt/homebrew/bin:$PATH)")

    probe = subprocess.run(
        [ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height", "-of", "csv=p=0", args.swapped],
        capture_output=True, text=True)
    try:
        width, height = (int(x) for x in probe.stdout.strip().split(",")[:2])
    except ValueError:
        sys.exit("could not read dimensions of %s" % args.swapped)
    frame_bytes = width * height * 3

    left = run_ffmpeg_exporter(ffmpeg, args.original, args.start, args.every, width, height)
    right = run_ffmpeg_exporter(ffmpeg, args.swapped, None, args.every, width, height)

    results = []
    index = 0
    while True:
        a = left.stdout.read(frame_bytes)
        b = right.stdout.read(frame_bytes)
        if len(a) < frame_bytes or len(b) < frame_bytes:
            break
        fa = np.frombuffer(a, dtype=np.uint8).reshape(height, width, 3).astype(np.int16)
        fb = np.frombuffer(b, dtype=np.uint8).reshape(height, width, 3).astype(np.int16)
        mask = np.abs(fa - fb).max(axis=2) > PIXEL_THRESHOLD
        results.append((index * args.every, mask.sum() * 100.0 / mask.size, mask))
        index += 1

    if not results:
        sys.exit("no frames compared - check --start, the inputs, and that both are video")

    print("compared %d frames (every %d) at %dx%d" % (len(results), args.every, width, height))
    spans, current = [], None
    for frame_number, pct, _ in results:
        idle = pct < 0.01
        if current is None or current[2] != idle:
            if current:
                spans.append(current)
            current = [frame_number, frame_number, idle]
        else:
            current[1] = frame_number
    if current:
        spans.append(current)

    for first, last, idle in spans:
        seconds = (last - first) / args.fps + args.every / args.fps
        if seconds < args.min_run:
            continue
        print("  t=%7.2f - %7.2f s  %6.2fs   %s"
              % (first / args.fps, last / args.fps, seconds,
                 "NOT SWAPPED" if idle else "swapped"))

    idle_count = sum(1 for _, pct, _ in results if pct < 0.01)
    peak = max(pct for _, pct, _ in results)
    print("idle frames: %d / %d (%.1f%%)   peak change: %.3f%%"
          % (idle_count, len(results), 100.0 * idle_count / len(results), peak))

    if peak < 0.01:
        print("=> CALIBRATION WARNING: not one sampled frame changed. That is far more likely")
        print("   to be a wrong --start or mismatched inputs than a wholly unswapped clip.")
        print("   Re-run against a frame/region you KNOW changed before reporting a gap.")
    elif idle_count:
        print("   (a tiny non-zero figure such as 0.1-0.3%% is a real small-face swap,")
        print("    not noise -- see the cluster note below before calling it idle.)")

    if args.clusters:
        print("\ncluster scan (contiguous changed-column groups per changed frame):")
        shown = 0
        for frame_number, pct, mask in results:
            if pct < 0.01:
                continue
            groups = column_clusters(mask)
            widths = ", ".join("x=%d..%d" % g for g in groups[:6])
            print("  t=%6.2f  %6.3f%%  regions=%d  %s"
                  % (frame_number / args.fps, pct, len(groups), widths))
            shown += 1
            if shown >= 20:
                print("  ... (truncated)")
                break
        if not shown:
            print("  none - no frame changed")

    left.stdout.close()
    right.stdout.close()
    left.wait()
    right.wait()


if __name__ == "__main__":
    main()
