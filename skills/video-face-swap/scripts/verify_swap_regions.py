#!/usr/bin/env python3
"""Settle 'did this region actually change?' by measurement, not by a vision model.

A vision model gives BOTH false negatives (misses a swapped face at low resolution) and
false positives (names the wrong panel of a comparison grid as changed). This prints the
only numbers that decide it.

Usage:
    verify_swap_regions.py BEFORE.png AFTER.png NAME=x,y,w,h [NAME=x,y,w,h ...]

Interpretation:
    0.00% changed        -> the region was NOT touched
    ~10-40% changed      -> a face swap landed here
    near-100% changed    -> likely a different frame/timecode, not a swap

Requires numpy + Pillow. Both images must be the same dimensions and the same frame
(align timestamps: output_t == source_t - trim_start/fps).
"""
import sys

import numpy as np
from PIL import Image

THRESHOLD = 12  # per-channel delta that counts as "this pixel moved"


def parse_region(spec: str):
    name, _, box = spec.partition("=")
    if not box:
        raise SystemExit(f"bad region spec {spec!r}; expected NAME=x,y,w,h")
    try:
        x, y, w, h = (int(v) for v in box.split(","))
    except ValueError:
        raise SystemExit(f"bad region numbers in {spec!r}; expected NAME=x,y,w,h")
    return name, (x, y, w, h)


def main() -> int:
    if len(sys.argv) < 4:
        print(__doc__)
        return 2

    before_p, after_p, *specs = sys.argv[1:]
    before = np.asarray(Image.open(before_p).convert("RGB")).astype(np.int16)
    after = np.asarray(Image.open(after_p).convert("RGB")).astype(np.int16)

    if before.shape != after.shape:
        raise SystemExit(f"size mismatch: {before.shape} vs {after.shape}")

    print(f"before : {before_p}")
    print(f"after  : {after_p}")
    print(f"frame  : {before.shape[1]}x{before.shape[0]}")
    print()

    changed_regions = 0
    for spec in specs:
        name, (x, y, w, h) = parse_region(spec)
        a = before[y:y + h, x:x + w]
        b = after[y:y + h, x:x + w]
        if a.size == 0:
            print(f"{name:<12} EMPTY CROP (out of bounds at {x},{y},{w},{h})")
            continue
        delta = np.abs(a - b)
        mad = delta.mean()
        pct = (delta.max(axis=2) > THRESHOLD).mean() * 100
        if pct > 1.0:
            changed_regions += 1
            verdict = "CHANGED"
        else:
            verdict = "untouched"
        print(f"{name:<12} mean-abs-diff={mad:7.2f}   pixels changed>{THRESHOLD}: {pct:6.2f}%   {verdict}")

    print()
    print(f"regions changed: {changed_regions} of {len(specs)}")
    print("Cross-check against how many people you asked to swap. A mismatch means the")
    print("face selector filtered someone out (see the gender/race rule in SKILL.md).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
