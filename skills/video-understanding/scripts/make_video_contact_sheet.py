#!/usr/bin/env python3
"""Build a labeled contact sheet from extracted video frames.

Usage:
  python3 make_video_contact_sheet.py /tmp/video/frames /tmp/video/contact_sheet.jpg

Frame names are sorted lexicographically. Labels are frame file names, which should encode
sequence or timestamp when possible.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def main() -> int:
    if len(sys.argv) < 3:
        print("Usage: make_video_contact_sheet.py <frames_dir> <output.jpg> [thumb_width=320]", file=sys.stderr)
        return 2

    frames_dir = Path(sys.argv[1]).expanduser()
    output = Path(sys.argv[2]).expanduser()
    thumb_width = int(sys.argv[3]) if len(sys.argv) > 3 else 320

    paths = sorted([
        *frames_dir.glob("*.jpg"),
        *frames_dir.glob("*.jpeg"),
        *frames_dir.glob("*.png"),
        *frames_dir.glob("*.webp"),
    ])
    if not paths:
        print(f"No image frames found in {frames_dir}", file=sys.stderr)
        return 1

    thumbs = []
    label_h = 24
    pad = 8
    font = ImageFont.load_default()

    for p in paths:
        im = Image.open(p).convert("RGB")
        w, h = im.size
        tw = thumb_width
        th = max(1, int(h * (tw / w)))
        im = im.resize((tw, th), Image.LANCZOS)
        cell = Image.new("RGB", (tw, th + label_h), "white")
        cell.paste(im, (0, 0))
        draw = ImageDraw.Draw(cell)
        draw.rectangle((0, th, tw, th + label_h), fill=(245, 245, 245))
        draw.text((5, th + 5), p.name[:48], fill=(0, 0, 0), font=font)
        thumbs.append(cell)

    n = len(thumbs)
    cols = min(4, max(1, math.ceil(math.sqrt(n))))
    rows = math.ceil(n / cols)
    cell_w = max(t.width for t in thumbs)
    cell_h = max(t.height for t in thumbs)
    sheet = Image.new("RGB", (cols * cell_w + (cols + 1) * pad, rows * cell_h + (rows + 1) * pad), "white")

    for i, t in enumerate(thumbs):
        x = pad + (i % cols) * (cell_w + pad)
        y = pad + (i // cols) * (cell_h + pad)
        sheet.paste(t, (x, y))

    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output, quality=92)
    print(str(output))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
