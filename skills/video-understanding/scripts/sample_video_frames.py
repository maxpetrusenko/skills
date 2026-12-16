#!/usr/bin/env python3
"""Uniformly sample frames across a video and write a timestamp manifest.

Usage:
  python3 sample_video_frames.py /path/video.mp4 /tmp/out/frames --count 24 --width 960

Outputs:
  frame_0001_t000000.00.jpg ...
  manifest.csv
  manifest.json
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import subprocess
from pathlib import Path


def run_json(cmd: list[str]) -> dict:
    proc = subprocess.run(cmd, check=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return json.loads(proc.stdout)


def ffprobe(video: Path) -> dict:
    return run_json([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration:stream=index,codec_type,codec_name,width,height,r_frame_rate",
        "-of", "json", str(video),
    ])


def duration_seconds(meta: dict) -> float:
    dur = (meta.get("format") or {}).get("duration")
    if dur is None:
        raise SystemExit("ffprobe did not report format.duration")
    return float(dur)


def sample_times(duration: float, count: int) -> list[float]:
    if count <= 0:
        raise SystemExit("--count must be > 0")
    if duration <= 0:
        return [0.0]
    n = min(count, max(1, math.ceil(duration)))
    # Use center points, not endpoints, so first/last samples are not black preroll/end frames.
    return [max(0.0, min(duration, (i + 0.5) * duration / n)) for i in range(n)]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("out_dir")
    ap.add_argument("--count", type=int, default=24)
    ap.add_argument("--width", type=int, default=960)
    ap.add_argument("--quality", type=int, default=3, help="ffmpeg q:v, lower is better")
    args = ap.parse_args()

    video = Path(args.video).expanduser().resolve()
    out = Path(args.out_dir).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)

    meta = ffprobe(video)
    duration = duration_seconds(meta)
    rows = []
    for idx, ts in enumerate(sample_times(duration, args.count), start=1):
        safe_ts = f"{ts:09.2f}".replace(".", "_")
        frame = out / f"frame_{idx:04d}_t{safe_ts}s.jpg"
        cmd = [
            "ffmpeg", "-hide_banner", "-loglevel", "error",
            "-ss", f"{ts:.3f}", "-i", str(video),
            "-frames:v", "1",
            "-vf", f"scale={args.width}:-1",
            "-q:v", str(args.quality),
            "-y", str(frame),
        ]
        subprocess.run(cmd, check=True)
        rows.append({"index": idx, "timestamp_seconds": round(ts, 3), "frame": str(frame), "filename": frame.name})

    with (out / "manifest.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["index", "timestamp_seconds", "filename", "frame"])
        w.writeheader(); w.writerows(rows)
    with (out / "manifest.json").open("w") as f:
        json.dump({"video": str(video), "duration_seconds": duration, "frames": rows, "ffprobe": meta}, f, indent=2)

    print(json.dumps({"out_dir": str(out), "duration_seconds": duration, "frame_count": len(rows), "manifest": str(out / "manifest.json")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
