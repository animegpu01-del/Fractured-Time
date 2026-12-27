"""Seven modular 16x16 tilesets for FRACTURED TIME, one 16x4 (256x64) atlas each.

Tile id = row * 16 + col.  The ids are shared by all regions so the level
builder / game can use the same map codes everywhere:

 0 TOP_L     1 TOP_A     2 TOP_B     3 TOP_R     4 FILL_A    5 FILL_B
 6 LEFT      7 RIGHT     8 BOT_L     9 BOTTOM   10 BOT_R    11 BLOCK
12 FILL_C   13 PLAT_L   14 PLAT_M   15 PLAT_R   16 PLAT_B   17 STAIR_R
18 STAIR_L  19 CLIMB    20 WALL_T   21 WALL_A   22 WALL_B   23 WALL_CRACK
24 WALL_SLIT 25 BG_A    26 BG_B     27 BG_ARCH  28 PILLAR_T 29 PILLAR_M
30 PILLAR_B 31 WINDOW   32 DOOR_B   33 DOOR_T   34 GATE_B   35 GATE_T
36 RUIN_A   37 RUIN_B   38 RUIN_PIL 39 RUIN_ARCH 40 DECOR_A 41 DECOR_B
42 HANG_T   43 HANG_B   44 FG_A     45 FG_B     46 ANIM0    47 ANIM1
48 ANIM2    49 ANIM3    50 GLOW0    51 GLOW1    52 CRACK_A  53 CRACK_B
54 SPIKE_A  55 SPIKE_B  56 LIQ_T    57 LIQ_M    58 CLIMB_M  59 BANNER_M
60 RUBBLE_A 61 RUBBLE_B 62 RUNE     63 SECRET
"""
from __future__ import annotations

import math
import random

import numpy as np

from .pixelkit import Canvas, glow, star4, with_alpha, dither_rect
from .palettes import NOX as N, FORGOTTEN as F, FOREST as FO, DEPTHS as D, FROZEN as FR, DROWNED as DR, FRACTURED as FX, LASTHOUR as LH

TILE = 16
COLS = 16
ROWS = 4
ATLAS_W = TILE * COLS
ATLAS_H = TILE * ROWS

TILE_NAMES = {
    0: "top_left", 1: "top_a", 2: "top_b", 3: "top_right", 4: "fill_a", 5: "fill_b", 6: "left",
    7: "right", 8: "bottom_left", 9: "bottom", 10: "bottom_right", 11: "block", 12: "fill_c",
    13: "platform_left", 14: "platform_mid", 15: "platform_right", 16: "platform_b", 17: "stair_r",
    18: "stair_l", 19: "climb", 20: "wall_top", 21: "wall_a", 22: "wall_b", 23: "wall_crack",
    24: "wall_slit", 25: "bg_a", 26: "bg_b", 27: "bg_arch", 28: "pillar_top", 29: "pillar_mid",
    30: "pillar_base", 31: "window", 32: "door_body", 33: "door_top", 34: "gate_body", 35: "gate_top",
    36: "ruin_a", 37: "ruin_b", 38: "ruin_pillar", 39: "ruin_arch", 40: "decor_a", 41: "decor_b",
    42: "hang_top", 43: "hang_bottom", 44: "fg_a", 45: "fg_b", 46: "anim_0", 47: "anim_1",
    48: "anim_2", 49: "anim_3", 50: "glow_0", 51: "glow_1", 52: "crack_a", 53: "crack_b",
    54: "spike_a", 55: "spike_b", 56: "liquid_top", 57: "liquid_mid", 58: "climb_mid", 59: "banner_mid",
    60: "rubble_a", 61: "rubble_b", 62: "rune_floor", 63: "secret_wall",
}


# ---------------------------------------------------------------------------
# low-level helpers (all strictly on the 16x16 grid, hard pixels only)
# ---------------------------------------------------------------------------
def _line_noise(rng, n, lo, hi):
    return [rng.randint(lo, hi) for _ in range(n)]


def _surface(c: Canvas, st: dict, rng: random.Random, top, variant: int = 0, x0: int = 0, x1: int = 15):
    """Draw the region's surface skin from column x0..x1 starting at row `top`."""
    kind = st["surf"]
    hi, mid, lo = st["top_hi"], st["top_col"], st["top_lo"]
    solid = st["fill1"]
    w = x1 - x0 + 1
    if kind == "grass":
        for x in range(x0, x1 + 1):
            c.px(x, top, hi if (x + variant) % 3 else mid)
            c.px(x, top + 1, mid if (x + variant * 2) % 4 else hi)
            c.px(x, top + 2, lo)
            if (x * 7 + variant * 5) % 5 == 0:
                c.px(x, top + 3, lo)
            if (x * 3 + variant) % 4 == 1:
                c.px(x, top + 3, mid)
        # tiny blades
        for k in range(2 + variant % 2):
            bx = x0 + 1 + (k * 5 + variant * 3 + rng.randint(0, 2)) % max(1, w - 2)
            c.px(bx, top - 1, hi)
            if k == 0:
                c.px(bx + 1, top - 1, mid)
    elif kind == "snow":
        for x in range(x0, x1 + 1):
            c.px(x, top, hi)
            c.px(x, top + 1, mid if (x + variant) % 3 else hi)
            c.px(x, top + 2, lo)
            if (x * 5 + variant * 3) % 4 == 0:
                c.px(x, top + 3, lo)
            if (x * 3 + variant) % 5 == 2:
                c.px(x, top + 3, st["fill1"])
        for k in range(3):
            c.px(x0 + (k * 6 + variant * 2 + 1) % w, top + 1, hi)
    elif kind == "stone":
        for x in range(x0, x1 + 1):
            n = (x + variant) % 4
            c.px(x, top, hi if n != 3 else mid)
            c.px(x, top + 1, mid if n != 0 else hi)
            if n == 2:
                c.px(x, top + 2, mid)
            if n == 1 and (x + variant) % 3 == 0:
                c.px(x, top, lo)
        # joint notches
        for k in range(2):
            jx = x0 + (3 + k * 7 + variant * 2) % max(1, w)
            c.px(jx, top + 1, st["fill0"])
            c.px(jx, top + 2, st["fill0"])
    elif kind == "ash":
        for x in range(x0, x1 + 1):
            c.px(x, top, hi if (x - variant) % 3 else mid)
            c.px(x, top + 1, mid)
            c.px(x, top + 2, lo if (x + variant) % 2 else mid)
        # embers
        for k in range(2):
            ex = x0 + (k * 9 + variant * 4 + 2) % w
            c.px(ex, top + 1, st["glow"])
            c.px(ex + 1, top + 2, st["glow_hi"])
    elif kind == "coral":
        for x in range(x0, x1 + 1):
            c.px(x, top, hi if (x + variant) % 2 else mid)
            c.px(x, top + 1, mid)
            c.px(x, top + 2, lo if (x * 3 + variant) % 4 else mid)
            if (x + variant) % 5 == 0:
                c.px(x, top - 1, hi)
        for k in range(2):
            bx = x0 + (k * 8 + variant * 3) % max(1, w - 1)
            c.px(bx, top + 3, st["accent"])
    elif kind == "marble":
        for x in range(x0, x1 + 1):
            c.px(x, top, hi)
            c.px(x, top + 1, mid if (x + variant) % 3 else hi)
            c.px(x, top + 2, mid)
            c.px(x, top + 3, st["accent"] if (x + variant) % 4 == 0 else lo)
        for k in range(2):
            gx = x0 + (4 + k * 6 + variant * 3) % w
            c.px(gx, top + 1, st["accent"]); c.px(gx + 1, top + 2, st["accent"])
    elif kind == "crystal":
        # faceted top: alternating bevel heights
        for x in range(x0, x1 + 1):
            d = (x * 3 + variant * 5) % 4
            ty = top + (1 if d == 0 else 0)
            c.px(x, ty, hi)
            c.px(x, ty + 1, mid if d % 2 else hi)
            c.px(x, ty + 2, lo)
            c.px(x, ty + 3, st["fill2"] if d == 1 else st["fill1"])
            if d == 2:
                c.px(x, ty + 4, st["glow"])
    # re-solidify cols below skin irregularities
    for x in range(x0, x1 + 1):
        for y in range(top + 3, top + 5):
            if c.get(x, y)[3] == 0:
                c.px(x, y, solid)


def _bricks(c: Canvas, st: dict, rng: random.Random, y0: int, variant: int = 0, y1: int = 15, x0: int = 0, x1: int = 15, bh: int = 4):
    base, light, dark = st["fill1"], st["fill2"], st["fill0"]
    c.rect((x0, y0, x1, y1), base)
    y = y0
    r = variant
    bw = bh * 2
    while y <= y1:
        off = (0 if r % 2 == 0 else bh) + (variant * 3) % bw
        c.line([(x0, y), (x1, y)], dark, 1)
        for bx in range(x0 - off, x1 + 1, bw):
            mx = bx + bh - 1
            if x0 <= mx <= x1 and y + 1 <= y1:
                c.line([(mx, y + 1), (mx, min(y1, y + bh - 1))], dark, 1)
            # bevel highlight
            hx = max(x0, bx + 1)
            for k in range(2):
                if hx + k <= x1 and hx + k < mx and y + 1 <= y1:
                    c.px(hx + k, y + 1, light)
            # subtle chips / pits
            if rng.random() < 0.45 and y + 2 <= y1:
                px_ = max(x0, min(x1, bx + 2 + rng.randint(0, bw - 5)))
                if px_ != mx:
                    c.px(px_, y + 2, dark if rng.random() < 0.5 else (light if rng.random() < 0.4 else base))
                    if rng.random() < 0.35 and y + 3 <= y1:
                        c.px(px_, y + 3, dark)
        y += bh
        r += 1


def _dirt(c: Canvas, st: dict, rng: random.Random, y0: int, variant: int = 0, y1: int = 15, x0: int = 0, x1: int = 15):
    base, light, dark = st["fill1"], st["fill2"], st["fill0"]
    c.rect((x0, y0, x1, y1), base)
    # wavy strata
    for k in range(3):
        yy = y0 + 3 + k * 5 + (variant % 2)
        pts = []
        for x in range(x0, x1 + 1):
            pts.append((x, yy + (1 if (x + k * 3 + variant) % 7 in (0, 1) else 0)))
        c.line(pts, dark, 1)
    # pebbles & rootlets
    for k in range(5 + variant % 2):
        px_ = rng.randint(x0, x1); py_ = rng.randint(max(y0, 1), y1 - 1)
        r = rng.random()
        if r < 0.4:
            c.px(px_, py_, light)
            if px_ + 1 <= x1:
                c.px(px_ + 1, py_, light); c.px(px_, py_ + 1, dark); c.px(px_ + 1, py_ + 1, dark)
        elif r < 0.75:
            c.px(px_, py_, dark); c.px(px_ + 1, py_, dark)
        else:
            c.px(px_, py_, st["accent"])
    # roots (winding dark lines with light edge)
    for k in range(1 + variant % 2):
        rx = rng.randint(x0 + 2, x1 - 3); ry = y0 + 1
        ln = rng.randint(4, 8)
        for j in range(ln):
            if ry + j <= y1:
                c.px(rx + (1 if (j + k) % 4 == 2 else 0), ry + j, dark)
                c.px(rx + 1 + (1 if (j + k) % 4 == 2 else 0), ry + j, light if j % 3 == 0 else base)


def _facet(c: Canvas, st: dict, rng: random.Random, y0: int, variant: int = 0, y1: int = 15, x0: int = 0, x1: int = 15):
    base, light, dark = st["fill1"], st["fill2"], st["fill0"]
    c.rect((x0, y0, x1, y1), base)
    # diagonal glass facets
    import math as _m
    for k in range(3 + variant % 2):
        cx_ = rng.randint(x0, x1); cy_ = rng.randint(y0, y1)
        w_ = rng.randint(4, 7)
        col = light if k % 2 == 0 else dark
        pts = [(cx_, max(y0, cy_ - 3)), (min(x1, cx_ + w_), cy_), (max(x0, cx_ - 2), min(y1, cy_ + 4)), (max(x0, cx_ - w_), min(y1, cy_ + 2))]
        c.poly(pts, col)
    # glints
    for k in range(4):
        gx = rng.randint(x0, x1); gy = rng.randint(y0, y1)
        c.px(gx, gy, st["glow"])
        if k % 2 == 0 and gx + 1 <= x1:
            c.px(gx + 1, gy, st["glow_hi"])
    # thin crack line
    if variant % 2 == 0:
        x_ = rng.randint(x0 + 3, x1 - 4)
        pts = [(x_, y0)]
        for j in range(y0, y1 + 1, 3):
            pts.append((x_ + rng.randint(-2, 2), min(y1, j + 3)))
        c.line(pts, st["glow"], 1)


def _fill_body(c: Canvas, st: dict, rng: random.Random, y0: int, variant: int = 0, y1: int = 15, x0: int = 0, x1: int = 15):
    kind = st["fill_kind"]
    if kind == "dirt":
        _dirt(c, st, rng, y0, variant, y1, x0, x1)
    elif kind == "facet":
        _facet(c, st, rng, y0, variant, y1, x0, x1)
    else:
        _bricks(c, st, rng, y0, variant, y1, x0, x1)


def _edge(c: Canvas, st: dict, side: str, y0: int = 0, y1: int = 15, thick: int = 2):
    if side == "l":
        c.line([(0, y0), (0, y1)], st["edge_hi"], 1)
        c.line([(1, y0), (1, y1)], st["fill2"], 1)
        c.line([(2, y0), (2, y1)], st["fill1"], 1)
    else:
        c.line([(15, y0), (15, y1)], st["fill0"], 1)
        c.line([(14, y0), (14, y1)], st["edge_lo"], 1)


