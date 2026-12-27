"""Background builders D: Fractured Realm, Last Hour."""
from __future__ import annotations

import math
import random

from .pixelkit import Canvas, glow, star4, with_alpha
from .palettes import FRACTURED as FX, LASTHOUR as LH
from .bg_common import (W, H, band_grad, blend_px, fog, tint_poly, add_stars, periodic_ridge, ridge_y,
                        draw_ridge, cloud, dead_tree, pine, foliage, tower, arch_frame, gear_shape,
                        bubble, crystal, wisp, fern)


def _wrap(fn):
    for dx in (-W, 0, W):
        fn(dx)


def _shard(c: Canvas, cx: float, cy: float, w: float, h: float, ang: float, col, hi=None, lo=None,
           edge=None, cut=(0, 0, 0, 0)) -> None:
    """Faceted glass shard: irregular elongated diamond rotated by ang."""
    ca, sa = math.cos(ang), math.sin(ang)

    def T(px, py):
        return (cx + px * ca - py * sa, cy + px * sa + py * ca)

    pts = [T(0, -h * 0.5), T(w * 0.34, -h * 0.12), T(w * 0.5, h * 0.16), T(w * 0.16, h * 0.5), T(-w * 0.3, h * 0.3), T(-w * 0.44, -h * 0.08), T(-w * 0.22, -h * 0.32)]
    c.poly(pts, col)
    if hi is not None:
        c.line([T(0, -h * 0.5), T(w * 0.34, -h * 0.12), T(w * 0.5, h * 0.16)], hi, 1)
        c.poly([T(0, -h * 0.44), T(w * 0.24, -h * 0.1), T(-w * 0.06, h * 0.12), T(-w * 0.2, -h * 0.14)], hi)
    if lo is not None:
        c.line([T(w * 0.5, h * 0.16), T(w * 0.16, h * 0.5)], lo, 2)
        c.line([T(w * 0.16, h * 0.5), T(-w * 0.3, h * 0.3)], lo, 1)
    if edge is not None:
        c.line([T(-w * 0.44, -h * 0.08), T(w * 0.5, h * 0.16)], edge, 1)
        c.px(*T(0.02 * w, -h * 0.2), edge)


