"""Background builders B: Burning Depths, Frozen Era."""
from __future__ import annotations

import math
import random

from .pixelkit import Canvas, glow, star4, with_alpha
from .palettes import DEPTHS as D, FROZEN as FR
from .bg_common import (W, H, band_grad, blend_px, fog, tint_poly, add_stars, periodic_ridge, ridge_y,
                        draw_ridge, cloud, dead_tree, pine, foliage, tower, arch_frame, gear_shape,
                        bubble, crystal, wisp, fern)


# ===========================================================================
# 3. BURNING DEPTHS — volcanic caverns, lava falls and a drowned forge
# ===========================================================================
def _top_ridge(c: Canvas, ys, col, rim=None, rim2=None) -> None:
    n = len(ys)
    for x in range(c.w):
        y0 = int(round(ys[x % n]))
        c.rect((x, 0, x, y0), col)
        if rim is not None:
            c.px(x, y0, rim if (x * 5 + y0) % 3 else (rim2 or rim))
            if rim2 is not None and x % 4 == 0:
                c.px(x, y0 - 1, rim2)


def _lava_fall(c: Canvas, x: float, top: float, bottom: float, w: float, seed: int = 1) -> None:
    c0, c1, c2, c3 = D["LAVA1"], D["LAVA2"], D["LAVA3"], D["LAVA4"]
    c.rect((x - w / 2, top, x + w / 2, bottom), c0)
    c.rect((x - w / 2 + 1, top - 2, x + w / 2 - 1, bottom), c1)
    c.line([(x, top), (x, bottom)], c2, max(1, int(w * 0.3)))
    rng = random.Random(seed)
    for y in range(int(top), int(bottom), 3):
        dx = rng.randint(-int(w / 2) + 1, int(w / 2) - 1)
        c.px(x + dx, y, c3 if rng.random() < 0.4 else c1)
        if rng.random() < 0.5:
            c.line([(x - w / 2 + 1, y), (x - w / 2 + 2, y + 1)], c0, 1)
        if rng.random() < 0.3:
            c.px(x + w / 2 + rng.randint(1, 3), y + rng.randint(-2, 2), c1)
    glow(c, x, (top + bottom) / 2, w * 2.8, c0, 0.22, 4, seed=seed + 3)


