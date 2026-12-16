#!/usr/bin/env python3
"""Composite a Max-reference-style hero overlay (spec 2026-08-19).

Style target (Max's reference, miro 0*DVPtq19_F6lBcuUl.png):
  - bold WHITE sans-serif (Arial Black / Helvetica Black), ~60-70% of image width
  - thin BLACK stroke outline around the letters (stroke_width ~ w/350)
  - NO drop shadow, NO semi-transparent background band
  - centered horizontally, over the DARKEST / most uniform region (default),
    or force exact vertical center with --force-center (Max: "placed in the middle")

Usage:
  python3 hero-overlay-reference-style.py <base.jpg|png> <out.jpg|png> "HOOK TEXT" [--force-center]

Notes:
  - Keep the SAME overlay asset path the article markdown already references
    (e.g. assets/hero-overlay.jpg) so article text/hash does not change.
  - Verify afterwards: sha256(out) MUST differ from sha256(base), and the
    exported preview must reference the overlay asset (grep -c overlay).
  - PIL band-stddev sanity check: bottom-third stddev > ~18 indicates text present.
"""
import sys
from PIL import Image, ImageDraw, ImageFont

FONT_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial Black.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/Supplemental/HelveticaNeue.ttc",
    "/System/Library/Fonts/Helvetica.ttc",
]


def load_font(size):
    last = None
    for path in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(path, size)
        except Exception as e:
            last = e
    raise last


def find_dark_band(im, frac_center=0.6):
    """y (px) of the darkest horizontal band in the central area (35-62% height)."""
    w, h = im.size
    small = im.convert("L").resize((100, 56))
    sw, sh = small.size
    lo, hi = int(sh * 0.35), int(sh * 0.62)
    x0 = int(sw * (1 - frac_center) / 2)
    x1 = int(sw * (1 + frac_center) / 2)
    best_y, best_mean = lo, 255.0
    for bt in range(lo, hi - 2):
        mean = sum(small.getpixel((xx, yy))
                   for yy in range(bt, bt + 2) for xx in range(x0, x1)) / (2 * (x1 - x0))
        if mean < best_mean:
            best_mean, best_y = mean, bt
    return int(best_y / sh * h)


def main(base_path, out_path, hook, force_center=False):
    im = Image.open(base_path).convert("RGB")
    w, h = im.size
    draw = ImageDraw.Draw(im)

    size = int(w / (len(hook) * 0.62))
    font = load_font(size)
    while draw.textlength(hook, font=font) > w * 0.68 and size > 20:
        size -= 4
        font = load_font(size)
    tw = draw.textlength(hook, font=font)
    stroke = max(3, round(w / 350))

    if force_center:
        y = int(h * 0.45)
    else:
        y = max(int(h * 0.35), min(find_dark_band(im), int(h * 0.55)))
    x = (w - tw) / 2
    draw.text((x, y), hook, font=font, fill="white",
              stroke_width=stroke, stroke_fill="black")
    im.save(out_path, quality=92)
    print(f"overlay saved {out_path} ({w}x{h}, stroke={stroke}, size={size})")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    main(sys.argv[1], sys.argv[2], sys.argv[3],
         force_center="--force-center" in sys.argv)
