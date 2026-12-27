"""Interactive world objects for FRACTURED TIME: chests, save statue, checkpoint,
region portal, ability gates and pickups."""
from __future__ import annotations

import math

from .pixelkit import Canvas, glow, star4, with_alpha
from .palettes import (FORGOTTEN as F, DEPTHS as D, FROZEN as FR, DROWNED as DR,
                       FRACTURED as FX, LASTHOUR as LH)

OUT = (14, 11, 28, 255)
WHITE = (244, 248, 255, 255)
GOLD_HI = LH["GOLD3"]; GOLD = LH["GOLD2"]; GOLD_D = LH["GOLD1"]; GOLD_DD = LH["GOLD0"]
CYAN_HI = FX["CYAN3"]; CYAN = FX["CYAN2"]; CYAN_MID = FX["CYAN1"]; CYAN_DK = FX["CYAN0"]
VIOLET_HI = (196, 170, 255, 255); VIOLET = (138, 104, 226, 255)
WOOD_D = (72, 46, 40, 255); WOOD = (112, 70, 52, 255); WOOD_H = (156, 104, 70, 255)
IRON = (76, 82, 104, 255); IRON_H = (132, 142, 166, 255); IRON_D = (44, 46, 66, 255)


def _spark(c: Canvas, x: int, y: int, col, hi=WHITE) -> None:
    c.px(x, y, hi)
    c.px(x - 1, y, col); c.px(x + 1, y, col); c.px(x, y - 1, col); c.px(x, y + 1, col)


