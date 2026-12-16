#!/usr/bin/env bash
# OCR an image in all four orientations so the readable one identifies itself.
# Built for phone photos of paper documents, where "which way is up" is a guess.
# Requires: tesseract 5.x on PATH, python3 with PIL.
#
# usage: rotate_ocr.sh <image> [max-edge-px]      (default max edge 3000)
set -euo pipefail

img="${1:?usage: rotate_ocr.sh <image> [max-edge-px]}"
max="${2:-3000}"
[ -f "$img" ] || { echo "no such file: $img" >&2; exit 1; }

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

for r in 0 90 180 270; do
  echo "===== rotation ${r} ====="
  python3 - "$img" "$r" "$max" "$tmp/r${r}.png" <<'PY'
import sys
from PIL import Image

src, rot, max_edge, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
im = Image.open(src).rotate(rot, expand=True)
im.thumbnail((max_edge, max_edge))
im.save(out)
PY
  tesseract "$tmp/r${r}.png" - --psm 4 -l eng 2>/dev/null \
    | grep -v '^[[:space:]]*$' | head -40 || true
done
