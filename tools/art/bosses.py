"""The seven bosses of FRACTURED TIME â€” 144x144 animated sheets.

Each sheet has 36 frames, 6 columns, with Pixelorama tags:
  idle(0-3) move(4-7) attack(8-13) special(14-19) damage(20-21) phase(22-27) defeat(28-35)
"""
from __future__ import annotations

import math
import os

import numpy as np

from .pixelkit import Canvas, add, rot, glow, star4, with_alpha, mix
from .pixelkit import lerp as _plerp


def lerp(a, b, t):
    """Float lerp (scalars) or point lerp (tuples)."""
    if isinstance(a, (int, float)):
        return a + (b - a) * t
    return _plerp(a, b, t)
from .palettes import NOX as N, FORGOTTEN as F, FOREST as FO, DEPTHS as D, FROZEN as FR, DROWNED as DR, FRACTURED as FX, LASTHOUR as LH

W = H = 144
BOSS_STATES = [("idle", 4), ("move", 4), ("attack", 6), ("special", 6), ("damage", 2), ("phase", 6), ("defeat", 8)]
BOSS_TAGS = []
_o = 0
for _nm, _n in BOSS_STATES:
    BOSS_TAGS.append((_nm, _o, _o + _n - 1))
    _o += _n
TOTAL_FRAMES = 36
COLS = 6


def _anim_params(anim, i, n):
    t = i / n if n else 0.0
    a = sp = 0.0
    dmg = phas = False
    death = 0.0
    if anim == "attack":
        a = [0.12, 0.45, 0.82, 1.0, 0.65, 0.28][i % 6]
    elif anim == "special":
        sp = [0.2, 0.6, 0.92, 1.0, 0.78, 0.4][i % 6]
    elif anim == "damage":
        dmg = True
    elif anim == "phase":
        phas = True
    elif anim == "defeat":
        death = (i + 1) / 8.0
    return t, a, sp, phas, death, dmg


def ik(a, b, l1, l2, sign=1.0):
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy)
    if d < 1e-4:
        return a
    ux, uy = dx / d, dy / d
    dd = max(abs(l1 - l2) + 0.01, min(d, l1 + l2 - 0.01))
    a1 = (l1 * l1 - l2 * l2 + dd * dd) / (2 * dd)
    h = math.sqrt(max(0.0, l1 * l1 - a1 * a1))
    return (a[0] + ux * a1 - uy * h * sign, a[1] + uy * a1 + ux * h * sign)


def _seg(c: Canvas, p0, p1, w0, w1, col, hi=None, sh=None):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    d = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / d, dx / d
    c.poly([(p0[0] + nx * w0, p0[1] + ny * w0), (p1[0] + nx * w1, p1[1] + ny * w1),
            (p1[0] - nx * w1, p1[1] - ny * w1), (p0[0] - nx * w0, p0[1] - ny * w0)], col)
    if hi is not None:
        c.line([(p0[0] + nx * max(0.5, w0 - 1.4), p0[1] + ny * max(0.5, w0 - 1.4)),
                (p1[0] + nx * max(0.5, w1 - 1.4), p1[1] + ny * max(0.5, w1 - 1.4))], hi, 2)
    if sh is not None:
        c.line([(p0[0] - nx * max(0.5, w0 - 1.2), p0[1] - ny * max(0.5, w0 - 1.2)),
                (p1[0] - nx * max(0.5, w1 - 1.2), p1[1] - ny * max(0.5, w1 - 1.2))], sh, 2)