# ---------------------------------------------------------------------------
# chest (32x32, 2 frames: closed / open)
# ---------------------------------------------------------------------------
def chest():
    frames = []
    # --- closed
    c = Canvas(32, 32)
    c.rect((4, 27, 8, 29), IRON_D); c.rect((23, 27, 27, 29), IRON_D)
    c.rect((3, 11, 28, 27), WOOD)
    c.rect((4, 8, 27, 11), WOOD_H)
    c.rect((6, 7, 25, 8), WOOD_H)
    c.line([(4, 12), (27, 12)], WOOD_D, 1)
    c.line([(4, 13), (27, 13)], WOOD_H, 1)
    # lid planks
    for x in (9, 15, 21):
        c.line([(x, 8), (x, 11)], WOOD_D, 1)
    # body planks
    for x in (8, 14, 20, 25):
        c.line([(x, 14), (x, 26)], WOOD_D, 1)
    c.line([(4, 26), (27, 26)], WOOD_D, 2)
    c.line([(4, 21), (27, 21)], WOOD_D, 1)
    c.line([(4, 14), (4, 26)], WOOD_H, 1)
    c.line([(27, 14), (27, 26)], WOOD_D, 1)
    # iron bands
    for bx in (7, 20):
        c.rect((bx, 7, bx + 4, 27), IRON)
        c.line([(bx, 7), (bx, 27)], IRON_H, 1)
        c.line([(bx + 4, 7), (bx + 4, 27)], IRON_D, 1)
        c.line([(bx, 12), (bx + 4, 12)], IRON_D, 1)
        c.line([(bx, 21), (bx + 4, 21)], IRON_D, 1)
        for ry in (9, 16, 24):
            c.px(bx + 2, ry, GOLD_HI)
    # gold corner trims
    c.line([(4, 7), (7, 7)], GOLD, 1); c.line([(24, 7), (27, 7)], GOLD, 1)
    c.px(4, 29, GOLD_D); c.px(27, 29, GOLD_D)
    # lock plate
    c.rect((12, 13, 19, 21), GOLD_D)
    c.rect((13, 14, 18, 20), GOLD)
    c.line([(13, 14), (18, 14)], GOLD_HI, 1)
    c.rect((15, 16, 16, 18), (36, 24, 40, 255)); c.px(15, 16, OUT); c.px(16, 16, OUT)
    c.px(15, 19, GOLD_D); c.px(16, 19, GOLD_D)
    c.px(14, 15, WHITE)
    c = c.outline(OUT)
    _spark(c, 14, 15, GOLD_HI, WHITE)
    frames.append(c.to_pil())

    # --- open
    c = Canvas(32, 32)
    # open lid (raised, seen from inside)
    c.rect((4, 2, 27, 12), WOOD)
    c.rect((5, 3, 26, 11), WOOD_D)
    c.rect((7, 4, 24, 10), (30, 20, 46, 255))
    c.line([(4, 2), (27, 2)], WOOD_H, 1)
    c.line([(4, 12), (27, 12)], GOLD_D, 1)
    for bx in (7, 20):
        c.rect((bx, 2, bx + 4, 12), IRON)
        c.line([(bx, 2), (bx, 12)], IRON_H, 1)
        c.line([(bx + 4, 2), (bx + 4, 12)], IRON_D, 1)
        c.px(bx + 2, 10, GOLD_HI)
    c.line([(4, 2), (7, 2)], GOLD, 1); c.line([(24,2), (27, 2)], GOLD, 1)
    # body
    c.rect((4, 27, 8, 29), IRON_D); c.rect((23, 27, 27, 29), IRON_D)
    c.rect((3, 12, 28, 27), WOOD)
    # glowing interior
    c.rect((5, 12, 26, 16), (20, 14, 36, 255))
    c.rect((7, 13, 24, 15), (54, 38, 92, 255))
    c.line([(9, 14), (22, 14)], GOLD_D, 1)
    c.rect((4, 17, 27, 17), WOOD_H)
    c.line([(4, 18), (4, 26)], WOOD_H, 1)
    c.line([(27, 18), (27, 26)], WOOD_D, 1)
    for x in (11, 17, 23):
        c.line([(x, 18), (x, 26)], WOOD_D, 1)
    c.line([(4, 26), (27, 26)], WOOD_D, 2)
    c.line([(4, 21), (27, 21)], WOOD_D, 1)
    for bx in (7, 20):
        c.rect((bx, 17, bx + 4, 27), IRON)
        c.line([(bx, 17), (bx, 27)], IRON_H, 1)
        c.line([(bx + 4, 17), (bx + 4, 27)], IRON_D, 1)
        c.line([(bx, 21), (bx + 4, 21)], IRON_D, 1)
        for ry in (19, 24):
            c.px(bx + 2, ry, GOLD_HI)
    c.rect((12, 18, 19, 24), GOLD_D)
    c.rect((13, 19, 18, 23), GOLD)
    c.line([(13, 19), (18, 19)], GOLD_HI, 1)
    c.rect((15, 20, 16, 22), (36, 24, 40, 255))
    c.px(15, 20, OUT); c.px(16, 20, OUT)
    c = c.outline(OUT)
    # glow & sparkles rising from the chest
    glow(c, 16, 13, 16, GOLD, 0.34, 4, seed=5)
    glow(c, 16, 12, 9, CYAN, 0.30, 3, seed=6)
    star4(c, 12, 10, 3, CYAN_HI, CYAN_HI)
    star4(c, 20, 8, 2, GOLD_HI, GOLD_HI)
    _spark(c, 16, 6, GOLD_HI, WHITE)
    c.px(9, 7, CYAN_HI); c.px(23, 11, GOLD_HI); c.px(17, 3, GOLD_HI)
    frames.append(c.to_pil())
    return frames


