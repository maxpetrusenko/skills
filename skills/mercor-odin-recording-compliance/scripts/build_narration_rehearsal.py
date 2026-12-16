#!/usr/bin/env python3
"""Narration rehearsal video: beats.json + per-beat mp3 -> one 1080p MP4.

Each beat becomes a dark title card carrying the spoken line, with the voice audio,
so pacing and "what + where" phrasing can be checked before a graded recording.

Usage:
  build_narration_rehearsal.py beats.json <audio_dir> <out.mp4> [--font PATH]

beats.json: [{"key": "f1", "title": "1 - CREATE", "text": "..."}, ...]
Audio for each beat: <audio_dir>/vo_<key>.mp3  (see references/narration-rehearsal-video.md
for the edge-tts command that produces them).
"""
import json
import subprocess
import sys
from pathlib import Path

DEFAULT_FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"


def dur(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "json", str(path)], capture_output=True, text=True).stdout
    return float(json.loads(out)["format"]["duration"])


def esc(text: str) -> str:
    # drawtext treats : ' % \ as syntax; escaping them is the difference between a
    # rendered card and an ffmpeg parse error.
    return (text.replace("\\", "\\\\").replace(":", r"\:")
                .replace("'", r"\u2019").replace("%", r"\%"))


def card(idx: int, beat: dict, audio: Path, seg_dir: Path, font: str) -> Path:
    length = dur(audio) + 0.8
    lines = beat["text"].split("\n")
    filters = [f"drawtext=fontfile={font}:text='{esc(beat['title'])}':fontcolor=0x4FD1C5:"
               f"fontsize=64:x=(w-text_w)/2:y=360"]
    y = 470
    for line in lines:
        filters.append(f"drawtext=fontfile={font}:text='{esc(line)}':fontcolor=0xE8EDF2:"
                       f"fontsize=44:x=(w-text_w)/2:y={y}")
        y += 66
    filters.append(f"drawtext=fontfile={font}:text='{esc(beat.get('footer', 'script rehearsal'))}':"
                   f"fontcolor=0x5A6B7B:fontsize=30:x=(w-text_w)/2:y=1000")
    out = seg_dir / f"{idx:02d}_{beat['key']}.mp4"
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error",
                    "-f", "lavfi", "-i", f"color=c=0x101418:s=1920x1080:d={length:.2f}:r=30",
                    "-i", str(audio), "-vf", ",".join(filters),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", str(out)], check=True)
    return out


def main() -> None:
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    beats = json.loads(Path(sys.argv[1]).read_text())
    audio_dir = Path(sys.argv[2])
    out = Path(sys.argv[3])
    font = DEFAULT_FONT
    if "--font" in sys.argv:
        font = sys.argv[sys.argv.index("--font") + 1]

    seg_dir = out.parent / "seg"
    seg_dir.mkdir(parents=True, exist_ok=True)
    parts = [card(i, b, audio_dir / f"vo_{b['key']}.mp3", seg_dir, font)
             for i, b in enumerate(beats, 1)]
    lst = seg_dir / "list.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "concat",
                    "-safe", "0", "-i", str(lst), "-c", "copy", str(out)], check=True)
    print("wrote", out, round(out.stat().st_size / 1e6, 2), "MB", round(dur(out), 1), "s")


if __name__ == "__main__":
    main()
