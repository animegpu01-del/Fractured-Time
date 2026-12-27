"""NOX — protagonist animation rig for FRACTURED TIME.

Frame size: 48 x 64, facing right, feet baseline at y=60.
All frames are drawn with hard pixels and a cohesive dark-fantasy palette.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

import numpy as np
from PIL import Image

from .palettes import NOX as C
from .pixelkit import Canvas, add, rot, lerp, glow, star4, with_alpha, mix, shade

W, H = 48, 64
OUT = C["OUT"]


# ---------------------------------------------------------------------------
# geometry helpers
# ---------------------------------------------------------------------------
def ik(a, b, l1, l2, sign=1.0):
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy)
    if d < 1e-4:
        return a
    d = min(d, l1 + l2 - 0.01)
    d = max(d, abs(l1 - l2) + 0.01)
    ux, uy = dx / math.hypot(dx, dy), dy / math.hypot(dx, dy)
    a1 = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, l1 * l1 - a1 * a1))
    px, py = -uy, ux
    return (a[0] + ux * a1 + px * h * sign, a[1] + uy * a1 + py * h * sign)


def limb(c: Canvas, a, b, w0, w1, col, col_hi, col_sh):
    """Tapered pixel limb with a highlight and shadow edge."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / d, dx / d
    p = [(a[0] + nx * w0, a[1] + ny * w0), (b[0] + nx * w1, b[1] + ny * w1),
         (b[0] - nx * w1, b[1] - ny * w1), (a[0] - nx * w0, a[1] - ny * w0)]
    c.poly(p, col)
    # highlight edge on the facing (right/top) side
    hi = [(a[0] + nx * (w0 - 0.8), a[1] + ny * (w0 - 0.8)), (b[0] + nx * (w1 - 0.8), b[1] + ny * (w1 - 0.8)),
          (b[0] + nx * w1, b[1] + ny * w1), (a[0] + nx * w0, a[1] + ny * w0)]
    if nx >= -0.2:
        c.line([a, b], col_hi, 1)
    sh = [(a[0] - nx * w0, a[1] - ny * w0), (b[0] - nx * w1, b[1] - ny * w1),
          (b[0] - nx * (w1 - 1), b[1] - ny * (w1 - 1)), (a[0] - nx * (w0 - 1), a[1] - ny * (w0 - 1))]
    c.poly(sh, col_sh)


@dataclass
class Pose:
    bob: float = 0.0
    hip_dx: float = 0.0
    lean: float = 0.06              # torso lean forward (radians)
    foot_b: tuple[float, float] = (18, 59)
    foot_f: tuple[float, float] = (27, 59)
    hand_b: tuple[float, float] = (-4.0, 14.0)   # relative to back shoulder
    hand_f: tuple[float, float] = (6.0, 12.0)    # relative to front shoulder
    sword: float = 1.05             # sword angle radians (0=right, +down)
    sword_glow: float = 1.0
    cloak: tuple[float, float] = (2.0, -1.0)     # sway (left+), lift (up+)
    cloak_flare: float = 0.0
    hair: float = 0.0
    head: tuple[float, float] = (0.0, 0.0)
    eye_blink: bool = False
    eye_glow: float = 1.0
    kneel: float = 0.0
    arm_b_bend: float = -1.0
    arm_f_bend: float = 1.0
    tabard: float = 0.0
    glow_chest: float = 1.0
    aura: float = 0.0               # 0..1 energy aura
    aura_col: str = "CYAN"
    alpha: float = 1.0
    dissolve: float = 0.0           # 0 = solid, 1 = fully dissolved
    phase: float = 0.0              # time-shift phase offset
    no_cloak: bool = False
    sword_len: float = 22.0
    fx: str = ""                    # optional in-sprite fx marker
    t: float = 0.0


def _draw_cloak(c: Canvas, sh, hip, p: Pose, dark=1.0):
    sway, lift = p.cloak
    flare = p.cloak_flare
    # anchors at back of shoulders
    a_top = add(sh, rot((-5.0, -2.0), p.lean))
    a_mid = add(sh, rot((-6.0, 5.0), p.lean))
    # flowing ornamental but tattered silhouette (extends left)
    c1 = (a_mid[0] - 9 - flare * 3, a_mid[1] + 1 - lift - flare * 2)
    c2 = (hip[0] - 15 - sway * 0.9 - flare * 5, hip[1] + 7 - lift - flare * 4)
    tip1 = (hip[0] - 19 - sway * 1.2 - flare * 7, hip[1] + 19 - lift * 1.5 - flare * 4)
    # jagged lower hem (right to left)
    hem = [
        (hip[0] - 15 - sway * 0.8 - flare * 4, hip[1] + 17 - lift * 1.3 - flare * 3),
        (hip[0] - 13 - sway * 0.6 - flare * 3, hip[1] + 13 - lift - flare * 2),
        (hip[0] - 10 - sway * 0.5, hip[1] + 16 - lift - flare),
        (hip[0] - 8 - sway * 0.4, hip[1] + 11 - lift),
        (hip[0] - 5, hip[1] + 13 - lift * 0.5),
        add(hip, (1.5, 7.0 - lift * 0.2)),
        add(sh, rot((-1.5, 9.0), p.lean)),
        a_mid,
    ]
    main = [a_top, c1, c2, tip1] + hem
    dark_c = mix(C["CLOAK1"], C["SHADOW"], 0.25 * dark)
    c.poly(main, dark_c)
    # inner darker folds
    c.poly([a_mid, c1, c2, (hip[0] - 12 - sway * 0.8 - flare * 3, hip[1] + 10 - lift),
            (hip[0] - 8 - sway * 0.5, hip[1] + 8 - lift * 0.6), add(sh, rot((-2, 7), p.lean))], C["CLOAK0"])
    # secondary upper fold light
    c.poly([a_top, (a_top[0] - 5, a_top[1] + 3 - lift * 0.3), (a_mid[0] - 5 - flare, a_mid[1] + 1 - lift * 0.6),
            a_mid, add(a_top, (1, 4))], C["CLOAK2"])
    # highlight strokes along the upper ridge
    c.line([add(a_top, (-1, 1)), (a_top[0] - 5, a_top[1] + 3 - lift * 0.3),
            (a_mid[0] - 8 - flare * 2, a_mid[1] + 0.5 - lift * 0.7)], C["CLOAK3"], 1)
    c.line([(a_mid[0] - 8 - flare * 2, a_mid[1] + 2 - lift * 0.7),
            (hip[0] - 12 - sway * 0.7 - flare * 4, hip[1] + 9 - lift)], C["CLOAK2"], 1)
    # ragged edge accent on far hem
    c.line([tip1, (hip[0] - 15 - sway * 0.8 - flare * 4, hip[1] + 17 - lift * 1.3 - flare * 3)], C["CLOAK1"], 1)
    # cut tears (holes) into cloak after drawing: a couple notches
    for hx, hy, hw, hh in [(hip[0] - 10 - sway * 0.6 - flare * 2, hip[1] + 8 - lift, 2, 3),
                           (hip[0] - 5 - sway * 0.3, hip[1] + 11 - lift * 0.5, 1, 2),
                           (a_mid[0] - 8 - flare * 2, a_mid[1] + 5 - lift, 2, 1)]:
        c.rect((hx, hy, hx + hw, hy + hh), (0, 0, 0, 0))
    # outline only the outside of the cloak
    out = c.outline(OUT, 1)
    # restore interior transparent holes? keep holes transparent but outlined dark reads as tears:
    # Instead, copy back interior non-edge areas? The outline call outlines holes, which looks like tears.
    c.img = out.img
    c.d = out.d


def _draw_leg(c: Canvas, hip_j, foot, front: bool, p: Pose):
    thigh = 9.4
    shin = 9.8
    knee = ik(hip_j, foot, thigh, shin, -1.0)
    if front:
        c0, c1, c2, c3 = C["ARMOR1"], C["ARMOR2"], C["ARMOR3"], C["GOLD1"]
    else:
        c0, c1, c2, c3 = C["ARMOR0"], C["ARMOR1"], C["ARMOR2"], C["GOLD0"]
    limb(c, hip_j, knee, 2.7, 2.3, c1, c2, c0)
    limb(c, knee, foot, 2.3, 1.7, c1, c2, c0)
    # knee guard
    kx, ky = knee
    c.poly([(kx - 2, ky - 2), (kx + 2, ky - 2), (kx + 3, ky + 1), (kx + 1, ky + 3), (kx - 2, ky + 1)], c1)
    c.line([(kx - 1, ky - 2), (kx + 1, ky - 2)], c2, 1)
    c.px(kx, ky, c3)
    # boot: pointed armored sabaton
    fx, fy = foot
    c.poly([(fx - 2, fy - 2), (fx + 2, fy - 2), (fx + 5, fy + 1), (fx + 5, fy + 3), (fx - 3, fy + 3), (fx - 3, fy + 1)], c0)
    c.poly([(fx - 1, fy - 1), (fx + 2, fy - 1), (fx + 4, fy + 1), (fx + 2, fy + 1), (fx - 1, fy + 1)], c1)
    c.line([(fx - 2, fy + 2), (fx + 4, fy + 2)], c2, 1)
    c.px(fx + 1, fy, c3)
    # small temporal rune on boot
    if front and p.glow_chest > 0.5:
        c.px(fx, fy + 1, C["CYAN2"])