# ---------------------------------------------------------------------------
# save statue (32x48, 4 frames)
# ---------------------------------------------------------------------------
def save_statue():
    frames = []
    S0, S1, S2, S3, S4, S5 = F["STONE0"], F["STONE1"], F["STONE2"], F["STONE3"], F["STONE4"], F["STONE5"]
    for f in range(4):
        c = Canvas(32, 48)
        # halo behind head
        c.arc((7, 3, 24, 20), 0, 360, with_alpha(GOLD_D, 170), 1)
        c.arc((9, 5, 22, 18), 200, 320, GOLD, 1)
        # wings
        c.poly([(11, 22), (5, 16), (1, 20), (3, 25), (6, 28), (8, 32)], S2)
        c.line([(11, 22), (5, 16), (1, 20)], S4, 1)
        c.line([(8, 24), (3, 22)], S3, 1); c.line([(8, 28), (4, 26)], S3, 1)
        c.poly([(20, 22), (26, 16), (30, 20), (28, 25), (25, 28), (23, 32)], S1)
        c.line([(20, 22), (26, 16), (30, 20)], S3, 1)
        c.line([(23, 24), (28, 22)], S2, 1)
        # robe
        c.poly([(16, 17), (22, 21), (24, 36), (25, 40), (7, 40), (8, 36), (10, 21)], S2)
        c.poly([(16, 18), (10, 22), (8, 36), (9, 40), (13, 40), (13, 24)], S3)
        c.poly([(16, 18), (22, 21), (24, 36), (25, 40), (21, 40), (20, 24)], S1)
        c.poly([(16, 18), (18, 22), (19, 40), (13, 40), (14, 22)], S2)
        # robe folds
        c.line([(12, 28), (11, 39)], S1, 1); c.line([(20, 28), (21, 39)], S0, 1)
        c.line([(16, 26), (16, 39)], S3, 1); c.line([(15, 30), (15, 38)], S1, 1)
        # hood
        c.ellipse((10, 4, 21, 19), S2)
        c.poly([(11, 9), (16, 3), (21, 9), (22, 18), (16, 21), (10, 18)], S2)
        c.line([(16, 3), (10, 8), (10, 17)], S4, 1)
        c.line([(16, 3), (21, 8)], S3, 1)
        c.ellipse((12, 10, 19, 18), (16, 14, 38, 255))
        c.line([(12, 11), (11, 16)], S3, 1)
        # glowing eyes (pulse)
        eye = CYAN_HI if f in (1, 2) else CYAN
        c.px(14, 14, eye); c.px(17, 14, eye)
        if f == 1:
            c.px(14, 13, WHITE); c.px(17, 13, WHITE)
        # sword held point-down in front
        c.line([(16, 21), (16, 37)], IRON_H, 2)
        c.line([(16, 22), (16, 37)], WHITE, 1)
        c.line([(12, 22), (20, 22)], GOLD, 2)
        c.px(12, 21, GOLD_HI); c.px(20, 21, GOLD_HI)
        c.rect((15, 19, 17, 21), GOLD_D); c.px(16, 20, CYAN_HI)
        c.px(16, 38, CYAN_HI); c.px(16, 39, CYAN)
        # sleeve hands
        c.poly([(11, 21), (15, 22), (14, 27), (10, 27)], S3)
        c.poly([(21, 21), (17, 22), (18, 27), (22, 27)], S2)
        c.px(13, 25, S4); c.px(19, 25, S3)
        # pedestal
        c.rect((6, 40, 25, 43), S2)
        c.line([(6, 40), (25, 40)], S4, 1); c.line([(6, 43), (25, 43)], S0, 1)
        c.rect((3, 43, 28, 46), S1)
        c.line([(3, 43), (28, 43)], S3, 1); c.line([(3, 46), (28, 46)], S0, 1)
        for (mx, my) in ((7, 44), (9, 45), (23, 44), (25, 45), (11, 41)):
            c.px(mx, my, F["MOSS1"]); c.px(mx + 1, my, F["MOSS2"])
        for rx in range(8, 24, 3):
            c.px(rx, 45, S2)
        c = c.outline(OUT)
        # rune on pedestal
        c.px(16, 42, CYAN_HI); c.px(15, 42, CYAN); c.px(17, 42, CYAN); c.px(16, 41, CYAN); c.px(16, 43, CYAN)
        # pulsing aura
        k = (0.30, 0.44, 0.34, 0.24)[f]
        glow(c, 16, 20, 17 + (f == 1) * 2, CYAN_MID, k, 4, seed=f + 3)
        glow(c, 16, 13, 9, CYAN, k * 0.7, 3, seed=f + 9)
        # ascending motes
        pts = [((6, 14), (24, 10), (9, 4), (22, 2)), ((22, 20), (7, 28), (25, 30), (10, 20))][f % 2]
        for (px_, py_) in pts:
            _spark(c, px_, py_, CYAN, CYAN_HI) if px_ in (6, 24, 22) else c.px(px_, py_, CYAN_HI)
        frames.append(c.to_pil())
    return frames


