"""Background builders A: Forgotten Kingdom, Eternal Forest."""
from __future__ import annotations

import math
import random

import numpy as np

from .pixelkit import Canvas, glow, star4, with_alpha
from .palettes import FORGOTTEN as F, FOREST as FO
from .bg_common import (W, H, band_grad, blend_px, fog, tint_poly, add_stars, periodic_ridge, ridge_y,
                        draw_ridge, cloud, dead_tree, pine, foliage, tower, arch_frame, gear_shape,
                        bubble, crystal, wisp, fern)


# ===========================================================================
# 1. FORGOTTEN KINGDOM — moonlit ruins under a cold sky
# ===========================================================================
def bg_forgotten():
    # ------------------------------------------------------------------ SKY
    sky = band_grad([(0.0, F["NIGHT0"]), (0.24, F["NIGHT1"]), (0.48, F["NIGHT2"]), (0.68, F["NIGHT3"]),
                     (0.83, F["DUSK0"]), (0.94, F["DUSK1"]), (1.0, F["DUSK2"])], sharp=1.25)
    add_stars(sky, 11, 210, 180, F["NIGHT3"], F["DUSK1"], F["MOON2"], big=5, opaque=True)
    mx, my, mr = 366, 62, 24
    glow(sky, mx, my, 84, F["MOON2"], 0.15, 5, seed=3)
    glow(sky, mx, my, 38, F["MOON"], 0.26, 4, seed=4)
    # moon disc with crescent shading
    yy, xx = np.mgrid[0:H, 0:W]
    d1 = (xx - mx) ** 2 + (yy - my) ** 2 <= mr * mr
    d2 = (xx - (mx + 8)) ** 2 + (yy - (my + 7)) ** 2 <= (mr - 2) ** 2
    d3 = (xx - (mx + 12)) ** 2 + (yy - (my + 10)) ** 2 <= (mr - 5) ** 2
    arr = sky.arr()
    arr[d1] = F["MOON"]
    arr[d1 & d2] = F["MOON2"]
    arr[d1 & d3] = F["DUSK0"]
    sky.set_arr(arr)
    for (ox, oy, r) in ((-11, -7, 4), (-3, -12, 3), (-13, 4, 3), (6, -6, 2)):
        sky.ellipse((mx + ox - r, my + oy - r, mx + ox + r, my + oy + r), F["MOON2"])
    sky.px(mx - 6, my - 15, F["MOON"]); sky.px(mx - 14, my - 2, F["MOON"])
    # high clouds & wisps drifting across the moon
    cloud(sky, 276, 96, 150, 16, F["NIGHT2"], hi=F["NIGHT3"], lo=F["DUSK0"], seed=2)
    cloud(sky, 344, 74, 132, 14, F["NIGHT3"], hi=F["DUSK0"], lo=F["DUSK1"], seed=5)
    cloud(sky, -30, 46, 120, 12, F["NIGHT2"], hi=F["NIGHT3"], lo=F["NIGHT1"], seed=7)
    cloud(sky, 60, 118, 110, 12, F["NIGHT3"], hi=F["DUSK0"], lo=F["NIGHT2"], seed=9)
    cloud(sky, 196, 36, 90, 10, F["NIGHT1"], hi=F["NIGHT2"], lo=F["NIGHT0"], seed=11)
    cloud(sky, 400, 122, 100, 11, F["DUSK0"], hi=F["DUSK1"], lo=F["NIGHT2"], seed=13)
    # horizon haze
    fog(sky, 150, 214, F["DUSK1"], 80, 0.30, seed=5)
    fog(sky, 170, 206, F["DUSK2"], 120, 0.16, seed=6)

    # ------------------------------------------------------------------ FAR
    far = Canvas(W, H)
    rng = random.Random(21)
    ys_a = periodic_ridge(rng, 64, 182, 40, harmonics=((1, 0.5), (2, 0.3), (3, 0.2), (4, 0.12), (6, 0.07)))
    draw_ridge(far, ys_a, F["NIGHT2"], rim=F["NIGHT3"], rim2=F["DUSK0"])
    # snow / light streaks down the peaks
    for k in range(26):
        px_ = rng.randint(0, W - 1)
        top = ridge_y(ys_a, px_)
        ln = rng.randint(6, 22)
        far.line([(px_ + rng.randint(-2, 2), top + 3), (px_ + rng.randint(-3, 3), top + 3 + ln)], F["NIGHT3"], 1)
    # the far citadel on its crag
    cb = ridge_y(ys_a, 96) + 6
    far.rect((44, cb - 16, 152, cb + 6), F["NIGHT2"])
    far.line([(44, cb - 16), (152, cb - 16)], F["NIGHT3"], 1)
    far.line([(44, cb - 15), (152, cb - 15)], F["NIGHT2"], 1)
    for x in range(44, 152, 9):
        far.rect((x, cb - 20, x + 4, cb - 16), F["NIGHT2"])
        far.px(x, cb - 20, F["NIGHT3"]); far.px(x + 4, cb - 20, F["DUSK0"])
    for x in (58, 74, 118, 134):
        far.rect((x, cb - 11, x + 1, cb - 7), F["CYAN1"])
    tower(far, 50, cb + 6, 12, 40, F["NIGHT2"], hi=F["DUSK0"], lo=F["NIGHT1"], roof=F["NIGHT2"], roof_h=18, spire=True, band_col=F["NIGHT3"], bands=1)
    tower(far, 146, cb + 8, 13, 36, F["NIGHT2"], hi=F["DUSK0"], lo=F["NIGHT1"], roof=F["NIGHT2"], roof_h=16, spire=True)
    tower(far, 68, cb + 4, 17, 58, F["NIGHT2"], hi=F["DUSK0"], lo=F["NIGHT1"], roof=F["NIGHT2"], roof_h=22, spire=True,
          wins=[(-2, 16, 3, 8, 2), (-2, 36, 3, 7, 3)], win_col=F["CYAN1"], win_col2=F["CYAN2"], banner=F["BANNER2"])
    tower(far, 128, cb + 4, 19, 64, F["NIGHT2"], hi=F["DUSK0"], lo=F["NIGHT1"], roof=F["NIGHT2"], roof_h=26, spire=True,
          wins=[(-2, 14, 3, 8, 1), (-3, 34, 3, 8, 3), (2, 48, 2, 6, 2)], win_col=F["CYAN1"], win_col2=F["CYAN2"])
    tower(far, 96, cb + 4, 42, 88, F["NIGHT2"], hi=F["DUSK0"], lo=F["NIGHT1"], roof=F["NIGHT2"], roof_h=36, spire=True,
          wins=[(-11, 20, 4, 10, 3), (7, 22, 4, 10, 2), (-10, 46, 4, 9, 2), (7, 48, 4, 9, 3), (0, 68, 6, 11, 3)],
          win_col=F["CYAN1"], win_col2=F["CYAN2"], banner=F["BANNER2"], bands=2, band_col=F["NIGHT3"], skirt=8)
    # side turret high on the keep
    tower(far, 96, cb - 84, 18, 26, F["NIGHT2"], hi=F["DUSK0"], lo=F["NIGHT1"], roof=F["NIGHT2"], roof_h=22, spire=True,
          wins=[(0, 8, 3, 8, 3)], win_col=F["CYAN1"], win_col2=F["CYAN2"])
    for (gx, gy, sd) in ((82, cb - 62, 1), (112, cb - 34, 2), (70, cb - 36, 3)):
        glow(far, gx, gy, 11, F["CYAN1"], 0.34, 3, seed=sd)
    # second ridge, closer & darker
    ys_b = periodic_ridge(random.Random(33), 56, 208, 26, harmonics=((1, 0.5), (2, 0.28), (4, 0.14), (7, 0.08)))
    draw_ridge(far, ys_b, F["NIGHT1"], rim=F["NIGHT2"], rim2=F["NIGHT1"])
    for tx in (14, 150, 172, 214, 290, 336, 402, 452):
        ty = ridge_y(ys_b, tx) + 3
        dead_tree(far, tx, ty, 30, F["NIGHT1"], seed=tx, thick=2, depth_max=3, twig=F["NIGHT2"])
    fog(far, 198, 236, F["DUSK0"], 64, 0.26, seed=7)

    # ------------------------------------------------------------------ MID
    mid = Canvas(W, H)
    rngm = random.Random(77)
    ys_g = periodic_ridge(rngm, 44, 240, 11, harmonics=((1, 0.45), (2, 0.3), (3, 0.15), (5, 0.08)))
    draw_ridge(mid, ys_g, F["STONE0"], rim=F["STONE2"], rim2=F["STONE1"], shade=F["NIGHT0"], shade_depth=7)

    def wrap(fn):
        for dx in (-W, 0, W):
            fn(dx)

    def pillar(dx, x, base, w, h, torch=False, broken=0.0, window=False):
        x0, x1 = x + dx - w / 2.0, x + dx + w / 2.0
        top = base - h
        mid.rect((x0, top, x1, base), F["STONE0"])
        mid.rect((x0, top, x0 + max(2, w * 0.2), base), F["STONE1"])
        mid.line([(x0, top), (x0, base)], F["STONE2"], 1)
        mid.rect((x1 - max(2, w * 0.2), top, x1, base), F["NIGHT1"])
        for yy in range(int(top + 12), int(base - 6), 18):
            mid.line([(x0 + 1, yy), (x1 - 1, yy)], F["NIGHT0"], 1)
            mid.line([(x0 + 2, yy + 1), (x0 + 5, yy + 1)], F["STONE2"], 1)
        # plinth & capital
        mid.rect((x0 - 3, base - 5, x1 + 3, base), F["STONE0"])
        mid.line([(x0 - 3, base - 5), (x1 + 3, base - 5)], F["STONE2"], 1)
        mid.line([(x0 - 3, base - 2), (x1 + 3, base - 2)], F["NIGHT0"], 1)
        if broken <= 0:
            mid.rect((x0 - 3, top - 3, x1 + 3, top + 3), F["STONE0"])
            mid.line([(x0 - 3, top - 3), (x1 + 3, top - 3)], F["STONE3"], 1)
            mid.line([(x0 - 3, top + 3), (x1 + 3, top + 3)], F["NIGHT0"], 1)
        else:
            # jagged broken top (cut transparent)
            b = broken * h
            mid.poly([(x0 - 4, top - 2), (x0 + w * 0.25, top + b * 0.4), (x0 + w * 0.5, top + b * 0.1), (x0 + w * 0.78, top + b * 0.7), (x1 + 4, top + b * 0.3), (x1 + 4, top - 2)], (0, 0, 0, 0))
            mid.line([(x0 + w * 0.25, top + b * 0.4), (x0 + w * 0.5, top + b * 0.1), (x0 + w * 0.78, top + b * 0.7)], F["STONE2"], 1)
        if torch:
            tcx, tcy = x + dx, top - 3
            mid.poly([(tcx - 4, tcy - 4), (tcx + 4, tcy - 4), (tcx + 2, tcy), (tcx - 2, tcy)], F["STONE1"])
            mid.line([(tcx - 4, tcy - 4), (tcx + 4, tcy - 4)], F["STONE3"], 1)
            glow(mid, tcx, tcy - 10, 26, F["CYAN1"], 0.34, 4, seed=int(x))
            mid.poly([(tcx - 2, tcy - 4), (tcx - 3, tcy - 9), (tcx - 1, tcy - 14), (tcx + 1, tcy - 20), (tcx + 2, tcy - 13), (tcx + 4, tcy - 8), (tcx + 2, tcy - 4)], F["CYAN1"])
            mid.poly([(tcx - 1, tcy - 5), (tcx, tcy - 11), (tcx + 1, tcy - 16), (tcx + 2, tcy - 9), (tcx + 1, tcy - 5)], F["CYAN2"])
            mid.px(tcx, tcy - 8, F["CYAN3"]); mid.px(tcx + 1, tcy - 12, F["CYAN3"]); mid.px(tcx - 1, tcy - 6, F["CYAN3"])
            mid.px(tcx - 3, tcy - 23, F["CYAN2"]); mid.px(tcx + 2, tcy - 27, F["CYAN1"]); mid.px(tcx - 1, tcy - 31, F["CYAN2"])
        if window:
            wx = (x0 + x1) / 2
            wy = top + h * 0.36
            mid.poly([(wx, wy - 8), (wx + 4, wy - 2), (wx + 4, wy + 8), (wx - 4, wy + 8), (wx - 4, wy - 2)], F["NIGHT0"])
            mid.poly([(wx, wy - 5), (wx + 2, wy - 1), (wx + 2, wy + 6), (wx - 2, wy + 6), (wx - 2, wy - 1)], F["CYAN0"])
            mid.line([(wx, wy - 4), (wx, wy + 6)], F["NIGHT0"], 1)
            glow(mid, wx, wy + 1, 14, F["CYAN1"], 0.30, 3, seed=int(x + 3))

    def wall(dx, x, base, w, h, holes=(), jag=0, seed=0, top_blocks=True):
        x0, x1 = x + dx - w / 2.0, x + dx + w / 2.0
        top = base - h
        mid.rect((x0, top, x1, base), F["STONE0"])
        mid.rect((x0, top, x0 + 3, base), F["STONE1"])
        mid.line([(x0, top), (x0, base)], F["STONE2"], 1)
        mid.rect((x1 - 4, top, x1, base), F["NIGHT1"])
        # brick lines
        for k, yy in enumerate(range(int(top + 5), int(base), 7)):
            mid.line([(x0 + 1, yy), (x1 - 1, yy)], F["NIGHT0"], 1)
            off = 0 if k % 2 else 5
            for bx in range(int(x0) + 2 + off, int(x1) - 1, 10):
                mid.line([(bx, yy + 1), (bx, yy + 5)], F["NIGHT0"], 1)
                if bx + 2 < x1 - 1:
                    mid.px(bx + 1, yy + 1, F["STONE2"])
        for (ox, oy, ww, hh) in holes:
            hx, hy = x0 + ox, top + oy
            # pointed window hole cut transparent
            mid.poly([(hx + ww / 2, hy - 3), (hx + ww, hy + hh * 0.28), (hx + ww, hy + hh), (hx, hy + hh), (hx, hy + hh * 0.28)], (0, 0, 0, 0))
            mid.line([(hx + ww / 2, hy - 3), (hx + ww, hy + hh * 0.28), (hx + ww, hy + hh)], F["STONE2"], 1)
            mid.line([(hx + ww / 2, hy - 3), (hx, hy + hh * 0.28), (hx, hy + hh)], F["STONE1"], 1)
            mid.line([(hx + ww, hy + hh), (hx, hy + hh)], F["STONE3"], 2)
        if top_blocks:
            for bx in range(int(x0), int(x1) - 3, 9):
                mid.rect((bx, top - 3, bx + 5, top), F["STONE0"])
                mid.line([(bx, top - 3), (bx + 5, top - 3)], F["STONE3"], 1)
                mid.line([(bx + 5, top - 3), (bx + 5, top)], F["NIGHT1"], 1)
        if jag:
            rj = random.Random(seed)
            pts = [(x0 - 2, top - 4)]
            t = 0.0
            while t < 1.0:
                t += rj.uniform(0.1, 0.22)
                pts.append((x0 - 2 + (x1 - x0 + 4) * min(1.0, t), top - 2 + rj.uniform(-1, jag)))
            pts += [(x1 + 2, top - jag - 6), (x1 + 2, top - 4)]
            mid.poly(pts, (0, 0, 0, 0))

    def obelisk(dx, x, base, w, h):
        x0, x1 = x + dx - w / 2, x + dx + w / 2
        top = base - h
        mid.poly([(x0 - 3, base), (x0, top + 6), (x + dx, top), (x1, top + 6), (x1 + 3, base)], F["STONE0"])
        mid.line([(x0 - 2, base), (x0, top + 6), (x + dx, top)], F["STONE2"], 1)
        mid.line([(x0 + 3, top + 8), (x0 + 3, base - 4)], F["STONE1"], 2)
        mid.line([(x1 - 1, top + 7), (x1 - 1, base - 2)], F["NIGHT1"], 2)
        # glowing rune column
        for k, yy in enumerate(range(int(top + 14), int(base - 8), 12)):
            gy = yy
            mid.line([(x + dx - 3, gy), (x + dx + 3, gy)], F["CYAN1"], 1)
            mid.line([(x + dx, gy - 3), (x + dx, gy + 4)], F["CYAN0"], 1)
            mid.px(x + dx, gy, F["CYAN2"])
            if k % 2 == 0:
                mid.px(x + dx - 2, gy + 1, F["CYAN1"]); mid.px(x + dx + 2, gy + 1, F["CYAN1"])
        glow(mid, x + dx, top + h * 0.5, 22, F["CYAN1"], 0.26, 4, seed=int(x + 5))
        glow(mid, x + dx, top, 16, F["CYAN2"], 0.34, 4, seed=int(x + 9))
        mid.poly([(x + dx, top - 8), (x + dx + 4, top - 2), (x + dx, top + 2), (x + dx - 4, top - 2)], F["CYAN2"])
        mid.px(x + dx, top - 3, F["CYAN3"]); mid.px(x + dx - 1, top - 1, F["CYAN3"])

    G = lambda x: ridge_y(ys_g, x) + 6
    # 1) torch pillar (left)
    wrap(lambda dx: pillar(dx, 24, G(24), 15, 86, torch=True))
    # 2) ruined wall with two lancet windows
    wrap(lambda dx: wall(dx, 82, G(82), 62, 44, holes=[(12, 12, 10, 22), (38, 10, 11, 24)], jag=6, seed=71))
    # 3) broken arch gate
    wrap(lambda dx: arch_frame(mid, 144, G(144), 48, 92, F["STONE0"], hi=F["STONE2"], lo=F["NIGHT1"], thickness=6, jag=8, seed=72, dx=dx))
    wrap(lambda dx: (mid.line([(144 + dx - 24, G(144) - 53), (144 + dx - 21, G(144) - 62)], F["STONE2"], 1),
                     mid.px(144 + dx + 18, G(144) - 66, F["CYAN2"])))
    # ivy on the arch
    for k in range(9):
        ix = 124 + k * 2; iy = G(144) - 20 - k * 5
        mid.px(ix, iy, F["MOSS2"]); mid.px(ix + 1, iy - 1, F["MOSS3"]); mid.px(ix - 1, iy + 2, F["MOSS1"])
    # 4) colonnade — lintel with hanging arch fragments
    def colonnade(dx):
        bx = 204 + dx; base = G(204); top = base - 70
        mid.rect((bx - 30, top, bx + 30, top + 8), F["STONE0"])
        mid.line([(bx - 30, top), (bx + 30, top)], F["STONE3"], 1)
        mid.line([(bx - 30, top + 8), (bx + 30, top + 8)], F["NIGHT0"], 1)
        for k in range(5):
            mid.rect((bx - 28 + k * 13, top - 3, bx - 24 + k * 13, top), F["STONE0"])
            mid.px(bx - 28 + k * 13, top - 3, F["STONE2"])
        for px_ in (bx - 24, bx - 4, bx + 16):
            mid.rect((px_, top + 8, px_ + 8, base), F["STONE0"])
            mid.line([(px_, top + 8), (px_, base)], F["STONE2"], 1)
            mid.rect((px_ + 6, top + 8, px_ + 8, base), F["NIGHT1"])
            mid.rect((px_ - 1, base - 4, px_ + 9, base), F["STONE0"])
            mid.line([(px_ - 1, base - 4), (px_ + 9, base - 4)], F["STONE2"], 1)
        # hanging curved arch between pillars (broken)
        for k in range(22):
            t = k / 21.0
            ax = bx - 16 + t * 20
            ay = top + 8 + math.sin(t * math.pi) * 9
            mid.line([(ax, ay), (ax + 1, ay + 3)], F["STONE0"], 2)
            if k % 3 == 0:
                mid.px(ax, ay, F["STONE2"])
        mid.line([(bx + 2, top + 17), (bx + 2, top + 24)], F["STONE0"], 2); mid.px(bx + 2, top + 24, F["STONE2"])
    wrap(colonnade)
    # 5) broken watchtower with a lit lancet window & hanging banner
    def watchtower(dx):
        bx = 268 + dx; base = G(268)
        tower(mid, bx - dx, base, 40, 108, F["STONE0"], hi=F["STONE2"], lo=F["NIGHT1"], roof=F["STONE0"], roof_h=0, crenels=0,
              wins=[], win_col=F["CYAN1"], dx=dx)
        # stone texture bands
        for yy in range(int(base - 104), int(base - 6), 9):
            mid.line([(bx - 20, yy), (bx + 20, yy)], F["NIGHT0"], 1)
            for k in range(3):
                qx = bx - 18 + ((yy * 7 + k * 13) % 34)
                mid.line([(qx, yy + 1), (qx, yy + 4)], F["NIGHT0"], 1)
            mid.px(bx - 19, yy + 1, F["STONE2"]); mid.px(bx - 14, yy + 5, F["STONE1"])
        # broken crenellated top (cut)
        mid.poly([(bx - 22, base - 112), (bx - 12, base - 98), (bx - 4, base - 106), (bx + 4, base - 96), (bx + 12, base - 108), (bx + 22, base - 100), (bx + 22, base - 112)], (0, 0, 0, 0))
        mid.line([(bx - 22, base - 112), (bx - 12, base - 98), (bx - 4, base - 106), (bx + 4, base - 96)], F["STONE2"], 1)
        for k, (mx, mh) in enumerate(((-20, 8), (-11, 5), (10, 7), (17, 4))):
            mid.rect((bx + mx, base - 108 - mh, bx + mx + 6, base - 104), F["STONE0"])
            mid.line([(bx + mx, base - 108 - mh), (bx + mx + 6, base - 108 - mh)], F["STONE2"], 1)
        # lancet window lit from within
        wx, wy = bx + 4, base - 82
        mid.poly([(wx, wy - 12), (wx + 7, wy - 3), (wx + 7, wy + 14), (wx - 7, wy + 14), (wx - 7, wy - 3)], F["NIGHT0"])
        mid.poly([(wx, wy - 9), (wx + 4, wy - 2), (wx + 4, wy + 11), (wx - 4, wy + 11), (wx - 4, wy - 2)], F["CYAN0"])
        mid.poly([(wx - 2, wy - 1), (wx + 1, wy + 3), (wx, wy + 10), (wx - 3, wy + 10)], F["CYAN1"])
        mid.line([(wx, wy - 9), (wx, wy + 11)], F["NIGHT0"], 1); mid.line([(wx - 4, wy + 4), (wx + 4, wy + 4)], F["NIGHT0"], 1)
        mid.px(wx - 1, wy, F["CYAN3"]); mid.px(wx - 2, wy + 6, F["CYAN2"])
        glow(mid, wx, wy + 1, 22, F["CYAN1"], 0.30, 4, seed=31)
        # banner
        mid.line([(bx - 9, base - 78), (bx + 1, base - 78)], F["BANNER2"], 2)
        mid.poly([(bx - 8, base - 77), (bx, base - 77), (bx, base - 54), (bx - 4, base - 59), (bx - 8, base - 52)], F["BANNER1"])
        mid.line([(bx - 7, base - 76), (bx - 7, base - 56)], F["BANNER2"], 1)
        mid.px(bx - 4, base - 67, F["GOLD2"]); mid.px(bx - 4, base - 64, F["GOLD2"]); mid.px(bx - 4, base - 61, F["BANNER3"])
        # rubble at foot
        for (ox, w_, h_) in ((-24, 10, 7), (16, 12, 9), (24, 7, 5)):
            mid.poly([(bx + ox, base + 2), (bx + ox + 2, base - h_), (bx + ox + w_, base - h_ + 3), (bx + ox + w_ + 2, base + 2)], F["STONE0"])
            mid.line([(bx + ox + 2, base - h_), (bx + ox + w_, base - h_ + 3)], F["STONE2"], 1)
    wrap(watchtower)
    # 6) leaning arch + dead tree
    wrap(lambda dx: arch_frame(mid, 338, G(338), 36, 64, F["STONE0"], hi=F["STONE2"], lo=F["NIGHT1"], thickness=5, jag=5, seed=75, dx=dx))
    wrap(lambda dx: dead_tree(mid, 362, G(362) + 4, 112, F["STONE0"], dx=dx, lean=0.1, seed=12, thick=6, depth_max=4, twig=F["STONE2"]))
    # 7) rune obelisk
    wrap(lambda dx: obelisk(dx, 404, G(404), 16, 80))
    # 8) ruined wall + small gate
    wrap(lambda dx: wall(dx, 452, G(452), 48, 34, holes=[(18, 8, 12, 22)], jag=7, seed=79))
    wrap(lambda dx: pillar(dx, 478, G(478), 12, 50, broken=0.3))
    # fog weaving through the ruins
    fog(mid, 214, 254, F["DUSK0"], 86, 0.32, seed=9)
    fog(mid, 228, 250, F["MOON2"], 70, 0.14, seed=10)

    # ------------------------------------------------------------------ NEAR
    near = Canvas(W, H)
    ys_n = periodic_ridge(random.Random(91), 50, 258, 8, harmonics=((1, 0.5), (2, 0.3), (3, 0.15), (6, 0.06)))
    draw_ridge(near, ys_n, F["NIGHT0"], rim=F["NIGHT2"], rim2=F["STONE0"])
    rn = random.Random(101)

    def gravestone(dx, x, w, h, cross=False, tilt=0.0, base=None):
        base = base if base is not None else ridge_y(ys_n, x) + 5
        cx = x + dx
        if cross:
            near.rect((cx - w / 2, base - h, cx + w / 2, base), F["NIGHT0"])
            near.rect((cx - w * 1.1, base - h * 0.74, cx + w * 1.1, base - h * 0.74 + max(2, w * 0.5)), F["NIGHT0"])
            near.line([(cx - w / 2, base - h), (cx - w / 2, base)], F["NIGHT2"], 1)
            near.line([(cx - w * 1.1, base - h * 0.74), (cx + w * 1.1, base - h * 0.74)], F["NIGHT2"], 1)
            near.px(cx, base - h, F["STONE2"])
        else:
            near.poly([(cx - w / 2, base), (cx - w / 2, base - h + 4), (cx - w * 0.25, base - h), (cx + w * 0.25, base - h), (cx + w / 2, base - h + 4), (cx + w / 2, base)], F["NIGHT0"])
            near.line([(cx - w / 2, base), (cx - w / 2, base - h + 4), (cx - w * 0.25, base - h), (cx + w * 0.25, base - h)], F["NIGHT2"], 1)
            near.line([(cx, base - h + 5), (cx, base - h * 0.5)], F["STONE0"], 1)
            near.line([(cx - w * 0.22, base - h + 9), (cx + w * 0.22, base - h + 9)], F["STONE0"], 1)
            near.px(cx, base - h + 3, F["STONE1"])

    for (gx, gw, gh, cr) in ((58, 10, 17, False), (74, 8, 22, True), (90, 11, 14, False), (168, 9, 15, False), (300, 10, 19, True), (316, 8, 13, False)):
        wrap(lambda dx, gx=gx, gw=gw, gh=gh, cr=cr: gravestone(dx, gx, gw, gh, cross=cr))
    # iron fence
    def fence(dx):
        x0 = 112 + dx; base = ridge_y(ys_n, 136) + 6
        near.line([(x0, base - 8), (x0 + 58, base - 8)], F["NIGHT0"], 2)
        near.line([(x0, base - 16), (x0 + 58, base - 16)], F["NIGHT0"], 2)
        near.line([(x0, base - 9), (x0 + 58, base - 9)], F["NIGHT2"], 1)
        for k in range(8):
            px_ = x0 + k * 8
            near.line([(px_, base), (px_, base - 22)], F["NIGHT0"], 2)
            near.poly([(px_ - 2, base - 22), (px_, base - 27), (px_ + 2, base - 22)], F["NIGHT0"])
            near.px(px_ - 1, base - 23, F["NIGHT2"])
            near.px(px_, base - 27, F["STONE2"])
    wrap(fence)
    # big leaning cross and dead trees
    wrap(lambda dx: dead_tree(near, 416, ridge_y(ys_n, 416) + 6, 128, F["NIGHT0"], dx=dx, lean=-0.12, seed=22, thick=7, depth_max=4, twig=F["STONE0"]))
    wrap(lambda dx: dead_tree(near, 214, ridge_y(ys_n, 214) + 6, 62, F["NIGHT0"], dx=dx, lean=0.18, seed=25, thick=4, depth_max=3, twig=F["NIGHT2"]))
    wrap(lambda dx: dead_tree(near, 356, ridge_y(ys_n, 356) + 6, 40, F["NIGHT0"], dx=dx, lean=-0.2, seed=26, thick=3, depth_max=3, twig=F["NIGHT2"]))
    # grass tufts along the near ridge
    for k in range(90):
        gx = rn.randint(0, W - 1)
        gy = int(ridge_y(ys_n, gx)) + rn.randint(0, 5)
        hh = rn.randint(3, 7)
        near.line([(gx, gy), (gx + rn.randint(-2, 2), gy - hh)], F["NIGHT0"], 1)
        near.px(gx + rn.randint(-2, 2), gy - hh, F["NIGHT2"] if k % 3 == 0 else F["STONE0"])
    # drifting cyan wisps
    for k, (wx_, wy_, rr) in enumerate(((50, 232, 9), (128, 240, 7), (236, 230, 8), (330, 242, 6), (392, 228, 9), (462, 238, 7))):
        wisp(near, wx_, wy_, F["CYAN1"], F["CYAN3"], r=rr, seed=k + 3, strength=0.5)
    fog(near, 250, 268, F["NIGHT1"], 70, 0.26, seed=15)
    return [sky, far, mid, near]