def _draw_arm(c: Canvas, shoulder, target, front: bool, bend: float, p: Pose, holding=False):
    upper, lower = 6.4, 6.2
    # keep target within reach
    dx, dy = target[0] - shoulder[0], target[1] - shoulder[1]
    d = math.hypot(dx, dy)
    if d > upper + lower - 0.4:
        target = (shoulder[0] + dx / d * (upper + lower - 0.4), shoulder[1] + dy / d * (upper + lower - 0.4))
    elbow = ik(shoulder, target, upper, lower, bend)
    if front:
        c0, c1, c2, c3 = C["ARMOR1"], C["ARMOR2"], C["ARMOR3"], C["GOLD1"]
    else:
        c0, c1, c2, c3 = C["ARMOR0"], C["ARMOR1"], C["ARMOR2"], C["GOLD0"]
    limb(c, shoulder, elbow, 2.2, 1.9, c1, c2, c0)
    limb(c, elbow, target, 1.9, 2.2, c1, c2, c0)
    # elbow / cuff
    ex, ey = elbow
    c.px(ex, ey, c2)
    hx, hy = target
    # gauntlet hand
    c.ellipse((hx - 2, hy - 2, hx + 2, hy + 2), c0)
    c.rect((hx - 1, hy - 2, hx + 1, hy + 1), c1)
    if front:
        c.px(hx, hy - 1, c2)
        c.line([(hx - 2, hy + 1), (hx + 1, hy + 1)], c3, 1)
    return target


def _draw_sword(c: Canvas, hand, angle: float, p: Pose):
    dx, dy = math.cos(angle), math.sin(angle)
    nx, ny = -dy, dx
    L = p.sword_len
    base = (hand[0] + dx * 3.2, hand[1] + dy * 3.2)
    tip = (hand[0] + dx * L, hand[1] + dy * L)
    # grip (extends behind hand)
    grip_a = (hand[0] - dx * 4.2, hand[1] - dy * 4.2)
    c.line([grip_a, hand], C["CLOAK1"], 3)
    c.line([grip_a, (hand[0] - dx * 1, hand[1] - dy * 1)], C["CLOAK2"], 1)
    # wrap bands
    for k in (0.25, 0.6):
        mx, my = lerp(grip_a, hand, k)
        c.px(mx + nx, my + ny, C["GOLD1"])
        c.px(mx - nx, my - ny, C["GOLD0"])
    # pommel
    c.ellipse((grip_a[0] - 1.5, grip_a[1] - 1.5, grip_a[0] + 1.5, grip_a[1] + 1.5), C["GOLD1"])
    c.px(grip_a[0], grip_a[1], C["CYAN3"] if p.sword_glow > 0.6 else C["GOLD2"])
    # guard (ornate wing crossguard)
    g = (hand[0] + dx * 2.2, hand[1] + dy * 2.2)
    g1 = (g[0] + nx * 5.2, g[1] + ny * 5.2)
    g2 = (g[0] - nx * 4.2, g[1] - ny * 4.2)
    c.line([g1, g2], C["GOLD0"], 3)
    c.line([g1, g2], C["GOLD1"], 1)
    c.px(g1[0], g1[1], C["GOLD2"])
    c.px(g2[0], g2[1], C["GOLD2"])
    c.px(g[0], g[1], C["CYAN2"])
    # blade — slightly leaf-shaped ancient broadsword
    b1 = (base[0] + nx * 2.2, base[1] + ny * 2.2)
    b2 = (base[0] - nx * 1.8, base[1] - ny * 1.8)
    mid = (hand[0] + dx * (L * 0.72), hand[1] + dy * (L * 0.72))
    m1 = (mid[0] + nx * 1.6, mid[1] + ny * 1.6)
    m2 = (mid[0] - nx * 1.2, mid[1] - ny * 1.2)
    c.poly([b2, b1, m1, tip, m2], C["STEEL0"])
    c.poly([b2, b1, m1, tip, mid], C["STEEL1"])
    # bright edge on upper/right side, shadow lower
    c.line([b1, m1, tip], C["STEEL2"], 1)
    c.line([b2, m2, tip], C["STEEL0"], 1)
    # temporal edge / runes
    if p.sword_glow > 0.05:
        c.line([lerp(b1, m1, 0.2), m1, tip], C["CYAN2"], 1)
        for k in (0.25, 0.48, 0.7):
            q = lerp(base, tip, k)
            c.px(q[0] + nx * 0.4, q[1] + ny * 0.4, C["CYAN3"])
            c.px(q[0] - dx * 2, q[1] - dy * 2, C["CYAN1"])
        # glint at tip
        star4(c, int(round(tip[0])), int(round(tip[1])), 2, C["CYAN3"], C["CYAN2"], alpha=int(160 + 80 * p.sword_glow))
    out = c.outline(OUT, 1)
    c.img = out.img
    c.d = out.d


def _draw_torso(c: Canvas, sh, hip, p: Pose):
    # torso quadrilateral in world space
    def P(x, y):
        return add(hip, rot((x, y), p.lean))

    bl, br, tr, tl = P(-4.4, -1), P(4.6, -1), P(5.8, -13.5), P(-5.6, -13.5)
    c.poly([bl, br, tr, tl], C["ARMOR1"])
    # lit right half
    c.poly([P(1.2, -1), br, tr, P(1.8, -13.5)], C["ARMOR2"])
    # chest highlight edge
    c.line([P(3.4, -12.5), P(3.6, -3)], C["ARMOR3"], 1)
    # left shadow edge
    c.poly([tl, P(-4.6, -11), P(-4.0, -3), bl], C["ARMOR0"])
    # abdominal plates
    for yy in (-5.2, -7.4):
        c.line([P(-2.7, yy), P(3.0, yy)], C["ARMOR0"], 1)
        c.line([P(-2.0, yy + 1.2), P(2.4, yy + 1.2)], C["ARMOR2"], 1)
    # chest plate V ornament
    c.line([P(-2.5, -12.0), P(0.0, -9.4), P(2.8, -12.0)], C["ARMOR3"], 1)
    c.line([P(-1.5, -11.8), P(0.4, -9.9), P(2.2, -11.8)], C["GOLD1"], 1)
    # belt
    c.line([P(-4.6, -1.8), P(4.8, -1.8)], C["GOLD0"], 2)
    c.line([P(-3.8, -2.3), P(3.6, -2.3)], C["GOLD1"], 1)
    c.px(*[int(round(v)) for v in P(1.2, -2.0)], C["GOLD2"])
    # tassets (hip plates) — angular, layered
    sway = p.tabard
    c.poly([P(-4.8, -0.8), P(-1.2, -0.8), P(-2.4, 5.5), P(-6.2, 3.6)], C["ARMOR1"])
    c.poly([P(-4.4, 0.0), P(-2.0, 0.0), P(-2.8, 4.2), P(-5.2, 3.0)], C["ARMOR2"])
    c.poly([P(1.2, -0.8), P(5.0, -0.8), P(6.6, 3.6), P(3.0, 5.8)], C["ARMOR2"])
    c.poly([P(2.2, 0.0), P(4.5, 0.0), P(5.5, 3.2), P(3.4, 4.6)], C["ARMOR3"])
    c.line([P(1.8, 4.9), P(5.8, 3.6)], C["GOLD1"], 1)
    c.px(*[int(round(v)) for v in P(4.2, 1.8)], C["GOLD2"])
    # ragged tabard between legs
    tb = [P(-0.8, 0.0), P(3.2, 0.0), P(3.8 + sway * 0.6, 8.0), P(2.2 + sway * 0.4, 6.4), P(1.6 + sway * 0.8, 10.5), P(0.2 + sway * 0.5, 7.2), P(-1.0 + sway * 0.4, 8.8)]
    c.poly(tb, C["CLOAK1"])
    c.line([P(1.6, 1.0), P(2.6 + sway * 0.7, 9.0)], C["CLOAK3"], 1)
    c.line([P(2.8, 1.0), P(3.2, 4.0)], C["GOLD1"], 1)
    # temporal chest core (Eternal Heart shard)
    cx, cy = P(1.6, -10.4)
    if p.glow_chest > 0.05:
        glow(c, cx, cy, 3.2 * p.glow_chest + 1.2, C["CYAN1"], 0.35 * p.glow_chest, steps=3, seed=3)
    c.poly([(cx - 1, cy - 1.6), (cx + 1.4, cy - 0.4), (cx + 0.8, cy + 1.8), (cx - 1.2, cy + 0.6)], C["CYAN2"])
    c.px(cx, cy, C["EYE3"])
    c.px(cx, cy - 1, C["CYAN3"])
    # gold clasps
    c.px(*[int(round(v)) for v in P(-4.0, -12.5)], C["GOLD1"])
    c.px(*[int(round(v)) for v in P(4.2, -12.5)], C["GOLD2"])
    out = c.outline(OUT, 1)
    c.img = out.img
    c.d = out.d