# ---------------------------------------------------------------------------
# checkpoint waypoint crystal (16x32, 4 frames)
# ---------------------------------------------------------------------------
def checkpoint():
    frames = []
    for f in range(4):
        yo = (0, -1, -1, 0)[f]
        c = Canvas(16, 32)
        # pedestal
        c.rect((3, 26, 12, 29), F["STONE1"]); c.rect((2, 29, 13, 30), F["STONE0"])
        c.line([(3, 26), (12, 26)], F["STONE3"], 1); c.line([(2, 29), (13, 29)], F["STONE2"], 1)
        c.px(4, 28, F["MOSS1"]); c.px(11, 30, F["MOSS2"])
        # crystal
        c.poly([(8, 4 + yo), (12, 11 + yo), (10, 21 + yo), (8, 24 + yo), (6, 21 + yo), (4, 11 + yo)], CYAN_MID)
        c.poly([(8, 4 + yo), (8, 12 + yo), (4, 11 + yo)], CYAN_HI)
        c.poly([(8, 4 + yo), (12, 11 + yo), (8, 12 + yo)], CYAN)
        c.poly([(8, 12 + yo), (12, 11 + yo), (10, 21 + yo), (8, 24 + yo)], CYAN_MID)
        c.poly([(8, 12 + yo), (8, 24 + yo), (6, 21 + yo)], CYAN_DK)
        c.line([(8, 4 + yo), (8, 12 + yo)], WHITE, 1)
        c.px(6, 14 + yo, CYAN_HI); c.px(10, 14 + yo, CYAN_HI)
        c = c.outline(OUT)
        glow(c, 8, 14 + yo, 9, CYAN_MID, (0.28, 0.42, 0.34, 0.24)[f], 3, seed=f + 2)
        if f == 1:
            _spark(c, 13, 6 + yo, CYAN_HI, WHITE); c.px(2, 14, CYAN)
        elif f == 2:
            _spark(c, 2, 8 + yo, CYAN_HI, WHITE); c.px(13, 16, CYAN_HI)
        elif f == 3:
            c.px(12, 7 + yo, CYAN_HI)
        frames.append(c.to_pil())
    return frames


