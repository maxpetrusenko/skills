#!/usr/bin/env python3
"""Procedural linocut stills, no image model. Three flat inks, hard hand-cut edges, gouge marks, no text, no people.
Coordinates are logical 1080x1920; output 1296x2304 so a camera push never softens. Same seeds give the same print."""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, SS = 1080, 1920, 2.4
PAPER, INK, VERM = (239, 229, 204), (19, 17, 14), (210, 53, 26)
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "stills_v2")


def k(p):
    return [(x * SS, y * SS) for x, y in p]


class Plate:
    """One colour plate: an L mask at supersampled size."""

    def __init__(self):
        self.im = Image.new("L", (int(W * SS), int(H * SS)), 0)
        self.d = ImageDraw.Draw(self.im)

    def poly(self, p, v=255):
        self.d.polygon(k(p), fill=v)

    def rect(self, x0, y0, x1, y1, v=255):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], v)

    def ell(self, cx, cy, rx, ry, v=255):
        self.d.ellipse([(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS], fill=v)

    def line(self, pts, w, v=255):
        self.d.line(k(pts), fill=v, width=int(w * SS), joint="curve")

    def gouge(self, x0, y0, x1, y1, w, v=255, bend=0.0):
        """Tapered lens: the mark a V-gouge leaves."""
        n, L = 10, math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        a, b = [], []
        for i in range(n + 1):
            t = i / n
            c = math.sin(math.pi * t) * bend * L
            hw = w / 2 * math.sin(math.pi * t) ** 0.6
            mx, my = x0 + (x1 - x0) * t + nx * c, y0 + (y1 - y0) * t + ny * c
            a.append((mx + nx * hw, my + ny * hw))
            b.append((mx - nx * hw, my - ny * hw))
        self.poly(a + b[::-1], v)

    def arc(self, cx, cy, r, a0, a1, w, v=255, ry=None):
        ry = ry or r
        n, a, b = 28, [], []
        for i in range(n + 1):
            t = i / n
            ang = math.radians(a0 + (a1 - a0) * t)
            hw = w / 2 * (0.35 + 0.65 * math.sin(math.pi * t))
            a.append((cx + (r + hw) * math.cos(ang), cy + (ry + hw) * math.sin(ang)))
            b.append((cx + (r - hw) * math.cos(ang), cy + (ry - hw) * math.sin(ang)))
        self.poly(a + b[::-1], v)

    def mask(self, p):
        m = Plate()
        m.poly(p)
        return m

    def stamp(self, other, clip=None, v=255):
        src = other.im if clip is None else Image.composite(other.im, Image.new("L", other.im.size, 0), clip.im)
        self.im.paste(v, (0, 0), src)
        self.d = ImageDraw.Draw(self.im)


def hatch(rng, x0, y0, x1, y1, angle, step, length, w, jitter=0.35, drop=0.12, bend=0.03):
    """Rows of gouge marks across a box. Returned as a plate so the caller can clip it."""
    h = Plate()
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    cx, cy, R = (x0 + x1) / 2, (y0 + y1) / 2, math.hypot(x1 - x0, y1 - y0) / 2 + length
    v = -R
    while v < R:
        u = -R + rng.uniform(0, length)
        while u < R:
            L = length * rng.uniform(0.55, 1.3)
            if rng.random() > drop:
                ox, oy = rng.normal(0, step * jitter), rng.normal(0, step * jitter)
                ax, ay = cx + u * ca - v * sa + ox, cy + u * sa + v * ca + oy
                h.gouge(ax, ay, ax + L * ca, ay + L * sa, w * rng.uniform(0.6, 1.25), bend=rng.uniform(-bend, bend))
            u += L * rng.uniform(1.08, 1.5)
        v += step
    return h


def chatter(rng, plate, boxes, n, lmin=10, lmax=46, wmin=1.2, wmax=2.6, angle=None):
    """Stray marks the gouge leaves in cleared areas. That's what makes black read as carved, not as a fill."""
    for _ in range(n):
        x0, y0, x1, y1 = boxes[rng.integers(len(boxes))]
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        a = math.radians((angle if angle is not None else rng.uniform(0, 180)) + rng.normal(0, 8))
        L = rng.uniform(lmin, lmax)
        plate.gouge(x, y, x + L * math.cos(a), y + L * math.sin(a), rng.uniform(wmin, wmax), bend=rng.uniform(-.05, .05))


def cut(plate, seed, wobble=0.15, blur=2.2):
    """Hand-cut edges: blur, push by low-frequency noise, threshold. Output is hard-edged, with no gradient."""
    a = np.asarray(plate.im.filter(ImageFilter.GaussianBlur(blur * SS / 2.4)), dtype=np.float32) / 255
    rng = np.random.default_rng(seed)
    hh, ww = a.shape
    def n(scale, amp):
        g = rng.standard_normal((hh // scale + 2, ww // scale + 2)).astype(np.float32)
        im = Image.fromarray(g).resize((ww, hh), Image.BICUBIC)
        return np.asarray(im) * amp
    return (a + n(9, wobble * .5) + n(28, wobble * .35)) > 0.5


def press(name, paper, verm=None, seed=1, extra=None):
    """Prints the plates: ink ground, paper, spot colour, then salt in the solids. Flat inks only."""
    p = cut(paper, seed)
    v = cut(verm, seed + 1) if verm else np.zeros_like(p)
    rgb = np.empty(p.shape + (3,), np.float32)
    rgb[...] = INK
    rgb[p] = PAPER
    rgb[v] = VERM
    rng = np.random.default_rng(seed + 2)
    salt = np.asarray(Image.fromarray(rng.random((p.shape[0] // 3, p.shape[1] // 3)).astype(np.float32)).resize(p.shape[::-1], Image.BILINEAR))
    rgb[(salt > 0.875) & p & ~v] = INK
    rgb[(salt > 0.885) & v] = INK
    im = Image.fromarray(rgb.astype(np.uint8)).resize((1296, 2304), Image.LANCZOS)
    OUT.mkdir(exist_ok=True)
    im.save(OUT / f"{name}.png", optimize=False)
    return im


def layer(name, paper=None, verm=None, ink=None, seed=1, size=(1296, 2304)):
    """A transparent overlay for pieces that move in the browser."""
    h, w = int(H * SS), int(W * SS)
    rgba = np.zeros((h, w, 4), np.uint8)
    for plate, col in ((ink, INK), (paper, PAPER), (verm, VERM)):
        if plate is not None:
            m = cut(plate, seed)
            seed += 1
            rgba[m] = (*col, 255)
    Image.fromarray(rgba).resize(size, Image.LANCZOS).save(OUT / f"{name}.png")


# --- pieces ---------------------------------------------------------------------------------------------------------
BL, BR, FL, FR = (262, 560), (818, 560), (150, 1170), (930, 1170)      # drawer rim, from above
IBL, IBR, IFL, IFR = (322, 616), (758, 616), (262, 1160), (818, 1160)  # floor


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def wood(rng, plate, poly, box, angle, step=15, length=120, w=4.2, drop=.1):
    plate.stamp(hatch(rng, *box, angle, step, length, w, drop=drop), clip=plate.mask(poly))


def drawer(rng, paper):
    """Wooden catalogue drawer from above. Walls and front are carved, floor is cleared black."""
    lw = [BL, IBL, IFL, FL]
    rw = [BR, IBR, IFR, FR]
    bw = [BL, BR, IBR, IBL]
    wood(rng, paper, lw, (150, 560, 322, 1170), 96, step=13, length=110, w=4.8)
    wood(rng, paper, rw, (758, 560, 930, 1170), 84, step=13, length=110, w=4.8)
    wood(rng, paper, bw, (262, 560, 818, 616), 0, step=11, length=90, w=4.2)
    for a, b in ((BL, BR), (BL, FL), (BR, FR), (IBL, IBR), (IBL, IFL), (IBR, IFR)):
        paper.line([a, b], 5)
    # front panel, seen face on: one solid paper block with black grain cut into it
    paper.rect(118, 1170, 962, 1338)
    grain = hatch(rng, 118, 1170, 962, 1338, 0, 19, 150, 4.5, drop=.18)
    paper.stamp(grain, clip=paper.mask([(118, 1170), (962, 1170), (962, 1338), (118, 1338)]), v=0)
    # brass label holder, left blank on purpose, and a pull
    paper.rect(404, 1192, 676, 1262, 0)
    paper.rect(416, 1204, 664, 1250)
    paper.ell(540, 1298, 25, 25, 0)
    paper.ell(540, 1296, 14, 14)
    chatter(rng, paper, [(330, 630, 750, 1150)], 46, 10, 34, angle=90)


def card_shape():
    # exactly one flat card. It has no edge thickness and nothing under it, so it can't read as a stack.
    return [(404, 700), (676, 700), (712, 1096), (368, 1096)]


def index_card(rng, verm, paper):
    c = card_shape()
    paper.poly([(c[0][0] - 9, c[0][1] - 9), (c[1][0] + 9, c[1][1] - 9), (c[2][0] + 9, c[2][1] + 9), (c[3][0] - 9, c[3][1] + 9)], 0)
    verm.poly(c)
    # ruled lines gouged out of the spot colour, showing black
    for i, t in enumerate(np.linspace(.13, .86, 7)):
        a, b = lerp(c[0], c[3], t), lerp(c[1], c[2], t)
        if i == 0:
            verm.line([(a[0] + 16, a[1]), (b[0] - 16, b[1])], 7, 0)
            continue
        cut_to = rng.uniform(.84, .97)
        verm.gouge(a[0] + 16, a[1], a[0] + (b[0] - a[0]) * cut_to, a[1], 5.5, 0)


def s1(name="S1", seed=11):
    rng = np.random.default_rng(seed)
    paper, verm = Plate(), Plate()
    chatter(rng, paper, [(0, 0, 1080, 550), (0, 560, 110, 1340), (970, 560, 1080, 1340)], 60, 16, 60, 1.6, 3, angle=0)
    drawer(rng, paper)
    index_card(rng, verm, paper)
    press(name, paper, verm, seed)


def s2(seed=21):
    rng = np.random.default_rng(seed)
    paper, verm = Plate(), Plate()
    chatter(rng, paper, [(0, 290, 1080, 960)], 40, 16, 60, 1.6, 3, angle=90)
    # empty office chair pushed back: back, seat, post, five-star base, casters
    back = [(420, 318), (660, 318), (660, 580), (420, 580)]
    wood(rng, paper, back, (420, 318, 660, 580), 90, step=19, length=80, w=4.6, drop=.2)
    for q, r in ((back[1], back[2]), (back[3], back[0]), (back[2], back[3])):
        paper.line([q, r], 7)
    paper.arc(540, 330, 120, 180, 360, 10, ry=26)
    paper.rect(522, 580, 558, 640)
    # seat is a solid cushion with a dark front lip, arms come down onto it
    paper.poly([(378, 640), (702, 640), (740, 700), (340, 700)])
    paper.line([(350, 712), (730, 712)], 7, 0)
    paper.line([(420, 490), (362, 490), (362, 640)], 13)
    paper.line([(660, 490), (718, 490), (718, 640)], 13)
    paper.rect(528, 708, 552, 806)
    for x, y in ((372, 880), (452, 898), (540, 906), (628, 898), (708, 880)):
        paper.line([(540, 806), (x, y)], 13)
        paper.ell(x, y + 14, 20, 17)
        paper.ell(x, y + 14, 8, 7, 0)
    # desk in the same view: far edge, raking sides, carved front. The surface stays clear for the mouse.
    paper.line([(238, 980), (842, 980)], 8)
    paper.line([(238, 980), (84, 1272)], 8)
    paper.line([(842, 980), (996, 1272)], 8)
    paper.rect(60, 1272, 1020, 1338)
    paper.stamp(hatch(rng, 60, 1272, 1020, 1338, 0, 17, 150, 4.2, drop=.2), clip=paper.mask([(60, 1272), (1020, 1272), (1020, 1338), (60, 1338)]), v=0)
    chatter(rng, paper, [(250, 1000, 340, 1260), (800, 1000, 900, 1260)], 16, 30, 70, 1.6, 3, angle=0)
    # the mouse, about a quarter of the frame wide, seen the way the desk is seen
    mx, my = 600, 1138
    paper.ell(mx, my, 132, 78)
    paper.line([(mx, my - 76), (mx, my - 18)], 6, 0)
    paper.arc(mx, my, 92, 200, 340, 6, 0, ry=38)
    paper.ell(mx, my - 46, 12, 18, 0)
    paper.ell(mx, my - 46, 6, 10)
    sh = hatch(rng, mx + 30, my, mx + 134, my + 80, 18, 15, 46, 5.5, drop=.1)
    paper.stamp(sh, clip=paper.mask([(mx + 34, my + 4), (mx + 136, my + 4), (mx + 136, my + 82), (mx + 34, my + 82)]), v=0)
    paper.line([(mx, my - 78), (mx + 8, my - 104), (mx - 12, my - 124), (mx + 4, my - 146)], 7)
    # one-sided trail: where it came from, not a vibration
    for i, (x0, x1, y, w) in enumerate(((440, 340, 1158, 15), (316, 240, 1130, 13), (222, 170, 1104, 11))):
        verm.gouge(x0, y, x1, y - 22, w, bend=.04)
        verm.gouge(x0 - 8, y + 34, x1 + 4, y + 8, w * .8, bend=.04)
    press("S2", paper, verm, seed)


MIC = (540, 600)


def s3(seed=31):
    rng = np.random.default_rng(seed)
    paper = Plate()
    chatter(rng, paper, [(0, 0, 1080, 1110)], 60, 16, 60, 1.6, 3, angle=90)
    cx, cy = MIC
    # floor: boards running to one vanishing point, cut as long gouges
    vp = (540, 860)
    for x in np.linspace(-1200, 2280, 34):
        paper.gouge(vp[0] + (x - vp[0]) * .19, 1130, x, 1920, 13, bend=rng.uniform(-.006, .006))
    paper.rect(0, 1120, 1080, 1130)
    # stand
    paper.ell(540, 1262, 178, 40)
    paper.ell(540, 1258, 150, 28, 0)
    paper.ell(540, 1258, 34, 12)
    paper.rect(530, 760, 550, 1258)
    paper.rect(504, 880, 576, 898)
    # yoke and neck
    paper.rect(516, 712, 564, 780)
    paper.arc(540, 690, 116, 22, 158, 14)
    # head: pill with cut slats
    paper.ell(cx, cy - 72, 96, 76)
    paper.ell(cx, cy + 72, 96, 76)
    paper.rect(cx - 96, cy - 72, cx + 96, cy + 72)
    for y in range(cy - 122, cy + 126, 22):
        if abs(y - cy) < 16:
            continue
        half = 84 if abs(y - cy) < 92 else 60
        paper.gouge(cx - half, y, cx + half, y, 9.5, 0)
    paper.rect(cx - 96, cy - 13, cx + 96, cy + 13, 0)
    paper.rect(cx - 96, cy - 7, cx + 96, cy + 7)
    press("S3", paper, None, seed)
    for i, r in enumerate((172, 236, 300)):
        v = Plate()
        for a0 in range(0, 360, 60):
            d = rng.uniform(-5, 5)
            v.arc(cx, cy, r, a0 + 5 + d, a0 + 55 + d, 22 - i * 3)
        layer(f"ring{i}", verm=v, seed=seed + 5 + i)


def s4(seed=41):
    rng = np.random.default_rng(seed)
    paper, verm = Plate(), Plate()
    chatter(rng, paper, [(0, 0, 90, 1340), (990, 0, 1080, 1340), (0, 0, 1080, 270)], 40, 16, 60, 1.6, 3, angle=90)
    drawer(rng, paper)
    index_card_low(rng, verm, paper)
    # shutter: clear everything behind it first
    x0, x1, top, bar = 150, 930, 296, 760
    paper.rect(x0 - 40, top - 16, x1 + 40, bar + 52, 0)
    # side rails and head box
    for rx in (x0 - 30, x1 + 2):
        paper.rect(rx, top - 8, rx + 28, 1000)
        paper.stamp(hatch(rng, rx, top, rx + 28, 1000, 90, 9, 70, 3.2), clip=paper.mask([(rx, top), (rx + 28, top), (rx + 28, 1000), (rx, 1000)]), v=0)
    paper.rect(x0 - 40, top - 16, x1 + 40, top + 28)
    # six wide slats, the black gap between them is what says "shutter"
    n, g = 6, 16
    sh = (bar - (top + 40) - g * (n - 1)) / n
    y = top + 40
    for _ in range(n):
        paper.rect(x0 + 6, y, x1 - 6, y + sh)
        paper.gouge(x0 + 24, y + sh - 12, x1 - 24, y + sh - 12, 6, 0)
        paper.stamp(hatch(rng, x0 + 6, y + 6, x1 - 6, y + sh - 18, 0, 13, 100, 2.8, drop=.5), clip=paper.mask([(x0 + 6, y + 6), (x1 - 6, y + 6), (x1 - 6, y + sh - 18), (x0 + 6, y + sh - 18)]), v=0)
        y += sh + g
    # bottom bar with a U handle
    paper.rect(x0 + 2, bar, x1 - 2, bar + 34)
    paper.line([(474, bar + 34), (474, bar + 66), (606, bar + 66), (606, bar + 34)], 13)
    press("S4", paper, verm, seed)
    # the click: one solid pointer whose tip lands on a slat. It lives in the browser, so it can drop and stop.
    tip = (540, 690)
    arrow = [(0, 0), (0, 150), (36, 116), (62, 180), (92, 168), (66, 104), (116, 104)]
    a = math.radians(158)
    cx0, cy0 = 44, 96
    def P(q, s=1.5):
        x, y = cx0 + (q[0] - cx0) * s, cy0 + (q[1] - cy0) * s
        return (tip[0] + (x * math.cos(a) - y * math.sin(a)) * 1.5, tip[1] + (x * math.sin(a) + y * math.cos(a)) * 1.5)
    edge, fill = Plate(), Plate()
    edge.poly([P(q, 1.3) for q in arrow])
    fill.poly([P(q, 1.0) for q in arrow])
    h, w = edge.im.size[1], edge.im.size[0]
    rgba = np.zeros((h, w, 4), np.uint8)
    rgba[cut(edge, seed + 6, blur=1.0)] = (*INK, 255)
    rgba[cut(fill, seed + 7, blur=1.0)] = (*PAPER, 255)
    Image.fromarray(rgba).resize((1296, 2304), Image.LANCZOS).save(OUT / "cursor.png")
    im = Plate()
    for ang, r0, r1 in ((200, 34, 92), (235, 30, 84), (-20, 34, 96), (20, 36, 88), (160, 38, 90)):
        c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        im.gouge(tip[0] + r0 * c, tip[1] + r0 * s_ * .55 + 8, tip[0] + r1 * c, tip[1] + r1 * s_ * .55 + 8, 11)
    layer("impact", ink=im, seed=seed + 8)


def index_card_low(rng, verm, paper):
    # same card, the visible part under the bar: one sheet on the floor
    c = [(400, 852), (680, 852), (706, 1132), (374, 1132)]
    paper.poly([(c[0][0] - 9, c[0][1] - 9), (c[1][0] + 9, c[1][1] - 9), (c[2][0] + 9, c[2][1] + 9), (c[3][0] - 9, c[3][1] + 9)], 0)
    verm.poly(c)
    for t in np.linspace(.16, .84, 5):
        a, b = lerp(c[0], c[3], t), lerp(c[1], c[2], t)
        verm.gouge(a[0] + 16, a[1], b[0] - 16, a[1], 5.5, 0)


def s5(seed=51):
    rng = np.random.default_rng(seed)
    paper, verm = Plate(), Plate()
    chatter(rng, paper, [(0, 0, 1080, 300)], 30, 16, 60, 1.6, 3, angle=90)
    # blank end wall
    paper.rect(428, 300, 652, 408)
    # twenty steps, climbing away. Spacing and width shrink with distance. Bottom sits just above the caption.
    n = 20
    def geom(i):
        t = i / n
        y = 1340 - 932 * (1 - (1 - t) ** 1.28)
        half = 345 - 233 * (1 - (1 - t) ** 1.28)
        return y, half
    for i in range(n):
        y0, h0 = geom(i)
        y1, h1 = geom(i + 1)
        mid = y0 + (y1 - y0) * (1.0 if i == n - 1 else .52)                    # tread takes the upper part of the band, riser stays black
        pl = verm if i == n - 1 else paper
        pl.poly([(540 - h1, y1), (540 + h1, y1), (540 + h0 * .985, mid), (540 - h0 * .985, mid)])
        if i < n - 1 and (y0 - y1) > 16:
            for _ in range(3 + int((y0 - y1) / 12)):
                x = rng.uniform(-h0 * .85, h0 * .7)
                yy = rng.uniform(y1 + 3, mid - 3)
                paper.gouge(540 + x, yy, 540 + x + rng.uniform(60, 180) * h0 / 345, yy, 3.4, 0)
    verm.poly([(418, 408), (662, 408), (672, 446), (408, 446)])
    # side walls, cut as raking lines toward the end wall
    for s in (-1, 1):
        for j in range(9):
            x0 = 540 + s * (380 + j * 44)
            paper.gouge(x0, 1340 - j * 8, 540 + s * (136 + j * 10), 410 - j * 16, 5.5, bend=.002)
    # bare bulb, paper only, no halo
    paper.line([(760, 0), (760, 330)], 5)
    paper.ell(760, 372, 34, 42)
    paper.rect(746, 318, 774, 340)
    press("S5", paper, verm, seed)


def s6(seed=61):
    rng = np.random.default_rng(seed)
    paper, verm = Plate(), Plate()
    chatter(rng, paper, [(0, 520, 100, 1340), (980, 520, 1080, 1340)], 30, 16, 60, 1.6, 3, angle=90)
    drawer(rng, Plate())
    drawer_no_chatter(rng, paper)
    # shutter rolled away: a drum above the frame's feed crop, rails down the sides
    paper.rect(50, 150, 1030, 268)
    for y in range(164, 262, 24):
        paper.gouge(62, y, 1018, y, 9, 0)
    paper.rect(50, 268, 76, 540)
    paper.rect(1004, 268, 1030, 540)
    # nothing on the floor: one flat vermilion. Empty has to read as empty.
    verm.poly([IBL, IBR, IFR, IFL])
    press("S6", paper, verm, seed)


def drawer_no_chatter(rng, paper):
    s = np.random.default_rng(int(rng.integers(1 << 30)))
    keep = chatter
    globals()["chatter"] = lambda *a, **k: None
    try:
        drawer(s, paper)
    finally:
        globals()["chatter"] = keep


def s8(seed=81):
    """Rough-cut paper card on the same black ground, so the real table stays in the world."""
    rng = np.random.default_rng(seed)
    paper = Plate()
    chatter(rng, paper, [(0, 0, 1080, 280), (0, 280, 90, 1340), (990, 280, 1080, 1340)], 50, 16, 60, 1.6, 3, angle=90)
    paper.poly([(96, 292), (986, 286), (992, 1346), (88, 1352)])
    press("S8", paper, None, seed)


if __name__ == "__main__":
    s1(); s2(); s3(); s4(); s5(); s6(); s8()