def _floating_isle(c: Canvas, x: float, top: float, w: float, h: float, top_col, side_col, lo_col, hi=None, dx: float = 0, seed: int = 1, grass=None) -> None:
    rng = random.Random(seed)
    cx = x + dx
    x0, x1 = cx - w / 2, cx + w / 2
    # top slab
    c.poly([(x0, top + 5), (x0 + w * 0.08, top), (x1 - w * 0.1, top), (x1, top + 4), (x1 - w * 0.06, top + 10), (x0 + w * 0.05, top + 10)], top_col)
    # underside stalactite mass
    pts = [(x0 + w * 0.04, top + 9), (x0 + w * 0.2, top + 9 + h * 0.3), (x0 + w * 0.34, top + 10 + h * 0.18),
           (x0 + w * 0.46, top + 10 + h * 0.62), (x0 + w * 0.56, top + 10 + h * 0.3), (x0 + w * 0.66, top + 10 + h * 0.9),
           (x0 + w * 0.74, top + 10 + h * 0.42), (x0 + w * 0.86, top + 10 + h * 0.5), (x1 - w * 0.04, top + 9)]
    c.poly(pts, side_col)
    # left lit facet / right dark facet
    c.poly([(x0 + w * 0.04, top + 9), (x0 + w * 0.2, top + 9 + h * 0.3), (x0 + w * 0.34, top + 10 + h * 0.18), (x0 + w * 0.46, top + 10 + h * 0.62), (x0 + w * 0.42, top + 9)], lo_col)
    c.line([(x0 + w * 0.46, top + 10 + h * 0.62), (x0 + w * 0.56, top + 10 + h * 0.3), (x0 + w * 0.66, top + 10 + h * 0.9)], lo_col, 1)
    c.line([(x0 + w * 0.56, top + 10 + h * 0.3), (x0 + w * 0.66, top + 10 + h * 0.22)], lo_col, 1)
    if hi is not None:
        c.line([(x0 + w * 0.08, top), (x1 - w * 0.1, top)], hi, 1)
        c.line([(x0, top + 5), (x0 + w * 0.08, top)], hi, 1)
        for k in range(int(w // 9)):
            qx = x0 + w * (0.1 + 0.8 * rng.random()); qy = top + 9 + h * (0.1 + 0.5 * rng.random())
            c.px(qx, qy, hi)
    if grass is not None:
        for k in range(int(w // 5)):
            gx = x0 + w * (0.06 + 0.88 * rng.random())
            c.px(gx, top - 1, grass); c.px(gx + 1, top - 2, grass)
            c.px(gx - 1, top - 1, top_col)


# ===========================================================================
# 5. FRACTURED REALM — floating shards of a broke-timed reality
# ===========================================================================
def bg_fractured():
    # ------------------------------------------------------------------ SKY
    sky = band_grad([(0.0, FX["VOID0"]), (0.2, FX["VOID1"]), (0.42, FX["VOID2"]), (0.62, FX["VOID3"]),
                     (0.8, FX["VOID2"]), (1.0, FX["VOID1"])], sharp=1.2)
    add_stars(sky, 23, 300, 230, FX["VOID3"], FX["SILVER"], FX["WHITE"], big=6, opaque=True)
    # nebula rifts using dithered tint polys
    tint_poly(sky, [(60, 24), (150, 18), (250, 98), (210, 128), (110, 76)], FX["MAGENTA1"], 70, density=0.22, seed=1)
    tint_poly(sky, [(80, 30), (130, 26), (200, 90), (180, 104)], FX["MAGENTA2"], 90, density=0.20, seed=2)
    tint_poly(sky, [(260, 120), (340, 60), (450, 40), (470, 76), (360, 110), (290, 146)], FX["CYAN1"], 66, density=0.22, seed=3)
    tint_poly(sky, [(300, 110), (370, 72), (430, 60), (420, 80), (350, 100)], FX["CYAN2"], 84, density=0.2, seed=4)
    tint_poly(sky, [(180, 150), (260, 120), (330, 170), (250, 196)], FX["VOID3"], 90, density=0.3, seed=5)
    # giant broken ring / halo tilted across the sky
    rcx, rcy, rr = 244, 118, 86
    for deg in range(0, 360):
        if 18 <= deg <= 70 or 196 <= deg <= 236:
            continue  # breaks in the ring
        a = math.radians(deg)
        x = rcx + math.cos(a) * rr
        y = rcy + math.sin(a) * rr * 0.42
        col = FX["GLASS2"] if deg % 40 < 22 else FX["GLASS1"]
        blend_px(sky, x, y, col, 200)
        blend_px(sky, x + math.cos(a) * 3, y + math.sin(a) * 1.4, FX["GLASS0"], 150)
        if deg % 9 == 0:
            blend_px(sky, x, y - 2, FX["CYAN2"], 180)
            blend_px(sky, x, y - 3, FX["CYAN1"], 130)
    for (a_deg, ln, col) in ((112, 18, FX["GLASS2"]), (155, 12, FX["GLASS1"]), (281, 16, FX["GLASS2"]), (338, 20, FX["GLASS1"])):
        a = math.radians(a_deg)
        x, y = rcx + math.cos(a) * rr, rcy + math.sin(a) * rr * 0.42
        sky.line([(x, y), (x + math.cos(a) * ln, y + math.sin(a) * ln * 0.7)], col, 2)
    glow(sky, rcx, rcy, 64, FX["MAGENTA1"], 0.16, 5, seed=6)
    glow(sky, rcx, rcy, 26, FX["CYAN1"], 0.22, 4, seed=7)
    # shattered moon: a broken sphere with drifting wedges
    mx, my, mr = 104, 74, 27
    glow(sky, mx, my, 82, FX["CYAN1"], 0.14, 5, seed=8)
    for ox, oy, r in ((0, 0, mr), (-30, 12, 11), (26, 22, 7), (-16, -30, 6)):
        cx_, cy_ = mx + ox, my + oy
        for yy in range(int(cy_ - r), int(cy_ + r) + 1):
            for xx in range(int(cx_ - r), int(cx_ + r) + 1):
                dx_, dy_ = xx - cx_, yy - cy_
                if dx_ * dx_ + dy_ * dy_ > r * r:
                    continue
                # crack seam gap through the main moon
                if ox == 0 and abs(dx_ * 0.8 - dy_ * 0.55 - 3) < 2.2 and dy_ > -12:
                    continue
                light = (-dx_ - dy_) / (r * 1.4)
                if light > 0.45 and ox == 0:
                    col = FX["WHITE"]
                elif light > 0.05 and ox == 0:
                    col = FX["GLASS4"]
                elif ox == 0:
                    col = FX["GLASS2"]
                else:
                    col = FX["GLASS3"] if light > 0.1 else FX["GLASS1"]
                sky.px(xx, yy, col)
    for (ox, oy) in ((-8, -6), (-12, 4), (6, -12), (12, 2)):
        sky.ellipse((mx + ox - 3, my + oy - 2, mx + ox + 3, my + oy + 2), FX["GLASS2"])
    for k in range(18):
        sx = (mx - 10 + k * 3) % W
        sky.px(sx, my + 34 + (k % 5) * 2, FX["GLASS1"]); sky.px(sx + 1, my + 36 + (k % 3) * 3, FX["GLASS0"])
    fog(sky, 170, 236, FX["VOID3"], 60, 0.2, seed=9)

    # ------------------------------------------------------------------ FAR
    far = Canvas(W, H)
    rng = random.Random(31)
    # distant floating islands
    far_isl = ((36, 128, 86, 46, 3), (146, 98, 60, 36, 5), (232, 148, 110, 56, 8), (352, 108, 74, 42, 11), (444, 140, 68, 40, 14))
    for (ix, iy, iw, ih, sd) in far_isl:
        _wrap(lambda dx, ix=ix, iy=iy, iw=iw, ih=ih, sd=sd: _floating_isle(far, ix, iy, iw, ih, FX["VOID3"], FX["VOID2"], FX["VOID1"], hi=FX["GLASS2"], dx=dx, seed=sd))
    # broken tower + arch on the biggest island
    def far_ruins(dx):
        bx = 232 + dx
        tower(far, 232, 152, 16, 54, FX["VOID3"], hi=FX["GLASS1"], lo=FX["VOID1"], roof=FX["VOID3"], roof_h=0, crenels=0, wins=[], dx=dx)
        far.poly([(bx - 8, 98), (bx - 4, 108), (bx + 1, 100), (bx + 5, 112), (bx + 8, 104), (bx + 8, 96)], FX["VOID2"])
        far.line([(bx - 8, 98), (bx - 4, 108), (bx + 1, 100)], FX["GLASS2"], 1)
        far.rect((bx - 3, 112, bx - 1, 122), FX["CYAN2"]); far.rect((bx + 2, 124, bx + 4, 132), FX["MAGENTA2"])
        glow(far, bx, 118, 16, FX["CYAN1"], 0.34, 3, seed=3)
        arch_frame(far, 262, 152, 22, 36, FX["VOID3"], hi=FX["GLASS1"], lo=FX["VOID1"], thickness=3, jag=4, seed=4, dx=dx)
        arch_frame(far, 40, 132, 26, 44, FX["VOID3"], hi=FX["GLASS1"], lo=FX["VOID1"], thickness=3, jag=5, seed=6, dx=dx)
        tower(far, 350, 112, 12, 40, FX["VOID3"], hi=FX["GLASS1"], lo=FX["VOID1"], roof=FX["VOID3"], roof_h=20, spire=True, wins=[(0, 10, 2, 6, 2)], win_col=FX["MAGENTA1"], win_col2=FX["MAGENTA3"], dx=dx)
        tower(far, 444, 144, 14, 30, FX["VOID3"], hi=FX["GLASS1"], lo=FX["VOID1"], roof=FX["VOID3"], roof_h=14, spire=True, wins=[(0, 8, 2, 5, 2)], win_col=FX["CYAN1"], win_col2=FX["CYAN3"], dx=dx)
    _wrap(far_ruins)
    # light trickles falling from the islands
    rf = random.Random(37)
    for (fx, fy, fl) in ((36, 174, 34), (232, 204, 44), (352, 150, 30), (444, 180, 36)):
        _wrap(lambda dx, fx=fx, fy=fy, fl=fl: far.line([(fx + dx, fy), (fx + dx + 2, fy + fl)], with_alpha(FX["CYAN1"], 150), 1))
        _wrap(lambda dx, fx=fx, fy=fy, fl=fl: far.px(fx + dx + 2, fy + fl, FX["CYAN3"]))
    # drifting small shards
    for k in range(20):
        sx = rf.randint(0, W - 1); sy = rf.randint(40, 200); sz = rf.choice((5, 7, 9, 12))
        _wrap(lambda dx, sx=sx, sy=sy, sz=sz, k=k: _shard(far, sx, sy, sz, sz * 2.0, (k % 7) * 0.4, FX["VOID3"], hi=FX["GLASS2"] if k % 3 == 0 else FX["VOID2"], lo=FX["VOID1"]))
    fog(far, 150, 210, FX["VOID3"], 62, 0.24, seed=11)
    fog(far, 168, 200, FX["MAGENTA1"], 44, 0.14, seed=12)

    # ------------------------------------------------------------------ MID
    mid = Canvas(W, H)
    rm = random.Random(47)
    # drifting islands closer
    mid_isl = ((84, 198, 104, 44, 21), (300, 212, 128, 52, 23), (432, 190, 82, 36, 25))
    for (ix, iy, iw, ih, sd) in mid_isl:
        _wrap(lambda dx, ix=ix, iy=iy, iw=iw, ih=ih, sd=sd: _floating_isle(mid, ix, iy, iw, ih, FX["GLASS1"], FX["VOID2"], FX["VOID1"], hi=FX["GLASS3"], dx=dx, seed=sd, grass=FX["CYAN2"]))
    # glass spires and arches standing on the islands
    def spire(x, base, w, h, dx, seed=1, gl=FX["CYAN2"], gl2=FX["CYAN3"]):
        cx = x + dx
        top = base - h
        pts = [(cx - w * 0.5, base), (cx - w * 0.36, base - h * 0.5), (cx - w * 0.1, base - h * 0.84), (cx + w * 0.04, top),
               (cx + w * 0.24, base - h * 0.68), (cx + w * 0.5, base - h * 0.3), (cx + w * 0.6, base)]
        mid.poly(pts, FX["GLASS0"])
        # left lit facet
        mid.poly([(cx - w * 0.5, base), (cx - w * 0.36, base - h * 0.5), (cx - w * 0.1, base - h * 0.84), (cx + w * 0.04, top), (cx - w * 0.04, base - h * 0.36), (cx - w * 0.1, base)], FX["GLASS2"])
        mid.poly([(cx - w * 0.04, top), (cx + w * 0.24, base - h * 0.68), (cx + w * 0.5, base - h * 0.3), (cx + w * 0.6, base), (cx + w * 0.16, base - h * 0.2), (cx + w * 0.04, base - h * 0.5)], FX["VOID2"])
        mid.line([(cx - w * 0.5, base), (cx - w * 0.36, base - h * 0.5), (cx - w * 0.1, base - h * 0.84), (cx + w * 0.04, top)], FX["GLASS3"], 1)
        mid.line([(cx + w * 0.04, top), (cx + w * 0.24, base - h * 0.68), (cx + w * 0.5, base - h * 0.3), (cx + w * 0.6, base)], FX["VOID1"], 2)
        mid.line([(cx - w * 0.04, base - h * 0.36), (cx - w * 0.12, base - h * 0.62)], FX["GLASS4"], 1)
        mid.line([(cx + w * 0.04, base - h * 0.5), (cx + w * 0.12, base - h * 0.22)], gl, 1)
        rngs = random.Random(seed + 7)
        for k in range(int(w * 0.6)):
            yy = base - h * rngs.uniform(0.12, 0.8)
            qx = cx + rngs.uniform(-w * 0.3, w * 0.3)
            mid.px(qx, yy, gl if k % 2 else FX["GLASS4"])
        glow(mid, cx, top + 4, w * 1.4, gl, 0.30, 4, seed=seed)
        mid.poly([(cx + w * 0.04, top - 8), (cx + w * 0.04 + w * 0.2, top + 2), (cx + w * 0.04, top + 8), (cx + w * 0.04 - w * 0.16, top + 2)], gl)
        mid.px(cx + w * 0.04, top - 3, gl2); mid.px(cx + w * 0.04 - 2, top + 2, gl2)
        star4(mid, cx + w * 0.04, top + 1, 6, gl2, gl)

    _wrap(lambda dx: spire(64, 200, 26, 118, dx, 3, FX["CYAN2"], FX["CYAN3"]))
    _wrap(lambda dx: spire(98, 202, 16, 74, dx, 4, FX["MAGENTA2"], FX["MAGENTA3"]))
    _wrap(lambda dx: spire(286, 214, 34, 146, dx, 5, FX["MAGENTA2"], FX["MAGENTA3"]))
    _wrap(lambda dx: spire(324, 214, 18, 86, dx, 6, FX["CYAN2"], FX["CYAN3"]))
    _wrap(lambda dx: spire(438, 192, 20, 96, dx, 7, FX["CYAN2"], FX["CYAN3"]))
    # broken gothic arch on mid island with hanging chains
    _wrap(lambda dx: arch_frame(mid, 186, 244, 58, 104, FX["GLASS0"], hi=FX["GLASS3"], lo=FX["VOID1"], thickness=7, jag=9, seed=13, dx=dx))
    _wrap(lambda dx: mid.poly([(186 + dx - 25, 128), (186 + dx - 14, 150), (186 + dx - 6, 140), (186 + dx + 2, 160), (186 + dx + 8, 144), (186 + dx + 20, 150), (186 + dx + 20, 124)], (0, 0, 0, 0)))
    _wrap(lambda dx: (mid.line([(186 + dx - 29, 246), (186 + dx - 29, 142)], FX["GLASS3"], 1),
                      mid.line([(186 + dx - 29, 142), (186 + dx - 16, 132), (186 + dx, 126)], FX["GLASS2"], 2),
                      mid.px(186 + dx, 126, FX["WHITE"]),
                      glow(mid, 186 + dx, 184, 44, FX["CYAN1"], 0.16, 4, seed=14)))
    # floating stepped platforms drifting between islands
    def platform(x, y, w, dx, th=7):
        cx = x + dx
        mid.rect((cx - w / 2, y, cx + w / 2, y + th), FX["GLASS0"])
        mid.line([(cx - w / 2, y), (cx + w / 2, y)], FX["GLASS3"], 1)
        mid.line([(cx - w / 2, y + th), (cx + w / 2, y + th)], FX["VOID1"], 2)
        mid.poly([(cx - w / 2 + 4, y + th), (cx - w * 0.16, y + th + 16), (cx + w * 0.02, y + th), ], FX["VOID2"])
        mid.poly([(cx + w * 0.1, y + th), (cx + w * 0.26, y + th + 10), (cx + w * 0.4, y + th)], FX["VOID2"])
        for k in range(int(w // 12)):
            qx = cx - w / 2 + 5 + k * 12
            mid.px(qx, y + 2, FX["GLASS2"]); mid.px(qx + 3, y + 4, FX["CYAN2"] if k % 3 == 0 else FX["GLASS1"])
        glow(mid, cx, y + 2, w * 0.5, FX["CYAN1"], 0.16, 3, seed=int(x))
    _wrap(lambda dx: platform(28, 108, 52, dx))
    _wrap(lambda dx: platform(138, 84, 40, dx))
    _wrap(lambda dx: platform(392, 148, 48, dx))
    _wrap(lambda dx: platform(250, 164, 34, dx))
    # floating crystal clusters & big glass shards
    shard_specs = ((14, 160, 18, 46, 0.3, 1), (150, 186, 20, 54, -0.2, 2), (216, 92, 16, 40, 0.5, 3), (366, 172, 24, 62, 0.16, 4),
                   (410, 78, 14, 34, -0.36, 5), (468, 118, 18, 44, 0.24, 6), (118, 138, 12, 30, -0.5, 7), (330, 110, 16, 38, 0.34, 8))
    for (sx, sy, sw, sh, sa, sd) in shard_specs:
        _wrap(lambda dx, sx=sx, sy=sy, sw=sw, sh=sh, sa=sa, sd=sd: (
            _shard(mid, sx + dx, sy, sw, sh, sa, FX["GLASS1"], hi=FX["GLASS3"], lo=FX["VOID1"], edge=FX["GLASS4"]),
            glow(mid, sx + dx, sy, sw * 1.8, FX["CYAN1"] if sd % 2 else FX["MAGENTA1"], 0.26, 3, seed=sd),
            star4(mid, sx + dx, sy - 2, 5, FX["WHITE"], FX["CYAN2"] if sd % 2 else FX["MAGENTA3"])))
    # ground ridge of broken glass
    ys_g = periodic_ridge(rm, W, 250, 14, harmonics=((2, 0.3), (4, 0.24), (7, 0.2), (11, 0.14), (17, 0.09)))
    draw_ridge(mid, ys_g, FX["VOID2"], rim=FX["GLASS2"], rim2=FX["GLASS1"], shade=FX["VOID1"], shade_depth=7)
    for x in range(0, W, 3):
        yy = int(round(ys_g[x % W]))
        if (x * 7) % 11 < 4:
            mid.px(x, yy + 4, FX["CYAN1"] if x % 2 else FX["MAGENTA1"])
        if (x * 5) % 13 == 0:
            mid.px(x, yy + 9, FX["GLASS1"])
    # gravity-defying motes & crackling lightning between shards
    for k in range(26):
        mx_ = rm.randint(0, W - 1); my_ = rm.randint(60, 240)
        wisp(mid, mx_, my_, FX["CYAN1"] if k % 2 else FX["MAGENTA1"], FX["WHITE"], r=6, seed=k + 3, strength=0.46)
    for (ax, ay, bx, by) in ((118, 96, 146, 88), (360, 176, 392, 150), (206, 96, 220, 110)):
        rl = random.Random(ax)
        pts = [(ax, ay)]
        segs = 5
        for j in range(1, segs):
            t = j / segs
            pts.append((ax + (bx - ax) * t + rl.uniform(-5, 5), ay + (by - ay) * t + rl.uniform(-5, 5)))
        pts.append((bx, by))
        mid.line(pts, with_alpha(FX["CYAN3"], 170), 1)
        mid.px(ax, ay, FX["WHITE"]); mid.px(bx, by, FX["WHITE"])
    fog(mid, 214, 256, FX["VOID3"], 72, 0.28, seed=15)
    fog(mid, 226, 250, FX["MAGENTA1"], 46, 0.15, seed=16)

    # ------------------------------------------------------------------ NEAR
    near = Canvas(W, H)
    ys_n = periodic_ridge(random.Random(61), W, 264, 7, harmonics=((3, 0.3), (5, 0.26), (8, 0.2), (13, 0.12)))
    draw_ridge(near, ys_n, FX["VOID0"], rim=FX["VOID3"], rim2=FX["GLASS1"], shade=FX["VOID1"] if False else None, shade_depth=0)
    for x in range(0, W, 4):
        yy = int(round(ys_n[x % W]))
        if (x // 4) % 5 == 0:
            near.px(x, yy, FX["CYAN2"]); near.px(x + 1, yy + 1, FX["CYAN1"]); near.px(x + 2, yy + 2, FX["GLASS1"])
        elif (x // 4) % 7 == 0:
            near.px(x, yy, FX["MAGENTA2"]); near.px(x + 1, yy + 1, FX["MAGENTA1"])
    # foreground giant glass shards rising from the floor
    for dx in (-W, 0, W):
        _shard(near, 26 + dx, 214, 46, 150, 0.12, FX["VOID0"], hi=FX["VOID3"], lo=FX["VOID0"], edge=FX["CYAN1"])
        _shard(near, 58 + dx, 238, 28, 88, -0.2, FX["VOID0"], hi=FX["VOID3"], lo=FX["VOID0"], edge=FX["MAGENTA1"])
        _shard(near, 452 + dx, 222, 42, 132, -0.1, FX["VOID0"], hi=FX["VOID3"], lo=FX["VOID0"], edge=FX["MAGENTA1"])
        _shard(near, 420 + dx, 244, 24, 72, 0.26, FX["VOID0"], hi=FX["VOID3"], lo=FX["VOID0"], edge=FX["CYAN1"])
        _shard(near, 238 + dx, 250, 26, 46, 0.3, FX["VOID0"], hi=FX["VOID3"], lo=FX["VOID0"], edge=FX["CYAN1"])
    # glowing inner fracture lines on the giant shards
    for (lx, ly, lx2, ly2, col) in ((22, 150, 32, 190, FX["CYAN2"]), (26, 196, 20, 232, FX["CYAN1"]), (52, 210, 60, 240, FX["MAGENTA2"]),
                                     (448, 160, 454, 204, FX["MAGENTA2"]), (456, 208, 446, 248, FX["MAGENTA1"]), (424, 218, 420, 246, FX["CYAN2"])):
        _wrap(lambda dx, lx=lx, ly=ly, lx2=lx2, ly2=ly2, col=col: near.line([(lx + dx, ly), ((lx + lx2) / 2 + 4 + dx, (ly + ly2) / 2), (lx2 + dx, ly2)], col, 1))
    # floating foreground fragments
    for (fx, fy, fw, fh, fa, sd) in ((120, 150, 22, 50, 0.3, 11), (186, 122, 16, 40, -0.16, 12), (320, 138, 26, 58, 0.2, 13), (382, 108, 14, 34, -0.3, 14)):
        _wrap(lambda dx, fx=fx, fy=fy, fw=fw, fh=fh, fa=fa, sd=sd: _shard(near, fx + dx, fy, fw, fh, fa, FX["VOID0"], hi=FX["VOID3"], lo=FX["VOID0"], edge=FX["CYAN1"] if sd % 2 else FX["MAGENTA1"]))
    for k, (gx, gy, rr, cy) in enumerate(((84, 196, 8, 1), (150, 168, 6, 0), (204, 210, 7, 1), (280, 178, 8, 0), (344, 200, 6, 1), (398, 164, 8, 0),
                                          (100, 152, 6, 0), (474, 188, 7, 1))):
        col = FX["CYAN2"] if cy else FX["MAGENTA2"]
        hi = FX["CYAN3"] if cy else FX["MAGENTA3"]
        wisp(near, gx, gy, col, hi, r=rr, seed=k + 5, strength=0.55)
    fog(near, 248, 268, FX["VOID2"], 58, 0.24, seed=19)
    return [sky, far, mid, near]


# ===========================================================================
# 6. THE LAST HOUR — cosmic throne at the end of time
# ===========================================================================
def bg_lasthour():
    # ------------------------------------------------------------------ SKY
    sky = band_grad([(0.0, LH["VOID0"]), (0.18, LH["VOID1"]), (0.4, LH["VOID2"]), (0.56, LH["VOID3"]),
                     (0.68, LH["COSMIC0"]), (0.78, LH["COSMIC1"]), (0.88, LH["CRIMSON0"]), (1.0, LH["CRIMSON1"])], sharp=1.2)
    add_stars(sky, 41, 340, 220, LH["VOID3"], LH["STAR1"], LH["STAR2"], big=7, opaque=True)
    # cosmic nebula swirl
    tint_poly(sky, [(20, 90), (140, 60), (260, 128), (200, 190), (60, 176)], LH["COSMIC1"], 74, density=0.22, seed=1)
    tint_poly(sky, [(60, 110), (150, 88), (220, 136), (170, 172), (90, 160)], LH["COSMIC2"], 86, density=0.2, seed=2)
    tint_poly(sky, [(280, 50), (420, 70), (470, 150), (360, 140)], LH["CRIMSON1"], 64, density=0.2, seed=3)
    tint_poly(sky, [(330, 84), (430, 100), (450, 140), (370, 124)], LH["CRIMSON2"], 74, density=0.18, seed=4)
    tint_poly(sky, [(180, 180), (330, 168), (300, 244), (140, 250)], LH["COSMIC0"], 80, density=0.24, seed=5)
    # cosmic spiral arms
    for arm in range(3):
        pts = []
        for j in range(70):
            t = j / 69.0
            ang = t * 4.4 + arm * math.tau / 3 + 0.4
            r = 16 + t * 106
            pts.append((222 + math.cos(ang) * r * 1.18, 118 + math.sin(ang) * r * 0.42))
        for j, (px_, py_) in enumerate(pts):
            if j % 2 == 0:
                blend_px(sky, px_, py_, LH["COSMIC2"] if j > 30 else LH["COSMIC3"], 150 - j)
            if j % 5 == 0:
                blend_px(sky, px_, py_ - 1, LH["STAR1"], 170)
    # THE GREAT CLOCK — huge translucent dial centred high in the sky
    ccx, ccy, cr = 240, 104, 86

    def dial(c: Canvas, cx, cy, r, alpha, col, col_hi, hand_col, hand_hi, progress=0.0):
        # translucent disc & rings
        yy, xx = int(cy - r * 1.5), int(cy + r * 1.5)
        for y in range(0, H):
            for x in range(c.w):
                d = math.hypot(x - cx, y - cy)
                if d > r * 1.0 or d < r * 0.86:
                    continue
                # ring band with roman-numeral tick marks
                ang = math.atan2(y - cy, x - cx)
                tick = (ang / math.tau * 48) % 1.0
                if tick < 0.26 and d > r * 0.87 and d < r * 0.955:
                    blend_px(c, x, y, col_hi, alpha + 40)
                elif tick > 0.5 and tick < 0.56 and d > r * 0.9:
                    blend_px(c, x, y, col_hi, alpha)
                else:
                    blend_px(c, x, y, col, alpha // 2)
        # inner thin ring
        for deg in range(0, 360, 2):
            a = math.radians(deg)
            blend_px(c, cx + math.cos(a) * r * 0.72, cy + math.sin(a) * r * 0.72, col_hi, alpha)
            if deg % 30 == 0:
                blend_px(c, cx + math.cos(a) * r * 0.66, cy + math.sin(a) * r * 0.66, col_hi, alpha + 30)
        # hands: minute near 12, hour near 11:58 (doomsday)
        for (ang_deg, ln, w, hc, hh) in ((-87.0, r * 0.8, 5, hand_col, hand_hi), (-97.0, r * 0.56, 7, hand_col, hand_hi), (152.0, r * 0.84, 2, col, col_hi)):
            a = math.radians(ang_deg)
            ex, ey = cx + math.cos(a) * ln, cy + math.sin(a) * ln
            c2, s2 = math.cos(a), math.sin(a)
            pts = [(cx - s2 * w, cy + c2 * w), (cx - s2 * w * 0.55 + c2 * ln, cy + c2 * w * 0.55 + s2 * ln),
                   (ex + c2 * w * 1.6, ey + s2 * w * 1.6), (cx + s2 * w * 0.55 + c2 * ln, cy + s2 * w * 0.55 + s2 * ln), (cx + s2 * w, cy - c2 * w)]
            c.poly(pts, hc)
            c.line([(cx, cy), (ex, ey)], hh, max(1, w // 2))
        c.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), col_hi)
        c.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), hand_col)
        c.px(cx, cy, hand_hi)

    glow(sky, ccx, ccy, 130, LH["GOLD1"], 0.14, 6, seed=6)
    dial(sky, ccx, ccy, cr, 120, LH["GOLD1"], LH["GOLD2"], LH["CRIMSON2"], LH["CRIMSON3"])
    glow(sky, ccx, ccy, 30, LH["GOLD2"], 0.22, 4, seed=7)
    star4(sky, ccx, ccy, 12, LH["STAR2"], LH["GOLD2"])
    # rays escaping the clock
    for k in range(24):
        a = k / 24 * math.tau + 0.13
        r0, r1 = cr + 6, cr + 14 + (k % 3) * 6
        sky.line([(ccx + math.cos(a) * r0, ccy + math.sin(a) * r0), (ccx + math.cos(a) * r1, ccy + math.sin(a) * r1)], LH["GOLD1"] if k % 2 else LH["GOLD2"], 1)
    # clouds lit by gold & crimson
    cloud(sky, 8, 168, 150, 18, LH["CRIMSON0"], hi=LH["CRIMSON1"], lo=LH["VOID2"], seed=5)
    cloud(sky, 320, 158, 168, 20, LH["CRIMSON0"], hi=LH["GOLD0"], lo=LH["VOID3"], seed=6)
    cloud(sky, 150, 186, 130, 16, LH["COSMIC0"], hi=LH["CRIMSON1"], lo=LH["VOID3"], seed=7)
    fog(sky, 172, 236, LH["CRIMSON0"], 66, 0.24, seed=8)
    fog(sky, 188, 222, LH["GOLD0"], 44, 0.14, seed=9)

    # ------------------------------------------------------------------ FAR
    far = Canvas(W, H)
    rf = random.Random(31)
    # cosmic horizon dome ridge
    ys_h = periodic_ridge(rf, W, 206, 16, harmonics=((1, 0.4), (2, 0.3), (4, 0.18), (7, 0.1)))
    draw_ridge(far, ys_h, LH["VOID2"], rim=LH["CRIMSON1"], rim2=LH["GOLD0"])
    # colossal hourglass silhouette in the far distance
    def hourglass(dx):
        hx, top, bot = 96 + dx, 96, 214
        far.poly([(hx - 30, top), (hx + 30, top), (hx + 26, top + 8), (hx + 7, 132), (hx + 7, 178), (hx + 26, bot - 8), (hx + 30, bot),
                  (hx - 30, bot), (hx - 26, bot - 8), (hx - 7, 178), (hx - 7, 132), (hx - 26, top + 8)], LH["VOID1"])
        # glass panels
        far.poly([(hx - 24, top + 9), (hx - 5, 132), (hx - 5, 178), (hx - 24, bot - 9), (hx - 12, bot - 9), (hx - 1, 178), (hx - 1, 132), (hx - 12, top + 9)], LH["GOLD1"])
        far.poly([(hx + 24, top + 9), (hx + 5, 132), (hx + 5, 178), (hx + 24, bot - 9), (hx + 12, bot - 9), (hx + 1, 178), (hx + 1, 132), (hx + 12, top + 9)], LH["GOLD0"])
        # caps & finials
        far.rect((hx - 34, top - 6, hx + 34, top + 2), LH["VOID1"]); far.line([(hx - 34, top - 6), (hx + 34, top - 6)], LH["GOLD1"], 1)
        far.rect((hx - 34, bot - 2, hx + 34, bot + 6), LH["VOID1"]); far.line([(hx - 34, bot + 6), (hx + 34, bot + 6)], LH["GOLD0"], 1)
        far.poly([(hx - 10, top - 6), (hx - 6, top - 16), (hx, top - 24), (hx + 6, top - 16), (hx + 10, top - 6)], LH["VOID1"]); far.line([(hx - 10, top - 6), (hx - 6, top - 16), (hx, top - 24)], LH["GOLD1"], 1)
        far.ellipse((hx - 4, top - 34, hx + 4, top - 24), LH["GOLD1"]); far.px(hx, top - 32, LH["STAR2"])
        # sand: upper bulb nearly empty, lower pyramid
        far.poly([(hx - 14, 128), (hx + 14, 128), (hx + 2, 140), (hx - 2, 140)], LH["GOLD1"])
        far.line([(hx - 12, 128), (hx + 12, 128)], LH["GOLD3"], 1)
        far.poly([(hx - 17, bot - 9), (hx - 4, 176), (hx + 4, 176), (hx + 17, bot - 9)], LH["GOLD1"])
        far.poly([(hx - 10, bot - 9), (hx, 186), (hx + 8, bot - 9)], LH["GOLD2"])
        far.line([(hx, 140), (hx, 180)], LH["GOLD3"], 1)
        for (sx, sy, c) in ((-14, 124, LH["GOLD2"]), (10, 118, LH["GOLD1"]), (-6, 132, LH["GOLD0"]), (18, bot - 4, LH["GOLD3"])):
            far.px(hx + sx, sy, c)
        glow(far, hx, 160, 46, LH["GOLD1"], 0.24, 4, seed=3)
        # side chain
        for yy in range(top - 20, bot + 10, 8):
            far.line([(hx - 44, yy), (hx - 40, yy + 3)], LH["GOLD0"], 1); far.px(hx - 42, yy + 4, LH["GOLD1"])
    _wrap(hourglass)
    # skyline of the end-of-time cathedral
    def skyline(dx):
        # main cathedral at right
        bx = 360 + dx
        tower(far, bx - 44, 214, 22, 86, LH["VOID1"], hi=LH["VOID2"], lo=LH["VOID0"], roof=LH["VOID1"], roof_h=40, spire=True,
              wins=[(0, 18, 3, 9, 2), (0, 44, 3, 8, 1)], win_col=LH["GOLD0"], win_col2=LH["STAR1"], bands=1, band_col=LH["GOLD0"])
        tower(far, bx + 44, 214, 22, 92, LH["VOID1"], hi=LH["VOID2"], lo=LH["VOID0"], roof=LH["VOID1"], roof_h=44, spire=True,
              wins=[(0, 18, 3, 9, 2), (0, 44, 3, 8, 2)], win_col=LH["GOLD0"], win_col2=LH["STAR1"], bands=1, band_col=LH["GOLD0"])
        tower(far, bx, 214, 50, 112, LH["VOID1"], hi=LH["VOID2"], lo=LH["VOID0"], roof=LH["VOID1"], roof_h=54, spire=True, dx=dx,
              wins=[(-12, 24, 4, 12, 3), (8, 24, 4, 12, 2), (-11, 52, 4, 11, 2), (7, 52, 4, 11, 3), (0, 80, 8, 16, 3)],
              win_col=LH["GOLD0"], win_col2=LH["STAR2"], bands=2, band_col=LH["GOLD0"], skirt=10)
        far.ellipse((bx - 8, 98, bx + 8, 114), LH["VOID0"]); far.ellipse((bx - 6, 100, bx + 6, 112), LH["CRIMSON1"]); far.ellipse((bx - 3, 103, bx + 3, 109), LH["GOLD2"])
        far.line([(bx, 100), (bx, 112)], LH["VOID0"], 1); far.line([(bx - 6, 106), (bx + 6, 106)], LH["VOID0"], 1)
        glow(far, bx, 106, 30, LH["GOLD1"], 0.3, 4, seed=11)
        # flying buttresses & lesser spires to the left
        for (sx, h, w) in ((206, 72, 16), (232, 52, 12), (256, 84, 18), (284, 58, 12), (306, 44, 10)):
            tower(far, sx, 214, w, h, LH["VOID1"], hi=LH["VOID2"], lo=LH["VOID0"], roof=LH["VOID1"], roof_h=h * 0.4, spire=True,
                  wins=[(0, 16, 2, 8, 2)] if h > 50 else [], win_col=LH["GOLD0"], win_col2=LH["STAR1"], dx=dx)
        for (ax, ay, bx_, by_) in ((232, 176, 256, 160), (284, 178, 306, 186), (316, 200, 336, 180)):
            far.line([(ax + dx, ay), ((ax + bx_) / 2 + dx, (ay + by_) / 2 + 6), (bx_ + dx, by_)], LH["VOID1"], 3)
            far.line([(ax + dx, ay - 1), ((ax + bx_) / 2 + dx, (ay + by_) / 2 + 5), (bx_ + dx, by_ - 1)], LH["VOID2"], 1)
        # far stair ribbon climbing to the throne
        for k in range(18):
            sx = 500 + k * 10 + dx; sy = 214 - k * 3
            far.rect((sx, sy, sx + 9, sy + 4), LH["VOID1"]); far.line([(sx, sy), (sx + 9, sy)], LH["GOLD0"], 1)
            if k % 3 == 0:
                far.px(sx + 4, sy - 2, LH["GOLD2"])
        # left towers
        tower(far, 14, 214, 18, 74, LH["VOID1"], hi=LH["VOID2"], lo=LH["VOID0"], roof=LH["VOID1"], roof_h=34, spire=True, wins=[(0, 18, 3, 8, 2)], win_col=LH["GOLD0"], win_col2=LH["STAR1"], dx=dx)
        tower(far, 40, 214, 12, 46, LH["VOID1"], hi=LH["VOID2"], lo=LH["VOID0"], roof=LH["VOID1"], roof_h=22, spire=True, dx=dx)
    _wrap(skyline)
    # nearer mist ridge with tiny golden lights
    ys_b = periodic_ridge(random.Random(33), W, 218, 9, harmonics=((1, 0.45), (2, 0.3), (4, 0.16), (7, 0.1)))
    draw_ridge(far, ys_b, LH["VOID1"], rim=LH["GOLD0"], rim2=LH["CRIMSON1"])
    for k in range(40):
        lx = rf.randint(0, W - 1); ly = int(ridge_y(ys_b, lx)) + rf.randint(3, 12)
        far.px(lx, ly, LH["GOLD1"] if k % 3 else LH["GOLD2"])
    fog(far, 190, 232, LH["CRIMSON0"], 66, 0.26, seed=11)
    fog(far, 200, 224, LH["GOLD0"], 50, 0.14, seed=12)

    # ------------------------------------------------------------------ MID
    mid = Canvas(W, H)
    rm = random.Random(47)
    ys_g = periodic_ridge(rm, W, 246, 9, harmonics=((1, 0.45), (2, 0.3), (3, 0.18), (5, 0.1)))
    draw_ridge(mid, ys_g, LH["VOID1"], rim=LH["MARBLE2"], rim2=LH["GOLD1"], shade=LH["VOID0"], shade_depth=7)
    G = lambda x: ridge_y(ys_g, x) + 6

    def marble_column(dx, x, w, h, broken=0.0, glow_gem=True, wing=False):
        cx = x + dx; base = G(x); top = base - h
        x0, x1 = cx - w / 2, cx + w / 2
        mid.rect((x0, top, x1, base), LH["MARBLE1"])
        # fluting
        n = max(3, int(w // 4))
        for k in range(n):
            fx = x0 + 1 + (w - 2) * k / max(1, n - 1)
            mid.line([(fx, top + 6), (fx, base - 6)], LH["MARBLE0"] if k % 2 else LH["MARBLE2"], 1)
        mid.line([(x0, top), (x0, base)], LH["MARBLE3"], 1)
        mid.rect((x1 - 2, top, x1, base), LH["VOID0"])
        if broken <= 0:
            # capital
            mid.rect((x0 - 4, top - 4, x1 + 4, top + 2), LH["MARBLE2"])
            mid.rect((x0 - 6, top - 8, x1 + 6, top - 4), LH["MARBLE1"])
            mid.line([(x0 - 6, top - 8), (x1 + 6, top - 8)], LH["MARBLE4"], 1)
            mid.line([(x0 - 4, top + 2), (x1 + 4, top + 2)], LH["VOID0"], 1)
            mid.line([(x0 - 4, top - 4), (x1 + 4, top - 4)], LH["GOLD1"], 1)
            if wing:
                mid.poly([(x0 - 6, top - 6), (x0 - 22, top - 16), (x0 - 30, top - 10), (x0 - 14, top - 2)], LH["MARBLE1"])
                mid.line([(x0 - 6, top - 6), (x0 - 22, top - 16), (x0 - 30, top - 10)], LH["MARBLE3"], 1)
                mid.poly([(x1 + 6, top - 6), (x1 + 22, top - 16), (x1 + 30, top - 10), (x1 + 14, top - 2)], LH["MARBLE1"])
                mid.line([(x1 + 6, top - 6), (x1 + 22, top - 16), (x1 + 30, top - 10)], LH["MARBLE0"], 1)
        else:
            b = broken * h
            mid.poly([(x0 - 2, top - 2), (x0 + w * 0.2, top + b * 0.5), (x0 + w * 0.42, top + b * 0.2), (x0 + w * 0.7, top + b * 0.8), (x0 + w * 0.86, top + b * 0.4), (x1 + 2, top + b), (x1 + 2, top - 2)], (0, 0, 0, 0))
            mid.line([(x0 + w * 0.2, top + b * 0.5), (x0 + w * 0.42, top + b * 0.2), (x0 + w * 0.7, top + b * 0.8)], LH["MARBLE3"], 1)
        # base
        mid.rect((x0 - 5, base - 7, x1 + 5, base), LH["MARBLE1"])
        mid.line([(x0 - 5, base - 7), (x1 + 5, base - 7)], LH["MARBLE3"], 1)
        mid.line([(x0 - 5, base - 3), (x1 + 5, base - 3)], LH["GOLD1"], 1)
        mid.line([(x0 - 5, base), (x1 + 5, base)], LH["VOID0"], 1)
        # gold bands
        for yy in (top + 18, base - 18):
            if yy < base - b - 6 if broken > 0 else True:
                mid.line([(x0, yy), (x1, yy)], LH["GOLD1"], 2)
                mid.line([(x0, yy + 2), (x1, yy + 2)], LH["GOLD0"], 1)
        if glow_gem and broken <= 0:
            mid.poly([(cx, top - 16), (cx + 5, top - 9), (cx, top - 2), (cx - 5, top - 9)], LH["CYAN1"])
            mid.poly([(cx, top - 14), (cx + 3, top - 9), (cx, top - 4), (cx - 3, top - 9)], LH["CYAN2"])
            mid.px(cx - 1, top - 10, LH["CYAN3"])
            glow(mid, cx, top - 9, 16, LH["CYAN1"], 0.34, 3, seed=int(x + 3))
        if wing:
            mid.rect((x0 - 4, top + 4, x1 + 4, top + 20), LH["CRIMSON1"])
            mid.poly([(x0 - 4, top + 20), (x1 + 4, top + 20), (x1 + 4, top + 44), (cx, top + 38), (x0 - 4, top + 44)], LH["CRIMSON1"])
            mid.line([(x0 - 4, top + 20), (x1 + 4, top + 20)], LH["GOLD1"], 2)
            mid.line([(x0 - 3, top + 20), (x0 - 3, top + 44)], LH["CRIMSON2"], 1)
            mid.poly([(cx, top + 24), (cx + 5, top + 30), (cx, top + 34), (cx - 5, top + 30)], LH["GOLD2"])
            mid.px(cx - 1, top + 29, LH["GOLD3"]); mid.px(cx + 1, top + 31, LH["GOLD0"])

    # grand marble colonnade
    for dx in (-W, 0, W):
        marble_column(dx, 26, 20, 128, wing=True)
        marble_column(dx, 72, 16, 98, broken=0.24)
        marble_column(dx, 142, 22, 142, wing=True)
        marble_column(dx, 268, 22, 142, wing=True)
        marble_column(dx, 330, 16, 92, broken=0.32)
        marble_column(dx, 388, 20, 126, wing=True)
        marble_column(dx, 468, 22, 138, wing=True)
    # broken entablature linking the first pair of columns
    def entablature(dx):
        x0, x1, y0 = 14 + dx, 156 + dx, 96
        mid.rect((x0, y0, x1, y0 + 12), LH["MARBLE1"])
        mid.line([(x0, y0), (x1, y0)], LH["MARBLE4"], 2)
        mid.line([(x0, y0 + 4), (x1, y0 + 4)], LH["GOLD1"], 1)
        mid.line([(x0, y0 + 12), (x1, y0 + 12)], LH["VOID0"], 2)
        mid.rect((x0 - 4, y0 - 3, x1 + 4, y0), LH["MARBLE2"]); mid.line([(x0 - 4, y0 - 3), (x1 + 4, y0 - 3)], LH["MARBLE4"], 1)
        # dentils
        for bx in range(int(x0) + 4, int(x1) - 3, 10):
            mid.rect((bx, y0 + 7, bx + 4, y0 + 11), LH["MARBLE0"])
        # broken right end
        mid.poly([(x1 - 22, y0 - 5), (x1 - 14, y0 + 6), (x1 - 6, y0 - 2), (x1 + 2, y0 + 10), (x1 + 8, y0 - 5)], (0, 0, 0, 0))
        mid.line([(x1 - 22, y0 - 4), (x1 - 14, y0 + 6), (x1 - 6, y0 - 2)], LH["MARBLE3"], 1)
        # hanging gold chains & censers
        for (cx_, ln) in ((48, 26), (108, 20)):
            mid.line([(cx_ + dx, y0 + 12), (cx_ + dx, y0 + 12 + ln)], LH["GOLD1"], 1)
            mid.ellipse((cx_ + dx - 4, y0 + 10 + ln, cx_ + dx + 4, y0 + 20 + ln), LH["GOLD1"])
            mid.ellipse((cx_ + dx - 2, y0 + 12 + ln, cx_ + dx + 2, y0 + 18 + ln), LH["GOLD2"])
            mid.px(cx_ + dx - 1, y0 + 14 + ln, LH["GOLD3"])
            glow(mid, cx_ + dx, y0 + 16 + ln, 14, LH["GOLD1"], 0.34, 4, seed=cx_)
    _wrap(entablature)
    # giant ornate golden gear behind columns, right side
    gear_shape(mid, 214, 196, 44, 16, LH["GOLD1"], tooth=10, hole=12, hi=LH["GOLD2"], lo=LH["GOLD0"], thick=8, phase=0.15)
    gear_shape(mid, 250, 220, 24, 12, LH["GOLD1"], tooth=6, hole=7, hi=LH["GOLD2"], lo=LH["GOLD0"], thick=5, phase=0.4)
    glow(mid, 214, 196, 60, LH["GOLD1"], 0.2, 4, seed=21)
    # sand trickling / floating golden dust
    re = random.Random(55)
    for k in range(30):
        ex = re.randint(0, W - 1); ey = re.randint(120, 250)
        if k % 5 == 0:
            wisp(mid, ex, ey, LH["GOLD1"], LH["GOLD3"], r=6, seed=k + 3, strength=0.42)
        else:
            mid.px(ex, ey, LH["GOLD1"] if k % 3 else LH["GOLD2"])
    # cosmic floor cracks
    for k in range(14):
        sx = rm.randint(0, W - 1); sy = int(ridge_y(ys_g, sx)) + rm.randint(5, 16)
        ln = rm.randint(6, 18)
        mid.line([(sx, sy), (sx + ln * 0.5, sy + 1), (sx + ln, sy - 2)], LH["COSMIC2"] if k % 2 else LH["CYAN1"], 1)
    fog(mid, 226, 258, LH["CRIMSON0"], 58, 0.26, seed=13)
    fog(mid, 230, 252, LH["GOLD0"], 44, 0.15, seed=14)

    # ------------------------------------------------------------------ NEAR
    near = Canvas(W, H)
    ys_n = periodic_ridge(random.Random(61), W, 262, 8, harmonics=((1, 0.5), (2, 0.3), (3, 0.15), (6, 0.07)))
    draw_ridge(near, ys_n, LH["VOID0"], rim=LH["MARBLE1"], rim2=LH["GOLD0"])

    def obelisk(dx, x, w, h, gem=True):
        cx = x + dx; base = 272; top = base - h
        near.poly([(cx - w * 0.7, base), (cx - w * 0.44, top + 12), (cx, top), (cx + w * 0.44, top + 12), (cx + w * 0.7, base)], LH["VOID0"])
        near.line([(cx - w * 0.44, top + 12), (cx, top), (cx + w * 0.44, top + 12)], LH["MARBLE1"], 1)
        near.line([(cx - w * 0.44, top + 12), (cx - w * 0.6, base - 6)], LH["MARBLE0"], 1)
        near.line([(cx - w * 0.2, top + 16), (cx - w * 0.26, base - 10)], LH["VOID3"], 2)
        near.line([(cx + w * 0.44, top + 12), (cx + w * 0.68, base)], LH["GOLD0"], 1)
        if gem:
            near.poly([(cx, top + 22), (cx + 4, top + 30), (cx, top + 38), (cx - 4, top + 30)], LH["CYAN1"])
            near.px(cx - 1, top + 29, LH["CYAN3"])
            glow(near, cx, top + 30, 14, LH["CYAN1"], 0.34, 3, seed=int(x))

    for dx in (-W, 0, W):
        obelisk(dx, 30, 22, 132)
        obelisk(dx, 454, 20, 116)
        obelisk(dx, 200, 14, 62, gem=False)
        obelisk(dx, 356, 14, 52, gem=True)
    # fallen marble blocks & broken railing posts
    def rubble(dx):
        for (ox, w, h, col, hi) in ((110, 26, 12, LH["VOID0"], LH["MARBLE1"]), (130, 14, 8, LH["VOID0"], LH["MARBLE0"]), (292, 22, 14, LH["VOID0"], LH["MARBLE1"]),
                                    (312, 16, 9, LH["VOID0"], LH["MARBLE0"]), (408, 18, 10, LH["VOID0"], LH["MARBLE1"])):
            near.poly([(ox + dx, 274), (ox + dx + 3, 274 - h), (ox + dx + w - 2, 274 - h + 2), (ox + dx + w, 274)], col)
            near.line([(ox + dx + 3, 274 - h), (ox + dx + w - 2, 274 - h + 2)], hi, 1)
            near.px(ox + dx + w * 0.5, 274 - h + 5, LH["GOLD0"])
    _wrap(rubble)
    # foreground tall candles with golden flames
    def candle(dx, x, base, h, w=5):
        cx = x + dx
        near.rect((cx - w / 2, base - h, cx + w / 2, base), LH["MARBLE1"])
        near.line([(cx - w / 2, base - h), (cx - w / 2, base)], LH["MARBLE3"], 1)
        near.rect((cx + w / 2 - 1, base - h, cx + w / 2, base), LH["VOID1"])
        # wax drips
        near.px(cx - 1, base - h - 1, LH["MARBLE2"]); near.px(cx - 1, base - h, LH["MARBLE3"])
        near.px(cx + 1, base - h - 1, LH["MARBLE1"]); near.px(cx + 1, base - h + 2, LH["MARBLE2"])
        near.line([(cx, base - h), (cx, base - h - 3)], LH["VOID0"], 1)
        # flame
        fy = base - h - 3
        near.poly([(cx - 2, fy), (cx - 2.6, fy - 4), (cx - 1, fy - 8), (cx + 0.6, fy - 12), (cx + 2.2, fy - 6), (cx + 2.6, fy - 3), (cx + 1.5, fy)], LH["GOLD1"])
        near.poly([(cx - 1, fy - 1), (cx - 0.6, fy - 5), (cx + 0.6, fy - 9), (cx + 1.6, fy - 4), (cx + 1, fy - 1)], LH["GOLD2"])
        near.px(cx, fy - 3, LH["GOLD3"]); near.px(cx, fy - 5, LH["STAR2"])
        glow(near, cx, fy - 5, 20, LH["GOLD1"], 0.4, 4, seed=int(x))
        near.px(cx - 2, fy - 16, LH["GOLD2"]); near.px(cx + 2, fy - 20, LH["GOLD1"]); near.px(cx, fy - 25, LH["GOLD0"])

    for dx in (-W, 0, W):
        candle(dx, 12, 274, 26, 6)
        candle(dx, 22, 274, 18, 5)
        candle(dx, 58, 274, 34, 6)
        candle(dx, 140, 274, 22, 5)
        candle(dx, 246, 274, 40, 7)
        candle(dx, 260, 274, 26, 6)
        candle(dx, 384, 274, 30, 6)
        candle(dx, 432, 274, 44, 7)
        candle(dx, 444, 274, 24, 5)
        candle(dx, 476, 274, 30, 6)
    # drifting gold dust & cosmic wisps
    for k, (gx, gy, rr, warm) in enumerate(((80, 208, 8, 1), (116, 176, 6, 0), (170, 222, 7, 1), (216, 190, 6, 0), (280, 226, 8, 1), (322, 182, 6, 0),
                                            (372, 212, 7, 1), (410, 190, 8, 0), (36, 168, 6, 1), (466, 174, 7, 0))):
        col = LH["GOLD1"] if warm else LH["COSMIC2"]
        hi = LH["GOLD3"] if warm else LH["COSMIC3"]
        wisp(near, gx, gy, col, hi, r=rr, seed=k + 5, strength=0.52)
    fog(near, 248, 268, LH["VOID1"], 52, 0.22, seed=19)
    return [sky, far, mid, near]