# ---------------------------------------------------------------------------
# region portal (40x56, 6 frames swirling)
# ---------------------------------------------------------------------------
def portal():
    frames = []
    S0, S1, S2, S3, S4, S5 = F["STONE0"], F["STONE1"], F["STONE2"], F["STONE3"], F["STONE4"], F["STONE5"]
    for f in range(6):
        c = Canvas(40, 56)
        # stepped stand
        c.rect((2, 51, 37, 54), S1); c.line([(2, 51), (37, 51)], S3, 1); c.line([(2, 54), (37, 54)], S0, 1)
        c.rect((7, 48, 32, 51), S1); c.line([(7, 48), (32, 48)], S2, 1)
        # outer stone ring
        c.ellipse((4, 1, 35, 50), S1)
        c.arc((4, 1, 35, 50), 185, 305, S4, 2)
        c.arc((4, 1, 35, 50), 20, 130, S0, 2)
        c.ellipse((7, 4, 32, 47), S2)
        c.arc((7, 4, 32, 47), 190, 300, S5, 1)
        # runic notches on ring
        for deg in range(0, 360, 30):
            a = math.radians(deg)
            x, y = 19.5 + math.cos(a) * 13, 25 + math.sin(a) * 22.5
            c.px(x, y, GOLD if deg % 60 else GOLD_HI)
        # inner vortex
        c.ellipse((10, 7, 29, 45), FX["VOID1"])
        c.ellipse((11, 9, 28, 43), FX["MAGENTA1"])
        c.ellipse((13, 13, 26, 39), FX["VIOLET_D"] if "VIOLET_D" in FX else FX["VOID2"])
        c.ellipse((15, 18, 24, 34), FX["CYAN1"])
        c.ellipse((17, 22, 22, 30), FX["VOID0"])
        cols = [FX["CYAN2"], FX["MAGENTA2"], FX["CYAN3"], FX["MAGENTA3"], FX["GLASS3"]]
        for k in range(5):
            box = (11 + k * 1.5, 9 + k * 2.6, 28 - k * 1.5, 43 - k * 2.6)
            st = (f * 60 + k * 74) % 360
            c.arc(box, st, st + 104, cols[k % 5], 1)
            c.arc(box, st + 172, st + 236, cols[(k + 2) % 5], 1)
            c.arc(box, st + 290, st + 318, cols[(k + 1) % 5], 1)
        # bright core
        c.ellipse((18, 24, 21, 29), FX["GLASS4"] if f % 2 == 0 else FX["CYAN3"])
        c.px(19, 26, WHITE); c.px(20, 26, WHITE); c.px(19, 27, WHITE)
        # gem keystone & base gems
        c.poly([(19.5, 0), (23, 3), (19.5, 6), (16, 3)], GOLD)
        c.poly([(19.5, 1), (21, 3), (19.5, 5), (18, 3)], CYAN)
        c.px(19, 3, WHITE)
        c.px(6, 25, CYAN_HI); c.px(33, 25, CYAN_HI)
        c = c.outline(OUT)
        glow(c, 19.5, 26, 15, CYAN_MID if f % 2 == 0 else FX["MAGENTA1"], 0.26, 4, seed=f + 4)
        star4(c, 19, 26, 3 + (f % 2), WHITE, FX["CYAN2"] if f % 2 == 0 else FX["MAGENTA3"])
        # orbiting motes
        for k in range(5):
            a = f * 1.047 + k * 1.257
            px_ = 19.5 + math.cos(a) * (14 + (k % 2) * 2)
            py_ = 26 + math.sin(a) * (19 + (k % 2) * 2)
            if 2 < px_ < 38 and 2 < py_ < 48:
                c.px(px_, py_, FX["CYAN3"] if k % 2 else FX["MAGENTA3"])
        frames.append(c.to_pil())
    return frames


# ---------------------------------------------------------------------------
# ability gates (16x48, 4 frames, vertically tileable)
# ---------------------------------------------------------------------------
def gate_freeze():
    frames = []
    ICE0, ICE1, ICE2, ICE3, ICE4, ICE5 = [FR[f"ICE{i}"] for i in range(6)]
    for f in range(4):
        c = Canvas(16, 48)
        c.rect((0, 0, 15, 47), ICE1)
        # faceted ice columns
        for (x0, w, col, hi) in ((0, 3, ICE2, ICE4), (3, 3, ICE3, ICE5), (6, 2, ICE1, ICE3), (8, 4, ICE2, ICE4), (12, 4, ICE0, ICE2)):
            c.rect((x0, 0, x0 + w - 1, 47), col)
            c.line([(x0, 0), (x0, 47)], hi, 1)
        c.line([(7, 0), (7, 47)], ICE0, 1)
        # zig-zag cracks going down the tile
        for y0 in range(0, 48, 12):
            pts = [(2, y0), (5, y0 + 4), (4, y0 + 8), (8, y0 + 11)]
            c.line(pts, ICE5, 1)
            c.line([(10, y0 + 2), (13, y0 + 6), (11, y0 + 10)], ICE0, 1)
            c.px(5, y0 + 4, WHITE); c.px(8, y0 + 11, WHITE)
        # embedded crystals
        for y0 in (6, 30):
            c.poly([(8, y0), (11, y0 + 4), (8, y0 + 9), (5, y0 + 4)], ICE3)
            c.poly([(8, y0 + 1), (9, y0 + 4), (8, y0 + 7), (6, y0 + 4)], ICE5)
            c.px(7, y0 + 3, WHITE)
        # frame shimmer
        rng_y = [4, 16, 28, 40][f]
        c.px(1, rng_y, WHITE); c.px(14, rng_y + 5, ICE5)
        c.px(10, (rng_y + 12) % 48, FR["CRYSTAL3"] if f % 2 else ICE5)
        c.px(4, (rng_y + 30) % 48, ICE5)
        # dark frosty edge columns
        c.line([(0, 0), (0, 47)], ICE0, 1); c.line([(15, 0), (15, 47)], ICE0, 1)
        frames.append(c.to_pil())
    return frames


