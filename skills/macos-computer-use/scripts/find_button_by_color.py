#!/usr/bin/env python3
"""Locate a coloured button in a computer_use capture by pixel scan.

Coordinates print in WINDOW-LOCAL space, i.e. the same space
computer_use(coordinate=[x, y]) expects. No subtraction needed: the capture
PNG is 1:1 with the window.

Usage:
  python3 find_button_by_color.py shot.png
  python3 find_button_by_color.py shot.png --region 1050 550 1300 800
  python3 find_button_by_color.py shot.png --preset purple

Presets cover the common accent fills. A plain scan with no region returns
the widest matching cluster, which is usually a progress bar; pass --region
(y0 y1 x0 x1) around the footer where the action button sits.
"""
import argparse
import sys

from PIL import Image

PRESETS = {
    # name: (r_min, g_min, b_min, r_max, g_max, b_max, min_blue_minus_green)
    "purple": (120, 0, 180, 200, 170, 255, 60),
    "blue": (0, 60, 180, 120, 160, 255, 60),
    "green": (0, 120, 60, 140, 220, 160, 0),
    "red": (150, 0, 0, 255, 110, 110, 0),
}


def matches(rgb, preset):
    r, g, b = rgb
    r_min, g_min, b_min, r_max, g_max, b_max, bdg = PRESETS[preset]
    return (r_min <= r <= r_max and g_min <= g <= g_max
            and b_min <= b <= b_max and (b - g) >= bdg)


def scan(path, preset, region):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    px = im.load()
    y0, y1, x0, x1 = region if region else (0, h, 0, w)
    xs, ys = [], []
    for y in range(max(0, y0), min(h, y1)):
        for x in range(max(0, x0), min(w, x1)):
            if matches(px[x, y], preset):
                xs.append(x)
                ys.append(y)
    if not xs:
        return None
    return min(xs), min(ys), max(xs), max(ys), len(xs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--preset", default="purple", choices=sorted(PRESETS))
    ap.add_argument("--region", nargs=4, type=int, metavar=("Y0", "Y1", "X0", "X1"))
    args = ap.parse_args()
    box = scan(args.image, args.preset, args.region)
    if not box:
        print("no match in region; widen --region or try another --preset")
        return 1
    x0, y0, x1, y1, n = box
    print(f"bbox=({x0},{y0})-({x1},{y1}) pixels={n} "
          f"center=[{(x0 + x1) // 2}, {(y0 + y1) // 2}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