def _draw_pauldron(c: Canvas, sh, p: Pose):
    # large pointed dark-fantasy pauldron on the sword arm
    def P(x, y):
        return add(sh, rot((x, y), p.lean))
    outer = [P(0.8, -4.0), P(5.0, -4.6), P(8.4, -2.2), P(7.4, 2.6), P(4.2, 4.4), P(1.6, 2.0)]
    c.poly(outer, C["ARMOR1"])
    c.poly([P(2.0, -3.8), P(5.2, -4.0), P(7.4, -2.0), P(6.4, 1.4), P(3.8, 2.8), P(2.4, 0.6)], C["ARMOR2"])
    c.line([P(2.2, -3.4), P(5.2, -3.8), P(7.2, -2.0)], C["ARMOR4"], 1)
    c.line([P(3.2, 3.0), P(6.4, 1.8), P(7.4, 0.2)], C["GOLD1"], 1)
    c.line([P(1.2, -0.4), P(4.2, 0.0), P(6.2, -1.0)], C["ARMOR0"], 1)
    c.px(*[int(round(v)) for v in P(4.8, -1.8)], C["GOLD2"])
    c.px(*[int(round(v)) for v in P(5.8, 0.6)], C["CYAN2"])
    # little spikes
    c.line([P(6.6, -3.8), P(9.4, -5.8)], C["ARMOR3"], 1)
    out = c.outline(OUT, 1)
    c.img = out.img
    c.d = out.d


def _draw_head(c: Canvas, hc, p: Pose):
    hx, hy = hc
    hs = p.hair
    # --- neck
    c.poly([(hx - 2.5, hy + 4.5), (hx + 1.8, hy + 5.0), (hx + 2.6, hy + 8.2), (hx - 2.8, hy + 7.8)], C["SKIN0"])
    c.line([(hx - 2.2, hy + 5.2), (hx + 1.4, hy + 5.4)], C["ARMOR0"], 1)  # collar shadow
    # --- face (3/4 view to the right)
    face = [(hx - 4.0, hy - 3.2), (hx + 2.0, hy - 4.2), (hx + 4.8, hy - 2.8), (hx + 5.2, hy + 1.0),
            (hx + 4.2, hy + 3.8), (hx + 2.0, hy + 5.4), (hx - 1.8, hy + 4.8), (hx - 4.2, hy + 2.2)]
    c.poly(face, C["SKIN1"])
    # jaw shadow (kept light — anime-style clean face)
    c.line([(hx - 1.8, hy + 4.2), (hx + 1.8, hy + 4.8), (hx + 3.2, hy + 4.0)], C["SKIN0"], 1)
    # cheek / brow highlight
    c.line([(hx + 2.4, hy - 1.8), (hx + 4.4, hy - 1.6)], C["SKIN2"], 1)
    c.px(hx + 2.8, hy + 2.2, C["SKIN2"])
    c.px(hx + 3.2, hy + 1.0, C["SKIN2"])
    # nose & mouth
    c.px(hx + 5.0, hy + 1.8, C["SKIN0"])
    c.px(hx + 3.2, hy + 3.6, C["SKIN0"])
    c.px(hx + 2.4, hy + 3.8, C["SKIN0"])
    # temporal mark on cheek/neck
    if p.glow_chest > 0.4:
        c.px(hx - 1.2, hy + 2.4, C["CYAN2"])
        c.px(hx - 1.8, hy + 3.6, C["CYAN1"])
        c.px(hx - 0.8, hy + 5.2, C["CYAN2"])
    out = c.outline(OUT, 1)
    c.img = out.img
    c.d = out.d

    # --- hair: layered spiky silver-white anime hair
    hair = Canvas(W, H)
    # back hair mass / swept spikes behind head
    back_spikes = [
        [(hx - 2.5, hy - 5.0), (hx - 9.5 - hs, hy - 2.0), (hx - 12.5 - hs * 1.4, hy + 2.4), (hx - 7.5 - hs, hy + 0.6), (hx - 8.0 - hs * 0.6, hy + 4.8), (hx - 4.6, hy + 1.6), (hx - 4.4, hy + 4.2), (hx - 1.0, hy - 0.4)],
    ]
    for sp in back_spikes:
        hair.poly(sp, C["HAIR1"])
    # top & crown mass
    crown = [(hx - 5.0, hy - 2.0), (hx - 6.6, hy - 5.8), (hx - 3.4, hy - 5.4), (hx - 2.8, hy - 8.4), (hx - 0.2, hy - 6.4),
             (hx + 1.6, hy - 9.4), (hx + 2.8, hy - 6.4), (hx + 5.4, hy - 7.0), (hx + 5.2, hy - 4.2), (hx + 6.0, hy - 1.0),
             (hx + 3.4, hy - 3.4), (hx + 0.4, hy - 4.8), (hx - 2.6, hy - 3.2)]
    hair.poly(crown, C["HAIR1"])
    # bright top layer
    hair.poly([(hx - 4.6, hy - 4.8), (hx - 3.2, hy - 5.2), (hx - 2.6, hy - 7.6), (hx - 0.6, hy - 5.8),
               (hx + 1.4, hy - 8.4), (hx + 2.2, hy - 5.8), (hx + 4.6, hy - 6.2), (hx + 3.6, hy - 4.2),
               (hx + 0.2, hy - 5.0), (hx - 2.2, hy - 3.8)], C["HAIR2"])
    # crown highlights
    hair.line([(hx - 3.0, hy - 6.8), (hx - 2.4, hy - 5.4)], C["HAIR3"], 1)
    hair.line([(hx + 1.2, hy - 7.6), (hx + 1.6, hy - 6.0)], C["HAIR3"], 1)
    hair.line([(hx + 3.8, hy - 5.8), (hx + 3.2, hy - 4.4)], C["HAIR3"], 1)
    hair.px(hx - 0.8, hy - 5.8, C["HAIR3"])
    # front bangs — long diagonal fringe crossing brow, leaving glowing eye visible
    bangs = [
        [(hx + 0.4, hy - 4.8), (hx + 4.6, hy - 4.0), (hx + 6.2, hy - 0.6), (hx + 4.8, hy - 1.8), (hx + 4.8, hy + 1.4), (hx + 3.2, hy - 1.8), (hx + 2.2, hy - 0.4), (hx + 1.6, hy - 2.6), (hx - 0.8, hy - 1.8)],
        [(hx - 3.6, hy - 4.2), (hx - 0.4, hy - 4.6), (hx - 0.2, hy - 0.8), (hx - 1.6, hy + 0.2), (hx - 1.8, hy - 2.2), (hx - 3.0, hy - 1.2), (hx - 2.8, hy - 2.8)],
    ]
    hair.poly(bangs[0], C["HAIR2"])
    hair.poly(bangs[1], C["HAIR1"])
    # shading strands
    hair.line([(hx + 0.8, hy - 3.6), (hx + 3.4, hy - 2.4), (hx + 4.6, hy + 0.2)], C["HAIR0"], 1)
    hair.line([(hx + 1.4, hy - 2.4), (hx + 2.8, hy - 1.0)], C["HAIR3"], 1)
    hair.line([(hx - 5.4 - hs * 0.2, hy - 0.4), (hx - 9.8 - hs, hy + 1.0)], C["HAIR0"], 1)
    hair.line([(hx - 2.6, hy + 0.6), (hx - 4.4, hy + 1.2)], C["HAIR0"], 1)
    # strand highlights on back spikes
    hair.line([(hx - 4.2, hy - 2.0), (hx - 8.4 - hs, hy - 0.6)], C["HAIR2"], 1)
    hair.px(hx - 9.8 - hs, hy + 1.6, C["HAIR2"])
    # outline hair and composite
    hair_o = hair.outline(OUT, 1)
    c.img.alpha_composite(hair_o.img)
    c.d = ImageDraw.Draw(c.img)

    # --- eye (over hair bang): piercing glowing blue eye + brows
    ex, ey = int(round(hx + 2)), int(round(hy - 1))
    c.line([(ex - 1, ey - 2), (ex + 2, ey - 2)], C["HAIR0"], 1)  # brow
    if p.eye_blink:
        c.line([(ex, ey), (ex + 2, ey)], C["OUT"], 1)
    else:
        c.px(ex, ey, C["OUT"])
        c.px(ex + 1, ey, C["EYE2"])
        c.px(ex + 2, ey - 1, C["EYE"])
        c.px(ex + 1, ey + 1, C["EYE"])
        c.px(ex + 2, ey, C["EYE3"])
        if p.eye_glow > 0.2:
            gx, gy = ex + 2, ey
            glow(c, gx, gy, 3.5 * p.eye_glow, C["EYE"], 0.45 * p.eye_glow, steps=3, seed=7)
            # re-apply bright core over glow
            c.px(ex + 1, ey, C["EYE2"])
            c.px(ex + 2, ey, C["EYE3"])
            c.px(ex + 1, ey + 1, C["EYE"])
            c.px(ex, ey, C["OUT"])