def gate_rewind():
    frames = []
    for f in range(4):
        c = Canvas(16, 48)
        c.rect((0, 0, 15, 47), (34, 24, 74, 255))
        for x in range(1, 15):
            wave = int(round(math.sin(x * 0.52 + f * 1.57) * 3))
            col = [(54, 38, 112, 255), (78, 54, 150, 255), (110, 80, 200, 255), (150, 120, 240, 255)][x % 4]
            for y0 in range(0, 48, 12):
                yy = (y0 + wave + x) % 48
                c.px(x, yy, col)
                c.px(x, (yy + 6) % 48, (60, 42, 124, 255))
        # vertical flow streaks
        for k, sx in enumerate((3, 7, 11)):
            off = (f * 3 + k * 5) % 12
            for yy in range(off, 48, 12):
                c.line([(sx, yy), (sx, min(47, yy + 3))], (196, 170, 255, 255), 1)
                c.px(sx, yy, WHITE)
        # hourglass sigils (two per tile)
        for y0 in (6, 30):
            c.rect((4, y0, 11, y0 + 1), GOLD); c.rect((4, y0 + 11, 11, y0 + 12), GOLD)
            c.px(4, y0, GOLD_HI); c.px(11, y0, GOLD_HI); c.px(4, y0 + 12, GOLD_D); c.px(11, y0 + 12, GOLD_D)
            c.line([(5, y0 + 2), (7, y0 + 5), (5, y0 + 8), (5, y0 + 10)], (196, 170, 255, 255), 1)
            c.line([(10, y0 + 2), (8, y0 + 5), (10, y0 + 8), (10, y0 + 10)], (120, 92, 214, 255), 1)
            c.line([(7, y0 + 6), (8, y0 + 6)], GOLD_HI, 1); c.px(7, y0 + 9, GOLD_HI); c.px(8, y0 + 9, CYAN_HI)
            c.px(7, y0 + 2, GOLD)
        c.px(1, (f * 12 + 2) % 48, VIOLET_HI); c.px(14, (f * 12 + 20) % 48, VIOLET_HI)
        c.line([(0, 0), (0, 47)], (20, 14, 48, 255), 1); c.line([(15, 0), (15, 47)], (20, 14, 48, 255), 1)
        frames.append(c.to_pil())
    return frames