def _ring(c: Canvas, cx, cy, rx, ry, col, col2=None, dash=1, phase=0.0, width=1, gap_every=0):
    steps = max(16, int((rx + ry) * 1.3))
    for k in range(steps):
        if gap_every and (k // gap_every) % 5 == 4:
            continue
        if dash > 1 and k % dash:
            continue
        ang = k / steps * math.tau + phase
        x, y = cx + math.cos(ang) * rx, cy + math.sin(ang) * ry
        c.px(x, y, col2 if (col2 and k % 3 == 0) else col)
        if width > 1:
            c.px(x, y + 1, col)


def _slash(c: Canvas, cx, cy, r, a0, a1, core, mid, outer, thick=9, alpha=255):
    steps = max(26, int(abs(a1 - a0) * r * 1.5))
    for k in range(steps):
        tt = k / (steps - 1)
        ang = a0 + (a1 - a0) * tt
        rr = r * (0.9 + 0.1 * math.sin(tt * math.pi))
        th = thick * (math.sin(tt * math.pi) ** 0.55)
        for j in range(int(th) + 1):
            x = cx + math.cos(ang) * (rr - j)
            y = cy + math.sin(ang) * (rr - j)
            if j <= max(1, th * 0.3):
                c.px(x, y, with_alpha(core, alpha))
            elif j <= max(2, th * 0.65):
                c.px(x, y, with_alpha(mid, int(alpha * 0.85)))
            elif j % 2 == 0:
                c.px(x, y, with_alpha(outer, int(alpha * 0.55)))


def _comp(c: Canvas, layer: Canvas, out, thick=2):
    o = layer.outline(out, thick)
    c.img.alpha_composite(o.img)


def _cape(c: Canvas, sh, hip, t, a, dmg, death, sway_amp, col_d, col_m, col_l, edge, out, length=1.0, side=-1, spread=1.0):
    sw = sway_amp + math.sin(t * math.tau + 0.4) * 3.0 + a * 5.0 + (5.0 if dmg else 0.0) + death * 8.0
    s = side
    top = (sh[0] + s * 14, sh[1] - 2)
    pts = [top,
           (sh[0] + s * (26 + sw * 0.4) * spread, sh[1] + 10),
           (hip[0] + s * (34 + sw * 0.7) * spread, hip[1] + 6 - a * 3),
           (hip[0] + s * (42 + sw) * spread, hip[1] + (44 + 26 * length) * 0.62 - a * 5),
           (hip[0] + s * (34 + sw * 0.85) * spread, hip[1] + 26 * length - a * 4),
           (hip[0] + s * (28 + sw * 0.7) * spread, hip[1] + (46 + 30 * length) * 0.62 - a * 6),
           (hip[0] + s * (20 + sw * 0.6) * spread, hip[1] + 22 * length - a * 3),
           (hip[0] + s * (12 + sw * 0.4) * spread, hip[1] + 38 * length - a * 4),
           (hip[0] + s * 3, hip[1] + 6)]
    c.poly(pts, col_d)
    # light inner folds
    c.poly([top, pts[1], (sh[0] + s * (20 + sw * 0.4) * spread, sh[1] + 26), (hip[0] + s * (16 + sw * 0.4) * spread, hip[1] + 14), (hip[0] + s * 2, hip[1] + 2)], col_m)
    c.line([top, pts[1], (sh[0] + s * (21 + sw * 0.55) * spread, sh[1] + 30), (hip[0] + s * (28 + sw * 0.65) * spread, hip[1] + 30)], col_l, 2)
    c.line([(hip[0] + s * (20 + sw * 0.6) * spread, hip[1] + 26), pts[5]], edge, 1)
    c.line([top, pts[1], pts[2]], edge, 1)
    # ragged holes / tears
    for hx, hy, hw, hh in [(hip[0] + s * (27 + sw * 0.6) * spread, hip[1] + 22, 4, 5), (hip[0] + s * (14 + sw * 0.4) * spread, hip[1] + 30, 3, 4)]:
        c.rect((hx, hy, hx + hw, hy + hh), (0, 0, 0, 0))


def _leg(c: Canvas, hip_j, foot, w, col, hi, lo, out, knee_sign=-1.0, l1=27.0, l2=28.0, boot=None, boot_hi=None):
    knee = ik(hip_j, foot, l1, l2, knee_sign)
    _seg(c, hip_j, knee, w, w * 0.82, col, hi, lo)
    _seg(c, knee, foot, w * 0.82, w * 0.62, col, hi, lo)
    # knee cop
    kx, ky = knee
    c.poly([(kx - w * 0.8, ky - 2), (kx + 2, ky - w * 0.85), (kx + w * 0.9, ky + 1), (kx + 2, ky + w * 0.7), (kx - w * 0.5, ky + w * 0.4)], hi)
    c.px(kx + 1, ky, boot_hi or hi)
    # boot
    fx, fy = foot
    bc = boot or col
    bh = boot_hi or hi
    c.poly([(fx - w, fy - 7), (fx + w * 0.7, fy - 7), (fx + w * 1.5, fy + 1), (fx + w * 1.2, fy + 5), (fx - w * 1.2, fy + 5), (fx - w * 1.4, fy + 1)], bc)
    c.poly([(fx - w * 0.8, fy - 5), (fx + w * 0.3, fy - 5), (fx + w * 0.9, fy), (fx - w * 0.9, fy)], hi)
    c.line([(fx - w * 1.1, fy + 3), (fx + w * 1.1, fy + 3)], bh, 1)
    c.px(fx + w * 0.4, fy - 1, bh)


def _orb(c: Canvas, x, y, r, col, hi, white, alpha=1.0, seed=1, rays=0):
    glow(c, x, y, r * 2.6, col, 0.32 * alpha, 4, seed=seed)
    c.ellipse((x - r, y - r, x + r, y + r), col)
    c.ellipse((x - r * 0.65, y - r * 0.7, x + r * 0.55, y + r * 0.45), hi)
    c.ellipse((x - r * 0.28, y - r * 0.4, x + r * 0.28, y + r * 0.15), white)
    if rays:
        for k in range(rays):
            aa = k / rays * math.tau + 0.3
            c.line([(x + math.cos(aa) * (r + 3), y + math.sin(aa) * (r + 3)), (x + math.cos(aa) * (r + 8), y + math.sin(aa) * (r + 8))], hi, 1)


# ===========================================================================
# 1. HOLLOW KING â€” Forgotten Kingdom
# ===========================================================================
def draw_hollow_king(anim, i, n):
    t, a, sp, phas, death, dmg = _anim_params(anim, i, n)
    K = dict(a0=N["ARMOR0"], a1=N["ARMOR1"], a2=N["ARMOR2"], a3=N["ARMOR3"], a4=N["ARMOR4"],
             cl0=F["BANNER0"], cl1=F["BANNER1"], cl2=F["BANNER2"], cl3=F["BANNER3"], cl4=F["DUSK2"],
             g0=F["GOLD0"], g1=F["GOLD1"], g2=F["GOLD2"],
             c0=N["CYAN0"], c1=N["CYAN1"], c2=N["CYAN2"], c3=N["CYAN3"], eye=N["EYE3"], out=N["OUT"])
    out = K["out"]
    c = Canvas(W, H)
    g = max(a, sp, 1.0 if phas else 0.0)
    bob = math.sin(t * math.tau) * 2.0 if anim in ("idle", "phase") else 0.0
    if anim == "move":
        bob = -abs(math.sin(t * math.tau)) * 5.0
    stride = math.sin(t * math.tau) * 9.0 if anim == "move" else 0.0
    if anim == "attack":
        bob = -3.0 * math.sin(a * math.pi) + 2.0
    if anim == "special":
        bob = -5.0 * sp
    if dmg:
        bob = 3.0
    if death:
        bob = death * 24.0
    lean = 0.04 + 0.16 * a - 0.22 * sp - (0.3 if dmg else 0.0) + death * 0.55
    hip = (72 + a * 4 - sp * 3 + (stride * 0.3) + (death * 4), 92 + bob)
    sh = add(hip, rot((0, -36), lean))
    hc = add(sh, rot((2, -17), lean))

    # ---- royal cape behind
    cp = Canvas(W, H)
    _cape(cp, sh, hip, t, a, dmg, death, 6.0 + sp * 5.0, K["cl0"], K["cl1"], K["cl2"], K["cl3"], out, length=1.0, side=-1, spread=1.0)
    # inner lining / smaller right cape tail
    _cape(cp, sh, (hip[0] + 4, hip[1]), t + 0.2, a, dmg, death, 4.0 + sp * 4.0, K["cl1"], K["cl2"], K["cl3"], K["cl4"], out, length=0.7, side=1, spread=0.72)
    _comp(c, cp, out)

    # ---- legs
    lg = Canvas(W, H)
    fb = (58 - stride, 131 + bob * 0.2)
    ff = (86 + stride, 131 + bob * 0.2)
    if anim == "attack":
        fb = (54, 131); ff = (92, 131)
    if death:
        fb = (52, 131); ff = (96, 131)
    _leg(lg, add(hip, (-11, 0)), fb, 10.5, K["a1"], K["a2"], K["a0"], out, -1.0, 29, 29, K["a0"], K["a3"])
    _leg(lg, add(hip, (11, 0)), ff, 11.5, K["a2"], K["a3"], K["a1"], out, -1.0, 29, 29, K["a1"], K["a4"])
    # glowing crack on greave
    lg.line([(ff[0] - 4, ff[1] - 34), (ff[0] - 1, ff[1] - 26), (ff[0] - 4, ff[1] - 18)], with_alpha(K["c2"], 150 + 80 * g), 1)
    _comp(c, lg, out)

    # ---- tassets / tabard
    tb = Canvas(W, H)
    def P(x, y):
        return add(hip, rot((x, y), lean))
    tb.poly([P(-19, -3), P(-4, -3), P(-8, 22), P(-24, 16)], K["a1"])
    tb.poly([P(-16, 0), P(-8, 0), P(-11, 16), P(-20, 12)], K["a2"])
    tb.poly([P(4, -3), P(19, -3), P(24, 16), P(9, 22)], K["a2"])
    tb.poly([P(7, 0), P(16, 0), P(19, 12), P(11, 16)], K["a3"])
    tb.line([P(-21, 14), P(-9, 19)], K["g1"], 2); tb.line([P(10, 19), P(22, 14)], K["g1"], 2)
    tab = [P(-8, -3), P(9, -3), P(11 + a * 3, 30), P(5, 26), P(3 + a * 2, 38), P(-2, 29), P(-7 + a, 34), P(-10, 24)]
    tb.poly(tab, K["cl1"])
    tb.poly([P(-4, 0), P(5, 0), P(6 + a * 2, 26), P(2, 30), P(-3, 22)], K["cl2"])
    tb.line([P(1, 2), P(2 + a * 2, 30)], K["g1"], 1)
    tb.poly([P(0, 10), P(4, 14), P(2, 20), P(-2, 16)], K["g1"])
    tb.px(*[int(round(v)) for v in P(0, 13)], K["g2"])
    _comp(c, tb, out)

    # ---- torso
    tr = Canvas(W, H)
    tr.poly([P(-21, -2), P(21, -2), P(25, -32), P(-25, -32)], K["a1"])
    tr.poly([P(3, -2), P(21, -2), P(24, -31), P(6, -31)], K["a2"])
    tr.poly([P(14, -29), P(21, -29), P(18, -4), P(12, -4)], K["a3"])
    tr.poly([P(-25, -32), P(-20, -30), P(-17, -5), P(-21, -2)], K["a0"])
    # waist belt
    tr.line([P(-21, -3), P(21, -3)], K["g0"], 5)
    tr.line([P(-19, -4), P(19, -4)], K["g1"], 2)
    tr.poly([P(-4, -6), P(4, -6), P(3, 1), P(-3, 1)], K["g1"])
    tr.px(*[int(round(v)) for v in P(0, -2)], K["c3"] if death < 0.6 else K["g2"])
    # chest ornament & collar
    tr.line([P(-16, -29), P(-6, -23), P(0, -25), P(6, -23), P(16, -29)], K["g1"], 2)
    tr.line([P(-12, -30), P(0, -27), P(12, -30)], K["g2"], 1)
    # hollow ribcage cavity
    cav_x, cav_y = P(0, -18)
    cav_rx, cav_ry = 11.5, 10.5 + g * 1.5
    tr.ellipse((cav_x - cav_rx, cav_y - cav_ry, cav_x + cav_rx, cav_y + cav_ry), (3, 4, 10, 255))
    tr.ellipse((cav_x - cav_rx + 2, cav_y - cav_ry + 2, cav_x + cav_rx - 2, cav_y + cav_ry - 2), K["out"])
    # ribs
    for k in range(4):
        yy = cav_y - 7 + k * 4.6
        tr.arc((cav_x - cav_rx + 1, yy - 5, cav_x + cav_rx - 1, yy + 7), 200, 340, K["a3"], 2)
        tr.arc((cav_x - cav_rx + 1, yy - 5, cav_x + cav_rx - 1, yy + 7), 200, 250, K["a4"], 1)
        tr.arc((cav_x - cav_rx + 1, yy - 4, cav_x + cav_rx - 1, yy + 8), 20, 160, K["a2"], 2)
    # cracked seams glowing during phase/special
    if g > 0.05:
        for k, pts in enumerate([[P(-20, -16), P(-15, -12), P(-17, -6)], [P(18, -22), P(14, -18), P(17, -12)], [P(-8, -30), P(-6, -27), P(-10, -25)]]):
            tr.line(pts, with_alpha(K["c2"], int(120 + 130 * g)), 2)
            tr.line(pts, with_alpha(K["c3"], int(80 + 130 * g)), 1)
    _comp(c, tr, out)
    # floating core (drawn after outline so glow sits atop)
    cor_x = cav_x + math.sin(t * math.tau + 1) * 1.2
    cor_y = cav_y + math.cos(t * math.tau) * 1.6 - g * 1.5
    _orb(c, cor_x, cor_y, 4.5 + g * 1.6, K["c1"], K["c2"], K["c3"], alpha=0.75 + 0.35 * g, seed=3 + i, rays=int(3 + 6 * g))
    if sp > 0.5 or phas:
        star4(c, int(cor_x), int(cor_y), 5 + int(3 * g), K["eye"], K["c2"], 240)

    # ---- pauldrons
    pl = Canvas(W, H)
    for sgn in (-1, 1):
        pp = add(sh, rot((sgn * 24, -3), lean))
        pts = [(pp[0] - sgn * 4, pp[1] - 11), (pp[0] + sgn * 8, pp[1] - 14), (pp[0] + sgn * 19, pp[1] - 8), (pp[0] + sgn * 20, pp[1] + 4),
               (pp[0] + sgn * 11, pp[1] + 13), (pp[0] + sgn * 2, pp[1] + 8)]
        pl.poly(pts, K["a1"])
        pl.poly([(pp[0] + sgn * 1, pp[1] - 8), (pp[0] + sgn * 9, pp[1] - 11), (pp[0] + sgn * 16, pp[1] - 6), (pp[0] + sgn * 12, pp[1] + 3), (pp[0] + sgn * 3, pp[1] + 1)], K["a2"])
        pl.line([(pp[0] + sgn * 3, pp[1] - 9), (pp[0] + sgn * 9, pp[1] - 11.5), (pp[0] + sgn * 16, pp[1] - 7)], K["a4"], 2)
        pl.line([(pp[0] + sgn * 4, pp[1] + 7), (pp[0] + sgn * 11, pp[1] + 11), (pp[0] + sgn * 19, pp[1] + 4)], K["g1"], 2)
        pl.px(pp[0] + sgn * 11, pp[1] + 1, K["g2"]); pl.px(pp[0] + sgn * 6, pp[1] + 5, K["c2"])
        # tall golden spikes
        for k, (dx, hgt) in enumerate([(4, 18), (12, 22), (18, 14)]):
            bx = pp[0] + sgn * dx
            pl.poly([(bx - 3, pp[1] - 10 + k), (bx + sgn * 3, pp[1] - 10 - hgt), (bx + 4, pp[1] - 11 + k * 2)], K["a2"] if k % 2 else K["a3"])
            pl.line([(bx - 1, pp[1] - 12 + k), (bx + sgn * 3, pp[1] - 10 - hgt)], K["a4"], 1)
            pl.px(bx + sgn * 3, pp[1] - 10 - hgt, K["c3"] if g > 0.4 else K["g2"])
    _comp(c, pl, out)

    # ---- back arm (left, clenched gauntlet)
    ab = Canvas(W, H)
    s_l = add(sh, rot((-24, 2), lean))
    if anim == "special" or phas:
        h_l = (s_l[0] - 18 - 6 * g, s_l[1] - 16 - 12 * g + math.sin(t * math.tau) * 2)
    elif anim == "attack":
        h_l = (s_l[0] - 12, s_l[1] + 24 + 4 * a)
    else:
        h_l = (s_l[0] - 10, s_l[1] + 30 + math.sin(t * math.tau) * 1.5)
    e_l = ik(s_l, h_l, 22, 22, 1.0)
    _seg(ab, s_l, e_l, 8.5, 7.5, K["a1"], K["a2"], K["a0"])
    _seg(ab, e_l, h_l, 7.5, 8.5, K["a1"], K["a2"], K["a0"])
    ab.ellipse((e_l[0] - 4, e_l[1] - 4, e_l[0] + 4, e_l[1] + 4), K["a2"]); ab.px(e_l[0], e_l[1], K["a3"])
    ab.ellipse((h_l[0] - 7, h_l[1] - 6, h_l[0] + 7, h_l[1] + 7), K["a0"])
    ab.line([(h_l[0] - 5, h_l[1] - 2), (h_l[0] + 5, h_l[1] - 2)], K["g1"], 2)
    ab.px(h_l[0], h_l[1] - 4, K["a3"])
    _comp(c, ab, out)
    if sp > 0.45 or phas:
        # gathering spectral energy in left hand
        _orb(ab, h_l[0] - 2, h_l[1] - 8, 5 + 3 * sp, K["c1"], K["c2"], K["c3"], min(1, sp + 0.3), seed=8 + i, rays=6)

    # ---- halberd & front arm (right)
    sh_r = add(sh, rot((24, 2), lean))
    if anim == "attack":
        wang = lerp(-2.9, 0.75, min(1.0, a * 1.15)) if i % 6 >= 2 else lerp(-1.45, -2.9, a / 0.45 if a < 0.45 else 1.0)
        hx, hy = sh_r[0] + 8 + a * 12, sh_r[1] + 6 - 14 * math.sin(min(1.0, a) * math.pi) + 10 * max(0.0, a - 0.6) * 2
    elif anim == "special" or phas:
        wang = -1.62 + math.sin(t * math.tau) * 0.05
        hx, hy = sh_r[0] + 10 - 4 * sp, sh_r[1] + 2 - 16 * g
    elif dmg:
        wang = -1.0; hx, hy = sh_r[0] + 4, sh_r[1] + 12
    elif death:
        wang = -1.1 + death * 0.9; hx, hy = sh_r[0] + 6 + death * 10, sh_r[1] + 10 + death * 16
    else:
        wang = -1.42 + math.sin(t * math.tau + 0.3) * 0.03
        hx, hy = sh_r[0] + 10, sh_r[1] + 12 + math.sin(t * math.tau) * 1.2
    hand = (hx, hy)
    dx, dy = math.cos(wang), math.sin(wang)
    nx, ny = -dy, dx
    wc = Canvas(W, H)
    butt = (hx - dx * 34, hy - dy * 34)
    tip = (hx + dx * 66, hy + dy * 66)
    wc.line([butt, tip], K["g0"], 7)
    wc.line([butt, tip], K["a3"], 3)
    wc.line([(butt[0] + nx, butt[1] + ny), (tip[0] + nx, tip[1] + ny)], K["a4"], 1)
    for k in range(5):
        q = lerp(butt, tip, 0.1 + k * 0.2)
        wc.line([(q[0] - nx * 4, q[1] - ny * 4), (q[0] + nx * 4, q[1] + ny * 4)], K["g1"], 2)
    wc.ellipse((butt[0] - 4, butt[1] - 4, butt[0] + 4, butt[1] + 4), K["g1"]); wc.px(butt[0], butt[1], K["g2"])
    # giant crown-axe crescent near tip
    ax = (hx + dx * 50, hy + dy * 50)
    for sgn, rr, col_a, col_b in ((1, 26, K["a3"], K["a4"]), (-1, 17, K["a2"], K["a3"])):
        pts = [add(ax, (nx * sgn * 2, ny * sgn * 2))]
        for k in range(9):
            ang = -1.15 + k / 8 * 2.3
            # arc in local (dx,dy / nx,ny) frame bulging along +n*sgn
            lx = math.cos(ang) * 10
            ly = math.sin(ang) * rr * sgn + rr * sgn * 0.45
            pts.append((ax[0] + dx * lx + nx * ly, ax[1] + dy * lx + ny * ly))
        pts.append(add(ax, (nx * sgn * 5, ny * sgn * 5)))
        wc.poly(pts, col_a)
        wc.line(pts[1:-1], col_b, 2)
        wc.line(pts[1:-1], K["g1"], 1)
        # outer glow edge when energized
        if g > 0.3:
            wc.line(pts[2:-1], with_alpha(K["c3"], int(110 + 120 * g)), 2)
    # spear point
    wc.poly([add(tip, (nx * 6, ny * 6)), add(tip, (dx * 15, dy * 15)), add(tip, (-nx * 6, -ny * 6))], K["a3"])
    wc.line([add(tip, (dx * 4, dy * 4)), add(tip, (dx * 14, dy * 14))], K["a4"], 1)
    wc.px(tip[0] + dx * 14, tip[1] + dy * 14, K["c3"] if g > 0.5 else K["g2"])
    # halo jewel below axe
    jx, jy = add(ax, (-dx * 14, -dy * 14))
    wc.ellipse((jx - 4, jy - 4, jx + 4, jy + 4), K["g1"])
    wc.ellipse((jx - 2, jy - 2, jx + 2, jy + 2), K["c2"] if g > 0.3 else K["cl2"])
    _comp(c, wc, out, 2)

    # attack slash arc
    if anim == "attack" and i % 6 in (2, 3, 4):
        cxm, cym = sh_r[0] + 6, sh_r[1] + 16
        if i % 6 == 2:
            _slash(c, cxm, cym, 62, -2.5, -0.5, K["c3"], K["c2"], K["c1"], 11, 220)
        elif i % 6 == 3:
            _slash(c, cxm + 4, cym - 4, 68, -2.2, 0.9, K["c3"], K["c2"], K["c1"], 15, 255)
            _slash(c, cxm + 4, cym - 4, 58, -2.0, 0.7, K["eye"], K["c2"], K["c1"], 6, 230)
        else:
            _slash(c, cxm + 4, cym + 2, 66, -0.7, 1.15, K["c3"], K["c2"], K["c1"], 10, 170)
        star4(c, int(cxm + 46), int(cym + 34), 6, K["eye"], K["c2"], 245)

    # front arm
    ac = Canvas(W, H)
    e_r = ik(sh_r, hand, 22, 22, -1.0)
    _seg(ac, sh_r, e_r, 9.5, 8.0, K["a2"], K["a3"], K["a0"])
    _seg(ac, e_r, hand, 8.0, 8.5, K["a2"], K["a3"], K["a1"])
    ac.ellipse((e_r[0] - 4.5, e_r[1] - 4.5, e_r[0] + 4.5, e_r[1] + 4.5), K["a2"]); ac.px(e_r[0], e_r[1], K["a4"])
    ac.ellipse((hand[0] - 8, hand[1] - 7, hand[0] + 8, hand[1] + 8), K["a1"])
    ac.ellipse((hand[0] - 6, hand[1] - 5, hand[0] + 4, hand[1] + 3), K["a2"])
    ac.line([(hand[0] - 6, hand[1] - 3), (hand[0] + 6, hand[1] - 3)], K["g1"], 2)
    ac.px(hand[0] + 1, hand[1] - 5, K["c3"])
    _comp(c, ac, out)

    # ---- head (crowned great helm)
    hd = Canvas(W, H)
    hx, hy = hc
    # gorget
    hd.poly([(hx - 13, hy + 12), (hx + 13, hy + 12), (hx + 17, hy + 20), (hx - 16, hy + 20)], K["a1"])
    hd.line([(hx - 10, hy + 15), (hx + 11, hy + 15)], K["g1"], 2)
    hd.poly([(hx - 12, hy - 10), (hx - 4, hy - 17), (hx + 8, hy - 16), (hx + 14, hy - 8), (hx + 13, hy + 6), (hx + 6, hy + 14), (hx - 7, hy + 13), (hx - 13, hy + 5)], K["a1"])
    hd.poly([(hx - 8, hy - 9), (hx - 2, hy - 14), (hx + 7, hy - 13), (hx + 11, hy - 7), (hx + 5, hy - 4), (hx - 3, hy - 5)], K["a2"])
    hd.poly([(hx + 2, hy - 13), (hx + 8, hy - 12), (hx + 11, hy - 7), (hx + 7, hy - 6)], K["a3"])
    hd.line([(hx - 10, hy - 4), (hx - 4, hy - 8), (hx + 4, hy - 7)], K["a4"], 2)
    # T-shaped visor gap with hollow blazing eyes
    hd.rect((hx - 8, hy - 4, hx + 11, hy + 1), (3, 4, 10, 255))
    hd.rect((hx + 1, hy, hx + 5, hy + 11), (3, 4, 10, 255))
    hd.line([(hx - 9, hy - 5), (hx + 12, hy - 5)], K["a3"], 2)
    hd.line([(hx - 8, hy + 2), (hx + 11, hy + 2)], K["a3"], 2)
    hd.line([(hx - 5, hy + 5), (hx - 1, hy + 10)], K["a2"], 2)
    hd.line([(hx + 8, hy + 4), (hx + 11, hy + 9)], K["a2"], 2)
    # cheek guards gold trim
    hd.line([(hx - 12, hy + 2), (hx - 10, hy + 9)], K["g1"], 2)
    hd.line([(hx + 12, hy + 1), (hx + 10, hy + 9)], K["g1"], 2)
    # crown fused into helm â€” five tall golden points
    crown = [(-13, -10), (-16, -25), (-8, -16), (-7, -31), (-1, -18), (2, -36), (6, -18), (12, -29), (11, -15), (19, -23), (14, -8)]
    hd.poly([(hx + x, hy + y) for x, y in crown], K["g0"])
    hd.poly([(hx + x, hy + y + 1) for x, y in crown[:-1]], K["g1"])
    hd.line([(hx - 14, hy - 15), (hx - 8, hy - 18), (hx, hy - 17), (hx + 9, hy - 16), (hx + 16, hy - 13)], K["g2"], 2)
    hd.line([(hx - 12, hy - 10), (hx + 14, hy - 8)], K["g0"], 3)
    hd.px(hx - 16, hy - 25, K["g2"]); hd.px(hx + 2, hy - 36, K["eye"]); hd.px(hx + 12, hy - 29, K["g2"]); hd.px(hx + 19, hy - 23, K["g2"])
    hd.px(hx - 7, hy - 31, K["c3"] if g > 0.4 else K["g2"])
    hd.px(hx, hy - 12, K["c2"] if g > 0.4 else K["cl3"])
    _comp(c, hd, out)
    # eye glows re-applied
    for ex_, ey_ in ((hx - 3, hy - 1), (hx + 5, hy - 1)):
        c.px(ex_, ey_, K["eye"]); c.px(ex_ + 1, ey_, K["c2"]); c.px(ex_ - 1, ey_, K["c1"])
        if g > 0.25:
            glow(c, ex_, ey_, 8 + 5 * g, K["c2"], 0.32 * g, 4, seed=ex_ + i)
            c.px(ex_, ey_, K["eye"]); c.px(ex_ + 1, ey_, K["c2"])
    # crown gem glow
    if g > 0.3:
        glow(c, hx + 2, hy - 31, 9, K["c2"], 0.3 * g, 3, seed=4)

    # ---- special: spectral blades circle + shock ring
    if anim == "special" and sp > 0.25:
        for k in range(6):
            ang = k / 6 * math.tau + sp * 2.4
            rr = 58 - sp * 22
            sx, sy = 72 + math.cos(ang) * rr, 78 + math.sin(ang) * rr * 0.62
            bl = Canvas(W, H)
            tilt = ang + math.pi / 2
            tx, ty = math.cos(tilt), math.sin(tilt)
            bl.poly([(sx + tx * 15, sy + ty * 15), (sx - ty * 3, sy + tx * 3), (sx - tx * 11, sy - ty * 11), (sx + ty * 3, sy - tx * 3)], K["c2"])
            bl.line([(sx + tx * 13, sy + ty * 13), (sx - tx * 9, sy - ty * 9)], K["eye"], 1)
            bl.line([(sx - tx * 11, sy - ty * 11), (sx - tx * 17, sy - ty * 17)], K["g1"], 2)
            _comp(c, bl, out, 1)
        _ring(c, 72, 100, 34 + 24 * sp, 11 + 6 * sp, K["c2"], K["eye"], 1, sp * 3, 2, gap_every=5)
        glow(c, 72, 100, 30 + 16 * sp, K["c1"], 0.22 * sp, 4, seed=i)
    if phas:
        _ring(c, 72, 74, 52 + (i % 6) * 3, 52 + (i % 6) * 3, K["c2"], K["eye"], 2, i * 0.4, 2, gap_every=6)
        glow(c, cor_x, cor_y, 42, K["c2"], 0.18 + 0.08 * (i == 3), 5, seed=i + 2)
        if i == 3:
            arr = c.arr().astype(np.float32)
            m = arr[..., 3] > 0
            arr[m, :3] = arr[m, :3] * 0.35 + 255 * 0.65
            c.set_arr(np.clip(arr, 0, 255).astype(np.uint8))
            for k in range(12):
                ang = k / 12 * math.tau
                c.line([(72 + math.cos(ang) * 20, 70 + math.sin(ang) * 20), (72 + math.cos(ang) * 68, 70 + math.sin(ang) * 68)], K["eye"], 2)
    if death:
        c.img = _defeat_fx(c, death, K, seed=11)
    return c


# ===========================================================================
# 2. ROOT MOTHER â€” Eternal Forest
# ===========================================================================
def draw_root_mother(anim, i, n):
    t, a, sp, phas, death, dmg = _anim_params(anim, i, n)
    K = dict(b0=FO["BARK0"], b1=FO["BARK1"], b2=FO["BARK2"], b3=FO["BARK3"], b4=FO["BARK4"], b5=FO["BARK5"],
             l0=FO["LEAF0"], l1=FO["LEAF1"], l2=FO["LEAF2"], l3=FO["LEAF3"], l4=FO["LEAF4"], l5=FO["LEAF5"],
             g0=FO["SPORE0"], g1=FO["SPORE1"], g2=FO["SPORE2"], g3=FO["SPORE3"],
             w0=FO["GLOW0"], w1=FO["GLOW1"], w2=FO["GLOW2"], w3=FO["GLOW3"], out=FO["OUT"])
    out = K["out"]
    c = Canvas(W, H)
    g = max(a, sp, 1.0 if phas else 0.0)
    bob = math.sin(t * math.tau) * 2.0 if anim in ("idle",) else 0.0
    sway = math.sin(t * math.tau + 0.5) * 3.0 if anim in ("idle",) else 0.0
    if anim == "move":
        sway = math.sin(t * math.tau) * 7.0; bob = -abs(math.sin(t * math.tau)) * 3.0
    if anim == "attack":
        bob = -3 * math.sin(a * math.pi)
    if anim == "special":
        bob = -6 * sp; sway = math.sin(t * math.tau * 2) * 2.0
    if dmg:
        sway = -7.0; bob = 3.0
    if phas:
        bob = -2.0 - 3.0 * math.sin(min(1.0, (i + 1) / 3.5) * math.pi); sway = (i - 2.5) * 1.6
    if death:
        sway = death * 10.0; bob = death * 26.0
    cx = 72 + sway * 0.5 - a * 4 + (death * 4)
    base = 132

    # ---- back hanging vines / branches behind
    bk = Canvas(W, H)
    for k, (ox, ln, col) in enumerate([(-44, 40, K["b1"]), (-34, 56, K["b2"]), (36, 48, K["b2"]), (46, 34, K["b1"])]):
        vx = 72 + ox + sway * 0.8
        pts = [(vx, 56 + k * 4), (vx - 4 - sway * 0.3, 56 + ln * 0.5), (vx + 2 + sway * 0.5, 56 + ln)]
        bk.line(pts, col, 4)
        bk.line([(p[0] - 1, p[1]) for p in pts], K["b3"], 1)
        _ = col
    _comp(c, bk, out)

    # ---- roots legs
    lg = Canvas(W, H)
    for sgn, col, hi, shift in ((-1, K["b1"], K["b2"], -1), (1, K["b2"], K["b3"], 1)):
        bx = cx + sgn * 14 + (sway * 0.5 if sgn > 0 else 0)
        pts = [(bx, 96 + bob), (bx + sgn * (14 + 4 * g), 112), (bx + sgn * (26 + 5 * g), base - 4), (bx + sgn * (36 + 6 * g), base)]
        for j in range(3):
            w = 11 - j * 2.4
            _seg(lg, pts[j], pts[j + 1], w, w - 2.2, col, hi, K["b0"])
        # root toes
        tx, ty = pts[-1]
        lg.line([(tx, ty), (tx + sgn * 10, ty + 2)], col, 4)
        lg.line([(tx, ty), (tx - sgn * 3, ty + 3)], K["b1"], 3)
        lg.px(tx, ty, K["b4"])
        # moss patches
        for k in range(3):
            mx_ = pts[1][0] + sgn * (k * 4 + 2); my_ = pts[1][1] + k * 4
            lg.ellipse((mx_ - 3, my_ - 2, mx_ + 3, my_ + 2), K["l2"] if k % 2 else K["l1"])
            lg.px(mx_, my_ - 1, K["l3"])
    _comp(c, lg, out)

    # ---- back arm (root branch)
    ba = Canvas(W, H)
    s_l = (cx - 22, 68 + bob)
    if anim == "special" or phas:
        h_l = (s_l[0] - 32 - 8 * g, s_l[1] - 12 - 22 * g)
        e_l = (s_l[0] - 26, s_l[1] - 6 - 10 * g)
    elif anim == "attack" and i % 6 < 2:
        h_l = (s_l[0] - 26, s_l[1] - 18 - 8 * a); e_l = (s_l[0] - 22, s_l[1] - 4)
    elif anim == "attack":
        h_l = (s_l[0] - 30, s_l[1] + 20 + 9 * a); e_l = (s_l[0] - 24, s_l[1] + 2)
    else:
        h_l = (s_l[0] - 20 + sway * 0.5, s_l[1] + 34 + math.sin(t * math.tau + 1) * 2); e_l = (s_l[0] - 22, s_l[1] + 14)
    _seg(ba, s_l, e_l, 8, 6.5, K["b1"], K["b2"], K["b0"])
    _seg(ba, e_l, h_l, 6.5, 8.5, K["b1"], K["b2"], K["b0"])
    ba.ellipse((e_l[0] - 5, e_l[1] - 5, e_l[0] + 5, e_l[1] + 5), K["b2"]); ba.px(e_l[0], e_l[1], K["b4"])
    # twig fingers
    for k in range(3):
        ang = [2.3, 2.8, 3.4][k] + (0.3 * g if anim in ("special", "phase") else 0)
        ba.line([h_l, (h_l[0] + math.cos(ang) * 12, h_l[1] + math.sin(ang) * 12)], K["b2"], 3)
        ba.px(h_l[0] + math.cos(ang) * 13, h_l[1] + math.sin(ang) * 13, K["l4"])
    # leaves at shoulder
    ba.poly([(s_l[0] - 2, s_l[1] - 6), (s_l[0] - 14, s_l[1] - 14), (s_l[0] - 3, s_l[1])], K["l3"])
    ba.poly([(s_l[0] + 2, s_l[1] - 7), (s_l[0] - 2, s_l[1] - 20), (s_l[0] + 7, s_l[1] - 6)], K["l4"])
    _comp(c, ba, out)

    # ---- trunk body
    tr = Canvas(W, H)
    top_y = 44 + bob
    tr.poly([(cx - 22, 40 + bob), (cx + 20, 38 + bob), (cx + 24, 66 + bob), (cx + 17, 98 + bob * 0.5),
             (cx - 16, 98 + bob * 0.5), (cx - 25, 68 + bob)], K["b2"])
    tr.poly([(cx - 14, 42 + bob), (cx + 10, 40 + bob), (cx + 14, 66 + bob), (cx + 8, 94 + bob * 0.5),
             (cx - 6, 94 + bob * 0.5), (cx - 12, 66 + bob)], K["b3"])
    tr.poly([(cx + 2, 42 + bob), (cx + 12, 41 + bob), (cx + 15, 64 + bob), (cx + 9, 90 + bob * 0.5), (cx + 3, 76 + bob)], K["b4"])
    # bark furrows
    for k in range(7):
        yy = top_y + 8 + k * 6.4
        ox = (k % 3 - 1) * 4
        tr.line([(cx - 17 + ox * 0.4, yy), (cx - 11 + ox, yy + 3), (cx - 9 + ox, yy + 8)], K["b1"], 2)
        tr.line([(cx + 8 + ox * 0.6, yy + 1), (cx + 14 + ox * 0.3, yy + 4), (cx + 16 + ox * 0.2, yy + 9)], K["b1"], 2)
    # moss drapes
    for k in range(4):
        mx_ = cx - 22 + k * 12
        my_ = 48 + bob + (k % 2) * 5
        tr.ellipse((mx_ - 6, my_ - 3, mx_ + 6, my_ + 3), K["l2"])
        tr.line([(mx_ - 4, my_ - 2), (mx_, my_ - 4), (mx_ + 4, my_ - 2)], K["l3"], 2)
        tr.px(mx_ + 2, my_ - 1, K["l4"])
    # sacred face hollow
    fx_, fy_ = cx, 60 + bob
    tr.ellipse((fx_ - 15, fy_ - 16, fx_ + 15, fy_ + 13), K["b0"])
    tr.ellipse((fx_ - 12, fy_ - 13, fx_ + 12, fy_ + 10), (7, 12, 10, 255))
    tr.line([(fx_ - 14, fy_ - 8), (fx_ - 8, fy_ - 15), (fx_, fy_ - 17), (fx_ + 9, fy_ - 14), (fx_ + 14, fy_ - 7)], K["b4"], 2)
    # brow ridges
    tr.line([(fx_ - 12, fy_ - 5), (fx_ - 4, fy_ - 7), (fx_ - 1, fy_ - 4)], K["b3"], 3)
    tr.line([(fx_ + 1, fy_ - 4), (fx_ + 5, fy_ - 7), (fx_ + 12, fy_ - 4)], K["b3"], 3)
    # mouth crease
    tr.line([(fx_ - 6, fy_ + 6), (fx_, fy_ + 8), (fx_ + 6, fy_ + 6)], K["b2"], 2)
    # cracks glowing when energized
    if g > 0.05:
        for pts in ([(fx_ - 20, fy_ + 12), (fx_ - 13, fy_ + 16), (fx_ - 15, fy_ + 26), (fx_ - 8, fy_ + 32)],
                    [(fx_ + 21, fy_ + 8), (fx_ + 14, fy_ + 14), (fx_ + 18, fy_ + 22), (fx_ + 11, fy_ + 30)],
                    [(fx_ + 1, fy_ + 14), (fx_ - 3, fy_ + 21), (fx_ + 2, fy_ + 27)]):
            tr.line(pts, with_alpha(K["g2"], int(120 + 120 * g)), 2)
            tr.line(pts, with_alpha(K["g3"], int(70 + 130 * g)), 1)
    _comp(c, tr, out)
    # eyes
    for sgn, ex_ in ((-1, fx_ - 6), (1, fx_ + 6)):
        if death > 0.35:
            c.line([(ex_ - 3, fy_ - 2), (ex_ + 3, fy_ - 2)], K["b1"], 2)
            continue
        ey_ = fy_ - 2
        glow(c, ex_, ey_, 7 + 5 * g, K["g1"], 0.32 + 0.2 * g, 4, seed=int(ex_) + i)
        c.ellipse((ex_ - 3.2, ey_ - 2.6, ex_ + 3.2, ey_ + 2.2), K["g1"])
        c.ellipse((ex_ - 2, ey_ - 1.6, ex_ + 2, ey_ + 1.2), K["g2"])
        c.px(ex_ + sgn * 0.6, ey_ - 0.6, K["g3"])
    # mouth glow (opens on attack/special)
    if g > 0.3:
        glow(c, fx_, fy_ + 7, 6 + 6 * g, K["g2"], 0.4 * g, 4, seed=9)
        c.line([(fx_ - 5 - g * 2, fy_ + 7), (fx_, fy_ + 9 + g * 2), (fx_ + 5 + g * 2, fy_ + 7)], K["g3"], 2)

    # ---- heart-seed core in lower trunk (exposed in phase)
    core_x, core_y = fx_ + math.sin(t * math.tau) * 1.5, fy_ + 28
    if phas or anim == "special" or death > 0.05:
        _orb(c, core_x, core_y - 2, 8 + 4 * g, K["g1"], K["g2"], K["g3"], alpha=0.8, seed=21 + i, rays=8)
    else:
        c.poly([(core_x - 4, core_y - 4), (core_x + 4, core_y - 6), (core_x + 6, core_y + 2), (core_x, core_y + 6), (core_x - 6, core_y + 1)], K["g1"])
        c.ellipse((core_x - 2, core_y - 2, core_x + 3, core_y + 2), K["g2"])
        c.px(core_x, core_y - 1, K["g3"])
        glow(c, core_x, core_y, 12, K["g2"], 0.16, 3, seed=5)

    # ---- front arm (great bough club)
    fa = Canvas(W, H)
    s_r = (cx + 22, 68 + bob)
    if anim == "attack":
        if i % 6 == 0:
            h_r = (s_r[0] + 22, s_r[1] - 22); e_r = (s_r[0] + 18, s_r[1] - 6)
            cl_ang = -1.25
        elif i % 6 == 1:
            h_r = (s_r[0] + 28, s_r[1] - 28); e_r = (s_r[0] + 22, s_r[1] - 12)
            cl_ang = -1.7
        else:
            h_r = (s_r[0] + 30 + 6 * a, s_r[1] + 18 + 12 * a); e_r = (s_r[0] + 22, s_r[1] + 2 + 4 * a)
            cl_ang = lerp(-1.7, 1.05, min(1.0, a * 1.1))
    elif anim == "special" or phas:
        h_r = (s_r[0] + 18 + 4 * g, s_r[1] + 2 - 24 * g); e_r = (s_r[0] + 20, s_r[1] - 8 * g)
        cl_ang = -1.6 + math.sin(t * math.tau) * 0.1
    elif dmg:
        h_r = (s_r[0] + 16, s_r[1] + 22); e_r = (s_r[0] + 20, s_r[1] + 8); cl_ang = 1.35
    else:
        h_r = (s_r[0] + 14 + sway * 0.4, s_r[1] + 30 + math.sin(t * math.tau) * 1.5); e_r = (s_r[0] + 20, s_r[1] + 12)
        cl_ang = 1.3
    _seg(fa, s_r, e_r, 9.5, 8, K["b2"], K["b3"], K["b1"])
    _seg(fa, e_r, h_r, 8, 9.5, K["b2"], K["b3"], K["b1"])
    fa.ellipse((e_r[0] - 6, e_r[1] - 6, e_r[0] + 6, e_r[1] + 6), K["b3"]); fa.px(e_r[0], e_r[1], K["b5"])
    # club hand
    fa.ellipse((h_r[0] - 8, h_r[1] - 8, h_r[0] + 8, h_r[1] + 8), K["b3"])
    # giant bough hammer
    dx, dy = math.cos(cl_ang), math.sin(cl_ang)
    nx, ny = -dy, dx
    c0 = (h_r[0] - dx * 8, h_r[1] - dy * 8)
    c1 = (h_r[0] + dx * 34, h_r[1] + dy * 34)
    _seg(fa, c0, c1, 5, 12, K["b1"], K["b3"], K["b0"])
    # knots & root spikes at head of club
    for k in range(3):
        q = lerp(c0, c1, 0.5 + k * 0.22)
        for sgn in (-1, 1):
            fa.poly([(q[0] + nx * sgn * 7, q[1] + ny * sgn * 7), (q[0] + nx * sgn * 16 - dx * 4, q[1] + ny * sgn * 16 - dy * 4), (q[0] + nx * sgn * 9 + dx * 5, q[1] + ny * sgn * 9 + dy * 5)], K["b2"] if sgn > 0 else K["b1"])
            fa.px(q[0] + nx * sgn * 15 - dx * 4, q[1] + ny * sgn * 15 - dy * 4, K["g2"] if g > 0.3 else K["b4"])
    fa.ellipse((c1[0] - 10, c1[1] - 10, c1[0] + 10, c1[1] + 10), K["b2"])
    fa.ellipse((c1[0] - 6, c1[1] - 8, c1[0] + 5, c1[1] - 1), K["b3"])
    fa.px(c1[0], c1[1], K["b4"]); fa.line([(c1[0] - 6, c1[1] + 3), (c1[0] + 6, c1[1] + 5)], K["b1"], 2)
    # glowing amber knots in club
    for k in range(3):
        q = lerp(c0, c1, 0.25 + k * 0.26)
        fa.px(q[0], q[1], K["g2"])
        if g > 0.4:
            glow(fa, q[0], q[1], 5, K["g2"], 0.35, 3, seed=k + i)
            fa.px(q[0], q[1], K["g3"])
    # moss and leaves on shoulder
    fa.ellipse((s_r[0] - 5, s_r[1] - 9, s_r[0] + 8, s_r[1] - 2), K["l2"])
    fa.poly([(s_r[0] - 3, s_r[1] - 8), (s_r[0] - 10, s_r[1] - 19), (s_r[0] + 2, s_r[1] - 9)], K["l4"])
    fa.poly([(s_r[0] + 1, s_r[1] - 8), (s_r[0] + 8, s_r[1] - 20), (s_r[0] + 9, s_r[1] - 6)], K["l3"])
    _comp(c, fa, out)

    # attack ground impact
    if anim == "attack" and i % 6 >= 4:
        imp_x, imp_y = 112 if i % 6 == 4 else 118, 132
        s = 1.0 if i % 6 == 4 else 0.6
        glow(c, imp_x, imp_y - 4, 14 * s, K["g2"], 0.42 * s, 4, seed=7 + i)
        for k in range(7):
            ang = -2.6 + k * 0.5
            c.line([(imp_x, imp_y), (imp_x + math.cos(ang) * 22 * s, imp_y + math.sin(ang) * 22 * s)], K["g2"] if k % 2 else K["g3"], 2)
        for k in range(5):
            c.px(imp_x - 18 + k * 9, imp_y - 2 + (k % 2), K["b3"])
            c.px(imp_x - 16 + k * 8, imp_y - 5 - (k % 2) * 2, K["l3"])

    # ---- crown canopy (branches, leaves, blossoms)
    cn = Canvas(W, H)
    ccx, ccy = cx, 30 + bob * 0.7
    # branches reaching out
    for sgn in (-1, 1):
        for k, (ang, ln) in enumerate([(-0.35, 36), (0.05, 42), (0.42, 32)]):
            p0 = (cx + sgn * 10, 40 + bob)
            p1 = (cx + sgn * (16 + ln * 0.5), ccy - 4 + ang * 10)
            p2 = (cx + sgn * (10 + ln), ccy - 10 + ang * 26)
            cn.line([p0, p1, p2], K["b1"], 6 if k == 1 else 4)
            cn.line([p0, p1, p2], K["b3"], 1)
    _comp(c, cn, out)
    fl = Canvas(W, H)
    # leaf clusters â€” big overflowing crown
    import random as _r
    rr = _r.Random(77)
    blobs = [(-36, -2, 17, 11), (-22, -14, 20, 12), (0, -20, 24, 13), (22, -14, 20, 12), (36, -2, 17, 11),
             (-12, 2, 20, 10), (14, 2, 21, 10), (0, -4, 26, 14), (-28, 6, 12, 8), (29, 6, 12, 8)]
    for bi, (ox, oy, rx, ry) in enumerate(blobs):
        bx, by = ccx + ox, ccy + oy
        col = [K["l1"], K["l2"], K["l2"], K["l3"]][bi % 4]
        fl.ellipse((bx - rx, by - ry, bx + rx, by + ry), col)
        fl.ellipse((bx - rx * 0.7, by - ry * 0.9, bx + rx * 0.3, by - ry * 0.1), K["l2"] if bi % 2 else K["l3"])
    # leafy texture & highlights
    for k in range(46):
        lx = ccx + rr.randint(-44, 44)
        ly = ccy + rr.randint(-26, 12)
        if abs(lx - ccx) > 46 or ly > ccy + 6 + (1 - abs(lx - ccx) / 46) * 10:
            continue
        col = rr.choice([K["l3"], K["l4"], K["l2"], K["l1"]])
        d = rr.choice([-1, 1])
        fl.poly([(lx - 4, ly + 2), (lx, ly - 4), (lx + 4 + d, ly + 2)], col)
        if col in (K["l4"],):
            fl.px(lx, ly - 2, K["l5"])
    # blossoms (bloom more with g)
    nbloom = 5 + int(g * 9) + (4 if phas else 0)
    for k in range(nbloom):
        bx = ccx + rr.randint(-40, 40)
        by = ccy + rr.randint(-22, 8)
        if k < 6:
            bx, by = ccx + [-34, -20, -6, 8, 22, 36][k] + rr.randint(-3, 3), ccy + [-6, -12, -16, -14, -10, -5][k]
        col = [K["g1"], K["g2"], (235, 240, 255, 255)][k % 3]
        for p in range(5):
            ang = p / 5 * math.tau + k
            fl.ellipse((bx + math.cos(ang) * 3.2 - 2.2, by + math.sin(ang) * 3.2 - 2.2, bx + math.cos(ang) * 3.2 + 2.2, by + math.sin(ang) * 3.2 + 2.2), col)
        fl.px(bx, by, K["g3"])
    _comp(c, fl, out, 2)
    for k in range(5 + int(g * 4)):
        bx = ccx + [-34, -20, -6, 8, 22, 36, -12, 14, 0][k % 9] + math.sin(t * math.tau + k) * 2
        by = ccy + [-6, -12, -16, -14, -10, -5, -8, -6, -19][k % 9] * 1.0
        glow(c, bx, by, 6, K["g2"], 0.25 + 0.15 * g, 3, seed=k + 3)

    # ---- special: spore storm
    if anim == "special" and sp > 0.25:
        import random as _r2
        r2 = _r2.Random(i * 13 + 5)
        for k in range(26):
            ang = k / 26 * math.tau + sp * 1.5
            rad = 26 + sp * 46 + (k % 4) * 6
            sx, sy = 72 + math.cos(ang) * rad, 64 + math.sin(ang) * rad * 0.68 + 10
            if 4 <= sx < 140 and 4 <= sy < 140:
                if k % 3 == 0:
                    star4(c, int(sx), int(sy), 3, K["g3"], K["g2"], 245)
                else:
                    c.ellipse((sx - 2.6, sy - 2.6, sx + 2.6, sy + 2.6), K["g2"] if k % 2 else K["g1"])
                    c.px(sx, sy - 1, K["g3"])
                    c.px(sx - 4, sy + 2, K["l4"])
        glow(c, 72, 64, 52, K["g2"], 0.16 * sp, 4, seed=i)
    if phas:
        _ring(c, 72, 62, 40 + (i % 6) * 4, 26 + (i % 6) * 3, K["g2"], K["g3"], 2, i * 0.3, 2, gap_every=5)
        glow(c, 72, 62, 46, K["g2"], 0.12 + 0.08 * (i == 3), 4, seed=i)
        if i == 3:
            arr = c.arr().astype(np.float32)
            m = arr[..., 3] > 0
            arr[m, :3] = arr[m, :3] * 0.35 + 255 * 0.65
            c.set_arr(np.clip(arr, 0, 255).astype(np.uint8))
            for k in range(14):
                ang = k / 14 * math.tau
                c.line([(72 + math.cos(ang) * 16, 68 + math.sin(ang) * 16), (72 + math.cos(ang) * 70, 68 + math.sin(ang) * 70)], K["g3"], 2)
    if death:
        c.img = _defeat_fx(c, death, K, seed=23, col=K["g2"], hi=K["g3"])
    return c


# ===========================================================================
# 3. IRON DEVOURER â€” Burning Depths
# ===========================================================================
def draw_iron_devourer(anim, i, n):
    t, a, sp, phas, death, dmg = _anim_params(anim, i, n)
    K = dict(i0=D["IRON0"], i1=D["IRON1"], i2=D["IRON2"], i3=D["IRON3"], i4=D["IRON4"], i5=D["IRON5"],
             r0=D["ROCK0"], r1=D["ROCK1"], r2=D["ROCK2"], r3=D["ROCK3"],
             l0=D["LAVA0"], l1=D["LAVA1"], l2=D["LAVA2"], l3=D["LAVA3"], l4=D["LAVA4"], l5=D["LAVA5"],
             g0=D["GOLD0"], g1=D["GOLD1"], g2=D["GOLD2"], ash0=D["ASH0"], ash1=D["ASH1"], ash2=D["ASH2"], out=D["OUT"])
    out = K["out"]
    c = Canvas(W, H)
    g = max(a, sp, 1.0 if phas else 0.0)
    bob = math.sin(t * math.tau) * 1.4 if anim == "idle" else 0.0
    lunge = 0.0
    jaw = 0.1
    arm_ang = 0.9
    if anim == "move":
        bob = -abs(math.sin(t * math.tau * 2)) * 2.0
        lunge = 3.0 + math.sin(t * math.tau) * 3.0
        jaw = 0.16
    elif anim == "attack":
        lunge = [(-4.0), (-2.0), 10.0, 12.0, 5.0, 1.0][i % 6]
        jaw = 0.15 + 0.55 * a
        arm_ang = [1.9, 1.7, 0.2, 0.45, 0.8, 0.9][i % 6]
        bob = -2.0 * math.sin(a * math.pi)
    elif anim == "special":
        lunge = -4.0 * sp
        jaw = 0.35 + 0.55 * sp
        arm_ang = 1.8 - 1.2 * sp
        bob = -4.0 * sp
    elif dmg:
        lunge = -5.0; bob = 2.5; jaw = 0.3; arm_ang = 1.4
    elif phas:
        lunge = -3.0 + (i % 6) * 0.6
        jaw = 0.75; bob = -3.0 * math.sin(min(1, (i + 1) / 3.5) * math.pi) + 2.0
    elif death:
        lunge = death * 4.0; bob = death * 14.0; jaw = 0.35 + death * 0.35; arm_ang = 1.2 + death * 0.8
    bx = 66 + lunge
    by = 96 + bob + (death * 6)

    # ---- chimneys & smoke behind body
    ch = Canvas(W, H)
    for sx_, sy_, hh in ((bx - 24, by - 22, 26), (bx - 8, by - 26, 20)):
        ch.rect((sx_ - 6, sy_ - hh, sx_ + 6, sy_ + 6), K["i1"])
        ch.rect((sx_ - 5, sy_ - hh, sx_ - 1, sy_ + 4), K["i3"])
        ch.rect((sx_ - 8, sy_ - hh - 5, sx_ + 8, sy_ - hh + 1), K["i2"])
        ch.line([(sx_ - 7, sy_ - hh - 4), (sx_ + 7, sy_ - hh - 4)], K["i4"], 2)
        ch.rect((sx_ - 4, sy_ - hh + 6, sx_ + 4, sy_ - hh + 9), K["g1"])
        ch.line([(sx_ - 5, sy_ - hh + 16), (sx_ + 5, sy_ - hh + 16)], K["i0"], 2)
    _comp(c, ch, out)
    # smoke puffs
    for k in range(7):
        ph = (t * 0.6 + k * 0.17 + i * 0.05) % 1.0
        sx_ = bx - 24 + math.sin(ph * 9 + k) * 8 - ph * 6
        sy_ = by - 28 - 22 - ph * 32
        rad = 4 + ph * 9
        col = with_alpha(K["ash2"] if k % 2 else K["ash1"], int(190 * (1 - ph)))
        c.ellipse((sx_ - rad, sy_ - rad * 0.8, sx_ + rad, sy_ + rad * 0.8), col)
        c.ellipse((sx_ - rad * 0.6, sy_ - rad * 0.7, sx_ + rad * 0.2, sy_ - rad * 0.1), with_alpha(K["i3"], int(120 * (1 - ph))))
    if g > 0.5 or phas:
        for k in range(5):
            ph = (t + k * 0.2 + i * 0.1) % 1.0
            sx_ = bx - 24 + math.sin(ph * 7 + k) * 6; sy_ = by - 32 - ph * 30
            c.ellipse((sx_ - 3, sy_ - 3, sx_ + 3, sy_ + 3), with_alpha(K["l2"], int(200 * (1 - ph))))
            c.px(sx_, sy_, K["l4"])

    # ---- legs (iron stilt struts)
    lg = Canvas(W, H)
    fd = 1.0 if anim == "move" else 0.0
    for k, (ox, col, hi) in enumerate([(-30, K["i1"], K["i2"]), (-14, K["i2"], K["i3"]), (22, K["i1"], K["i2"]), (38, K["i2"], K["i3"])]):
        phase = (k % 2) * math.pi + (math.pi if k >= 2 else 0)
        sw = math.sin(t * math.tau * 2 + phase) * 6.0 * fd
        hipx = bx + ox
        knee = (hipx - 4 + sw * 0.4, by + 14)
        foot = (hipx - 2 + sw, 131)
        _seg(lg, (hipx, by + 8), knee, 6, 5, col, hi, K["i0"])
        _seg(lg, knee, foot, 5, 3.5, col, hi, K["i0"])
        lg.ellipse((knee[0] - 5, knee[1] - 5, knee[0] + 5, knee[1] + 5), K["i2"])
        lg.ellipse((knee[0] - 2, knee[1] - 2, knee[0] + 2, knee[1] + 2), K["i4"])
        # claw foot
        lg.poly([(foot[0] - 6, foot[1] - 3), (foot[0] + 6, foot[1] - 3), (foot[0] + 11, foot[1] + 3), (foot[0] - 2, foot[1] + 3)], K["i1"])
        lg.line([(foot[0] - 5, foot[1] - 2), (foot[0] + 5, foot[1] - 2)], K["i3"], 1)
        lg.line([(foot[0] + 3, foot[1]), (foot[0] + 10, foot[1] + 2)], K["i4"], 1)
    _comp(c, lg, out)

    # ---- rear gear & boiler body
    tr = Canvas(W, H)
    tr.ellipse((bx - 46, by - 26, bx + 42, by + 24), K["i1"])
    tr.ellipse((bx - 44, by - 26, bx + 34, by - 2), K["i2"])
    tr.ellipse((bx - 38, by - 23, bx + 22, by - 10), K["i3"])
    tr.ellipse((bx - 44, by - 24, bx + 38, by + 22), (0, 0, 0, 0))  # no-op keep silhouette
    # armored belly bands
    for k in range(3):
        yy = by + 4 + k * 6
        tr.line([(bx - 40 + k * 3, yy), (bx + 30 - k * 2, yy + 1)], K["i0"], 3)
        tr.line([(bx - 38 + k * 3, yy - 1), (bx + 28 - k * 2, yy)], K["i4"], 1)
    # rivets
    for k in range(9):
        ang = 3.4 + k * 0.32
        rx_ = bx - 4 + math.cos(ang) * 40; ry_ = by + math.sin(ang) * 22
        tr.ellipse((rx_ - 1.6, ry_ - 1.6, rx_ + 1.6, ry_ + 1.6), K["i4"])
        tr.px(rx_ - 0.5, ry_ - 0.8, K["i5"])
    # furnace grate on flank
    gx_, gy_ = bx - 10, by - 4
    tr.ellipse((gx_ - 15, gy_ - 14, gx_ + 15, gy_ + 14), K["i0"])
    tr.ellipse((gx_ - 12, gy_ - 11, gx_ + 12, gy_ + 11), K["g0"])
    tr.ellipse((gx_ - 10, gy_ - 9, gx_ + 10, gy_ + 9), K["l1"])
    tr.ellipse((gx_ - 7, gy_ - 6, gx_ + 7, gy_ + 6), K["l2"])
    tr.ellipse((gx_ - 3.5, gy_ - 3, gx_ + 3.5, gy_ + 3), K["l4"])
    for k in range(4):
        tr.line([(gx_ - 9 + k * 6, gy_ - 10), (gx_ - 9 + k * 6, gy_ + 10)], K["i1"], 2)
        tr.line([(gx_ - 10, gy_ - 5 + k * 3.4), (gx_ + 10, gy_ - 5 + k * 3.4)], K["i1"], 1)
    if phas:
        tr.ellipse((gx_ - 12, gy_ - 11, gx_ + 12, gy_ + 11), K["l2"])
        tr.ellipse((gx_ - 8, gy_ - 7, gx_ + 8, gy_ + 7), K["l4"])
        tr.ellipse((gx_ - 4, gy_ - 3, gx_ + 4, gy_ + 4), K["l5"])
        # blown-off plate shards flying
        for k in range(6):
            ang = k / 6 * math.tau + i * 0.4
            rr = 44 + (i % 6) * 5
            px_, py_ = bx - 10 + math.cos(ang) * rr, by - 6 + math.sin(ang) * rr * 0.8
            if 0 <= px_ < 140 and 0 <= py_ < 140:
                tr.poly([(px_ - 5, py_ - 2), (px_ + 4, py_ - 5), (px_ + 6, py_ + 2), (px_ - 2, py_ + 5)], K["i2"])
                tr.line([(px_ - 4, py_ - 2), (px_ + 3, py_ - 4)], K["i4"], 1)
    _comp(c, tr, out)
    # gear on rear (drawn atop body)
    gr = Canvas(W, H)
    gcx, gcy = bx - 36, by - 8
    rotg = t * math.tau * 1.5 + (i * 0.5)
    for k in range(10):
        ang = k / 10 * math.tau + rotg
        gr.line([(gcx + math.cos(ang) * 8, gcy + math.sin(ang) * 8), (gcx + math.cos(ang) * 13, gcy + math.sin(ang) * 13)], K["i2"], 4)
        gr.px(gcx + math.cos(ang) * 13, gcy + math.sin(ang) * 13, K["i4"])
    gr.ellipse((gcx - 9, gcy - 9, gcx + 9, gcy + 9), K["i2"])
    gr.ellipse((gcx - 6, gcy - 6, gcx + 6, gcy + 6), K["g1"])
    gr.ellipse((gcx - 3, gcy - 3, gcx + 3, gcy + 3), K["i0"])
    for k in range(4):
        ang = k / 4 * math.tau + rotg * 0.7
        gr.line([(gcx, gcy), (gcx + math.cos(ang) * 8, gcy + math.sin(ang) * 8)], K["i1"], 2)
    _comp(c, gr, out, 1)
    glow(c, gx_, gy_, 24 + 6 * g, K["l2"], 0.2 + 0.1 * g, 4, seed=3 + i)
    # inner core glare in phase
    if phas:
        _orb(c, gx_, gy_, 6 + 2 * math.sin(i * 1.3), K["l2"], K["l3"], K["l5"], 1.0, seed=i + 4, rays=8 + i)

    # ---- chains hanging from flank
    chn = Canvas(W, H)
    for k, ox in enumerate((-30, 26)):
        x0 = bx + ox
        sw = math.sin(t * math.tau + k * 1.4) * (3.0 + a * 4.0)
        prev = (x0, by + 12)
        for j in range(6):
            nxt = (x0 + sw * (j / 5) + (2 if j % 2 else -2), by + 18 + j * 5.2)
            chn.line([prev, nxt], K["i2"], 2)
            chn.px(nxt[0], nxt[1], K["i4"])
            prev = nxt
    _comp(c, chn, out, 1)

    # ---- head: upper skull and articulated lower jaw
    hd = Canvas(W, H)
    jaw_open = jaw
    hinge = (bx + 38, by + 4)
    # mouth interior / glow
    if jaw_open > 0.12:
        glow(c, hinge[0] + 12, hinge[1] + 6 + jaw_open * 6, 18 + 10 * g, K["l2"], 0.35 + 0.2 * g, 5, seed=5 + i)
        c.poly([hinge, (hinge[0] + 26, hinge[1] + 2), (hinge[0] + 24, hinge[1] + 10 + jaw_open * 16), (hinge[0] + 4, hinge[1] + 8 + jaw_open * 10)], K["l1"])
        c.poly([(hinge[0] + 6, hinge[1] + 4), (hinge[0] + 22, hinge[1] + 5), (hinge[0] + 18, hinge[1] + 9 + jaw_open * 12), (hinge[0] + 8, hinge[1] + 8 + jaw_open * 8)], K["l2"])
        c.poly([(hinge[0] + 10, hinge[1] + 6), (hinge[0] + 18, hinge[1] + 7), (hinge[0] + 15, hinge[1] + 9 + jaw_open * 7)], K["l4"])
    # upper skull
    up = [(bx + 26, by - 22), (bx + 48, by - 22), (bx + 60, by - 14), (bx + 66, by - 4), (bx + 64, by + 4), (bx + 44, by + 5), (bx + 26, by + 6)]
    hd.poly(up, K["i2"])
    hd.poly([(bx + 28, by - 21), (bx + 47, by - 21), (bx + 58, by - 13), (bx + 50, by - 9), (bx + 30, by - 10)], K["i3"])
    hd.line([(bx + 30, by - 20), (bx + 46, by - 20), (bx + 57, by - 13)], K["i5"], 2)
    hd.line([(bx + 28, by + 4), (bx + 62, by + 2)], K["i0"], 2)
    # horn plates
    hd.poly([(bx + 34, by - 22), (bx + 26, by - 38), (bx + 42, by - 22)], K["i1"])
    hd.poly([(bx + 44, by - 22), (bx + 46, by - 40), (bx + 54, by - 18)], K["i2"])
    hd.line([(bx + 28, by - 36), (bx + 35, by - 24)], K["i4"], 1)
    hd.px(bx + 46, by - 39, K["g2"])
    # eyes: furnace slits
    hd.poly([(bx + 42, by - 14), (bx + 54, by - 12), (bx + 52, by - 5), (bx + 42, by - 7)], K["i0"])
    glow(c, bx + 48, by - 10, 9 + 4 * g, K["l3"], 0.3 + 0.2 * g, 4, seed=8 + i)
    hd.poly([(bx + 44, by - 12), (bx + 52, by - 11), (bx + 51, by - 7), (bx + 44, by - 8)], K["l3"])
    hd.poly([(bx + 46, by - 11), (bx + 50, by - 10.4), (bx + 49.5, by - 8.4), (bx + 46.5, by - 9)], K["l5"])
    # rivets along upper snout
    for k in range(4):
        hd.px(bx + 34 + k * 7, by - 4 + (k % 2), K["i4"])
    # upper teeth (iron fangs)
    for k in range(5):
        tx_ = bx + 42 + k * 5.4
        th = 7 if k % 2 == 0 else 5
        hd.poly([(tx_ - 2.6, by + 3), (tx_ + 2.6, by + 3), (tx_ + 0.6, by + 3 + th)], K["i4"])
        hd.line([(tx_ - 2, by + 4), (tx_ + 0.4, by + 2 + th)], K["i5"], 1)
        hd.px(tx_ + 0.6, by + 3 + th, K["l4"] if g > 0.4 else K["i5"])
    # lower jaw rotated about hinge
    jo = jaw_open
    def J(dx, dy):
        # dx forward, dy positive = down
        return (hinge[0] + math.cos(jo) * dx + math.sin(jo) * dy * 0.3, hinge[1] + math.sin(jo) * dx * 1.0 + dy + math.sin(jo) * dx * 0.2)
    low = [J(-4, -2), J(8, -3), J(26, -1), J(30, 4), J(26, 10), J(10, 11), J(-2, 8)]
    hd.poly(low, K["i1"])
    hd.poly([J(0, 2), J(24, 3), J(23, 8), J(4, 7)], K["i2"])
    hd.line([J(2, 1), J(24, 1)], K["i4"], 1)
    hd.line([J(2, 8), J(12, 9), J(24, 8)], K["i0"], 2)
    # lower teeth
    for k in range(4):
        dx_ = 6 + k * 5.4
        p0 = J(dx_ - 2.4, 0); p1 = J(dx_ + 2.4, 0); p2 = J(dx_ + 0.4, -6.5)
        hd.poly([p0, p1, p2], K["i3"])
        hd.line([p0, p2], K["i5"], 1)
    # hinge pin
    hd.ellipse((hinge[0] - 4, hinge[1] - 2, hinge[0] + 4, hinge[1] + 6), K["i2"])
    hd.ellipse((hinge[0] - 2, hinge[1], hinge[0] + 2, hinge[1] + 4), K["g1"])
    _comp(c, hd, out)
    # re-apply eye glow & tooth glow (above outline)
    if death < 0.5:
        glow(c, bx + 48, by - 10, 9 + 5 * g, K["l3"], 0.3 + 0.18 * g, 4, seed=9 + i)
        c.poly([(bx + 44, by - 12), (bx + 52, by - 11), (bx + 51, by - 7), (bx + 44, by - 8)], K["l3"])
        c.poly([(bx + 46, by - 11), (bx + 50, by - 10.4), (bx + 49.5, by - 8.4), (bx + 46.5, by - 9)], K["l5"])

    # ---- front mechanical arm with piston claw
    fa = Canvas(W, H)
    s_r = (bx + 26, by - 4)
    dxa, dya = math.cos(arm_ang), math.sin(arm_ang)
    e_r = (s_r[0] + dxa * 22, s_r[1] + dya * 18 - 4)
    h_r = (e_r[0] + dxa * 20 + 4, e_r[1] + dya * 20 + 2)
    _seg(fa, s_r, e_r, 9, 7.5, K["i2"], K["i3"], K["i0"])
    _seg(fa, e_r, h_r, 7.5, 8.5, K["i2"], K["i3"], K["i0"])
    fa.ellipse((e_r[0] - 6, e_r[1] - 6, e_r[0] + 6, e_r[1] + 6), K["i1"])
    fa.ellipse((e_r[0] - 3, e_r[1] - 3, e_r[0] + 3, e_r[1] + 3), K["g1"]); fa.px(e_r[0], e_r[1], K["i4"])
    # piston rod
    nx, ny = -dya, dxa
    fa.line([(e_r[0] + nx * 4, e_r[1] + ny * 4), (h_r[0] + nx * 4, h_r[1] + ny * 4)], K["i4"], 2)
    fa.ellipse((h_r[0] - 9, h_r[1] - 9, h_r[0] + 9, h_r[1] + 9), K["i2"])
    fa.ellipse((h_r[0] - 6, h_r[1] - 7, h_r[0] + 4, h_r[1] - 1), K["i3"])
    # three claws
    for k, off in enumerate((-0.55, 0.0, 0.55)):
        aa = arm_ang + off + (0.35 * (sp if anim == "special" else 0))
        tip = (h_r[0] + math.cos(aa) * 17, h_r[1] + math.sin(aa) * 17)
        fa.poly([(h_r[0] + nx * (6 if k == 2 else -2), h_r[1] + ny * (6 if k == 2 else -2)),
                 tip,
                 (h_r[0] - nx * (6 if k == 0 else 2) + math.cos(aa) * 5, h_r[1] - ny * (6 if k == 0 else 2) + math.sin(aa) * 5)], K["i2"] if k != 1 else K["i4"])
        fa.line([(h_r[0], h_r[1]), tip], K["i5"], 1)
        fa.px(tip[0], tip[1], K["g2"] if g > 0.5 else K["i4"])
    _comp(c, fa, out)
    # glowing seams on arm when energized
    if g > 0.4:
        glow(c, h_r[0], h_r[1], 12, K["l2"], 0.25 * g, 3, seed=14)

    # ---- attack/special fire effects
    if anim == "attack" and i % 6 in (2, 3, 4):
        mx_, my_ = hinge[0] + 12, hinge[1] + 6
        import random as _r
        rr = _r.Random(i * 7 + 3)
        for k in range(18):
            fx_ = mx_ + rr.randint(0, 26) + (i % 6 - 3) * 5
            fy_ = my_ + rr.randint(-10, 14)
            rad = rr.randint(2, 6)
            if fx_ < 142:
                c.ellipse((fx_ - rad, fy_ - rad, fx_ + rad, fy_ + rad), [K["l1"], K["l2"], K["l3"]][k % 3])
                c.ellipse((fx_ - rad * 0.5, fy_ - rad * 0.5, fx_ + rad * 0.5, fy_ + rad * 0.5), K["l4"])
        star4(c, int(mx_ + 16), int(my_ + 4), 7, K["l5"], K["l4"], 250)
        glow(c, mx_ + 18, my_ + 2, 30, K["l2"], 0.3, 4, seed=i + 2)
    if anim == "attack" and i % 6 == 2:
        # claw shock line downward
        glow(c, h_r[0], 126, 16, K["l3"], 0.4, 4, seed=7)
        for k in range(6):
            c.line([(h_r[0] - 14 + k * 5, 128), (h_r[0] - 18 + k * 7, 118 + (k % 2) * 6)], K["l3"] if k % 2 else K["l4"], 2)
    if anim == "special" and sp > 0.45:
        import random as _r2
        r2 = _r2.Random(i * 11 + 1)
        for k in range(12):
            ang = -0.9 + r2.random() * 1.8
            rad = 34 + sp * 42 + r2.random() * 10
            fx_ = hinge[0] + math.cos(ang) * rad
            fy_ = hinge[1] + 4 + math.sin(ang) * rad
            if 6 <= fx_ < 139 and 6 <= fy_ < 139:
                glow(c, fx_, fy_, 7, K["l2"], 0.42, 3, seed=k)
                c.ellipse((fx_ - 3.4, fy_ - 3.4, fx_ + 3.4, fy_ + 3.4), K["l3"])
                c.ellipse((fx_ - 1.6, fy_ - 1.6, fx_ + 1.6, fy_ + 1.6), K["l5"])
                c.px(fx_ - 3, fy_ + 2 - (k % 3), K["l2"])
        _ring(c, 72, 112, 46 + 12 * sp, 14 + 5 * sp, K["l3"], K["l5"], 2, sp * 2, 2, gap_every=5)
        glow(c, 100, 104, 34, K["l2"], 0.2 * sp, 4, seed=i)
    if phas:
        _ring(c, 72, 96, 48 + (i % 6) * 4, 40 + (i % 6) * 3, K["l3"], K["l5"], 2, i * 0.5, 2, gap_every=6)
        glow(c, gx_, gy_, 52, K["l2"], 0.18 + 0.08 * (i == 3), 5, seed=i + 6)
        if i == 3:
            arr = c.arr().astype(np.float32)
            m = arr[..., 3] > 0
            arr[m, :3] = arr[m, :3] * 0.3 + 255 * 0.7
            c.set_arr(np.clip(arr, 0, 255).astype(np.uint8))
            for k in range(14):
                ang = k / 14 * math.tau
                c.line([(72 + math.cos(ang) * 18, 92 + math.sin(ang) * 18), (72 + math.cos(ang) * 72, 92 + math.sin(ang) * 72)], K["l5"], 2)
    if death:
        c.img = _defeat_fx(c, death, K, seed=37, col=K["l3"], hi=K["l5"])
    return c


# ===========================================================================
# 4. FROST WIDOW â€” Frozen Era
# ===========================================================================
def draw_frost_widow(anim, i, n):
    t, a, sp, phas, death, dmg = _anim_params(anim, i, n)
    K = dict(i0=FR["ICE0"], i1=FR["ICE1"], i2=FR["ICE2"], i3=FR["ICE3"], i4=FR["ICE4"], i5=FR["ICE5"],
             s0=FR["STONE0"], s1=FR["STONE1"], s2=FR["STONE2"], s3=FR["STONE3"], s4=FR["STONE4"],
             si0=FR["SILVER0"], si1=FR["SILVER1"], si2=FR["SILVER2"],
             c0=FR["CRYSTAL0"], c1=FR["CRYSTAL1"], c2=FR["CRYSTAL2"], c3=FR["CRYSTAL3"],
             v0=FR["VIOLET0"], v1=FR["VIOLET1"], v2=FR["VIOLET2"], au1=FR["AURORA1"], au2=FR["AURORA2"], au3=FR["AURORA3"], out=FR["OUT"])
    out = K["out"]
    c = Canvas(W, H)
    g = max(a, sp, 1.0 if phas else 0.0)
    bob = math.sin(t * math.tau) * 2.0 if anim == "idle" else 0.0
    sway = math.sin(t * math.tau + 0.6) * 2.0 if anim == "idle" else 0.0
    skitter = 0.0
    if anim == "move":
        bob = math.sin(t * math.tau * 2) * 2.2; sway = math.sin(t * math.tau) * 3.0; skitter = 1.0
    if anim == "attack":
        bob = -3.0 * math.sin(a * math.pi); sway = a * 5.0
    if anim == "special":
        bob = -6.0 * sp; sway = math.sin(t * math.tau * 2) * 2.0
    if dmg:
        bob = 3.0; sway = -6.0
    if phas:
        sway = math.sin(t * math.tau) * 3.0 + (i - 2.5) * 1.2; bob = -3.0 * math.sin(min(1, (i + 1) / 3.5) * math.pi)
    if death:
        sway = death * 10.0; bob = death * 22.0
    cx = 74 + sway * 0.4 + a * 3
    drop = death * 22.0

    # ---- far-side legs (behind body)
    legs = Canvas(W, H)
    anchors = [(cx - 12, 86 + bob * 0.4), (cx - 14, 92 + bob * 0.4), (cx - 10, 98 + bob * 0.4), (cx - 2, 102 + bob * 0.4)]
    knees_l = [(36, 44), (18, 62), (10, 88), (20, 112)]
    feet_l = [(16, 130), (4, 128), (6, 131), (22, 131)]
    # far legs shifted for depth, colored darker
    for k in range(4):
        ax, ay = anchors[k]
        kx, ky = knees_l[k][0] + 8, knees_l[k][1] - 6 + math.sin(t * math.tau + k) * 2.0 * (1 + skitter * 1.6) + bob * 0.3
        fx_, fy_ = feet_l[k][0] + 10, min(132, feet_l[k][1] - 1 + bob * 0.2 + drop * 0.5)
        _seg(legs, (ax, ay), (kx, ky), 4.0, 3.0, K["i1"], K["i2"], K["c0"])
        _seg(legs, (kx, ky), (fx_, fy_), 3.0, 1.2, K["i1"], K["i3"], K["c0"])
        legs.ellipse((kx - 3, ky - 3, kx + 3, ky + 3), K["i3"]); legs.px(kx, ky, K["i5"])
    for k in range(4):
        ax, ay = 2 * cx - anchors[k][0], anchors[k][1]
        kx, ky = 144 - knees_l[k][0] - 8, knees_l[k][1] - 6 + math.sin(t * math.tau + k + 2.4) * 2.0 * (1 + skitter * 1.6) + bob * 0.3
        fx_, fy_ = 144 - feet_l[k][0] - 10, min(132, feet_l[k][1] - 1 + bob * 0.2 + drop * 0.5)
        _seg(legs, (ax, ay), (kx, ky), 4.0, 3.0, K["i1"], K["i2"], K["c0"])
        _seg(legs, (kx, ky), (fx_, fy_), 3.0, 1.2, K["i1"], K["i3"], K["c0"])
        legs.ellipse((kx - 3, ky - 3, kx + 3, ky + 3), K["i3"]); legs.px(kx, ky, K["i5"])
    _comp(c, legs, out, 2)

    # ---- abdomen (great frozen egg-sac) behind thorax
    ab = Canvas(W, H)
    acx, acy = cx - 16, 102 + bob * 0.6 + drop
    if not phas:
        ab.poly([(acx - 26, acy + 2), (acx - 16, acy - 20), (acx + 4, acy - 26), (acx + 22, acy - 14), (acx + 26, acy + 6),
                 (acx + 14, acy + 22), (acx - 8, acy + 26), (acx - 22, acy + 16)], K["c0"])
        ab.poly([(acx - 20, acy - 2), (acx - 12, acy - 18), (acx + 4, acy - 23), (acx + 16, acy - 12), (acx + 6, acy - 2), (acx - 8, acy + 4)], K["i1"])
        ab.poly([(acx - 12, acy - 16), (acx + 2, acy - 22), (acx + 12, acy - 13), (acx + 2, acy - 8), (acx - 8, acy - 8)], K["i2"])
        ab.line([(acx - 20, acy - 2), (acx - 10, acy + 8), (acx - 12, acy + 22)], K["c1"], 2)
        ab.line([(acx + 16, acy - 12), (acx + 12, acy + 8), (acx + 18, acy + 16)], K["c1"], 2)
        # frozen shapes inside the translucent sac
        for k in range(4):
            ex_ = acx - 14 + k * 9; ey_ = acy + 4 + (k % 2) * 8
            ab.ellipse((ex_ - 3.5, ey_ - 5, ex_ + 3.5, ey_ + 5), K["c1"])
            ab.ellipse((ex_ - 2, ey_ - 3.5, ex_ + 2, ey_ + 1), K["c2"])
            ab.px(ex_, ey_ - 2, K["i4"])
        ab.line([(acx - 16, acy - 18), (acx - 2, acy - 24), (acx + 12, acy - 16)], K["i4"], 2)
        ab.px(acx - 8, acy - 20, K["i5"])
        _comp(c, ab, out)
    else:
        # shattered sac revealing aurora-lit core
        for k in range(7):
            ang = k / 7 * math.tau + i * 0.3
            rr = 26 + (i % 6) * 3
            px_, py_ = acx + math.cos(ang) * rr, acy + math.sin(ang) * rr * 0.8
            if 4 <= px_ < 140 and 4 <= py_ < 140:
                ab.poly([(px_ - 6, py_), (px_ - 1, py_ - 7), (px_ + 7, py_ - 2), (px_ + 2, py_ + 6)], K["c1"])
                ab.line([(px_ - 4, py_ - 1), (px_, py_ - 6)], K["i4"], 1)
        _comp(c, ab, out, 1)
        glow(c, acx, acy, 34, K["au1"], 0.26, 4, seed=i + 2)
        for k, col in enumerate((K["au1"], K["c2"], K["au2"], K["c3"])):
            ab.ellipse((acx - 16 + k * 2, acy - 14 + k * 2, acx + 14 - k * 2, acy + 14 - k * 2), col)
        _orb(c, acx, acy, 6 + math.sin(i * 1.4), K["c1"], K["c2"], K["i5"], 1.0, seed=i + 4, rays=7 + i)

    # ---- humanoid torso rising from thorax
    def hip_pt():
        return (cx + 1, 86 + bob * 0.6 + drop)
    hip = hip_pt()
    lean = 0.06 + 0.14 * a - 0.16 * sp - (0.22 if dmg else 0.0) + death * 0.5
    sh = add(hip, rot((0, -24), lean))
    hc = add(sh, rot((1, -15), lean))

    # ---- gossamer veil / hair behind head & body
    vl = Canvas(W, H)
    if death < 0.7:
        vx, vy = hc
        fl = 10 + math.sin(t * math.tau + 0.8) * 3 + a * 4
        pts = [(vx - 8, vy - 12), (vx - 18 - fl * 0.3, vy - 4), (vx - 26 - fl, vy + 16), (vx - 32 - fl, vy + 44),
               (vx - 22 - fl * 0.7, vy + 38), (vx - 18 - fl * 0.5, vy + 50), (vx - 10 - fl * 0.3, vy + 38), (vx - 4, vy + 20)]
        vl.poly(pts, K["s2"])
        vl.poly([(vx - 8, vy - 10), (vx - 16 - fl * 0.2, vy - 2), (vx - 22 - fl * 0.7, vy + 16), (vx - 24 - fl * 0.8, vy + 40),
                 (vx - 16 - fl * 0.5, vy + 32), (vx - 8, vy + 14)], K["s3"])
        vl.line([(vx - 8, vy - 10), (vx - 18 - fl * 0.4, vy + 4), (vx - 26 - fl * 0.9, vy + 30)], K["i4"], 2)
        vl.line([(vx - 12, vy + 2), (vx - 18 - fl * 0.6, vy + 22)], K["s4"], 1)
        for k in range(5):
            vl.px(vx - 14 - fl - k * 2 + (k % 2), vy + 30 + k * 3, K["i5"] if k % 2 else K["au2"])
        _comp(c, vl, out)
    # frosty aura motes
    for k in range(8):
        mx_ = (k * 17 + pose_i_seed(anim, i) * 5) % 130 + 6
        my_ = 14 + (k * 23 + i * 7) % 104
        c.px(mx_, my_, with_alpha(K["i4"] if k % 2 else K["c3"], 190))
        if k % 3 == 0:
            c.px(mx_ + 1, my_, with_alpha(K["i2"], 150)); c.px(mx_ - 1, my_, with_alpha(K["i2"], 150))
            c.px(mx_, my_ + 1, with_alpha(K["i2"], 150)); c.px(mx_, my_ - 1, with_alpha(K["i2"], 150))

    # torso
    tr = Canvas(W, H)
    def P(x, y):
        return add(hip, rot((x, y), lean))
    tr.poly([P(-7, 0), P(7, 0), P(5, -12), P(9, -22), P(-9, -22), P(-5, -12)], K["i1"])
    tr.poly([P(0.5, 0), P(7, 0), P(5, -12), P(9, -22), P(2, -22), P(1, -10)], K["i2"])
    tr.poly([P(-8, -21), P(8, -21), P(10, -25), P(-9, -25)], K["c2"])
    tr.poly([P(-6, -23), P(1, -23), P(0, -27), P(-5, -27)], K["c3"])
    tr.line([P(0, -24), P(0, -1)], K["i3"], 1)
    # waist ice corset
    tr.line([P(-5, -11), P(5, -11)], K["si1"], 2)
    tr.poly([P(-2, -8), P(2, -8), P(3, -2), P(0, 1), P(-3, -2)], K["c1"])
    tr.px(*[int(round(v)) for v in P(0, -4)], K["i5"])
    glow(tr, *P(0, -4), 7, K["c2"], 0.3, 3, seed=3)
    if g > 0.05:
        for pts in ([P(-6, -18), P(-3, -14), P(-6, -10)], [P(5, -19), P(3, -15), P(6, -12)], [P(-8, -5), P(-5, -2), P(-7, 2)]):
            tr.line(pts, with_alpha(K["au2"], int(110 + 140 * g)), 2)
            tr.line(pts, with_alpha(K["i5"], int(80 + 130 * g)), 1)
    _comp(c, tr, out)

    # ---- shoulders & arms
    # back arm
    ab2 = Canvas(W, H)
    s_l = add(sh, rot((-9, 1), lean))
    if anim == "special" or phas:
        h_l = (s_l[0] - 24 - 6 * g, s_l[1] - 6 - 14 * g)
    elif anim == "attack":
        h_l = (s_l[0] - 16, s_l[1] + 16 + 4 * a)
    else:
        h_l = (s_l[0] - 16, s_l[1] + 26 + math.sin(t * math.tau + 1) * 1.5)
    e_l = ik(s_l, h_l, 15, 15, 1.0)
    _seg(ab2, s_l, e_l, 5, 4.2, K["i1"], K["i2"], K["c0"])
    _seg(ab2, e_l, h_l, 4.2, 3.2, K["s3"], K["s4"], K["s2"])
    ab2.ellipse((e_l[0] - 3, e_l[1] - 3, e_l[0] + 3, e_l[1] + 3), K["c2"])
    # hand with icicle fingers
    ab2.ellipse((h_l[0] - 3.5, h_l[1] - 3, h_l[0] + 3.5, h_l[1] + 3.5), K["s4"])
    for k in range(3):
        aa = [2.0, 2.5, 3.0][k] + (0.4 * g if anim in ("special", "phase") else 0)
        ab2.line([(h_l[0] + 1, h_l[1]), (h_l[0] + math.cos(aa) * 9, h_l[1] + math.sin(aa) * 9)], K["i3"], 2)
        ab2.px(h_l[0] + math.cos(aa) * 10, h_l[1] + math.sin(aa) * 10, K["i5"])
    # shoulder pauldron
    slp = add(sh, rot((-10, -2), lean))
    ab2.poly([(slp[0] - 8, slp[1] + 3), (slp[0] - 9, slp[1] - 7), (slp[0] - 2, slp[1] - 12), (slp[0] + 5, slp[1] - 5), (slp[0] + 3, slp[1] + 4)], K["c1"])
    ab2.poly([(slp[0] - 7, slp[1] - 4), (slp[0] - 2, slp[1] - 10), (slp[0] + 2, slp[1] - 5)], K["c2"])
    ab2.poly([(slp[0] - 6, slp[1] - 9), (slp[0] - 13, slp[1] - 22), (slp[0] - 2, slp[1] - 12)], K["i3"])
    ab2.px(slp[0] - 13, slp[1] - 22, K["i5"])
    _comp(c, ab2, out)

    # ---- ice scythe/spear & front arm
    sh_r = add(sh, rot((9, 1), lean))
    if anim == "attack":
        ang = lerp(-2.6, 0.7, min(1.0, a * 1.15)) if i % 6 >= 2 else lerp(-0.9, -2.6, a / 0.45 if a < 0.45 else 1.0)
        hx, hy = sh_r[0] + 8 + a * 10, sh_r[1] + 8 - 12 * math.sin(min(1.0, a) * math.pi) + 8 * max(0.0, a - 0.5) * 2
    elif anim == "special" or phas:
        ang = -1.7
        hx, hy = sh_r[0] + 10 + 2 * sp, sh_r[1] + 4 - 14 * g
    elif dmg:
        ang = -0.5; hx, hy = sh_r[0] + 5, sh_r[1] + 12
    elif death:
        ang = -0.5 + death * 1.2; hx, hy = sh_r[0] + 8, sh_r[1] + 10 + death * 14
    else:
        ang = -1.25 + math.sin(t * math.tau + 0.3) * 0.03
        hx, hy = sh_r[0] + 10, sh_r[1] + 10 + math.sin(t * math.tau) * 1.2
    hand = (hx, hy)
    dx, dy = math.cos(ang), math.sin(ang)
    nx, ny = -dy, dx
    wc = Canvas(W, H)
    butt = (hx - dx * 30, hy - dy * 30)
    tip = (hx + dx * 62, hy + dy * 62)
    wc.line([butt, tip], K["c0"], 5)
    wc.line([butt, tip], K["i3"], 2)
    wc.line([(butt[0] + nx, butt[1] + ny), (tip[0] + nx, tip[1] + ny)], K["i5"], 1)
    wc.ellipse((butt[0] - 3.5, butt[1] - 3.5, butt[0] + 3.5, butt[1] + 3.5), K["si1"]); wc.px(butt[0], butt[1], K["c3"])
    # crescent ice blade at tip, curving backward/down like a scythe
    for sgn, rr, col_a, col_b in ((1, 30, K["i2"], K["i4"]), (-1, 12, K["c1"], K["c2"])):
        bx0 = hx + dx * 52
        by0 = hy + dy * 52
        pts = [(bx0, by0)]
        for k in range(10):
            tt = k / 9
            lx = math.sin(tt * math.pi) * 10 * sgn - tt * 6 * sgn
            ly = (tt ** 1.4) * rr * sgn + 4 * sgn
            pts.append((bx0 + dx * lx + nx * ly, by0 + dy * lx + ny * ly))
        pts.append((bx0 + dx * -4 * sgn, by0 + dy * -4 * sgn + 3 * sgn))
        wc.poly(pts, col_a)
        wc.line(pts[1:-1], col_b, 2)
        wc.line(pts[2:-2], K["i4"] if sgn > 0 else K["i5"], 1)
        if g > 0.25:
            wc.line(pts[2:-1], with_alpha(K["au2"], int(120 + 120 * g)), 2)
    wc.poly([(tip[0] + nx * 5, tip[1] + ny * 5), (tip[0] + dx * 12, tip[1] + dy * 12), (tip[0] - nx * 5, tip[1] - ny * 5)], K["c2"])
    wc.line([tip, (tip[0] + dx * 11, tip[1] + dy * 11)], K["i5"], 1)
    # dangling crystals
    jx, jy = hx + dx * 44, hy + dy * 44
    wc.line([(jx, jy), (jx - 2, jy + 10)], K["si1"], 1)
    wc.poly([(jx - 4, jy + 10), (jx - 2, jy + 17), (jx + 1, jy + 10)], K["c2"])
    wc.px(jx - 2, jy + 12, K["i5"])
    _comp(c, wc, out, 2)

    if anim == "attack" and i % 6 in (2, 3, 4):
        cxm, cym = sh_r[0] + 4, sh_r[1] + 22
        if i % 6 == 2:
            _slash(c, cxm, cym, 56, -2.5, -0.4, K["i5"], K["au2"], K["au1"], 10, 220)
        elif i % 6 == 3:
            _slash(c, cxm + 2, cym - 2, 62, -2.2, 0.85, K["i5"], K["au2"], K["au1"], 14, 255)
            _slash(c, cxm + 2, cym - 2, 52, -2.0, 0.65, K["c3"], K["c2"], K["c1"], 5, 230)
        else:
            _slash(c, cxm + 2, cym + 2, 60, -0.6, 1.1, K["i5"], K["au2"], K["au1"], 9, 165)
        star4(c, int(cxm + 42), int(cym + 30), 6, K["i5"], K["au2"], 245)

    # front arm
    ac = Canvas(W, H)
    e_r = ik(sh_r, hand, 15, 15, -1.0)
    _seg(ac, sh_r, e_r, 5.2, 4.4, K["i2"], K["i3"], K["c0"])
    _seg(ac, e_r, hand, 4.4, 3.4, K["s3"], K["s4"], K["s2"])
    ac.ellipse((e_r[0] - 3, e_r[1] - 3, e_r[0] + 3, e_r[1] + 3), K["c2"]); ac.px(e_r[0], e_r[1], K["i5"])
    ac.ellipse((hand[0] - 4, hand[1] - 3.5, hand[0] + 4, hand[1] + 4), K["s4"])
    ac.line([(hand[0] - 3, hand[1] - 2), (hand[0] + 3, hand[1] - 2)], K["si2"], 1)
    ac.px(hand[0] + 1, hand[1] - 2, K["i5"])
    # right pauldron
    srp = add(sh, rot((10, -2), lean))
    ac.poly([(srp[0] + 8, srp[1] + 3), (srp[0] + 9, srp[1] - 7), (srp[0] + 2, srp[1] - 12), (srp[0] - 5, srp[1] - 5), (srp[0] - 3, srp[1] + 4)], K["c1"])
    ac.poly([(srp[0] + 7, srp[1] - 4), (srp[0] + 2, srp[1] - 10), (srp[0] - 2, srp[1] - 5)], K["c2"])
    ac.poly([(srp[0] + 6, srp[1] - 9), (srp[0] + 14, srp[1] - 23), (srp[0] + 2, srp[1] - 12)], K["i3"])
    ac.px(srp[0] + 14, srp[1] - 23, K["i5"])
    _comp(c, ac, out)

    # ---- head: pale ice queen
    hd = Canvas(W, H)
    hx, hy = hc
    # neck
    hd.poly([(hx - 3, hy + 8), (hx + 3, hy + 8), (hx + 4, hy + 14), (hx - 4, hy + 14)], K["s3"])
    # face
    face = [(hx - 6, hy - 4), (hx + 1, hy - 6.5), (hx + 6.5, hy - 4), (hx + 7.5, hy + 1), (hx + 5.5, hy + 6), (hx + 2, hy + 8.5), (hx - 2.5, hy + 7.5), (hx - 6, hy + 3)]
    hd.poly(face, K["i4"])
    hd.poly([(hx - 3, hy - 2), (hx + 2, hy - 5), (hx + 6, hy - 3), (hx + 3, hy - 1), (hx - 1, hy + 0.5)], K["i5"])
    # cheek shadow
    hd.line([(hx - 2, hy + 5), (hx + 1.5, hy + 7.5), (hx + 4.5, hy + 5.5)], K["i3"], 1)
    # lips (frost blue)
    hd.line([(hx + 2.5, hy + 4.6), (hx + 5.5, hy + 4.2)], K["c1"], 1)
    hd.px(hx + 4.6, hy + 4.0, K["c2"])
    # nose hint
    hd.px(hx + 6.6, hy + 1.2, K["s4"])
    # glowing eyes (slanted)
    hd.poly([(hx + 1, hy + 0.2), (hx + 4.6, hy - 0.3), (hx + 5.2, hy + 1.3), (hx + 2.2, hy + 1.8)], K["c2"])
    hd.poly([(hx - 3.8, hy + 0.4), (hx - 1.0, hy - 0.1), (hx - 0.8, hy + 1.4), (hx - 3.4, hy + 1.9)], K["c2"])
    hd.px(hx + 3.4, hy + 0.6, K["i5"]); hd.px(hx - 1.8, hy + 0.8, K["i5"])
    # dark eye-liner
    hd.line([(hx + 0.6, hy - 0.2), (hx + 5.0, hy - 0.8)], K["s1"], 1)
    hd.line([(hx - 4.4, hy + 0.2), (hx - 0.8, hy - 0.4)], K["s1"], 1)
    # ice crown: tall crystal spikes
    for k, (ox, hgt, wd) in enumerate([(-8, 12, 3.0), (-4.5, 20, 3.6), (0, 26, 4.2), (4.5, 19, 3.6), (8.5, 12, 3.0)]):
        bx_ = hx + ox
        hd.poly([(bx_ - wd, hy - 5 + abs(ox) * 0.3), (bx_ + ox * 0.12, hy - 5 - hgt), (bx_ + wd, hy - 5 + abs(ox) * 0.3)], K["c2"] if k % 2 else K["i3"])
        hd.poly([(bx_ - wd + 1, hy - 6 + abs(ox) * 0.3), (bx_ + ox * 0.12, hy - 5 - hgt), (bx_, hy - 6 + abs(ox) * 0.3)], K["c3"] if k % 2 else K["i4"])
        hd.px(bx_ + ox * 0.12, hy - 5 - hgt, K["i5"])
        hd.px(bx_ + ox * 0.12 - 1, hy - 2 - hgt * 0.5, K["au2"] if g > 0.3 else K["c1"])
    # crown band
    hd.line([(hx - 8, hy - 5), (hx, hy - 3.4), (hx + 8, hy - 4.6)], K["si2"], 2)
    hd.px(hx, hy - 4.4, K["c3"]); hd.px(hx - 4, hy - 4.2, K["au2"] if g > 0.4 else K["c2"]); hd.px(hx + 4, hy - 4.4, K["au2"] if g > 0.4 else K["c2"])
    _comp(c, hd, out)
    # hair framing face (white-blue strands in front of shoulder)
    hr = Canvas(W, H)
    if death < 0.75:
        hr.poly([(hx - 6, hy - 4), (hx - 9, hy + 6), (hx - 8 - sway * 0.5, hy + 22), (hx - 5 - sway * 0.4, hy + 16), (hx - 4, hy + 4)], K["si2"])
        hr.line([(hx - 7, hy - 1), (hx - 8, hy + 10), (hx - 8 - sway * 0.5, hy + 20)], K["si1"], 2)
        hr.line([(hx - 5, hy + 1), (hx - 6, hy + 12)], K["i4"], 1)
        _comp(c, hr, out, 2)
    # re-apply eye glow after outline
    if death < 0.5:
        glow(c, hx + 3, hy + 0.6, 8 + 5 * g, K["au2"], 0.3 + 0.25 * g, 4, seed=6 + i)
        glow(c, hx - 2, hy + 0.8, 7 + 4 * g, K["au2"], 0.3 + 0.25 * g, 4, seed=7 + i)
        c.poly([(hx + 1, hy + 0.2), (hx + 4.6, hy - 0.3), (hx + 5.2, hy + 1.3), (hx + 2.2, hy + 1.8)], K["au2"])
        c.poly([(hx - 3.8, hy + 0.4), (hx - 1.0, hy - 0.1), (hx - 0.8, hy + 1.4), (hx - 3.4, hy + 1.9)], K["au2"])
        c.px(hx + 3.4, hy + 0.7, K["i5"]); c.px(hx - 1.8, hy + 0.9, K["i5"])

    # ---- special: ice shard fan + snow ring
    if anim == "special" and sp > 0.25:
        import random as _r
        rr = _r.Random(i * 17 + 9)
        for k in range(11):
            ang = -1.15 + k * 0.24
            rad = 34 + sp * 38 + (k % 3) * 6
            sx, sy = 86 + math.cos(ang) * rad, 70 + math.sin(ang) * rad
            if 5 <= sx < 138 and 5 <= sy < 138:
                sh = Canvas(W, H)
                tx, ty = math.cos(ang), math.sin(ang)
                sh.poly([(sx + tx * 11, sy + ty * 11), (sx - ty * 3.6, sy + tx * 3.6), (sx - tx * 6, sy - ty * 6), (sx + ty * 3.6, sy - tx * 3.6)], K["i4"])
                sh.poly([(sx + tx * 9, sy + ty * 9), (sx - tx * 5, sy - ty * 5), (sx + ty * 2, sy - tx * 2)], K["i5"])
                sh.px(sx + tx * 11, sy + ty * 11, K["i5"])
                c.img.alpha_composite(sh.img)
        _ring(c, 74, 96, 46 + 18 * sp, 20 + 8 * sp, K["i4"], K["au2"], 2, sp * 2.5, 2, gap_every=5)
        glow(c, 74, 80, 44, K["au1"], 0.18 * sp, 4, seed=i)
        for k in range(18):
            ang = k / 18 * math.tau + sp * 1.2
            rad = 28 + sp * 40 + rr.random() * 8
            px_, py_ = 72 + math.cos(ang) * rad, 76 + math.sin(ang) * rad * 0.8
            if 4 <= px_ < 140 and 4 <= py_ < 140:
                c.px(px_, py_, K["i5"] if k % 2 else K["au2"])
                if k % 3 == 0:
                    c.px(px_ + 1, py_, K["i4"]); c.px(px_, py_ + 1, K["i4"]); c.px(px_ - 1, py_, K["i4"]); c.px(px_, py_ - 1, K["i4"])
    if phas:
        _ring(c, 72, 70, 46 + (i % 6) * 4, 40 + (i % 6) * 3, K["au2"], K["i5"], 2, i * 0.45, 2, gap_every=6)
        glow(c, 72, 76, 50, K["au1"], 0.16 + 0.08 * (i == 3), 5, seed=i + 8)
        if i == 3:
            arr = c.arr().astype(np.float32)
            m = arr[..., 3] > 0
            arr[m, :3] = arr[m, :3] * 0.35 + 255 * 0.65
            c.set_arr(np.clip(arr, 0, 255).astype(np.uint8))
            for k in range(14):
                ang = k / 14 * math.tau
                c.line([(72 + math.cos(ang) * 18, 76 + math.sin(ang) * 18), (72 + math.cos(ang) * 72, 76 + math.sin(ang) * 72)], K["i5"], 2)
    if death:
        c.img = _defeat_fx(c, death, K, seed=53, col=K["au2"], hi=K["i5"])
    return c


def pose_i_seed(anim, i):
    return (sum(ord(ch) for ch in anim) + i * 7) % 97


# ===========================================================================
# DEFEAT FX (shared by all bosses)
# ===========================================================================
def _defeat_fx(img: Canvas, death: float, K: dict, seed: int = 1, col=None, hi=None):
    """Dissolve the boss from the bottom up into rising motes, with a core burst."""
    col = col or K.get("c2") or K.get("g1") or (255, 255, 255, 255)
    hi = hi or K.get("c3") or K.get("g2") or (255, 255, 255, 255)
    g0 = K.get("g0") or col
    arr = img.arr()
    rng = np.random.default_rng(seed * 131 + 7)
    noise = rng.random(arr.shape[:2])
    yy = np.linspace(0, 1, arr.shape[0])[:, None]
    cut = noise * 0.78 + (1 - yy) * 0.34
    thr = 0.02 + death * 1.08
    kill = cut < thr
    arr[kill, 3] = 0
    if death > 0.55:
        fade = max(0.25, 1.0 - (death - 0.55) * 1.3)
        arr[..., 3] = (arr[..., 3].astype(np.float32) * fade).astype(np.uint8)
    img.set_arr(arr)
    cx, cy = W // 2, 74.0
    # rising motes (more as death progresses)
    n = int(14 + 46 * death)
    r = np.random.default_rng(seed * 977 + 3)
    for k in range(n):
        x = int(r.integers(8, W - 8))
        y0 = r.random()
        y = int(H * 0.9 - y0 * H * 0.75 - death * 14 * (0.4 + r.random()))
        y = max(4, min(H - 4, y))
        cc = [hi, col, g0][k % 3]
        a = int(235 * max(0.15, 1 - death * 0.55) * (0.5 + r.random() * 0.5))
        img.px(x, y, with_alpha(cc, a))
        if k % 5 == 0:
            img.px(x + 1, y, with_alpha(cc, a // 2)); img.px(x - 1, y, with_alpha(cc, a // 2))
            img.px(x, y - 1, with_alpha(cc, a // 2)); img.px(x, y + 1, with_alpha(cc, a // 2))
    # core burst
    if death <= 0.45:
        b = 1.0 - death / 0.45
        glow(img, cx, cy, 30 + 22 * b, col, 0.30 * b + 0.1, 4, seed=seed + 1)
        star4(img, cx, cy, 8 + int(10 * b), (255, 255, 255, 255), hi, 250)
        for k in range(10):
            ang = k / 10 * math.tau + seed
            img.line([(cx + math.cos(ang) * (10 + 20 * (1 - b)), cy + math.sin(ang) * (10 + 20 * (1 - b))),
                      (cx + math.cos(ang) * (26 + 34 * b), cy + math.sin(ang) * (26 + 34 * b))], with_alpha(hi, int(255 * b)), 2)
    if death >= 0.3:
        rr = 20 + (death - 0.3) * 80
        _ring(img, cx, 104, rr, rr * 0.3, hi, col, 2, death * 3, 2, gap_every=6)
        glow(img, cx, 104, rr * 0.7, col, 0.16 * (1.1 - death), 3, seed=seed + 4)
    return img.img


# ===========================================================================
# 5. ABYSSAL SAINT â€” Drowned City
# ===========================================================================
def draw_abyssal_saint(anim, i, n):
    t, a, sp, phas, death, dmg = _anim_params(anim, i, n)
    K = dict(d0=DR["DEEP0"], d1=DR["DEEP1"], d2=DR["DEEP2"], d3=DR["DEEP3"], d4=DR["DEEP4"],
             t0=DR["TEAL0"], t1=DR["TEAL1"], t2=DR["TEAL2"], t3=DR["TEAL3"], t4=DR["TEAL4"],
             c0=DR["CORAL0"], c1=DR["CORAL1"], c2=DR["CORAL2"], c3=DR["CORAL3"],
             g0=DR["GLOW0"], g1=DR["GLOW1"], g2=DR["GLOW2"], g3=DR["GLOW3"],
             p0=DR["PEARL0"], p1=DR["PEARL1"], au0=DR["GOLD0"], au1=DR["GOLD1"], au2=DR["GOLD2"],
             s1=DR["STONE1"], s2=DR["STONE2"], s3=DR["STONE3"], s4=DR["STONE4"], v0=DR["VIOLET0"], v1=DR["VIOLET1"], v2=DR["VIOLET2"], out=DR["OUT"])
    out = K["out"]
    c = Canvas(W, H)
    g = max(a, sp, 1.0 if phas else 0.0)
    bob = math.sin(t * math.tau) * 3.0 if anim == "idle" else 0.0
    sway = math.sin(t * math.tau + 0.7) * 3.0 if anim == "idle" else 0.0
    if anim == "move":
        bob = -abs(math.sin(t * math.tau)) * 4.0 + 2.0; sway = math.sin(t * math.tau) * 7.0
    if anim == "attack":
        bob = -2.0 * math.sin(a * math.pi) + 1.0
    if anim == "special":
        bob = -8.0 * sp; sway = math.sin(t * math.tau * 2) * 2.0
    if dmg:
        bob = 3.0; sway = -7.0
    if phas:
        bob = -4.0 - 5.0 * math.sin(min(1.0, (i + 1) / 3.5) * math.pi); sway = math.sin(t * math.tau) * 3.0
    if death:
        sway = death * 8.0; bob = death * 30.0
    cx = 72 + sway * 0.5 + a * 3 + death * 2
    base = 128 + bob + death * 4
    hcx = cx
    hcy = 44 + bob + death * 30

    # ---- halo: rotating rune ring + coral rays
    hl = Canvas(W, H)
    sp_ring = t * math.tau * 0.4 + sp * 1.8 + (0.6 if phas else 0.0)
    hr = 34 + sp * 9 + 4 * g
    if death < 0.55:
        steps = 46
        for k in range(steps):
            ang = k / steps * math.tau + sp_ring
            if k % 9 in (4, 5) and not phas:
                continue
            rx_ = hcx + math.cos(ang) * hr
            ry_ = hcy + 2 + math.sin(ang) * hr * 0.92 + death * 14
            hl.px(rx_, ry_, K["au1"] if k % 2 else K["au2"])
            hl.px(rx_, ry_ + 1, K["au0"])
            if k % 3 == 0 and hr > 36:
                hl.px(rx_, ry_ - 1, K["g2"] if k % 2 else K["au2"])
        # inner ring
        for k in range(26):
            ang = k / 26 * math.tau - sp_ring * 0.7
            rx_ = hcx + math.cos(ang) * (hr - 8)
            ry_ = hcy + 2 + math.sin(ang) * (hr - 8) * 0.92 + death * 14
            if k % 4 != 3:
                hl.px(rx_, ry_, K["g2"] if k % 2 else K["t3"])
        # rays & coral spokes
        for k in range(12):
            ang = k / 12 * math.tau + sp_ring * 0.5
            r0 = hr + 2
            r1 = hr + (7 if k % 2 else 12) + sp * 6 + (4 if phas else 0)
            p0 = (hcx + math.cos(ang) * r0, hcy + 2 + math.sin(ang) * r0 * 0.92 + death * 14)
            p1 = (hcx + math.cos(ang) * r1, hcy + 2 + math.sin(ang) * r1 * 0.92 + death * 14)
            hl.line([p0, p1], K["au1"] if k % 2 else K["c2"], 2)
            hl.px(p1[0], p1[1], K["g3"] if k % 3 == 0 else K["au2"])
            if k % 3 == 0:
                pm = lerp(p0, p1, 0.6)
                for sgn in (-1, 1):
                    hl.line([pm, (pm[0] + math.cos(ang + sgn * 0.9) * 5, pm[1] + math.sin(ang + sgn * 0.9) * 5)], K["c1"], 2)
        # pearl studs at cardinal points
        for k in range(4):
            ang = k * math.pi / 2 + sp_ring * 0.25
            px_ = hcx + math.cos(ang) * (hr + 2)
            py_ = hcy + 2 + math.sin(ang) * (hr + 2) * 0.92 + death * 14
            hl.ellipse((px_ - 3, py_ - 3, px_ + 3, py_ + 3), K["p0"])
            hl.ellipse((px_ - 2, py_ - 2, px_ + 1.4, py_ + 1.4), K["p1"])
            hl.px(px_ - 0.6, py_ - 0.8, (255, 255, 255, 255))
    _comp(c, hl, out, 1)

    # ---- trailing robe threads / tentacle hem (behind)
    th = Canvas(W, H)
    for k in range(7):
        ox = -36 + k * 12
        wave = math.sin(t * math.tau + k * 0.9) * (4.0 + 3.0 * g)
        x0 = cx + ox * 0.9
        y0 = base - 20
        pts = [(x0, y0), (x0 + ox * 0.18 + wave * 0.5, y0 + 14), (x0 + ox * 0.3 + wave, base + 6 + (k % 2) * 4 + death * 10)]
        th.line(pts, K["t1"] if k % 2 else K["d3"], 3)
        th.line([(p[0] - 1, p[1]) for p in pts], K["t2"], 1)
        th.px(pts[-1][0], pts[-1][1], K["g2"] if k % 2 == 0 else K["c2"])
    _comp(c, th, out, 1)

    # ---- billowing robe (bell shape)
    rob = Canvas(W, H)
    hem_y = base + 2
    hem_w = 44 + 5 * g + math.sin(t * math.tau) * 2
    lean = 0.05 + 0.14 * a - 0.14 * sp - (0.25 if dmg else 0.0) + death * 0.4
    sh_y = 58 + bob + death * 20
    sh_x = cx + lean * 26
    # outer robe silhouette
    left_pts = [(sh_x - 13, sh_y - 2), (cx - 20 - 2 * g, sh_y + 26), (cx - hem_w * 0.8, hem_y - 26),
                (cx - hem_w, hem_y - 8), (cx - hem_w + 5, hem_y + 2), (cx - hem_w * 0.62, hem_y - 5),
                (cx - hem_w * 0.42, hem_y + 3), (cx - hem_w * 0.2, hem_y - 4), (cx, hem_y + 3 + 2 * sp),
                (cx + hem_w * 0.2, hem_y - 4), (cx + hem_w * 0.42, hem_y + 3), (cx + hem_w * 0.62, hem_y - 5),
                (cx + hem_w - 5, hem_y + 2), (cx + hem_w, hem_y - 8), (cx + hem_w * 0.8, hem_y - 26),
                (cx + 21 + 2 * g, sh_y + 26), (sh_x + 14, sh_y - 2)]
    rob.poly(left_pts, K["t0"])
    # lighter inner panel left
    rob.poly([(sh_x - 11, sh_y), (cx - 17 - g, sh_y + 27), (cx - hem_w * 0.66, hem_y - 24), (cx - hem_w * 0.8, hem_y - 4),
              (cx - hem_w * 0.58, hem_y - 8), (cx - hem_w * 0.36, hem_y - 30), (cx - 4, sh_y + 22)], K["t1"])
    # right shadow panel
    rob.poly([(sh_x + 6, sh_y), (cx + 20 + 2 * g, sh_y + 28), (cx + hem_w * 0.76, hem_y - 24), (cx + hem_w * 0.9, hem_y - 6),
              (cx + hem_w * 0.6, hem_y - 8), (cx + hem_w * 0.34, hem_y - 30), (cx + 3, sh_y + 24)], K["d2"])
    rob.poly([(cx + hem_w * 0.34, hem_y - 30), (cx + hem_w * 0.6, hem_y - 8), (cx + hem_w * 0.86, hem_y - 10),
              (cx + hem_w * 0.74, hem_y - 28), (cx + 16, sh_y + 34), (cx + 7, sh_y + 32)], K["d3"])
    # center stole with coral embroidery
    st = [(sh_x - 5, sh_y + 2), (sh_x + 5, sh_y + 2), (cx + 7 + sway * 0.4, hem_y - 24), (cx + 10 + sway * 0.7, hem_y - 2),
          (cx + sway * 0.8, hem_y - 8), (cx - 8 + sway * 0.7, hem_y - 2), (cx - 6 + sway * 0.4, hem_y - 26)]
    rob.poly(st, K["c1"])
    rob.line([(sh_x, sh_y + 4), (cx + sway * 0.5, hem_y - 8)], K["c2"], 2)
    rob.line([(sh_x - 3, sh_y + 6), (cx - 4 + sway * 0.5, hem_y - 10)], K["au1"], 1)
    rob.line([(sh_x + 3, sh_y + 6), (cx + 4 + sway * 0.5, hem_y - 10)], K["au1"], 1)
    # gold sigils down the stole
    for k in range(5):
        q = 0.16 + k * 0.17
        sx_ = lerp(sh_x, cx + sway * 0.5, q)
        sy_ = lerp(sh_y + 6, hem_y - 12, q)
        rob.px(sx_, sy_ - 2, K["au2"]); rob.px(sx_ - 2, sy_, K["au2"]); rob.px(sx_ + 2, sy_, K["au2"])
        rob.px(sx_, sy_ + 2, K["au2"]); rob.px(sx_, sy_, K["g3"] if k % 2 else K["c3"])
    # deep folds
    for k in range(4):
        ox = -28 + k * 17
        rob.line([(cx + ox * 0.55, sh_y + 28), (cx + ox * 0.8 + sway * 0.3, hem_y - 24), (cx + ox + sway * 0.6, hem_y - 6)], K["d1"], 2)
        rob.line([(cx + ox * 0.55 + 2, sh_y + 30), (cx + ox * 0.8 + 3 + sway * 0.3, hem_y - 26), (cx + ox + 3 + sway * 0.6, hem_y - 10)], K["t2"], 1)
    # barnacles & coral growth on hem
    for k, ox in enumerate((-38, -24, 18, 32, 40)):
        bx_ = cx + ox + sway * 0.5; by_ = hem_y - 14 - (k % 2) * 6
        rob.ellipse((bx_ - 4, by_ - 3, bx_ + 4, by_ + 3), K["s2"])
        rob.ellipse((bx_ - 2.4, by_ - 2, bx_ + 1.4, by_), K["s3"])
        rob.px(bx_, by_ + 2, K["t2"])
    for k, (ox, hh) in enumerate(((-44, 10), (-14, 8), (24, 12), (42, 9))):
        bx_ = cx + ox + sway * 0.5; by_ = hem_y - 22 + (k % 2) * 8
        rob.line([(bx_, by_), (bx_ - 2, by_ - hh * 0.6), (bx_ + 2, by_ - hh)], K["c2"], 2)
        rob.line([(bx_ - 1, by_ - hh * 0.5), (bx_ - 6, by_ - hh * 0.8)], K["c1"], 2)
        rob.px(bx_ + 2, by_ - hh, K["c3"]); rob.px(bx_ - 6, by_ - hh * 0.8, K["c3"])
    _comp(c, rob, out)

    # ---- phase: robe splits open revealing the abyssal heart
    if phas or death > 0.25:
        hxp, hyp = cx + sway * 0.3, 88 + bob * 0.7 + death * 16
        c.poly([(hxp - 14, hyp - 18), (hxp + 14, hyp - 18), (hxp + 16, hyp + 12), (hxp, hyp + 22), (hxp - 16, hyp + 12)], K["d0"])
        c.ellipse((hxp - 11, hyp - 13, hxp + 11, hyp + 13), K["v0"])
        glow(c, hxp, hyp, 26 + 8 * g, K["g1"], 0.26 + 0.12 * g, 4, seed=7 + i)
        _orb(c, hxp, hyp, 8 + 2 * math.sin(i * 1.3), K["g1"], K["g2"], K["g3"], 1.0, seed=17 + i, rays=9 + i)
        # dark tentacles writhing from the wound
        for k in range(4):
            aa = [-2.5, -1.9, 1.9, 2.5][k] + math.sin(t * math.tau + k) * 0.25
            p0 = (hxp + (-12 if k < 2 else 12), hyp + 6 - k * 5)
            p1 = (p0[0] + math.cos(aa) * 15, p0[1] + math.sin(aa) * 15 + 2)
            p2 = (p1[0] + math.cos(aa * 0.7) * 11, p1[1] - 9 + (k % 2) * 12)
            c.line([p0, p1, p2], K["v1"], 3)
            c.line([p0, p1, p2], K["v2"], 1)
            c.px(p2[0], p2[1], K["g2"])
        for k in range(5):
            sx_ = hxp + (-20 + k * 10) + math.sin(i + k) * 3
            sy_ = hyp - 20 - (k % 2) * 8 - death * 10
            c.poly([(sx_ - 2, sy_ + 3), (sx_ + 3, sy_), (sx_ + 2, sy_ - 4), (sx_ - 3, sy_)], K["c2"] if k % 2 else K["au2"])
            c.px(sx_ + 2, sy_ - 3, K["g3"])

    # ---- shoulders / mantle (barnacled coral pauldrons)
    mt = Canvas(W, H)
    for sgn in (-1, 1):
        px_ = sh_x + sgn * 18
        py_ = sh_y + 2
        mt.poly([(px_ - sgn * 8, py_ + 8), (px_ - sgn * 9, py_ - 5), (px_ - sgn * 1, py_ - 12), (px_ + sgn * 11, py_ - 9),
                 (px_ + sgn * 16, py_ + 2), (px_ + sgn * 9, py_ + 10)], K["c1"] if sgn < 0 else K["c2"])
        mt.poly([(px_ - sgn * 4, py_ - 3), (px_ - sgn * 1, py_ - 9), (px_ + sgn * 8, py_ - 8), (px_ + sgn * 5, py_ - 1)], K["c2"] if sgn < 0 else K["c3"])
        mt.line([(px_ - sgn * 7, py_ + 7), (px_ + sgn * 2, py_ + 9), (px_ + sgn * 9, py_ + 8)], K["au1"], 2)
        # coral prongs
        for k, (ox, hh) in enumerate(((2, 12), (9, 16), (14, 10))):
            bx_ = px_ + sgn * ox
            mt.line([(bx_, py_ - 8), (bx_ + sgn * 2, py_ - 8 - hh * 0.6), (bx_ + sgn * 1, py_ - 8 - hh)], K["c1"] if k % 2 else K["c2"], 3)
            mt.line([(bx_ + sgn * 7, py_ - 8 - hh * 0.5), (bx_ + sgn * 1, py_ - 8 - hh * 0.8)], K["c2"], 2)
            mt.px(bx_ + sgn * 1, py_ - 8 - hh, K["g3"] if g > 0.4 else K["c3"])
            mt.px(bx_ + sgn * 7, py_ - 8 - hh * 0.5, K["c3"])
        mt.px(px_ - sgn * 2, py_ + 1, K["p1"]); mt.px(px_ + sgn * 4, py_ + 3, K["p1"]); mt.px(px_ + sgn * 8, py_ + 1, K["p0"])
    _comp(c, mt, out)

    # ---- back arm (left): raised in benediction / holds the tide orb
    ba = Canvas(W, H)
    s_l = (sh_x - 19, sh_y + 6)
    if anim == "special" or phas:
        h_l = (s_l[0] - 20 - 6 * g, s_l[1] - 18 - 14 * g)
    elif anim == "attack":
        h_l = (s_l[0] - 14, s_l[1] + 12 - 10 * (1 - a))
    elif dmg:
        h_l = (s_l[0] - 16, s_l[1] + 14)
    elif death:
        h_l = (s_l[0] - 14, s_l[1] + 18 + death * 14)
    else:
        h_l = (s_l[0] - 12, s_l[1] + 16 + math.sin(t * math.tau + 1) * 1.5)
    _seg(ba, s_l, lerp(s_l, h_l, 0.5), 11, 9, K["t0"], K["t1"], K["d2"])
    _seg(ba, lerp(s_l, h_l, 0.5), h_l, 8.5, 10, K["c1"], K["c2"], K["c0"])
    # wide sleeve cuff
    cuff = add(h_l, rot((-6, 6), -0.4))
    ba.ellipse((cuff[0] - 6, cuff[1] - 5, cuff[0] + 6, cuff[1] + 5), K["t1"])
    ba.px(cuff[0], cuff[1], K["au2"]); ba.line([(cuff[0] - 5, cuff[1] + 3), (cuff[0] + 5, cuff[1] + 3)], K["c2"], 1)
    # hand: pale pearly with long fingers
    ba.ellipse((h_l[0] - 5, h_l[1] - 4, h_l[0] + 5, h_l[1] + 5), K["p0"])
    ba.ellipse((h_l[0] - 3, h_l[1] - 3, h_l[0] + 2, h_l[1] + 1), K["p1"])
    for k in range(4):
        aa = [-2.6, -2.2, -1.9, -1.55][k] + (0.15 if anim in ("special", "phase") else 0.0)
        ba.line([h_l, (h_l[0] + math.cos(aa) * 9, h_l[1] + math.sin(aa) * 9)], K["p0"], 2)
        ba.px(h_l[0] + math.cos(aa) * 9.5, h_l[1] + math.sin(aa) * 9.5, K["p1"])
    _comp(c, ba, out)
    # tide orb floating above left palm
    if anim in ("special", "idle", "phase") or phas:
        orb_r = (5.5 + 2.0 * math.sin(t * math.tau)) if anim == "idle" else (7 + 5 * g)
        _orb(c, h_l[0] - 4, h_l[1] - 14, orb_r, K["g1"], K["g2"], K["g3"], 0.85, seed=31 + i, rays=8)
        for k in range(3):
            aa = t * math.tau * 1.4 + k * 2.1
            c.px(h_l[0] - 4 + math.cos(aa) * (orb_r + 5), h_l[1] - 14 + math.sin(aa) * (orb_r + 5) * 0.7, K["c3"])

    # ---- crozier (great coral staff) held in front arm
    sh_r = (sh_x + 19, sh_y + 6)
    if anim == "attack":
        if i % 6 <= 1:
            wang = lerp(-1.25, -2.5, i / 1.0 if i <= 1 else 1.0)
            hx, hy = sh_r[0] + 10, sh_r[1] - 8 - i * 6
        else:
            wang = lerp(-2.5, 0.95, min(1.0, a * 1.15))
            hx, hy = sh_r[0] + 10 + a * 12, sh_r[1] + 2 - 10 * math.sin(min(1.0, a) * math.pi) + 8 * max(0.0, a - 0.55) * 2
    elif anim == "special" or phas:
        wang = -1.6 + math.sin(t * math.tau) * 0.06
        hx, hy = sh_r[0] + 12 + 2 * sp, sh_r[1] - 12 * g
    elif dmg:
        wang = -0.85; hx, hy = sh_r[0] + 6, sh_r[1] + 12
    elif death:
        wang = -0.9 + death * 1.0; hx, hy = sh_r[0] + 6 + death * 10, sh_r[1] + 10 + death * 16
    else:
        wang = -1.32 + math.sin(t * math.tau + 0.3) * 0.03
        hx, hy = sh_r[0] + 11, sh_r[1] + 10 + math.sin(t * math.tau) * 1.2
    hand = (hx, hy)
    dx, dy = math.cos(wang), math.sin(wang)
    nx, ny = -dy, dx
    wc = Canvas(W, H)
    butt = (hx - dx * 46, hy - dy * 46)
    tip = (hx + dx * 62, hy + dy * 62)
    wc.line([butt, tip], K["t1"], 6)
    wc.line([butt, tip], K["c1"], 3)
    wc.line([(butt[0] + nx, butt[1] + ny), (tip[0] + nx, tip[1] + ny)], K["c2"], 1)
    wc.line([(butt[0] - nx, butt[1] - ny), (tip[0] - nx, tip[1] - ny)], K["t2"], 2)
    # gold bands
    for k in range(4):
        q = lerp(butt, tip, 0.18 + k * 0.22)
        wc.line([(q[0] - nx * 4, q[1] - ny * 4), (q[0] + nx * 4, q[1] + ny * 4)], K["au1"], 2)
        wc.px(q[0] - nx * 2, q[1] - ny * 2, K["au2"])
    # spiral crook at the top
    ccx_, ccy_ = (tip[0] + dx * 2, tip[1] + dy * 2)
    prev = None
    for k in range(34):
        q = k / 33.0
        ang = wang - 1.57 + q * 5.2
        rr = 15 - q * 10.5
        pt = (ccx_ + math.cos(ang) * rr + dx * q * 6, ccy_ + math.sin(ang) * rr + dy * q * 6)
        if prev is not None:
            wc.line([prev, pt], K["c1"], 6)
            wc.line([prev, pt], K["c2"], 3)
            wc.line([(prev[0] - 1, prev[1] - 1), (pt[0] - 1, pt[1] - 1)], K["c3"], 1)
        prev = pt
        if k % 7 == 3:
            wc.px(pt[0] + 2, pt[1] - 2, K["au2"])
    # rising bubbles from crook
    for k in range(4):
        ph = (t * 0.8 + k * 0.25) % 1.0
        bx_ = ccx_ + math.sin(ph * 6 + k) * 6 - dx * ph * 10
        by_ = ccy_ - 12 - ph * 22
        wc.ellipse((bx_ - 2.2, by_ - 2.2, bx_ + 2.2, by_ + 2.2), with_alpha(K["g2"], int(220 - 120 * ph)))
        wc.px(bx_ - 1, by_ - 1, K["g3"])
    _comp(c, wc, out, 2)

    # attack slash
    if anim == "attack" and i % 6 in (2, 3, 4):
        cxm, cym = sh_r[0] + 2, sh_r[1] + 16
        if i % 6 == 2:
            _slash(c, cxm, cym, 60, -2.5, -0.5, K["g3"], K["g2"], K["g1"], 11, 225)
        elif i % 6 == 3:
            _slash(c, cxm + 4, cym - 4, 66, -2.2, 0.85, K["g3"], K["g2"], K["g1"], 15, 255)
            _slash(c, cxm + 4, cym - 4, 56, -2.0, 0.65, K["c3"], K["c2"], K["c1"], 6, 230)
            for k in range(5):
                bx_ = cxm + 20 + k * 9; by_ = cym + 20 - k * 14
                c.ellipse((bx_ - 3, by_ - 3, bx_ + 3, by_ + 3), with_alpha(K["g2"], 220))
                c.px(bx_ - 1, by_ - 1, K["g3"])
        else:
            _slash(c, cxm + 4, cym + 2, 64, -0.6, 1.1, K["g3"], K["g2"], K["g1"], 10, 170)
        star4(c, int(cxm + 44), int(cym + 32), 6, (255, 255, 255, 255), K["g2"], 245)

    # ---- front arm (right): wide sleeve + hand gripping staff
    fa = Canvas(W, H)
    e_r = (sh_r[0] + 14 + 2 * a, sh_r[1] + 15)
    _seg(fa, sh_r, e_r, 12, 10, K["t1"], K["t2"], K["d2"])
    _seg(fa, e_r, hand, 10, 8, K["c1"], K["c2"], K["c0"])
    # sleeve drape hanging from forearm
    drp = [(e_r[0] - 2, e_r[1] + 4), (e_r[0] + 6, e_r[1] + 6), (e_r[0] + 5 + sway * 0.5, e_r[1] + 26 + 6 * g),
           (e_r[0] - 1 + sway * 0.4, e_r[1] + 20 + 4 * g), (e_r[0] - 6 + sway * 0.4, e_r[1] + 27 + 6 * g), (e_r[0] - 5, e_r[1] + 12)]
    fa.poly(drp, K["t1"])
    fa.poly([(e_r[0] - 2, e_r[1] + 8), (e_r[0] + 3, e_r[1] + 9), (e_r[0] + 3 + sway * 0.5, e_r[1] + 23 + 5 * g), (e_r[0] - 1 + sway * 0.4, e_r[1] + 18 + 3 * g)], K["c1"])
    fa.line(drp[-2:], K["au1"], 1)
    fa.ellipse((hand[0] - 6, hand[1] - 5, hand[0] + 6, hand[1] + 6), K["p0"])
    fa.ellipse((hand[0] - 4, hand[1] - 4, hand[0] + 3, hand[1] + 2), K["p1"])
    fa.line([(hand[0] - 5, hand[1] - 1), (hand[0] + 5, hand[1] - 1)], K["p0"], 1)
    fa.px(hand[0], hand[1] - 3, K["g2"])
    _comp(c, fa, out)

    # ---- head: pearl mask + coral mitre
    hd = Canvas(W, H)
    hx, hy = hcx, hcy
    # neck
    hd.rect((hx - 5, hy + 8, hx + 5, hy + 16), K["p0"])
    hd.line([(hx - 4, hy + 11), (hx + 4, hy + 11)], K["s2"], 1)
    # pearl mask (oval, serene)
    mask = [(hx - 9, hy - 5), (hx - 3, hy - 10), (hx + 5, hy - 10), (hx + 10, hy - 4), (hx + 10, hy + 3), (hx + 5, hy + 9), (hx - 1, hy + 10), (hx - 7, hy + 6), (hx - 10, hy + 1)]
    hd.poly(mask, K["p0"])
    hd.poly([(hx - 7, hy - 5), (hx - 2, hy - 9), (hx + 4, hy - 9), (hx + 8, hy - 4), (hx + 2, hy - 2), (hx - 4, hy - 2)], K["p1"])
    hd.line([(hx - 8, hy + 2), (hx - 4, hy + 8), (hx + 2, hy + 9), (hx + 8, hy + 5)], K["s2"], 1)
    # eye sockets (hollow, glow burns inside)
    hd.poly([(hx - 6.5, hy - 1.5), (hx - 1.5, hy - 2), (hx - 2.5, hy + 1.5), (hx - 6, hy + 1.5)], K["d1"])
    hd.poly([(hx + 2, hy - 2), (hx + 7.5, hy - 1.5), (hx + 7, hy + 1.5), (hx + 3, hy + 1.5)], K["d1"])
    # third eye on brow
    hd.poly([(hx - 1, hy - 6.5), (hx + 0.6, hy - 8.5), (hx + 2.2, hy - 6.5), (hx + 0.6, hy - 4.6)], K["d1"])
    # lips of the mask: thin gold seam
    hd.line([(hx - 2.5, hy + 5), (hx + 1, hy + 5.6), (hx + 4.5, hy + 4.6)], K["s2"], 1)
    hd.px(hx + 1, hy + 5, K["au2"])
    # cracks in the mask during phase
    if phas or death > 0.1:
        hd.line([(hx + 6, hy - 9), (hx + 3, hy - 4), (hx + 6, hy + 1), (hx + 3, hy + 6)], K["d2"], 1)
        hd.line([(hx - 7, hy - 3), (hx - 3, hy), (hx - 6, hy + 4)], K["s2"], 1)
        hd.px(hx + 3, hy - 4, K["g3"]); hd.px(hx + 6, hy + 1, K["g3"])
    # side hair/veil (seaweed strands)
    for sgn in (-1, 1):
        for k in range(3):
            x0 = hx + sgn * (9 + k * 1.2)
            pts = [(x0, hy - 4 + k * 2), (x0 + sgn * (4 + k), hy + 8 + k * 2 + math.sin(t * math.tau + k) * 1.5), (x0 + sgn * (2 + k * 2), hy + 22 + k * 3 + math.sin(t * math.tau + k + 1) * 2)]
            hd.line(pts, K["d3"] if k % 2 else K["t2"], 2)
            hd.px(pts[-1][0], pts[-1][1], K["g2"] if k == 1 else K["t3"])
    # tall coral mitre
    mit = [(hx - 12, hy - 8), (hx - 11, hy - 16), (hx - 6, hy - 24), (hx - 2, hy - 36), (hx + 1, hy - 28), (hx + 5, hy - 40), (hx + 8, hy - 26), (hx + 13, hy - 18), (hx + 12, hy - 8), (hx + 3, hy - 5), (hx - 4, hy - 5)]
    hd.poly([(px_ + (hx - (hx - 12)) * 0, py_) for px_, py_ in []] or mit, K["c1"])
    hd.poly([(hx - 9, hy - 9), (hx - 8, hy - 16), (hx - 4, hy - 22), (hx - 1, hy - 30), (hx + 1, hy - 22), (hx + 2, hy - 12), (hx + 2, hy - 6)], K["c2"])
    hd.poly([(hx + 3, hy - 12), (hx + 4, hy - 34), (hx + 6, hy - 26), (hx + 9, hy - 18), (hx + 9, hy - 9), (hx + 4, hy - 7)], K["c2"])
    hd.line([(hx - 12, hy - 9), (hx - 4, hy - 6), (hx + 4, hy - 6), (hx + 12, hy - 9)], K["au1"], 3)
    hd.line([(hx - 11, hy - 10), (hx - 4, hy - 7), (hx + 4, hy - 7), (hx + 11, hy - 10)], K["au2"], 1)
    hd.line([(hx, hy - 9), (hx + 0.6, hy - 30)], K["au1"], 2)
    # mitre jewels & barnacles
    hd.px(hx, hy - 9, K["g3"]); hd.px(hx, hy - 16, K["p1"]); hd.px(hx, hy - 22, K["g3"])
    hd.px(hx - 7, hy - 12, K["p1"]); hd.px(hx + 7, hy - 13, K["p1"]); hd.px(hx - 4, hy - 18, K["g2"]); hd.px(hx + 9, hy - 16, K["g2"])
    hd.px(hx - 2, hy - 36, K["g3"]); hd.px(hx + 5, hy - 40, K["g3"]); hd.px(hx + 13, hy - 18, K["g2"])
    # small coral sprigs on mitre sides
    hd.line([(hx - 11, hy - 16), (hx - 17, hy - 22), (hx - 16, hy - 28)], K["c2"], 2)
    hd.line([(hx - 15, hy - 24), (hx - 20, hy - 26)], K["c1"], 2)
    hd.px(hx - 16, hy - 28, K["c3"]); hd.px(hx - 20, hy - 26, K["c3"])
    hd.line([(hx + 12, hy - 18), (hx + 18, hy - 25), (hx + 22, hy - 23)], K["c2"], 2)
    hd.px(hx + 18, hy - 25, K["c3"]); hd.px(hx + 22, hy - 23, K["c3"])
    _comp(c, hd, out)
    # re-apply glowing eyes / third eye above the outline
    if death < 0.55:
        eyc = K["g2"] if not dmg else (255, 255, 255, 255)
        glow(c, hx - 4, hy, 9 + 6 * g, K["g1"], 0.34 + 0.2 * g, 4, seed=4 + i)
        glow(c, hx + 5, hy, 9 + 6 * g, K["g1"], 0.34 + 0.2 * g, 4, seed=5 + i)
        c.poly([(hx - 5.4, hy - 1.0), (hx - 2.2, hy - 1.4), (hx - 2.8, hy + 0.8), (hx - 5.0, hy + 0.8)], eyc)
        c.poly([(hx + 3, hy - 1.4), (hx + 6.6, hy - 1.0), (hx + 6.2, hy + 0.8), (hx + 3.4, hy + 0.8)], eyc)
        c.px(hx - 3.4, hy - 0.4, K["g3"]); c.px(hx + 4.8, hy - 0.4, K["g3"])
        glow(c, hx + 0.6, hy - 6.4, 6 + 4 * g, K["g2"], 0.4, 3, seed=9 + i)
        c.px(hx + 0.4, hy - 6.6, K["g3"]); c.px(hx + 1.0, hy - 6.2, K["g2"])
        if phas or anim == "special":
            # tear-like light streaks
            c.line([(hx - 4, hy + 2), (hx - 4.6, hy + 9)], with_alpha(K["g2"], 190), 1)
            c.line([(hx + 5, hy + 2), (hx + 5.6, hy + 8)], with_alpha(K["g2"], 190), 1)

    # ---- special: tidal vortex, spectral fish & bubble rings
    if anim == "special" and sp > 0.22:
        import random as _r
        rr = _r.Random(i * 19 + 4)
        # big swirling water ring
        for k in range(3):
            _ring(c, cx, 100, 42 + 12 * sp + k * 7, 14 + 5 * sp + k * 2, K["g2"] if k % 2 else K["t3"], K["g3"], 1, sp * (2.2 + k * 0.7) * (1 if k % 2 else -1), 2, gap_every=6)
        glow(c, cx, 100, 46, K["g1"], 0.18 * sp, 4, seed=i + 3)
        # spectral fish swimming the current
        for k in range(7):
            ang = k / 7 * math.tau + sp * 3.4
            radx, rady = 44 + (k % 3) * 7, 15 + (k % 2) * 4
            fx_ = cx + math.cos(ang) * radx
            fy_ = 100 + math.sin(ang) * rady
            dirx = -math.sin(ang) * (1 if math.cos(ang) >= 0 else -1)
            if dirx < 0:
                fx_ -= 0
            sgn = 1 if -math.sin(ang) >= 0 else -1
            fish = Canvas(W, H)
            fish.poly([(fx_ + sgn * 6, fy_), (fx_ - sgn * 4, fy_ - 3), (fx_ - sgn * 2, fy_), (fx_ - sgn * 4, fy_ + 3)], K["g2"] if k % 2 else K["t3"])
            fish.poly([(fx_ - sgn * 3, fy_), (fx_ - sgn * 8, fy_ - 3.4), (fx_ - sgn * 7, fy_), (fx_ - sgn * 8, fy_ + 3.4)], K["g1"])
            fish.px(fx_ + sgn * 3, fy_ - 0.6, K["g3"])
            c.img.alpha_composite(fish.img)
        # bubbles & droplets rising
        for k in range(22):
            ph = (sp * 1.3 + k * 0.137) % 1.0
            bx_ = cx + rr.randint(-58, 58)
            by_ = 128 - ph * 104 - rr.randint(0, 10)
            rad = 1.6 + (k % 3) * 1.2
            if 4 <= by_ < 136:
                c.ellipse((bx_ - rad, by_ - rad, bx_ + rad, by_ + rad), with_alpha(K["t2"], 180))
                c.ellipse((bx_ - rad + 0.8, by_ - rad + 0.8, bx_ + rad - 0.8, by_ + rad - 0.8), with_alpha(K["g0"], 200))
                c.px(bx_ - rad * 0.4, by_ - rad * 0.4, K["g3"])
        star4(c, int(ccx_), int(ccy_ - 10), 5 + int(4 * sp), (255, 255, 255, 255), K["g2"], 240)

    if phas:
        _ring(c, 72, 78, 46 + (i % 6) * 4, 42 + (i % 6) * 3, K["g2"], K["g3"], 2, i * 0.4, 2, gap_every=6)
        glow(c, cx, 84, 50, K["g1"], 0.14 + 0.08 * (i == 3), 5, seed=i + 10)
        if i == 3:
            arr = c.arr().astype(np.float32)
            m = arr[..., 3] > 0
            arr[m, :3] = arr[m, :3] * 0.35 + 255 * 0.65
            c.set_arr(np.clip(arr, 0, 255).astype(np.uint8))
            for k in range(14):
                ang = k / 14 * math.tau
                c.line([(72 + math.cos(ang) * 18, 76 + math.sin(ang) * 18), (72 + math.cos(ang) * 72, 76 + math.sin(ang) * 72)], K["g3"], 2)
    if death:
        c.img = _defeat_fx(c, death, K, seed=71, col=K["g1"], hi=K["g3"])
    return c


# ===========================================================================
# 6. TIMELESS ONE â€” Fractured Realm
# ===========================================================================
def draw_timeless_one(anim, i, n):
    t, a, sp, phas, death, dmg = _anim_params(anim, i, n)
    K = dict(v0=FX["VOID0"], v1=FX["VOID1"], v2=FX["VOID2"], v3=FX["VOID3"],
             gl0=FX["GLASS0"], gl1=FX["GLASS1"], gl2=FX["GLASS2"], gl3=FX["GLASS3"], gl4=FX["GLASS4"],
             c0=FX["CYAN0"], c1=FX["CYAN1"], c2=FX["CYAN2"], c3=FX["CYAN3"],
             m0=FX["MAGENTA0"], m1=FX["MAGENTA1"], m2=FX["MAGENTA2"], m3=FX["MAGENTA3"],
             g0=FX["GOLD0"], g1=FX["GOLD1"], g2=FX["GOLD2"],
             w=FX["WHITE"], si=FX["SILVER"], cr1=FX["CRIMSON1"], cr2=FX["CRIMSON2"], star=FX["STAR"], out=FX["OUT"])
    out = K["out"]
    c = Canvas(W, H)
    g = max(a, sp, 1.0 if phas else 0.0)
    bob = math.sin(t * math.tau) * 3.5 if anim == "idle" else 0.0
    sway = math.sin(t * math.tau + 0.8) * 2.0 if anim == "idle" else 0.0
    if anim == "move":
        bob = math.sin(t * math.tau * 2) * 3.0 - 2.0; sway = math.sin(t * math.tau) * 4.0
    if anim == "attack":
        bob = -3.0 * math.sin(a * math.pi)
    if anim == "special":
        bob = -8.0 * sp; sway = 0.0
    if dmg:
        bob = 3.0; sway = -6.0
    if phas:
        bob = -5.0 - 6.0 * math.sin(min(1.0, (i + 1) / 3.5) * math.pi); sway = (i - 2.5) * 1.2
    if death:
        bob = death * 6.0; sway = death * 5.0
    sec = K["m2"] if (phas or phas) else K["c2"]
    sec_hi = K["m3"] if phas else K["c3"]
    cx = 72 + sway * 0.5 - a * 3 + death * 2
    cy = 82 + bob + death * 4
    head = (cx + 1 + a * 2, 44 + bob * 1.2 + death * 2)

    # ---- giant split clock halo behind everything
    hl = Canvas(W, H)
    hx, hy = cx, 60 + bob * 0.8
    rot_a = t * math.tau * 0.25 + sp * 1.5 + (i * 0.25 if phas else 0.0)
    rot_b = -t * math.tau * 0.45 - a * 1.6
    R1, R2 = 54 + 3 * g, 42 + 2 * g
    # outer ring: two halves slightly offset (fractured)
    for half, off in ((0, 0.0), (1, 0.14)):
        for k in range(34):
            ang = half * math.pi + off + k / 34 * math.pi + rot_a
            gap = (k in (10, 11, 24, 25))
            if gap and not phas:
                continue
            px_ = hx + math.cos(ang) * R1
            py_ = hy + math.sin(ang) * R1
            hl.px(px_, py_, K["g1"] if k % 2 else K["g2"])
            hl.px(px_, py_ + (1 if half == 0 else -1), K["g0"])
            if k % 5 == 0:
                hl.px(px_, py_ - 1, sec_hi if g > 0.3 else K["g2"])
    # inner ring with roman-like ticks
    for k in range(12):
        ang = k / 12 * math.tau + rot_b
        r0, r1 = R2 - (7 if k % 3 == 0 else 4), R2
        hl.line([(hx + math.cos(ang) * r0, hy + math.sin(ang) * r0), (hx + math.cos(ang) * r1, hy + math.sin(ang) * r1)], K["gl3"] if k % 3 else K["g2"], 2 if k % 3 == 0 else 1)
    steps = 40
    for k in range(steps):
        ang = k / steps * math.tau + rot_b
        if k % 8 in (3, 4):
            continue
        hl.px(hx + math.cos(ang) * R2, hy + math.sin(ang) * R2, K["gl2"] if k % 2 else K["gl3"])
    # splash of colour on one half (magenta), cyan on other â€” fractured time
    for k in range(24):
        ang = 0.2 + k / 24 * 1.2 + rot_a * 1.2
        hl.px(hx + math.cos(ang) * (R2 - 3), hy + math.sin(ang) * (R2 - 3), K["c2"] if k % 2 else K["c1"])
    for k in range(24):
        ang = 3.3 + k / 24 * 1.2 + rot_a * 1.2
        hl.px(hx + math.cos(ang) * (R2 - 3), hy + math.sin(ang) * (R2 - 3), K["m2"] if k % 2 else K["m1"])
    # clock hands sweeping on the halo
    for k, (rr, speed, col) in enumerate(((R1 - 8, 1.6, K["g2"]), (R2 - 14, -2.3, K["c3"] if not phas else K["m3"]), (R1 - 18, 3.1, K["gl4"]))):
        ang = k * 2.1 + rot_a * speed * 3.0
        tipx, tipy = hx + math.cos(ang) * rr, hy + math.sin(ang) * rr
        bx_, by_ = hx + math.cos(ang + math.pi) * 6, hy + math.sin(ang + math.pi) * 6
        px_, py_ = -math.sin(ang), math.cos(ang)
        hl.poly([(tipx, tipy), (hx + px_ * 3.2, hy + py_ * 3.2), (bx_, by_), (hx - px_ * 3.2, hy - py_ * 3.2)], col)
        hl.px(tipx, tipy, K["w"])
    hl.ellipse((hx - 5, hy - 5, hx + 5, hy + 5), K["g1"])
    hl.ellipse((hx - 3, hy - 3, hx + 3, hy + 3), K["gl4"])
    hl.px(hx - 1, hy - 1, K["w"])
    _comp(c, hl, out, 1)

    # ---- wing-like clock-hand blades fanning out behind torso
    wg = Canvas(W, H)
    if death < 0.6:
        nbl = 4
        for sgn in (-1, 1):
            for k in range(nbl):
                base_ang = (-0.95 + k * 0.34) if sgn > 0 else (math.pi + 0.95 - k * 0.34)
                flap = math.sin(t * math.tau + k * 0.7) * 0.08 + (0.22 * g if sgn > 0 else -0.22 * g)
                ang = base_ang + (flap if sgn > 0 else -flap) - death * 0.5 * sgn
                L = 34 + k * 9 + 6 * g
                p0 = (cx + sgn * 8, cy - 10 + k * 3)
                p1 = (p0[0] + math.cos(ang) * L, p0[1] + math.sin(ang) * L)
                nx, ny = -math.sin(ang), math.cos(ang)
                col_a = [K["gl1"], K["gl2"], K["gl2"], K["gl3"]][k] if sgn > 0 else [K["v3"], K["gl1"], K["gl1"], K["gl2"]][k]
                col_b = [K["c2"], K["gl3"], sec, K["gl4"]][k] if sgn > 0 else [K["m2"], K["gl2"], K["c1"], K["gl3"]][k]
                wdt = 5.0 - k * 0.5
                # blade: slender with ring counterweight
                midpt = lerp(p0, p1, 0.62)
                wg.poly([p0, (midpt[0] + nx * wdt * 0.6, midpt[1] + ny * wdt * 0.6), p1,
                         (midpt[0] - nx * wdt, midpt[1] - ny * wdt)], col_a)
                wg.line([p0, p1], col_b, 2)
                wg.line([lerp(p0, p1, 0.25), lerp(p0, p1, 0.9)], col_b, 1)
                # open ring near the base (clock hand counterweight)
                rc = lerp(p0, p1, 0.2)
                for q in range(12):
                    qa = q / 12 * math.tau
                    qx, qy = rc[0] + math.cos(qa) * 5.2, rc[1] + math.sin(qa) * 5.2
                    if (q + i) % 5 != 4:
                        wg.px(qx, qy, K["g2"] if k % 2 == 0 else col_b)
                wg.px(p1[0], p1[1], K["w"] if k % 2 == 0 else sec_hi)
                if g > 0.3:
                    wg.px(p1[0] - math.cos(ang) * 4, p1[1] - math.sin(ang) * 4, sec_hi)
    _comp(c, wg, out, 1)

    # ---- lower body: swirling vortex tail of glass shards
    vl = Canvas(W, H)
    tail_pts = []
    for k in range(9):
        q = k / 8.0
        y_ = cy + 14 + q * (46 + death * 20)
        amp = (10 + 16 * q) * (1 + 0.25 * g)
        x_ = cx + math.sin(q * 5.2 + t * math.tau * (0.8 if anim == "move" else 0.45) + i * 0.3) * amp * (0.6 + 0.4 * q) + q * 4 * (1 if anim == "attack" else 0)
        if death:
            x_ += death * 22 * (k % 2 * 2 - 1) * 0.3
        tail_pts.append((x_, y_))
    for k in range(len(tail_pts) - 1):
        q = k / (len(tail_pts) - 1)
        wdt = 15 * (1 - q * 0.82) + 2
        p0, p1 = tail_pts[k], tail_pts[k + 1]
        _seg(vl, p0, p1, wdt, wdt * 0.84, K["gl0"] if k % 2 else K["v2"], K["gl1"] if k % 2 == 0 else K["gl2"], K["v1"])
    for k, p in enumerate(tail_pts):
        q = k / (len(tail_pts) - 1)
        vl.px(p[0] - 2, p[1], K["gl3"] if k % 2 else sec)
        vl.px(p[0] + 2, p[1], K["gl2"])
        if g > 0.3 or anim in ("attack", "damage"):
            vl.line([(p[0] - 6 * (1 - q * 0.6), p[1]), (p[0] - 2, p[1] + 3), (p[0] + 2, p[1] - 1)], with_alpha(sec_hi, int(110 + 130 * g)), 1)
    # trailing shards peeling off the tail
    for k in range(7):
        q = (k / 7.0 + t * 0.12) % 1.0
        base_i = min(len(tail_pts) - 2, int(q * 8))
        bx_ = tail_pts[base_i][0] + (1 if k % 2 else -1) * (10 + (k % 3) * 7) * (0.5 + q)
        by_ = tail_pts[base_i][1] + (k % 3) * 3 - 4
        if 4 <= bx_ < 138 and 4 <= by_ < 140:
            ll = 3.0 + (k % 3) * 1.6
            vl.poly([(bx_, by_ - ll), (bx_ + ll * 0.6, by_), (bx_, by_ + ll), (bx_ - ll * 0.6, by_)], K["gl2"] if k % 2 else K["gl3"])
            vl.px(bx_, by_ - ll * 0.4, K["w"] if k % 3 == 0 else sec_hi)
    _comp(c, vl, out)

    # ---- torso: dark glass robe with cracked porcelain chest & exposed core
    def P(x, y):
        return (cx + x, cy + y)
    tr = Canvas(W, H)
    tr.poly([P(-19, -22), P(19, -22), P(22, -8), P(15, 4), P(12, 14), P(-12, 14), P(-15, 4), P(-21, -8)], K["v3"])
    tr.poly([P(3, -22), P(19, -22), P(22, -8), P(15, 4), P(12, 14), P(3, 14)], K["gl1"])
    tr.poly([P(-19, -22), P(-12, -22), P(-9, 6), P(-15, 4), P(-21, -8)], K["gl0"])
    tr.poly([P(10, -21), P(19, -21), P(21, -8), P(15, 2), P(11, 2)], K["gl2"])
    # high fractured collar
    for sgn in (-1, 1):
        tr.poly([P(sgn * 8, -20), P(sgn * 12, -34 - 2 * g), P(sgn * 22, -28 - 3 * g), P(sgn * 20, -14)], K["gl1"] if sgn < 0 else K["gl2"])
        tr.line([P(sgn * 9, -21), P(sgn * 12, -33 - 2 * g), P(sgn * 21, -27 - 3 * g)], K["gl3"] if sgn > 0 else K["gl2"], 2)
        tr.px(*[int(round(v)) for v in P(sgn * 12, -34 - 2 * g)], K["w"] if sgn > 0 else sec_hi)
    _comp(c, tr, out)
    # torso gold trim + core cavity
    gt = Canvas(W, H)
    gt.line([P(-17, -20), P(-4, -14), P(0, -17), P(4, -14), P(17, -20)], K["g1"], 2)
    gt.line([P(-14, -6), P(-8, -3), P(0, -6), P(8, -3), P(14, -6)], K["g1"], 2)
    gt.px(*[int(round(v)) for v in P(0, -15)], K["g2"]); gt.px(*[int(round(v)) for v in P(0, -5)], K["g2"])
    # cavity: cracked oval window
    cav = [(cx - 12, cy - 10), (cx - 5, cy - 16), (cx + 4, cy - 16), (cx + 13, cy - 10), (cx + 14, cy + 0), (cx + 8, cy + 9), (cx - 1, cy + 11), (cx - 10, cy + 6), (cx - 14, cy - 2)]
    gt.poly(cav, K["v0"])
    gt.poly([(cx - 9, cy - 8), (cx - 3, cy - 13), (cx + 4, cy - 13), (cx + 9, cy - 9), (cx + 4, cy - 4), (cx - 4, cy - 3)], K["gl0"])
    # crack lines radiating from the core
    for k, pts in enumerate([[P(-12, -10), P(-18, -16), P(-17, -22)], [P(13, -9), P(19, -12), P(20, -19)],
                             [P(14, 2), P(20, 6), P(21, -2)], [P(-13, 2), P(-19, 8), P(-17, 13)], [P(8, 9), P(12, 16), P(8, 20)]]):
        gt.line(pts, sec if k % 2 else K["gl4"], 1)
        gt.px(*[int(round(v)) for v in pts[-1]], sec_hi if k % 2 else K["w"])
    _comp_keep = Canvas(W, H)  # (cavity must sit on top of torso outline)
    _comp_keep.img.alpha_composite(gt.img)
    # paste only cavity pixels inside torso footprint: simply composite gt on c
    c.img.alpha_composite(_comp_keep.img)
    # core orb
    corx = cx + math.sin(t * math.tau) * 0.8
    cory = cy - 2.4 + math.cos(t * math.tau) * 1.0 - g * 1.2
    _orb(c, corx, cory, 5.2 + 1.8 * g, K["gl2"] if not phas else K["m1"], sec, sec_hi, 0.85 + 0.3 * g, seed=5 + i, rays=int(4 + 8 * g))
    # orbiting micro-shards around core
    for k in range(6):
        aa = k / 6 * math.tau + t * math.tau * (1.2 if anim != "special" else 2.0) + i * 0.2
        rr = 14 + 4 * g + (k % 2) * 4
        sx_, sy_ = corx + math.cos(aa) * rr, cory + math.sin(aa) * rr * 0.55
        c.poly([(sx_, sy_ - 2.6), (sx_ + 1.8, sy_), (sx_, sy_ + 2.6), (sx_ - 1.8, sy_)], K["gl3"] if k % 2 else (sec if k % 2 else K["gl2"]))
        c.px(sx_, sy_ - 0.6, K["w"] if k % 3 == 0 else sec_hi)
    if sp > 0.5 or phas:
        star4(c, int(corx), int(cory), 5 + int(4 * g), K["star"], sec, 235)

    # ---- floating shard pauldrons
    pl = Canvas(W, H)
    for sgn in (-1, 1):
        shx, shy = cx + sgn * 23, cy - 20 + math.sin(t * math.tau + sgn) * 1.6 - g * 2
        # main shard cluster
        pl.poly([(shx - sgn * 10, shy + 6), (shx - sgn * 2, shy - 12), (shx + sgn * 12, shy - 8), (shx + sgn * 16, shy + 2), (shx + sgn * 6, shy + 10)], K["gl1"] if sgn < 0 else K["gl2"])
        pl.poly([(shx - sgn * 2, shy - 12), (shx + sgn * 12, shy - 8), (shx + sgn * 6, shy - 1), (shx - sgn * 2, shy - 4)], K["gl3"] if sgn > 0 else K["gl2"])
        pl.line([(shx - sgn * 9, shy + 5), (shx - sgn * 2, shy - 11), (shx + sgn * 11, shy - 8)], K["gl4"] if sgn > 0 else K["gl3"], 2)
        pl.line([(shx - sgn * 2, shy - 4), (shx + sgn * 6, shy - 1), (shx + sgn * 15, shy + 2)], K["g1"], 2)
        pl.px(shx + sgn * 4, shy - 4, K["w"]); pl.px(shx + sgn * 10, shy - 6, sec_hi)
        # floating secondary spikes
        for k, (ox, oy, ll) in enumerate(((sgn * 8, -17, 7), (sgn * 19, -12, 6), (sgn * 22, 3, 5))):
            qx = shx + ox + math.sin(t * math.tau + k + sgn) * 1.5
            qy = shy + oy + math.cos(t * math.tau + k) * 1.5
            pl.poly([(qx, qy - ll), (qx + 2.8, qy), (qx, qy + ll * 0.8), (qx - 2.8, qy)], K["gl3"] if k % 2 else K["gl2"])
            pl.px(qx, qy - ll * 0.5, K["w"] if k == 0 else sec)
    _comp(c, pl, out)

    # ---- back arm (left): open hand, conjuring a small clock sigil
    ba = Canvas(W, H)
    s_l = (cx - 21, cy - 14)
    if anim == "special" or phas:
        h_l = (s_l[0] - 17 - 5 * g, s_l[1] - 18 - 14 * g)
    elif anim == "attack":
        h_l = (s_l[0] - 12 - 4 * a, s_l[1] + 6 - 8 * a)
    elif dmg:
        h_l = (s_l[0] - 15, s_l[1] + 12)
    elif death:
        h_l = (s_l[0] - 13, s_l[1] + 14 + death * 14)
    else:
        h_l = (s_l[0] - 11, s_l[1] + 20 + math.sin(t * math.tau + 1) * 2)
    e_l = ik(s_l, h_l, 20, 20, 1.0)
    _seg(ba, s_l, e_l, 5.0, 4.2, K["gl1"], K["gl2"], K["v2"])
    _seg(ba, e_l, h_l, 4.2, 3.4, K["gl1"], K["gl2"], K["v2"])
    # elbow ring
    for q in range(10):
        qa = q / 10 * math.tau
        ba.px(e_l[0] + math.cos(qa) * 4.4, e_l[1] + math.sin(qa) * 4.4, K["g2"])
    ba.px(e_l[0], e_l[1], K["gl4"])
    # palm & spindly fingers
    ba.ellipse((h_l[0] - 4, h_l[1] - 4, h_l[0] + 4, h_l[1] + 4), K["gl3"])
    ba.px(h_l[0] - 1, h_l[1] - 1, K["w"])
    for k in range(4):
        aa = [-2.75, -2.3, -1.85, -1.4][k] + (0.25 if anim in ("special", "phase") else 0.0) + (a * 0.3 if anim == "attack" else 0.0)
        L = 11 if k in (1, 2) else 9
        p1 = (h_l[0] + math.cos(aa) * L * 0.55, h_l[1] + math.sin(aa) * L * 0.55 - 1)
        p2 = (h_l[0] + math.cos(aa) * L, h_l[1] + math.sin(aa) * L)
        ba.line([h_l, p1, p2], K["gl2"], 2)
        ba.px(p2[0], p2[1], K["w"] if k % 2 else sec_hi)
    _comp(c, ba, out)
    # conjured mini clock sigil above the left hand
    if anim in ("idle", "special", "phase") or phas or i % 2 == 0:
        sx_, sy_ = h_l[0] - 4, h_l[1] - 16
        rr = (6 + 2 * math.sin(t * math.tau)) if anim == "idle" else (8 + 5 * sp + 4 * g)
        _ring(ba, sx_, sy_, rr, rr, K["g2"], sec_hi, 1, t * math.tau, 1, gap_every=5)
        ba.line([(sx_, sy_), (sx_ + math.cos(t * math.tau * 2) * rr * 0.7, sy_ + math.sin(t * math.tau * 2) * rr * 0.7)], K["gl4"], 1)
        ba.line([(sx_, sy_), (sx_ + math.cos(-t * math.tau * 3) * rr * 0.5, sy_ + math.sin(-t * math.tau * 3) * rr * 0.5)], sec_hi, 1)
        glow(c, sx_, sy_, rr * 2.2, K["gl3"], 0.22, 3, seed=11 + i)

    # ---- front arm (right): long blade-hand (clock hand sword)
    sh_r = (cx + 21, cy - 14)
    if anim == "attack":
        wang = lerp(-2.6, 0.85, min(1.0, a * 1.15)) if i % 6 >= 2 else lerp(-1.15, -2.6, a / 0.45 if a < 0.45 else 1.0)
        hx, hy = sh_r[0] + 8 + a * 14, sh_r[1] + 8 - 12 * math.sin(min(1.0, a) * math.pi) + 8 * max(0.0, a - 0.55) * 2
    elif anim == "special" or phas:
        wang = -1.62 + math.sin(t * math.tau) * 0.05
        hx, hy = sh_r[0] + 10 + 2 * sp, sh_r[1] + 2 - 16 * g
    elif dmg:
        wang = -0.75; hx, hy = sh_r[0] + 5, sh_r[1] + 12
    elif death:
        wang = -0.85 + death * 0.9; hx, hy = sh_r[0] + 6 + death * 10, sh_r[1] + 10 + death * 16
    else:
        wang = -1.3 + math.sin(t * math.tau + 0.3) * 0.04
        hx, hy = sh_r[0] + 10, sh_r[1] + 9 + math.sin(t * math.tau) * 1.5
    hand = (hx, hy)
    dx, dy = math.cos(wang), math.sin(wang)
    nx, ny = -dy, dx
    wc = Canvas(W, H)
    butt = (hx - dx * 22, hy - dy * 22)
    tip = (hx + dx * 58, hy + dy * 58)
    # shaft (clock hand)
    wc.line([butt, tip], K["gl2"], 6)
    wc.line([butt, tip], K["gl3"], 2)
    wc.line([(butt[0] + nx, butt[1] + ny), (tip[0] + nx * 0.4, tip[1] + ny * 0.4)], K["w"], 1)
    # counterweight ring at butt
    for q in range(14):
        qa = q / 14 * math.tau
        wc.px(butt[0] + math.cos(qa) * 6 - dx * 2, butt[1] + math.sin(qa) * 6 - dy * 2, K["g2"] if q % 2 else K["g1"])
    wc.ellipse((butt[0] - dx * 2 - 1.8, butt[1] - dy * 2 - 1.8, butt[0] - dx * 2 + 1.8, butt[1] - dy * 2 + 1.8), sec_hi)
    # arrow-blade tip (like a clock hand pointing)
    mid = (hx + dx * 34, hy + dy * 34)
    wc.poly([add(mid, (nx * 8, ny * 8)), add(mid, (nx * 2.5, ny * 2.5)), tip, add(mid, (-nx * 2.5, -ny * 2.5)), add(mid, (-nx * 8, -ny * 8))], K["gl3"])
    wc.poly([add(mid, (nx * 7, ny * 7)), tip, add(mid, (-nx * 1, -ny * 1))], K["gl4"])
    wc.line([add(mid, (nx * 2, ny * 2)), tip], K["w"], 1)
    wc.line([lerp(mid, tip, 0.25), tip], sec, 1)
    wc.px(tip[0], tip[1], K["w"])
    # small gear notches behind the blade
    for k in range(4):
        q = lerp(mid, tip, 0.1 + k * 0.2)
        for sgn in (-1, 1):
            wc.line([(q[0] + nx * sgn * 5, q[1] + ny * sgn * 5), (q[0] + nx * sgn * 9 - dx * 1.5, q[1] + ny * sgn * 9 - dy * 1.5)], K["g2"] if k % 2 else K["gl3"], 2)
    if g > 0.3:
        wc.line([lerp(mid, tip, 0.1), tip], with_alpha(sec_hi, int(120 + 120 * g)), 2)
    _comp(c, wc, out, 2)

    if anim == "attack" and i % 6 in (2, 3, 4):
        cxm, cym = sh_r[0] + 4, sh_r[1] + 18
        if i % 6 == 2:
            _slash(c, cxm, cym, 58, -2.5, -0.45, K["w"], sec, K["gl2"], 11, 220)
        elif i % 6 == 3:
            _slash(c, cxm + 2, cym - 2, 64, -2.25, 0.9, K["w"], sec, K["gl2"], 15, 255)
            _slash(c, cxm + 2, cym - 2, 54, -2.05, 0.7, K["g2"], K["g1"], K["g0"], 5, 235)
            for k in range(4):
                star4(c, int(cxm + 30 + k * 9), int(cym + 8 + k * 9), 3, K["w"], sec, 230)
        else:
            _slash(c, cxm + 2, cym + 2, 62, -0.55, 1.1, K["w"], sec, K["gl2"], 9, 170)
        star4(c, int(cxm + 44), int(cym + 30), 6, K["w"], sec, 245)

    # front arm
    ac = Canvas(W, H)
    e_r = ik(sh_r, hand, 20, 20, -1.0)
    _seg(ac, sh_r, e_r, 5.2, 4.4, K["gl2"], K["gl3"], K["gl1"])
    _seg(ac, e_r, hand, 4.4, 3.6, K["gl2"], K["gl3"], K["gl1"])
    for q in range(10):
        qa = q / 10 * math.tau
        ac.px(e_r[0] + math.cos(qa) * 4.8, e_r[1] + math.sin(qa) * 4.8, K["g2"])
    ac.px(e_r[0], e_r[1], K["w"])
    ac.ellipse((hand[0] - 4.4, hand[1] - 4, hand[0] + 4.4, hand[1] + 4.4), K["gl3"])
    ac.ellipse((hand[0] - 2.4, hand[1] - 2.4, hand[0] + 2, hand[1] + 2), K["gl4"])
    ac.px(hand[0] - 0.6, hand[1] - 0.6, K["w"])
    _comp(c, ac, out)

    # ---- head: cracked porcelain mask with void eyes + shard crown
    hd = Canvas(W, H)
    hx, hy = head
    # neck
    hd.rect((hx - 4, hy + 9, hx + 4, hy + 18), K["v2"])
    hd.line([(hx - 3, hy + 12), (hx + 3, hy + 12)], K["gl2"], 1)
    # mask silhouette â€” smooth oval tapering to chin, tilted slightly
    face = [(hx - 11, hy - 6), (hx - 7, hy - 13), (hx + 2, hy - 15), (hx + 10, hy - 11), (hx + 13, hy - 2), (hx + 11, hy + 6), (hx + 5, hy + 12), (hx - 1, hy + 14), (hx - 7, hy + 10), (hx - 11, hy + 3)]
    hd.poly(face, K["gl4"])
    # shading side / highlights
    hd.poly([(hx - 10, hy - 5), (hx - 6, hy - 12), (hx + 1, hy - 14), (hx + 6, hy - 11), (hx + 1, hy - 6), (hx - 5, hy - 4)], K["w"])
    hd.poly([(hx + 4, hy - 11), (hx + 10, hy - 10), (hx + 12, hy - 2), (hx + 10, hy + 6), (hx + 5, hy + 11), (hx + 5, hy + 2), (hx + 8, hy - 3)], K["gl3"])
    hd.poly([(hx - 6, hy + 9), (hx - 1, hy + 13), (hx + 5, hy + 11), (hx + 3, hy + 6), (hx - 2, hy + 7)], K["si"])
    hd.line([(hx - 10, hy + 2), (hx - 6, hy + 9), (hx - 1, hy + 13), (hx + 5, hy + 11), (hx + 10, hy + 6)], K["gl2"], 1)
    # left eye: glowing cyan crescent; right eye: weeping crack filled with magenta
    hd.poly([(hx - 8, hy - 2), (hx - 1, hy - 3.4), (hx - 2, hy + 1.4), (hx - 7, hy + 1.2)], K["v0"])
    hd.poly([(hx + 3, hy - 3.4), (hx + 10, hy - 2), (hx + 9, hy + 1.4), (hx + 4, hy + 1.4)], K["v0"])
    # brow crack (re-opens wider in phase)
    hd.line([(hx - 2, hy - 14), (hx + 1, hy - 9), (hx - 1, hy - 6), (hx + 2, hy - 3.5), (hx + 1, hy + 2), (hx + 4, hy + 6), (hx + 3, hy + 11)], K["v1"] if not phas else sec, 1)
    hd.line([(hx + 1, hy - 9), (hx + 6, hy - 12)], K["v1"], 1)
    hd.line([(hx - 1, hy - 6), (hx - 5, hy - 9)], K["v1"], 1)
    # small mouth seam
    hd.line([(hx - 2, hy + 8.4), (hx + 1, hy + 9), (hx + 4, hy + 8)], K["gl2"], 1)
    # crown of floating shards / broken halo crown
    crown = [(-10, -14, -16, -31, 4.2), (-3, -15, -4, -40, 5.0), (4, -15, 9, -37, 4.6), (10, -13, 19, -28, 4.0)]
    for k, (bx0, by0, tx, ty, wdt) in enumerate(crown):
        wob = math.sin(t * math.tau + k) * 1.2
        p0 = (hx + bx0, hy + by0); p1 = (hx + tx + wob, hy + ty - 2 * g)
        px_, py_ = -(p1[1] - p0[1]), (p1[0] - p0[0])
        ll = math.hypot(px_, py_) or 1.0
        px_, py_ = px_ / ll * wdt, py_ / ll * wdt
        hd.poly([(p0[0] + px_, p0[1] + py_), p1, (p0[0] - px_, p0[1] - py_)], K["g1"] if k % 2 else K["g2"])
        hd.line([p0, p1], K["g2"] if k % 2 else K["w"], 1)
        hd.px(p1[0], p1[1], sec_hi if k % 2 else K["w"])
        hd.px(lerp(p0, p1, 0.5)[0], lerp(p0, p1, 0.5)[1], K["gl3"])
    # tiny orbiting fragments beside the head
    for k in range(4):
        aa = k * 1.57 + t * math.tau * 0.7
        fx_, fy_ = hx + math.cos(aa) * 21, hy - 6 + math.sin(aa) * 12
        hd.poly([(fx_, fy_ - 3), (fx_ + 2, fy_), (fx_, fy_ + 3), (fx_ - 2, fy_)], K["gl3"] if k % 2 else K["gl2"])
        hd.px(fx_, fy_ - 0.6, sec_hi if k % 2 else K["w"])
    _comp(c, hd, out)
    # re-apply eye glow above outline
    if death < 0.6:
        ey1 = sec if not dmg else (255, 255, 255, 255)
        glow(c, hx - 4.5, hy - 0.8, 10 + 6 * g, K["c1"] if not phas else K["m1"], 0.34 + 0.2 * g, 4, seed=4 + i)
        c.poly([(hx - 7, hy - 1.6), (hx - 2, hy - 2.6), (hx - 2.8, hy + 0.8), (hx - 6.4, hy + 0.8)], K["c2"] if not phas else K["m2"])
        c.poly([(hx - 6, hy - 1), (hx - 3, hy - 1.6), (hx - 3.4, hy - 0.2), (hx - 5.4, hy - 0.2)], K["c3"] if not phas else K["m3"])
        c.px(hx - 4.2, hy - 0.8, K["w"])
        if phas or anim == "special" or death > 0.2:
            glow(c, hx + 6, hy - 0.6, 10 + 6 * g, K["m1"], 0.36 + 0.2 * g, 4, seed=6 + i)
        c.poly([(hx + 4, hy - 2.6), (hx + 9, hy - 1.6), (hx + 8.4, hy + 0.8), (hx + 4.8, hy + 0.8)], K["m2"])
        c.poly([(hx + 6, hy - 1.6), (hx + 8, hy - 1), (hx + 7.4, hy - 0.2), (hx + 6, hy - 0.2)], K["m3"] if phas or g > 0.4 else K["cr2"])
        c.px(hx + 6.8, hy - 0.8, K["w"])
        # light weeping from the cracked eye
        for k in range(2):
            wy = hy + 3 + k * 3 + (i % 3)
            c.px(hx + 4.6 - k * 0.4, wy, with_alpha(K["m2"], 200 - k * 50))
            if phas:
                c.line([(hx + 1, hy - 9), (hx - 1, hy - 6), (hx + 2, hy - 3.5), (hx + 1, hy + 2), (hx + 4, hy + 6)], K["m2"], 1)
                c.px(hx + 2, hy - 3.5, K["m3"])

    # ---- special: great clock dial of stopped time + shard storm
    if anim == "special" and sp > 0.2:
        import random as _r
        rr = _r.Random(i * 23 + 8)
        dcx, dcy = 72, 74
        R = 30 + 30 * sp
        # huge rotating dial rings
        for k in range(int(R * 1.5)):
            ang = k / (R * 1.5) * math.tau + sp * 2.6
            if k % 11 in (4, 5):
                continue
            px_, py_ = dcx + math.cos(ang) * R, dcy + math.sin(ang) * R
            c.px(px_, py_, sec_hi if k % 3 == 0 else (K["g2"] if k % 2 else K["c2"]))
            c.px(px_, py_ + 1, K["gl2"])
        for k in range(12):
            ang = k / 12 * math.tau - sp * 3.4
            r0 = R - (8 if k % 3 == 0 else 5)
            c.line([(dcx + math.cos(ang) * r0, dcy + math.sin(ang) * r0), (dcx + math.cos(ang) * R, dcy + math.sin(ang) * R)], K["g2"] if k % 3 == 0 else K["gl3"], 2 if k % 3 == 0 else 1)
        # hour & minute hands crossing at the centre
        for k, (rr2, spd, col) in enumerate(((R * 0.82, 1.0, K["w"]), (R * 0.58, -1.7, sec_hi), (R * 0.4, 2.4, K["g2"]))):
            ang = sp * spd * 5.0 + k * 2.1
            tipx, tipy = dcx + math.cos(ang) * rr2, dcy + math.sin(ang) * rr2
            bx_, by_ = dcx - math.cos(ang) * 8, dcy - math.sin(ang) * 8
            px_, py_ = -math.sin(ang) * 3, math.cos(ang) * 3
            c.poly([(tipx, tipy), (dcx + px_, dcy + py_), (bx_, by_), (dcx - px_, dcy - py_)], col)
        glow(c, dcx, dcy, R * 0.9, K["gl3"], 0.16 * sp + 0.06, 4, seed=i + 6)
        star4(c, dcx, dcy, 6 + int(5 * sp), K["w"], sec, 240)
        # shard rain spiralling outward
        for k in range(26):
            ang = rr.random() * math.tau
            rad = 24 + sp * 62 + rr.random() * 14
            px_, py_ = dcx + math.cos(ang) * rad, 76 + math.sin(ang) * rad * 0.78
            if 5 <= px_ < 139 and 5 <= py_ < 139:
                ll = 2.5 + rr.random() * 4.0
                tx_, ty_ = math.cos(ang), math.sin(ang)
                c.poly([(px_ + tx_ * ll, py_ + ty_ * ll), (px_ - ty_ * ll * 0.5, py_ + tx_ * ll * 0.5), (px_ - tx_ * ll * 0.7, py_ - ty_ * ll * 0.7), (px_ + ty_ * ll * 0.5, py_ - tx_ * ll * 0.5)],
                       K["gl3"] if k % 3 else (K["m2"] if k % 2 else K["c2"]))
                c.px(px_, py_, K["w"])
    if phas:
        _ring(c, 72, 74, 48 + (i % 6) * 4, 46 + (i % 6) * 4, K["m2"], K["m3"], 2, i * 0.5, 2, gap_every=6)
        _ring(c, 72, 74, 36 + (i % 6) * 3, 34 + (i % 6) * 3, K["c2"], K["c3"], 2, -i * 0.6, 2, gap_every=5)
        glow(c, 72, 76, 52, K["m1"] if i > 1 else K["c1"], 0.16 + 0.08 * (i == 3), 5, seed=i + 12)
        if i == 3:
            arr = c.arr().astype(np.float32)
            m = arr[..., 3] > 0
            arr[m, :3] = arr[m, :3] * 0.3 + 255 * 0.7
            c.set_arr(np.clip(arr, 0, 255).astype(np.uint8))
            for k in range(16):
                ang = k / 16 * math.tau
                c.line([(72 + math.cos(ang) * 18, 76 + math.sin(ang) * 18), (72 + math.cos(ang) * 74, 76 + math.sin(ang) * 74)], K["m3"] if k % 2 else K["c3"], 2)
    if death:
        c.img = _defeat_fx(c, death, K, seed=97, col=K["gl2"], hi=K["w"])
    return c


# ===========================================================================
# 7. ETERNAL KING â€” Last Hour (final boss)
# ===========================================================================
def draw_eternal_king(anim, i, n):
    t, a, sp, phas, death, dmg = _anim_params(anim, i, n)
    K = dict(v0=LH["VOID0"], v1=LH["VOID1"], v2=LH["VOID2"], v3=LH["VOID3"],
             m0=LH["MARBLE0"], m1=LH["MARBLE1"], m2=LH["MARBLE2"], m3=LH["MARBLE3"], m4=LH["MARBLE4"], m5=LH["MARBLE5"],
             g0=LH["GOLD0"], g1=LH["GOLD1"], g2=LH["GOLD2"], g3=LH["GOLD3"],
             r0=LH["CRIMSON0"], r1=LH["CRIMSON1"], r2=LH["CRIMSON2"], r3=LH["CRIMSON3"],
             c0=LH["CYAN0"], c1=LH["CYAN1"], c2=LH["CYAN2"], c3=LH["CYAN3"],
             co0=LH["COSMIC0"], co1=LH["COSMIC1"], co2=LH["COSMIC2"], co3=LH["COSMIC3"],
             s0=LH["STAR0"], s1=LH["STAR1"], s2=LH["STAR2"], sh=LH["SHADOW"], out=LH["OUT"])
    out = K["out"]
    c = Canvas(W, H)
    g = max(a, sp, 1.0 if phas else 0.0)
    bob = math.sin(t * math.tau) * 1.8 if anim == "idle" else 0.0
    stride = math.sin(t * math.tau) * 8.0 if anim == "move" else 0.0
    if anim == "move":
        bob = -abs(math.sin(t * math.tau)) * 4.0
    if anim == "attack":
        bob = -3.0 * math.sin(a * math.pi) + 1.5
    if anim == "special":
        bob = -7.0 * sp
    if dmg:
        bob = 3.0
    if phas:
        bob = -5.0 - 6.0 * math.sin(min(1.0, (i + 1) / 3.5) * math.pi)
    if death:
        bob = death * 22.0
    lean = 0.05 + 0.15 * a - 0.2 * sp - (0.28 if dmg else 0.0) + death * 0.5 - (0.05 if phas else 0.0)
    hip = (72 + a * 4 - sp * 3 + stride * 0.25 + death * 3, 94 + bob)
    sh = add(hip, rot((0, -37), lean))
    hc = add(sh, rot((1, -17), lean))
    sec = K["r2"] if phas else K["c2"]
    sec_hi = K["r3"] if phas else K["c3"]

    # ---- grand celestial clock halo behind
    hl = Canvas(W, H)
    hx, hy = 72 + (hc[0] - 72) * 0.4, 54 + bob * 0.6 + death * 10
    rot1 = t * math.tau * 0.2 + sp * 1.4 + (i * 0.3 if phas else 0.0)
    rot2 = -t * math.tau * 0.4 - a * 1.5
    R = 60 + 3 * g
    if death < 0.7:
        for k in range(60):
            ang = k / 60 * math.tau + rot1
            if k % 15 in (6, 7):
                continue
            px_, py_ = hx + math.cos(ang) * R, hy + math.sin(ang) * R
            hl.px(px_, py_, K["g2"] if k % 2 else K["g1"])
            hl.px(px_, py_ + 1, K["g0"])
            if k % 5 == 0:
                hl.px(px_, py_ - 1, K["g3"] if g > 0.3 else K["g2"])
        # inner crimson/cosmic ring
        for k in range(44):
            ang = k / 44 * math.tau + rot2
            if k % 11 in (4, 5):
                continue
            px_, py_ = hx + math.cos(ang) * (R - 9), hy + math.sin(ang) * (R - 9)
            hl.px(px_, py_, sec if k % 2 else K["g3"])
        # numeral ticks (12 big, gold with crimson core in phase)
        for k in range(12):
            ang = k / 12 * math.tau + rot1
            r0, r1 = R - 16, R - 10
            p0 = (hx + math.cos(ang) * r0, hy + math.sin(ang) * r0)
            p1 = (hx + math.cos(ang) * r1, hy + math.sin(ang) * r1)
            hl.line([p0, p1], K["g2"] if k % 3 == 0 else K["g3"], 2)
            hl.px(p1[0], p1[1], sec_hi if k % 3 == 0 else K["s2"])
            if k % 3 == 0:
                hl.line([(p0[0] - (p1[1] - p0[1]) * 0.35, p0[1] + (p1[0] - p0[0]) * 0.35), p0], K["g2"], 1)
                hl.line([(p0[0] + (p1[1] - p0[1]) * 0.35, p0[1] - (p1[0] - p0[0]) * 0.35), p0], K["g2"], 1)
        # sweeping clock hands
        for k, (rr, spd, col, wd) in enumerate(((R - 22, 4.0, K["g2"], 3), (R - 30, -6.5, sec_hi, 2))):
            ang = k * 2.2 + rot1 * spd
            tipx, tipy = hx + math.cos(ang) * rr, hy + math.sin(ang) * rr
            bx_, by_ = hx - math.cos(ang) * 8, hy - math.sin(ang) * 8
            px_, py_ = -math.sin(ang), math.cos(ang)
            hl.poly([(tipx, tipy), (hx + px_ * wd, hy + py_ * wd), (bx_, by_), (hx - px_ * wd, hy - py_ * wd)], col)
            hl.px(tipx, tipy, K["s2"])
        hl.ellipse((hx - 6, hy - 6, hx + 6, hy + 6), K["g1"])
        hl.ellipse((hx - 4, hy - 4, hx + 4, hy + 4), K["g2"])
        hl.ellipse((hx - 2, hy - 2, hx + 2, hy + 2), sec_hi if g > 0.4 else K["g3"])
        # star dust around halo
        import random as _r
        rr = _r.Random(5)
        for k in range(18):
            ang = rr.random() * math.tau; rad = R - 20 + rr.random() * 34
            sx_, sy_ = hx + math.cos(ang) * rad, hy + math.sin(ang) * rad
            tw = (k + i) % 3
            hl.px(sx_, sy_, K["s2"] if tw == 0 else (K["co3"] if tw == 1 else K["g3"]))
    _comp(c, hl, out, 1)

    # ---- six ethereal wings: blades of night with gold edges & crimson eyes
    wg = Canvas(W, H)
    if death < 0.55:
        for sgn in (-1, 1):
            for k in range(3):
                base_ang = (-1.05 + k * 0.55) if sgn > 0 else (math.pi + 1.05 - k * 0.55)
                flap = math.sin(t * math.tau + k * 0.8) * 0.08 + (0.16 * g if sgn > 0 else -0.16 * g)
                ang = base_ang + (flap if sgn > 0 else -flap) - death * 0.4 * sgn
                L = 42 + k * 8 + 8 * g
                p0 = (sh[0] + sgn * 16, sh[1] + 2 + k * 7)
                # curve the wing: two segments with a mid bend
                bend = 0.22 * sgn
                pm = (p0[0] + math.cos(ang) * L * 0.55, p0[1] + math.sin(ang) * L * 0.55)
                p1 = (pm[0] + math.cos(ang + bend * sgn) * L * 0.5, pm[1] + math.sin(ang + bend * sgn) * L * 0.5)
                nx, ny = -math.sin(ang), math.cos(ang)
                wid = 11 - k * 2.2
                pts = [p0, (pm[0] + nx * wid * 0.5, pm[1] + ny * wid * 0.5), p1,
                       (pm[0] - nx * wid * 0.8, pm[1] - ny * wid * 0.8)]
                wg.poly(pts, K["co0"] if k != 1 else K["v2"])
                wg.poly([p0, (pm[0] + nx * wid * 0.45, pm[1] + ny * wid * 0.45), pm, (pm[0] - nx * 1, pm[1] - ny * 1)], K["co1"] if k != 1 else K["v3"])
                wg.line([p0, (pm[0] + nx * wid * 0.5, pm[1] + ny * wid * 0.5), p1], K["g2"], 2)
                wg.line([p0, (pm[0] - nx * wid * 0.8, pm[1] - ny * wid * 0.8), p1], K["g1"], 2)
                wg.line([p0, pm, p1], K["g3"] if k == 0 else K["co2"], 1)
                wg.px(p1[0], p1[1], K["s2"] if k % 2 == 0 else sec_hi)
                # feather barbs along the trailing edge
                for j in range(5):
                    q = lerp(p0, pm, 0.2 + j * 0.17)
                    wg.line([q, (q[0] - nx * (wid + 3 + j), q[1] - ny * (wid + 3 + j))], K["g1"] if j % 2 else K["g0"], 2)
                    wg.px(q[0] - nx * (wid + 4 + j), q[1] - ny * (wid + 4 + j), K["g2"] if j % 2 == 0 else sec)
                # star field inside wing
                for j in range(4):
                    q = lerp(p0, p1, 0.25 + j * 0.18)
                    off = (j % 2 * 2 - 1) * 2.4
                    wg.px(q[0] + nx * off, q[1] + ny * off, K["s2"] if j % 2 else K["co3"])
                # crimson eye sigil at the bend
                ex_, ey_ = lerp(pm, p1, 0.3)
                wg.ellipse((ex_ - 3, ey_ - 2, ex_ + 3, ey_ + 2), K["r1"])
                wg.px(ex_, ey_, sec_hi); wg.px(ex_ - 1, ey_, K["g3"]); wg.px(ex_ + 1, ey_, K["g3"])
    _comp(c, wg, out, 1)

    # ---- sweeping cosmic cape behind
    cp = Canvas(W, H)
    if death < 0.8:
        cap_sw = 7.0 + sp * 7.0 + a * 5.0 + (5.0 if dmg else 0.0) + death * 8.0 + math.sin(t * math.tau + 0.3) * 2.5
        top = (sh[0] - 16, sh[1] - 2)
        cpts = [top,
                (sh[0] - 34 - cap_sw * 0.3, sh[1] + 14),
                (hip[0] - 50 - cap_sw * 0.6, hip[1] + 2 - a * 3),
                (hip[0] - 62 - cap_sw, hip[1] + 30 - a * 4 + death * 10),
                (hip[0] - 52 - cap_sw * 0.8, hip[1] + 24 - a * 4),
                (hip[0] - 46 - cap_sw * 0.9, hip[1] + 48 - a * 5 + death * 16),
                (hip[0] - 36 - cap_sw * 0.6, hip[1] + 30 - a * 4),
                (hip[0] - 30 - cap_sw * 0.7, hip[1] + 44 - a * 4 + death * 10),
                (hip[0] - 22 - cap_sw * 0.4, hip[1] + 22 - a * 3),
                (hip[0] - 12, hip[1] + 5)]
        cp.poly(cpts, K["v1"])
        cp.poly([top, cpts[1], lerp(cpts[2], cpts[8], 0.45), cpts[7], cpts[8], (hip[0] - 8, hip[1] + 4)], K["co0"])
        cp.poly([top, cpts[1], lerp(top, cpts[2], 0.7), cpts[8], (hip[0] - 10, hip[1] + 2)], K["co1"])
        # gold border & crimson inner lining edge
        cp.line([top, cpts[1], cpts[2], cpts[3]], K["g1"], 3)
        cp.line([top, cpts[1], cpts[2], cpts[3]], K["g2"], 1)
        cp.line([top, cpts[1], cpts[2], cpts[3]], K["g3"] if g > 0.4 else K["g2"], 1)
        cp.line([cpts[3], cpts[4], cpts[5], cpts[6], cpts[7], cpts[8]], K["r1"], 2)
        cp.line([cpts[2], lerp(cpts[2], cpts[7], 0.5), cpts[8]], K["r0"], 2)
        # constellations on the cape
        stars = [(-34, 16), (-44, 30), (-52, 44), (-38, 40), (-28, 30), (-48, 14), (-58, 34), (-42, 52), (-26, 46)]
        rr_s = np.random.default_rng(42)
        for k, (ox, oy) in enumerate(stars):
            sx_ = sh[0] + ox - cap_sw * 0.4 * (oy / 40.0)
            sy_ = sh[1] + oy + (-a * 4 + death * 10) * (oy / 44.0)
            tw = (k + i) % 4
            if tw == 0:
                star4(cp, int(sx_), int(sy_), 2, K["s1"], K["s0"], 240)
            else:
                cp.px(sx_, sy_, K["s2"] if tw == 1 else (K["co3"] if tw == 2 else K["g3"]))
                if tw == 1:
                    cp.px(sx_ + 1, sy_, K["s1"]); cp.px(sx_, sy_ + 1, K["co2"]); cp.px(sx_ - 1, sy_, K["co2"]); cp.px(sx_, sy_ - 1, K["co2"])
        # connecting constellation lines
        cp.line([(sh[0] - 28, sh[1] + 30), (sh[0] - 38 - cap_sw * 0.2, sh[1] + 40), (sh[0] - 52 - cap_sw * 0.4, sh[1] + 44)], with_alpha(K["co2"], 170), 1)
        cp.line([(sh[0] - 34 - cap_sw * 0.1, sh[1] + 16), (sh[0] - 48 - cap_sw * 0.2, sh[1] + 14), (sh[0] - 58 - cap_sw * 0.3, sh[1] + 34)], with_alpha(K["co2"], 170), 1)
    _comp(c, cp, out)

    # ---- legs: black marble greaves with gold filigree
    lg = Canvas(W, H)
    fb = (58 - stride, 131 + bob * 0.2)
    ff = (88 + stride, 131 + bob * 0.2)
    if anim == "attack":
        fb = (54, 131); ff = (93, 131)
    if anim == "special" or phas:
        fb = (60, 131); ff = (86, 131)
    if death:
        fb = (51, 131); ff = (96, 131)
    _leg(lg, add(hip, (-11, 0)), fb, 10.5, K["m1"], K["m2"], K["v1"], out, -1.0, 29, 29, K["m0"], K["m3"])
    _leg(lg, add(hip, (11, 0)), ff, 11.5, K["m2"], K["m3"], K["m1"], out, -1.0, 29, 29, K["m1"], K["m4"])
    # gold knee crests & greave lines
    for foot, sgn in ((fb, -1), (ff, 1)):
        lg.line([(foot[0] - 5, foot[1] - 12), (foot[0] + 7, foot[1] - 10)], K["g1"], 2)
        lg.line([(foot[0] - 4, foot[1] - 9), (foot[0] + 6, foot[1] - 7)], K["g0"], 1)
        lg.px(foot[0] + 5, foot[1] - 6, K["g2"])
        lg.poly([(foot[0] - 8, foot[1] - 8), (foot[0] - 11, foot[1] - 15), (foot[0] - 4, foot[1] - 10)], K["g1"])
        lg.px(foot[0] - 11, foot[1] - 15, K["g3"])
        # glowing seam
        lg.line([(foot[0] - 2, foot[1] - 32), (foot[0] + 1, foot[1] - 24), (foot[0] - 2, foot[1] - 16)], with_alpha(sec, int(150 + 100 * g)), 1)
        lg.px(foot[0] + 1, foot[1] - 24, sec_hi)
    _comp(c, lg, out)

    # ---- tassets, tabard & sash
    tb = Canvas(W, H)
    def P(x, y):
        return add(hip, rot((x, y), lean))
    tb.poly([P(-21, -3), P(-4, -3), P(-8, 24), P(-27, 17)], K["m1"])
    tb.poly([P(-17, 0), P(-8, 0), P(-11, 18), P(-22, 13)], K["m2"])
    tb.line([P(-25, 15), P(-9, 21)], K["g1"], 2); tb.line([P(-15, 2), P(-17, 15)], K["g1"], 1)
    tb.px(*[int(round(v)) for v in P(-16, 9)], K["g2"])
    tb.poly([P(4, -3), P(21, -3), P(27, 17), P(8, 24)], K["m2"])
    tb.poly([P(7, 0), P(17, 0), P(22, 13), P(11, 18)], K["m3"])
    tb.line([P(9, 21), P(25, 15)], K["g1"], 2); tb.line([P(15, 2), P(18, 16)], K["g2"], 1)
    tb.px(*[int(round(v)) for v in P(17, 9)], K["g3"])
    # long white-crimson tabard with hourglass sigil
    tab = [P(-9, -3), P(10, -3), P(13 + a * 4, 32), P(7, 28), P(4 + a * 3, 42), P(-1, 31), P(-7 + a * 2, 38), P(-11, 26)]
    tb.poly(tab, K["m4"])
    tb.poly([P(-5, 0), P(6, 0), P(8 + a * 3, 29), P(3 + a * 2, 34), P(-3, 24)], K["m5"])
    tb.poly([P(4, 4), P(9, 4), P(11 + a * 3, 28), P(7, 30)], K["m3"])
    tb.line([P(0, 3), P(3 + a * 3, 37)], K["g1"], 2)
    tb.line([P(-8, 26), P(3 + a * 2, 33), P(11 + a * 2, 29)], K["g2"], 1)
    # crimson hourglass sigil
    tb.poly([P(-5, 8), P(5, 8), P(0, 15)], K["r1"])
    tb.poly([P(0, 17), P(5, 24), P(-5, 24)], K["r2"])
    tb.line([P(-5, 8), P(5, 8)], K["g2"], 2); tb.line([P(-5, 24), P(5, 24)], K["g2"], 2)
    tb.px(*[int(round(v)) for v in P(0, 20)], K["g3"])
    _comp(c, tb, out)

    # ---- torso: void-black cuirass with chest clock
    tr = Canvas(W, H)
    tr.poly([P(-22, -2), P(22, -2), P(27, -34), P(-27, -34)], K["m1"])
    tr.poly([P(3, -2), P(22, -2), P(26, -33), P(6, -33)], K["m2"])
    tr.poly([P(15, -31), P(23, -31), P(20, -4), P(13, -4)], K["m3"])
    tr.poly([P(-27, -34), P(-21, -31), P(-17, -4), P(-22, -2)], K["v2"])
    tr.poly([P(-20, -31), P(-10, -28), P(-8, -8), P(-16, -6)], K["v3"])
    # collar / gorget
    tr.poly([P(-18, -34), P(0, -27), P(18, -34), P(12, -39), P(0, -33), P(-12, -39)], K["g1"])
    tr.line([P(-16, -35), P(0, -29), P(16, -35)], K["g3"], 2)
    tr.line([P(-12, -38), P(0, -33), P(12, -38)], K["g2"], 1)
    tr.px(*[int(round(v)) for v in P(0, -32)], K["r2"]); tr.px(*[int(round(v)) for v in P(0, -33)], K["r3"])
    # gold belt
    tr.line([P(-22, -3), P(22, -3)], K["g1"], 5)
    tr.line([P(-20, -4), P(20, -4)], K["g2"], 2)
    tr.poly([P(-5, -7), P(5, -7), P(4, 1), P(0, 4), P(-4, 1)], K["g2"])
    tr.poly([P(-2, -5), P(2, -5), P(2, 0), P(0, 2), P(-2, 0)], K["r1"])
    tr.px(*[int(round(v)) for v in P(0, -2)], K["r3"])
    # filigree on flanks
    for k in range(3):
        tr.line([P(-24 + k * 1.5, -26 + k * 7), P(-17 + k * 1.2, -22 + k * 7), P(-19 + k * 1.2, -15 + k * 7)], K["g1"], 1)
        tr.line([P(24 - k * 1.5, -28 + k * 7), P(18 - k * 1.2, -23 + k * 7), P(21 - k * 1.2, -17 + k * 7)], K["g2"], 1)
    # cracks glowing in phase
    if g > 0.05 or phas:
        for pts in ([P(-25, -14), P(-19, -11), P(-21, -6)], [P(23, -20), P(18, -16), P(21, -10)], [P(-13, -33), P(-9, -29), P(-12, -26)], [P(13, -4), P(9, -9), P(12, -13)]):
            tr.line(pts, with_alpha(sec, int(120 + 130 * g)), 2)
            tr.line(pts, with_alpha(sec_hi, int(80 + 130 * g)), 1)
    _comp(c, tr, out)
    # chest clock face (on top of outline)
    ccx_, ccy_ = P(0, -19)
    c.ellipse((ccx_ - 12, ccy_ - 12, ccx_ + 12, ccy_ + 12), K["g0"])
    c.ellipse((ccx_ - 10.5, ccy_ - 10.5, ccx_ + 10.5, ccy_ + 10.5), K["g1"])
    c.ellipse((ccx_ - 8.6, ccy_ - 8.6, ccx_ + 8.6, ccy_ + 8.6), K["g2"])
    c.ellipse((ccx_ - 7, ccy_ - 7, ccx_ + 7, ccy_ + 7), K["v0"] if not phas else K["r0"])
    c.ellipse((ccx_ - 6, ccy_ - 6, ccx_ + 6, ccy_ + 6), K["sh"])
    # ticks
    for k in range(12):
        ang = k / 12 * math.tau
        r0, r1 = (4.6 if k % 3 == 0 else 5.2), 6.4
        c.line([(ccx_ + math.cos(ang) * r0, ccy_ + math.sin(ang) * r0), (ccx_ + math.cos(ang) * r1, ccy_ + math.sin(ang) * r1)], K["g3"] if k % 3 == 0 else K["g2"], 1)
    # spinning hands
    ha1 = t * math.tau * 1.6 + i * 0.9 + sp * 5
    ha2 = -t * math.tau * 2.5 + i * 1.3 + a * 4
    c.line([(ccx_, ccy_), (ccx_ + math.cos(ha1) * 5.4, ccy_ + math.sin(ha1) * 5.4)], K["g3"], 2)
    c.line([(ccx_, ccy_), (ccx_ + math.cos(ha2) * 4.2, ccy_ + math.sin(ha2) * 4.2)], sec_hi, 1)
    c.px(ccx_, ccy_, K["s2"])
    glow(c, ccx_, ccy_, 17 + 8 * g, K["g1"] if not phas else K["r1"], 0.2 + 0.18 * g, 4, seed=3 + i)
    if sp > 0.4 or phas:
        star4(c, int(ccx_), int(ccy_), 5 + int(4 * g), K["s2"], sec_hi, 230)

    # ---- pauldrons: huge layered black-gold with sweeping crown horns
    pl = Canvas(W, H)
    for sgn in (-1, 1):
        pp = add(sh, rot((sgn * 26, -4), lean))
        # lower layer
        pl.poly([(pp[0] - sgn * 7, pp[1] - 8), (pp[0] + sgn * 6, pp[1] - 13), (pp[0] + sgn * 21, pp[1] - 6), (pp[0] + sgn * 23, pp[1] + 6),
                 (pp[0] + sgn * 12, pp[1] + 16), (pp[0] + sgn * 1, pp[1] + 10)], K["m1"])
        pl.poly([(pp[0] + sgn * 1, pp[1] - 8), (pp[0] + sgn * 8, pp[1] - 11), (pp[0] + sgn * 18, pp[1] - 6), (pp[0] + sgn * 13, pp[1] + 4), (pp[0] + sgn * 3, pp[1] + 2)], K["m2"])
        pl.poly([(pp[0] + sgn * 8, pp[1] - 10), (pp[0] + sgn * 16, pp[1] - 7), (pp[0] + sgn * 14, pp[1] + 1), (pp[0] + sgn * 9, pp[1] - 2)], K["m3"])
        pl.line([(pp[0] + sgn * 3, pp[1] - 10), (pp[0] + sgn * 8, pp[1] - 12), (pp[0] + sgn * 17, pp[1] - 8)], K["m4"], 2)
        # gold rim & rivets
        pl.line([(pp[0] + sgn * 2, pp[1] + 9), (pp[0] + sgn * 12, pp[1] + 14), (pp[0] + sgn * 22, pp[1] + 6)], K["g1"], 3)
        pl.line([(pp[0] + sgn * 4, pp[1] + 8), (pp[0] + sgn * 12, pp[1] + 12), (pp[0] + sgn * 20, pp[1] + 5)], K["g2"], 1)
        pl.px(pp[0] + sgn * 12, pp[1] + 2, K["g2"]); pl.px(pp[0] + sgn * 17, pp[1] + 1, K["r2"]); pl.px(pp[0] + sgn * 6, pp[1] + 6, sec_hi)
        # giant sweeping golden crown-spikes
        for k, (dx, hgt, splay) in enumerate(((5, 25, 3), (13, 31, 7), (20, 21, 11))):
            bx_ = pp[0] + sgn * dx
            tipx = bx_ + sgn * splay
            tipy = pp[1] - 12 - hgt
            pl.poly([(bx_ - 4, pp[1] - 9 + k * 2), (tipx, tipy), (bx_ + 4 + sgn * 1.5, pp[1] - 10 + k * 2)], K["g1"] if k % 2 else K["g0"])
            pl.poly([(bx_ - 3, pp[1] - 9 + k * 2), (tipx, tipy), (bx_ + 1, pp[1] - 9 + k * 2)], K["g2"] if k % 2 == 0 else K["g1"])
            pl.line([(bx_ - 1, pp[1] - 12 + k * 2), (tipx, tipy)], K["g3"], 1)
            pl.px(tipx, tipy, K["s2"] if k == 1 else K["g3"])
            pl.px(bx_ + sgn * 1, pp[1] - 12 - hgt * 0.45, sec_hi)
            # small crimson rune on the base of the spike
            pl.px(bx_, pp[1] - 7 + k, K["r2"])
        # gold chain links draping off
        for k in range(3):
            qx = pp[0] + sgn * (16 + k * 3); qy = pp[1] + 16 + k * 3
            pl.ellipse((qx - 2.4, qy - 2.4, qx + 2.4, qy + 2.4), K["g1"])
            pl.ellipse((qx - 1.2, qy - 1.2, qx + 1.2, qy + 1.2), K["m2"] if k < 2 else K["g2"])
    _comp(c, pl, out)

    # ---- back arm (left): lifted, commanding the hours â€” orbiting golden rings
    ab = Canvas(W, H)
    s_l = add(sh, rot((-26, 2), lean))
    if anim == "special" or phas:
        h_l = (s_l[0] - 20 - 6 * g, s_l[1] - 16 - 14 * g)
    elif anim == "attack":
        h_l = (s_l[0] - 14 - 4 * a, s_l[1] + 14 + 4 * a)
    elif dmg:
        h_l = (s_l[0] - 16, s_l[1] + 14)
    elif death:
        h_l = (s_l[0] - 14, s_l[1] + 20 + death * 14)
    else:
        h_l = (s_l[0] - 11, s_l[1] + 30 + math.sin(t * math.tau + 1) * 1.6)
    e_l = ik(s_l, h_l, 22, 22, 1.0)
    _seg(ab, s_l, e_l, 9.5, 8.2, K["m1"], K["m2"], K["v1"])
    _seg(ab, e_l, h_l, 8.2, 9.0, K["m2"], K["m3"], K["m1"])
    ab.ellipse((e_l[0] - 4.5, e_l[1] - 4.5, e_l[0] + 4.5, e_l[1] + 4.5), K["m2"])
    ab.ellipse((e_l[0] - 2, e_l[1] - 2, e_l[0] + 2, e_l[1] + 2), K["g2"]); ab.px(e_l[0], e_l[1], K["g3"])
    # gauntlet with gold claws
    ab.ellipse((h_l[0] - 8, h_l[1] - 7, h_l[0] + 8, h_l[1] + 8), K["m1"])
    ab.ellipse((h_l[0] - 6, h_l[1] - 6, h_l[0] + 4, h_l[1] + 2), K["m2"])
    ab.line([(h_l[0] - 6, h_l[1] - 2), (h_l[0] + 6, h_l[1] - 2)], K["g1"], 2)
    for k in range(3):
        aa = [-2.7, -2.15, -1.6][k] + (0.3 if anim in ("special", "phase") else 0.0)
        ab.line([(h_l[0] + 2, h_l[1] + 2), (h_l[0] + 2 + math.cos(aa) * 10, h_l[1] + 2 + math.sin(aa) * 10)], K["g1"], 2)
        ab.px(h_l[0] + 2 + math.cos(aa) * 10.6, h_l[1] + 2 + math.sin(aa) * 10.6, K["g3"] if g > 0.4 else K["g2"])
    ab.px(h_l[0], h_l[1] + 1, sec_hi)
    _comp(c, ab, out)
    # orbiting hour rings / motes around left hand
    if anim in ("special", "idle", "phase") or phas:
        ox_, oy_ = h_l[0] - 6, h_l[1] - 14 - 4 * g
        for k in range(3):
            rr = 5 + k * 3.4 + 2 * math.sin(t * math.tau + k)
            _ring(c, ox_, oy_, rr, rr * 0.62, K["g2"] if k % 2 == 0 else sec_hi, K["s2"], 1, t * math.tau * (1.2 + k * 0.5) * (1 if k % 2 == 0 else -1), 1, gap_every=4)
        _orb(c, ox_, oy_, 3.4 + 1.6 * math.sin(t * math.tau * 2), K["g1"], K["g2"], K["s2"], 1.0, seed=41 + i, rays=6)
        glow(c, ox_, oy_, 20 + 8 * g, sec_hi, 0.2 * (0.5 + g), 4, seed=i + 2)

    # ---- greatsword "Eternity's End" & front arm
    sh_r = add(sh, rot((26, 2), lean))
    if anim == "attack":
        if i % 6 <= 1:
            wang = lerp(-1.2, -2.75, a / 0.45 if a <= 0.45 else 1.0)
            hx, hy = sh_r[0] + 12, sh_r[1] - 6 - 8 * a
        else:
            wang = lerp(-2.75, 1.05, min(1.0, (a - 0.12) / 0.88) if a > 0.45 else 0.0)
            hx, hy = sh_r[0] + 12 + a * 12, sh_r[1] + 4 - 12 * math.sin(min(1.0, a) * math.pi) + 10 * max(0.0, a - 0.6) * 2
    elif anim == "special" or phas:
        wang = -1.57 + math.sin(t * math.tau) * 0.04
        hx, hy = sh_r[0] + 12, sh_r[1] + 2 - 14 * g
    elif dmg:
        wang = -0.95; hx, hy = sh_r[0] + 5, sh_r[1] + 12
    elif death:
        wang = -1.0 + death * 1.0; hx, hy = sh_r[0] + 7 + death * 10, sh_r[1] + 10 + death * 16
    else:
        wang = -1.35 + math.sin(t * math.tau + 0.3) * 0.03
        hx, hy = sh_r[0] + 11, sh_r[1] + 14 + math.sin(t * math.tau) * 1.2
    hand = (hx, hy)
    dx, dy = math.cos(wang), math.sin(wang)
    nx, ny = -dy, dx
    wc = Canvas(W, H)
    butt = (hx - dx * 28, hy - dy * 28)
    tip = (hx + dx * 84, hy + dy * 84)
    # grip
    wc.line([butt, (hx + dx * 12, hy + dy * 12)], K["g0"], 6)
    wc.line([butt, (hx + dx * 12, hy + dy * 12)], K["r1"], 3)
    for k in range(3):
        q = lerp(butt, (hx + dx * 12, hy + dy * 12), 0.2 + k * 0.3)
        wc.line([(q[0] - nx * 3, q[1] - ny * 3), (q[0] + nx * 3, q[1] + ny * 3)], K["g2"], 2)
    # pommel: hourglass / crimson gem
    wc.ellipse((butt[0] - 5.5, butt[1] - 5.5, butt[0] + 5.5, butt[1] + 5.5), K["g1"])
    wc.poly([(butt[0] - 3, butt[1] - 3), (butt[0] + 3, butt[1] - 3), (butt[0], butt[1]), (butt[0] + 3, butt[1] + 3), (butt[0] - 3, butt[1] + 3)], K["r1"])
    wc.px(butt[0], butt[1] - 2, K["r3"]); wc.px(butt[0], butt[1] + 2, K["r2"])
    # crossguard: golden gear with swept quillons
    gcx, gcy = hx + dx * 13, hy + dy * 13
    wc.line([(gcx + nx * 19 - dx * 4, gcy + ny * 19 - dy * 4), (gcx - dx * 2, gcy - dy * 2), (gcx - nx * 19 - dx * 4, gcy - ny * 19 - dy * 4)], K["g1"], 6)
    wc.line([(gcx + nx * 19 - dx * 4, gcy + ny * 19 - dy * 4), (gcx - dx * 2, gcy - dy * 2), (gcx - nx * 19 - dx * 4, gcy - ny * 19 - dy * 4)], K["g2"], 3)
    wc.line([(gcx + nx * 18 - dx * 5, gcy + ny * 18 - dy * 5), (gcx - dx * 3, gcy - dy * 3), (gcx - nx * 18 - dx * 5, gcy - ny * 18 - dy * 5)], K["g3"], 1)
    for sgn in (-1, 1):
        qx = gcx + nx * sgn * 21 - dx * 4; qy = gcy + ny * sgn * 21 - dy * 4
        wc.poly([(qx - nx * sgn * 3, qy - ny * sgn * 3), (qx + nx * sgn * 6 + dx * 5, qy + ny * sgn * 6 + dy * 5), (qx + nx * sgn * 3, qy + ny * sgn * 3)], K["g2"])
        wc.px(qx + nx * sgn * 6 + dx * 5, qy + ny * sgn * 6 + dy * 5, K["s2"] if g > 0.4 else K["g3"])
    wc.ellipse((gcx - 7, gcy - 7, gcx + 7, gcy + 7), K["g1"])
    wc.ellipse((gcx - 5, gcy - 5, gcx + 5, gcy + 5), K["v0"])
    wc.ellipse((gcx - 3, gcy - 3, gcx + 3, gcy + 3), K["r1"] if not phas else K["r2"])
    wc.px(gcx - 1, gcy - 1, K["r3"])
    # gear teeth on guard
    for k in range(8):
        aa = k / 8 * math.tau + t * 2.0
        wc.line([(gcx + math.cos(aa) * 7, gcy + math.sin(aa) * 7), (gcx + math.cos(aa) * 10.5, gcy + math.sin(aa) * 10.5)], K["g2"], 2)
    # massive blade: wide near guard, tapering to a clock-hand point, with fullers
    b0 = (hx + dx * 24, hy + dy * 24)
    bmid = (hx + dx * 58, hy + dy * 58)
    w_body = 12.5
    blade = [add(b0, (nx * (w_body - 4), ny * (w_body - 4))), add(b0, (nx * w_body, ny * w_body)),
             add(bmid, (nx * (w_body - 1.5), ny * (w_body - 1.5))), add(bmid, (nx * 9 - dx * 8, ny * 9 - dy * 8)), tip,
             add(bmid, (-nx * 9 - dx * 8, -ny * 9 - dy * 8)), add(bmid, (-nx * (w_body - 1.5), -ny * (w_body - 1.5))),
             add(b0, (-nx * w_body, -ny * w_body)), add(b0, (-nx * (w_body - 4), -ny * (w_body - 4)))]
    wc.poly(blade, K["m2"])
    # dark core & bright edge
    wc.poly([add(b0, (nx * 7.5, ny * 7.5)), add(bmid, (nx * 8, ny * 8)), add(bmid, (nx * 4 - dx * 10, ny * 4 - dy * 10)), add(b0, (nx * 2, ny * 2))], K["m3"])
    wc.line([add(b0, (nx * w_body, ny * w_body)), add(bmid, (nx * (w_body - 1.5), ny * (w_body - 1.5))), add(bmid, (nx * 9 - dx * 8, ny * 9 - dy * 8)), tip], K["g2"], 2)
    wc.line([add(b0, (nx * w_body, ny * w_body)), add(bmid, (nx * (w_body - 1.5), ny * (w_body - 1.5))), add(bmid, (nx * 9 - dx * 8, ny * 9 - dy * 8)), tip], K["g3"], 1)
    wc.line([add(b0, (-nx * w_body, -ny * w_body)), add(bmid, (-nx * (w_body - 1.5), -ny * (w_body - 1.5))), add(bmid, (-nx * 9 - dx * 8, -ny * 9 - dy * 8)), tip], K["g1"], 2)
    wc.line([(hx + dx * 26, hy + dy * 26), (hx + dx * 72, hy + dy * 72)], K["v1"], 4)
    wc.line([(hx + dx * 26, hy + dy * 26), (hx + dx * 72, hy + dy * 72)], sec, 2)
    wc.line([(hx + dx * 30, hy + dy * 30), (hx + dx * 74, hy + dy * 74)], sec_hi, 1)
    # clock ticks/rune notches along the fuller
    for k in range(4):
        q = lerp(b0, bmid, 0.25 + k * 0.2)
        wc.line([(q[0] - nx * 3.5, q[1] - ny * 3.5), (q[0] + nx * 3.5, q[1] + ny * 3.5)], K["g2"], 1)
    # glowing tip & runes
    wc.px(tip[0], tip[1], K["s2"])
    if g > 0.3:
        wc.line([add(bmid, (nx * 9 - dx * 8, ny * 9 - dy * 8)), tip], with_alpha(sec_hi, int(120 + 120 * g)), 2)
        glow(wc, lerp(b0, tip, 0.75)[0], lerp(b0, tip, 0.75)[1], 14, sec if phas else K["g2"], 0.25 * g, 3, seed=i + 6)
        wc.px(gcx, gcy, K["s2"])
    _comp(c, wc, out, 2)

    # attack arc
    if anim == "attack" and i % 6 in (2, 3, 4):
        cxm, cym = sh_r[0] + 4, sh_r[1] + 20
        if i % 6 == 2:
            _slash(c, cxm, cym, 68, -2.6, -0.45, K["s2"], K["g2"], K["r1"], 13, 225)
        elif i % 6 == 3:
            _slash(c, cxm + 4, cym - 2, 76, -2.3, 0.92, K["s2"], K["g2"], K["r1"], 18, 255)
            _slash(c, cxm + 4, cym - 2, 64, -2.1, 0.72, K["s2"], sec_hi, K["r1"], 7, 235)
            for k in range(5):
                star4(c, int(cxm + 30 + k * 10), int(cym + 6 + k * 11), 4, K["s2"], K["g2"] if k % 2 else sec_hi, 240)
        else:
            _slash(c, cxm + 4, cym + 2, 72, -0.55, 1.15, K["s2"], K["g2"], K["r1"], 11, 175)
        star4(c, int(cxm + 50), int(cym + 34), 7, K["s2"], K["g2"], 250)

    # front arm
    ac = Canvas(W, H)
    e_r = ik(sh_r, hand, 22, 22, -1.0)
    _seg(ac, sh_r, e_r, 10.5, 8.8, K["m2"], K["m3"], K["m1"])
    _seg(ac, e_r, hand, 8.8, 9.2, K["m2"], K["m3"], K["m1"])
    ac.ellipse((e_r[0] - 5, e_r[1] - 5, e_r[0] + 5, e_r[1] + 5), K["m2"])
    ac.ellipse((e_r[0] - 2.4, e_r[1] - 2.4, e_r[0] + 2.4, e_r[1] + 2.4), K["g2"]); ac.px(e_r[0], e_r[1], K["g3"])
    ac.ellipse((hand[0] - 8.5, hand[1] - 7.5, hand[0] + 8.5, hand[1] + 9), K["m1"])
    ac.ellipse((hand[0] - 6.5, hand[1] - 5.5, hand[0] + 4.5, hand[1] + 4), K["m2"])
    ac.line([(hand[0] - 6, hand[1] - 3), (hand[0] + 6, hand[1] - 3)], K["g1"], 2)
    ac.line([(hand[0] - 6, hand[1] + 2), (hand[0] + 6, hand[1] + 2)], K["g1"], 2)
    ac.px(hand[0] + 1, hand[1] - 5, sec_hi); ac.px(hand[0] - 3, hand[1] - 1, K["r2"])
    _comp(c, ac, out)

    # ---- head: ashen king with crown of the last hour and long silver hair
    hd = Canvas(W, H)
    hx, hy = hc
    # hair behind (long silver-white mane)
    if death < 0.8:
        hb = Canvas(W, H)
        fl = 5.0 + 4.0 * g + a * 4.0
        hb.poly([(hx - 8, hy - 12), (hx - 20 - fl * 0.3, hy - 4), (hx - 28 - fl, hy + 18), (hx - 34 - fl, hy + 44 + death * 8),
                 (hx - 24 - fl * 0.7, hy + 38), (hx - 20 - fl * 0.5, hy + 48 + death * 6), (hx - 12 - fl * 0.3, hy + 36), (hx - 6, hy + 16)], K["m3"])
        hb.poly([(hx - 8, hy - 11), (hx - 17 - fl * 0.2, hy - 3), (hx - 23 - fl * 0.6, hy + 16), (hx - 27 - fl * 0.8, hy + 38), (hx - 17 - fl * 0.5, hy + 30), (hx - 8, hy + 12)], K["m5"])
        hb.line([(hx - 9, hy - 10), (hx - 19 - fl * 0.4, hy + 6), (hx - 27 - fl * 0.9, hy + 32)], K["s2"], 2)
        hb.line([(hx - 13, hy + 1), (hx - 20 - fl * 0.6, hy + 21)], K["m4"], 1)
        for k in range(4):
            hb.px(hx - 22 - fl * 0.8 - k * 1.5, hy + 30 + k * 3.5, sec_hi if k % 2 else K["m5"])
        _comp(c, hb, out, 2)
    # gorget
    hd.poly([(hx - 13, hy + 11), (hx + 13, hy + 11), (hx + 18, hy + 21), (hx - 17, hy + 21)], K["m1"])
    hd.line([(hx - 11, hy + 14), (hx + 11, hy + 14)], K["g1"], 2)
    hd.line([(hx - 13, hy + 18), (hx + 14, hy + 18)], K["g0"], 1)
    hd.px(hx, hy + 16, K["r2"])
    # face (pale, gaunt, regal)
    face = [(hx - 8, hy - 7), (hx - 2, hy - 11), (hx + 6, hy - 10), (hx + 10, hy - 5), (hx + 10, hy + 2), (hx + 6, hy + 8), (hx + 2, hy + 11), (hx - 3, hy + 10), (hx - 8, hy + 5), (hx - 9, hy - 1)]
    hd.poly(face, K["m4"])
    hd.poly([(hx - 6, hy - 5), (hx - 1, hy - 9), (hx + 5, hy - 9), (hx + 8, hy - 5), (hx + 2, hy - 3), (hx - 3, hy - 2)], K["m5"])
    hd.poly([(hx + 4, hy - 6), (hx + 9, hy - 4), (hx + 9, hy + 2), (hx + 5, hy + 8), (hx + 3, hy + 2)], K["m3"])
    hd.poly([(hx - 7, hy + 4), (hx - 2, hy + 9), (hx + 2, hy + 10), (hx + 1, hy + 6), (hx - 4, hy + 3)], K["m2"])
    # sharp cheekbone shadow & nose
    hd.line([(hx + 2, hy - 3), (hx + 4, hy + 1), (hx + 2, hy + 2)], K["m2"], 1)
    hd.px(hx + 4, hy + 2, K["m3"])
    # stern mouth
    hd.line([(hx - 1, hy + 6), (hx + 3, hy + 6.4), (hx + 6, hy + 5.6)], K["m1"], 1)
    hd.px(hx + 1, hy + 7, K["m2"])
    # hollow eye sockets (glow applied later)
    hd.poly([(hx - 6, hy - 2), (hx - 1, hy - 2.6), (hx - 1.6, hy + 1.2), (hx - 5.6, hy + 1.4)], K["v0"])
    hd.poly([(hx + 2.4, hy - 2.6), (hx + 8, hy - 2), (hx + 7.4, hy + 1.4), (hx + 3, hy + 1.2)], K["v0"])
    # brow ridge & dark eye-liner
    hd.line([(hx - 7, hy - 3.6), (hx - 1.4, hy - 4.2)], K["m1"], 1)
    hd.line([(hx + 2, hy - 4.2), (hx + 8.6, hy - 3.6)], K["m1"], 1)
    # cracks on the face (phase)
    if phas or death > 0.1:
        hd.line([(hx - 2, hy - 10), (hx + 1, hy - 5), (hx - 1, hy - 1), (hx + 2, hy + 3), (hx + 1, hy + 8)], K["r1"], 1)
        hd.line([(hx + 1, hy - 5), (hx + 6, hy - 8)], K["r2"], 1)
        hd.px(hx + 1, hy - 5, K["r3"]); hd.px(hx + 2, hy + 3, K["r3"])
    # tall crown: golden ring band with seven sweeping points
    band = [(hx - 11, hy - 7), (hx - 9, hy - 12), (hx, hy - 14), (hx + 9, hy - 12), (hx + 11, hy - 7), (hx + 6, hy - 9), (hx, hy - 10), (hx - 6, hy - 9)]
    hd.poly(band, K["g1"])
    hd.line([(hx - 9, hy - 12), (hx, hy - 14), (hx + 9, hy - 12)], K["g3"], 2)
    hd.line([(hx - 10, hy - 9), (hx, hy - 11.4), (hx + 10, hy - 9)], K["g2"], 1)
    crown = [(-11, -11, -17, -25, 3.6), (-6.5, -12, -9, -35, 4.0), (-1.5, -13, -1, -43, 4.6), (3.5, -13, 7, -40, 4.4), (8, -12, 14, -32, 4.0), (12, -11, 20, -23, 3.4)]
    for k, (bx0, by0, tx, ty, wdt) in enumerate(crown):
        p0 = (hx + bx0, hy + by0); p1 = (hx + tx + math.sin(t * math.tau + k) * 0.6, hy + ty - 2 * g)
        px_, py_ = -(p1[1] - p0[1]), (p1[0] - p0[0])
        ll = math.hypot(px_, py_) or 1.0
        px_, py_ = px_ / ll * wdt, py_ / ll * wdt
        hd.poly([(p0[0] + px_, p0[1] + py_), p1, (p0[0] - px_, p0[1] - py_)], K["g1"] if k % 2 else K["g2"])
        hd.line([p0, p1], K["g3"] if k % 2 == 0 else K["g2"], 1)
        hd.px(p1[0], p1[1], K["s2"] if k in (2, 3) else (sec_hi if k % 2 else K["g3"]))
        mid = lerp(p0, p1, 0.45)
        hd.px(mid[0], mid[1], K["r2"] if k % 2 == 0 else sec_hi)
        if k in (1, 2, 3, 4):
            # small side prong
            q = lerp(p0, p1, 0.55)
            hd.line([q, (q[0] + (3.5 if k >= 3 else -3.5), q[1] - 4.5)], K["g2"], 2)
            hd.px(q[0] + (3.5 if k >= 3 else -3.5), q[1] - 4.5, K["g3"])
    # crimson jewels in crown band
    for k, ox in enumerate((-8, -3, 3, 8)):
        hd.px(hx + ox, hy - 10 + abs(ox) * 0.14, K["r2"] if k % 2 == 0 else K["s2"])
        hd.px(hx + ox, hy - 9 + abs(ox) * 0.14, K["r1"])
    # floating crown shard-halo above (broken ring of gold above the crown)
    for k in range(14):
        ang = -1.25 + k / 13 * 2.5
        if k in (5, 6, 7, 8, 9):
            continue
        qx = hx + 2 + math.cos(ang - math.pi / 2) * 19
        qy = hy - 34 + math.sin(ang - math.pi / 2) * 9 - 2 * g
        hd.px(qx, qy, K["g2"] if k % 2 else sec_hi)
        hd.px(qx, qy + 1, K["g1"])
        if k % 4 == 0:
            hd.px(qx, qy - 1, K["s2"])
    _comp(c, hd, out)
    # re-apply eyes & glow above outline
    if death < 0.65:
        ecol = K["g2"] if not phas else K["r2"]
        ecol_hi = K["s1"] if not phas else K["r3"]
        glow(c, hx - 3.2, hy - 0.4, 9 + 6 * g, K["g1"] if not phas else K["r1"], 0.34 + 0.2 * g, 4, seed=4 + i)
        glow(c, hx + 5.2, hy - 0.4, 9 + 6 * g, K["g1"] if not phas else K["r1"], 0.34 + 0.2 * g, 4, seed=5 + i)
        c.poly([(hx - 5.4, hy - 1.6), (hx - 1.8, hy - 2.1), (hx - 2.2, hy + 0.6), (hx - 5.0, hy + 0.8)], ecol)
        c.poly([(hx + 3, hy - 2.1), (hx + 7.2, hy - 1.6), (hx + 6.8, hy + 0.8), (hx + 3.6, hy + 0.6)], ecol)
        c.px(hx - 3.4, hy - 1.0, K["s2"] if not phas else K["s2"]); c.px(hx + 5.0, hy - 1.0, K["s2"])
        c.px(hx - 4.6, hy - 0.2, ecol_hi); c.px(hx + 6.2, hy - 0.2, ecol_hi)
        star4(c, int(hx + 2), int(hy - 10), 3, K["s2"], K["r2"] if not phas else sec_hi, 235)
        if phas or anim == "special":
            c.line([(hx - 3.6, hy + 2), (hx - 4.2, hy + 9)], with_alpha(sec, 200), 1)
            c.line([(hx + 5.6, hy + 2), (hx + 6.2, hy + 8)], with_alpha(sec, 200), 1)
            c.px(hx - 4, hy + 6, sec_hi); c.px(hx + 6, hy + 5, sec_hi)

    # ---- special: The Final Hour â€” colossal dial, rays, spectral crowns & falling blades
    if anim == "special" and sp > 0.2:
        import random as _r
        rr = _r.Random(i * 29 + 3)
        dcx, dcy = 72, 84
        R = 34 + 34 * sp
        # rays of judgment
        for k in range(16):
            ang = k / 16 * math.tau + sp * 0.9
            col = K["g2"] if k % 2 else sec
            c.line([(dcx + math.cos(ang) * (R * 0.55), dcy + math.sin(ang) * (R * 0.55)),
                    (dcx + math.cos(ang) * (R + 16 + 14 * sp), dcy + math.sin(ang) * (R + 16 + 14 * sp))],
                   with_alpha(col, int(140 + 100 * sp)), 2 if k % 2 else 1)
        # dial ring
        for k in range(int(R * 1.6)):
            ang = k / (R * 1.6) * math.tau - sp * 2.2
            if k % 13 in (5, 6):
                continue
            px_, py_ = dcx + math.cos(ang) * R, dcy + math.sin(ang) * R
            c.px(px_, py_, K["s2"] if k % 4 == 0 else (K["g2"] if k % 2 else sec_hi))
            c.px(px_, py_ + 1, K["g0"])
        for k in range(12):
            ang = k / 12 * math.tau + sp * 2.0
            r0 = R - (9 if k % 3 == 0 else 5)
            c.line([(dcx + math.cos(ang) * r0, dcy + math.sin(ang) * r0), (dcx + math.cos(ang) * (R + 3), dcy + math.sin(ang) * (R + 3))], K["g2"] if k % 3 == 0 else K["g3"], 2 if k % 3 == 0 else 1)
        # massive hands
        for k, (rr2, spd, col, col2) in enumerate(((R + 8, 0.8, K["g1"], K["s2"]), (R * 0.72, -1.4, K["r1"], K["r3"]), (R * 0.5, 2.1, sec, sec_hi))):
            ang = sp * spd * 4.6 + k * 2.1
            tipx, tipy = dcx + math.cos(ang) * rr2, dcy + math.sin(ang) * rr2
            bx_, by_ = dcx - math.cos(ang) * 9, dcy - math.sin(ang) * 9
            px_, py_ = -math.sin(ang) * (4.5 - k), math.cos(ang) * (4.5 - k)
            c.poly([(tipx, tipy), (dcx + px_, dcy + py_), (bx_, by_), (dcx - px_, dcy - py_)], col)
            c.line([(dcx, dcy), (tipx, tipy)], col2, 1)
            c.px(tipx, tipy, K["s2"])
        glow(c, dcx, dcy, R * 0.9, K["g1"] if not phas else K["r1"], 0.17 * sp + 0.06, 4, seed=i + 7)
        star4(c, dcx, dcy, 7 + int(6 * sp), K["s2"], sec_hi, 245)
        # falling spectral blades / feathers
        for k in range(14):
            fx_ = rr.randint(6, 138)
            fy_ = 140 - ((rr.random() * 0.5 + sp * 0.9 + k * 0.07) % 1.0) * 128
            ll = 4 + (k % 3) * 2
            col = [K["g2"], sec, K["r2"]][k % 3]
            c.poly([(fx_ - 1.8, fy_ - ll), (fx_ + 1.8, fy_ - ll * 0.6), (fx_, fy_ + ll), (fx_ - 2.4, fy_ + ll * 0.4)], col)
            c.px(fx_, fy_ - ll * 0.6, K["s2"])
            if k % 4 == 0:
                c.px(fx_ - 3, fy_ + 1, with_alpha(sec_hi, 200)); c.px(fx_ + 3, fy_ - 2, with_alpha(sec_hi, 200))
    if phas:
        _ring(c, 72, 74, 52 + (i % 6) * 4, 50 + (i % 6) * 4, K["g2"] if i % 2 else sec, K["s2"], 2, i * 0.5, 2, gap_every=6)
        _ring(c, 72, 74, 38 + (i % 6) * 3, 36 + (i % 6) * 3, K["r2"] if i % 2 else K["g2"], sec_hi, 2, -i * 0.6, 2, gap_every=5)
        glow(c, 72, 76, 56, K["r1"] if i > 1 else K["g1"], 0.16 + 0.08 * (i == 3), 5, seed=i + 14)
        if i == 3:
            arr = c.arr().astype(np.float32)
            m = arr[..., 3] > 0
            arr[m, :3] = arr[m, :3] * 0.28 + 255 * 0.72
            c.set_arr(np.clip(arr, 0, 255).astype(np.uint8))
            for k in range(18):
                ang = k / 18 * math.tau
                c.line([(72 + math.cos(ang) * 20, 76 + math.sin(ang) * 20), (72 + math.cos(ang) * 76, 76 + math.sin(ang) * 76)], K["s2"] if k % 2 else K["r3"], 2)
    if death:
        c.img = _defeat_fx(c, death, K, seed=131, col=K["g2"], hi=K["s2"])
    return c


# ===========================================================================
# REGISTRY & GENERATION
# ===========================================================================
BOSSES = [
    dict(key="hollow_king", name="The Hollow King", region="forgotten", fn=draw_hollow_king, hp=420, phase2=0.5, music="boss_forgotten",
         desc="A crown with no head beneath it. The last ruler of the Forgotten Kingdom, kept alive by a core of stolen time.",
         attacks=["cleave", "dash", "spectral_blades"]),
    dict(key="root_mother", name="The Root Mother", region="forest", fn=draw_root_mother, hp=520, phase2=0.5, music="boss_forest",
         desc="The first tree of the Eternal Forest, corrupted by spores and grief. Her roots remember every trespass.",
         attacks=["bough_slam", "spore_storm", "root_spikes"]),
    dict(key="iron_devourer", name="The Iron Devourer", region="depths", fn=draw_iron_devourer, hp=640, phase2=0.5, music="boss_depths",
         desc="A furnace-golem that eats time-blessed steel. Its boilers burn with the fires of the Burning Depths.",
         attacks=["claw_sweep", "flame_breath", "eruption"]),
    dict(key="frost_widow", name="The Frost Widow", region="frozen", fn=draw_frost_widow, hp=760, phase2=0.5, music="boss_frozen",
         desc="Queen of the Frozen Era, frozen at the instant of her coronation. Her brood still sleeps in the ice of her sac.",
         attacks=["scythe_sweep", "shard_fan", "blizzard"]),
    dict(key="abyssal_saint", name="The Abyssal Saint", region="drowned", fn=draw_abyssal_saint, hp=880, phase2=0.5, music="boss_drowned",
         desc="A drowned saint who bargained with what lies beneath the Drowned City. Her mask hides a tide that never rests.",
         attacks=["crozier_sweep", "tide_vortex", "bubble_barrage"]),
    dict(key="timeless_one", name="The Timeless One", region="fractured", fn=draw_timeless_one, hp=1020, phase2=0.5, music="boss_fractured",
         desc="A nameless watcher of the Fractured Realm. It wears a clock for a face and time for a body, and it does not forgive.",
         attacks=["blade_sweep", "clock_stop", "shard_rain"]),
    dict(key="eternal_king", name="The Eternal King", region="lasthour", fn=draw_eternal_king, hp=1280, phase2=0.5, music="boss_lasthour",
         desc="The Hollow King unmasked - sovereign of the Last Hour, who broke time to rule it forever. End his hour.",
         attacks=["greatsword_sweep", "final_hour", "hour_blades"]),
]
BY_KEY = {b["key"]: b for b in BOSSES}


def draw_frame(spec: dict, anim: str, i: int, n: int) -> Canvas:
    return spec["fn"](anim, i, n)


def generate_all(keys=None, preview_out=None):
    """Returns {key: {"name","region","frames":[PIL x36],"fps":8,"tags":BOSS_TAGS,"sprite":...}}."""
    import os
    out = {}
    for spec in BOSSES:
        if keys and spec["key"] not in keys:
            continue
        frames = []
        for anim, n in BOSS_STATES:
            for i in range(n):
                c = draw_frame(spec, anim, i, n)
                frames.append(c.to_pil())
        out[spec["key"]] = {"name": spec["name"], "region": spec["region"], "spec": spec, "frames": frames,
                            "fps": 8, "cols": COLS, "tags": BOSS_TAGS, "frame_size": (W, H)}
        if preview_out:
            os.makedirs(preview_out, exist_ok=True)
            from PIL import Image
            sel = [0, 5, 9, 11, 12, 17, 21, 25, 34]
            sheet = Image.new("RGBA", (len(sel) * 156, 156), (22, 20, 34, 255))
            for k, fi in enumerate(sel):
                fr = frames[fi]
                bg = Image.new("RGBA", (144, 144), (22, 20, 34, 255))
                bg.alpha_composite(fr)
                sheet.paste(bg, (k * 156 + 6, 6))
            sheet.save(os.path.join(preview_out, spec["key"] + ".png"))
    return out


if __name__ == "__main__":
    import sys
    here = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    prev = os.path.join(here, "tools", "_preview_bosses")
    only = sys.argv[1:] or None
    data = generate_all(keys=only, preview_out=prev)
    print("generated bosses:", list(data.keys()))