def draw_nox(p: Pose) -> Canvas:
    c = Canvas(W, H)
    hip = (22 + p.hip_dx, 42 + p.bob)
    sh = add(hip, rot((0.0, -14.0), p.lean))

    # back shoulder & hand joints
    sh_b = add(sh, rot((-3.0, 1.2), p.lean))
    sh_f = add(sh, rot((3.4, 1.0), p.lean))
    hc = add(sh, rot((1.8, -8.4), p.lean * 0.55))
    hc = add(hc, p.head)

    # 1. cloak behind everything
    if not p.no_cloak:
        cloak_c = Canvas(W, H)
        _draw_cloak(cloak_c, sh, hip, p)
        c.img.alpha_composite(cloak_c.img)
        c.d = ImageDraw.Draw(c.img)

    # 2. back arm
    back_c = Canvas(W, H)
    target_b = add(sh_b, p.hand_b)
    _draw_arm(back_c, sh_b, target_b, False, p.arm_b_bend, p)
    back_c = back_c.outline(OUT, 1)
    c.img.alpha_composite(back_c.img)

    # 3. legs (back then front)
    leg_c = Canvas(W, H)
    _draw_leg(leg_c, add(hip, (-2.0, 0.0)), p.foot_b, False, p)
    _draw_leg(leg_c, add(hip, (2.0, 0.0)), p.foot_f, True, p)
    leg_c = leg_c.outline(OUT, 1)
    c.img.alpha_composite(leg_c.img)

    # 4. torso + tassets
    torso_c = Canvas(W, H)
    _draw_torso(torso_c, sh, hip, p)
    c.img.alpha_composite(torso_c.img)

    # 5. sword in front hand
    hand_f_world = add(sh_f, p.hand_f)
    sword_c = Canvas(W, H)
    _draw_sword(sword_c, hand_f_world, p.sword, p)
    c.img.alpha_composite(sword_c.img)

    # 6. front arm over grip
    arm_c = Canvas(W, H)
    _draw_arm(arm_c, sh_f, hand_f_world, True, p.arm_f_bend, p, holding=True)
    arm_c = arm_c.outline(OUT, 1)
    c.img.alpha_composite(arm_c.img)

    # 7. pauldron
    paul_c = Canvas(W, H)
    _draw_pauldron(paul_c, sh, p)
    c.img.alpha_composite(paul_c.img)

    # 8. head + hair
    head_c = Canvas(W, H)
    _draw_head(head_c, hc, p)
    c.img.alpha_composite(head_c.img)

    # 9. ragged high collar / hood rim around neck behind/side of head
    col_c = Canvas(W, H)
    def P(x, y):
        return add(sh, rot((x, y), p.lean))
    col_c.poly([P(-5.6, -12.0), P(-8.2, -14.6), P(-4.2, -14.2), P(-0.6, -12.4), P(-1.8, -10.6), P(-5.0, -10.2)], C["CLOAK2"])
    col_c.poly([P(-6.6, -13.8), P(-8.0, -14.8), P(-4.6, -14.0), P(-2.8, -13.0)], C["CLOAK3"])
    col_c.line([P(-5.2, -11.4), P(-2.0, -11.0), P(2.2, -12.0)], C["CLOAK0"], 1)
    col_c.px(*[int(round(v)) for v in P(-4.2, -12.6)], C["GOLD1"])
    col_o = col_c.outline(OUT, 1)
    c.img.alpha_composite(col_o.img)
    c.d = ImageDraw.Draw(c.img)

    # 10. energy aura / temporal overlays
    if p.aura > 0:
        ac = C.get(p.aura_col, C["CYAN2"])
        ad = C.get(p.aura_col + "0", C["CYAN1"]) if (p.aura_col + "0") in C else C["CYAN1"]
        for i in range(int(3 + p.aura * 5)):
            ang = p.t * 5.0 + i * 2.4
            rx = 13 + 2 * math.sin(i * 1.7 + p.t)
            ry = 21 + 2 * math.cos(i * 2.1)
            x = 23 + math.cos(ang) * rx
            y = 38 + math.sin(ang) * ry
            c.px(x, y, ac if i % 2 else ad)
            if p.aura > 0.65:
                c.px(x + 1, y, C["EYE3"])
        if p.aura > 0.5:
            glow(c, 22, 38, 22, ad, 0.10 * p.aura, steps=3, seed=11)

    # dissolve / death / respawn pixel disintegration
    if p.dissolve > 0:
        arr = c.arr()
        rng = np.random.default_rng(1234)
        noise = rng.random((H, W))
        yy = np.linspace(0, 1, H)[:, None]
        # dissolve from bottom upward with noisy threshold
        prob = (1 - yy) * 0.8 + 0.1
        mask = noise < (p.dissolve * 1.15 - (1 - prob) * 0.0)
        # bias: lower rows vanish first
        cut = noise + (yy - 0.35) * 0.9 + (p.dissolve * 1.8 - 0.55)
        keep = cut > (1.0 - p.dissolve * 0.4)
        arr[~keep, 3] = 0
        # add drifting temporal motes
        out = Canvas(W, H)
        out.set_arr(arr)
        c = out
        for i in range(int(p.dissolve * 26)):
            r = np.random.default_rng(100 + i)
            x = int(r.integers(8, 40))
            y = int(60 - r.random() * 30 * p.dissolve + 8 * p.dissolve)
            if 0 <= x < W and 0 <= y < H:
                c.px(x, y, C["CYAN2"] if i % 3 else C["CYAN3"])
                if i % 4 == 0:
                    c.px(x + 1, y, C["CYAN1"])

    if p.alpha < 0.999:
        arr = c.arr().astype(np.float32)
        arr[..., 3] *= p.alpha
        c.set_arr(np.clip(arr, 0, 255).astype(np.uint8))
    return c


# ImageDraw import used in _draw_head; keep at bottom to avoid reorder issues
from PIL import ImageDraw  # noqa: E402


# ---------------------------------------------------------------------------
# Animation definitions
# ---------------------------------------------------------------------------
def _base(**kw) -> Pose:
    return Pose(**kw)


def anim_idle() -> list[Canvas]:
    frames = []
    for i in range(8):
        t = i / 8.0
        br = math.sin(t * math.tau)
        bob = 0.6 * br - 0.3
        sway = 2.0 + 1.2 * math.sin(t * math.tau + 0.4)
        lift = -1.0 + 0.9 * math.sin(t * math.tau + 1.2)
        p = _base(bob=bob, lean=0.05 + 0.015 * br, foot_b=(18, 59), foot_f=(27, 59),
                  hand_b=(-4.0 - 0.3 * br, 13.6), hand_f=(6.2, 11.8 + 0.4 * br),
                  sword=1.02 + 0.03 * br, cloak=(sway, lift), hair=0.5 * br,
                  eye_blink=(i == 6), tabard=0.6 * math.sin(t * math.tau + 2.0), t=t)
        frames.append(draw_nox(p))
    return frames


def _walk_pose(i: int, n: int, run: bool = False) -> Pose:
    t = i / n
    ph = t * math.tau
    # stride ellipse; front foot swings forward on positive sin
    stride = 10.5 if run else 6.5
    lift_h = 7.5 if run else 4.2
    fx = 24.8 + math.cos(ph) * stride
    fy = 59.0 - max(0.0, math.sin(ph)) * lift_h
    bx = 22.2 - math.cos(ph) * stride
    by = 59.0 - max(0.0, -math.sin(ph)) * lift_h
    bounce = abs(math.sin(ph)) if run else abs(math.sin(ph))
    bob = (-2.6 if run else -1.2) + bounce * (2.4 if run else 1.5)
    lean = 0.27 if run else 0.10
    swing = math.sin(ph)
    p = _base(
        bob=bob, lean=lean, foot_b=(bx, by), foot_f=(fx, fy),
        hand_b=(-3.0 - swing * (7.0 if run else 4.0), 12.0 - abs(swing) * 1.5),
        hand_f=(4.5 + swing * (3.5 if run else 2.0), 10.0 + abs(swing) * 1.0),
        sword=(1.62 if run else 1.38) - swing * (0.18 if run else 0.10),
        cloak=((8.5 if run else 4.2) + math.sin(ph * 2 + 0.5) * 1.6, (5.5 if run else 2.2) + math.cos(ph * 2) * 1.0),
        cloak_flare=0.5 if run else 0.12,
        hair=(-0.8 if run else 0.2) + 0.5 * math.sin(ph * 2),
        tabard=1.0 * math.sin(ph + 0.8) + (1.2 if run else 0.3),
        arm_f_bend=1.0, arm_b_bend=-1.0,
        hip_dx=1.2 if run else 0.4,
        t=t,
    )
    # arms swing opposite legs
    p.hand_b = (-3.2 + swing * (6.0 if run else 3.0), 12.5 - abs(swing) * 1.0)
    p.hand_f = (5.2 + swing * (4.0 if run else 2.2), 11.0 + abs(swing) * 1.2)
    return p


def anim_walk() -> list[Canvas]:
    return [draw_nox(_walk_pose(i, 8, run=False)) for i in range(8)]


def anim_run() -> list[Canvas]:
    return [draw_nox(_walk_pose(i, 8, run=True)) for i in range(8)]


