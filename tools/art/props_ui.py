"""UI art for FRACTURED TIME: 9-slice panels, buttons, bars, ability icons, HUD icons,
logo, emblem and character/boss portraits. 100% procedural pixel art."""
from __future__ import annotations

import math

import numpy as np
from PIL import Image

from .pixelkit import Canvas, glow, star4, with_alpha, mix
from .palettes import FORGOTTEN as F, DEPTHS as D, FROZEN as FR, FRACTURED as FX, LASTHOUR as LH
from . import pixelfont as PF

OUT = (6, 4, 16, 255)
BG0 = (10, 8, 22, 255)
BG1 = (18, 14, 38, 255)
BG2 = (28, 22, 58, 255)
BG3 = (40, 32, 82, 255)
BG4 = (54, 44, 108, 255)
EDGE = (86, 70, 148, 255)
EDGE_HI = (140, 120, 214, 255)
EDGE_DK = (48, 38, 92, 255)
GOLD_HI = LH["GOLD3"]; GOLD = LH["GOLD2"]; GOLD_D = LH["GOLD1"]; GOLD_DD = LH["GOLD0"]
CYAN_HI = FX["CYAN3"]; CYAN = FX["CYAN2"]; CYAN_MID = FX["CYAN1"]; CYAN_DK = FX["CYAN0"]
MAG_HI = FX["MAGENTA3"]; MAG = FX["MAGENTA2"]; MAG_MID = FX["MAGENTA1"]; MAG_DK = FX["MAGENTA0"]
VIO_HI = (206, 184, 255, 255); VIO = (150, 118, 240, 255); VIO_MID = (100, 74, 196, 255); VIO_DK = (56, 38, 118, 255)
CRIM_HI = LH["CRIMSON3"]; CRIM = LH["CRIMSON2"]; CRIM_D = LH["CRIMSON1"]; CRIM_DD = LH["CRIMSON0"]
WHITE = (244, 248, 255, 255)
TEXT = (232, 236, 255, 255)
TEXT_DIM = (150, 156, 196, 255)
GLASS4 = FX["GLASS4"]; GLASS3 = FX["GLASS3"]; GLASS2 = FX["GLASS2"]
ICE0, ICE1, ICE2, ICE3, ICE4, ICE5 = [FR[f"ICE{i}"] for i in range(6)]


def _a(col, a):
    return with_alpha(col, int(max(0, min(255, a))))


def _cut(c: Canvas, x0: int, y0: int, x1: int, y1: int, cut: int = 2, col=(0, 0, 0, 0)) -> None:
    for i in range(cut):
        for j in range(cut - i):
            c.px(x0 + i, y0 + j, col); c.px(x1 - i, y0 + j, col)
            c.px(x0 + i, y1 - j, col); c.px(x1 - i, y1 - j, col)


def _ring(c: Canvas, x0: int, y0: int, x1: int, y1: int, col, cut: int = 2) -> None:
    for x in range(x0 + cut, x1 - cut + 1):
        c.px(x, y0, col); c.px(x, y1, col)
    for y in range(y0 + cut, y1 - cut + 1):
        c.px(x0, y, col); c.px(x1, y, col)
    for i in range(cut):
        for j in range(cut - i):
            c.px(x0 + cut - j, y0 + cut - i, col); c.px(x1 - cut + j, y0 + cut - i, col)
            c.px(x0 + cut - j, y1 - cut + i, col); c.px(x1 - cut + j, y1 - cut + i, col)


def _diamond(c: Canvas, x: int, y: int, r: int, col, hi=None) -> None:
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if abs(dx) + abs(dy) <= r:
                c.px(x + dx, y + dy, col)
    if hi is not None:
        c.px(x, y - 1, hi); c.px(x - 1, y, hi); c.px(x, y, hi)


# ---------------------------------------------------------------------------
# panels / buttons / slots
# ---------------------------------------------------------------------------
def panel_dark():
    c = Canvas(48, 48)
    c.rect((0, 0, 47, 47), OUT)
    _cut(c, 0, 0, 47, 47, 2)
    _ring(c, 1, 1, 46, 46, GOLD_DD, 2)
    # gold accent: brighter top/left, darker bottom/right
    for x in range(4, 44):
        c.px(x, 1, GOLD_D)
    for y in range(4, 44):
        c.px(1, y, GOLD_D)
    for x in range(9, 39):
        c.px(x, 2, GOLD)
    c.px(4, 1, GOLD_HI); c.px(1, 4, GOLD_HI)
    _ring(c, 2, 2, 45, 45, (28, 20, 54, 255), 2)
    c.rect((3, 3, 44, 44), BG1)
    c.rect((3, 3, 44, 4), BG2)
    c.rect((3, 3, 4, 44), BG2)
    # corner diamond studs
    for (dx, dy) in ((5, 5), (42, 5), (5, 42), (42, 42)):
        _diamond(c, dx, dy, 1, GOLD, GOLD_HI)
    return c.to_pil()


def panel_ornate():
    c = Canvas(64, 64)
    c.rect((0, 0, 63, 63), OUT)
    _cut(c, 0, 0, 63, 63, 4)
    _ring(c, 1, 1, 62, 62, GOLD_DD, 4)
    for x in range(8, 56):
        c.px(x, 1, GOLD_D); c.px(x, 2, GOLD)
    for y in range(8, 56):
        c.px(1, y, GOLD_D); c.px(2, y, GOLD)
    for x in range(8, 56):
        c.px(x, 62, GOLD_DD); c.px(x, 61, GOLD_DD)
    for y in range(8, 56):
        c.px(62, y, GOLD_DD); c.px(61, y, GOLD_DD)
    _cut(c, 1, 1, 62, 62, 4, GOLD_DD)
    c.rect((3, 3, 60, 60), BG0)
    _ring(c, 4, 4, 59, 59, EDGE_DK, 3)
    for x in range(10, 54):
        c.px(x, 5, (30, 22, 64, 255)); c.px(x, 58, (26, 20, 56, 255))
    for y in range(10, 54):
        c.px(5, y, (30, 22, 64, 255)); c.px(58, y, (26, 20, 56, 255))
    c.rect((6, 6, 57, 57), BG0)
    # inner glow-ish vertical panel tint (flat for 9-slice)
    c.rect((7, 7, 56, 56), (14, 11, 32, 255))
    # corner ornaments (stays inside 14px margin)
    for (sx, sy, ox, oy) in ((1, 1, 0, 0), (-1, 1, 63, 0), (1, -1, 0, 63), (-1, -1, 63, 63)):
        def P(x, y):
            return ox + sx * x, oy + sy * y
        for k in range(6):
            c.px(*P(3 + k, 3), GOLD_HI if k < 2 else GOLD); c.px(*P(3, 3 + k), GOLD_HI if k < 2 else GOLD)
        c.px(*P(4, 4), GOLD); c.px(*P(5, 5), GOLD_D); c.px(*P(6, 6), GOLD_D); c.px(*P(7, 7), GOLD_DD)
        for k in range(3):
            c.px(*P(9 + k, 3), GOLD_DD if k else GOLD_D)
            c.px(*P(3, 9 + k), GOLD_DD if k else GOLD_D)
        _diamond(c, *P(7, 7), 2, GOLD_D, GOLD)
        c.px(*P(7, 6), CYAN_HI); c.px(*P(8, 7), CYAN); c.px(*P(7, 8), CYAN_MID)
        c.px(*P(6, 7), CYAN); c.px(*P(3, 3), WHITE)
        # curl
        c.px(*P(10, 8), GOLD_D); c.px(*P(11, 7), GOLD_D); c.px(*P(8, 10), GOLD_D); c.px(*P(7, 11), GOLD_D)
    return c.to_pil()


def panel_inset():
    c = Canvas(16, 16)
    c.rect((0, 0, 15, 15), (12, 9, 28, 255))
    c.rect((1, 1, 14, 14), BG0)
    c.rect((1, 1, 14, 1), (22, 17, 46, 255))
    c.rect((1, 1, 1, 14), (22, 17, 46, 255))
    c.rect((1, 14, 14, 14), (30, 24, 64, 255))
    c.rect((14, 1, 14, 14), (30, 24, 64, 255))
    c.px(0, 0, (0, 0, 0, 0)); c.px(15, 0, (0, 0, 0, 0)); c.px(0, 15, (0, 0, 0, 0)); c.px(15, 15, (0, 0, 0, 0))
    return c.to_pil()


def panel_card():
    c = Canvas(16, 16)
    c.rect((0, 0, 15, 15), (58, 46, 112, 255))
    c.rect((1, 1, 14, 14), (30, 24, 64, 255))
    c.rect((1, 1, 14, 1), (86, 72, 156, 255))
    c.rect((1, 1, 1, 14), (70, 58, 136, 255))
    c.rect((1, 14, 14, 14), (22, 17, 50, 255))
    c.rect((14, 1, 14, 14), (22, 17, 50, 255))
    c.px(0, 0, (0, 0, 0, 0)); c.px(15, 0, (0, 0, 0, 0)); c.px(0, 15, (0, 0, 0, 0)); c.px(15, 15, (0, 0, 0, 0))
    return c.to_pil()