def gate_break():
    frames = []
    R0, R1, R2, R3, R4 = D["ROCK0"], D["ROCK1"], D["ROCK2"], D["ROCK3"], D["ROCK4"]
    for f in range(4):
        c = Canvas(16, 48)
        c.rect((0, 0, 15, 47), R2)
        # big stone blocks (3 courses per 48 px, staggered so it tiles)
        for row in range(4):
            y0 = row * 12
            c.line([(0, y0), (15, y0)], R0, 1)
            c.line([(0, y0 + 1), (15, y0 + 1)], R3, 1)
            off = 8 if row % 2 else 0
            for bx in (off, off + 8):
                if 0 < bx < 15:
                    c.line([(bx, y0 + 2), (bx, y0 + 11)], R0, 1)
                    c.px(bx + 1, y0 + 2, R3)
            # stone chips
            for k in range(3):
                c.px((row * 5 + k * 6 + off) % 16, y0 + 4 + (k * 3) % 6, R1 if k % 2 else R4)
        # glowing fissures (pulsing)
        hot = [D["LAVA1"], D["LAVA2"], D["LAVA3"], D["LAVA2"]][f]
        hot2 = [D["LAVA0"], D["LAVA1"], D["LAVA2"], D["LAVA1"]][f]
        crack = [(6, 0), (9, 4), (7, 8), (10, 12), (8, 16), (11, 20), (8, 24), (6, 28), (9, 32), (7, 36), (10, 40), (8, 44), (6, 47)]
        c.line(crack, hot, 1)
        c.line([(9, 4), (12, 7), (13, 11)], hot2, 1)
        c.line([(8, 16), (4, 19), (3, 23)], hot2, 1)
        c.line([(6, 28), (11, 30), (14, 29)], hot2, 1)
        c.line([(10, 40), (13, 43)], hot2, 1)
        for (hx, hy) in ((7, 8), (8, 24), (7, 36), (8, 44)):
            c.px(hx, hy, D["LAVA4"] if f in (1, 2) else D["LAVA3"])
        c.line([(0, 0), (0, 47)], R0, 1); c.line([(15, 0), (15, 47)], R0, 1)
        frames.append(c.to_pil())
    return frames


