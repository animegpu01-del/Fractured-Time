"""Background builder C: Drowned City (sunken city beneath a light-streaked sea)."""
from __future__ import annotations

import math
import random

from .pixelkit import Canvas, glow, star4, with_alpha
from .palettes import DROWNED as DR
from .bg_common import (W, H, band_grad, blend_px, fog, tint_poly, add_stars, periodic_ridge, ridge_y,
                        draw_ridge, cloud, dead_tree, pine, foliage, tower, arch_frame, gear_shape,
                        bubble, crystal, wisp, fern)


def _kelp(c: Canvas, x: float, base: float, h: float, col, hi, tip=None, seed: int = 0, dx: float = 0,
          w: int = 3, leaf: bool = True, sway: float = 1.0) -> None:
    rng = random.Random(seed)
    cx = x + dx
    ph = rng.random() * math.tau
    pts = []
    for j in range(0, int(h), 4):
        px_ = cx + math.sin(j * 0.055 + ph) * 7 * sway * (j / h) + math.sin(j * 0.16 + ph) * 1.6
        pts.append((px_, base - j))
    c.line(pts, col, w)
    for j, (qx, qy) in enumerate(pts):
        c.px(qx - 1, qy, hi)
        if leaf and j % 2 == 1 and j > 1:
            sgn = -1 if j % 4 == 1 else 1
            c.line([(qx, qy), (qx + sgn * 7, qy - 3)], hi if j % 3 == 0 else col, 2)
            c.px(qx + sgn * 8, qy - 4, hi)
            c.px(qx + sgn * 5, qy - 1, hi)
    if tip is not None and pts:
        c.px(pts[-1][0], pts[-1][1] - 1, tip)
        c.px(pts[-1][0], pts[-1][1] - 2, tip)


def _coral_tree(c: Canvas, x: float, base: float, h: float, col, hi, tip, dx: float = 0, seed: int = 1,
                thick: float = 5, depth: int = 3) -> None:
    rng = random.Random(seed)

    def br(px, py, ang, ln, th, d):
        if ln < 4 or d > depth:
            return
        nx, ny = px + math.cos(ang) * ln, py + math.sin(ang) * ln
        c.line([(px, py), (nx, ny)], col, max(1, int(round(th))))
        if th > 2.5:
            c.line([(px + 1, py), (nx + 1, ny)], hi, 1)
        if d == depth:
            c.ellipse((nx - 2.6, ny - 2.6, nx + 2.6, ny + 2.6), tip)
            c.px(nx - 1, ny - 1, hi)
            return
        kids = 3 if d == 0 else 2
        for k in range(kids):
            spread = (k - (kids - 1) / 2.0) * 0.78 + rng.uniform(-0.14, 0.14)
            br(nx, ny, ang + spread, ln * rng.uniform(0.62, 0.8), th * 0.62, d + 1)
        if d == 1:
            c.px(nx + 2, ny - 1, tip); c.px(nx - 3, ny + 1, tip)

    br(x + dx, base, -math.pi / 2, h * 0.42, thick, 0)


def _fish(c: Canvas, x: float, y: float, s: float, col, hi=None, dx: float = 0, flip: int = 1) -> None:
    cx = x + dx
    f = flip
    pts = [(cx - f * s, y), (cx - f * s * 0.2, y - s * 0.45), (cx + f * s * 0.7, y - s * 0.22), (cx + f * s * 1.3, y - s * 0.55),
           (cx + f * s * 1.1, y), (cx + f * s * 1.3, y + s * 0.55), (cx + f * s * 0.7, y + s * 0.22), (cx - f * s * 0.2, y + s * 0.45)]
    c.poly(pts, col)
    if hi is not None:
        c.line([(cx - f * s * 0.6, y - s * 0.2), (cx + f * s * 0.5, y - s * 0.22)], hi, 1)
        c.px(cx - f * s * 0.55, y - s * 0.1, hi)


def _manta(c: Canvas, x: float, y: float, s: float, col, hi=None, dx: float = 0) -> None:
    cx = x + dx
    c.poly([(cx, y - s * 0.1), (cx + s * 0.32, y - s * 0.3), (cx + s * 0.8, y - s * 0.16), (cx + s * 1.12, y + s * 0.02),
            (cx + s * 0.55, y + s * 0.06), (cx + s * 0.2, y + s * 0.2), (cx, y + s * 0.12),
            (cx - s * 0.2, y + s * 0.2), (cx - s * 0.55, y + s * 0.06), (cx - s * 1.12, y + s * 0.02),
            (cx - s * 0.8, y - s * 0.16), (cx - s * 0.32, y - s * 0.3)], col)
    c.line([(cx, y + s * 0.1), (cx + s * 0.05, y + s * 0.62)], col, 1)
    c.line([(cx - s * 0.05, y - s * 0.12), (cx + s * 0.1, y - s * 0.26)], hi or col, 1)
    c.line([(cx - s * 0.55, y - s * 0.12), (cx - s * 0.15, y - s * 0.24)], hi or col, 1)


