#!/usr/bin/env python3
"""render_block_qr.py — convert terminal block-art QR (wacli/Baileys --json output)
into a scannable PNG without any QR library.

Why: wacli auth and some bridge modes print the QR as half-block terminal art
(█ ▀ ▄ characters) and expose no image/payload flag. On hosts without qrencode
or the qrcode Python lib, the fastest path is to decode the block art into a
pixel grid and render via PGM → sips (macOS built-in).

Usage:
  wacli auth --store ~/.wacli-tantra --json > /tmp/wacli-auth.log &
  python3 render_block_qr.py /tmp/wacli-auth.log /tmp/wacli-qr.png
  # then display/share /tmp/wacli-qr.png

Input: any text file whose QR block is lines made of █ ▀ ▄ + spaces, starting
with a full border row (████...) and ending at the closing border / ▀▀▀ row.
"""

import sys
from pathlib import Path


def decode_qr_block(text: str):
    lines = []
    in_qr = False
    for raw in text.splitlines():
        line = raw.rstrip("\n")
        stripped = line.strip()
        if stripped.startswith("████") and len(stripped) > 50:
            in_qr = True
            lines.append(line)
        elif in_qr:
            # stop at closing border / trailing decoration row
            if stripped.startswith("▀▀▀") or (stripped and "█" not in stripped and "▀" not in stripped and "▄" not in stripped):
                break
            if stripped:
                lines.append(line)
    if not lines:
        raise SystemExit(f"no QR block found in {sys.argv[1] if len(sys.argv) > 1 else 'input'}")

    # Each char is 2 vertical pixels (half-blocks) and 1 column wide.
    rows = []
    for line in lines:
        top, bottom = [], []
        for ch in line:
            if ch == "█":
                top.append(1); bottom.append(1)
            elif ch == "▀":
                top.append(1); bottom.append(0)
            elif ch == "▄":
                top.append(0); bottom.append(1)
            else:
                top.append(0); bottom.append(0)
        rows.append(top)
        rows.append(bottom)
    return rows


def write_pgm(rows, path: Path):
    width = len(rows[0])
    height = len(rows)
    with open(path, "w") as f:
        f.write(f"P2\n{width} {height}\n1\n")
        for row in rows:
            f.write(" ".join("0" if p else "1" for p in row) + "\n")


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    src = Path(sys.argv[1])
    dst = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/tmp/wacli-qr.png")
    rows = decode_qr_block(src.read_text(encoding="utf-8"))
    pgm = dst.with_suffix(".pgm")
    write_pgm(rows, pgm)
    import subprocess
    subprocess.run(["sips", "-s", "format", "png", str(pgm), "--out", str(dst)], check=True, capture_output=True)
    print(f"QR PNG written: {dst} ({len(rows[0])}x{len(rows)})")


if __name__ == "__main__":
    main()