def anim_jump() -> list[Canvas]:
    frames = []
    poses = [
        _base(bob=1.5, hip_dx=0.5, lean=0.18, foot_b=(18, 56), foot_f=(27, 58), hand_b=(-5, 15), hand_f=(5, 8), sword=1.25, cloak=(3, -2), cloak_flare=0.2, hair=0.4, aura=0.25, t=0.1),
        _base(bob=-2.5, hip_dx=1.0, lean=0.12, foot_b=(17, 53), foot_f=(28, 55), hand_b=(-6, 11), hand_f=(6, 9), sword=0.92, cloak=(4, 5), cloak_flare=0.55, hair=0.8, aura=0.45, t=0.3),
        _base(bob=-4.5, hip_dx=1.2, lean=0.06, foot_b=(16, 51), foot_f=(29, 52), hand_b=(-6, 9), hand_f=(7, 8), sword=0.80, cloak=(3, 8), cloak_flare=0.85, hair=1.0, aura=0.55, t=0.5),
        _base(bob=-5.0, hip_dx=1.2, lean=0.04, foot_b=(16, 50), foot_f=(29, 51), hand_b=(-6, 9), hand_f=(7, 8), sword=0.76, cloak=(2.5, 9), cloak_flare=0.9, hair=1.0, aura=0.4, t=0.7),
    ]
    return [draw_nox(p) for p in poses]


def anim_fall() -> list[Canvas]:
    frames = []
    for i in range(4):
        t = i / 4.0
        w = math.sin(t * math.tau)
        p = _base(bob=-2.0 + 0.5 * w, hip_dx=0.6, lean=-0.08 + 0.03 * w,
                  foot_b=(17 + 0.5 * w, 53 + 1.0 * w), foot_f=(28, 55.5 - 1.0 * w),
                  hand_b=(-8, 8 + 1.0 * w), hand_f=(7, 7 + 0.8 * w), sword=0.62 + 0.08 * w,
                  cloak=(2.0 + 1.5 * w, 10.0 + 1.2 * math.cos(t * math.tau)), cloak_flare=0.95,
                  hair=1.4 + 0.8 * w, aura=0.25, t=t)
        frames.append(draw_nox(p))
    return frames


def anim_double_jump() -> list[Canvas]:
    frames = []
    # spin/tuck with temporal ring
    for i in range(6):
        t = i / 5.0
        ang = t * math.tau * 0.55
        p = _base(bob=-1.5 - 2.0 * math.sin(t * math.pi), hip_dx=1.2, lean=0.30 * math.sin(t * math.pi),
                  foot_b=(19 + 3 * math.sin(ang), 53 - 3 * math.sin(ang) - 3 * math.sin(t * math.pi)),
                  foot_f=(27 - 2 * math.sin(ang), 54 - 1 * math.sin(ang) - 4 * math.sin(t * math.pi)),
                  hand_b=(-6 - 2 * math.sin(t * math.pi), 9), hand_f=(7, 7 - 2 * math.sin(t * math.pi)),
                  sword=0.45 + 1.7 * math.sin(t * math.pi), cloak=(3.5 + 2 * math.sin(t * math.pi), 8 + 3 * math.sin(t * math.pi)),
                  cloak_flare=1.0, hair=1.0 + 0.6 * math.sin(t * math.pi), aura=0.8, aura_col="CYAN", t=t)
        c = draw_nox(p)
        # spinning temporal ring around feet
        ring = Canvas(W, H)
        import math as _m
        cx, cy = 24, 52
        for k in range(18):
            a = k / 18 * math.tau + i * 0.7
            rx, ry = 15, 4.5
            x = cx + _m.cos(a) * rx
            y = cy + _m.sin(a) * ry
            col = C["CYAN3"] if k % 3 == 0 else C["CYAN2"] if k % 3 == 1 else C["CYAN1"]
            ring.px(x, y, with_alpha(col, 220))
            ring.px(x, y + 1, with_alpha(C["CYAN0"], 140))
        if i > 0:
            c.img.alpha_composite(ring.fade(0.55 + 0.4 * math.sin(t * math.pi)).img)
        frames.append(c)
    return frames


def anim_landing() -> list[Canvas]:
    frames = []
    specs = [(3.6, 0.18, 4.0, 0.9), (4.2, 0.24, 5.5, 1.0), (2.4, 0.16, 3.0, 0.6), (0.8, 0.07, 1.2, 0.2)]
    for i, (bob, lean, drop, flare) in enumerate(specs):
        p = _base(bob=bob, hip_dx=0.6, lean=lean, foot_b=(17.2, 59), foot_f=(28, 59),
                  hand_b=(-5, 13 + drop * 0.3), hand_f=(6.5, 11 + drop * 0.4), sword=1.10,
                  cloak=(2.5 + drop, -1.2 - flare * 3), cloak_flare=flare * 0.4, hair=0.6 * flare, tabard=1.0 * flare, t=i / 4)
        frames.append(draw_nox(p))
    return frames


def anim_dash() -> list[Canvas]:
    frames = []
    for i in range(4):
        t = i / 3.0
        p = _base(bob=2.2, hip_dx=2.5, lean=0.55, foot_b=(14, 57.5), foot_f=(28, 58.2),
                  hand_b=(-8, 13.5), hand_f=(3.0, 13.0), sword=2.05,
                  cloak=(12.5 + 2 * t, 3.2), cloak_flare=1.4, hair=-1.8, eye_glow=1.3, aura=0.65, aura_col="CYAN",
                  head=(0.8, 0.6), t=t)
        c = Canvas(W, H)
        # afterimage / speed streaks
        for k in range(3):
            ghost = draw_nox(replace(p, cloak=(p.cloak[0] + k, p.cloak[1]), alpha=0.22 - 0.05 * k, aura=0.0))
            g = ghost.shifted(-4 - 3 * k, 0)
            # tint cyan
            arr = g.arr().astype(np.float32)
            m = arr[..., 3] > 0
            arr[m, 0] = arr[m, 0] * 0.35 + C["CYAN2"][0] * 0.5
            arr[m, 1] = arr[m, 1] * 0.5 + C["CYAN2"][1] * 0.5
            arr[m, 2] = arr[m, 2] * 0.6 + C["CYAN3"][2] * 0.4
            g.set_arr(np.clip(arr, 0, 255).astype(np.uint8))
            c.img.alpha_composite(g.img)
        main = draw_nox(p)
        c.img.alpha_composite(main.img)
        # speed lines
        for k in range(4):
            y = 30 + k * 7
            x0 = 2 + (i + k) % 3
            c.line([(x0, y), (x0 + 7, y)], with_alpha(C["CYAN2"], 170 - k * 25), 1)
        frames.append(c)
    return frames


def _sword_slash_vfx(c: Canvas, arc_cx, arc_cy, radius, a0, a1, thick, col_outer, col_core, alpha=255):
    """Pixelated crescent sword trail."""
    steps = max(10, int(abs(a1 - a0) * radius * 1.4))
    for k in range(steps):
        t = k / (steps - 1)
        a = a0 + (a1 - a0) * t
        r = radius * (0.88 + 0.12 * math.sin(t * math.pi))
        # taper thickness at ends
        th = thick * math.sin(t * math.pi) ** 0.6
        for j in range(int(th) + 1):
            rr = r - j
            x = arc_cx + math.cos(a) * rr
            y = arc_cy + math.sin(a) * rr
            if j < max(1, th * 0.35):
                c.px(x, y, with_alpha(col_core, alpha))
            elif j < max(2, th * 0.7):
                c.px(x, y, with_alpha(col_outer, int(alpha * 0.8)))
            elif j % 2 == 0:
                c.px(x, y, with_alpha(C["CYAN0"], int(alpha * 0.5)))


def _add_slash(c: Canvas, cx, cy, radius, a0, a1, thick, alpha=255):
    v = Canvas(W, H)
    _sword_slash_vfx(v, cx, cy, radius, a0, a1, thick, C["CYAN2"], C["EYE3"], alpha)
    # composite
    c.img.alpha_composite(v.img)
    c.d = ImageDraw.Draw(c.img)


def anim_attack() -> list[Canvas]:
    """Six-frame sword slash. Anticipation -> cut -> follow-through."""
    specs = [
        # bob, lean, foot_b, foot_f, hand_b, hand_f, sword, cloak, flare, arc:(a0,a1,alpha,rad,thick)
        (1.2, -0.10, (17, 59), (27, 59), (-5, 13), (2.0, 5.0), -1.95, (1.5, 0.0), 0.15, None),
        (0.2, 0.16, (16, 59), (29, 59), (-7, 11), (7.0, 4.0), -1.25, (4.0, 1.0), 0.45, (-2.9, -1.5, 180, 22, 7.5)),
        (2.0, 0.44, (15, 59), (31, 59), (-9, 13), (9.0, 9.5), 0.42, (7.5, 2.0), 0.8, (-1.7, 0.45, 255, 23, 9.5)),
        (2.6, 0.50, (15, 59), (31, 59), (-9, 14), (7.5, 13.0), 1.02, (8.5, 1.5), 0.9, (-0.3, 1.1, 150, 23, 7.0)),
        (1.6, 0.30, (16, 59), (29, 59), (-7, 14), (6.5, 13.0), 1.15, (5.0, 0.5), 0.45, None),
        (0.6, 0.14, (17, 59), (27, 59), (-5, 13), (6.0, 12.5), 1.08, (2.5, -0.5), 0.2, None),
    ]
    frames = []
    for i, (bob, lean, fb, ff, hb, hf, sw, cl, fl, arc) in enumerate(specs):
        p = _base(bob=bob, hip_dx=0.8 + lean * 2, lean=lean, foot_b=fb, foot_f=ff, hand_b=hb, hand_f=hf, sword=sw,
                  cloak=cl, cloak_flare=fl, hair=0.4 + fl, tabard=fl, aura=0.25 + fl * 0.5, arm_f_bend=1.0, arm_b_bend=-1.0, t=i / 6)
        c = draw_nox(p)
        if arc:
            a0, a1, alpha, rad, thick = arc
            _add_slash(c, 22 + lean * 8, 39, rad, a0, a1, thick, alpha)
        # impact glint on cut frames
        if i == 2:
            star4(c, 42, 46, 3, C["EYE3"], C["CYAN2"], 230)
        frames.append(c)
    return frames