def bg_depths():
    # ------------------------------------------------------------------ SKY
    sky = band_grad([(0.0, D["NIGHT0"]), (0.24, D["NIGHT1"]), (0.44, D["NIGHT2"]), (0.56, D["NIGHT3"]),
                     (0.632, D["LAVA0"]), (0.672, D["LAVA1"]), (0.70, D["LAVA0"]), (0.77, D["NIGHT3"]),
                     (0.86, D["NIGHT2"]), (1.0, D["NIGHT1"])], sharp=1.2)
    glow(sky, 240, 178, 170, D["LAVA1"], 0.20, 6, seed=3)
    glow(sky, 110, 180, 86, D["LAVA2"], 0.14, 4, seed=4)
    glow(sky, 386, 178, 96, D["LAVA2"], 0.16, 4, seed=5)
    # smoke layers
    cloud(sky, 16, 40, 150, 26, D["NIGHT1"], hi=D["NIGHT3"], lo=D["NIGHT0"], seed=2)
    cloud(sky, 176, 26, 140, 24, D["NIGHT1"], hi=D["ROCK2"], lo=D["NIGHT0"], seed=3)
    cloud(sky, 318, 48, 164, 28, D["NIGHT2"], hi=D["NIGHT3"], lo=D["NIGHT1"], seed=4)
    cloud(sky, 60, 86, 110, 18, D["NIGHT2"], hi=D["NIGHT3"], lo=D["NIGHT1"], seed=8)
    cloud(sky, 392, 92, 120, 18, D["NIGHT2"], hi=D["ROCK2"], lo=D["NIGHT1"], seed=9)
    # clouds under-lit by the lava glow
    cloud(sky, 24, 152, 140, 20, D["ROCK1"], hi=D["ROCK2"], lo=D["LAVA0"], seed=5)
    cloud(sky, 262, 142, 156, 22, D["ROCK1"], hi=D["ROCK2"], lo=D["LAVA0"], seed=6)
    cloud(sky, 396, 158, 112, 18, D["ROCK2"], hi=D["ROCK3"], lo=D["LAVA0"], seed=7)
    # embers drifting in the haze
    rng = random.Random(13)
    for k in range(170):
        ex = rng.randint(0, W - 1); ey = rng.randint(70, 208)
        col = D["LAVA1"] if ey < 130 else (D["LAVA2"] if k % 3 else D["LAVA3"])
        sky.px(ex, ey, col)
        if k % 9 == 0:
            sky.px(ex, ey - 1, D["LAVA4"])
    fog(sky, 150, 200, D["LAVA0"], 60, 0.24, seed=5)

    # ------------------------------------------------------------------ FAR
    far = Canvas(W, H)
    rf = random.Random(19)
    ys_ceil = periodic_ridge(rf, W, 46, 22, harmonics=((1, 0.4), (2, 0.3), (3, 0.2), (5, 0.14), (9, 0.1)))
    _top_ridge(far, ys_ceil, D["NIGHT2"], rim=D["ROCK3"], rim2=D["LAVA0"])
    for k in range(16):
        sx = rf.randint(0, W - 1); sy = ys_ceil[sx]; ln = rf.randint(14, 36); w = rf.randint(8, 14)
        far.poly([(sx - w / 2, sy - 2), (sx + w / 2, sy - 2), (sx + 1, sy + ln)], D["NIGHT2"])
        far.line([(sx + 1, sy + 4), (sx + 1, sy + ln)], D["ROCK3"], 1)
        far.px(sx + 1, sy + ln + 1, D["LAVA0"])
        far.line([(sx - w / 2 + 2, sy + 3), (sx, sy + ln * 0.6)], D["NIGHT1"], 1)
    # colossal rock pillars
    for i, (px_, w, top) in enumerate(((40, 28, 64), (150, 22, 98), (250, 36, 56), (352, 24, 104), (440, 28, 72))):
        for dx in (-W, 0, W):
            cx = px_ + dx
            far.poly([(cx - w * 0.7, 210), (cx - w * 0.42, top + 26), (cx - w * 0.3, top), (cx + w * 0.3, top + 6), (cx + w * 0.46, top + 34), (cx + w * 0.75, 210)], D["NIGHT2"])
            far.line([(cx + w * 0.3, top + 6), (cx + w * 0.46, top + 34), (cx + w * 0.75, 210)], D["ROCK3"], 2)
            far.line([(cx - w * 0.3, top), (cx - w * 0.42, top + 26), (cx - w * 0.7, 210)], D["NIGHT3"], 2)
            for j in range(4):
                yy = top + 30 + j * 30 + (i * 9) % 15
                far.line([(cx - w * 0.28, yy), (cx + w * 0.3, yy + 4)], D["NIGHT1"], 2)
                far.px(cx + w * 0.2, yy + 2, D["LAVA0"])
    # lava lake
    far.rect((0, 200, W - 1, 232), D["LAVA1"])
    rl = random.Random(23)
    for y in range(200, 233):
        t = (y - 200) / 32.0
        for x in range(W):
            wave = math.sin(x * 0.09 + y * 0.5)
            if y < 204 and wave < -0.2:
                far.px(x, y, D["LAVA0"])
            elif wave > 0.55 and rl.random() < 0.55:
                far.px(x, y, D["LAVA2"])
            elif wave > 0.9 and rl.random() < 0.5:
                far.px(x, y, D["LAVA3"])
            elif wave < -0.6 and rl.random() < 0.3:
                far.px(x, y, D["LAVA0"])
    for k in range(9):
        ix = rl.randint(10, W - 20); iy = rl.randint(204, 226); iw = rl.randint(14, 40)
        far.ellipse((ix - iw, iy - 2, ix + iw, iy + 3), D["ROCK1"])
        far.line([(ix - iw + 4, iy - 2), (ix + iw - 6, iy - 2)], D["ROCK2"], 1)
        far.line([(ix - iw + 2, iy + 3), (ix + iw - 2, iy + 3)], D["LAVA2"], 1)
    far.rect((0, 232, W - 1, H - 1), D["NIGHT1"])
    glow(far, 244, 204, 150, D["LAVA1"], 0.20, 5, seed=9)
    # lava falls
    for i, (fx, ft, fw) in enumerate(((76, 58, 10), (196, 50, 14), (304, 62, 8), (420, 56, 12))):
        _lava_fall(far, fx, ft, 203, fw, seed=30 + i)
        far.ellipse((fx - fw - 7, 199, fx + fw + 7, 206), D["LAVA2"])
        far.ellipse((fx - fw + 1, 198, fx + fw - 1, 203), D["LAVA3"])
        far.ellipse((fx - fw * 0.4, 198, fx + fw * 0.4, 201), D["LAVA4"])
        far.px(fx - fw - 4, 195, D["LAVA3"]); far.px(fx + fw + 2, 194, D["LAVA2"]); far.px(fx - 2, 191, D["LAVA2"])
        glow(far, fx, 200, fw * 4.2, D["LAVA2"], 0.26, 4, seed=50 + i)
    # jagged bank in front of the lake
    ys_bank = periodic_ridge(random.Random(29), W, 218, 15, harmonics=((1, 0.4), (2, 0.32), (3, 0.2), (5, 0.14), (11, 0.1), (17, 0.06)))
    draw_ridge(far, ys_bank, D["NIGHT1"], rim=D["ROCK3"], rim2=D["LAVA0"])
    fog(far, 190, 226, D["LAVA0"], 52, 0.22, seed=6)

    # ------------------------------------------------------------------ MID
    mid = Canvas(W, H)
    rm = random.Random(41)
    # hanging ceiling band with long stalactites
    ys_mc = periodic_ridge(rm, W, 22, 10, harmonics=((2, 0.3), (5, 0.25), (9, 0.18), (15, 0.1)))
    _top_ridge(mid, ys_mc, D["NIGHT0"], rim=D["ROCK2"], rim2=D["LAVA0"])
    for k in range(22):
        sx = rm.randint(0, W - 1); sy = ys_mc[sx] - 2; ln = rm.randint(16, 48); w = rm.randint(8, 18)
        for dx in (-W, 0, W):
            cx = sx + dx
            mid.poly([(cx - w / 2, sy), (cx + w / 2, sy), (cx + 2, sy + ln)], D["NIGHT0"])
            mid.line([(cx + w / 2 - 1, sy + 2), (cx + 2, sy + ln)], D["ROCK2"], 1)
            mid.px(cx + 2, sy + ln + 1, D["LAVA0"]); mid.px(cx + 1, sy + ln - 2, D["ROCK3"])
            mid.line([(cx - w / 2 + 3, sy + 4), (cx, sy + ln * 0.6)], D["NIGHT1"], 2)
    # giant forge gears
    gear_shape(mid, 104, 214, 64, 14, D["IRON1"], tooth=15, hole=17, hi=D["IRON3"], lo=D["IRON0"], thick=11, phase=0.22)
    mid.arc((104 - 50, 214 - 50, 104 + 50, 214 + 50), 20, 160, D["LAVA0"], 3)
    mid.arc((104 - 58, 214 - 58, 104 + 58, 214 + 58), 30, 150, D["LAVA1"], 1)
    for k in range(14):
        aa = k / 14 * math.tau + 0.22
        if math.sin(aa) > 0.25:
            mid.px(104 + math.cos(aa) * 76, 214 + math.sin(aa) * 76, D["LAVA1"] if k % 2 else D["LAVA2"])
    gear_shape(mid, 166, 232, 32, 10, D["IRON1"], tooth=9, hole=9, hi=D["IRON3"], lo=D["IRON0"], thick=7, phase=0.5)
    # a second broken gear lying far right
    gear_shape(mid, 412, 226, 42, 12, D["IRON1"], tooth=11, hole=12, hi=D["IRON3"], lo=D["IRON0"], thick=9, phase=0.1)
    # chains hanging from the ceiling
    def chain(x, y0, y1, col=D["IRON2"], hi=D["IRON3"], dk=D["IRON0"]):
        for y in range(int(y0), int(y1), 6):
            mid.line([(x - 2, y + 1), (x + 2, y + 1)], col, 2)
            mid.line([(x - 2, y + 4), (x + 2, y + 4)], col, 2)
            mid.line([(x - 1, y + 1), (x + 1, y + 1)], dk, 1)
            mid.line([(x - 1, y + 4), (x + 1, y + 4)], hi, 1)
            mid.px(x, y, col); mid.px(x, y + 5, col)
        mid.ellipse((x - 6, y1 - 7, x + 6, y1 + 7), col)
        mid.ellipse((x - 4, y1 - 5, x + 4, y1 + 3), (0, 0, 0, 0))
        mid.line([(x - 4, y1 + 1), (x - 1, y1 + 6)], hi, 2); mid.px(x - 1, y1 + 6, D["LAVA1"])
    for dx in (-W, 0, W):
        chain(44 + dx, 30, 132)
        chain(462 + dx, 24, 112)
    # broken forge bridge with pouring slag
    def bridge(dx):
        x0, x1 = 222 + dx, 348 + dx
        deck_y = 132
        # piers
        for px_ in (238, 322):
            mid.rect((px_ + dx - 9, deck_y, px_ + dx + 9, H), D["ROCK1"])
            mid.rect((px_ + dx - 9, deck_y, px_ + dx - 5, H), D["ROCK2"])
            mid.rect((px_ + dx + 5, deck_y, px_ + dx + 9, H), D["ROCK0"])
            for yy in range(int(deck_y + 14), 250, 18):
                mid.line([(px_ + dx - 8, yy), (px_ + dx + 8, yy)], D["NIGHT0"], 1)
                mid.px(px_ + dx - 5, yy + 2, D["ROCK3"])
            # arch supports
            mid.poly([(px_ + dx - 9, deck_y + 26), (px_ + dx + 9, deck_y + 26), (px_ + dx + 14, deck_y + 4), (px_ + dx - 14, deck_y + 4)], D["IRON1"])
            mid.line([(px_ + dx - 14, deck_y + 4), (px_ + dx + 14, deck_y + 4)], D["IRON3"], 2)
        # deck
        mid.rect((x0 - 10, deck_y, x1 + 6, deck_y + 11), D["IRON1"])
        mid.line([(x0 - 10, deck_y), (x1 + 6, deck_y)], D["IRON3"], 2)
        mid.line([(x0 - 10, deck_y + 2), (x1 + 6, deck_y + 2)], D["IRON2"], 1)
        mid.line([(x0 - 10, deck_y + 11), (x1 + 6, deck_y + 11)], D["IRON0"], 2)
        for k, bx in enumerate(range(int(x0), int(x1) + 1, 12)):
            mid.line([(bx, deck_y + 2), (bx, deck_y + 10)], D["IRON0"], 1)
            mid.px(bx + 2, deck_y + 4, D["IRON3"]); mid.px(bx + 6, deck_y + 8, D["LAVA0"] if k % 2 else D["IRON2"])
        # broken jagged gap in the middle of the deck
        mid.poly([(x0 + 58, deck_y - 2), (x0 + 66, deck_y + 12), (x0 + 74, deck_y - 2)], (0, 0, 0, 0))
        mid.line([(x0 + 58, deck_y - 1), (x0 + 66, deck_y + 13)], D["IRON3"], 1)
        # railing posts
        for bx in range(int(x0), int(x1) + 1, 16):
            if x0 + 56 < bx < x0 + 76:
                continue
            mid.line([(bx, deck_y), (bx, deck_y - 10)], D["IRON1"], 2)
            mid.px(bx, deck_y - 11, D["IRON3"])
        mid.line([(x0, deck_y - 8), (x0 + 54, deck_y - 8)], D["IRON1"], 1)
        mid.line([(x0 + 78, deck_y - 8), (x1 + 4, deck_y - 8)], D["IRON1"], 1)
        # slag pouring from the broken gap
        mid.poly([(x0 + 61, deck_y + 6), (x0 + 71, deck_y + 6), (x0 + 69, deck_y + 16), (x0 + 63, deck_y + 16)], D["LAVA2"])
        mid.line([(x0 + 66, deck_y + 6), (x0 + 66, deck_y + 16)], D["LAVA4"], 2)
    for dx in (-W, 0, W):
        bridge(dx)
    _lava_fall(mid, 288, 146, 242, 9, seed=77)
    mid.ellipse((266, 238, 310, 248), D["LAVA2"]); mid.ellipse((274, 238, 302, 244), D["LAVA3"]); mid.ellipse((282, 238, 294, 241), D["LAVA4"])
    glow(mid, 288, 230, 54, D["LAVA1"], 0.26, 4, seed=78)
    # ground ridge
    ys_g = periodic_ridge(random.Random(43), W, 242, 11, harmonics=((1, 0.45), (2, 0.3), (3, 0.18), (5, 0.12), (9, 0.06)))
    draw_ridge(mid, ys_g, D["ROCK1"], rim=D["ROCK3"], rim2=D["LAVA0"], shade=D["ROCK0"], shade_depth=8)
    # stalagmite clusters
    def stalagmites(dx, x, base, heights):
        for k, (ox, w, h) in enumerate(heights):
            cx = x + dx + ox
            mid.poly([(cx - w / 2, base + 4), (cx - w * 0.12, base - h), (cx + w * 0.1, base - h + 1), (cx + w / 2, base + 4)], D["ROCK1"])
            mid.line([(cx + w * 0.1, base - h), (cx + w / 2, base + 4)], D["ROCK3"], 1)
            mid.line([(cx - w * 0.12, base - h + 2), (cx - w * 0.3, base - h * 0.4)], D["ROCK2"], 1)
            mid.px(cx + w * 0.1, base - h, D["LAVA1"] if k == 0 else D["ROCK4"])
            mid.px(cx + w * 0.22, base - h * 0.45, D["LAVA0"])
    for dx in (-W, 0, W):
        stalagmites(dx, 30, 242, [(0, 30, 62), (17, 20, 42), (30, 14, 28)])
        stalagmites(dx, 370, 244, [(0, 26, 48), (16, 16, 30), (-15, 14, 22)])
    # molten stream winding across the floor (periodic path)
    pts = [(x, 251 + math.sin(x / W * math.tau * 2 + 0.6) * 5) for x in range(0, W, 6)]
    mid.line(pts, D["LAVA0"], 9)
    mid.line(pts, D["LAVA1"], 6)
    mid.line(pts, D["LAVA2"], 3)
    for k, (px_, py_) in enumerate(pts):
        if k % 2 == 0:
            mid.px(px_, py_ - 1, D["LAVA4"] if k % 4 == 0 else D["LAVA3"])
    glow(mid, 120, 250, 66, D["LAVA1"], 0.20, 4, seed=44)
    glow(mid, 360, 250, 66, D["LAVA1"], 0.20, 4, seed=45)
    # rising embers
    re = random.Random(55)
    for k in range(70):
        ex = re.randint(0, W - 1); ey = re.randint(120, 244)
        mid.px(ex, ey, re.choice((D["LAVA2"], D["LAVA3"], D["LAVA4"])))
        if k % 6 == 0:
            wisp(mid, ex, ey, D["LAVA2"], D["LAVA4"], r=6, seed=k, strength=0.4)
    fog(mid, 226, 258, D["LAVA0"], 62, 0.26, seed=13)
    fog(mid, 232, 250, D["STEAM1"], 40, 0.14, seed=14)

    # ------------------------------------------------------------------ NEAR
    near = Canvas(W, H)
    ys_n = periodic_ridge(random.Random(61), W, 262, 7, harmonics=((1, 0.5), (2, 0.3), (3, 0.15), (6, 0.08)))
    draw_ridge(near, ys_n, D["NIGHT0"], rim=D["ROCK2"], rim2=D["LAVA0"])

    def crag(dx, x, base, spec, flip=1):
        for (ox, w, h) in spec:
            cx = x + dx + ox
            pts = [(cx - w / 2, base), (cx - w * 0.3, base - h * 0.45), (cx - w * 0.08, base - h * 0.9), (cx + w * 0.06 * flip, base - h),
                   (cx + w * 0.3, base - h * 0.52), (cx + w / 2, base)]
            near.poly(pts, D["NIGHT0"])
            # under-lit rim on the side facing the room centre
            if flip > 0:
                near.line([(cx + w * 0.06, base - h), (cx + w * 0.3, base - h * 0.52), (cx + w * 0.5, base)], D["LAVA0"], 1)
                near.line([(cx + w * 0.24, base - h * 0.56), (cx + w * 0.4, base - h * 0.2)], D["ROCK2"], 1)
                near.px(cx + w * 0.06, base - h - 1, D["LAVA1"])
            else:
                near.line([(cx - w * 0.06, base - h), (cx - w * 0.3, base - h * 0.52), (cx - w * 0.5, base)], D["LAVA0"], 1)
                near.line([(cx - w * 0.24, base - h * 0.56), (cx - w * 0.4, base - h * 0.2)], D["ROCK2"], 1)
                near.px(cx - w * 0.06, base - h - 1, D["LAVA1"])
    for dx in (-W, 0, W):
        crag(dx, 22, 268, [(0, 38, 124), (20, 26, 82), (-14, 22, 62)], flip=1)
        crag(dx, 456, 270, [(0, 40, 108), (-20, 26, 74), (12, 20, 52)], flip=-1)
        crag(dx, 236, 274, [(-10, 24, 34), (10, 16, 22)], flip=1)
    # foreground hanging chains
    for (cx, y1) in ((96, 70), (392, 58)):
        for dx in (-W, 0, W):
            x = cx + dx
            for y in range(0, y1, 7):
                near.line([(x - 3, y + 2), (x + 3, y + 2)], D["NIGHT0"], 3)
                near.line([(x - 3, y + 5), (x + 3, y + 5)], D["NIGHT0"], 3)
                near.px(x - 2, y + 2, D["ROCK2"]); near.px(x + 2, y + 5, D["LAVA0"])
            near.ellipse((x - 7, y1 - 6, x + 7, y1 + 10), D["NIGHT0"])
            near.ellipse((x - 4, y1 - 3, x + 4, y1 + 5), (0, 0, 0, 0))
            near.px(x + 4, y1 + 6, D["LAVA0"]); near.px(x + 3, y1 + 9, D["LAVA1"])
    # foreground broken gear top-right
    gear_shape(near, 462, 24, 38, 11, D["NIGHT0"], tooth=11, hole=11, hi=D["ROCK2"], lo=D["NIGHT0"], thick=9, phase=0.3)
    near.px(462 - 38, 24 + 4, D["LAVA0"]); near.px(462 - 30, 24 + 22, D["LAVA0"])
    # bright rising embers
    for k, (ex, ey, rr) in enumerate(((70, 212, 8), (128, 190, 6), (176, 226, 7), (214, 176, 6), (258, 216, 9), (322, 200, 7),
                                      (366, 228, 6), (404, 186, 8), (436, 214, 6), (150, 246, 7), (300, 250, 8))):
        wisp(near, ex, ey, D["LAVA2"], D["LAVA4"], r=rr, seed=k + 7, strength=0.55)
    fog(near, 246, 268, D["LAVA0"], 46, 0.2, seed=17)
    return [sky, far, mid, near]