def button(state="normal"):
    c = Canvas(32, 20)
    pal = {
        "normal": (BG3, BG2, BG1, EDGE, EDGE_HI, GOLD_D, (26, 20, 56, 255)),
        "hover": ((66, 54, 128, 255), (46, 36, 94, 255), (34, 26, 76, 255), GOLD, GOLD_HI, GOLD_HI, (40, 30, 88, 255)),
        "pressed": (BG1, BG2, BG3, GOLD_D, GOLD, GOLD_HI, (40, 32, 86, 255)),
        "disabled": ((30, 28, 42, 255), (24, 22, 34, 255), (20, 18, 30, 255), (62, 58, 82, 255), (86, 82, 108, 255), (70, 66, 92, 255), (26, 24, 38, 255)),
    }[state]
    top, mid, low, edge, hi, gold, inner = pal
    c.rect((0, 0, 31, 19), OUT)
    _cut(c, 0, 0, 31, 19, 2)
    _ring(c, 1, 1, 30, 18, edge, 2)
    # top/left light, bottom/right dark
    for x in range(4, 28):
        c.px(x, 1, hi if state in ("hover", "pressed") else edge)
        c.px(x, 18, (16, 12, 34, 255))
    for y in range(4, 16):
        c.px(1, y, hi if state == "hover" else edge)
        c.px(30, y, (16, 12, 34, 255))
    c.rect((3, 3, 28, 16), mid)
    c.rect((3, 3, 28, 6), top)
    c.rect((3, 12, 28, 16), low)
    c.rect((3, 3, 28, 3), inner)
    _cut(c, 2, 2, 29, 17, 1, OUT)
    # corner notches / studs
    for (x, y) in ((3, 3), (28, 3), (3, 16), (28, 16)):
        c.px(x, y, gold)
    _diamond(c, 2, 9, 1, gold, hi if state != "disabled" else gold) if False else None
    if state == "hover":
        c.px(2, 2, GOLD_HI); c.px(29, 2, GOLD_HI); c.px(2, 17, GOLD_HI); c.px(29, 17, GOLD_HI)
        c.line([(6, 2), (25, 2)], GOLD_HI, 1)
    if state == "pressed":
        c.rect((3, 3, 28, 4), (20, 15, 44, 255))
    return c.to_pil()


def slot(selected=False, empty=False):
    c = Canvas(24, 24)
    if selected:
        c.rect((0, 0, 23, 23), GOLD_HI)
        c.rect((1, 1, 22, 22), GOLD)
        c.rect((2, 2, 21, 21), BG0)
        c.rect((3, 3, 20, 20), (20, 30, 56, 255))
        c.rect((3, 3, 20, 3), (34, 54, 96, 255)); c.rect((3, 3, 3, 20), (34, 54, 96, 255))
        for (x, y) in ((0, 0), (23, 0), (0, 23), (23, 23)):
            c.px(x, y, (0, 0, 0, 0))
        c.px(1, 1, WHITE)
    else:
        c.rect((0, 0, 23, 23), (52, 42, 98, 255) if not empty else (34, 28, 64, 255))
        c.rect((1, 1, 22, 22), BG0 if not empty else (13, 11, 28, 255))
        c.line([(2, 2), (21, 2)], (8, 6, 18, 255), 1); c.line([(2, 2), (2, 21)], (8, 6, 18, 255), 1)
        c.line([(2, 21), (21, 21)], (30, 24, 62, 255), 1); c.line([(21, 2), (21, 21)], (30, 24, 62, 255), 1)
        c.rect((3, 3, 20, 20), BG0 if not empty else (16, 13, 34, 255))
        for (x, y) in ((0, 0), (23, 0), (0, 23), (23, 23)):
            c.px(x, y, (0, 0, 0, 0))
        c.px(1, 1, (86, 72, 156, 255))
    return c.to_pil()