def anim_combo() -> list[Canvas]:
    """Frames 0-5: rising backhand (combo hit 2). Frames 6-11: overhead temporal finisher (combo hit 3)."""
    frames = []
    # --- part 1: backhand / rising cut
    specs1 = [
        (1.8, 0.32, (16, 59), (30, 59), (-8, 13), (8.5, 12.0), 1.15, (6.5, 1.0), 0.5, None),
        (1.4, 0.28, (16, 59), (30, 59), (-8, 12), (8.0, 9.5), 0.45, (7.0, 2.0), 0.65, (1.25, -0.15, 200, 23, 8.5)),
        (0.6, 0.12, (17, 59), (28, 59), (-7, 11), (6.0, 4.0), -0.75, (5.0, 2.5), 0.8, (0.65, -1.55, 255, 23, 9.5)),
        (-0.4, -0.02, (17, 59), (27, 59), (-6, 11), (4.0, 4.0), -1.55, (3.0, 2.0), 0.6, (-0.9, -2.15, 150, 22, 6.5)),
        (0.2, 0.05, (17, 59), (27, 59), (-5, 12), (4.5, 6.0), -1.75, (2.0, 0.5), 0.3, None),
        (0.6, 0.03, (18, 59), (27, 59), (-4, 13), (5.0, 9.0), -1.4, (2.0, -0.5), 0.2, None),
    ]
    for i, (bob, lean, fb, ff, hb, hf, sw, cl, fl, arc) in enumerate(specs1):
        p = _base(bob=bob, hip_dx=1.0, lean=lean, foot_b=fb, foot_f=ff, hand_b=hb, hand_f=hf, sword=sw,
                  cloak=cl, cloak_flare=fl, hair=0.4 + fl * 0.6, tabard=fl, aura=0.3 + fl * 0.5, t=i / 6)
        c = draw_nox(p)
        if arc:
            a0, a1, alpha, rad, thick = arc
            _add_slash(c, 24, 37, rad, a0, a1, thick, alpha)
        if i == 2:
            star4(c, 23, 14, 3, C["EYE3"], C["CYAN2"], 230)
        frames.append(c)
    # --- part 2: overhead temporal finisher with ground shock
    specs2 = [
        (0.8, -0.08, (17, 59), (27, 59), (-6, 12), (3.5, 2.0), -2.35, (2.5, 1.5), 0.4, None),
        (-0.8, -0.22, (16, 59), (28, 59), (-8, 10), (2.0, -1.0), -2.85, (3.0, 4.0), 0.7, None),
        (0.6, 0.10, (15, 59), (29, 59), (-8, 11), (7.5, 1.0), -1.85, (5.5, 5.0), 1.0, (-3.05, -1.35, 230, 24, 10.0)),
        (3.4, 0.42, (14, 59), (31, 59), (-9, 14), (9.0, 13.5), 0.82, (9.5, 3.0), 1.15, (-1.75, -0.25, 255, 24, 10.5)),
        (4.2, 0.48, (14, 59), (31, 59), (-9, 15), (8.5, 14.5), 1.15, (10.5, 1.0), 1.0, None),
        (2.6, 0.30, (16, 59), (29, 59), (-7, 14), (7.0, 13.0), 1.12, (6.0, 0.0), 0.5, None),
    ]
    for j, (bob, lean, fb, ff, hb, hf, sw, cl, fl, arc) in enumerate(specs2):
        p = _base(bob=bob, hip_dx=1.0 + lean * 2, lean=lean, foot_b=fb, foot_f=ff, hand_b=hb, hand_f=hf, sword=sw,
                  cloak=cl, cloak_flare=fl, hair=0.4 + fl, tabard=fl, aura=0.4 + fl * 0.6, t=(6 + j) / 6)
        c = draw_nox(p)
        if arc:
            a0, a1, alpha, rad, thick = arc
            _add_slash(c, 25, 30, rad, a0, a1, thick, alpha)
        if j >= 3:
            # temporal ground shock
            strength = [0.0, 0.0, 0.0, 1.0, 0.8, 0.4][j]
            glow(c, 40, 59, 9 * strength, C["CYAN2"], 0.4 * strength, 4, seed=j + 2)
            for k in range(int(8 * strength)):
                c.px(31 + k * 2 + (j - 3), 59 - (k % 3 == 0), C["CYAN2"] if k % 2 else C["CYAN3"])
                c.px(12 - k * 1.2, 59 - (k % 2), with_alpha(C["CYAN1"], int(200 * strength)))
        if j == 3:
            star4(c, 43, 56, 4, C["EYE3"], C["CYAN2"], 255)
        frames.append(c)
    return frames


def anim_damage() -> list[Canvas]:
    specs = [
        _base(bob=1.2, hip_dx=-2.8, lean=-0.38, foot_b=(15, 59), foot_f=(25, 58), hand_b=(-8, 8), hand_f=(1.5, 7.5), sword=-0.8, cloak=(7.5, 2.5), cloak_flare=0.8, hair=1.4, head=(-1.4, 0.8), eye_glow=0.4, tabard=1.4, t=0),
        _base(bob=2.2, hip_dx=-3.8, lean=-0.46, foot_b=(14, 59), foot_f=(24, 59), hand_b=(-9, 10), hand_f=(1.0, 10.0), sword=-0.45, cloak=(9.0, 3.2), cloak_flare=1.0, hair=1.8, head=(-1.8, 1.2), eye_blink=True, eye_glow=0.2, tabard=1.8, t=0.33),
        _base(bob=1.8, hip_dx=-2.0, lean=-0.2, foot_b=(16, 59), foot_f=(25, 59), hand_b=(-6, 12), hand_f=(2.5, 10.5), sword=0.1, cloak=(6.0, 1.8), cloak_flare=0.5, hair=1.0, head=(-1.0, 0.7), eye_glow=0.4, tabard=1.0, t=0.66),
    ]
    frames = []
    for i, p in enumerate(specs):
        c = draw_nox(p)
        # damage flash / hit sparks
        if i == 0:
            arr = c.arr().astype(np.float32)
            m = arr[..., 3] > 0
            arr[m, :3] = arr[m, :3] * 0.35 + 255 * 0.65
            c.set_arr(np.clip(arr, 0, 255).astype(np.uint8))
            star4(c, 36, 36, 4, C["EYE3"], C["CYAN2"], 255)
            c.line([(34, 31), (40, 24)], C["RED2"], 1)
            c.line([(37, 39), (44, 43)], C["RED2"], 1)
        elif i == 1:
            for k in range(4):
                c.px(37 + k * 2, 30 + k * 2, with_alpha(C["RED2"], 180 - k * 35))
        frames.append(c)
    return frames