# ===========================================================================
# 4. FROZEN ERA — aurora skies over a frozen citadel
# ===========================================================================
def _snow_caps(c: Canvas, ys, base: float, amp: float, snow_hi, snow, snow_lo, max_depth: float = 26.0, thresh: float = 0.16) -> None:
    for x in range(c.w):
        h = (base - ys[x]) / amp
        if h <= thresh:
            continue
        d = int((h - thresh) / (1.0 - thresh) * max_depth) + 2 + ((x * 7) % 5) - 2
        y0 = int(round(ys[x]))
        for k in range(max(0, d)):
            col = snow_hi if k < 2 else (snow if k < d * 0.62 else snow_lo)
            if k == d - 1 and x % 3 == 0:
                continue
            if k == 0:
                c.px(x, y0, snow_hi)
            else:
                c.px(x, y0 + k, col)


def _aurora(c: Canvas, y_base: float, amp: float, height: float, cols, alphas, density: float, seed: int, x0: int = 0, x1: int = W) -> None:
    rng = random.Random(seed)
    ph = [rng.random() * math.tau for _ in range(5)]
    f1 = math.tau * 2 / W
    f2 = math.tau * 5 / W
    f3 = math.tau * 3 / W
    for x in range(x0, x1):
        yt = y_base + math.sin(x * f1 + ph[0]) * amp + math.sin(x * f2 + ph[1]) * amp * 0.32
        env = 0.5 + 0.5 * math.sin(x * f3 + ph[2])
        if env < 0.1:
            continue
        streak = 0.5 + 0.5 * math.sin(x * 0.42 + ph[3]) * math.sin(x * 0.11 + ph[4])
        hh = height * env * (0.5 + 0.5 * streak)
        for k in range(int(hh)):
            t = k / max(1.0, hh)
            band = min(len(cols) - 1, int(t * len(cols)))
            p = density * ((1.0 - t) ** 0.65) * env * (0.65 + 0.35 * math.sin(x * 0.6 + k * 0.15 + ph[1]))
            if p > 0 and rng.random() < p:
                blend_px(c, x, yt - k, cols[band], alphas[band])