def _bar_frame(w, h, x0, x1, y0, y1, accent, icon_fn):
    c = Canvas(w, h)
    c.rect((0, 0, w - 1, h - 1), OUT)
    for (x, y) in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        c.px(x, y, (0, 0, 0, 0))
    c.rect((1, 1, w - 2, h - 2), (54, 44, 106, 255))
    c.line([(2, 1), (w - 3, 1)], EDGE_HI, 1)
    c.line([(1, 2), (1, h - 3)], EDGE, 1)
    c.line([(2, h - 2), (w - 3, h - 2)], (28, 22, 58, 255), 1)
    c.line([(w - 2, 2), (w - 2, h - 3)], (28, 22, 58, 255), 1)
    # window surround (dark)
    c.rect((x0 - 1, y0 - 1, x1 + 1, y1 + 1), (8, 6, 20, 255))
    # window clear
    for yy in range(y0, y1 + 1):
        for xx in range(x0, x1 + 1):
            c.px(xx, yy, (0, 0, 0, 0))
    # window inner frame accent
    c.line([(x0, y0 - 1), (x1, y0 - 1)], accent, 1)
    c.line([(x0, y1 + 1), (x1, y1 + 1)], mix(accent, OUT, 0.55), 1)
    c.px(x0 - 1, y0 - 1, OUT); c.px(x1 + 1, y0 - 1, OUT); c.px(x0 - 1, y1 + 1, OUT); c.px(x1 + 1, y1 + 1, OUT)
    # right end cap diamond
    rc_x = w - 5
    _diamond(c, rc_x, h // 2, 2, accent, WHITE)
    # icon medallion on left
    icon_fn(c)
    return c


def bar_frame_health():
    def icon(c):
        c.rect((0, 0, 11, 11), (20, 15, 42, 255))
        _ring(c, 0, 0, 11, 11, GOLD_D, 2)
        c.px(0, 0, (0, 0, 0, 0)); c.px(11, 0, (0, 0, 0, 0)); c.px(0, 11, (0, 0, 0, 0)); c.px(11, 11, (0, 0, 0, 0))
        c.rect((1, 1, 10, 10), (22, 12, 34, 255))
        # heart
        rows = [".XX.XX.", "XXXXXXX", "XXXXXXX", ".XXXXX.", "..XXX..", "...X..."]
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch == "X":
                    col = CRIM_HI if j <= 1 and i <= 3 else CRIM
                    if j >= 4 or (i == 6 and j >= 2):
                        col = CRIM_D if j >= 4 else CRIM
                    c.px(2 + i, 3 + j, col)
        c.px(3, 4, WHITE); c.px(4, 4, WHITE)
        c.px(9, 2, GOLD_HI)
    c = _bar_frame(84, 14, 15, 80, 4, 9, CRIM_HI, icon)
    return c.to_pil()


def bar_frame_energy():
    def icon(c):
        c.rect((0, 0, 11, 11), (14, 16, 44, 255))
        _ring(c, 0, 0, 11, 11, GOLD_D, 2)
        c.px(0, 0, (0, 0, 0, 0)); c.px(11, 0, (0, 0, 0, 0)); c.px(0, 11, (0, 0, 0, 0)); c.px(11, 11, (0, 0, 0, 0))
        c.rect((1, 1, 10, 10), (10, 22, 46, 255))
        # crystal
        c.poly([(6, 1), (9, 5), (7, 10), (6, 11), (4, 10), (3, 5)], CYAN_MID)
        c.poly([(6, 1), (6, 6), (3, 5)], CYAN_HI); c.poly([(6, 1), (9, 5), (6, 6)], CYAN)
        c.poly([(6, 11), (9, 5), (6, 6)], FX["CYAN0"])
        c.px(6, 2, WHITE); c.px(6, 3, WHITE); c.px(5, 7, CYAN_HI)
    c = _bar_frame(84, 14, 15, 80, 4, 9, CYAN_HI, icon)
    return c.to_pil()


def boss_bar_frame():
    c = Canvas(176, 24)
    # decorative wings left/right
    for sx, ox in ((1, 0), (-1, 175)):
        for k in range(5):
            for j in range(k + 1):
                c.px(ox + sx * (2 + j), 6 + k, GOLD_D if k > 1 else GOLD)
                c.px(ox + sx * (2 + j), 17 - k, GOLD_DD if k > 1 else GOLD_D)
        c.px(ox + sx * 1, 11, GOLD_HI); c.px(ox + sx * 1, 12, GOLD_HI)
        c.px(ox + sx * 7, 11, CRIM_HI); c.px(ox + sx * 7, 12, CRIM)
        c.px(ox + sx * 8, 7, GOLD); c.px(ox + sx * 8, 16, GOLD_D)
    # main bar body
    c.rect((8, 5, 167, 18), OUT)
    c.rect((9, 6, 166, 17), GOLD_DD)
    c.line([(11, 6), (164, 6)], GOLD_D, 1)
    c.line([(9, 8), (9, 16)], GOLD_D, 1)
    c.line([(166, 8), (166, 16)], GOLD_DD, 1)
    c.line([(11, 17), (164, 17)], GOLD_DD, 1)
    c.rect((11, 8, 164, 15), (8, 6, 20, 255))
    # clear window
    for y in range(9, 15):
        for x in range(12, 164):
            c.px(x, y, (0, 0, 0, 0))
    c.line([(12, 8), (163, 8)], (40, 20, 44, 255), 1)
    c.line([(12, 15), (163, 15)], (40, 20, 44, 255), 1)
    # center crest gem top
    _diamond(c, 88, 4, 3, GOLD, GOLD_HI)
    _diamond(c, 88, 4, 1, CRIM, CRIM_HI)
    _diamond(c, 87, 19, 2, GOLD_D, GOLD)
    _diamond(c, 88, 19, 1, CRIM_D, CRIM)
    # remove transparent corners
    for (x, y) in ((0, 0), (175, 0), (0, 23), (175, 23)):
        c.px(x, y, (0, 0, 0, 0))
    return c.to_pil()


def bar_fill(kind="hp"):
    c = Canvas(8, 8)
    if kind == "hp":
        rows = [CRIM_HI, CRIM, CRIM, CRIM, CRIM, CRIM_D, CRIM_D, (90, 21, 40, 255)]
        for y, col in enumerate(rows):
            c.line([(0, y), (7, y)], col, 1)
        c.rect((0, 1, 7, 1), with_alpha(CRIM_HI, 190))
    elif kind == "energy":
        rows = [CYAN_HI, CYAN, CYAN, CYAN, CYAN_MID, CYAN_MID, FX["CYAN0"], FX["CYAN0"]]
        for y, col in enumerate(rows):
            c.line([(0, y), (7, y)], col, 1)
        c.line([(0, 2), (7, 2)], with_alpha(GLASS4, 150), 1)
    elif kind == "boss":
        rows = [CRIM_HI, CRIM, CRIM, CRIM, CRIM_D, CRIM_D, CRIM_DD, (54, 10, 30, 255)]
        for y, col in enumerate(rows):
            c.line([(0, y), (7, y)], col, 1)
        c.line([(0, 1), (7, 1)], with_alpha(GOLD_HI, 140), 1)
    else:  # cooldown / ghost
        for y in range(8):
            c.line([(0, y), (7, y)], (70, 76, 116, 255) if y < 3 else (44, 48, 82, 255), 1)
    return c.to_pil()


# ---------------------------------------------------------------------------
# ability icons (24x24) + locked overlay
# ---------------------------------------------------------------------------
def _ability_tile(bg_top, bg_bot, edge, edge_hi):
    c = Canvas(24, 24)
    c.rect((0, 0, 23, 23), OUT)
    _cut(c, 0, 0, 23, 23, 2)
    _ring(c, 1, 1, 22, 22, edge, 2)
    _cut(c, 1, 1, 22, 22, 2, edge)
    for x in range(4, 20):
        c.px(x, 1, edge_hi); c.px(x, 2, edge_hi)
    for y in range(4, 20):
        c.px(1, y, edge_hi); c.px(2, y, edge_hi)
    c.rect((3, 3, 20, 20), bg_bot)
    c.rect((3, 3, 20, 11), bg_top)
    c.rect((3, 3, 20, 4), mix(bg_top, edge_hi, 0.35))
    return c


def _icon_freeze():
    c = _ability_tile((26, 56, 96, 255), (14, 30, 62, 255), ICE2, ICE4)
    cx = cy = 12.0
    # faint hexagon ring
    for k in range(6):
        a0 = math.radians(k * 60 + 30); a1 = math.radians((k + 1) * 60 + 30)
        c.line([(cx + math.cos(a0) * 8.2, cy + math.sin(a0) * 8.2), (cx + math.cos(a1) * 8.2, cy + math.sin(a1) * 8.2)], _a(ICE2, 170), 1)
        c.px(cx + math.cos(a0) * 8.2, cy + math.sin(a0) * 8.2, ICE4)
    # 6 snowflake arms
    for k in range(6):
        a = math.radians(k * 60 - 90)
        dx, dy = math.cos(a), math.sin(a)
        c.line([(cx + dx * 1.5, cy + dy * 1.5), (cx + dx * 7.4, cy + dy * 7.4)], ICE4, 1)
        c.line([(cx + dx * 2.6, cy + dy * 2.6), (cx + dx * 7.0, cy + dy * 7.0)], ICE5, 1)
        for dist, ln in ((3.6, 2.2), (5.4, 1.7)):
            bx, by = cx + dx * dist, cy + dy * dist
            for s in (-1, 1):
                a2 = a + s * math.radians(55)
                c.line([(bx, by), (bx + math.cos(a2) * ln, by + math.sin(a2) * ln)], ICE4, 1)
        c.px(cx + dx * 7.6, cy + dy * 7.6, WHITE)
    # core
    c.rect((11, 11, 12, 12), WHITE); c.px(11, 10, ICE5); c.px(12, 13, ICE3); c.px(10, 12, ICE5); c.px(13, 11, ICE5)
    c.px(7, 6, ICE5); c.px(17, 17, ICE4)
    return c


def _icon_rewind():
    c = _ability_tile((48, 34, 104, 255), (22, 16, 54, 255), VIO_MID, VIO_HI)
    cx = cy = 12.0
    # counter-clockwise arc with arrow head (gap at top-right)
    box = (4, 4, 19, 19)
    c.arc(box, 250, 560, VIO_MID, 3)
    c.arc(box, 250, 520, VIO_HI, 2)
    c.arc((4, 4, 19, 19), 270, 420, WHITE, 1)
    # arrow head at 250 deg (upper-left, pointing ccw/down-left)
    ax, ay = cx + math.cos(math.radians(250)) * 7.5, cy + math.sin(math.radians(250)) * 7.5
    c.poly([(ax - 3, ay - 1), (ax + 2, ay - 3), (ax + 1, ay + 3)], VIO_HI)
    c.px(ax - 2, ay - 1, WHITE)
    # tail ticks at right gap
    c.px(18, 7, GOLD_HI); c.px(19, 8, GOLD); c.px(20, 10, GOLD); c.px(20, 12, GOLD_D)
    # hourglass centre
    c.rect((8, 6, 15, 7), GOLD); c.px(8, 6, GOLD_HI); c.px(9, 6, GOLD_HI)
    c.rect((8, 16, 15, 17), GOLD); c.px(8, 17, GOLD_D); c.px(15, 17, GOLD_D)
    c.line([(9, 8), (11, 11), (9, 15)], VIO_HI, 1); c.line([(14, 8), (12, 11), (14, 15)], VIO, 1)
    c.px(11, 9, VIO_HI); c.px(12, 9, VIO); c.px(11, 10, VIO); c.px(12, 10, VIO_HI)
    c.line([(12, 12), (12, 14)], GOLD_HI, 1)
    c.px(11, 15, GOLD_HI); c.px(12, 15, GOLD_HI); c.px(12, 14, GOLD)
    return c


def _icon_break():
    c = _ability_tile((72, 28, 44, 255), (32, 14, 34, 255), D["LAVA2"], D["LAVA4"])
    glow(c, 12, 12, 9, D["LAVA1"], 0.35, 3, seed=3)
    # left half of golden diamond, pulled left
    c.poly([(9, 3), (3, 12), (9, 21), (8, 16), (10, 13), (7, 11), (10, 8)], GOLD)
    c.poly([(9, 3), (10, 8), (7, 11), (10, 13), (8, 16)], GOLD_HI)
    c.poly([(3, 12), (7, 13), (9, 21), (8, 16), (6, 13)], GOLD_D)
    c.line([(9, 3), (4, 11)], GOLD_HI, 1)
    # right half, magenta/cyan shard pushed right
    c.poly([(15, 3), (21, 12), (15, 21), (16, 16), (14, 13), (17, 11), (14, 8)], MAG)
    c.poly([(15, 3), (14, 8), (17, 11), (14, 13), (16, 16)], MAG_HI)
    c.poly([(21, 12), (17, 13), (15, 21), (16, 16), (18, 13)], CYAN)
    c.line([(15, 3), (20, 11)], MAG_HI, 1)
    # burst crack between halves
    crack = [(12, 1), (10, 5), (14, 8), (11, 12), (14, 15), (10, 18), (12, 22)]
    c.line(crack, WHITE, 1)
    c.px(12, 1, CYAN_HI); c.px(10, 5, CYAN_HI); c.px(14, 8, WHITE); c.px(11, 12, GOLD_HI)
    c.px(14, 15, WHITE); c.px(10, 18, MAG_HI); c.px(12, 22, CYAN_HI)
    # shock ticks
    c.px(2, 8, GOLD_HI); c.px(1, 12, GOLD); c.px(2, 16, GOLD_HI)
    c.px(21, 8, MAG_HI); c.px(22, 12, CYAN_HI); c.px(21, 16, MAG_HI)
    return c


def _icon_shift():
    c = _ability_tile((56, 22, 74, 255), (22, 14, 50, 255), MAG_MID, MAG_HI)
    # ghost chevron (cyan) behind
    c.line([(7, 5), (14, 12), (7, 19)], CYAN_MID, 3)
    c.line([(6, 5), (12, 11)], CYAN, 1)
    c.px(14, 12, CYAN_HI); c.px(13, 11, CYAN_HI); c.px(13, 13, CYAN_HI)
    # main chevron (magenta) front
    c.line([(11, 5), (18, 12), (11, 19)], MAG_MID, 3)
    c.line([(11, 5), (17, 11)], MAG, 1)
    c.line([(11, 6), (16, 11)], MAG_HI, 1)
    c.px(18, 12, WHITE); c.px(17, 11, MAG_HI); c.px(17, 13, MAG_HI)
    # phase dashes trailing left
    c.line([(3, 8), (5, 8)], CYAN_HI, 1); c.line([(2, 12), (5, 12)], WHITE, 1); c.line([(3, 16), (5, 16)], MAG_HI, 1)
    c.px(4, 6, CYAN_HI); c.px(12, 3, MAG_HI); c.px(13, 21, CYAN_HI)
    return c


def _lock_glyph(c: Canvas, x: int, y: int, col=GOLD_HI, dark=GOLD_DD) -> None:
    # 8x9 padlock with top-left at (x, y)
    c.rect((x + 1, y, x + 5, y + 4), col)
    c.rect((x + 2, y + 1, x + 4, y + 4), (26, 22, 44, 255))
    c.rect((x, y + 4, x + 6, y + 8), col)
    c.line([(x, y + 4), (x + 6, y + 4)], WHITE, 1)
    c.line([(x, y + 8), (x + 6, y + 8)], dark, 1)
    c.px(x + 3, y + 5, dark); c.px(x + 3, y + 6, dark); c.px(x + 3, y + 7, dark)
    c.px(x + 2, y + 6, dark); c.px(x + 4, y + 6, dark)


def _locked_variant(icon: Canvas) -> Canvas:
    arr = icon.arr().astype(np.float32)
    lum = arr[..., 0] * 0.3 + arr[..., 1] * 0.59 + arr[..., 2] * 0.11
    m = arr[..., 3] > 0
    for i in range(3):
        arr[..., i] = np.where(m, lum * 0.42 + 12, arr[..., i])
    arr[..., 3] = np.where(m, np.minimum(255, arr[..., 3] * 0.92), arr[..., 3])
    c = Canvas(24, 24)
    c.set_arr(np.clip(arr, 0, 255).astype(np.uint8))
    # darken bottom-right corner plaque + lock
    c.rect((12, 12, 23, 23), OUT)
    _cut(c, 12, 12, 23, 23, 1)
    c.rect((13, 13, 22, 22), (44, 38, 74, 255))
    c.line([(14, 13), (21, 13)], (86, 78, 128, 255), 1)
    _lock_glyph(c, 15, 14, (160, 156, 190, 255), (84, 80, 116, 255))
    return c


# ---------------------------------------------------------------------------
# 16x16 HUD / menu icons
# ---------------------------------------------------------------------------
def _ic_heart():
    c = Canvas(16, 16)
    c.poly([(2, 5), (4, 2), (7, 3), (8, 5), (9, 3), (12, 2), (14, 5), (13, 9), (8, 14), (3, 9)], CRIM)
    c.poly([(3, 5), (4, 3), (7, 4), (5, 7), (4, 8)], CRIM_HI)
    c.line([(3, 9), (8, 13), (13, 9)], CRIM_D, 1)
    c.line([(8, 13), (13, 9), (13, 7)], CRIM_D, 1)
    c.px(4, 4, WHITE); c.px(5, 4, WHITE); c.px(4, 5, CRIM_HI)
    c.px(11, 5, CRIM_HI); c.px(11, 6, CRIM_HI)
    return c.outline(OUT).to_pil()


def _ic_crystal():
    c = Canvas(16, 16)
    c.poly([(8, 1), (13, 6), (11, 13), (8, 15), (5, 13), (3, 6)], CYAN_MID)
    c.poly([(8, 1), (8, 7), (3, 6)], CYAN_HI); c.poly([(8, 1), (13, 6), (8, 7)], CYAN)
    c.poly([(8, 7), (13, 6), (11, 13), (8, 15)], CYAN_MID); c.poly([(8, 11), (8, 15), (5, 13)], FX["CYAN0"])
    c.line([(8, 1), (8, 7)], WHITE, 1); c.line([(3, 6), (8, 7), (13, 6)], CYAN_HI, 1)
    c.px(6, 9, CYAN_HI); c.px(10, 9, CYAN_HI); c.px(6, 10, CYAN)
    return c.outline(OUT).to_pil()


def _ic_coin():
    c = Canvas(16, 16)
    c.ellipse((2, 2, 13, 13), GOLD_D); c.ellipse((3, 3, 12, 12), GOLD)
    c.arc((3, 3, 12, 12), 190, 290, GOLD_HI, 1); c.px(5, 4, WHITE)
    c.rect((7, 5, 8, 10), GOLD_D); c.px(7, 5, GOLD_HI); c.px(8, 6, GOLD_HI); c.px(7, 8, GOLD_HI); c.px(8, 9, GOLD_HI)
    return c.outline(OUT).to_pil()


def _ic_key():
    c = Canvas(16, 16)
    c.ellipse((1, 2, 9, 10), GOLD); c.ellipse((3, 4, 7, 8), (0, 0, 0, 0))
    c.arc((1, 2, 9, 10), 190, 280, GOLD_HI, 1)
    c.line([(8, 9), (13, 14)], GOLD, 2); c.line([(9, 9), (12, 12)], GOLD_HI, 1)
    c.rect((11, 13, 14, 14), GOLD_D); c.px(13, 11, GOLD); c.px(13, 12, GOLD)
    return c.outline(OUT).to_pil()


def _ic_potion():
    c = Canvas(16, 16)
    c.ellipse((2, 6, 13, 14), (86, 116, 164, 255)); c.ellipse((3, 7, 12, 13), (150, 190, 225, 255))
    c.ellipse((4, 9, 11, 12), CRIM); c.ellipse((4, 10, 11, 13), CRIM_D)
    c.px(5, 9, CRIM_HI); c.px(6, 9, CRIM_HI); c.px(4, 8, WHITE)
    c.rect((6, 3, 9, 7), (86, 116, 164, 255)); c.px(7, 4, (222, 240, 255, 255)); c.rect((6, 2, 9, 3), (222, 240, 255, 255))
    c.rect((6, 0, 9, 1), (178, 126, 74, 255))
    return c.outline(OUT).to_pil()


def _ic_fragment():
    c = Canvas(16, 16)
    c.poly([(8, 2), (12, 7), (9, 13), (5, 11), (4, 6)], MAG_MID)
    c.poly([(8, 2), (12, 7), (8, 8)], MAG); c.poly([(8, 2), (8, 8), (4, 6)], CYAN)
    c.line([(8, 2), (8, 8)], CYAN_HI, 1); c.line([(8, 8), (9, 13)], VIO_HI, 1); c.px(8, 3, WHITE)
    c.px(13, 4, GOLD_HI); c.px(2, 10, GOLD_HI)
    return c.outline(OUT).to_pil()


def _ic_sword():
    c = Canvas(16, 16)
    c.poly([(4, 10), (11, 3), (14, 1), (13, 4), (6, 12)], (144, 162, 194, 255))
    c.line([(5, 10), (12, 3)], WHITE, 1); c.px(13, 2, WHITE)
    c.line([(2, 9), (7, 14)], GOLD, 2); c.line([(2, 9), (4, 11)], GOLD_HI, 1)
    c.line([(4, 12), (2, 14)], (110, 78, 60, 255), 1); c.px(6, 11, CYAN_HI)
    return c.outline(OUT).to_pil()


def _ic_armor():
    c = Canvas(16, 16)
    c.poly([(3, 2), (6, 3), (8, 5), (10, 3), (13, 2), (14, 6), (12, 9), (12, 13), (8, 14), (4, 13), (4, 9), (2, 6)], (84, 98, 134, 255))
    c.poly([(4, 3), (7, 4), (8, 6), (8, 13), (5, 12), (5, 9), (3, 6)], (144, 162, 194, 255))
    c.poly([(5, 4), (7, 5), (7, 7), (5, 7)], (206, 220, 240, 255))
    c.line([(4, 9), (12, 9)], GOLD, 1); c.px(8, 5, GOLD_HI)
    return c.outline(OUT).to_pil()


def _ic_relic():
    c = Canvas(16, 16)
    c.poly([(1, 8), (4, 4), (8, 3), (12, 4), (15, 8), (12, 12), (8, 13), (4, 12)], VIO_DK)
    c.poly([(2, 8), (4, 5), (8, 4), (12, 5), (14, 8), (12, 11), (8, 12), (4, 11)], (228, 232, 250, 255))
    c.ellipse((5, 5, 10, 11), VIO); c.ellipse((6, 6, 9, 10), VIO_HI)
    c.rect((7, 6, 8, 9), (30, 20, 70, 255)); c.px(6, 6, WHITE); c.px(9, 9, CYAN_HI)
    c.px(13, 4, GOLD_HI)
    return c.outline(OUT).to_pil()


def _ic_scroll():
    c = Canvas(16, 16)
    c.rect((3, 3, 12, 12), (226, 208, 170, 255)); c.rect((4, 4, 11, 11), (244, 232, 200, 255))
    c.rect((2, 2, 13, 3), GOLD); c.rect((2, 12, 13, 13), GOLD_D)
    c.px(2, 2, GOLD_HI); c.px(13, 3, GOLD_D); c.px(2, 13, GOLD_D); c.px(13, 12, GOLD_D)
    for y in (5, 7, 9):
        c.line([(5, y), (10, y)], (120, 96, 84, 255), 1)
    c.line([(5, 9), (8, 9)], (120, 96, 84, 255), 1)
    c.rect((9, 8, 10, 10), CRIM); c.px(10, 11, CRIM_D)
    return c.outline(OUT).to_pil()


def _ic_map():
    c = Canvas(16, 16)
    c.poly([(1, 4), (5, 2), (10, 4), (14, 2), (14, 12), (10, 14), (5, 12), (1, 14)], (222, 208, 176, 255))
    c.poly([(5, 2), (10, 4), (10, 14), (5, 12)], (244, 232, 200, 255))
    c.line([(5, 2), (5, 12)], (150, 128, 104, 255), 1); c.line([(10, 4), (10, 14)], (150, 128, 104, 255), 1)
    c.line([(3, 7), (4, 6), (4, 10)], (138, 96, 80, 255), 1); c.line([(7, 6), (8, 8), (7, 10)], (108, 84, 120, 255), 1)
    c.px(11, 7, CRIM); c.px(12, 6, GOLD_D); c.px(12, 9, CRIM)
    return c.outline(OUT).to_pil()


def _ic_gear():
    c = Canvas(16, 16)
    c.ellipse((3, 3, 12, 12), (150, 156, 190, 255))
    for (x0, y0, x1, y1) in ((6, 0, 9, 2), (6, 13, 9, 15), (0, 6, 2, 9), (13, 6, 15, 9)):
        c.rect((x0, y0, x1, y1), (150, 156, 190, 255))
    c.rect((2, 4, 3, 5), (150, 156, 190, 255)); c.rect((12, 10, 13, 11), (150, 156, 190, 255))
    c.rect((12, 4, 13, 5), (150, 156, 190, 255)); c.rect((2, 10, 3, 11), (150, 156, 190, 255))
    c.ellipse((4, 4, 11, 11), (206, 212, 236, 255))
    c.ellipse((6, 6, 9, 9), BG1)
    c.arc((4, 4, 11, 11), 190, 280, WHITE, 1)
    return c.outline(OUT).to_pil()


def _ic_clock():
    c = Canvas(16, 16)
    c.ellipse((1, 1, 14, 14), GOLD_D); c.ellipse((2, 2, 13, 13), GOLD_HI); c.ellipse((3, 3, 12, 12), (26, 22, 56, 255))
    c.px(8, 2, GOLD_D); c.px(13, 8, GOLD_D); c.px(8, 13, GOLD_D); c.px(2, 8, GOLD_D)
    c.line([(7, 4), (7, 8), (10, 9)], CYAN_HI, 1); c.px(7, 8, WHITE); c.px(8, 8, WHITE)
    c.px(4, 4, CYAN); c.px(11, 4, CYAN); c.px(4, 11, CYAN); c.px(11, 11, CYAN)
    return c.outline(OUT).to_pil()


def _ic_skull():
    c = Canvas(16, 16)
    c.ellipse((3, 2, 12, 11), (226, 226, 240, 255)); c.rect((5, 9, 10, 13), (226, 226, 240, 255))
    c.rect((4, 6, 6, 8), (22, 16, 40, 255)); c.rect((9, 6, 11, 8), (22, 16, 40, 255))
    c.px(5, 6, CYAN_HI); c.px(10, 6, CYAN_HI)
    c.px(7, 9, (22, 16, 40, 255)); c.px(8, 9, (22, 16, 40, 255))
    c.line([(6, 11), (6, 13)], (120, 116, 150, 255), 1); c.line([(9, 11), (9, 13)], (120, 116, 150, 255), 1)
    c.px(5, 3, WHITE); c.px(6, 3, WHITE)
    return c.outline(OUT).to_pil()


def _ic_hourglass():
    c = Canvas(16, 16)
    c.rect((3, 1, 12, 2), GOLD); c.rect((3, 13, 12, 14), GOLD)
    c.line([(3, 1), (12, 1)], GOLD_HI, 1); c.line([(3, 14), (12, 14)], GOLD_D, 1)
    c.poly([(4, 3), (11, 3), (8, 7), (7, 8), (8, 8), (11, 12), (4, 12), (7, 8), (8, 7)], (38, 56, 110, 255))
    c.line([(4, 3), (7, 8)], (150, 190, 230, 255), 1); c.line([(11, 3), (8, 8)], (90, 120, 180, 255), 1)
    c.line([(4, 12), (7, 8)], (150, 190, 230, 255), 1); c.line([(11, 12), (8, 8)], (90, 120, 180, 255), 1)
    c.poly([(5, 4), (10, 4), (8, 6), (7, 6)], CYAN); c.px(6, 4, CYAN_HI)
    c.line([(7, 7), (7, 10)], CYAN_HI, 1); c.poly([(7, 8), (9, 8), (10, 11), (5, 11)], CYAN_MID)
    c.line([(6, 11), (9, 11)], CYAN_HI, 1); c.px(7, 9, CYAN_HI)
    return c.outline(OUT).to_pil()


def _ic_lock():
    c = Canvas(16, 16)
    c.rect((4, 2, 11, 8), GOLD)
    c.rect((6, 4, 9, 8), (0, 0, 0, 0))
    c.arc((4, 2, 11, 9), 180, 360, GOLD, 2)
    c.arc((5, 3, 10, 9), 180, 360, GOLD_HI, 1)
    c.rect((2, 7, 13, 14), GOLD_D); c.rect((3, 8, 12, 13), GOLD)
    c.line([(3, 8), (12, 8)], GOLD_HI, 1)
    c.rect((7, 10, 8, 12), (40, 28, 24, 255)); c.px(7, 10, (40, 28, 24, 255)); c.px(8, 12, GOLD_D)
    return c.outline(OUT).to_pil()


def _ic_star():
    c = Canvas(16, 16)
    star4(c, 8, 8, 6, GOLD_HI, GOLD)
    c.px(8, 8, WHITE); c.px(7, 8, WHITE)
    return c.outline(OUT).to_pil()


def hud_icons():
    fns = {
        "ic_heart": _ic_heart, "ic_crystal": _ic_crystal, "ic_coin": _ic_coin, "ic_key": _ic_key,
        "ic_potion": _ic_potion, "ic_fragment": _ic_fragment, "ic_sword": _ic_sword, "ic_armor": _ic_armor,
        "ic_relic": _ic_relic, "ic_scroll": _ic_scroll, "ic_map": _ic_map, "ic_gear": _ic_gear,
        "ic_clock": _ic_clock, "ic_skull": _ic_skull, "ic_hourglass": _ic_hourglass, "ic_lock": _ic_lock,
        "ic_star": _ic_star,
    }
    return {k: fn() for k, fn in fns.items()}


# ---------------------------------------------------------------------------
# LOGO (240x96)
# ---------------------------------------------------------------------------
def _dilate(m: np.ndarray) -> np.ndarray:
    out = m.copy()
    out[1:, :] |= m[:-1, :]; out[:-1, :] |= m[1:, :]
    out[:, 1:] |= m[:, :-1]; out[:, :-1] |= m[:, 1:]
    return out


def _text_mask(text: str, scale: int, gap: int = 1) -> np.ndarray:
    glyphs = []
    for ch in text:
        rows = PF._parse(PF.GLYPHS[ch])
        if not rows:
            rows = ["000", "000", "000", "000", "000", "000", "000"]
        m = np.zeros((len(rows), len(rows[0])), dtype=bool)
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c == "1":
                    m[j, i] = True
        glyphs.append(m)
    H = max(g.shape[0] for g in glyphs)
    W = sum(g.shape[1] for g in glyphs) + gap * max(0, len(glyphs) - 1)
    full = np.zeros((H, W), dtype=bool)
    x = 0
    for g in glyphs:
        gh, gw = g.shape
        full[H - gh:H, x:x + gw] = g
        x += gw + gap
    if scale > 1:
        full = np.repeat(np.repeat(full, scale, axis=0), scale, axis=1)
    return full


def _line_mask(shape, pts):
    m = np.zeros(shape, dtype=bool)
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for i in range(n + 1):
            t = i / max(1, n)
            x = int(round(x0 + (x1 - x0) * t)); y = int(round(y0 + (y1 - y0) * t))
            if 0 <= y < shape[0] and 0 <= x < shape[1]:
                m[y, x] = True
    return m


def _fill_gradient(mask, bands, y0, y1, top_hi, bot_dark):
    """bands: list of ((r,g,b), n_rows) covering y1-y0 rows; returns float array (H,W,3) + alpha mask."""
    H, W = mask.shape
    rgb = np.zeros((H, W, 3), dtype=np.float32)
    ys = np.where(mask)[0]
    if len(ys) == 0:
        return rgb
    span = y1 - y0
    table = []
    for col, n in bands:
        table.extend([col] * n)
    table = table[:span] + [bands[-1][0]] * max(0, span - len(table))
    for y in range(H):
        ly = min(max(y - y0, 0), span - 1)
        rgb[y, :, :] = table[ly]
    # bevels
    up = np.zeros_like(mask); up[1:, :] = mask[:-1, :]
    dn = np.zeros_like(mask); dn[:-1, :] = mask[1:, :]
    lf = np.zeros_like(mask); lf[:, 1:] = mask[:, :-1]
    rt = np.zeros_like(mask); rt[:, :-1] = mask[:, 1:]
    # local top: is the topmost row of this glyph column? treat any pixel with empty above as highlight
    top_edge = mask & ~up
    bot_edge = mask & ~dn
    left_edge = mask & ~lf
    right_edge = mask & ~rt
    rgb[bot_edge] *= bot_dark
    rgb[right_edge] *= 0.84
    rgb[left_edge] = rgb[left_edge] * 1.08 + 10
    rgb[top_edge] = np.array(top_hi, dtype=np.float32)
    return np.clip(rgb, 0, 255)


def _hourglass_art(w=26, h=42) -> Canvas:
    c = Canvas(26, 42)
    glass_d = (18, 28, 66, 255); glass_m = (32, 52, 110, 255); glass_l = (66, 96, 164, 255)
    rim_l = (196, 220, 250, 255); rim_d = (106, 136, 194, 255)
    if w == 26 and h == 42:
        c.poly([(4, 4), (21, 4), (15, 19), (14, 20), (11, 20), (10, 19)], glass_m)
        c.poly([(11, 22), (14, 22), (15, 23), (21, 38), (4, 38), (10, 23)], glass_m)
        c.poly([(4, 4), (8, 4), (12, 19), (10, 19)], glass_l)
        c.poly([(4, 38), (8, 38), (11, 23), (10, 23)], glass_l)
        c.poly([(18, 4), (21, 4), (15, 19), (13, 19)], glass_d)
        c.poly([(18, 38), (21, 38), (15, 23), (13, 23)], glass_d)
        # sand, top bulb
        c.poly([(7, 8), (18, 8), (14, 16), (12, 16), (11, 16)], CYAN)
        c.line([(8, 8), (17, 8)], CYAN_HI, 1)
        c.line([(9, 9), (11, 12)], WHITE, 1); c.px(12, 13, CYAN_HI); c.px(10, 11, CYAN_HI)
        c.line([(14, 10), (13, 13)], FX["CYAN0"], 1)
        # falling stream
        c.line([(12, 15), (12, 28)], CYAN_HI, 1); c.line([(13, 16), (13, 28)], CYAN, 1)
        c.px(12, 18, WHITE); c.px(13, 22, CYAN_HI); c.px(12, 26, WHITE); c.px(13, 20, CYAN_HI)
        # pile bottom
        for y in range(29, 38):
            half = int(round((y - 28) * 0.72)) + 1
            c.line([(12 - half, y), (12 + half, y)], CYAN, 1)
            c.line([(12 - half, y), (12 - half + max(1, half // 2), y)], CYAN_HI, 1)
            c.px(12 + half, y, FX["CYAN0"]); c.px(12 - half - 1, y, FX["CYAN0"])
        c.line([(4, 37), (20, 37)], FX["CYAN0"], 1)
        c.px(10, 34, WHITE); c.px(9, 35, CYAN_HI); c.px(14, 36, CYAN_HI); c.px(15, 35, CYAN)
        # glass outlines
        c.line([(4, 4), (10, 19)], rim_l, 1); c.line([(21, 4), (15, 19)], rim_d, 1)
        c.line([(4, 38), (10, 23)], rim_l, 1); c.line([(21, 38), (15, 23)], rim_d, 1)
        c.px(3, 3, rim_l); c.px(22, 3, rim_d)
        # caps
        c.rect((0, 0, 25, 3), GOLD); c.line([(0, 0), (25, 0)], GOLD_HI, 1); c.line([(0, 3), (25, 3)], GOLD_D, 1)
        c.line([(0, 2), (25, 2)], GOLD_D, 1)
        c.rect((0, 38, 25, 41), GOLD); c.line([(0, 38), (25, 38)], GOLD_HI, 1); c.line([(0, 41), (25, 41)], GOLD_D, 1)
        c.line([(0, 40), (25, 40)], GOLD_D, 1)
        # cap studs
        for x in (2, 5, 19, 23):
            c.px(x, 1, GOLD_DD); c.px(x, 39, GOLD_DD)
        c.px(1, 0, WHITE); c.px(2, 0, GOLD_HI); c.px(1, 38, WHITE)
        # jewels & side finials
        c.rect((11, 1, 14, 2), CYAN_MID); c.px(12, 1, WHITE); c.px(13, 1, CYAN_HI); c.px(12, 2, CYAN_HI)
        c.rect((11, 39, 14, 40), CYAN_MID); c.px(12, 39, CYAN_HI); c.px(12, 40, FX["CYAN0"])
        for (fx, fy) in ((0, 8), (25, 8), (0, 33), (25, 33)):
            c.px(fx, fy, GOLD); c.px(fx, fy + 1, GOLD_D)
        # fracture crack on top glass
        c.line([(6, 6), (8, 9), (7, 11), (10, 13)], (16, 14, 40, 255), 1)
        c.px(6, 6, WHITE); c.px(9, 10, rim_l)
    return c


def logo():
    W, H = 240, 96
    # --- masks
    m_f = _text_mask("FRACTURED", 4, gap=1)
    fh, fw = m_f.shape
    fx0, fy0 = (W - fw) // 2, 5
    mask_f = np.zeros((H, W), dtype=bool); mask_f[fy0:fy0 + fh, fx0:fx0 + fw] = m_f
    # TIME: T + [hourglass] + M + E, scale 6
    m_t = _text_mask("T", 6, gap=1); m_m = _text_mask("M", 6, gap=1); m_e = _text_mask("E", 6, gap=1)
    gap6 = 6; hg_w = 26; ty0 = 37; th = 42
    tw = m_t.shape[1] + gap6 + hg_w + gap6 + m_m.shape[1] + gap6 + m_e.shape[1]
    tx0 = (W - tw) // 2
    mask_t = np.zeros((H, W), dtype=bool)
    x = tx0
    mask_t[ty0:ty0 + th, x:x + m_t.shape[1]] = m_t; x += m_t.shape[1] + gap6
    hg_x = x; x += hg_w + gap6
    mask_t[ty0:ty0 + th, x:x + m_m.shape[1]] = m_m; x += m_m.shape[1] + gap6
    mask_t[ty0:ty0 + th, x:x + m_e.shape[1]] = m_e
    # hourglass RGBA
    hgc = _hourglass_art(26, 42)
    hg_rgba = hgc.arr()
    hg_mask = hg_rgba[..., 3] > 128

    # --- fills
    bands_f = [((250, 252, 255), 3), ((222, 230, 250), 4), ((188, 198, 236), 5), ((150, 162, 214), 5),
               ((112, 124, 184), 5), ((82, 92, 154), 4), ((60, 66, 122), 2)]
    rgb_f = _fill_gradient(mask_f, bands_f, fy0, fy0 + 28, (255, 255, 255), 0.5)
    bands_t = [((255, 252, 228), 4), ((255, 238, 164), 5), ((255, 214, 108), 6), ((250, 180, 80), 7),
               ((228, 142, 74), 7), ((186, 102, 74), 7), ((138, 70, 80), 6)]
    rgb_t = _fill_gradient(mask_t, bands_t, ty0, ty0 + 42, (255, 253, 236), 0.48)

    # --- cracks on FRACTURED
    crack = np.zeros((H, W), dtype=bool)
    crack |= _line_mask((H, W), [(62, 3), (68, 12), (64, 20), (72, 26), (70, 34)])
    crack |= _line_mask((H, W), [(68, 12), (78, 15), (82, 12)])
    crack |= _line_mask((H, W), [(64, 20), (57, 23), (54, 29)])
    crack |= _line_mask((H, W), [(128, 3), (134, 10), (131, 17), (139, 22), (136, 30), (142, 34)])
    crack |= _line_mask((H, W), [(134, 10), (143, 8), (149, 4)])
    crack |= _line_mask((H, W), [(131, 17), (122, 20), (119, 25)])
    crack |= _line_mask((H, W), [(176, 4), (180, 12), (177, 20), (184, 27), (182, 34)])
    crack |= _line_mask((H, W), [(180, 12), (190, 14), (195, 10)])
    crack |= _line_mask((H, W), [(28, 4), (32, 10), (29, 17), (35, 23), (33, 30)])
    for msk, rgb in ((mask_f, rgb_f),):
        cc = crack & msk
        hl = np.zeros_like(cc); hl[1:, :] = cc[:-1, :]
        hl = hl & msk & ~cc
        # right side highlight too
        hr = np.zeros_like(cc); hr[:, :-1] = cc[:, 1:]
        hr = hr & msk & ~cc
        rgb[hl] = np.array(CYAN_HI[:3], dtype=np.float32) * 0.92
        rgb[hr] = rgb[hr] * 0.6 + np.array((10, 8, 26), dtype=np.float32) * 0.4
        rgb[cc] = (16, 12, 36)
    # cracks on TIME (smaller: through T stem top and E)
    crack_t = np.zeros((H, W), dtype=bool)
    crack_t |= _line_mask((H, W), [(tx0 + 30 + 12, 36), (tx0 + 30 + 9, 46), (tx0 + 30 + 14, 52), (tx0 + 30 + 10, 60), (tx0 + 30 + 13, 66)])
    crack_t |= _line_mask((H, W), [(tx0 + 30 + 9, 46), (tx0 + 30 + 3, 50)])
    ct = crack_t & mask_t
    hl = np.zeros_like(ct); hl[1:, :] = ct[:-1, :]
    hl = hl & mask_t & ~ct
    rgb_t[hl] = np.array(CYAN_HI[:3], dtype=np.float32)
    rgb_t[ct] = (26, 14, 44)

    # --- compose logical RGBA layers
    def rgba_from(rgb, mask):
        out = np.zeros((H, W, 4), dtype=np.float32)
        out[..., :3] = rgb
        out[..., 3] = np.where(mask, 255.0, 0.0)
        return out

    # TIME letters should be drawn in the gap where hourglass sits? (mask_t excludes hourglass area)
    out = np.zeros((H, W, 4), dtype=np.float32)

    def over(dst, src):
        sa = src[..., 3:4] / 255.0
        da = dst[..., 3:4] / 255.0
        oa = sa + da * (1 - sa)
        rgb = (src[..., :3] * sa + dst[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-6)
        return np.concatenate([rgb, oa * 255.0], axis=-1)

    total = mask_f | mask_t
    allmask = total.copy()
    allmask[ty0:ty0 + 42, hg_x:hg_x + 26] |= hg_mask
    # shadow (shift +3,+3), soft dark violet
    sh = np.zeros((H, W), dtype=bool)
    sh[3:, 3:] = _dilate(allmask)[:-3, :-3]
    sh_layer = np.zeros((H, W, 4), dtype=np.float32)
    sh_layer[..., :3] = (8, 6, 20); sh_layer[..., 3] = np.where(sh, 210.0, 0.0)
    out = over(out, sh_layer)
    out = over(out, rgba_from(rgb_f, mask_f))
    # hourglass layer
    hg_layer = np.zeros((H, W, 4), dtype=np.float32)
    hg_layer[ty0:ty0 + 42, hg_x:hg_x + 26] = hg_rgba.astype(np.float32)
    out = over(out, hg_layer)
    # TIME letters: mask out pixels overlapping hourglass (letters don't overlap by layout, safe)
    t_layer = rgba_from(rgb_t, mask_t)
    t_layer[ty0:ty0 + 42, hg_x:hg_x + 26][hg_mask] = 0
    out = over(out, t_layer)
    # outline ring
    ring = _dilate(allmask) & ~allmask
    ol = np.zeros((H, W, 4), dtype=np.float32)
    ol[..., :3] = (10, 7, 24); ol[..., 3] = np.where(ring, 255.0, 0.0)
    out = over(out, ol)

    c = Canvas(W, H)
    c.set_arr(np.clip(out, 0, 255).astype(np.uint8))

    # --- tagline "ECHOES OF THE LAST HOUR" with shadow
    tag = "ECHOES OF THE LAST HOUR"
    tm = _text_mask(tag, 1, gap=2)
    th2, tw2 = tm.shape
    gx, gy = (W - tw2) // 2, 84
    for y in range(th2):
        for x in range(tw2):
            if tm[y, x]:
                c.px(gx + x + 1, gy + y + 1, (8, 6, 20, 235))
    for y in range(th2):
        for x in range(tw2):
            if tm[y, x]:
                col = (236, 216, 164, 255) if (x + y) % 7 else (255, 240, 196, 255)
                c.px(gx + x, gy + y, col)
    # --- ornaments flanking TIME
    mid_y = ty0 + 21
    for sx, bx in ((1, 4), (-1, W - 5)):
        def P(dx):
            return bx + sx * dx
        # line
        for dx in range(0, 28):
            c.px(P(dx), mid_y, GOLD_D if dx % 5 else GOLD)
            if dx < 10:
                c.px(P(dx), mid_y - 1, GOLD_DD); c.px(P(dx), mid_y + 1, GOLD_DD)
        # diamond head near word
        _diamond(c, P(32), mid_y, 3, GOLD_D, GOLD)
        _diamond(c, P(32), mid_y, 1, CYAN, CYAN_HI)
        c.px(P(32), mid_y - 1, WHITE)
        # tail star
        star4(c, P(1), mid_y, 3, GOLD_HI, GOLD)
        # small upper/lower ticks
        c.line([(P(10), mid_y - 5), (P(18), mid_y - 5)], GOLD_DD, 1)
        c.line([(P(10), mid_y + 5), (P(18), mid_y + 5)], GOLD_DD, 1)
        _diamond(c, P(20), mid_y - 5, 1, GOLD, GOLD_HI)
        _diamond(c, P(20), mid_y + 5, 1, GOLD_D, GOLD)
    # --- sparkles
    star4(c, 230, 10, 4, CYAN_HI, CYAN); star4(c, 8, 20, 3, GOLD_HI, GOLD)
    star4(c, 20, 37, 2, WHITE, CYAN_HI); star4(c, 222, 70, 3, WHITE, GOLD_HI)
    c.px(226, 34, GOLD_HI); c.px(12, 62, CYAN_HI); c.px(196, 78, MAG_HI); c.px(44, 48, MAG_HI)
    c.px(7, 30, GOLD); c.px(233, 45, CYAN)
    return c.to_pil()


# ---------------------------------------------------------------------------
# EMBLEM (64x64)
# ---------------------------------------------------------------------------
def emblem():
    c = Canvas(64, 64)
    glow(c, 32, 32, 30, MAG_MID, 0.22, 4, seed=2)
    c.ellipse((3, 3, 60, 60), OUT)
    c.ellipse((4, 4, 59, 59), (32, 24, 74, 255))
    c.ellipse((6, 6, 57, 57), (20, 15, 48, 255))
    c.ellipse((9, 9, 54, 54), (30, 22, 68, 255))
    c.ellipse((11, 11, 52, 52), (16, 12, 40, 255))
    # inner nebula bands
    c.ellipse((15, 15, 48, 48), (26, 20, 62, 255))
    c.arc((15, 15, 48, 48), 195, 320, (54, 42, 116, 255), 2)
    glow(c, 32, 32, 22, GLASS2, 0.42, 5, seed=4)
    glow(c, 32, 34, 12, CYAN_MID, 0.36, 4, seed=8)
    # hourglass (20x30 at x=22,y=17)
    hx, hy = 22, 17
    glass_m = (22, 34, 78, 255); glass_l = (54, 82, 146, 255); rim_l = (196, 220, 250, 255); rim_d = (96, 126, 186, 255)
    c.poly([(hx + 3, hy + 3), (hx + 16, hy + 3), (hx + 12, hy + 14), (hx + 11, hy + 15), (hx + 8, hy + 15), (hx + 7, hy + 14)], glass_m)
    c.poly([(hx + 8, hy + 16), (hx + 11, hy + 16), (hx + 12, hy + 17), (hx + 16, hy + 26), (hx + 3, hy + 26), (hx + 7, hy + 17)], glass_m)
    c.poly([(hx + 3, hy + 3), (hx + 6, hy + 3), (hx + 9, hy + 15), (hx + 7, hy + 14)], glass_l)
    c.poly([(hx + 3, hy + 26), (hx + 6, hy + 26), (hx + 9, hy + 16), (hx + 7, hy + 17)], glass_l)
    c.poly([(hx + 5, hy + 5), (hx + 14, hy + 5), (hx + 11, hy + 11), (hx + 9, hy + 11)], CYAN)
    c.line([(hx + 6, hy + 5), (hx + 13, hy + 5)], CYAN_HI, 1); c.px(hx + 7, hy + 6, WHITE); c.px(hx + 8, hy + 7, CYAN_HI)
    c.line([(hx + 10, hy + 12), (hx + 10, hy + 21)], CYAN_HI, 1); c.line([(hx + 9, hy + 13), (hx + 9, hy + 21)], CYAN, 1)
    c.px(hx + 10, hy + 15, WHITE); c.px(hx + 9, hy + 18, CYAN_HI)
    for y in range(hy + 22, hy + 27):
        half = (y - (hy + 21)) + 1
        c.line([(hx + 9 - half, y), (hx + 10 + half, y)], CYAN, 1)
        c.px(hx + 9 - half, y, CYAN_HI)
    c.px(hx + 8, hy + 24, WHITE); c.px(hx + 11, hy + 25, CYAN_HI)
    c.line([(hx + 3, hy + 3), (hx + 7, hy + 14)], rim_l, 1); c.line([(hx + 16, hy + 3), (hx + 12, hy + 14)], rim_d, 1)
    c.line([(hx + 3, hy + 26), (hx + 7, hy + 17)], rim_l, 1); c.line([(hx + 16, hy + 26), (hx + 12, hy + 17)], rim_d, 1)
    # caps
    c.rect((hx, hy, hx + 19, hy + 2), GOLD); c.line([(hx, hy), (hx + 19, hy)], GOLD_HI, 1); c.line([(hx, hy + 2), (hx + 19, hy + 2)], GOLD_D, 1)
    c.rect((hx, hy + 27, hx + 19, hy + 29), GOLD); c.line([(hx, hy + 27), (hx + 19, hy + 27)], GOLD_HI, 1); c.line([(hx, hy + 29), (hx + 19, hy + 29)], GOLD_D, 1)
    c.px(hx + 1, hy, WHITE); c.px(hx + 1, hy + 27, WHITE)
    c.rect((hx + 8, hy + 1, hx + 11, hy + 1), CYAN_MID); c.px(hx + 9, hy + 1, WHITE); c.px(hx + 10, hy + 1, CYAN_HI)
    c.px(hx + 9, hy + 28, CYAN_HI); c.px(hx + 10, hy + 28, CYAN_MID)
    # crack in glass
    c.line([(hx + 5, hy + 5), (hx + 7, hy + 8), (hx + 6, hy + 10)], (14, 12, 36, 255), 1); c.px(hx + 5, hy + 5, WHITE)

    # runic outer ring (broken at upper right = fractured)
    cx = cy = 31.5
    def ring_arc(a0, a1, r, col, w=1):
        a = a0
        while a <= a1:
            rad = math.radians(a)
            c.px(cx + math.cos(rad) * r, cy + math.sin(rad) * r, col)
            if w > 1:
                c.px(cx + math.cos(rad) * (r + 1), cy + math.sin(rad) * (r + 1), col)
            a += 0.6
    ring_arc(40, 300, 29.2, GOLD_D, 2)
    ring_arc(40, 300, 30.0, GOLD, 1)
    ring_arc(110, 250, 28.4, GOLD_HI, 1)
    # ticks on ring
    for deg in range(0, 360, 20):
        if 300 < deg < 400 % 360 and (deg > 300 or deg < 40):
            continue
        a = math.radians(deg)
        if deg > 300 or deg < 40:
            continue
        c.px(cx + math.cos(a) * 26.6, cy + math.sin(a) * 26.6, GOLD_DD)
        c.px(cx + math.cos(a) * 27.2, cy + math.sin(a) * 27.2, GOLD_D)
    # broken shard pieces flying at the gap (upper-right)
    c.poly([(52, 9), (56, 7), (55, 12), (51, 13)], GOLD); c.px(53, 9, GOLD_HI)
    c.poly([(58, 15), (61, 14), (60, 18)], GOLD_D); c.px(58, 15, GOLD)
    c.px(48, 5, GOLD_HI); c.px(61, 22, CYAN_HI); c.px(55, 4, CYAN)
    # gem at bottom of ring
    _diamond(c, 32, 59, 3, GOLD_D, GOLD)
    _diamond(c, 32, 59, 1, CYAN, CYAN_HI)
    # sparkles
    star4(c, 15, 14, 3, WHITE, CYAN_HI); star4(c, 52, 50, 2, WHITE, GOLD_HI)
    c.px(10, 40, CYAN_HI); c.px(56, 38, MAG_HI); c.px(24, 6, MAG_HI)
    return c.to_pil()


# ---------------------------------------------------------------------------
# PORTRAITS (64x64)
# ---------------------------------------------------------------------------
BOSS_CROPS = {
    "hollow_king": (42, 10, 100, 68), "root_mother": (27, 17, 85, 75), "iron_devourer": (52, 34, 110, 92),
    "frost_widow": (40, 28, 98, 86), "abyssal_saint": (42, 6, 100, 64), "timeless_one": (42, 8, 100, 66),
    "eternal_king": (42, 6, 100, 64),
}


def _portrait(src: Image.Image, crop: tuple[int, int, int, int], accent, bg_a, bg_b, glow_col, scale=2):
    out = Canvas(64, 64)
    # background gradient bands
    for y in range(64):
        t = y / 63.0
        col = mix(bg_a, bg_b, t)
        out.line([(0, y), (63, y)], col)
    glow(out, 32, 30, 30, glow_col, 0.30, 5, seed=3)
    # pixel stars in bg
    for (sx, sy, sc) in ((7, 7, accent), (56, 11, glow_col), (10, 52, glow_col), (55, 54, accent), (5, 26, accent)):
        out.px(sx, sy, with_alpha(sc, 180))
    # art
    art = src.crop(crop)
    iw = 56 if scale == 2 else 56
    # interior is 56x56 between border rings: frame ring occupies 0..3 (outer OUT, accent 2px, dark 1px)
    inner = 56
    crop_w = crop[2] - crop[0]; crop_h = crop[3] - crop[1]
    art = src.crop(crop)
    if scale == 2:
        art = art.resize((inner, inner), Image.NEAREST)
    else:
        # 1x: crop should be 56x56; if not, center-crop/resize nearest
        if art.size != (inner, inner):
            art = art.resize((inner, inner), Image.NEAREST)
    # soft fade at bottom of art into frame? keep opaque art
    out.img.alpha_composite(art.convert("RGBA"), (4, 4))
    # inner vignette lines (subtle, 1px) at art edges
    for k in range(inner):
        out.px(4, 4 + k, with_alpha(OUT, 130)); out.px(59, 4 + k, with_alpha(OUT, 150))
        out.px(4 + k, 4, with_alpha(OUT, 110)); out.px(4 + k, 59, with_alpha(OUT, 150))
    # frame: 0 OUT, 1..2 accent metal, 3 dark
    c = out
    _ring(c, 0, 0, 63, 63, OUT, 3)
    _cut(c, 0, 0, 63, 63, 3)
    _ring(c, 1, 1, 62, 62, accent, 3)
    _ring(c, 2, 2, 61, 61, accent, 3)
    _cut(c, 1, 1, 62, 62, 2, mix(accent, OUT, 0.35))
    # highlight top-left, shade bottom-right
    for x in range(5, 58):
        c.px(x, 1, mix(accent, WHITE, 0.55)); c.px(x, 2, mix(accent, WHITE, 0.3))
        c.px(x, 62, mix(accent, OUT, 0.55)); c.px(x, 61, mix(accent, OUT, 0.35))
    for y in range(5, 58):
        c.px(1, y, mix(accent, WHITE, 0.45)); c.px(2, y, mix(accent, WHITE, 0.2))
        c.px(62, y, mix(accent, OUT, 0.55)); c.px(61, y, mix(accent, OUT, 0.35))
    _ring(c, 3, 3, 60, 60, mix(accent, OUT, 0.7), 1)
    # corner gems
    for (gx, gy) in ((2, 2), (61, 2), (2, 61), (61, 61)):
        _diamond(c, gx, gy, 1, GOLD, GOLD_HI)
    # recut outer corners
    _cut(c, 0, 0, 63, 63, 3)
    return c.to_pil()


def portraits():
    from . import nox, characters, bosses
    out = {}
    nf = nox.ANIMATIONS["idle"][0]()[0].to_pil()
    cf = characters.generate_all()
    specs = [
        ("portrait_nox", "NOX", nf, (10, 5, 39, 34), GOLD_D, (26, 34, 78, 255), (10, 10, 30, 255), CYAN_MID, 2),
        ("portrait_lyra", "LYRA", cf["lyra_idle"][0][0].to_pil(), (8, 4, 37, 33), EDGE_HI, (44, 32, 92, 255), (14, 10, 36, 255), VIO, 2),
        ("portrait_blacksmith", "Bram the Blacksmith", cf["blacksmith_idle"][0][0].to_pil(), (6, 7, 35, 36), D["LAVA2"], (64, 30, 28, 255), (18, 10, 20, 255), D["LAVA1"], 2),
        ("portrait_merchant", "Lost Merchant", cf["merchant_idle"][0][0].to_pil(), (6, 7, 35, 36), GOLD, (46, 42, 34, 255), (14, 14, 22, 255), GOLD_D, 2),
        ("portrait_knight", "The Last Knight", cf["last_knight_idle"][0][0].to_pil(), (6, 7, 35, 36), CYAN, (28, 46, 76, 255), (10, 12, 30, 255), CYAN_MID, 2),
    ]
    for key, name, src, crop, accent, bga, bgb, gl, sc in specs:
        out[key] = {"name": name, "image": _portrait(src, crop, accent, bga, bgb, gl, sc)}
    rb = bosses.generate_all()
    b_acc = {"hollow_king": CYAN, "root_mother": (150, 200, 96, 255), "iron_devourer": D["LAVA2"], "frost_widow": ICE4,
             "abyssal_saint": (110, 200, 236, 255), "timeless_one": MAG, "eternal_king": GOLD_HI}
    b_bg = {"hollow_king": ((28, 36, 80), (10, 10, 30)), "root_mother": ((28, 56, 40), (8, 18, 18)),
            "iron_devourer": ((72, 28, 20), (18, 8, 12)), "frost_widow": ((34, 62, 104), (10, 16, 38)),
            "abyssal_saint": ((20, 48, 84), (6, 14, 34)), "timeless_one": ((50, 22, 78), (14, 8, 34)),
            "eternal_king": ((64, 46, 28), (18, 12, 22))}
    for key, v in rb.items():
        src = v["frames"][0]
        acc = b_acc[key]; (ba, bb) = b_bg[key]
        out[f"portrait_{key}"] = {"name": v["name"], "image": _portrait(src, BOSS_CROPS[key], acc, ba + (255,), bb + (255,), acc, 1)}
    return out


# ---------------------------------------------------------------------------
# registry
# ---------------------------------------------------------------------------
def generate_all(with_portraits=True):
    out = {}

    def add(key, name, img, category="UI", margin=None):
        out[key] = {"name": name, "category": category, "image": img, "size": img.size, "margin": margin, "tags": {}}

    add("panel_dark", "Dark Panel (9-slice)", panel_dark(), "UI/Panels", (10, 10, 10, 10))
    add("panel_ornate", "Ornate Panel (9-slice)", panel_ornate(), "UI/Panels", (14, 14, 14, 14))
    add("panel_inset", "Inset Panel (9-slice)", panel_inset(), "UI/Panels", (5, 5, 5, 5))
    add("panel_card", "Card Panel (9-slice)", panel_card(), "UI/Panels", (5, 5, 5, 5))
    for st in ("normal", "hover", "pressed", "disabled"):
        add(f"btn_{st}", f"Button {st.title()} (9-slice)", button(st), "UI/Buttons", (8, 6, 8, 6))
    add("slot", "Inventory Slot", slot(False), "UI/Slots")
    add("slot_empty", "Inventory Slot Empty", slot(False, empty=True), "UI/Slots")
    add("slot_selected", "Inventory Slot Selected", slot(True), "UI/Slots")
    add("bar_frame_health", "Health Bar Frame", bar_frame_health(), "UI/Bars")
    add("bar_frame_energy", "Energy Bar Frame", bar_frame_energy(), "UI/Bars")
    add("boss_bar_frame", "Boss Bar Frame", boss_bar_frame(), "UI/Bars")
    add("bar_fill_hp", "Health Bar Fill", bar_fill("hp"), "UI/Bars")
    add("bar_fill_energy", "Energy Bar Fill", bar_fill("energy"), "UI/Bars")
    add("bar_fill_boss", "Boss Bar Fill", bar_fill("boss"), "UI/Bars")
    add("bar_fill_cd", "Cooldown Overlay Fill", bar_fill("cd"), "UI/Bars")

    abil = [("freeze", "Time Freeze", _icon_freeze), ("rewind", "Time Rewind", _icon_rewind),
            ("break", "Time Break", _icon_break), ("shift", "Time Shift", _icon_shift)]
    for key, name, fn in abil:
        ic = fn()
        add(f"ability_{key}", f"Ability Icon: {name}", ic.to_pil(), "UI/Abilities")
        add(f"ability_{key}_locked", f"Ability Icon: {name} (Locked)", _locked_variant(ic).to_pil(), "UI/Abilities")

    for k, img in hud_icons().items():
        add(k, k.replace("ic_", "Icon: ").replace("_", " ").title(), img, "UI/Icons")

    add("logo", "FRACTURED TIME Logo", logo(), "UI/Branding")
    add("emblem", "Hourglass Emblem", emblem(), "UI/Branding")

    if with_portraits:
        for k, v in portraits().items():
            add(k, f"Portrait: {v['name']}", v["image"], "UI/Portraits")
    return out


if __name__ == "__main__":
    import os
    import time
    out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_preview_props")
    os.makedirs(out_dir, exist_ok=True)
    t0 = time.time()
    res = generate_all()

    def board(keys, cols, scale, bg, name):
        cells = [(k, res[k]["image"]) for k in keys]
        cw = max(im.width for _, im in cells) * scale + 8
        ch = max(im.height for _, im in cells) * scale + 8
        rows = (len(cells) + cols - 1) // cols
        W, H = cols * cw + 8, rows * ch + 8
        b = Image.new("RGBA", (W, H), bg)
        for i, (k, im) in enumerate(cells):
            im2 = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
            x = 8 + (i % cols) * cw; y = 8 + (i // cols) * ch
            # checker-ish backdrop square for transparency visibility
            b.alpha_composite(im2, (x, y))
        p = os.path.join(out_dir, name)
        b.save(p)
        return b.size

    print("ui", len(res), round(time.time() - t0, 2), "s")
    print("panels", board(["panel_dark", "panel_ornate", "panel_inset", "panel_card", "slot", "slot_empty", "slot_selected", "emblem"], 5, 3, (52, 46, 78, 255), "ui_panels.png"))
    print("buttons", board(["btn_normal", "btn_hover", "btn_pressed", "btn_disabled"], 4, 4, (52, 46, 78, 255), "ui_buttons.png"))
    print("bars", board(["bar_frame_health", "bar_frame_energy", "boss_bar_frame", "bar_fill_hp", "bar_fill_energy", "bar_fill_boss"], 2, 3, (52, 46, 78, 255), "ui_bars.png"))
    ab = ["ability_freeze", "ability_rewind", "ability_break", "ability_shift", "ability_freeze_locked", "ability_rewind_locked", "ability_break_locked", "ability_shift_locked"]
    print("abilities", board(ab, 4, 5, (52, 46, 78, 255), "ui_abilities.png"))
    icons = [k for k in res if k.startswith("ic_")]
    print("icons", board(icons, 9, 4, (52, 46, 78, 255), "ui_icons.png"))
    pr = [k for k in res if k.startswith("portrait_")]
    print("portraits", board(pr, 5, 2, (52, 46, 78, 255), "ui_portraits.png"))
    lg = res["logo"]["image"]
    lb = Image.new("RGBA", (lg.width + 16, lg.height + 16), (16, 12, 34, 255))
    lb.alpha_composite(lg, (8, 8))
    lb.resize((lb.width * 2, lb.height * 2), Image.NEAREST).save(os.path.join(out_dir, "ui_logo.png"))
    print("logo saved")