def bg_drowned():
    # ------------------------------------------------------------------ SKY
    sky = band_grad([(0.0, DR["DEEP4"]), (0.07, DR["DEEP3"]), (0.24, DR["DEEP2"]), (0.46, DR["DEEP1"]),
                     (0.66, DR["DEEP0"]), (1.0, DR["DEEP0"])], sharp=1.3)
    # surface shimmer
    for x in range(W):
        wave = 5 + math.sin(x * 0.075) * 2.4 + math.sin(x * 0.027 + 1.2) * 2.2
        for y in range(0, 16):
            if y < wave - 3:
                col = DR["TEAL4"]
            elif y < wave:
                col = DR["TEAL3"] if (x + y) % 3 else DR["PEARL1"]
            elif y < wave + 2:
                col = DR["TEAL2"]
            elif y < wave + 5:
                col = DR["DEEP4"] if (x + y) % 2 else DR["TEAL2"]
            else:
                break
            sky.px(x, y, col)
    glow(sky, 220, 4, 170, DR["TEAL4"], 0.26, 5, seed=3)
    glow(sky, 110, 8, 90, DR["GLOW2"], 0.14, 4, seed=4)
    glow(sky, 390, 8, 100, DR["TEAL4"], 0.16, 4, seed=5)
    # god rays
    tint_poly(sky, [(140, 8), (186, 8), (290, 250), (110, 250)], DR["TEAL4"], 64, density=0.20, seed=1)
    tint_poly(sky, [(190, 8), (222, 8), (420, 270), (320, 270)], DR["GLOW2"], 46, density=0.17, seed=2)
    tint_poly(sky, [(50, 8), (86, 8), (56, 270), (-40, 270)], DR["TEAL3"], 58, density=0.20, seed=3)
    tint_poly(sky, [(290, 8), (336, 8), (540, 270), (424, 270)], DR["TEAL3"], 54, density=0.18, seed=4)
    tint_poly(sky, [(108, 8), (132, 8), (160, 270), (52, 270)], DR["TEAL2"], 48, density=0.16, seed=5)
    tint_poly(sky, [(346, 8), (372, 8), (470, 270), (392, 270)], DR["GLOW1"], 36, density=0.14, seed=6)
    # caustic glints near the surface
    rc = random.Random(9)
    for k in range(26):
        cx = rc.randint(0, W - 1); cy = rc.randint(10, 46); ln = rc.randint(6, 18)
        for dx in (-W, 0, W):
            sky.line([(cx + dx, cy), (cx + dx + ln / 2, cy + (k % 3) - 1), (cx + dx + ln, cy)], DR["TEAL3"] if k % 2 else DR["TEAL4"], 1)
            sky.px(cx + dx + ln / 2, cy + (k % 3) - 1, DR["PEARL1"])
    # suspended silt & far bubbles
    for k in range(120):
        bx = rc.randint(0, W - 1); by = rc.randint(24, 220)
        sky.px(bx, by, DR["DEEP3"] if by < 90 else DR["DEEP2"])

    # ------------------------------------------------------------------ FAR
    far = Canvas(W, H)
    rf = random.Random(21)
    ys_min = periodic_ridge(rf, W, 190, 34, harmonics=((1, 0.45), (2, 0.32), (3, 0.2), (5, 0.12), (8, 0.07)))
    draw_ridge(far, ys_min, DR["DEEP1"], rim=DR["DEEP3"], rim2=DR["DEEP2"])
    # far rays over the skyline
    tint_poly(far, [(160, 20), (200, 20), (300, 210), (150, 210)], DR["TEAL3"], 30, density=0.35, seed=11)
    tint_poly(far, [(300, 20), (330, 20), (440, 210), (350, 210)], DR["GLOW1"], 26, density=0.3, seed=12)

    def wrap(fn):
        for dx in (-W, 0, W):
            fn(dx)

    # sunken city skyline
    def city(dx):
        # leaning tower left
        tower(far, 46, 204, 24, 78, DR["DEEP1"], hi=DR["DEEP2"], lo=DR["DEEP0"], roof=DR["DEEP1"], roof_h=26, spire=True,
              wins=[(0, 22, 3, 8, 2), (0, 46, 3, 8, 1)], win_col=DR["GLOW0"], win_col2=DR["GLOW1"], dx=dx)
        # dome
        cx = 118 + dx; by = 200
        far.poly([(cx - 26, by), (cx - 24, by - 14), (cx - 14, by - 30), (cx, by - 36), (cx + 14, by - 30), (cx + 24, by - 14), (cx + 26, by)], DR["DEEP1"])
        far.rect((cx - 26, by - 12, cx + 26, by + 8), DR["DEEP1"])
        far.line([(cx - 24, by - 14), (cx - 14, by - 30), (cx, by - 36)], DR["DEEP2"], 1)
        far.line([(cx, by - 36), (cx, by - 48)], DR["DEEP1"], 2); far.px(cx, by - 50, DR["TEAL2"]); far.px(cx, by - 48, DR["DEEP2"])
        for k in (-14, -5, 5, 14):
            far.line([(cx + k, by - 6), (cx + k * 0.7, by - 26 + abs(k))], DR["DEEP0"], 1)
        for k in (-16, -6, 6, 16):
            far.rect((cx + k - 1, by - 2, cx + k + 1, by + 4), DR["GLOW0"])
        # row of pillars
        for px_ in (156, 172, 186):
            far.rect((px_ + dx - 4, 150 + (px_ % 3) * 6, px_ + dx + 4, 204), DR["DEEP1"])
            far.line([(px_ + dx - 4, 150 + (px_ % 3) * 6), (px_ + dx - 4, 204)], DR["DEEP2"], 1)
            far.rect((px_ + dx - 6, 146 + (px_ % 3) * 6, px_ + dx + 6, 150 + (px_ % 3) * 6), DR["DEEP1"])
        # tall spire
        tower(far, 222, 206, 18, 104, DR["DEEP1"], hi=DR["DEEP2"], lo=DR["DEEP0"], roof=DR["DEEP1"], roof_h=40, spire=True,
              wins=[(0, 18, 3, 9, 3), (0, 44, 3, 8, 2), (0, 70, 3, 8, 1)], win_col=DR["GLOW0"], win_col2=DR["GLOW1"], dx=dx)
        # twin towers
        tower(far, 262, 206, 20, 86, DR["DEEP1"], hi=DR["DEEP2"], lo=DR["DEEP0"], roof=DR["DEEP1"], roof_h=30, spire=True,
              wins=[(0, 20, 3, 8, 2), (0, 46, 3, 8, 3)], win_col=DR["GLOW0"], win_col2=DR["GLOW1"], dx=dx)
        tower(far, 290, 206, 18, 72, DR["DEEP1"], hi=DR["DEEP2"], lo=DR["DEEP0"], roof=DR["DEEP1"], roof_h=26, spire=True,
              wins=[(0, 24, 3, 8, 1), (0, 44, 3, 8, 2)], win_col=DR["GLOW0"], win_col2=DR["GLOW1"], dx=dx)
        # grand broken tower with glowing rose window
        cx = 358 + dx
        tower(far, 358, 206, 38, 112, DR["DEEP1"], hi=DR["DEEP2"], lo=DR["DEEP0"], roof=DR["DEEP1"], roof_h=0, crenels=0, wins=[], dx=dx)
        far.poly([(cx - 21, 94), (cx - 12, 106), (cx - 4, 98), (cx + 6, 112), (cx + 14, 102), (cx + 21, 108), (cx + 21, 92)], DR["DEEP1"])
        far.ellipse((cx - 9, 112, cx + 9, 130), DR["DEEP0"])
        far.ellipse((cx - 7, 114, cx + 7, 128), DR["GLOW0"])
        far.ellipse((cx - 4, 117, cx + 4, 125), DR["GLOW1"])
        far.line([(cx, 114), (cx, 128)], DR["DEEP0"], 1); far.line([(cx - 7, 121), (cx + 7, 121)], DR["DEEP0"], 1)
        far.px(cx, 120, DR["GLOW2"])
        glow(far, cx, 121, 22, DR["GLOW1"], 0.3, 4, seed=31)
        # broken arch
        arch_frame(far, 412, 208, 44, 70, DR["DEEP1"], hi=DR["DEEP2"], lo=DR["DEEP0"], thickness=6, jag=7, seed=5, dx=dx)
        # small far dome
        cx = 462 + dx; by = 202
        far.poly([(cx - 22, by), (cx - 20, by - 10), (cx - 10, by - 22), (cx, by - 26), (cx + 10, by - 22), (cx + 20, by - 10), (cx + 22, by)], DR["DEEP1"])
        far.line([(cx - 20, by - 10), (cx - 10, by - 22), (cx, by - 26)], DR["DEEP2"], 1)
        for k in (-10, 0, 10):
            far.line([(cx + k, by - 4), (cx + k * 0.6, by - 18 + abs(k) * 0.4)], DR["DEEP0"], 1)
        far.px(cx, by - 30, DR["TEAL2"])
    wrap(city)
    # nearer seabed hills
    ys_b = periodic_ridge(random.Random(33), W, 212, 14, harmonics=((1, 0.45), (2, 0.3), (4, 0.16), (7, 0.1)))
    draw_ridge(far, ys_b, DR["DEEP1"], rim=DR["DEEP2"], rim2=DR["TEAL1"])
    # mantas gliding above the ruins
    for (mx_, my_, ms) in ((92, 74, 28), (272, 52, 36), (384, 94, 20), (186, 104, 15)):
        wrap(lambda dx, mx_=mx_, my_=my_, ms=ms: _manta(far, mx_, my_, ms, DR["DEEP1"], hi=DR["DEEP2"], dx=dx))
    # tiny fish school
    rfish = random.Random(41)
    for k in range(26):
        fx = rfish.randint(0, W - 1); fy = rfish.randint(60, 170); fs = rfish.choice((2, 2, 3))
        _fish(far, fx, fy, fs, DR["DEEP1"], hi=DR["DEEP2"], dx=0, flip=rfish.choice((-1, 1)))
    # bubbles from the ruins
    for k in range(18):
        bx = rf.randint(0, W - 1); by = rf.randint(90, 190); r = rf.choice((1, 2, 2, 3))
        bubble(far, bx, by, r, DR["TEAL1"], hi=DR["TEAL2"])
    fog(far, 130, 196, DR["DEEP2"], 62, 0.28, seed=7)
    fog(far, 160, 192, DR["TEAL2"], 44, 0.16, seed=8)
    fog(far, 196, 232, DR["DEEP1"], 84, 0.3, seed=9)

    # ------------------------------------------------------------------ MID
    mid = Canvas(W, H)
    rm = random.Random(47)
    ys_g = periodic_ridge(rm, W, 243, 11, harmonics=((1, 0.45), (2, 0.3), (3, 0.18), (5, 0.12), (9, 0.06)))
    draw_ridge(mid, ys_g, DR["STONE0"], rim=DR["TEAL2"], rim2=DR["STONE2"], shade=DR["DEEP0"], shade_depth=8)
    G = lambda x: ridge_y(ys_g, x) + 6

    # kelp forest behind the ruins
    for k, (kx, kh, sd) in enumerate(((20, 110, 1), (34, 84, 2), (54, 96, 3), (186, 120, 4), (202, 90, 5), (318, 104, 6),
                                      (336, 128, 7), (352, 88, 8), (428, 116, 9), (470, 92, 10))):
        wrap(lambda dx, kx=kx, kh=kh, sd=sd: _kelp(mid, kx, G(kx) + 2, kh, DR["TEAL1"], DR["TEAL2"], tip=DR["TEAL3"], seed=sd, dx=dx, w=3))

    # grand arch gate
    def gate(dx):
        bx = 72 + dx; base = G(72)
        arch_frame(mid, 72, base, 68, 118, DR["STONE1"], hi=DR["TEAL2"], lo=DR["DEEP0"], thickness=9, jag=8, seed=3, dx=dx)
        # stone courses + barnacles on the pillars
        for sgn in (-1, 1):
            px_ = bx + sgn * 30
            for yy in range(int(base - 62), int(base), 12):
                mid.line([(px_ - 6, yy), (px_ + 6, yy)], DR["DEEP0"], 1)
                mid.px(px_ - 5, yy + 2, DR["TEAL2"] if sgn < 0 else DR["STONE2"])
                if (yy + sgn) % 3 == 0:
                    mid.px(px_ + sgn * 3, yy - 3, DR["CORAL2"]); mid.px(px_ + sgn * 3 + 1, yy - 2, DR["CORAL3"])
                    mid.px(px_ - sgn * 2, yy + 4, DR["STONE3"])
        # glowing keystone gem
        mid.poly([(bx, base - 120), (bx + 7, base - 110), (bx, base - 100), (bx - 7, base - 110)], DR["GLOW1"])
        mid.poly([(bx, base - 117), (bx + 4, base - 110), (bx, base - 104), (bx - 4, base - 110)], DR["GLOW2"])
        mid.px(bx - 1, base - 112, DR["GLOW3"]); mid.px(bx, base - 108, DR["GLOW3"])
        glow(mid, bx, base - 110, 26, DR["GLOW1"], 0.34, 4, seed=12)
        # hanging kelp strands from the arch
        for (ox, ln, sd) in ((-22, 30, 11), (-18, 20, 12), (20, 26, 13)):
            pts = [(bx + ox + math.sin(j * 0.4 + sd) * 2.5, base - 58 + j) for j in range(0, ln, 4)]
            mid.line(pts, DR["TEAL1"], 2)
            for j, (qx, qy) in enumerate(pts):
                mid.px(qx - 1, qy, DR["TEAL2"] if j % 2 else DR["TEAL3"])
                if j % 2 == 0:
                    mid.px(qx + 2, qy + 1, DR["TEAL2"])
    wrap(gate)

    # colonnade with entablature
    def colonnade(dx):
        bx = 168 + dx; base = G(168); top = base - 64
        mid.rect((bx - 34, top - 3, bx + 34, top + 6), DR["STONE1"])
        mid.line([(bx - 34, top - 3), (bx + 34, top - 3)], DR["TEAL2"], 2)
        mid.line([(bx - 34, top + 6), (bx + 34, top + 6)], DR["DEEP0"], 2)
        mid.rect((bx - 38, top - 7, bx + 38, top - 3), DR["STONE1"]); mid.line([(bx - 38, top - 7), (bx + 38, top - 7)], DR["STONE2"], 1)
        for k, px_ in enumerate((bx - 26, bx - 2, bx + 22)):
            topy = top + 6 + (k * 3) % 5
            mid.rect((px_ - 5, topy, px_ + 5, base), DR["STONE1"])
            mid.rect((px_ - 5, topy, px_ - 2, base), DR["STONE2"])
            mid.rect((px_ + 3, topy, px_ + 5, base), DR["DEEP0"])
            for yy in range(int(topy + 12), int(base - 6), 14):
                mid.line([(px_ - 4, yy), (px_ + 4, yy)], DR["DEEP0"], 1)
                mid.px(px_ - 3, yy + 1, DR["TEAL2"])
            mid.rect((px_ - 7, base - 5, px_ + 7, base), DR["STONE1"]); mid.line([(px_ - 7, base - 5), (px_ + 7, base - 5)], DR["TEAL2"], 1)
            mid.rect((px_ - 7, topy - 2, px_ + 7, topy + 1), DR["STONE1"]); mid.line([(px_ - 7, topy - 2), (px_ + 7, topy - 2)], DR["TEAL2"], 1)
        # coral & weed on the lintel
        for (ox, r) in ((-26, 3), (-12, 4), (8, 3), (24, 4)):
            mid.ellipse((bx + ox - r, top - 8 - r, bx + ox + r, top - 6), DR["CORAL1"])
            mid.px(bx + ox - 1, top - 9 - r, DR["CORAL2"]); mid.px(bx + ox + 1, top - 8 - r, DR["CORAL3"])
    wrap(colonnade)

    # sunken ship wreck
    def ship(dx):
        bx = 258 + dx; base = 246
        # hull
        hull = [(bx - 48, base - 16), (bx - 44, base + 2), (bx - 30, base + 8), (bx + 14, base + 8), (bx + 34, base), (bx + 48, base - 14),
                (bx + 52, base - 26), (bx + 44, base - 22), (bx + 36, base - 8), (bx + 16, base - 2), (bx - 28, base - 2), (bx - 40, base - 14)]
        mid.poly(hull, DR["STONE1"])
        mid.line([(bx - 48, base - 16), (bx - 44, base + 2), (bx - 30, base + 8), (bx + 14, base + 8), (bx + 34, base)], DR["DEEP0"], 2)
        mid.line([(bx - 42, base - 14), (bx - 34, base - 2), (bx + 12, base - 2), (bx + 34, base - 9), (bx + 46, base - 24)], DR["TEAL2"], 1)
        for k in range(5):
            yy = base - 12 + k * 4
            mid.line([(bx - 40 + k * 3, yy), (bx + 38 - k * 2, yy + 1)], DR["DEEP0"], 1)
            mid.px(bx - 20 + k * 9, yy + 1, DR["STONE2"])
        # stern castle
        mid.poly([(bx - 52, base - 16), (bx - 54, base - 34), (bx - 38, base - 34), (bx - 34, base - 16)], DR["STONE1"])
        mid.line([(bx - 54, base - 34), (bx - 38, base - 34)], DR["TEAL2"], 2)
        mid.line([(bx - 54, base - 34), (bx - 54, base - 16)], DR["STONE2"], 1)
        mid.rect((bx - 49, base - 28, bx - 45, base - 23), DR["DEEP0"]); mid.rect((bx - 44, base - 28, bx - 40, base - 23), DR["DEEP0"])
        mid.px(bx - 47, base - 26, DR["GLOW1"]); mid.px(bx - 42, base - 26, DR["GLOW0"])
        # portholes
        for k in range(4):
            qx = bx - 22 + k * 14; qy = base - 7 + (k > 1) * 2
            mid.ellipse((qx - 3, qy - 3, qx + 3, qy + 3), DR["DEEP0"])
            mid.ellipse((qx - 2, qy - 2, qx + 2, qy + 2), DR["GLOW0"])
            mid.px(qx, qy, DR["GLOW1"])
        glow(mid, bx - 2, base - 2, 22, DR["GLOW1"], 0.26, 4, seed=21)
        # broken mast & torn sail
        mid.line([(bx - 4, base - 8), (bx - 6, base - 68)], DR["STONE1"], 5)
        mid.line([(bx - 5, base - 8), (bx - 7, base - 68)], DR["STONE2"], 1)
        mid.line([(bx - 30, base - 12), (bx + 22, base - 14)], DR["STONE1"], 2)
        mid.line([(bx - 22, base - 58), (bx + 26, base - 62)], DR["STONE1"], 3)
        mid.line([(bx - 22, base - 59), (bx + 26, base - 63)], DR["TEAL2"], 1)
        sail = [(bx - 18, base - 56), (bx + 22, base - 60), (bx + 30, base - 34), (bx + 24, base - 30), (bx + 18, base - 36),
                (bx + 10, base - 22), (bx + 2, base - 32), (bx - 8, base - 18), (bx - 18, base - 30)]
        mid.poly(sail, DR["CORAL0"])
        mid.poly([(bx - 14, base - 52), (bx + 18, base - 56), (bx + 22, base - 42), (bx + 6, base - 40), (bx - 4, base - 46)], DR["CORAL1"])
        mid.line([(bx - 18, base - 56), (bx + 22, base - 60)], DR["CORAL2"], 1)
        for (ox, oy) in ((-10, -44), (4, -38), (12, -30)):
            mid.px(bx + ox, base + oy, DR["CORAL2"]); mid.px(bx + ox + 2, base + oy + 3, DR["CORAL3"])
        # crow's nest
        mid.line([(bx - 14, base - 66), (bx + 2, base - 66)], DR["STONE1"], 3); mid.px(bx - 14, base - 68, DR["STONE2"]); mid.px(bx + 2, base - 68, DR["STONE2"])
        # rigging
        mid.line([(bx - 6, base - 68), (bx + 46, base - 24)], DR["DEEP0"], 1)
        mid.line([(bx - 6, base - 68), (bx - 50, base - 32)], DR["DEEP0"], 1)
    wrap(ship)

    # great dome ruin
    def dome(dx):
        cx = 392 + dx; by = 248
        mid.ellipse((cx - 62, by - 76, cx + 62, by + 24), DR["STONE1"])
        # cut interior opening (pointed door)
        mid.poly([(cx, by - 46), (cx + 22, by - 24), (cx + 22, by + 26), (cx - 22, by + 26), (cx - 22, by - 24)], (0, 0, 0, 0))
        mid.line([(cx, by - 46), (cx + 22, by - 24), (cx + 22, by + 26)], DR["TEAL2"], 2)
        mid.line([(cx, by - 46), (cx - 22, by - 24), (cx - 22, by + 26)], DR["STONE3"], 2)
        # ribs & courses
        for k in range(-3, 4):
            if k == 0:
                continue
            mid.line([(cx + k * 2, by - 74 + abs(k) * 9), (cx + k * 15, by - 34 + abs(k) * 2), (cx + k * 19, by - 12)], DR["DEEP0"], 1)
            mid.line([(cx + k * 2 + 1, by - 74 + abs(k) * 9), (cx + k * 15 + 1, by - 34 + abs(k) * 2), (cx + k * 19 + 1, by - 12)], DR["STONE2"], 1)
        for yy in (by - 56, by - 42, by - 28):
            mid.arc((cx - 62, by - 76, cx + 62, by + 24), 0, 180, DR["DEEP0"], 1) if False else None
        for k in range(-8, 9):
            xx = cx + k * 7
            dyy = math.sqrt(max(0.0, 1 - (k * 7 / 62.0) ** 2)) * 50
            mid.px(xx, by - 26 - dyy, DR["STONE2"])
            if k % 2 == 0:
                mid.px(xx, by - 25 - dyy, DR["TEAL2"])
        # glowing oculus & windows
        mid.ellipse((cx - 8, by - 62, cx + 8, by - 46), DR["DEEP0"])
        mid.ellipse((cx - 6, by - 60, cx + 6, by - 48), DR["GLOW1"])
        mid.ellipse((cx - 3, by - 57, cx + 3, by - 51), DR["GLOW2"])
        mid.px(cx - 2, by - 56, DR["GLOW3"])
        glow(mid, cx, by - 54, 22, DR["GLOW1"], 0.34, 4, seed=33)
        for sgn in (-1, 1):
            mid.ellipse((cx + sgn * 36 - 4, by - 28, cx + sgn * 36 + 4, by - 12), DR["DEEP0"])
            mid.ellipse((cx + sgn * 36 - 2, by - 26, cx + sgn * 36 + 2, by - 14), DR["GLOW0"])
            mid.px(cx + sgn * 36, by - 22, DR["GLOW2"])
            glow(mid, cx + sgn * 36, by - 20, 14, DR["GLOW1"], 0.28, 3, seed=34 + sgn)
        # barnacles & encrusted base
        for k in range(12):
            ox = -52 + k * 9.5; r = 2 + (k % 3)
            mid.ellipse((cx + ox - r, by + 2 - r, cx + ox + r, by + 4 + r * 0.4), DR["STONE0"])
            mid.px(cx + ox - 1, by + 1 - r, DR["TEAL2"]); mid.px(cx + ox + 1, by + 2, DR["CORAL2"] if k % 4 == 0 else DR["STONE2"])
        # broken crown of dome
        mid.poly([(cx - 16, by - 70), (cx - 6, by - 62), (cx + 4, by - 72), (cx + 12, by - 62), (cx + 20, by - 68), (cx + 14, by - 76), (cx - 10, by - 78)], (0, 0, 0, 0))
    wrap(dome)

    # coral trees, tube sponges, anemones
    wrap(lambda dx: _coral_tree(mid, 126, G(126) + 4, 74, DR["CORAL1"], DR["CORAL2"], DR["CORAL3"], dx=dx, seed=3, thick=5))
    wrap(lambda dx: _coral_tree(mid, 322, G(322) + 6, 96, DR["CORAL1"], DR["CORAL2"], DR["CORAL3"], dx=dx, seed=5, thick=6))
    wrap(lambda dx: _coral_tree(mid, 452, G(452) + 4, 62, DR["CORAL1"], DR["CORAL2"], DR["CORAL3"], dx=dx, seed=8, thick=4))

    def sponges(dx, x, base):
        for (ox, w, h) in ((0, 12, 44), (10, 9, 30), (-10, 8, 24)):
            cx = x + dx + ox
            mid.rect((cx - w / 2, base - h, cx + w / 2, base), DR["CORAL0"])
            mid.rect((cx - w / 2, base - h, cx - w / 2 + 3, base), DR["CORAL1"])
            mid.rect((cx + w / 2 - 3, base - h, cx + w / 2, base), DR["DEEP0"])
            mid.ellipse((cx - w / 2, base - h - 3, cx + w / 2, base - h + 3), DR["CORAL1"])
            mid.ellipse((cx - w / 2 + 2, base - h - 1, cx + w / 2 - 2, base - h + 2), DR["DEEP0"])
            mid.px(cx - w / 2 + 1, base - h - 3, DR["CORAL2"]); mid.px(cx - w / 2 + 3, base - h - 2, DR["CORAL3"])
            for yy in range(int(base - h + 8), int(base - 4), 9):
                mid.px(cx - 1, yy, DR["CORAL2"]); mid.px(cx + 2, yy + 2, DR["CORAL3"])
    for dx in (-W, 0, W):
        sponges(dx, 28, G(28) + 6)
        sponges(dx, 218, G(218) + 6)
        sponges(dx, 480, G(480) + 6)

    # glowing anemones & clams along the floor
    def anemone(x, base, s=1.0, seed=1, dx=0):
        cx = x + dx
        for k in range(5):
            aa = -math.pi / 2 + (k - 2) * 0.32
            ln = 12 * s * (0.8 + 0.2 * (k % 2))
            ex, ey = cx + math.cos(aa) * ln, base + math.sin(aa) * ln
            mid.line([(cx, base), (cx + math.cos(aa) * ln * 0.5, base + math.sin(aa) * ln * 0.6), (ex, ey)], DR["TEAL1"], 2)
            mid.ellipse((ex - 2.6, ey - 2.6, ex + 2.6, ey + 2.6), DR["GLOW1"])
            mid.px(ex - 0.6, ey - 0.8, DR["GLOW3"]); mid.px(ex + 0.8, ey + 0.6, DR["GLOW2"])
        glow(mid, cx, base - 9 * s, 16 * s, DR["GLOW1"], 0.4, 4, seed=seed)
    for dx in (-W, 0, W):
        for k, (ax, sc) in enumerate(((150, 1.0), (306, 1.2), (372, 0.9), (426, 1.1), (86, 0.8), (478, 1.0))):
            anemone(ax, int(ridge_y(ys_g, ax)) + 5, sc, seed=k + 1, dx=dx)
    # floor rocks
    for k, (sx, r) in enumerate(((96, 8), (240, 6), (282, 9), (344, 7), (416, 8))):
        for dx in (-W, 0, W):
            sy = int(ridge_y(ys_g, sx)) + 6
            mid.ellipse((sx + dx - r, sy - r * 0.75, sx + dx + r, sy + 2), DR["STONE0"])
            mid.arc((sx + dx - r, sy - r * 0.75, sx + dx + r, sy + 2), 190, 320, DR["TEAL2"], 1)
            mid.px(sx + dx - r * 0.3, sy - r * 0.6, DR["CORAL2"] if k % 2 else DR["STONE3"])
    # rising bubble columns and motes
    rb = random.Random(53)
    for k in range(34):
        bx = rb.randint(0, W - 1); by = rb.randint(120, 246); r = rb.choice((1, 1, 2, 2, 3))
        bubble(mid, bx, by, r, DR["TEAL2"], hi=DR["GLOW3"])
    for k in range(16):
        mx_ = rb.randint(0, W - 1); my_ = rb.randint(150, 244)
        wisp(mid, mx_, my_, DR["GLOW1"], DR["GLOW3"], r=6, seed=k + 3, strength=0.42)
    fog(mid, 220, 258, DR["DEEP2"], 74, 0.3, seed=11)
    fog(mid, 228, 250, DR["TEAL2"], 44, 0.16, seed=12)

    # ------------------------------------------------------------------ NEAR
    near = Canvas(W, H)
    ys_n = periodic_ridge(random.Random(61), W, 261, 8, harmonics=((1, 0.5), (2, 0.3), (3, 0.15), (6, 0.07)))
    draw_ridge(near, ys_n, DR["DEEP0"], rim=DR["TEAL1"], rim2=DR["STONE2"])
    # tall foreground kelp on the edges
    for dx in (-W, 0, W):
        _kelp(near, 16, 274, 168, DR["DEEP0"], DR["TEAL1"], tip=DR["TEAL2"], seed=1, dx=dx, w=4, sway=1.2)
        _kelp(near, 40, 276, 120, DR["DEEP0"], DR["TEAL1"], tip=DR["TEAL2"], seed=2, dx=dx, w=3, sway=1.0)
        _kelp(near, 462, 276, 150, DR["DEEP0"], DR["TEAL1"], tip=DR["TEAL2"], seed=3, dx=dx, w=4, sway=1.1)
        _kelp(near, 440, 276, 104, DR["DEEP0"], DR["TEAL1"], tip=DR["TEAL2"], seed=4, dx=dx, w=3, sway=0.9)
        _coral_tree(near, 90, 276, 58, DR["DEEP0"], DR["CORAL0"], DR["CORAL1"], dx=dx, seed=6, thick=5, depth=3)
        _coral_tree(near, 396, 276, 66, DR["DEEP0"], DR["CORAL0"], DR["CORAL1"], dx=dx, seed=9, thick=5, depth=3)
    # foreground fish school
    rfg = random.Random(71)
    for k in range(14):
        fx = 176 + (k % 7) * 11 + rfg.randint(-3, 3); fy = 158 + (k // 7) * 15 + rfg.randint(-4, 4) + (k % 3) * 4
        _fish(near, fx, fy, rfg.choice((4, 5, 5, 6)), DR["DEEP0"], hi=DR["TEAL1"], flip=1 if k % 3 else -1)
    for k in range(7):
        fx = 52 + k * 9 + rfg.randint(-2, 2); fy = 200 + rfg.randint(-6, 6) + (k % 2) * 7
        _fish(near, fx, fy, rfg.choice((3, 4)), DR["DEEP0"], hi=DR["TEAL1"], flip=1)
    # bubbles
    for k in range(40):
        bx = rfg.randint(0, W - 1); by = rfg.randint(60, 252); r = rfg.choice((1, 2, 2, 3, 4))
        bubble(near, bx, by, r, with_alpha(DR["TEAL2"], 190), hi=DR["GLOW3"] if k % 2 else DR["PEARL1"])
    # glowing plankton
    for k, (gx, gy, rr) in enumerate(((74, 214, 7), (130, 178, 6), (196, 226, 7), (248, 142, 6), (310, 206, 8), (352, 172, 6),
                                      (414, 220, 7), (56, 150, 6), (282, 248, 6), (452, 186, 6))):
        wisp(near, gx, gy, DR["GLOW2"], DR["GLOW3"], r=rr, seed=k + 9, strength=0.5)
    fog(near, 246, 268, DR["DEEP1"], 50, 0.22, seed=17)
    return [sky, far, mid, near]