# ===========================================================================
# 2. ETERNAL FOREST — moon shafts through a colossal canopy
# ===========================================================================
def bg_forest():
    # ------------------------------------------------------------------ SKY
    sky = band_grad([(0.0, FO["NIGHT0"]), (0.22, FO["NIGHT1"]), (0.44, FO["NIGHT2"]), (0.62, FO["NIGHT3"]),
                     (0.78, FO["LEAF0"]), (0.9, FO["WATER0"]), (1.0, FO["WATER1"])], sharp=1.2)
    add_stars(sky, 5, 80, 140, FO["NIGHT3"], FO["WATER1"], FO["GLOW2"], big=4, opaque=True)
    mx, my = 334, 52
    glow(sky, mx, my, 116, FO["GLOW1"], 0.18, 6, seed=3)
    glow(sky, mx, my, 46, FO["GLOW2"], 0.28, 4, seed=4)
    sky.ellipse((mx - 17, my - 17, mx + 17, my + 17), FO["GLOW2"])
    sky.ellipse((mx - 11, my - 13, mx + 15, my + 13), FO["WATER3"])
    for (ox, oy, r) in ((-6, -5, 4), (3, 1, 5), (-2, 8, 3), (-9, 2, 2)):
        sky.ellipse((mx + ox - r, my + oy - r, mx + ox + r, my + oy + r), FO["GLOW2"])
    sky.px(mx - 8, my - 9, FO["GLOW3"]); sky.px(mx - 5, my - 7, FO["GLOW3"]); sky.px(mx - 2, my + 3, FO["GLOW3"])
    # god rays
    tint_poly(sky, [(318, 66), (350, 66), (452, 270), (286, 270)], FO["GLOW2"], 86, density=0.30, seed=3)
    tint_poly(sky, [(326, 66), (342, 66), (382, 270), (330, 270)], FO["GLOW3"], 70, density=0.34, seed=4)
    tint_poly(sky, [(240, 96), (262, 90), (176, 270), (96, 270)], FO["WATER2"], 52, density=0.22, seed=5)
    tint_poly(sky, [(60, 100), (76, 96), (10, 270), (-60, 270)], FO["GLOW1"], 44, density=0.18, seed=6)
    fog(sky, 156, 212, FO["WATER1"], 116, 0.34, seed=7)
    fog(sky, 178, 206, FO["GLOW1"], 70, 0.2, seed=8)

    # ------------------------------------------------------------------ FAR
    far = Canvas(W, H)
    rng = random.Random(31)
    # distant canopy line
    ys_c = periodic_ridge(rng, 72, 170, 16, harmonics=((2, 0.26), (5, 0.24), (9, 0.2), (14, 0.13), (23, 0.08)))
    draw_ridge(far, ys_c, FO["LEAF0"], rim=FO["NIGHT3"], rim2=FO["LEAF1"])
    # distant trunks
    for i, (tx, tw, top) in enumerate(((26, 26, 64), (100, 20, 84), (170, 30, 58), (240, 22, 92), (302, 16, 104), (384, 28, 70), (446, 20, 82))):
        far.rect((tx - tw / 2, top, tx + tw / 2, H), FO["BARK0"])
        far.poly([(tx - tw / 2, 252), (tx - tw / 2 - 12, H), (tx - tw / 2 + 1, H), (tx - tw / 2, 236)], FO["BARK0"])
        far.poly([(tx + tw / 2, 252), (tx + tw / 2 + 12, H), (tx + tw / 2 - 1, H), (tx + tw / 2, 236)], FO["BARK0"])
        far.line([(tx - tw / 2 + 1, top), (tx - tw / 2 + 1, H)], FO["NIGHT3"], 1)
        far.line([(tx - tw / 2 + 3, top + 4), (tx - tw / 2 + 3, 244)], FO["LEAF0"], 2)
        for k in range(4):
            yy = 110 + k * 34 + (i * 13) % 17
            far.line([(tx - tw / 2 + 4, yy), (tx + tw / 2 - 5, yy + 3)], FO["NIGHT2"], 1)
            far.line([(tx - tw / 2 + 5, yy + 1), (tx + tw / 2 - 7, yy + 4)], FO["LEAF0"], 2)
        sgn = -1 if i % 2 == 0 else 1
        far.line([(tx + sgn * tw / 2, top + 28), (tx + sgn * (tw / 2 + 28), top + 8)], FO["BARK0"], 4)
        far.line([(tx + sgn * tw / 2, top + 58), (tx + sgn * (tw / 2 + 20), top + 44)], FO["BARK0"], 2)
    # silhouetted distant canopy crowns
    for i, (cx, cy, rx, ry) in enumerate(((6, 18, 56, 30), (72, 26, 44, 24), (128, 12, 50, 30), (196, 20, 56, 30),
                                           (268, 14, 42, 24), (318, 24, 34, 18), (372, 20, 46, 26), (422, 30, 40, 22), (466, 14, 46, 28))):
        for dx in (-W, 0, W):
            foliage(far, cx, cy, rx, ry, FO["LEAF0"], hi=FO["NIGHT3"], lo=None, dx=dx, seed=110 + i)
    # distant hanging vines
    rv = random.Random(37)
    for k in range(22):
        vx = rv.randint(0, W - 1); vy = rv.randint(24, 60); ln = rv.randint(24, 70)
        pts = [(vx + math.sin(j * 0.5 + k) * 1.8, vy + j) for j in range(0, ln, 4)]
        far.line(pts, FO["LEAF0"], 1)
        far.px(pts[-1][0], pts[-1][1] + 1, FO["NIGHT3"])
    fog(far, 138, 206, FO["WATER1"], 104, 0.30, seed=9)
    fog(far, 160, 192, FO["GLOW1"], 56, 0.2, seed=10)

    # ------------------------------------------------------------------ MID
    mid = Canvas(W, H)
    rngm = random.Random(47)
    ys_m = periodic_ridge(rngm, 46, 246, 8, harmonics=((1, 0.5), (2, 0.3), (3, 0.15), (5, 0.07)))
    draw_ridge(mid, ys_m, FO["NIGHT1"], rim=FO["LEAF1"], rim2=FO["LEAF2"], shade=FO["NIGHT0"], shade_depth=6)

    def trunk(x, w, seed, top=-10, base=H):
        rngt = random.Random(seed)
        x0, x1 = x - w / 2, x + w / 2
        # root flare (behind body)
        lx = x0 + w * 0.08
        mid.poly([(lx, 200), (x0 - w * 0.62, H), (x0 + w * 0.05, H), (lx + 4, 226)], FO["BARK1"])
        mid.poly([(x1 - w * 0.1, 204), (x1 + w * 0.58, H), (x1 - w * 0.1, H), (x1 - w * 0.06, 228)], FO["BARK0"])
        mid.poly([(lx + 2, 214), (x0 - w * 0.3, H), (x0 - w * 0.16, H), (lx + 8, 220)], FO["BARK2"])
        # body
        mid.rect((x0, top, x1, base), FO["BARK1"])
        mid.rect((x0, top, x0 + w * 0.2, base), FO["BARK3"])
        mid.rect((x0 + w * 0.2, top, x0 + w * 0.3, base), FO["BARK2"])
        mid.line([(x0, top), (x0, 208), (x0 - w * 0.5, H - 2)], FO["BARK4"], 2)
        mid.rect((x1 - w * 0.24, top, x1, base), FO["BARK0"])
        mid.rect((x1 - w * 0.3, top, x1 - w * 0.24, base), FO["BARK2"])
        # bark grooves
        for k in range(int(w * 0.6)):
            gx = x0 + w * (0.3 + 0.48 * rngt.random())
            gy = rngt.randint(0, 214)
            gl = rngt.randint(14, 44)
            mid.line([(gx, gy), (gx + rngt.randint(-2, 2), gy + gl)], FO["BARK0"], rngt.choice((1, 1, 2)))
            mid.line([(gx + 2, gy + 4), (gx + 2, gy + gl * 0.62)], FO["BARK2"], 1)
        # moss
        for k in range(5):
            my_ = 36 + k * 44 + rngt.randint(-10, 10)
            mw = w * (0.28 + rngt.random() * 0.3)
            mx_ = x0 + rngt.random() * (w - mw)
            mid.ellipse((mx_, my_ - 4, mx_ + mw, my_ + 4), FO["MOSS1"])
            mid.line([(mx_ + 3, my_ - 4), (mx_ + mw - 4, my_ - 4)], FO["MOSS2"], 1)
            mid.px(mx_ + mw * 0.4, my_ + 1, FO["LEAF3"]); mid.px(mx_ + mw * 0.6, my_ + 2, FO["LEAF2"])
        return x0, x1

    def knot(x, y, r=6):
        mid.ellipse((x - r, y - r * 1.3, x + r, y + r * 1.3), FO["BARK0"])
        mid.ellipse((x - r + 2, y - r + 2, x + r - 2, y + r - 2), FO["BARK2"])
        mid.ellipse((x - r + 4, y - r + 5, x + r - 4, y + r - 5), FO["BARK0"])
        mid.px(x - r + 3, y - r + 3, FO["BARK3"])

    def shelf(x, y, sgn=1, s=1.0, seed=1):
        pts = [(x, y), (x + sgn * 16 * s, y + 2 * s), (x + sgn * 19 * s, y + 5 * s), (x + sgn * 10 * s, y + 8 * s), (x, y + 6 * s)]
        mid.poly(pts, FO["GLOW0"])
        mid.line([(x, y), (x + sgn * 16 * s, y + 2 * s)], FO["GLOW1"], 2)
        mid.line([(x + sgn * 4 * s, y + 3.5 * s), (x + sgn * 15 * s, y + 5 * s)], FO["GLOW2"], 1)
        mid.px(x + sgn * 11 * s, y + 7 * s, FO["GLOW3"]); mid.px(x + sgn * 6 * s, y + 6 * s, FO["GLOW2"])
        glow(mid, x + sgn * 9 * s, y + 6 * s, 13 * s, FO["GLOW1"], 0.4, 4, seed=seed)

    # hero trunks
    trunk(30, 46, 1)
    trunk(152, 34, 2)
    trunk(288, 54, 3)
    trunk(424, 40, 4)
    knot(24, 128, 7); knot(300, 102, 9); knot(430, 150, 6); knot(146, 78, 5)
    shelf(46, 150, 1, 1.0, 1); shelf(50, 186, 1, 0.8, 2)
    shelf(272, 140, -1, 1.1, 3); shelf(266, 176, -1, 0.8, 4)
    shelf(404, 168, 1, 0.9, 5); shelf(160, 166, 1, 0.8, 6); shelf(14, 94, 1, 0.75, 7)

    # mid canopy masses
    for i, (cx, cy, rx, ry) in enumerate(((-8, 14, 74, 42), (74, 30, 56, 32), (166, 8, 66, 42), (248, 32, 48, 26),
                                           (330, 2, 38, 22), (382, 28, 54, 32), (458, 14, 62, 38))):
        for dx in (-W, 0, W):
            foliage(mid, cx, cy, rx, ry, FO["LEAF1"], hi=FO["LEAF2"], lo=FO["LEAF0"], dx=dx, seed=40 + i)
            foliage(mid, cx + rx * 0.08, cy - ry * 0.14, rx * 0.64, ry * 0.56, FO["LEAF2"], hi=FO["LEAF3"], lo=None, dx=dx, seed=60 + i)
            foliage(mid, cx - rx * 0.12, cy - ry * 0.28, rx * 0.36, ry * 0.3, FO["LEAF3"], hi=FO["LEAF4"], lo=None, dx=dx, seed=80 + i)

    # hanging vines (two layers)
    rvg = random.Random(71)
    for k in range(30):
        vx = rvg.randint(0, W - 1); vy0 = rvg.randint(18, 66); ln = rvg.randint(28, 92)
        pts = [(vx + math.sin(j * 0.42 + k) * 2.4, vy0 + j) for j in range(0, ln, 4)]
        mid.line(pts, FO["LEAF1"], 1)
        for j, (px_, py_) in enumerate(pts):
            if j % 2 == 0 and py_ < 240:
                sgn = -1 if j % 4 == 0 else 1
                mid.px(px_ + sgn * 2, py_ + 1, FO["LEAF2"]); mid.px(px_ + sgn * 3, py_ + 2, FO["LEAF3"])
        ex, ey = pts[-1]
        if k % 3 == 0:
            mid.px(ex, ey + 1, FO["GLOW2"]); mid.px(ex, ey + 2, FO["GLOW0"])
        else:
            mid.px(ex, ey + 1, FO["LEAF3"])

    # glowing mushrooms along the forest floor
    def mushroom(x, base, h, cw, cap=FO["GLOW1"], cap2=FO["GLOW2"], cap3=FO["GLOW3"], stem=FO["BARK4"]):
        mid.rect((x - 2, base - h, x + 2, base), stem)
        mid.line([(x - 3, base - h), (x - 3, base)], FO["BARK5"], 1)
        mid.line([(x + 3, base - h), (x + 3, base)], FO["BARK2"], 1)
        mid.poly([(x - 5, base - h + 4), (x + 5, base - h + 4), (x + 2, base - h + 8), (x - 2, base - h + 8)], FO["GLOW0"])
        mid.ellipse((x - cw, base - h - cw * 0.6, x + cw, base - h + 2), cap)
        mid.ellipse((x - cw * 0.86, base - h - cw * 0.62, x + cw * 0.42, base - h - cw * 0.04), cap2)
        mid.ellipse((x - cw * 0.6, base - h - cw * 0.56, x - cw * 0.02, base - h - cw * 0.2), cap3)
        for (ox, oy, r) in ((-cw * 0.5, -cw * 0.1, 1.6), (cw * 0.3, -cw * 0.02, 1.3), (cw * 0.66, cw * 0.16, 1.0)):
            mid.ellipse((x + ox - r, base - h + oy - r, x + ox + r, base - h + oy + r), cap3)
        mid.line([(x - cw + 2, base - h + 2), (x + cw - 2, base - h + 2)], FO["GLOW3"], 1)
        mid.line([(x - cw + 5, base - h + 3), (x + cw - 5, base - h + 3)], FO["GLOW1"], 1)
        glow(mid, x, base - h - 3, cw * 2.2, cap, 0.34, 4, seed=int(x + 7))

    mushroom(108, 250, 34, 19)
    mushroom(126, 252, 16, 9, cap=FO["GLOW0"], cap2=FO["GLOW1"], cap3=FO["GLOW2"])
    mushroom(228, 252, 22, 12)
    mushroom(240, 254, 12, 7, cap=FO["GLOW0"], cap2=FO["GLOW1"], cap3=FO["GLOW2"])
    mushroom(362, 246, 38, 21)
    mushroom(384, 252, 15, 8, cap=FO["GLOW0"], cap2=FO["GLOW1"], cap3=FO["GLOW2"])
    mushroom(454, 252, 18, 10)

    # mid floor foliage / ferns / roots
    for k, (fx, fh, sg) in enumerate(((64, 26, 1), (180, 30, -1), (262, 24, 1), (330, 28, -1), (410, 24, 1), (20, 22, 1))):
        fern(mid, fx, 252, fh, FO["LEAF1"], hi=FO["LEAF2"], sgn=sg, seed=k + 3)
        fern(mid, fx + 6, 254, fh * 0.7, FO["MOSS1"], hi=FO["LEAF1"], sgn=-sg, seed=k + 13)
    # fallen mossy log
    mid.poly([(196, 250), (200, 238), (232, 234), (238, 244), (236, 252)], FO["BARK1"])
    mid.line([(200, 238), (232, 234)], FO["BARK3"], 2)
    mid.ellipse((228, 234, 240, 250), FO["BARK0"]); mid.ellipse((231, 238, 237, 246), FO["BARK2"])
    mid.ellipse((206, 234, 222, 240), FO["MOSS1"]); mid.line([(208, 234), (220, 234)], FO["MOSS2"], 1)
    for (sx, sy, r) in ((158, 246, 7), (336, 250, 8), (446, 246, 6), (88, 252, 6)):
        mid.ellipse((sx - r, sy - r * 0.7, sx + r, sy + 2), FO["BARK0"])
        mid.arc((sx - r, sy - r * 0.7, sx + r, sy + 2), 190, 320, FO["BARK2"], 1)
    fog(mid, 222, 258, FO["WATER1"], 72, 0.28, seed=11)
    fog(mid, 232, 252, FO["GLOW1"], 46, 0.16, seed=12)

    # ------------------------------------------------------------------ NEAR
    near = Canvas(W, H)
    ys_n = periodic_ridge(random.Random(99), 48, 259, 8, harmonics=((1, 0.5), (2, 0.3), (3, 0.15), (5, 0.08)))
    draw_ridge(near, ys_n, FO["NIGHT0"], rim=FO["LEAF0"], rim2=FO["LEAF1"])
    for dx in (-W, 0, W):
        fern(near, 6, 272, 120, FO["NIGHT0"], hi=FO["LEAF0"], sgn=1, seed=5, dx=dx)
        fern(near, 30, 274, 74, FO["NIGHT0"], hi=FO["LEAF0"], sgn=1, seed=6, dx=dx, fronds=4)
        fern(near, 472, 272, 98, FO["NIGHT0"], hi=FO["LEAF0"], sgn=-1, seed=8, dx=dx)
        fern(near, 252, 276, 44, FO["NIGHT0"], hi=FO["LEAF0"], sgn=-1, seed=11, dx=dx, fronds=4)
    # big root arcs crossing the floor
    near.poly([(118, 270), (124, 252), (148, 244), (176, 248), (190, 270)], FO["NIGHT0"])
    near.line([(124, 252), (148, 244), (176, 248)], FO["LEAF0"], 1)
    near.line([(140, 248), (160, 247)], FO["LEAF1"], 1)
    near.poly([(330, 270), (338, 256), (360, 252), (380, 258), (386, 270)], FO["NIGHT0"])
    near.line([(338, 256), (360, 252), (380, 258)], FO["LEAF0"], 1)
    rn = random.Random(101)
    for k in range(80):
        gx = rn.randint(0, W - 1)
        gy = int(ridge_y(ys_n, gx)) + rn.randint(0, 6)
        hh = rn.randint(3, 8)
        near.line([(gx, gy), (gx + rn.randint(-2, 2), gy - hh)], FO["NIGHT0"], 1)
        near.px(gx + rn.randint(-2, 2), gy - hh, FO["LEAF0"] if k % 3 == 0 else FO["NIGHT1"])
    # foreground fireflies & spores
    for k, (fx, fy, rr, warm) in enumerate(((44, 224, 9, 0), (86, 202, 7, 0), (132, 232, 6, 1), (198, 196, 8, 0), (224, 222, 6, 1),
                                            (276, 210, 7, 0), (318, 236, 9, 0), (352, 198, 6, 1), (402, 226, 8, 0), (444, 206, 7, 0),
                                            (468, 238, 6, 1), (16, 188, 6, 0))):
        col = FO["GLOW2"] if not warm else FO["SPORE2"]
        hi = FO["GLOW3"] if not warm else FO["SPORE3"]
        wisp(near, fx, fy, col, hi, r=rr, seed=k + 5, strength=0.55)
    fog(near, 240, 268, FO["WATER1"], 56, 0.22, seed=13)
    return [sky, far, mid, near]