def _bottom_shade(c: Canvas, st: dict, y: int = 14, x0: int = 0, x1: int = 15):
    c.line([(x0, y), (x1, y)], st["edge_lo"], 1)
    c.line([(x0, y + 1), (x1, y + 1)], st["fill0"], 1)


# ---------------------------------------------------------------------------
# ROW 0 + ROW 1 (ids 0..31)
# ---------------------------------------------------------------------------
def _platform(c: Canvas, st: dict, idx: int, rng: random.Random):
    hi, mid, lo, dk = st["plat_hi"], st["plat"], st["plat_lo"], st["plat_dk"]
    kind = st["plat_kind"]
    if idx == 13:  # left end
        c.line([(1, 0), (15, 0)], hi, 1)
        c.rect((1, 1, 15, 3), mid)
        c.line([(0, 2), (15, 2)], mid, 1)
        c.line([(1, 4), (15, 4)], lo, 1)
        c.line([(2, 5), (15, 5)], dk, 1)
        c.line([(0, 3), (0, 3)], hi, 1)
        c.px(0, 2, hi); c.px(1, 1, hi); c.px(2, 3, hi)
        c.px(2, 4, dk); c.px(3, 4, lo)
    elif idx == 15:  # right end
        c.line([(0, 0), (14, 0)], hi, 1)
        c.rect((0, 1, 14, 3), mid)
        c.line([(0, 2), (15, 2)], mid, 1)
        c.line([(0, 4), (14, 4)], lo, 1)
        c.line([(0, 5), (13, 5)], dk, 1)
        c.px(15, 2, lo); c.px(14, 1, hi); c.px(13, 3, hi)
        c.px(13, 4, dk); c.px(12, 4, lo)
    else:  # middle (14) or variant (16)
        c.line([(0, 0), (15, 0)], hi, 1)
        c.rect((0, 1, 15, 3), mid)
        c.line([(0, 4), (15, 4)], lo, 1)
        c.line([(0, 5), (15, 5)], dk, 1)
        # subtle bottom edge variation
        for x in range(16):
            if (x + idx) % 4 == 0:
                c.px(x, 5, lo)
            if (x * 3 + idx) % 7 == 0:
                c.px(x, 1, lo)
    if kind == "wood":
        for jx in ((4, 5) if idx in (13, 14) else (10, 11)):
            c.line([(jx, 1), (jx, 3)], dk, 1)
            c.px(jx, 0, lo)
        c.line([(1, 3), (14, 3)], lo, 1) if idx in (14, 16) else None
        if idx == 16:
            # moss & hanging bits
            for x in (2, 3, 7, 11, 12):
                c.px(x, 0, st.get("accent", hi))
                c.px(x + 1, 0, st.get("accent", hi))
            c.line([(3, 5), (3, 8)], dk, 1); c.px(3, 9, st["accent"]); c.px(4, 6, lo)
            c.line([(11, 5), (11, 7)], dk, 1); c.px(11, 8, st["accent"])
    elif kind == "stone":
        c.line([(0, 3), (15, 3)], lo, 1)
        if idx == 16:
            c.line([(4, 1), (4, 3)], dk, 1); c.line([(11, 1), (11, 3)], dk, 1)
            c.px(6, 5, lo); c.px(7, 5, dk); c.px(13, 6, lo); c.px(13, 7, dk)
    elif kind == "iron":
        c.line([(0, 3), (15, 3)], lo, 1)
        for x in range(1, 16, 4):
            c.px(x, 2, hi); c.px(x, 3, dk)
        if idx == 16:
            c.px(5, 5, st["accent"]); c.px(5, 6, dk); c.px(12, 5, lo); c.px(12, 6, dk)
    elif kind == "ice":
        c.line([(0, 1), (15, 1)], mid, 1)
        c.line([(0, 4), (15, 4)], dk, 1)
        for x in (3, 7, 12):
            c.px(x, 2, hi); c.px(x + 1, 3, lo)
        if idx == 16:
            for (x, ln) in ((3, 4), (4, 6), (10, 5), (11, 3)):
                c.line([(x, 5), (x, 5 + ln)], lo, 1)
                c.px(x, 5 + ln, hi)
    elif kind == "glass":
        c.line([(0, 3), (15, 3)], lo, 1)
        for x in range(16):
            if (x * 5 + idx) % 6 == 0:
                c.px(x, 2, hi)
            if (x * 3 + idx) % 7 == 0 and x < 15:
                c.px(x, 1, lo); c.px(x + 1, 1, hi)
        if idx == 16:
            # small floating shards below
            c.poly([(4, 7), (6, 6), (7, 9), (5, 11)], st["glow"])
            c.px(5, 8, st["glow_hi"])
            c.poly([(11, 6), (13, 7), (12, 10)], lo)
            c.px(12, 7, hi)
    elif kind == "coral":
        for x in range(16):
            if (x + idx) % 5 == 0:
                c.px(x, 2, st["accent"])
        if idx == 16:
            c.line([(4, 5), (4, 9), (6, 10)], st["accent"], 2)
            c.px(4, 9, st["glow_hi"]); c.px(6, 10, st["glow"])
            c.line([(11, 5), (12, 8)], dk, 2)
    elif kind == "gold":
        c.line([(0, 1), (15, 1)], hi, 1)
        c.line([(0, 3), (15, 3)], lo, 1)
        for x in range(2, 16, 5):
            c.px(x, 2, st["accent"]); c.px(x + 1, 2, st["accent"])
        if idx == 16:
            # hanging pendulum/chain
            c.line([(7, 5), (7, 9)], dk, 1)
            c.poly([(5, 9), (9, 9), (8, 13), (7, 14), (6, 13)], st["accent"])
            c.px(7, 10, st["glow_hi"]); c.px(7, 12, st["glow"])


def _window(c: Canvas, st: dict, rng: random.Random):
    # stone frame
    c.rect((0, 0, 15, 15), st["frame"])
    c.line([(0, 0), (15, 0)], st["frame_hi"], 1)
    c.line([(0, 0), (0, 15)], st["frame_hi"], 1)
    c.line([(15, 0), (15, 15)], st["frame_lo"], 1)
    c.rect((2, 3, 13, 14), st["glass_dk"])
    # arch top
    c.poly([(2, 3), (3, 1), (5, 0), (10, 0), (12, 1), (13, 3), (10, 3), (8, 2), (7, 2), (5, 3)], st["glass_dk"])
    g1, g2, g3 = st["glass_a"], st["glass_b"], st["glass_c"]
    # stained glass panes
    c.rect((3, 4, 7, 8), g1); c.rect((8, 4, 12, 8), g2)
    c.rect((3, 9, 7, 13), g2); c.rect((8,9,12,13), g1)
    c.poly([(4, 1), (7, 0), (7, 3), (4, 3)], g3)
    c.poly([(8, 0), (11, 1), (11, 3), (8, 3)], g3)
    # lead lines
    c.line([(7, 3), (7, 14)], st["frame"], 1)
    c.line([(8, 3), (8, 14)], st["frame"], 1)
    c.line([(2, 8), (13, 8)], st["frame"], 1)
    c.line([(3, 4), (12, 4)], st["frame"], 1)
    # diagonal leading & diamond highlights
    c.px(5, 6, g3); c.px(10, 6, g3); c.px(5, 11, g3); c.px(10, 11, g3)
    c.px(4, 5, st["glow"]); c.px(9, 5, st["glow"]); c.px(4, 10, st["glow"]); c.px(9, 10, st["glow"])
    c.px(11, 12, st["glow"]); c.px(6, 12, st["glow"])
    # glow halo on sill
    c.line([(1, 15), (14, 15)], st["frame_lo"], 1)
    c.line([(4, 14), (5, 14)], st["glow"], 1)
    # frame detail
    c.px(1, 2, st["frame_hi"]); c.px(14, 2, st["frame_lo"]); c.px(1, 14, st["frame_hi"])


def _pillar(c: Canvas, st: dict, idx: int):
    hi, mid, lo, dk = st["pillar_hi"], st["pillar"], st["pillar_lo"], st["pillar_dk"]
    if idx == 28:  # capital
        c.rect((0, 1, 15, 3), hi)
        c.line([(0, 3), (15, 3)], mid, 1)
        c.line([(0, 4), (15, 4)], dk, 1)
        c.rect((2, 5, 13, 6), mid)
        c.line([(2, 6), (13, 6)], lo, 1)
        c.rect((3, 7, 12, 15), mid)
        c.line([(3, 7), (3, 15)], hi, 1)
        c.line([(12, 7), (12, 15)], dk, 1)
        for x in (6, 9):
            c.line([(x, 8), (x, 15)], lo if x == 6 else dk, 1)
        c.px(5, 7, hi); c.px(10, 7, lo)
        c.poly([(1, 1), (3, 0), (5, 1)], st.get("accent", hi))
        c.px(8, 1, st.get("accent", hi)); c.px(12, 1, st.get("accent", hi))
        c.px(0, 0, (0, 0, 0, 0)); c.px(15, 0, (0, 0, 0, 0))
    elif idx == 29:  # shaft
        c.rect((3, 0, 12, 15), mid)
        c.line([(2, 0), (2, 15)], dk, 1)
        c.line([(13, 0), (13, 15)], dk, 1)
        c.line([(3, 0), (3, 15)], hi, 1)
        c.line([(4, 0), (4, 15)], mid, 1)
        c.line([(12, 0), (12, 15)], lo, 1)
        for x in (6, 9):
            c.line([(x, 0), (x, 15)], lo if x == 6 else dk, 1)
        # chips / banding
        for y in range(16):
            if y % 6 == 3:
                c.px(3, y, lo); c.px(12, y, hi)
        c.px(1, 0, (0, 0, 0, 0)); c.px(14, 0, (0, 0, 0, 0))
    else:  # base
        c.rect((3, 0, 12, 4), mid)
        c.line([(3, 0), (3, 4)], hi, 1); c.line([(12, 0), (12, 4)], dk, 1)
        c.rect((2, 5, 13, 8), hi)
        c.line([(2, 8), (13, 8)], mid, 1)
        c.rect((1, 9, 14, 10), mid)
        c.line([(1, 10), (14, 10)], lo, 1)
        c.rect((0, 11, 15, 15), lo)
        c.line([(0, 11), (15, 11)], hi, 1)
        c.line([(0, 15), (15, 15)], dk, 1)
        c.px(2, 13, mid); c.px(6, 13, mid); c.px(11, 13, mid)
        c.px(1, 12, st.get("accent", hi)); c.px(14, 12, st.get("accent", hi))
        for x in (6, 9):
            c.line([(x, 5), (x, 7)], lo, 1)