def bg_frozen():
    # ------------------------------------------------------------------ SKY
    sky = band_grad([(0.0, FR["NIGHT0"]), (0.2, FR["NIGHT1"]), (0.42, FR["NIGHT2"]), (0.6, FR["NIGHT3"]),
                     (0.76, FR["SKY0"]), (0.88, FR["SKY1"]), (1.0, FR["SKY2"])], sharp=1.2)
    add_stars(sky, 17, 260, 190, FR["NIGHT3"], FR["SILVER1"], FR["ICE5"], big=6, opaque=True)
    # aurora curtains
    _aurora(sky, 128, 26, 96, (FR["AURORA2"], FR["AURORA1"], FR["AURORA0"]), (150, 120, 90), 0.62, seed=31, x0=120, x1=470)
    _aurora(sky, 106, 20, 84, (FR["AURORA3"], FR["AURORA2"], FR["AURORA1"]), (130, 110, 80), 0.5, seed=32, x0=170, x1=430)
    _aurora(sky, 142, 18, 70, (FR["AURORA2"], FR["AURORA1"], FR["VIOLET1"]), (120, 100, 80), 0.46, seed=33, x0=40, x1=470)
    # low moon on the left
    mx, my, mr = 88, 74, 25
    glow(sky, mx, my, 86, FR["ICE4"], 0.17, 5, seed=3)
    glow(sky, mx, my, 38, FR["ICE5"], 0.24, 4, seed=4)
    sky.ellipse((mx - mr, my - mr, mx + mr, my + mr), FR["ICE4"])
    sky.ellipse((mx + 6 - mr + 2, my + 5 - mr + 2, mx + 6 + mr - 2, my + 5 + mr - 2), FR["ICE2"])
    for (ox, oy, r) in ((-10, -8, 4), (-4, -14, 2), (-13, 3, 3), (2, -4, 2)):
        sky.ellipse((mx + ox - r, my + oy - r, mx + ox + r, my + oy + r), FR["ICE3"])
    sky.px(mx - 7, my - 17, FR["ICE5"]); sky.px(mx - 18, my - 4, FR["ICE5"]); sky.px(mx - 14, my + 9, FR["ICE5"])
    # thin frost clouds
    cloud(sky, 30, 110, 130, 12, FR["NIGHT3"], hi=FR["SKY1"], lo=FR["NIGHT2"], seed=5)
    cloud(sky, 280, 166, 150, 14, FR["SKY0"], hi=FR["SKY1"], lo=FR["NIGHT3"], seed=6)
    cloud(sky, 120, 150, 110, 11, FR["SKY0"], hi=FR["SKY2"], lo=FR["NIGHT3"], seed=7)
    fog(sky, 160, 220, FR["SKY2"], 86, 0.26, seed=8)

    # ------------------------------------------------------------------ FAR
    far = Canvas(W, H)
    rf = random.Random(21)
    ys_a = periodic_ridge(rf, W, 176, 46, harmonics=((1, 0.5), (2, 0.3), (3, 0.18), (4, 0.1), (6, 0.06)))
    draw_ridge(far, ys_a, FR["STONE2"], rim=FR["ICE3"], rim2=FR["ICE4"])
    # shaded right faces of peaks: dither darker on the right side of steep drops
    for x in range(W):
        if ys_a[(x + 3) % W] > ys_a[x] + 1.2:
            for k in range(2, 16):
                if (x + k) % 2 == 0:
                    far.px(x, int(round(ys_a[x])) + k, FR["STONE1"])
    _snow_caps(far, ys_a, 176, 46, FR["ICE5"], FR["ICE4"], FR["ICE3"], max_depth=28, thresh=0.14)
    # frozen citadel perched on the far ridge
    cb = ridge_y(ys_a, 352) + 8
    far.rect((306, cb - 10, 398, cb + 8), FR["STONE2"])
    far.line([(306, cb - 10), (398, cb - 10)], FR["ICE4"], 1)
    for x in range(306, 399, 8):
        far.rect((x, cb - 14, x + 3, cb - 10), FR["STONE2"])
        far.px(x, cb - 14, FR["ICE5"]); far.px(x + 3, cb - 14, FR["ICE4"])
    tower(far, 318, cb + 8, 14, 46, FR["STONE2"], hi=FR["ICE3"], lo=FR["STONE1"], roof=FR["CRYSTAL1"], roof_h=28, spire=True,
          wins=[(-1, 14, 3, 8, 2)], win_col=FR["CRYSTAL2"], win_col2=FR["ICE5"])
    tower(far, 388, cb + 8, 15, 52, FR["STONE2"], hi=FR["ICE3"], lo=FR["STONE1"], roof=FR["CRYSTAL1"], roof_h=32, spire=True,
          wins=[(-1, 16, 3, 8, 3), (-1, 34, 3, 7, 1)], win_col=FR["CRYSTAL2"], win_col2=FR["ICE5"])
    tower(far, 352, cb + 6, 34, 92, FR["STONE2"], hi=FR["ICE3"], lo=FR["STONE1"], roof=FR["CRYSTAL1"], roof_h=46, spire=True,
          wins=[(-9, 20, 4, 10, 3), (6, 24, 4, 10, 2), (-8, 46, 4, 9, 2), (6, 48, 4, 9, 3), (0, 68, 5, 11, 3)],
          win_col=FR["CRYSTAL2"], win_col2=FR["ICE5"], bands=2, band_col=FR["ICE2"], skirt=7)
    tower(far, 352, cb - 86, 16, 24, FR["STONE2"], hi=FR["ICE3"], lo=FR["STONE1"], roof=FR["CRYSTAL2"], roof_h=24, spire=True,
          wins=[(0, 8, 3, 8, 3)], win_col=FR["CRYSTAL2"], win_col2=FR["ICE5"])
    for (gx, gy, sd) in ((342, cb - 40, 1), (362, cb - 24, 2), (352, cb - 70, 3)):
        glow(far, gx, gy, 14, FR["CRYSTAL1"], 0.34, 3, seed=sd)
    # closer snowy ridge
    ys_b = periodic_ridge(random.Random(33), W, 202, 28, harmonics=((1, 0.5), (2, 0.28), (4, 0.16), (7, 0.1)))
    draw_ridge(far, ys_b, FR["STONE1"], rim=FR["ICE2"], rim2=FR["ICE3"])
    _snow_caps(far, ys_b, 202, 28, FR["ICE5"], FR["ICE4"], FR["ICE2"], max_depth=16, thresh=0.2)
    # frozen lake
    far.rect((0, 214, W - 1, 238), FR["ICE1"])
    far.rect((0, 224, W - 1, 238), FR["ICE0"])
    for k in range(18):
        yy = 216 + (k % 4) * 5
        x0 = rf.randint(0, W - 40); ln = rf.randint(16, 60)
        far.line([(x0, yy), (x0 + ln, yy)], FR["ICE2"] if k % 2 else FR["ICE3"], 1)
    for k in range(6):
        ix = rf.randint(10, W - 36); iy = 222 + (k % 2) * 6
        far.poly([(ix, iy + 6), (ix + 14, iy - 6), (ix + 26, iy + 6)], FR["ICE2"])
        far.poly([(ix + 14, iy - 6), (ix + 20, iy + 2), (ix + 14, iy + 6)], FR["ICE3"])
        far.px(ix + 14, iy - 7, FR["ICE5"])
    far.rect((0, 238, W - 1, H - 1), FR["NIGHT2"])
    fog(far, 188, 226, FR["ICE3"], 60, 0.24, seed=9)
    fog(far, 200, 220, FR["ICE5"], 60, 0.12, seed=10)

    # ------------------------------------------------------------------ MID
    mid = Canvas(W, H)
    rm = random.Random(47)
    # icy ceiling fringe with icicles
    ys_mc = periodic_ridge(rm, W, 12, 7, harmonics=((2, 0.3), (5, 0.25), (9, 0.2), (14, 0.14)))
    _top_ridge(mid, ys_mc, FR["STONE1"], rim=FR["ICE2"], rim2=FR["ICE3"])
    for k in range(34):
        sx = rm.randint(0, W - 1); sy = ys_mc[sx] - 1; ln = rm.randint(12, 34); w = rm.randint(6, 11)
        for dx in (-W, 0, W):
            cx = sx + dx
            mid.poly([(cx - w / 2, sy), (cx + w / 2, sy), (cx, sy + ln)], FR["ICE1"])
            mid.line([(cx - w / 2 + 1, sy + 1), (cx, sy + ln)], FR["ICE3"], 1)
            mid.line([(cx + w / 2 - 1, sy + 1), (cx, sy + ln - 2)], FR["ICE0"], 1)
            mid.px(cx, sy + ln + 1, FR["ICE5"])
            mid.px(cx - 1, sy + ln * 0.4, FR["ICE4"])
    # snowy ground
    ys_g = periodic_ridge(random.Random(49), W, 244, 9, harmonics=((1, 0.45), (2, 0.3), (3, 0.18), (5, 0.1)))
    draw_ridge(mid, ys_g, FR["ICE1"], rim=FR["ICE4"], rim2=FR["ICE5"], shade=FR["ICE0"], shade_depth=8)
    # snow drift highlights on the ground
    for k in range(16):
        sx = rm.randint(0, W - 1); sy = int(ridge_y(ys_g, sx)) + 5
        w = rm.randint(10, 26)
        mid.ellipse((sx - w, sy - 3, sx + w, sy + 4), FR["ICE2"])
        mid.ellipse((sx - w + 3, sy - 4, sx + w * 0.3, sy), FR["ICE4"])
        mid.line([(sx - w + 6, sy - 4), (sx + 2, sy - 4)], FR["ICE5"], 1)
    # frozen pines
    for i, (tx, th) in enumerate(((58, 88), (112, 62), (198, 104), (242, 70), (298, 84), (404, 94), (452, 58), (16, 72))):
        for dx in (-W, 0, W):
            by = ridge_y(ys_g, tx) + 6
            pine(mid, tx, by, th, FR["STONE1"], hi=FR["STONE2"], snow=FR["ICE4"], dx=dx, tiers=5)
            pine(mid, tx + 2, by, th, FR["STONE1"], hi=FR["STONE2"], snow=FR["ICE5"], dx=dx, tiers=5) if False else None
            # snow tips glint & trunk shadow
            mid.px(tx + dx, by - th * 0.66, FR["ICE5"]); mid.px(tx + dx - 3, by - th * 0.5, FR["ICE5"])
            mid.px(tx + dx + 2, by - th * 0.3, FR["ICE4"])
    # ice-crystal clusters
    def cluster(dx, x, base, spec, seed=1):
        for k, (ox, w, h) in enumerate(spec):
            crystal(mid, x + dx + ox, base, h, w, FR["ICE2"], FR["ICE4"], FR["ICE1"], glint=FR["CRYSTAL3"], dx=0)
            mid.line([(x + dx + ox + w * 0.1, base - h + 2), (x + dx + ox + w * 0.34, base - h * 0.3)], FR["CRYSTAL2"], 1)
        glow(mid, x + dx, base - spec[0][2] * 0.45, spec[0][2] * 0.9, FR["CRYSTAL1"], 0.22, 4, seed=seed)
    for dx in (-W, 0, W):
        cluster(dx, 276, 248, [(0, 24, 78), (-16, 18, 52), (15, 16, 46), (27, 12, 30), (-27, 12, 28)], seed=3)
        cluster(dx, 22, 250, [(0, 20, 58), (14, 15, 40), (-13, 13, 34)], seed=4)
        cluster(dx, 430, 248, [(0, 18, 46), (12, 13, 30), (-12, 11, 26)], seed=5)
    # ruined frozen arch with icicles
    for dx in (-W, 0, W):
        base = ridge_y(ys_g, 160) + 6
        arch_frame(mid, 160, base, 46, 90, FR["STONE2"], hi=FR["ICE4"], lo=FR["STONE1"], thickness=6, jag=7, seed=3, dx=dx)
        mid.line([(160 + dx - 23, base - 52), (160 + dx - 12, base - 68), (160 + dx, base - 88)], FR["ICE5"], 1)
        for k, ix in enumerate((-16, -11, -3, 6, 13)):
            iy = base - 52 - (3 - abs(k - 2)) * 5
            mid.poly([(160 + dx + ix - 2, iy), (160 + dx + ix + 2, iy), (160 + dx + ix, iy + 8 + k % 3 * 4)], FR["ICE2"])
            mid.px(160 + dx + ix - 1, iy + 1, FR["ICE5"]); mid.px(160 + dx + ix, iy + 9 + k % 3 * 4, FR["ICE5"])
        # snow cap on the arch
        mid.line([(160 + dx - 25, base - 52), (160 + dx - 12, base - 70), (160 + dx, base - 90), (160 + dx + 12, base - 70), (160 + dx + 24, base - 52)], FR["ICE4"], 2)
    # snow boulders & small crystals
    for (sx, r) in ((92, 9), (222, 8), (330, 10), (392, 7), (472, 8)):
        for dx in (-W, 0, W):
            sy = ridge_y(ys_g, sx) + 5 + dx * 0
            mid.ellipse((sx + dx - r, sy - r * 0.8, sx + dx + r, sy + 2), FR["STONE2"])
            mid.ellipse((sx + dx - r + 2, sy - r * 0.9, sx + dx + 2, sy - 1), FR["ICE3"])
            mid.line([(sx + dx - r + 3, sy - r * 0.9), (sx + dx - 1, sy - r * 0.9)], FR["ICE5"], 1)
    glow(mid, 276, 214, 46, FR["CRYSTAL1"], 0.26, 4, seed=14)
    fog(mid, 226, 258, FR["ICE3"], 52, 0.26, seed=11)
    fog(mid, 232, 250, FR["CRYSTAL1"], 36, 0.14, seed=12)

    # ------------------------------------------------------------------ NEAR
    near = Canvas(W, H)
    ys_n = periodic_ridge(random.Random(53), W, 260, 8, harmonics=((1, 0.5), (2, 0.3), (3, 0.15), (6, 0.07)))
    draw_ridge(near, ys_n, FR["NIGHT2"], rim=FR["ICE3"], rim2=FR["ICE4"], shade=FR["NIGHT0"], shade_depth=5)
    # foreground ice shards
    for dx in (-W, 0, W):
        for (ox, w, h) in ((14, 28, 106), (38, 20, 76), (58, 15, 54)):
            crystal(near, ox + dx, 270, h, w, FR["STONE1"], FR["ICE2"], FR["NIGHT1"], glint=FR["ICE5"])
            near.line([(ox + dx + w * 0.1, 270 - h + 3), (ox + dx + w * 0.34, 270 - h * 0.35)], FR["CRYSTAL2"], 1)
            near.px(ox + dx + w * 0.16, 270 - h * 0.52, FR["ICE4"])
        # big foreground snow-laden pine on the right
        pine(near, 436, 272, 136, FR["NIGHT1"], hi=FR["STONE2"], snow=FR["ICE2"], dx=dx, tiers=5, w=64)
        near.px(436 + dx - 12, 272 - 136 * 0.72, FR["ICE5"]); near.px(436 + dx - 20, 272 - 136 * 0.52, FR["ICE5"])
        crystal(near, 468 + dx, 272, 66, 18, FR["STONE1"], FR["ICE2"], FR["NIGHT1"], glint=FR["ICE5"])
        crystal(near, 452 + dx, 272, 40, 12, FR["STONE1"], FR["ICE2"], FR["NIGHT1"], glint=FR["ICE5"])
    # snowdrifts
    rn = random.Random(57)
    for k in range(10):
        sx = rn.randint(0, W - 1); w = rn.randint(18, 40)
        near.ellipse((sx - w, 262, sx + w, 274), FR["NIGHT2"])
        near.arc((sx - w, 262, sx + w, 274), 200, 300, FR["ICE2"], 1)
    # falling snow
    for k in range(260):
        fx = rn.randint(0, W - 1); fy = rn.randint(0, 200)
        r = rn.random()
        for dx in (-W, 0, W):
            if r < 0.66:
                near.px(fx + dx, fy, with_alpha(FR["ICE4"], 200))
            elif r < 0.93:
                near.px(fx + dx, fy, with_alpha(FR["ICE5"], 235))
            else:
                near.px(fx + dx, fy, FR["ICE5"]); near.px(fx + dx + 1, fy, with_alpha(FR["ICE4"], 200)); near.px(fx + dx, fy + 1, with_alpha(FR["ICE4"], 170))
    for k, (fx, fy, rr) in enumerate(((84, 214, 8), (140, 184, 6), (206, 226, 7), (262, 178, 6), (336, 214, 8), (392, 192, 7), (58, 168, 6), (304, 236, 6))):
        wisp(near, fx, fy, FR["CRYSTAL1"], FR["ICE5"], r=rr, seed=k + 2, strength=0.5)
    fog(near, 246, 268, FR["ICE2"], 56, 0.22, seed=19)
    return [sky, far, mid, near]