def anim_death() -> list[Canvas]:
    frames = []
    # stagger -> drop to knee -> fall -> dissolve into motes
    specs = [
        _base(bob=0.5, hip_dx=-1.8, lean=-0.30, foot_b=(16, 59), foot_f=(26, 59), hand_b=(-7, 12), hand_f=(2.0, 11.0), sword=-0.35, cloak=(5.0, 1.5), cloak_flare=0.5, hair=1.0, head=(-1.2, 0.8), eye_blink=True, eye_glow=0.2, glow_chest=0.3, t=0),
        _base(bob=4.0, hip_dx=-0.4, lean=0.10, foot_b=(15, 59), foot_f=(28, 59), hand_b=(-5, 15.5), hand_f=(4.5, 15.2), sword=1.32, cloak=(3.0, 0.0), hair=0.4, eye_blink=True, eye_glow=0.15, glow_chest=0.25, head=(-0.4, 1.5), t=0.14),
        _base(bob=8.5, hip_dx=0.2, lean=0.32, foot_b=(13, 59), foot_f=(29, 59), hand_b=(-4, 17), hand_f=(5.5, 17.0), sword=1.42, cloak=(4.0, -1.5), hair=0.2, eye_blink=True, eye_glow=0.1, glow_chest=0.2, head=(0.2, 2.0), tabard=1.0, t=0.28),
        _base(bob=12.5, hip_dx=0.8, lean=0.72, foot_b=(12, 59), foot_f=(31, 59), hand_b=(-2, 18), hand_f=(7.0, 18.5), sword=1.52, cloak=(7.0, -2.0), cloak_flare=0.4, hair=0.4, eye_blink=True, eye_glow=0.0, glow_chest=0.15, head=(0.6, 2.5), dissolve=0.04, tabard=1.5, t=0.42),
        _base(bob=15.0, hip_dx=1.2, lean=1.02, foot_b=(11, 59), foot_f=(32, 59), hand_b=(-1, 18), hand_f=(8.0, 19.0), sword=1.6, cloak=(9.0, -2.5), cloak_flare=0.5, hair=0.4, eye_blink=True, eye_glow=0.0, glow_chest=0.1, head=(1.0, 2.6), dissolve=0.3, tabard=1.8, t=0.56),
        _base(bob=16.0, hip_dx=1.2, lean=1.08, foot_b=(11, 59), foot_f=(33, 59), hand_b=(-1, 18), hand_f=(8.0, 19.0), sword=1.62, cloak=(9.5, -2.5), cloak_flare=0.4, hair=0.4, eye_blink=True, eye_glow=0.0, glow_chest=0.0, head=(1.0, 2.6), dissolve=0.62, tabard=1.8, t=0.7),
        _base(bob=16.0, hip_dx=1.2, lean=1.10, foot_b=(11, 59), foot_f=(33, 59), hand_b=(-1, 18), hand_f=(8.0, 19.0), sword=1.62, cloak=(9.5, -2.5), hair=0.4, eye_blink=True, eye_glow=0.0, glow_chest=0.0, head=(1.0, 2.6), dissolve=0.86, tabard=1.8, t=0.84),
        _base(bob=16.0, hip_dx=1.2, lean=1.10, foot_b=(11, 59), foot_f=(33, 59), hand_b=(-1, 18), hand_f=(8.0, 19.0), sword=1.62, cloak=(9.5, -2.5), hair=0.4, eye_blink=True, eye_glow=0.0, glow_chest=0.0, head=(1.0, 2.6), dissolve=1.0, tabard=1.8, t=1.0),
    ]
    for i, p in enumerate(specs):
        c = draw_nox(p)
        if 3 <= i <= 6:
            # glowing Eternal Heart shard rising from chest
            rise = (i - 3) * 5
            sx, sy = 31 + (i % 2), 34 - rise
            glow(c, sx, sy, 4.5, C["CYAN2"], 0.55, 4, seed=20 + i)
            c.poly([(sx - 1, sy - 2), (sx + 2, sy - 1), (sx + 1, sy + 2), (sx - 1, sy + 1)], C["CYAN2"])
            c.px(sx, sy, C["EYE3"])
            star4(c, sx, sy, 2, C["EYE3"], C["CYAN2"], 220)
        frames.append(c)
    return frames


def anim_respawn() -> list[Canvas]:
    frames = []
    # rising motes coalesce, then NOX forms from light and stands up
    for i in range(9):
        t = i / 8.0
        if i < 3:
            c = Canvas(W, H)
            cx, cy = 24, 40
            glow(c, cx, cy, 15 + i * 2, C["CYAN2"], 0.20 + 0.14 * i, 5, seed=41 + i)
            # ring gathering
            for k in range(12 + i * 4):
                a = k * 2.399 + i * 0.6
                r = 18 - i * 4 + (k % 3)
                x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 1.3
                c.px(x, y, C["CYAN3"] if k % 3 == 0 else C["CYAN2"] if k % 3 == 1 else C["CYAN1"])
            if i == 1:
                c.line([(24, 48), (24, 34)], with_alpha(C["CYAN3"], 150), 1)
                c.line([(24, 34), (21, 31)], C["CYAN2"], 1)
                c.line([(24, 34), (27, 31)], C["CYAN2"], 1)
            if i == 2:
                p = _base(bob=4.0, lean=0.55, eye_blink=True, glow_chest=0.8, dissolve=0.5, cloak=(4, 0), tabard=0.5, t=t)
                g = draw_nox(p)
                arr = g.arr().astype(np.float32)
                m = arr[..., 3] > 0
                arr[m, :3] = arr[m, :3] * 0.3 + np.array(C["CYAN3"][:3], dtype=np.float32) * 0.7
                g.set_arr(np.clip(arr * np.array([1, 1, 1, 0.75]), 0, 255).astype(np.uint8))
                c.img.alpha_composite(g.img)
            frames.append(c)
            continue
        k = i - 3  # 0..5
        p = _base(bob=5.0 - k * 1.0, lean=0.42 - k * 0.065, foot_b=(18, 59), foot_f=(27, 59),
                  hand_b=(-4, 14), hand_f=(6.0, 12.5), sword=1.05, cloak=(3.0, 0.5 + k * 0.4), hair=0.3 + k * 0.1,
                  eye_blink=(k < 2), eye_glow=0.2 + k * 0.15, glow_chest=0.4 + k * 0.1, dissolve=max(0.0, 0.55 - k * 0.14), aura=0.5 * (1 - k / 6), t=t)
        c = draw_nox(p)
        if k == 2:
            arr = c.arr().astype(np.float32)
            m = arr[..., 3] > 0
            arr[m, :3] = arr[m, :3] * 0.75 + 255 * 0.25
            c.set_arr(np.clip(arr, 0, 255).astype(np.uint8))
        frames.append(c)
    return frames


def anim_freeze() -> list[Canvas]:
    frames = []
    specs = [
        (1.0, 0.05, (18, 59), (27, 59), (-5, 12), (5.0, 9.0), -0.35, (2.5, 0.0), 0.0, 0.3),
        (0.2, 0.12, (17, 59), (28, 59), (-6, 10), (8.0, 6.5), -0.85, (4.0, 1.0), 0.55, 0.7),
        (0.6, 0.16, (17, 59), (28, 59), (-7, 10), (10.0, 7.0), 0.05, (5.5, 1.5), 0.9, 1.0),
        (0.8, 0.16, (17, 59), (28, 59), (-7, 10), (10.0, 7.5), 0.10, (6.0, 1.5), 1.0, 1.0),
        (1.0, 0.10, (18, 59), (27, 59), (-6, 11), (8.0, 9.0), 0.55, (4.0, 0.5), 0.6, 0.7),
        (1.0, 0.06, (18, 59), (27, 59), (-5, 12), (6.0, 11.0), 0.95, (2.5, 0.0), 0.2, 0.4),
    ]
    for i, (bob, lean, fb, ff, hb, hf, sw, cl, fl, au) in enumerate(specs):
        p = _base(bob=bob, hip_dx=1.0, lean=lean, foot_b=fb, foot_f=ff, hand_b=hb, hand_f=hf, sword=sw, sword_glow=1.0,
                  cloak=cl, cloak_flare=fl, hair=0.4 + fl, tabard=fl * 0.8, aura=au * 0.8, aura_col="CYAN", eye_glow=1.0 + au, t=i / 6)
        c = draw_nox(p)
        if i >= 1:
            # outstretched left hand (back hand) casting freeze sigil
            bx, by = 13 - i * 0.5, 32 + (i % 2)
            for k in range(4):
                a = k * math.pi / 2 + i * 0.3
                c.line([(bx + math.cos(a) * 3, by + math.sin(a) * 3), (bx + math.cos(a) * 6, by + math.sin(a) * 6)], with_alpha(C["CYAN2"], 200), 1)
            c.px(bx, by, C["EYE3"])
            # floating ice-dust / frozen motes
            for k in range(8):
                x = 8 + (k * 7 + i * 5) % 34
                y = 12 + (k * 11 + i * 3) % 38
                c.px(x, y, with_alpha(C["CYAN2"] if k % 2 else C["EYE3"], 200))
        frames.append(c)
    return frames