def _row0_1(c: Canvas, idx: int, st: dict, rng: random.Random):
    if idx == 31:
        _window(c, st, rng); return
    if idx in (28, 29, 30):
        _pillar(c, st, idx); return
    if idx in (13, 14, 15, 16):
        _platform(c, st, idx, rng); return
    # ---- platforms done; ground tiles
    if idx == 0:  # top-left
        _fill_body(c, st, rng, 4, 0)
        _surface(c, st, rng, 0, 0, 0, 15)
        c.px(0, 0, (0, 0, 0, 0)); c.px(0, 1, (0, 0, 0, 0))
        _edge(c, st, "l", 2, 15)
        # rebuild skin at corner edge
        c.px(1, 1, st["top_hi"]); c.px(1, 2, st["top_col"]); c.px(1, 3, st["top_lo"]); c.px(1, 4, st["top_col"])
        c.px(0, 2, st["top_hi"]); c.px(0, 3, st["fill2"])
    elif idx == 3:  # top-right
        _fill_body(c, st, rng, 4, 1)
        _surface(c, st, rng, 0, 1, 0, 15)
        c.px(15, 0, (0, 0, 0, 0)); c.px(15, 1, (0, 0, 0, 0))
        _edge(c, st, "r", 2, 15)
        c.px(14, 1, st["top_col"]); c.px(14, 2, st["top_lo"]); c.px(14, 3, st["top_lo"]); c.px(14, 4, st["top_lo"])
        c.px(15, 2, st["top_col"]); c.px(15, 3, st["fill0"])
    elif idx == 1:  # top A
        _fill_body(c, st, rng, 4, 0)
        _surface(c, st, rng, 0, 0)
    elif idx == 2:  # top B
        _fill_body(c, st, rng, 4, 1)
        _surface(c, st, rng, 0, 1)
        # extra tuft / pebble
        c.px(rng.randint(3, 12), 0, st["top_hi"])
    elif idx == 4:  # fill A
        _fill_body(c, st, rng, 0, 0)
    elif idx == 5:  # fill B
        _fill_body(c, st, rng, 0, 1)
    elif idx == 12:  # fill C — decorated variant
        _fill_body(c, st, rng, 0, 2)
        _moss_crack(c, st, rng)
    elif idx == 6:  # left edge
        _fill_body(c, st, rng, 0, 0)
        _edge(c, st, "l", 0, 15)
    elif idx == 7:  # right edge
        _fill_body(c, st, rng, 0, 1)
        _edge(c, st, "r", 0, 15)
    elif idx == 8:  # bottom-left
        _fill_body(c, st, rng, 0, 1)
        c.px(0, 0, st["fill2"]); c.px(0, 1, st["fill2"])
        _edge(c, st, "l", 2, 13)
        _bottom_shade(c, st, 14)
        c.px(0, 14, st["edge_lo"]); c.px(0, 15, st["fill0"]); c.px(1, 15, st["fill0"])
    elif idx == 9:  # bottom
        _fill_body(c, st, rng, 0, 0)
        _bottom_shade(c, st, 14)
    elif idx == 10:  # bottom-right
        _fill_body(c, st, rng, 0, 0)
        c.px(15, 0, st["fill0"]); c.px(15, 1, st["fill0"])
        _edge(c, st, "r", 2, 13)
        _bottom_shade(c, st, 14)
        c.px(15, 14, st["fill0"]); c.px(15, 15, st["fill0"]); c.px(14, 15, st["fill0"])
    elif idx == 11:  # full block
        _fill_body(c, st, rng, 4, 1)
        _surface(c, st, rng, 0, 0)
        c.px(0, 0, (0, 0, 0, 0)); c.px(15, 0, (0, 0, 0, 0))
        c.px(0, 1, (0, 0, 0, 0)); c.px(15, 1, (0, 0, 0, 0))
        _edge(c, st, "l", 2, 13)
        _edge(c, st, "r", 2, 13)
        _bottom_shade(c, st, 14, 1, 14)
        c.px(0, 14, (0, 0, 0, 0)); c.px(15, 14, (0, 0, 0, 0)); c.px(0, 15, (0, 0, 0, 0)); c.px(15, 15, (0, 0, 0, 0))
        c.px(1, 1, st["top_hi"]); c.px(14, 1, st["top_col"]); c.px(1, 2, st["top_col"]); c.px(14, 2, st["top_lo"])
    elif idx == 17 or idx == 18:  # stairs
        steps = [(0, 12), (4, 8), (8, 4), (12, 0)]
        if idx == 18:
            steps = [(15 - x, y) for x, y in steps]
        # fill base
        _fill_body(c, st, rng, 0, 1)
        # clear above the stair profile
        for sx, sy in steps:
            if idx == 17:
                c.rect((sx, 0, sx + 3, sy - 1), (0, 0, 0, 0))
            else:
                x0 = sx - 3
                c.rect((x0, 0, x0 + 3, sy - 1), (0, 0, 0, 0))
        for sx, sy in steps:
            if idx == 17:
                x0, x1 = sx, sx + 3
            else:
                x0, x1 = sx - 3, sx
            c.line([(x0, sy), (x1, sy)], st["top_hi"], 1)
            c.line([(x0, sy + 1), (x1, sy + 1)], st["top_col"], 1)
            c.line([(x0, sy + 2), (x1, sy + 2)], st["top_lo"], 1)
            # riser shadow on the inner side
            if idx == 17 and x0 > 0:
                c.line([(x0, sy + 3), (x0, 15)], st["fill0"] if False else st["edge_lo"], 1)
                c.line([(x0 - 1, sy + 3), (x0 - 1, 15)], st["fill0"], 1)
            if idx == 18 and x0 < 12:
                c.line([(x1, sy + 3), (x1, 15)], st["edge_lo"], 1)
                c.line([(x1 + 1, sy + 3), (x1 + 1, 15)], st["fill0"], 1)
        # outer edge
        if idx == 17:
            _edge(c, st, "l", 14, 15) if False else None
            c.line([(12, 3), (12, 15)], st["fill2"], 1)
            c.line([(15, 2), (15, 15)], st["fill2"], 1)
        else:
            c.line([(3, 3), (3, 15)], st["fill2"], 1)
            c.line([(0, 2), (0, 15)], st["fill2"], 1)
        _bottom_shade(c, st, 14)
    elif idx == 19:  # climb (vine / chain / pipe)
        _climb(c, st, rng, top=True)
    elif idx == 20:  # wall top
        _wall_bricks(c, st, rng, 5, 0)
        # capstone
        c.rect((0, 1, 15, 4), st["wall_hi"])
        c.line([(0, 1), (15, 1)], st["top_hi"], 1)
        c.line([(0, 4), (15, 4)], st["wall_lo"], 1)
        c.line([(0, 5), (15, 5)], st["wall_dk"], 1)
        for x in (3, 8, 12):
            c.line([(x, 2), (x, 3)], st["wall_lo"], 1)
        c.px(0, 0, (0, 0, 0, 0)); c.px(15, 0, (0, 0, 0, 0)); c.px(0, 1, (0, 0, 0, 0))
        c.px(1, 1, st["top_hi"]); c.px(15, 1, (0, 0, 0, 0))
    elif idx == 21:  # wall A
        _wall_bricks(c, st, rng, 0, 0)
    elif idx == 22:  # wall B
        _wall_bricks(c, st, rng, 0, 1)
        _wall_buttress(c, st)
    elif idx == 23:  # wall cracked
        _wall_bricks(c, st, rng, 0, 0)
        _crack(c, st, rng, big=True)
    elif idx == 24:  # arrow slit
        _wall_bricks(c, st, rng, 0, 1)
        c.rect((6, 2, 9, 13), st["wall_dk"])
        c.rect((7, 3, 8, 12), st["glow"])
        c.line([(0, 0), (0, 15)], st["wall_dk"], 1)
        c.rect((5, 1, 10, 2), st["wall_lo"])
        c.rect((4, 13, 11, 14), st["frame"] if "frame" in st else st["wall_hi"])
        c.line([(4, 13), (11, 13)], st["wall_hi"], 1)
        c.px(7, 5, st["glow_hi"]); c.px(7, 6, st["glow_hi"]); c.px(8, 9, st["glow_hi"])
        c.px(7, 1, (0, 0, 0, 0)); c.px(8, 1, (0, 0, 0, 0))
    elif idx == 25:  # bg wall A
        _bg_bricks(c, st, rng, 0, 0)
    elif idx == 26:  # bg wall B
        _bg_bricks(c, st, rng, 0, 1)
        _bg_inset(c, st)
    elif idx == 27:  # bg arch
        _bg_bricks(c, st, rng, 0, 0)
        _bg_arch(c, st)


def _moss_crack(c: Canvas, st: dict, rng: random.Random):
    acc = st.get("accent", st["glow"])
    # moss/crystal vein cluster on the fill tile
    for k in range(3):
        x = rng.randint(1, 13); y = rng.randint(1, 13)
        c.px(x, y, acc); c.px(x + 1, y, st.get("accent2", st["fill2"]))
        if k == 0:
            c.px(x, y + 1, acc); c.px(x + 1, y + 1, st["fill0"])
        c.px(x - 1, y + 1, st["fill0"]) if x > 0 else None


def _crack(c: Canvas, st: dict, rng: random.Random, big: bool = False):
    pts = [(9, 0), (7, 3), (10, 6), (6, 9), (8, 12), (5, 15)] if big else [(4, 2), (6, 5), (4, 8)]
    c.line(pts, st["wall_dk"], 2 if big else 1)
    c.line([(p[0] + 1, p[1]) for p in pts], st.get("glow", st["fill0"]) if big else st["wall_lo"], 1)
    c.line([(10, 6), (13, 8), (14, 11)], st["wall_dk"], 1)
    c.line([(6, 9), (3, 11)], st["wall_dk"], 1)
    c.px(9, 4, st.get("glow_hi", st["wall_hi"])); c.px(7, 10, st.get("glow", st["wall_lo"]))


def _wall_bricks(c: Canvas, st: dict, rng: random.Random, y0: int, variant: int):
    base, hi, lo, dk = st["wall"], st["wall_hi"], st["wall_lo"], st["wall_dk"]
    c.rect((0, y0, 15, 15), base)
    y = y0
    r = variant
    while y <= 15:
        c.line([(0, y), (15, y)], dk, 1)
        off = 0 if r % 2 == 0 else 8
        for bx in range(-off, 16, 8):
            mx = bx + 7
            if 0 <= mx < 16 and y + 1 <= 15:
                c.line([(mx, y + 1), (mx, min(15, y + 7))], dk, 1)
            hx = max(0, bx + 1)
            if y + 1 <= 15 and hx + 2 < min(16, mx if mx > 0 else 16):
                c.px(hx, y + 1, hi)
            if rng.random() < 0.4 and y + 2 <= 15:
                c.px(max(0, min(15, bx + 3)), y + 2, lo)
            if rng.random() < 0.25 and y + 4 <= 15:
                c.px(max(0, min(15, bx + 4)), y + 4, dk)
        y += 8
        r += 1
    # vertical edge shadows to give the wall slab depth
    c.line([(0, y0), (0, 15)], dk, 1)
    c.line([(15, y0), (15, 15)], dk, 1)
    c.line([(1, y0), (1, 15)], hi, 1)


def _wall_buttress(c: Canvas, st: dict):
    # central column band with a small ledge
    c.rect((5, 0, 10, 15), st["wall_hi"])
    c.line([(5, 0), (5, 15)], st["wall_lo"], 1)
    c.line([(10, 0), (10, 15)], st["wall_dk"], 1)
    c.line([(4, 0), (4, 15)], st["wall_dk"], 1)
    c.line([(11, 0), (11, 15)], st["wall_dk"], 1)
    for y in (2, 6, 10, 14):
        c.line([(6, y), (9, y)], st["wall_lo"], 1)
        c.px(7, y + 1, st.get("glow", st["wall_hi"]))


def _bg_bricks(c: Canvas, st: dict, rng: random.Random, y0: int, variant: int):
    c.rect((0, 0, 15, 15), st["bg0"])
    y = y0
    r = variant
    while y <= 15:
        c.line([(0, y), (15, y)], st["bg_dk"], 1)
        off = 0 if r % 2 == 0 else 8
        for bx in range(-off, 16, 8):
            mx = bx + 7
            if 0 <= mx < 16 and y + 1 <= 15:
                c.line([(mx, y + 1), (mx, min(15, y + 7))], st["bg_dk"], 1)
            hx = max(0, bx + 1)
            if y + 1 <= 15 and hx + 1 < 16:
                if rng.random() < 0.6:
                    c.px(hx, y + 1, st["bg1"])
                if rng.random() < 0.35:
                    c.px(max(0, min(15, bx + 4)), y + 3, st["bg2"])
        y += 8
        r += 1
    for k in range(2):
        x = rng.randint(0, 15); y = rng.randint(0, 15)
        c.px(x, y, st["bg2"] if rng.random() < 0.5 else st["bg_dk"])


def _bg_inset(c: Canvas, st: dict):
    # dark alcove with faint rim light
    c.rect((3, 4, 12, 15), st["bg_dk"])
    c.line([(2, 3), (13, 3)], st["bg1"], 1)
    c.line([(2, 3), (2, 15)], st["bg1"], 1)
    c.line([(13, 3), (13, 15)], st["bg0"], 1)
    c.rect((5, 7, 10, 15), st["bg0"])
    c.px(4, 4, st["bg2"]); c.px(11, 4, st["bg2"])
    c.line([(5, 7), (10, 7)], st.get("glow", st["bg1"]), 1)


def _bg_arch(c: Canvas, st: dict):
    # faint gothic arch outline
    col = st["bg1"]
    pts = [(2, 15), (2, 8), (4, 4), (7, 1), (8, 0), (9, 1), (12, 4), (14, 8), (14, 15)]
    c.line(pts, col, 1)
    c.line([(4, 15), (4, 9), (6, 5), (8, 2), (10, 5), (12, 9), (12, 15)], st["bg_dk"], 1)
    c.px(8, 1, st.get("glow", st["bg2"])); c.px(7, 3, st["bg2"]); c.px(9, 3, st["bg2"])
    c.line([(6, 15), (6, 10), (8, 7), (10, 10), (10, 15)], st["bg2"], 1)
    c.px(8, 8, st.get("glow_hi", st["bg2"]))