def gate_shift():
    frames = []
    for f in range(4):
        c = Canvas(16, 48)
        c.rect((0, 0, 15, 47), (26, 14, 54, 255))
        # diagonal lattice in phase colours
        for y in range(48):
            for x in range(16):
                d1 = (x + y) % 8
                d2 = (x - y) % 8
                if d1 == 0:
                    c.px(x, y, (104, 60, 178, 255) if (y // 8) % 2 else (70, 44, 140, 255))
                elif d2 == 0:
                    c.px(x, y, (44, 96, 160, 255) if (y // 8) % 2 else (32, 64, 124, 255))
                elif d1 == 4 and d2 == 4:
                    c.px(x, y, (196, 170, 255, 255))
        # vertical energy seams
        for sx in (3, 12):
            c.line([(sx, 0), (sx, 47)], with_alpha(CYAN, 120), 1)
        # shifting diamonds (glitch phase)
        for k, (cx_, cy_) in enumerate(((8, (6 + f * 12) % 48), (8, (30 + f * 12) % 48))):
            c.poly([(cx_, cy_ - 4), (cx_ + 4, cy_), (cx_, cy_ + 4), (cx_ - 4, cy_)], FX["MAGENTA2"] if k else FX["CYAN2"])
            c.poly([(cx_, cy_ - 2), (cx_ + 2, cy_), (cx_, cy_ + 2), (cx_ - 2, cy_)], FX["CYAN3"] if k else FX["MAGENTA3"])
            c.px(cx_, cy_, WHITE)
        # scan glitch rows
        gy = (f * 11 + 5) % 48
        for x in range(1, 15):
            c.px(x, gy, FX["MAGENTA3"] if x % 2 else FX["CYAN3"])
        gy2 = (f * 11 + 29) % 48
        for x in range(1, 15, 2):
            c.px(x, gy2, FX["CYAN3"])
        c.line([(0, 0), (0, 47)], (16, 10, 36, 255), 1); c.line([(15, 0), (15, 47)], (16, 10, 36, 255), 1)
        frames.append(c.to_pil())
    return frames


# ---------------------------------------------------------------------------
# pickups (12x12, 4 frames)
# ---------------------------------------------------------------------------
def pickup_health():
    frames = []
    RED = (228, 72, 88, 255); RED_HI = (255, 158, 136, 255); RED_D = (146, 36, 60, 255)
    for f in range(4):
        yo = (0, -1, -1, 0)[f]
        c = Canvas(12, 12)
        rows = [".XX.XX.", "XXXXXXX", "XXXXXXX", ".XXXXX.", "..XXX..", "...X..."]
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch == "X":
                    col = RED
                    if j <= 1 and i <= 3:
                        col = RED_HI
                    if j >= 4 or i == 6:
                        col = RED_D if j >= 4 else RED
                    c.px(2 + i, 3 + j + yo, col)
        c.px(3, 4 + yo, WHITE); c.px(4, 4 + yo, WHITE)
        c.px(4, 5 + yo, RED_HI)
        c = c.outline(OUT)
        if f == 1:
            _spark(c, 10, 3 + yo, RED_HI, WHITE)
        elif f == 2:
            c.px(1, 5 + yo, RED_HI); c.px(10, 8 + yo, RED_HI)
        frames.append(c.to_pil())
    return frames


def pickup_energy():
    frames = []
    for f in range(4):
        yo = (0, -1, -1, 0)[f]
        c = Canvas(12, 12)
        c.poly([(6, 2 + yo), (9, 6 + yo), (6, 10 + yo), (3, 6 + yo)], CYAN_MID)
        c.poly([(6, 2 + yo), (6, 6 + yo), (3, 6 + yo)], CYAN_HI)
        c.poly([(6, 2 + yo), (9, 6 + yo), (6, 6 + yo)], CYAN)
        c.poly([(6, 10 + yo), (9, 6 + yo), (6, 6 + yo)], CYAN_DK)
        c.line([(6, 2 + yo), (6, 6 + yo)], WHITE, 1)
        c.px(5, 7 + yo, CYAN_HI); c.px(7, 7 + yo, CYAN_HI)
        c = c.outline(OUT)
        if f == 1:
            _spark(c, 10, 3 + yo, CYAN_HI, WHITE)
        elif f == 2:
            _spark(c, 1, 8 + yo, CYAN, CYAN_HI)
        frames.append(c.to_pil())
    return frames


def generate_all():
    out = {}

    def add(key, name, fn, fps, category, tags=None):
        frames = fn()
        n = len(frames)
        out[key] = {
            "name": name, "category": category, "frames": frames, "fps": fps, "cols": n,
            "frame_size": frames[0].size,
            "tags": tags or {"loop": list(range(n))},
        }

    add("chest", "Ancient Chest", chest, 1, "Objects", {"closed": [0], "open": [1]})
    add("save_statue", "Save Statue", save_statue, 6, "Objects")
    add("checkpoint", "Waypoint Crystal", checkpoint, 6, "Objects")
    add("portal", "Region Portal", portal, 10, "Objects")
    add("gate_freeze", "Frozen Seal", gate_freeze, 5, "Objects")
    add("gate_rewind", "Rewind Seal", gate_rewind, 5, "Objects")
    add("gate_break", "Fracture Seal", gate_break, 5, "Objects")
    add("gate_shift", "Phase Seal", gate_shift, 5, "Objects")
    add("pickup_health", "Health Mote", pickup_health, 8, "Pickups")
    add("pickup_energy", "Energy Mote", pickup_energy, 8, "Pickups")
    return out


if __name__ == "__main__":
    import os
    import time
    from PIL import Image
    from .pixelkit import render_sheet
    out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_preview_props")
    os.makedirs(out_dir, exist_ok=True)
    t0 = time.time()
    res = generate_all()
    for k, v in res.items():
        s = render_sheet(v["frames"], v["cols"])
        s.resize((s.width * 2, s.height * 2), Image.NEAREST).save(os.path.join(out_dir, f"obj_{k}.png"))
    print("objects ok", len(res), round(time.time() - t0, 2), "s")