def anim_rewind() -> list[Canvas]:
    frames = []
    specs = [
        (1.2, 0.02, (18, 59), (27, 59), (-5, 13), (4.0, 8.0), -0.5, (2.0, 0.0), 0.1, 0.3),
        (0.4, -0.02, (18, 59), (27, 59), (-5, 12), (3.0, 2.5), -1.7, (3.5, 2.0), 0.5, 0.7),
        (-0.2, -0.05, (18, 59), (27, 59), (-5, 12), (2.5, 0.5), -2.3, (5.0, 4.0), 0.8, 1.0),
        (-0.2, -0.05, (18, 59), (27, 59), (-5, 12), (2.5, 0.5), -2.35, (5.5, 4.0), 0.9, 1.0),
        (0.4, 0.0, (18, 59), (27, 59), (-4, 12), (4.0, 4.0), -1.8, (3.5, 2.0), 0.5, 0.7),
        (1.0, 0.04, (18, 59), (27, 59), (-4, 13), (5.5, 9.5), -0.4, (2.0, 0.0), 0.2, 0.4),
    ]
    for i, (bob, lean, fb, ff, hb, hf, sw, cl, fl, au) in enumerate(specs):
        p = _base(bob=bob, hip_dx=0.4, lean=lean, foot_b=fb, foot_f=ff, hand_b=hb, hand_f=hf, sword=sw, sword_glow=1.0,
                  cloak=cl, cloak_flare=fl, hair=0.2, tabard=fl * 0.5, aura=au * 0.7, aura_col="CYAN", eye_glow=1.1, glow_chest=1.2, t=i / 6)
        c = draw_nox(p)
        if i >= 1:
            # backward-turning clock ring above raised sword
            ring = Canvas(W, H)
            cx, cy = 26, 15
            rx, ry = 14, 5
            segs = 20
            for k in range(segs):
                a = (k / segs) * math.tau
                x = cx + math.cos(a) * rx
                y = cy + math.sin(a) * ry
                col = C["EYE3"] if k % 4 == 0 else C["CYAN2"] if k % 2 == 0 else C["CYAN1"]
                if k % 5 != 0:
                    ring.px(x, y, with_alpha(col, 200))
            # clock hand turning backwards
            ha = -i * 0.9
            ring.line([(cx, cy), (cx + math.cos(ha) * 8, cy + math.sin(ha) * 4)], C["EYE3"], 1)
            ring.line([(cx, cy), (cx - math.sin(ha) * 3, cy + math.cos(ha) * 2)], C["GOLD2"], 1)
            ring.px(cx, cy, C["GOLD2"])
            # sparks
            for k in range(10):
                a = k * 2.1 - i * 0.8
                r = 9 + (k % 4) * 2.5
                x = 24 + math.cos(a) * r
                y = 34 + math.sin(a) * r * 0.8 + (i % 2)
                ring.px(x, y, with_alpha(C["CYAN2"] if k % 2 else C["CYAN3"], 210))
            c.img.alpha_composite(ring.fade(0.65 + 0.3 * au).img)
        frames.append(c)
    return frames


def anim_break() -> list[Canvas]:
    frames = []
    specs = [
        (0.6, -0.05, (18, 59), (27, 59), (-5, 12), (3.5, 3.0), -2.0, (2.0, 0.5), 0.2, 0.3),
        (-0.5, -0.18, (17, 59), (28, 59), (-7, 10), (2.5, 0.0), -2.65, (3.0, 3.5), 0.6, 0.6),
        (2.2, 0.32, (15, 59), (30, 59), (-9, 14), (8.0, 12.0), 0.85, (7.5, 3.5), 1.1, 0.9),
        (4.6, 0.52, (14, 59), (31, 59), (-9, 16), (7.0, 15.0), 1.28, (10.5, 1.0), 1.2, 1.0),
        (4.2, 0.46, (15, 59), (30, 59), (-8, 15), (7.0, 14.5), 1.25, (9.0, 1.0), 1.0, 0.9),
        (2.4, 0.28, (16, 59), (29, 59), (-7, 14), (6.5, 13.0), 1.15, (6.0, 0.0), 0.5, 0.5),
    ]
    for i, (bob, lean, fb, ff, hb, hf, sw, cl, fl, au) in enumerate(specs):
        p = _base(bob=bob, hip_dx=1.0 + lean * 2, lean=lean, foot_b=fb, foot_f=ff, hand_b=hb, hand_f=hf, sword=sw, sword_glow=1.2,
                  cloak=cl, cloak_flare=fl, hair=0.4 + fl, tabard=fl, aura=au * 0.9, aura_col="CYAN", eye_glow=1.0 + au, glow_chest=1.0 + au, t=i / 6)
        c = draw_nox(p)
        if i >= 2:
            s = [0, 0, 0.55, 1.0, 0.85, 0.45][i]
            # shockwave on the ground
            glow(c, 38, 60, 10 * s + 2, C["CYAN2"], 0.5 * s, 5, seed=60 + i)
            for k in range(int(14 * s)):
                x = 38 + k * 0.55 * s + (k % 2)
                y = 59 - (k % 3) * (1 + (k % 4 == 0))
                c.px(x, y, C["EYE3"] if k % 3 == 0 else C["CYAN2"] if k % 3 == 1 else C["CYAN1"])
            for k in range(int(11 * s)):
                x = 36 - k * 0.9
                y = 59 - (k % 2)
                c.px(x, y, with_alpha(C["CYAN2"], int(220 * s)))
            # ground crack lines
            if i in (3, 4):
                c.line([(37, 61), (33, 62), (30, 61)], with_alpha(C["CYAN3"], 160), 1)
                c.line([(38, 61), (42, 62), (46, 61)], with_alpha(C["CYAN2"], 160), 1)
        frames.append(c)
    return frames


def anim_shift() -> list[Canvas]:
    frames = []
    specs = [
        (0.8, 0.04, (18, 59), (27, 59), (-5, 12), (4.5, 9.0), -0.9, (2.5, 0.0), 0.2, 0.3),
        (0.2, -0.04, (18, 59), (27, 59), (-7, 10), (5.0, 5.0), -1.6, (4.5, 2.0), 0.6, 0.7),
        (-0.4, -0.10, (18, 59), (27, 59), (-8, 9), (5.5, 2.5), -2.1, (6.5, 4.0), 0.9, 1.0),
        (-0.4, -0.10, (18, 59), (27, 59), (-8, 9), (5.5, 2.5), -2.1, (7.0, 4.0), 1.0, 1.0),
        (0.2, 0.0, (18, 59), (27, 59), (-6, 10), (5.0, 5.0), -1.5, (4.0, 2.0), 0.6, 0.8),
        (0.8, 0.05, (18, 59), (27, 59), (-5, 12), (5.0, 9.5), -0.6, (2.5, 0.0), 0.2, 0.4),
    ]
    for i, (bob, lean, fb, ff, hb, hf, sw, cl, fl, au) in enumerate(specs):
        p = _base(bob=bob, hip_dx=0.4, lean=lean, foot_b=fb, foot_f=ff, hand_b=hb, hand_f=hf, sword=sw,
                  cloak=cl, cloak_flare=fl, hair=-0.4 * fl, tabard=fl * 0.5, aura=au, aura_col="VIOLET" if "VIOLET" in C else "CYAN", eye_glow=1.2, glow_chest=1.2, t=i / 6)
        c = draw_nox(p)
        s = au
        if i >= 1 and i <= 4:
            # two offset "temporal echo" silhouettes (magenta & cyan) behind NOX
            for side, col, dx in ((-1, C["MAGENTA2"], -3 - i % 2), (1, C["CYAN2"], 3 + i % 2)):
                ghost = c.silhouette(with_alpha(col, int(95 * s))).shifted(dx, 0 if side < 0 else 1)
                # draw ghost behind? Composite now gives translucent echo overlay; reduce to edges by eroding? fine
                base = Canvas(W, H)
                base.img.alpha_composite(ghost.img)
                base.img.alpha_composite(c.img)
                # only apply once after both? rebuild below
            # do proper: copy main, draw ghost, then main
            base = Canvas(W, H)
            for side, col, dx in ((-1, C["VIOLET2"], -4 - i % 2), (1, C["CYAN2"], 4 + i % 2)):
                ghost = c.silhouette(with_alpha(col, int(105 * s))).shifted(dx, 0 if side < 0 else 1)
                base.img.alpha_composite(ghost.img)
            base.img.alpha_composite(c.img)
            c = base
            # swirling temporal rift ring around body
            ring = Canvas(W, H)
            cx, cy = 24, 36
            for k in range(22):
                a = k / 22 * math.tau + i * 0.55
                rx, ry = 15 + (k % 2), 22
                x, y = cx + math.cos(a) * rx, cy + math.sin(a) * ry
                col = C["VIOLET2"] if k % 2 else C["CYAN2"]
                if k % 3 != 0:
                    ring.px(x, y, with_alpha(col, int(210 * s)))
                    ring.px(x, y - 1, with_alpha(col, int(110 * s)))
            # glitch blocks
            for k in range(5):
                gx = 6 + (k * 9 + i * 3) % 34
                gy = 14 + (k * 13 + i * 5) % 38
                ring.line([(gx, gy), (gx + 3, gy)], with_alpha(C["MAGENTA2"] if k % 2 else C["CYAN2"], int(170 * s)), 1)
            c.img.alpha_composite(ring.img)
            c.d = ImageDraw.Draw(c.img)
        frames.append(c)
    return frames


ANIMATIONS = {
    "idle": (anim_idle, 8, True, 8),
    "walk": (anim_walk, 10, True, 8),
    "run": (anim_run, 12, True, 8),
    "jump": (anim_jump, 10, False, 4),
    "fall": (anim_fall, 10, True, 4),
    "double_jump": (anim_double_jump, 14, False, 6),
    "landing": (anim_landing, 14, False, 4),
    "dash": (anim_dash, 14, False, 4),
    "sword_attack": (anim_attack, 16, False, 6),
    "sword_combo": (anim_combo, 16, False, 12),
    "damage": (anim_damage, 12, False, 3),
    "death": (anim_death, 10, False, 8),
    "respawn": (anim_respawn, 10, False, 9),
    "time_freeze": (anim_freeze, 12, False, 6),
    "time_rewind": (anim_rewind, 12, False, 6),
    "time_break": (anim_break, 12, False, 6),
    "time_shift": (anim_shift, 12, False, 6),
}


def generate_all():
    return {name: (fn(), fps, loop, cols) for name, (fn, fps, loop, cols) in ANIMATIONS.items()}