def _climb(c: Canvas, st: dict, rng: random.Random, top: bool = False):
    kind = st["climb_kind"]
    col, hi, dk = st["climb"], st["climb_hi"], st["climb_dk"]
    if kind == "chain":
        for y in range(16):
            if y % 4 in (0, 1):
                c.rect((6, y, 9, y), col)
                c.px(6, y, hi); c.px(9, y, dk)
            elif y % 4 == 2:
                c.rect((7, y, 8, y), hi); c.px(7, y, col); c.px(8, y, dk)
            else:
                c.px(7, y, dk); c.px(8, y, col)
        if top:
            c.rect((5, 0, 10, 1), hi); c.px(5, 1, dk); c.px(10, 1, dk)
    elif kind == "pipe":  # glass conduit / clockwork rail
        c.rect((6, 0, 9, 15), col)
        c.line([(6, 0), (6, 15)], hi, 1); c.line([(9, 0), (9, 15)], dk, 1)
        c.line([(7, 0), (7, 15)], st["glow"], 1)
        for y in (3, 11):
            c.line([(5, y), (10, y)], dk, 1); c.px(5, y, hi); c.px(10, y, hi)
            c.line([(5, y + 1), (10, y + 1)], col, 1)
        if top:
            c.rect((5, 0, 10, 2), hi); c.px(5, 2, dk); c.px(10, 2, dk)
    else:  # vine / rope / web
        pts = [(8 + (1 if y % 5 in (2, 3) else 0), y) for y in range(16)]
        c.line(pts, col, 2)
        c.line([(p[0] - 1, p[1]) for p in pts], hi, 1)
        for y in range(1, 16, 4):
            sgn = -1 if (y // 4) % 2 == 0 else 1
            c.line([(8, y), (8 + sgn * 4, y + 2)], col, 1)
            c.px(8 + sgn * 4, y + 2, hi); c.px(8 + sgn * 3, y + 1, hi)
        if top:
            c.rect((5, 0, 10, 1), col); c.line([(5, 0), (10, 0)], hi, 1)
            c.px(6, 1, col); c.px(10, 1, col)


# ---------------------------------------------------------------------------
# ROW 2 + ROW 3 (ids 32..63)
# ---------------------------------------------------------------------------
def _door(c: Canvas, st: dict, idx: int):
    fr, frh, frl = st["frame"], st["frame_hi"], st["frame_lo"]
    d, dh, dl, dk = st["door"], st["door_hi"], st["door_lo"], st["door_dk"]
    ac, gl = st["accent"], st["glow"]
    if idx == 33:  # door top (arched)
        c.rect((0, 0, 15, 15), (0, 0, 0, 0))
        # arch frame
        c.rect((1, 4, 14, 15), fr)
        c.rect((3, 6, 12, 15), d)
        c.poly([(3, 6), (4, 3), (6, 1), (8, 0), (9, 0), (11, 1), (12, 3), (12, 6)], fr)
        c.poly([(4, 6), (5, 4), (7, 2), (8, 2), (8, 15), (4, 15)], d)
        c.poly([(9, 2), (10, 4), (11, 6), (11, 15), (8, 15), (8, 2)], dh)
        c.line([(8, 0), (8, 15)], dk, 1)
        c.line([(1, 4), (1, 15)], frh, 1); c.line([(14, 4), (14, 15)], frl, 1)
        c.line([(3, 6), (4, 3), (6, 1), (8, 0)], frh, 1)
        c.px(8, 0, ac); c.px(7, 1, ac); c.px(9, 1, ac)
        # keystone
        c.rect((7, 0, 8, 4), ac); c.px(7, 1, gl); c.px(8, 2, gl)
        # carved panels on the leaves
        c.poly([(5, 5), (8, 3), (8, 8), (5, 9)], gl); c.px(6, 6, st["glass_b"] if "glass_b" in st else gl)
        c.poly([(11, 5), (8, 3), (8, 8), (11, 9)], st["glass_a"] if "glass_a" in st else dh)
        c.line([(4, 6), (4, 15)], dk, 1); c.line([(12, 6), (12, 15)], dk, 1)
        # iron bands
        c.line([(3, 10), (13, 10)], ac, 1); c.px(6, 10, gl); c.px(10, 10, gl)
    else:  # door body
        c.rect((0, 0, 15, 15), (0, 0, 0, 0))
        c.rect((1, 0, 14, 15), fr)
        c.rect((3, 0, 12, 15), d)
        c.rect((3, 0, 7, 15), dh)
        c.rect((9, 0, 12, 15), dl)
        c.line([(8, 0), (8, 15)], dk, 1); c.line([(7, 0), (7, 15)], d, 1)
        c.line([(1, 0), (1, 15)], frh, 1); c.line([(14, 0), (14, 15)], frl, 1)
        c.line([(2, 0), (2, 15)], frl, 1); c.line([(13, 0), (13, 15)], frl, 1)
        # planks / panels
        for y in (2, 6, 10):
            c.line([(3, y), (7, y)], dk, 1); c.line([(9, y), (12, y)], dk, 1)
            c.px(4, y + 1, dh); c.px(10, y + 1, d)
        # iron bands & studs
        c.line([(3, 4), (12, 4)], ac, 1); c.line([(3, 12), (12, 12)], ac, 1)
        for x in (4, 6, 10, 11):
            c.px(x, 4, gl); c.px(x, 12, gl)
        # ring handles
        c.ellipse((9, 7, 12, 10), ac)
        c.ellipse((10, 8, 11, 9), dk)
        c.ellipse((4, 7, 7, 10), ac)
        c.ellipse((5, 8, 6, 9), dk)
        # keyhole / lock
        c.rect((7, 8, 9, 10), ac)
        c.px(8, 9, gl); c.px(8, 10, gl)


def _gate(c: Canvas, st: dict, idx: int):
    fr, frh, frl = st["frame"], st["frame_hi"], st["frame_lo"]
    gl, glh, gll = st["glow"], st["glow_hi"], st["gate_lo"]
    if idx == 35:  # gate top
        # heavy lintel with downward fangs
        c.rect((0, 0, 15, 5), fr)
        c.line([(0, 0), (15, 0)], frh, 1); c.line([(0, 5), (15, 5)], frl, 1)
        c.line([(0, 2), (15, 2)], gl, 1)
        for x in (1, 5, 9, 13):
            c.px(x, 1, glh); c.px(x + 1, 1, glh)
        for x in (2, 6, 10, 14):
            c.poly([(x - 2, 6), (x + 1, 12), (x + 2, 6)], frl)
            c.px(x - 1, 7, frh)
        # rune lock gem in the middle
        c.poly([(8, 1), (11, 4), (8, 9), (5, 4)], gl)
        c.poly([(8, 1), (11, 4), (8, 4)], glh); c.px(7, 4, glh); c.px(8, 5, glh)
        c.px(0, 0, (0, 0, 0, 0)); c.px(15, 0, (0, 0, 0, 0))
    else:  # gate body: time-locked bars
        c.rect((0, 6, 15, 15), (0, 0, 0, 0))
        # top & bottom rails
        c.rect((0, 0, 15, 2), fr); c.line([(0, 0), (15, 0)], frh, 1); c.line([(0, 2), (15, 2)], frl, 1)
        c.rect((0, 12, 15, 15), fr); c.line([(0, 12), (15, 12)], frh, 1); c.line([(0, 15), (15, 15)], frl, 1)
        # glowing energy bars
        for x in (2, 6, 10, 14):
            c.line([(x, 3), (x, 11)], gl, 2)
            c.line([(x, 4), (x, 10)], glh, 1)
            c.px(x, 7, (255, 255, 255, 255))
        for x in (4, 8, 12):
            c.line([(x, 4), (x, 10)], gll, 1)
            c.px(x, 5, gl); c.px(x, 9, gl)
        c.line([(0, 6), (15, 6)], gll, 1)
        c.px(1, 3, gl); c.px(15, 3, gl); c.px(1, 11, gl); c.px(15, 11, gl)
        for x in (0, 4, 8, 15):
            c.px(x, 13, glh)


def _ruin(c: Canvas, st: dict, idx: int, rng: random.Random):
    base, hi, lo, dk = st["wall"], st["wall_hi"], st["wall_lo"], st["wall_dk"]
    if idx == 36:  # ruin bricks A — intact top-left, crumbled diagonal
        _fill_body(c, st, rng, 0, 1)
        c.poly([(9, 0), (15, 0), (15, 5), (12, 6), (10, 3)], (0, 0, 0, 0))
        c.poly([(13, 5), (15, 5), (15, 9), (11, 8)], (0, 0, 0, 0))
        _surface(c, st, rng, 0, 1)
        # restore top-left only
        c.rect((9, 0, 15, 9), (0, 0, 0, 0))
        _surface(c, st, rng, 0, 1, 0, 8)
        c.line([(9, 0), (10, 3), (12, 6), (11, 10), (14, 13), (15, 15)], st["fill0"], 2)
        c.px(10, 3, st["top_hi"]); c.px(12, 6, st["top_lo"]); c.px(11, 10, st["edge_hi"])
    elif idx == 37:  # ruin bricks B — mostly crumbled
        _fill_body(c, st, rng, 0, 0)
        c.poly([(0, 0), (6, 0), (9, 3), (7, 7), (10, 11), (8, 15), (0, 15)], base)
        c.rect((7, 0, 15, 15), (0, 0, 0, 0))
        c.poly([(7, 0), (12, 0), (10, 3), (12, 5), (9, 8), (7, 5)], base)
        c.poly([(9, 11), (13, 11), (13, 15), (9, 15)], base)
        _surface(c, st, rng, 0, 0, 0, 6)
        c.rect((7, 0, 15, 15), (0, 0, 0, 0))
        c.poly([(7, 0), (12, 0), (10, 3), (12, 5), (9, 8), (7, 5)], base)
        c.poly([(9, 11), (13, 11), (13, 15), (9, 15)], base)
        _surface(c, st, rng, 0, 0, 0, 6)
        for pts in ([(12, 0), (10, 3), (12, 5), (9, 8), (7, 5)], [(9, 11), (13, 11), (13, 15)]):
            c.line(pts, dk, 1)
        c.px(11, 2, hi); c.px(10, 12, hi); c.px(8, 6, st["glow"] if rng.random() < 0.6 else lo)
        c.line([(0, 0), (0, 15)], hi, 1); c.line([(1, 4), (1, 12)], st["fill2"], 1)
        _bottom_shade(c, st, 14, 0, 8)
    elif idx == 38:  # broken pillar
        hi2, mid, lo2, dk2 = st["pillar_hi"], st["pillar"], st["pillar_lo"], st["pillar_dk"]
        c.rect((3, 0, 12, 10), mid)
        c.line([(3, 0), (3, 10)], hi2, 1); c.line([(12, 0), (12, 10)], dk2, 1)
        for x in (6, 9):
            c.line([(x, 0), (x, 10)], lo2 if x == 6 else dk2, 1)
        c.poly([(4, 0), (8, 0), (6, 4), (9, 6), (5, 9), (4, 10)], lo2)
        c.line([(3, 0), (8, 0), (6, 4), (9, 6), (5, 9), (4, 10)], dk2, 1)
        c.px(7, 1, hi2); c.px(6, 5, st.get("glow", hi2))
        # jagged base
        c.poly([(2, 11), (13, 10), (13, 15), (2, 15)], lo2)
        c.line([(2, 11), (13, 10)], hi2, 1)
        c.line([(2, 15), (13, 15)], dk2, 1)
        c.px(5, 13, mid); c.px(10, 13, mid)
        # rubble crumbs
        c.px(0, 14, mid); c.px(1, 15, mid); c.px(14, 13, mid); c.px(14, 14, lo2); c.px(15, 15, dk2)
    else:  # ruin arch fragment
        col, hi2, lo2, dk2 = st["wall"], st["wall_hi"], st["wall_lo"], st["wall_dk"]
        # curved fragment from bottom-left rising to top-right corner
        outer = [(0, 15), (0, 9), (2, 5), (6, 2), (10, 1), (14, 2), (15, 3), (15, 15)]
        c.poly(outer, col)
        c.poly([(0, 15), (0, 10), (2, 6), (6, 3), (10, 2), (14, 3), (10, 5), (6, 7), (4, 11), (4, 15)], lo)
        inner = [(4, 15), (4, 11), (6, 7), (10, 5), (14, 3), (15, 3), (15, 15)]
        c.poly(inner, (0, 0, 0, 0))
        c.line([(0, 15), (0, 9), (2, 5), (6, 2), (10, 1), (14, 2), (15, 3)], dk2, 1)
        c.line([(1, 10), (2, 7), (5, 4), (9, 3)], hi2, 1)
        c.line([(4, 15), (4, 11), (6, 7), (10, 5), (14, 3)], dk2, 1)
        c.line([(9, 2), (12, 2)], hi2, 1)
        c.px(7, 4, st.get("glow", hi2)); c.px(3, 8, lo2)


def _cracked(c: Canvas, st: dict, idx: int, rng: random.Random):
    # breakable wall: wall bricks torn by a bright web of cracks
    _wall_bricks(c, st, rng, 0, idx - 52)
    gl, glh = st["glow"], st["glow_hi"]
    if idx == 52:
        main = [(2, 1), (5, 4), (8, 5), (10, 9), (13, 11), (14, 15)]
        br = [[(5, 4), (3, 8), (1, 10)], [(8, 5), (12, 3), (15, 2)], [(10, 9), (7, 12), (5, 14)], [(13, 11), (11, 15)]]
    else:
        main = [(14, 0), (11, 4), (8, 6), (6, 9), (3, 12), (2, 15)]
        br = [[(8, 6), (4, 4), (1, 5)], [(11, 4), (13, 1)], [(6, 9), (9, 12), (12, 13), (15, 14)], [(3, 12), (1, 12)]]
    for pts in [main] + br:
        c.line(pts, st["wall_dk"], 3)
    for pts in [main] + br:
        c.line(pts, gl, 2)
    for pts in [main] + br:
        c.line(pts, glh, 1)
    for k in range(5):
        x = rng.randint(1, 14); y = rng.randint(1, 14)
        c.px(x, y, glh if k % 2 else gl)
    c.px(main[2][0], main[2][1], (255, 255, 255, 255))
    c.px(main[3][0], main[3][1], glh)


def _spikes(c: Canvas, st: dict, idx: int):
    hi, mid, lo, dk = st["spike_hi"], st["spike"], st["spike_lo"], st["spike_dk"]
    # base plate
    c.rect((0, 13, 15, 15), dk)
    c.line([(0, 13), (15, 13)], lo, 1)
    if idx == 55:
        # broken / shorter spikes + tip
        xs = [(3, 12, 9), (8, 12, 13), (13, 12, 15)]
    else:
        xs = [(2, 13, 16), (6, 13, 16), (10, 13, 16), (14, 13, 16)]
    for sx, sy, ln in xs:
        if idx == 54:
            c.poly([(sx - 2.6, sy), (sx, sy - ln + 4), (sx + 2.6, sy)], mid)
            c.poly([(sx - 2.6, sy), (sx, sy - ln + 4), (sx - 0.8, sy)], hi)
            c.line([(sx + 0.8, sy), (sx + 2.4, sy)], lo, 1)
            c.px(sx, sy - ln + 4, st.get("glow_hi", hi))
            c.px(sx - 1, sy - 1, st.get("glow", mid))
        else:
            c.poly([(sx - 2.4, sy), (sx, sy - ln + 5), (sx + 2.4, sy)], lo)
            c.poly([(sx - 2.4, sy), (sx, sy - ln + 5), (sx - 0.8, sy)], mid)
            c.px(sx, sy - ln + 5, hi)
            c.px(sx - 1, sy - 2, st.get("glow", hi))


def _liquid(c: Canvas, st: dict, idx: int):
    l0, l1, l2, l3 = st["liq0"], st["liq1"], st["liq2"], st["liq3"]
    if idx == 56:  # surface
        c.rect((0, 4, 15, 15), l1)
        for x in range(16):
            wave = 3 + (1 if (x * 3) % 5 in (0, 1) else 0) - (1 if (x * 7) % 11 == 0 else 0)
            c.px(x, wave, l3)
            c.px(x, wave + 1, l2)
            if (x * 5) % 7 == 0:
                c.px(x, wave + 1, l3)
            c.px(x, wave + 2, l1)
            if (x * 3) % 4 == 0:
                c.px(x, wave + 4, l2)
        c.rect((0, 8, 15, 15), l0)
        for x in range(0, 16, 3):
            c.px(x + 1, 9 + (x % 3), l1)
            c.px(x, 12 - (x % 2), l1)
        # splashes / bubbles
        c.px(4, 2, l3); c.px(5, 2, l2); c.px(12, 1, l3); c.px(11, 2, l2)
    else:
        c.rect((0, 0, 15, 15), l0)
        for k in range(5):
            yy = k * 3 + 1
            for x in range(16):
                if (x + k * 4) % 6 == 0:
                    c.px(x, yy, l1)
                if (x + k * 5) % 9 == 0 and k % 2 == 0:
                    c.px(x, yy + 1, l2)
        c.px(4, 5, l2); c.px(4, 4, l3); c.px(11, 11, l2); c.px(11, 10, l3)
        c.px(7, 2, l1); c.px(13, 7, l1); c.px(2, 12, l1)


def _rubble(c: Canvas, st: dict, idx: int, rng: random.Random):
    hi, mid, lo, dk = st["rubble_hi"], st["rubble"], st["rubble_lo"], st["rubble_dk"]
    if idx == 60:
        c.poly([(1, 15), (1, 12), (4, 10), (7, 12), (8, 15)], mid)
        c.poly([(1, 12), (4, 10), (7, 12), (4, 13)], hi)
        c.poly([(7, 15), (8, 11), (11, 9), (14, 12), (15, 15)], lo)
        c.poly([(8, 11), (11, 9), (13, 12), (10, 13)], mid)
        c.px(4, 9, st.get("accent", hi)); c.px(11, 8, st.get("glow", hi))
        c.line([(1, 15), (15, 15)], dk, 1)
        c.px(2, 11, st.get("glow", hi)); c.px(12, 10, hi)
    else:
        # scattered pebbles & a broken sliver
        for (x, y, w) in ((2, 13, 3), (7, 14, 2), (11, 12, 4), (13, 14, 2)):
            c.rect((x, y, x + w - 1, y + 1), lo)
            c.px(x, y, hi); c.px(x + w - 1, y + 1, dk)
        c.poly([(6, 15), (8, 8), (10, 10), (9, 14)], mid)
        c.line([(8, 8), (10, 10), (9, 14)], dk, 1)
        c.px(8, 9, hi); c.px(8, 11, st.get("glow", hi))


def _rune_floor(c: Canvas, st: dict):
    # a glowing rune inlaid in floor
    gl, glh, dk = st["glow"], st["glow_hi"], st["wall_dk"]
    c.rect((1, 1, 14, 14), st["fill0"])
    c.line([(2, 2), (13, 2)], st["fill2"], 1)
    c.line([(2, 2), (2, 13)], st["fill1"], 1)
    c.line([(13, 3), (13, 13)], dk, 1)
    c.line([(3, 13), (13, 13)], dk, 1)
    # sigil: ring + hourglass / eye
    c.ellipse((3, 3, 12, 12), gl)
    c.ellipse((4, 4, 11, 11), st["fill0"])
    c.poly([(5, 5), (10, 5), (8, 8), (10, 10), (5, 10), (7, 8)], gl)
    c.line([(5, 5), (10, 5)], glh, 1); c.line([(5, 10), (10, 10)], glh, 1)
    c.px(7, 6, glh); c.px(7, 9, glh); c.px(8, 8, (255, 255, 255, 255))
    c.px(3, 7, glh); c.px(12, 7, glh); c.px(7, 3, glh); c.px(7, 12, glh)


def _secret(c: Canvas, st: dict, rng: random.Random):
    # hidden breakable wall that looks like background masonry with a subtle shimmer
    _bg_bricks(c, st, rng, 0, 1)
    gl = st["glow"]
    for (x, y) in ((4, 5), (10, 7), (7, 11), (12, 12), (3, 10)):
        c.px(x, y, st["bg2"])
    c.px(8, 6, gl); c.px(7, 10, gl); c.px(11, 3, gl)


# ---------------------------------------------------------------------------
# REGION-SPECIFIC DECOR / ANIMATED OBJECTS / FOREGROUND
# ---------------------------------------------------------------------------
def _decor(c: Canvas, st: dict, idx: int, rng: random.Random):
    reg = st["region"]
    ac, ac2, gl, glh = st["accent"], st["accent2"], st["glow"], st["glow_hi"]
    if idx == 40:  # small ground decor
        if reg == "forgotten":
            # grass tuft + tiny bone
            c.line([(3, 15), (2, 11)], ac, 1); c.line([(4, 15), (4, 10)], ac2, 1); c.line([(5, 15), (7, 12)], ac, 1)
            c.px(2, 11, ac2); c.px(4, 10, ac2); c.px(7, 12, ac2)
            c.rect((9, 13, 13, 14), st["top_hi"]); c.px(9, 12, st["top_hi"]); c.px(13, 12, st["top_hi"]); c.px(11, 13, st["top_col"])
        elif reg == "forest":
            # ferns + tiny mushroom
            for k, (bx, hh) in enumerate(((3, 6), (5, 8), (7, 5), (11, 4))):
                c.line([(bx, 15), (bx - 2, 15 - hh)], ac, 1); c.line([(bx, 15), (bx + 2, 15 - hh)], ac2, 1)
                c.px(bx - 2, 15 - hh, ac2); c.px(bx + 2, 15 - hh, ac2)
            c.line([(12, 15), (12, 13)], st["top_hi"], 2); c.ellipse((10, 11, 14, 12), ac); c.px(11, 11, ac2); c.px(13, 11, ac2)
        elif reg == "depths":
            # glowing ember rocks
            c.poly([(3, 15), (4, 11), (8, 10), (10, 13), (9, 15)], st["rubble_lo"])
            c.line([(4, 11), (8, 10), (10, 13)], ac, 1)
            c.px(6, 12, gl); c.px(7, 13, glh); c.px(5, 13, ac)
            c.px(12, 14, ac); c.px(13, 15, ac2)
            c.line([(11, 15), (12, 11)], st["rubble"], 2); c.px(12, 11, gl)
        elif reg == "frozen":
            # snow tufts + ice slivers
            c.line([(3, 15), (2, 11)], ac, 1); c.line([(5, 15), (6, 11)], ac2, 1); c.px(2, 11, glh); c.px(6, 11, glh)
            c.poly([(10, 15), (11, 8), (13, 12), (13, 15)], ac); c.line([(11, 8), (13, 12)], glh, 1); c.px(11, 11, ac2)
            c.px(8, 15, ac2); c.px(14, 15, ac2)
        elif reg == "drowned":
            # shells & starfish
            c.ellipse((3, 11, 7, 15), ac); c.px(5, 11, ac2); c.px(4, 12, gl); c.px(6, 13, glh); c.px(4, 14, st["top_hi"])
            for (dx, dy) in ((0, -2), (0, 2), (-2, 0), (2, 0)):
                c.px(11 + dx, 13 + dy, ac2)
            c.px(11, 13, gl); c.px(11, 12, ac2); c.px(10, 13, ac2); c.px(12, 13, ac2); c.px(11, 14, ac2)
            c.px(14, 15, ac)
        elif reg == "fractured":
            # floating glass shards
            c.poly([(3, 8), (6, 4), (8, 9), (5, 12)], ac); c.line([(6, 4), (8, 9), (5, 12)], glh, 1); c.px(6, 7, gl)
            c.poly([(10, 12), (13, 10), (14, 14), (11, 15)], ac2); c.px(12, 12, glh)
            c.px(9, 6, gl); c.px(11, 4, glh); c.px(12, 15, ac)
            c.line([(12, 1), (12, 2)], gl, 1)
        else:  # lasthour — candles & gold dust
            for (bx, hh) in ((3, 5), (7, 8)):
                c.rect((bx, 15 - hh, bx + 1, 15), st["top_hi"]); c.px(bx, 15 - hh, st["top_col"])
                c.px(bx, 15 - hh - 1, ac); c.px(bx, 15 - hh - 2, glh); c.px(bx + 1, 15 - hh - 1, gl)
            c.poly([(11, 15), (12, 11), (13, 15)], ac2); c.px(12, 12, glh); c.px(12, 14, ac)
    elif idx == 41:  # medium ground decor / props
        if reg == "forgotten":
            # mossy gravestone
            c.poly([(4, 15), (4, 6), (6, 3), (10, 3), (12, 6), (12, 15)], st["wall_lo"])
            c.poly([(5, 14), (5, 6), (7, 4), (9, 4), (9, 14)], st["wall_hi"])
            c.line([(8, 5), (8, 12)], st["wall_dk"], 1); c.line([(6, 8), (10, 8)], st["wall_dk"], 1)
            c.px(8, 6, gl); c.px(8, 9, gl)
            c.ellipse((4, 12, 7, 15), ac); c.px(5, 12, ac2); c.px(11, 14, ac); c.px(12, 13, ac2)
            c.line([(2, 15), (14, 15)], st["wall_dk"], 1)
        elif reg == "forest":
            # cluster of big glowing mushrooms
            for (bx, by, w_, col) in ((5, 11, 4, ac), (11, 9, 5, ac2)):
                c.rect((bx - 1, by + 1, bx + 1, 15), st["top_hi"]); c.px(bx - 1, by + 2, ac)
                c.ellipse((bx - w_, by - 2, bx + w_, by + 1), col)
                c.ellipse((bx - w_ + 2, by - 2, bx + w_ - 2, by - 1), glh)
                c.px(bx, by + 3, ac2); c.px(bx, by + 5, ac2)
            c.px(3, 13, ac); c.px(8, 13, ac2); c.line([(1, 15), (15, 15)], st["top_lo"], 1)
        elif reg == "depths":
            # vent with embers + iron scraps
            c.poly([(3, 15), (5, 12), (11, 12), (13, 15)], st["rubble_lo"])
            c.line([(5, 12), (11, 12)], gl, 2); c.px(7, 11, glh); c.px(9, 10, ac); c.px(8, 9, gl); c.px(10, 7, ac)
            c.px(6, 6, gl); c.px(9, 5, ac2)
            c.rect((2, 13, 5, 14), st["accent2"]); c.px(3, 13, st["wall_hi"])
        elif reg == "frozen":
            # ice crystal cluster
            for (bx, hh, col, hi) in ((5, 10, ac, glh), (9, 14, ac2, st["top_hi"]), (12, 8, ac, glh)):
                c.poly([(bx - 3, 15), (bx - 2, 15 - hh * 0.6), (bx, 15 - hh), (bx + 2, 15 - hh * 0.62), (bx + 3, 15)], col)
                c.poly([(bx - 1, 15), (bx, 15 - hh + 2), (bx + 1, 15)], hi)
                c.line([(bx, 15 - hh), (bx + 1, 15 - hh * 0.5)], gl, 1)
                c.px(bx, 15 - hh - 1, glh)
            c.line([(1, 15), (15, 15)], st["top_lo"], 1)
        elif reg == "drowned":
            # coral tree
            c.line([(8, 15), (8, 9), (5, 6), (4, 2)], ac, 2)
            c.line([(8, 10), (11, 7), (13, 3)], ac, 2)
            c.line([(8, 12), (12, 11), (14, 9)], ac2, 2)
            c.line([(6, 8), (3, 8)], ac2, 2)
            c.px(4, 2, glh); c.px(13, 3, glh); c.px(14, 9, gl); c.px(3, 8, glh); c.px(8, 8, gl)
            c.ellipse((6, 13, 10, 15), st["top_col"]); c.px(7, 13, st["top_hi"])
        elif reg == "fractured":
            # big crystal spire
            c.poly([(8, 0), (12, 7), (13, 15), (3, 15), (4, 7)], ac)
            c.poly([(8, 0), (12, 7), (8, 10), (8, 0)], ac2)
            c.poly([(8, 0), (4, 7), (8, 10)], gl); c.line([(8, 0), (8, 15)], glh, 1)
            c.line([(8, 10), (13, 15), (3, 15), (4, 7), (8, 0)], glh, 1)
            c.poly([(2, 15), (3, 10), (5, 15)], ac2); c.poly([(11, 15), (13, 9), (15, 15)], ac2)
            c.px(6, 6, (255, 255, 255, 255)); c.px(10, 11, glh)
        else:  # lasthour — small golden clock pedestal / hourglass
            c.rect((4, 13, 12, 15), ac2); c.line([(4, 13), (12, 13)], glh, 1); c.px(8, 14, gl)
            c.rect((5, 12, 11, 12), ac)
            c.poly([(5, 3), (11, 3), (9, 7), (11, 11), (5, 11), (7, 7)], ac2)
            c.poly([(6, 4), (10, 4), (8, 7)], gl); c.px(7, 5, glh)
            c.poly([(8, 8), (10, 10), (6, 10)], gl); c.px(8, 9, glh)
            c.line([(4, 2), (12, 2)], ac, 2); c.px(4, 2, glh); c.px(12, 2, glh); c.px(8, 1, glh)
    elif idx == 42:  # hanging top
        if reg in ("forest", "drowned"):
            # hanging vines / kelp
            for (x, ln, col) in ((4, 7, ac), (8, 11, ac2), (12, 6, ac)):
                c.line([(x, 0), (x + (1 if ln > 8 else 0), ln)], col, 1)
                c.px(x, ln, glh if reg == "drowned" else ac2)
                for j in range(2, ln, 3):
                    sgn = -1 if (j // 3) % 2 == 0 else 1
                    c.px(x + sgn, j, col)
                    if j % 2 == 0:
                        c.px(x + sgn * 2, j + 1, ac2 if reg == "forest" else gl)
        elif reg == "frozen":
            for (x, ln) in ((3, 6), (6, 10), (9, 4), (12, 8), (14, 5)):
                c.line([(x, 0), (x, ln - 2)], ac2, 1); c.line([(x - 1, 1), (x - 1, ln - 3)], ac, 1)
                c.px(x, ln - 1, ac); c.px(x - 1, ln - 2, glh); c.px(x, ln, gl)
            c.line([(1, 0), (14, 0)], st["top_hi"], 1)
        elif reg == "forgotten":
            # torn banner top (pole)
            c.line([(1, 1), (14, 1)], st["accent2"], 2); c.px(1, 1, st["wall_hi"]); c.px(14, 1, st["wall_hi"])
            c.rect((4, 2, 11, 15), st["banner"])
            c.rect((4, 2, 6, 15), st["banner_hi"]); c.rect((10, 2, 11, 15), st["banner_lo"])
            c.line([(8, 4), (8, 11)], st["banner_hi"], 1); c.px(8, 6, ac); c.px(8, 9, ac)
            c.px(7, 3, st["banner_hi"]); c.px(9, 3, st["banner_hi"])
        elif reg == "depths":
            # hanging chain
            for y in range(16):
                if y % 4 in (0, 1):
                    c.rect((7, y, 8, y), st["accent2"]); c.px(7, y, st["wall_hi"]); c.px(8, y, st["wall_dk"])
                elif y % 4 == 2:
                    c.px(8, y, st["accent2"]); c.px(7, y, st["wall_dk"])
                else:
                    c.px(8, y, st["wall_hi"]); c.px(7, y, st["wall_dk"])
            c.rect((5, 0, 10, 1), st["accent2"]); c.px(5, 1, st["wall_hi"]); c.px(10, 1, st["wall_dk"])
            c.px(8, 14, gl)
        elif reg == "fractured":
            # hanging glass shards on light threads
            for (x, ln, col) in ((3, 5, ac), (8, 9, ac2), (12, 4, ac)):
                c.line([(x, 0), (x, ln - 2)], gl, 1)
                c.poly([(x - 2, ln + 2), (x, ln - 2), (x + 2, ln + 2), (x, ln + 5)], col)
                c.px(x, ln, glh); c.px(x, ln + 3, glh)
        else:  # lasthour — pendulum chain & red rope
            c.rect((5, 0, 10, 1), ac); c.px(5, 1, ac2); c.px(10, 1, ac2)
            for y in range(2, 16, 2):
                c.line([(8, y), (8, y)], ac2, 2); c.px(7, y + 1, ac); c.px(9, y + 1, ac)
            c.px(8, 14, glh)
    elif idx == 43:  # hanging bottom
        if reg in ("forest", "drowned"):
            for (x, ln, col) in ((4, 6, ac), (8, 9, ac2), (12, 5, ac)):
                c.line([(x, 0), (x + 1, ln)], col, 1); c.px(x + 1, ln + 1, glh if reg == "drowned" else ac2)
                c.px(x - 1, ln - 1, col); c.px(x + 2, ln - 2, col); c.px(x, ln - 3, gl if reg == "drowned" else ac2)
        elif reg == "frozen":
            for (x, ln) in ((3, 5), (6, 8), (9, 3), (12, 6), (14, 4)):
                c.line([(x, 0), (x, ln - 2)], ac2, 1); c.px(x, ln - 1, ac); c.px(x, ln, glh)
                c.px(x - 1, 1, ac)
        elif reg == "forgotten":
            c.rect((4, 0, 11, 7), st["banner"])
            c.rect((4, 0, 6, 7), st["banner_hi"]); c.rect((10, 0, 11, 7), st["banner_lo"])
            c.poly([(4, 8), (5, 11), (6, 8), (8, 12), (10, 8), (11, 9), (11, 7), (4, 7)], st["banner_lo"])
            c.poly([(4, 7), (5, 10), (6, 7), (8, 11), (10, 7)], st["banner"])
            c.poly([(7, 0), (9, 0), (8, 4)], ac); c.px(8, 2, glh)
            c.line([(4, 0), (4, 7)], st["banner_hi"], 1); c.px(11, 8, st["banner_lo"])
        elif reg == "depths":
            # hook end
            c.line([(8, 0), (8, 5)], st["accent2"], 2); c.px(7, 1, st["wall_hi"])
            c.arc((4, 4, 11, 12), -10, 160, st["accent2"], 2)
            c.px(5, 9, gl); c.px(6, 10, glh); c.px(4, 8, st["wall_hi"])
        elif reg == "fractured":
            for (x, ln, col) in ((3, 4, ac), (8, 7, ac2), (12, 3, ac)):
                c.line([(x, 0), (x, ln - 2)], gl, 1)
                c.poly([(x - 2, ln + 2), (x, ln - 2), (x + 2, ln + 2), (x, ln + 6)], col)
                c.px(x, ln, glh); c.px(x, ln + 4, glh)
        else:  # lasthour: pendulum bob
            c.line([(8, 0), (8, 5)], ac2, 2); c.px(7, 1, ac)
            c.ellipse((4, 5, 11, 12), ac); c.ellipse((5, 6, 10, 11), ac2)
            c.poly([(8, 6), (10, 8), (8, 11), (6, 8)], gl); c.px(8, 8, glh); c.px(7, 7, glh)
            c.px(8, 13, ac)
    elif idx == 44:  # foreground silhouette A (dark, near-black with faint rim)
        fg, fg2 = st["fg"], st["fg_hi"]
        if reg == "forest":
            # big trunk/branch silhouette on left
            c.poly([(0, 0), (5, 0), (6, 6), (5, 12), (7, 15), (0, 15)], fg)
            c.line([(5, 0), (6, 6), (5, 12), (7, 15)], fg2, 1)
            c.line([(2, 2), (4, 5)], fg2, 1); c.line([(2, 8), (4, 10)], fg2, 1)
            c.poly([(5, 3), (11, 1), (13, 3), (8, 4), (6, 6)], fg); c.px(11, 2, fg2); c.px(13, 3, fg2)
        elif reg == "depths":
            c.poly([(0, 15), (1, 8), (4, 4), (6, 6), (8, 3), (11, 7), (12, 15)], fg)
            c.line([(1, 8), (4, 4), (6, 6), (8, 3), (11, 7)], fg2, 1)
            c.px(7, 6, st["glow"]); c.px(8, 7, st["glow"]); c.px(4, 7, gl)
        elif reg == "frozen":
            for (bx, hh) in ((2, 9), (6, 14), (11, 8), (14, 11)):
                c.poly([(bx - 3, 15), (bx, 15 - hh), (bx + 3, 15)], fg)
                c.line([(bx, 15 - hh), (bx + 3, 15)], fg2, 1)
                c.px(bx, 15 - hh, st["glow"])
        elif reg == "drowned":
            c.line([(2, 15), (3, 8), (1, 3)], fg, 3); c.line([(3, 8), (7, 4), (8, 1)], fg, 2)
            c.line([(3, 10), (8, 9), (11, 6)], fg, 2); c.line([(12, 15), (13, 9), (15, 7)], fg, 2)
            c.px(1, 3, fg2); c.px(8, 1, st["glow"]); c.px(11, 6, fg2); c.px(15, 7, fg2)
        elif reg == "fractured":
            c.poly([(1, 15), (3, 5), (6, 8), (5, 0), (8, 6), (9, 15)], fg)
            c.poly([(9, 15), (11, 9), (14, 12), (15, 6), (15, 15)], fg)
            c.line([(3, 5), (6, 8), (5, 0)], fg2, 1); c.line([(14, 12), (15, 6)], fg2, 1)
            c.px(6, 10, st["glow"]); c.px(12, 13, st["glow"])
        elif reg == "lasthour":
            # clockwork pillar silhouette
            c.rect((2, 0, 9, 15), fg)
            c.line([(9, 0), (9, 15)], fg2, 1); c.line([(2, 0), (2, 15)], fg2, 1)
            c.line([(1, 3), (10, 3)], fg, 1); c.line([(1, 12), (10, 12)], fg, 1)
            c.line([(4, 0), (4, 15)], fg2, 1); c.px(6, 6, st["glow"]); c.px(6, 9, gl)
        else:  # forgotten — broken column silhouette
            c.rect((0, 0, 6, 15), fg); c.rect((2, 5, 8, 15), fg)
            c.line([(6, 0), (6, 5)], fg2, 1); c.line([(8, 5), (8, 15)], fg2, 1)
            c.poly([(10, 15), (11, 11), (13, 13), (14, 9), (15, 15)], fg)
            c.line([(11, 11), (13, 13), (14, 9)], fg2, 1); c.px(3, 8, st["glow"])
    else:  # 45 — foreground silhouette B
        fg, fg2 = st["fg"], st["fg_hi"]
        if reg == "forest":
            # overhanging leaf cluster
            c.ellipse((1, 0, 15, 6), fg); c.ellipse((4, 3, 10, 8), fg)
            for (x, y) in ((2, 1), (6, 0), (10, 1), (13, 2)):
                c.line([(x, y), (x - 2, y + 4)], fg2, 1); c.px(x - 2, y + 4, fg2)
            c.poly([(3, 7), (5, 5), (6, 8), (4, 10)], fg); c.px(5, 6, st["glow"])
        elif reg == "depths":
            # hanging rock teeth
            for (x, ln) in ((2, 10), (6, 7), (10, 12), (14, 8)):
                c.poly([(x - 2, 0), (x + 2, 0), (x + 1, ln * 0.6), (x, ln), (x - 1, ln * 0.6)], fg)
                c.px(x, ln, st["glow"]); c.px(x + 1, ln * 0.5, gl)
        elif reg == "frozen":
            # ice cornice
            c.rect((0, 0, 15, 2), fg)
            for (x, ln) in ((2, 6), (5, 10), (9, 5), (12, 9), (15, 4)):
                c.poly([(x - 2, 3), (x + 2, 3), (x, ln + 2)], fg)
                c.px(x, ln + 1, st["glow"]); c.px(x - 1, 5, fg2)
        elif reg == "drowned":
            c.rect((0, 0, 15, 2), fg)
            for (x, ln) in ((3, 8), (7, 5), (11, 10), (14, 6)):
                c.line([(x, 2), (x + (1 if x > 8 else -1), ln)], fg, 2)
                c.px(x + (1 if x > 8 else -1), ln + 1, st["glow"])
            c.ellipse((8, 9, 12, 12), fg); c.px(10, 10, st["glow"]); c.px(11, 11, fg2)
        elif reg == "fractured":
            for (bx, by, w_, h_) in ((3, 2, 4, 9), (9, 1, 5, 12), (14, 4, 2, 7)):
                c.poly([(bx, by + h_), (bx - 1, by + 3), (bx, by), (bx + 2, by + 2), (bx + w_, by + h_)], fg)
                c.line([(bx, by), (bx + 2, by + 2), (bx + w_, by + h_)], fg2, 1)
                c.px(bx, by + 4, st["glow"])
        elif reg == "lasthour":
            # big gear silhouette
            gcx, gcy = 8, 6
            for k in range(8):
                aa = k / 8 * math.tau
                c.line([(gcx + math.cos(aa) * 5, gcy + math.sin(aa) * 5), (gcx + math.cos(aa) * 8, gcy + math.sin(aa) * 8)], fg, 3)
            c.ellipse((gcx - 6, gcy - 6, gcx + 6, gcy + 6), fg)
            c.ellipse((gcx - 3, gcy - 3, gcx + 3, gcy + 3), (0, 0, 0, 0))
            c.px(gcx, gcy - 1, st["glow"]); c.px(gcx + 1, gcy, gl)
            c.line([(gcx, gcy + 5), (gcx, 15)], fg, 2); c.line([(gcx + 1, gcy + 6), (gcx + 1, 15)], fg2, 1)
        else:  # forgotten — tattered drape / chain silhouette
            c.poly([(0, 0), (15, 0), (15, 2), (12, 4), (11, 8), (8, 4), (6, 10), (4, 5), (1, 7), (0, 3)], fg)
            c.line([(0, 2), (1, 6), (4, 4), (6, 9), (8, 3), (11, 7), (12, 3), (15, 1)], fg2, 1)
            c.px(8, 6, st["glow"]); c.px(3, 5, gl)


def _flame(c: Canvas, cx: float, by: float, f: int, cols, w: float = 5.0, h: float = 9.0):
    sway = [0, 1, 0, -1][f % 4]
    hh = h + [0, 1.0, 0.0, -1.0][f % 4]
    c0, c1, c2 = cols[0], cols[1], cols[2]
    c.poly([(cx - w * 0.5, by), (cx - w * 0.42, by - hh * 0.45), (cx - w * 0.12 + sway, by - hh * 0.8), (cx + sway * 1.3, by - hh),
            (cx + w * 0.26 + sway, by - hh * 0.62), (cx + w * 0.44, by - hh * 0.3), (cx + w * 0.5, by)], c0)
    c.poly([(cx - w * 0.32, by), (cx - w * 0.26, by - hh * 0.4), (cx + sway * 0.6, by - hh * 0.66), (cx + w * 0.1 + sway * 0.5, by - hh * 0.52), (cx + w * 0.3, by - hh * 0.2), (cx + w * 0.32, by)], c1)
    c.poly([(cx - 1, by), (cx - 0.6 + sway * 0.3, by - hh * 0.34), (cx + sway * 0.4, by - hh * 0.44), (cx + 1, by - hh * 0.15), (cx + 1, by)], c2)
    c.px(cx + [2, -2, 3, -3][f % 4], by - hh - 2 - f % 2, c1)
    c.px(cx - [3, 2, -2, 2][f % 4], by - hh - 1, c0)
    c.px(cx + [0, 2, -1, 1][f % 4], by - hh - 4, c1)


def _anim_obj(c: Canvas, st: dict, f: int):
    kind = st["anim_kind"]
    flame = (st["flame0"], st["flame1"], st["flame2"])
    fr, frh, frl = st["frame"], st["frame_hi"], st["frame_lo"]
    ac = st["accent"]
    if kind == "crystal":
        # pedestal of stones
        c.rect((3, 13, 12, 15), fr); c.line([(3, 13), (12, 13)], frh, 1); c.line([(3, 15), (12, 15)], frl, 1)
        c.px(5, 14, ac); c.px(10, 14, ac)
        c.line([(6, 12), (9, 12)], frl, 1)
        bob = [0, 1, 0, -1][f % 4]
        pulse = [0, 1, 0, -1][f % 4]
        cy = 6 + bob
        c.poly([(8, cy - 4), (11, cy), (9, cy + 5), (7, cy + 5), (5, cy)], flame[0])
        c.poly([(8, cy - 4), (11, cy), (8, cy + 1)], flame[1])
        c.poly([(8, cy - 4), (5, cy), (8, cy + 1)], st["glow"])
        c.line([(8, cy - 4), (8, cy + 5)], flame[2], 1)
        c.px(7, cy - 1, flame[2]); c.px(6, cy + 1, flame[2])
        # sparks
        c.px(3 + (f % 2) * 9, cy - 2 - (f % 3), flame[1]); c.px(12 - (f % 2) * 2, cy + 2 + (f % 2), flame[2])
    else:  # brazier / torch
        # pedestal
        c.rect((5, 13, 10, 15), fr); c.line([(5, 13), (10, 13)], frh, 1)
        c.rect((4, 11, 11, 12), fr); c.line([(4, 12), (11, 12)], frl, 1); c.px(5, 11, frh); c.px(10, 11, frl)
        c.px(7, 11, ac); c.px(8, 11, ac)
        c.poly([(3, 11), (5, 7), (11, 7), (13, 11)], fr)
        c.line([(5, 7), (11, 7)], ac, 1); c.line([(4, 9), (12, 9)], frl, 1)
        c.px(6, 8, frh); c.px(9, 8, ac)
        c.rect((6, 8, 10, 10), st["burn"])
        # embers in bowl
        c.px(7, 9 + (f % 2), flame[1]); c.px(9, 9, flame[0]); c.px(8, 10, flame[2])
        _flame(c, 8, 8, f, flame, 5.0, 7.5)
        if f % 2 == 0:
            glow(c, 8, 5, 6, flame[0], 0.16, 3, seed=3 + f)


def _glow_obj(c: Canvas, st: dict, f: int):
    # floating wisp / star (2 frames)
    flame = (st["flame0"], st["flame1"], st["flame2"])
    gl, glh = st["glow"], st["glow_hi"]
    cx, cy = (8, 8) if f == 0 else (8, 7)
    for k in range(4):
        aa = k * 1.5708 + (0.4 if f else 0)
        c.line([(cx + math.cos(aa) * 3, cy + math.sin(aa) * 3), (cx + math.cos(aa) * (6 if f == 0 else 5), cy + math.sin(aa) * (6 if f == 0 else 5))], gl, 1)
        c.px(cx + math.cos(aa) * 6, cy + math.sin(aa) * 6, glh)
    c.ellipse((cx - 2, cy - 2, cx + 2, cy + 2), gl)
    c.ellipse((cx - 1, cy - 1, cx + 1, cy + 1), glh)
    c.px(cx, cy, flame[2])
    c.px(cx + (3 if f == 0 else -3), cy + 3, glh)
    c.px(cx - (2 if f == 0 else -2), cy - 4, gl)


def _row2_3(c: Canvas, idx: int, st: dict, rng: random.Random):
    if idx in (32, 33):
        _door(c, st, idx)
    elif idx in (34, 35):
        _gate(c, st, idx)
    elif idx in (36, 37, 38, 39):
        _ruin(c, st, idx, rng)
    elif idx in (40, 41, 42, 43, 44, 45):
        _decor(c, st, idx, rng)
    elif 46 <= idx <= 49:
        _anim_obj(c, st, idx - 46)
    elif idx in (50, 51):
        _glow_obj(c, st, idx - 50)
    elif idx in (52, 53):
        _cracked(c, st, idx, rng)
    elif idx in (54, 55):
        _spikes(c, st, idx)
    elif idx in (56, 57):
        _liquid(c, st, idx)
    elif idx == 58:  # climb mid
        _climb(c, st, rng, top=False)
    elif idx == 59:  # banner mid / hanging mid
        reg = st["region"]
        if reg == "forgotten":
            c.rect((4, 0, 11, 15), st["banner"]); c.rect((4, 0, 6, 15), st["banner_hi"]); c.rect((10, 0, 11, 15), st["banner_lo"])
            c.line([(4, 2), (11, 2)], st["accent"], 1); c.line([(4, 12), (11, 12)], st["accent"], 1)
            c.line([(8, 4), (8, 10)], st["banner_hi"], 1); c.px(8, 6, st["accent"]); c.px(8, 9, st["accent"])
            c.px(11, 5, (0, 0, 0, 0)); c.px(4, 8, (0, 0, 0, 0))
        elif reg in ("forest", "drowned"):
            _decor(c, st, 42, rng)
        elif reg == "frozen":
            for (x, ln) in ((3, 6), (6, 10), (9, 4), (12, 8)):
                c.line([(x, 0), (x, ln - 2)], st["accent2"], 1); c.line([(x - 1, 0), (x - 1, ln - 3)], st["accent"], 1)
                c.px(x, ln - 1, st["accent"]); c.px(x, ln, st["glow_hi"])
        elif reg == "depths":
            for y in range(16):
                if y % 4 in (0, 1):
                    c.rect((7, y, 8, y), st["accent2"]); c.px(7, y, st["wall_hi"]); c.px(8, y, st["wall_dk"])
                else:
                    c.px(8 - (y % 2), y, st["accent2"]); c.px(7 + (y % 2), y, st["wall_dk"])
            c.px(8, 12, st["glow"])
        elif reg == "fractured":
            _decor(c, st, 42, rng)
        else:
            for y in range(16):
                if y % 3 == 0:
                    c.rect((7, y, 8, y), st["accent"]); c.px(7, y, st["accent2"])
                else:
                    c.px(7 + (y % 2), y, st["accent2"]); c.px(8 - (y % 2), y, st["accent"])
            c.px(8, 8, st["glow_hi"]); c.px(7, 13, st["glow"])
    elif idx in (60, 61):
        _rubble(c, st, idx, rng)
    elif idx == 62:
        _rune_floor(c, st)
    else:
        _secret(c, st, rng)


# ---------------------------------------------------------------------------
# REGION STYLES
# ---------------------------------------------------------------------------
def _mkstyle(**kw):
    return kw


STYLES: dict[str, dict] = {}


def _style(region: str, **kw):
    st = _mkstyle(region=region, **kw)
    STYLES[region] = st
    return st


# --- 1. Forgotten Kingdom --------------------------------------------------
_style("forgotten", fill_kind="brick", surf="stone",
       top_hi=F["STONE5"], top_col=F["STONE4"], top_lo=F["STONE3"],
       fill0=F["STONE0"], fill1=F["STONE1"], fill2=F["STONE2"], edge_hi=F["STONE4"], edge_lo=F["STONE1"],
       accent=F["MOSS2"], accent2=F["MOSS3"], glow=F["CYAN1"], glow_hi=F["CYAN3"],
       plat_kind="stone", plat_hi=F["STONE5"], plat=F["STONE3"], plat_lo=F["STONE2"], plat_dk=F["STONE0"],
       frame=F["STONE2"], frame_hi=F["STONE4"], frame_lo=F["STONE1"], glass_dk=F["NIGHT1"],
       glass_a=F["BANNER2"], glass_b=F["CYAN0"], glass_c=F["CYAN2"],
       pillar_hi=F["STONE4"], pillar=F["STONE3"], pillar_lo=F["STONE2"], pillar_dk=F["STONE0"],
       wall=F["STONE1"], wall_hi=F["STONE2"], wall_lo=F["STONE0"], wall_dk=F["NIGHT0"],
       bg0=F["NIGHT1"], bg1=F["NIGHT2"], bg2=F["DUSK0"], bg_dk=F["NIGHT0"],
       climb_kind="vine", climb=F["MOSS1"], climb_hi=F["MOSS3"], climb_dk=F["NIGHT0"],
       flame0=F["CYAN0"], flame1=F["CYAN2"], flame2=F["CYAN3"], burn=F["NIGHT0"], anim_kind="brazier",
       door=F["WOOD1"], door_hi=F["WOOD2"], door_lo=F["WOOD0"], door_dk=F["NIGHT0"],
       gate_lo=F["CYAN0"], banner=F["BANNER1"], banner_hi=F["BANNER2"], banner_lo=F["BANNER0"],
       spike_hi=F["STONE4"], spike=F["STONE3"], spike_lo=F["STONE1"], spike_dk=F["STONE0"],
       liq0=F["NIGHT2"], liq1=F["NIGHT3"], liq2=F["CYAN0"], liq3=F["CYAN2"],
       rubble_hi=F["STONE4"], rubble=F["STONE3"], rubble_lo=F["STONE2"], rubble_dk=F["STONE0"],
       fg=F["NIGHT0"], fg_hi=F["NIGHT3"])

# --- 2. Eternal Forest -----------------------------------------------------
_style("forest", fill_kind="dirt", surf="grass",
       top_hi=FO["LEAF4"], top_col=FO["LEAF3"], top_lo=FO["LEAF1"],
       fill0=FO["BARK0"], fill1=FO["BARK1"], fill2=FO["BARK2"], edge_hi=FO["BARK3"], edge_lo=FO["BARK1"],
       accent=FO["MOSS2"], accent2=FO["LEAF4"], glow=FO["GLOW1"], glow_hi=FO["GLOW3"],
       plat_kind="wood", plat_hi=FO["BARK5"], plat=FO["BARK3"], plat_lo=FO["BARK2"], plat_dk=FO["BARK0"],
       frame=FO["BARK2"], frame_hi=FO["BARK4"], frame_lo=FO["BARK1"], glass_dk=FO["NIGHT1"],
       glass_a=FO["GLOW1"], glass_b=FO["LEAF2"], glass_c=FO["SPORE2"],
       pillar_hi=FO["BARK4"], pillar=FO["BARK3"], pillar_lo=FO["BARK2"], pillar_dk=FO["BARK0"],
       wall=FO["BARK1"], wall_hi=FO["BARK2"], wall_lo=FO["BARK0"], wall_dk=FO["NIGHT0"],
       bg0=FO["NIGHT1"], bg1=FO["NIGHT2"], bg2=FO["LEAF1"], bg_dk=FO["NIGHT0"],
       climb_kind="vine", climb=FO["LEAF2"], climb_hi=FO["LEAF4"], climb_dk=FO["NIGHT0"],
       flame0=FO["SPORE1"], flame1=FO["GLOW2"], flame2=FO["SPORE3"], burn=FO["NIGHT0"], anim_kind="crystal",
       door=FO["BARK2"], door_hi=FO["BARK4"], door_lo=FO["BARK1"], door_dk=FO["NIGHT0"],
       gate_lo=FO["GLOW0"], banner=FO["LEAF2"], banner_hi=FO["LEAF4"], banner_lo=FO["LEAF0"],
       spike_hi=FO["BARK5"], spike=FO["BARK3"], spike_lo=FO["BARK2"], spike_dk=FO["BARK0"],
       liq0=FO["WATER0"], liq1=FO["WATER1"], liq2=FO["WATER2"], liq3=FO["WATER3"],
       rubble_hi=FO["BARK4"], rubble=FO["BARK3"], rubble_lo=FO["BARK2"], rubble_dk=FO["BARK0"],
       fg=FO["NIGHT0"], fg_hi=FO["LEAF1"])

# --- 3. Burning Depths -----------------------------------------------------
_style("depths", fill_kind="brick", surf="ash",
       top_hi=D["ROCK5"], top_col=D["ROCK4"], top_lo=D["ROCK3"],
       fill0=D["ROCK0"], fill1=D["ROCK1"], fill2=D["ROCK2"], edge_hi=D["ROCK3"], edge_lo=D["ROCK1"],
       accent=D["IRON3"], accent2=D["IRON4"], glow=D["LAVA1"], glow_hi=D["LAVA4"],
       plat_kind="iron", plat_hi=D["IRON4"], plat=D["IRON2"], plat_lo=D["IRON1"], plat_dk=D["IRON0"],
       frame=D["IRON1"], frame_hi=D["IRON3"], frame_lo=D["IRON0"], glass_dk=D["NIGHT1"],
       glass_a=D["LAVA1"], glass_b=D["LAVA2"], glass_c=D["LAVA4"],
       pillar_hi=D["ROCK4"], pillar=D["IRON2"], pillar_lo=D["IRON1"], pillar_dk=D["IRON0"],
       wall=D["ROCK1"], wall_hi=D["ROCK2"], wall_lo=D["ROCK0"], wall_dk=D["NIGHT0"],
       bg0=D["NIGHT1"], bg1=D["ROCK1"], bg2=D["ROCK2"], bg_dk=D["NIGHT0"],
       climb_kind="chain", climb=D["IRON2"], climb_hi=D["IRON4"], climb_dk=D["IRON0"],
       flame0=D["LAVA1"], flame1=D["LAVA2"], flame2=D["LAVA4"], burn=D["LAVA0"], anim_kind="brazier",
       door=D["IRON1"], door_hi=D["IRON3"], door_lo=D["IRON0"], door_dk=D["NIGHT0"],
       gate_lo=D["LAVA0"], banner=D["LAVA1"], banner_hi=D["LAVA2"], banner_lo=D["ROCK1"],
       spike_hi=D["IRON4"], spike=D["IRON2"], spike_lo=D["IRON1"], spike_dk=D["IRON0"],
       liq0=D["LAVA0"], liq1=D["LAVA1"], liq2=D["LAVA2"], liq3=D["LAVA4"],
       rubble_hi=D["ROCK4"], rubble=D["ROCK3"], rubble_lo=D["ROCK2"], rubble_dk=D["ROCK0"],
       fg=D["NIGHT0"], fg_hi=D["ROCK2"])

# --- 4. Frozen Era ---------------------------------------------------------
_style("frozen", fill_kind="brick", surf="snow",
       top_hi=FR["ICE5"], top_col=FR["ICE4"], top_lo=FR["ICE2"],
       fill0=FR["ICE0"], fill1=FR["ICE1"], fill2=FR["ICE2"], edge_hi=FR["ICE3"], edge_lo=FR["ICE1"],
       accent=FR["SILVER1"], accent2=FR["SILVER2"], glow=FR["CRYSTAL1"], glow_hi=FR["CRYSTAL3"],
       plat_kind="ice", plat_hi=FR["ICE5"], plat=FR["ICE3"], plat_lo=FR["ICE1"], plat_dk=FR["ICE0"],
       frame=FR["STONE2"], frame_hi=FR["STONE4"], frame_lo=FR["STONE1"], glass_dk=FR["NIGHT1"],
       glass_a=FR["CRYSTAL1"], glass_b=FR["AURORA1"], glass_c=FR["ICE4"],
       pillar_hi=FR["SILVER2"], pillar=FR["STONE3"], pillar_lo=FR["STONE2"], pillar_dk=FR["STONE0"],
       wall=FR["STONE1"], wall_hi=FR["STONE2"], wall_lo=FR["STONE0"], wall_dk=FR["NIGHT0"],
       bg0=FR["NIGHT1"], bg1=FR["NIGHT2"], bg2=FR["STONE2"], bg_dk=FR["NIGHT0"],
       climb_kind="chain", climb=FR["SILVER0"], climb_hi=FR["SILVER2"], climb_dk=FR["NIGHT1"],
       flame0=FR["CRYSTAL1"], flame1=FR["AURORA2"], flame2=FR["ICE5"], burn=FR["NIGHT1"], anim_kind="crystal",
       door=FR["STONE2"], door_hi=FR["STONE3"], door_lo=FR["STONE1"], door_dk=FR["NIGHT0"],
       gate_lo=FR["CRYSTAL0"], banner=FR["CRYSTAL1"], banner_hi=FR["CRYSTAL2"], banner_lo=FR["CRYSTAL0"],
       spike_hi=FR["ICE5"], spike=FR["ICE3"], spike_lo=FR["ICE1"], spike_dk=FR["ICE0"],
       liq0=FR["NIGHT2"], liq1=FR["ICE1"], liq2=FR["ICE2"], liq3=FR["ICE4"],
       rubble_hi=FR["ICE4"], rubble=FR["STONE3"], rubble_lo=FR["STONE2"], rubble_dk=FR["STONE0"],
       fg=FR["NIGHT0"], fg_hi=FR["NIGHT3"])

# --- 5. Drowned City -------------------------------------------------------
_style("drowned", fill_kind="brick", surf="coral",
       top_hi=DR["TEAL4"], top_col=DR["TEAL3"], top_lo=DR["TEAL2"],
       fill0=DR["STONE0"], fill1=DR["STONE1"], fill2=DR["STONE2"], edge_hi=DR["TEAL2"], edge_lo=DR["STONE1"],
       accent=DR["CORAL2"], accent2=DR["CORAL3"], glow=DR["GLOW1"], glow_hi=DR["GLOW3"],
       plat_kind="coral", plat_hi=DR["STONE5"], plat=DR["TEAL2"], plat_lo=DR["TEAL1"], plat_dk=DR["DEEP0"],
       frame=DR["STONE1"], frame_hi=DR["STONE3"], frame_lo=DR["STONE0"], glass_dk=DR["DEEP0"],
       glass_a=DR["GLOW1"], glass_b=DR["CORAL2"], glass_c=DR["GLOW2"],
       pillar_hi=DR["STONE5"], pillar=DR["STONE3"], pillar_lo=DR["STONE2"], pillar_dk=DR["STONE0"],
       wall=DR["STONE1"], wall_hi=DR["STONE2"], wall_lo=DR["STONE0"], wall_dk=DR["DEEP0"],
       bg0=DR["DEEP1"], bg1=DR["DEEP2"], bg2=DR["DEEP3"], bg_dk=DR["DEEP0"],
       climb_kind="vine", climb=DR["TEAL1"], climb_hi=DR["TEAL3"], climb_dk=DR["DEEP0"],
       flame0=DR["GLOW0"], flame1=DR["GLOW2"], flame2=DR["PEARL1"], burn=DR["DEEP0"], anim_kind="crystal",
       door=DR["STONE2"], door_hi=DR["TEAL2"], door_lo=DR["STONE1"], door_dk=DR["DEEP0"],
       gate_lo=DR["GLOW0"], banner=DR["CORAL1"], banner_hi=DR["CORAL2"], banner_lo=DR["CORAL0"],
       spike_hi=DR["PEARL1"], spike=DR["PEARL0"], spike_lo=DR["STONE2"], spike_dk=DR["DEEP0"],
       liq0=DR["DEEP1"], liq1=DR["DEEP2"], liq2=DR["TEAL2"], liq3=DR["TEAL4"],
       rubble_hi=DR["STONE4"], rubble=DR["STONE3"], rubble_lo=DR["STONE2"], rubble_dk=DR["STONE0"],
       fg=DR["DEEP0"], fg_hi=DR["DEEP3"])

# --- 6. Fractured Realm ----------------------------------------------------
_style("fractured", fill_kind="facet", surf="crystal",
       top_hi=FX["GLASS4"], top_col=FX["GLASS3"], top_lo=FX["GLASS2"],
       fill0=FX["VOID1"], fill1=FX["GLASS0"], fill2=FX["GLASS1"], edge_hi=FX["GLASS3"], edge_lo=FX["VOID2"],
       accent=FX["CYAN2"], accent2=FX["MAGENTA2"], glow=FX["CYAN2"], glow_hi=FX["CYAN3"],
       plat_kind="glass", plat_hi=FX["GLASS4"], plat=FX["GLASS2"], plat_lo=FX["GLASS1"], plat_dk=FX["VOID1"],
       frame=FX["GLASS1"], frame_hi=FX["GLASS3"], frame_lo=FX["VOID2"], glass_dk=FX["VOID1"],
       glass_a=FX["CYAN1"], glass_b=FX["MAGENTA1"], glass_c=FX["CYAN3"],
       pillar_hi=FX["GLASS4"], pillar=FX["GLASS2"], pillar_lo=FX["GLASS1"], pillar_dk=FX["VOID1"],
       wall=FX["GLASS0"], wall_hi=FX["GLASS1"], wall_lo=FX["VOID2"], wall_dk=FX["VOID0"],
       bg0=FX["VOID1"], bg1=FX["VOID2"], bg2=FX["VOID3"], bg_dk=FX["VOID0"],
       climb_kind="pipe", climb=FX["GLASS2"], climb_hi=FX["GLASS3"], climb_dk=FX["VOID2"],
       flame0=FX["MAGENTA1"], flame1=FX["CYAN2"], flame2=FX["WHITE"], burn=FX["VOID1"], anim_kind="crystal",
       door=FX["GLASS1"], door_hi=FX["GLASS3"], door_lo=FX["VOID2"], door_dk=FX["VOID0"],
       gate_lo=FX["MAGENTA0"], banner=FX["MAGENTA1"], banner_hi=FX["MAGENTA2"], banner_lo=FX["MAGENTA0"],
       spike_hi=FX["GLASS4"], spike=FX["GLASS3"], spike_lo=FX["GLASS1"], spike_dk=FX["VOID1"],
       liq0=FX["VOID1"], liq1=FX["VOID2"], liq2=FX["GLASS1"], liq3=FX["CYAN2"],
       rubble_hi=FX["GLASS3"], rubble=FX["GLASS2"], rubble_lo=FX["GLASS1"], rubble_dk=FX["VOID1"],
       fg=FX["VOID0"], fg_hi=FX["GLASS1"])

# --- 7. Last Hour ----------------------------------------------------------
_style("lasthour", fill_kind="brick", surf="marble",
       top_hi=LH["GOLD3"], top_col=LH["MARBLE5"], top_lo=LH["MARBLE3"],
       fill0=LH["MARBLE0"], fill1=LH["MARBLE1"], fill2=LH["MARBLE2"], edge_hi=LH["MARBLE3"], edge_lo=LH["MARBLE1"],
       accent=LH["GOLD2"], accent2=LH["GOLD1"], glow=LH["CRIMSON1"], glow_hi=LH["CRIMSON3"],
       plat_kind="gold", plat_hi=LH["GOLD3"], plat=LH["GOLD1"], plat_lo=LH["GOLD0"], plat_dk=LH["MARBLE0"],
       frame=LH["MARBLE1"], frame_hi=LH["GOLD1"], frame_lo=LH["MARBLE0"], glass_dk=LH["VOID1"],
       glass_a=LH["CRIMSON1"], glass_b=LH["GOLD1"], glass_c=LH["GOLD3"],
       pillar_hi=LH["GOLD2"], pillar=LH["MARBLE3"], pillar_lo=LH["MARBLE2"], pillar_dk=LH["MARBLE0"],
       wall=LH["MARBLE1"], wall_hi=LH["MARBLE2"], wall_lo=LH["MARBLE0"], wall_dk=LH["VOID0"],
       bg0=LH["VOID1"], bg1=LH["VOID2"], bg2=LH["MARBLE2"], bg_dk=LH["VOID0"],
       climb_kind="chain", climb=LH["GOLD0"], climb_hi=LH["GOLD2"], climb_dk=LH["MARBLE0"],
       flame0=LH["CRIMSON1"], flame1=LH["GOLD2"], flame2=LH["GOLD3"], burn=LH["CRIMSON0"], anim_kind="brazier",
       door=LH["MARBLE2"], door_hi=LH["GOLD1"], door_lo=LH["MARBLE1"], door_dk=LH["VOID0"],
       gate_lo=LH["CRIMSON0"], banner=LH["CRIMSON1"], banner_hi=LH["CRIMSON2"], banner_lo=LH["CRIMSON0"],
       spike_hi=LH["GOLD3"], spike=LH["GOLD1"], spike_lo=LH["GOLD0"], spike_dk=LH["MARBLE0"],
       liq0=LH["MARBLE0"], liq1=LH["MARBLE1"], liq2=LH["GOLD0"], liq3=LH["GOLD2"],
       rubble_hi=LH["MARBLE4"], rubble=LH["MARBLE3"], rubble_lo=LH["MARBLE2"], rubble_dk=LH["MARBLE0"],
       fg=LH["VOID0"], fg_hi=LH["MARBLE2"])


# ---------------------------------------------------------------------------
# PUBLIC API
# ---------------------------------------------------------------------------
def draw_tile(region: str, idx: int, seed: int | None = None) -> Canvas:
    st = STYLES[region]
    c = Canvas(TILE, TILE)
    rng = random.Random((seed if seed is not None else 1337) + idx * 17 + sum(ord(ch) for ch in region) * 3)
    if idx < 32:
        _row0_1(c, idx, st, rng)
    else:
        _row2_3(c, idx, st, rng)
    return c


def render_atlas(region: str, seed: int | None = None):
    """Returns (atlas_pil, [64 tile PILs])."""
    atlas = Canvas(ATLAS_W, ATLAS_H)
    tiles = []
    for idx in range(64):
        c = draw_tile(region, idx, seed=seed)
        tiles.append(c.to_pil())
        col, row = idx % COLS, idx // COLS
        atlas.img.alpha_composite(c.img, (col * TILE, row * TILE))
    atlas.d = None
    return atlas.to_pil(), tiles


def generate_all(regions=None, preview_out: str | None = None):
    import os
    out = {}
    for region in (regions or list(STYLES.keys())):
        atlas, tiles = render_atlas(region)
        out[region] = {"atlas": atlas, "tiles": tiles, "tile_names": TILE_NAMES, "size": (ATLAS_W, ATLAS_H)}
        if preview_out:
            os.makedirs(preview_out, exist_ok=True)
            # 4x preview over dark checker background
            sc = 4
            from PIL import Image
            bg = Image.new("RGBA", (ATLAS_W * sc, ATLAS_H * sc), (26, 24, 38, 255))
            big = atlas.resize((ATLAS_W * sc, ATLAS_H * sc), Image.Resampling.NEAREST)
            bg.alpha_composite(big)
            bg.save(os.path.join(preview_out, region + "_atlas.png"))
    return out

