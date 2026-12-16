#!/usr/bin/env python3
"""Detect a hero image that is a solid-black / blank banner.

A composited hero can be a solid-black image with only the white overlay text
visible (the base source frame failed to composite) and still pass EVERY text/
structure gate. Happened on the monster-head AND oligarchy articles (2026-08-25).

This is the deterministic luminance probe for that defect. A real source-frame
hero is bright + high-variance; a black banner is dark / near-uniform.

Validated 2026-08-25:
  - oligharchy broken hero (solid-black banner): near-zero variance, dark mean.
  - oligarchy fixed hero (visible constitutional diagram + centered overlay):
    mean 201.5, stddev 48.7 -> PASS.

Usage: python3 medium-hero-visibility.py <hero-overlay.jpg>
Exit 0 = visible (pass), 1 = black/blank (fail), 2 = bad args.
"""
import sys
import statistics
from PIL import Image

MEAN_MIN = 60      # below this the image is too dark (black banner / near-black)
STDDEV_MIN = 20    # below this the image is near-uniform (blank / flat color / banner)


def main(path: str) -> int:
    im = Image.open(path).convert("L")
    px = list(im.getdata())
    mean = sum(px) / len(px)
    stddev = statistics.pstdev(px)
    print(f"{path}: {im.size}  mean={mean:.1f}  stddev={stddev:.1f}")

    fails = []
    if mean < MEAN_MIN:
        fails.append(f"mean luminance {mean:.1f} < {MEAN_MIN}  (too dark — likely a solid-black banner)")
    if stddev < STDDEV_MIN:
        fails.append(f"stddev {stddev:.1f} < {STDDEV_MIN}  (near-uniform — likely blank/banner, not a real frame)")

    if fails:
        print("FAIL — hero NOT visible:")
        for f in fails:
            print(f"  - {f}")
        return 1

    print("PASS — hero is a visible, non-uniform image.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
