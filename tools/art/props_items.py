"""Item, weapon, armor and relic sprites for FRACTURED TIME.

All frames are original pixel art drawn with the strict pixel Canvas.
generate_all() -> {key: {"name", "category", "frames": [PIL], "fps", "cols", "frame_size", "tags"}}
"""
from __future__ import annotations

from .pixelkit import Canvas, star4, with_alpha
from .palettes import (FORGOTTEN as F, FOREST as FO, DEPTHS as D, FROZEN as FR, DROWNED as DR,
                       FRACTURED as FX, LASTHOUR as LH)

OUT = (14, 11, 28, 255)
WHITE = (244, 248, 255, 255)
GLASS = (150, 190, 225, 255)
GLASS_HI = (222, 240, 255, 255)
GLASS_D = (86, 116, 164, 255)
RED_HI = (255, 158, 136, 255)
RED = (228, 72, 88, 255)
RED_D = (146, 36, 60, 255)
CORK = (178, 126, 74, 255)
CORK_HI = (222, 176, 112, 255)
CORK_D = (116, 78, 46, 255)
GOLD_HI = LH["GOLD3"]
GOLD = LH["GOLD2"]
GOLD_D = LH["GOLD1"]
GOLD_DD = LH["GOLD0"]
CYAN_HI = FX["CYAN3"]
CYAN = FX["CYAN2"]
CYAN_MID = FX["CYAN1"]
CYAN_DK = FX["CYAN0"]
MAG_HI = FX["MAGENTA3"]
MAG = FX["MAGENTA2"]
MAG_MID = FX["MAGENTA1"]
VIOLET_HI = (196, 170, 255, 255)
VIOLET = (138, 104, 226, 255)
VIOLET_D = (78, 54, 150, 255)
STEEL_L = (206, 220, 240, 255)
STEEL = (144, 162, 194, 255)
STEEL_D = (84, 98, 134, 255)
PEARL = (234, 240, 248, 255)
PEARL_D = (176, 192, 214, 255)


def _spark(c: Canvas, x: int, y: int, col, hi=WHITE) -> None:
    c.px(x, y, hi)
    c.px(x - 1, y, col); c.px(x + 1, y, col); c.px(x, y - 1, col); c.px(x, y + 1, col)


def _sword_frames(pal, runes=False, aura=None):
    frames = []
    for f in range(4):
        c = Canvas(24, 24)
        blade, hi, dk, guard, guard_hi, grip, gem = pal
        c.poly([(6, 16), (17, 5), (21, 2), (20, 6), (8, 18)], dk)
        c.poly([(6, 16), (17, 5), (20, 3), (19, 5), (7, 17)], blade)
        c.line([(7, 15), (18, 4)], hi, 1)
        c.px(19, 3, WHITE); c.px(20, 2, WHITE)
        c.line([(9, 15), (17, 7)], dk, 1)
        c.line([(2, 13), (11, 22)], guard, 3)
        c.line([(2, 13), (11, 22)], guard_hi, 1)
        c.px(2, 12, guard_hi)
        c.px(6, 17, gem); c.px(6, 18, gem)
        c.line([(5, 19), (3, 21)], grip, 2)
        c.rect((2, 21, 4, 23), guard)
        c.px(2, 21, guard_hi)
        if runes:
            c.px(12, 10, gem); c.px(14, 8, gem); c.px(16, 6, gem)
        c = c.outline(OUT)
        gx, gy = [(16, 5), (14, 7), (12, 9), (10, 11)][f]
        if aura is not None and f in (1, 2):
            c.px(gx - 2, gy - 2, aura); c.px(gx + 2, gy + 2, aura)
        _spark(c, gx, gy, hi, WHITE)
        frames.append(c.to_pil())
    return frames


# ---------------------------------------------------------------------------
# 16x16 items
# ---------------------------------------------------------------------------
def health_potion():
    frames = []
    for f in range(4):
        c = Canvas(16, 16)
        c.ellipse((2, 6, 13, 14), GLASS_D)
        c.ellipse((3, 7, 12, 13), GLASS)
        c.ellipse((3, 9, 12, 13), RED_D)
        c.ellipse((4, 9, 11, 12), RED)
        c.px(5, 9, RED_HI); c.px(6, 9, RED_HI); c.px(4, 10, RED_HI)
        c.px(9, 12, RED_D); c.px(10, 11, RED_D)
        c.px(4, 8, WHITE); c.px(5, 8, GLASS_HI)
        c.rect((6, 3, 9, 7), GLASS_D)
        c.rect((7, 4, 8, 7), GLASS)
        c.px(7, 4, GLASS_HI)
        c.rect((6, 2, 9, 3), GLASS_HI)
        c.px(6, 2, GLASS); c.px(9, 3, GLASS_D)
        c.rect((6, 0, 9, 1), CORK)
        c.px(7, 0, CORK_HI); c.px(8, 1, CORK_D)
        c = c.outline(OUT)
        if f == 1:
            c.px(3, 7, GLASS_HI)
        elif f == 2:
            _spark(c, 3, 7, GLASS_HI, WHITE)
        elif f == 3:
            c.px(3, 8, GLASS_HI); c.px(12, 6, GLASS_HI)
        frames.append(c.to_pil())
    return frames


def temporal_crystal():
    frames = []
    for f in range(4):
        c = Canvas(16, 16)
        c.poly([(8, 1), (13, 6), (11, 13), (8, 15), (5, 13), (3, 6)], CYAN_MID)
        c.poly([(8, 1), (8, 7), (3, 6)], CYAN_HI)
        c.poly([(8, 1), (13, 6), (8, 7)], CYAN)
        c.poly([(3, 6), (8, 7), (5, 13)], CYAN_MID)
        c.poly([(8, 7), (13, 6), (11, 13), (8, 15)], CYAN_MID)
        c.poly([(8, 11), (8, 15), (5, 13)], CYAN_DK)
        c.line([(8, 1), (8, 7)], WHITE, 1)
        c.line([(3, 6), (8, 7), (13, 6)], CYAN_HI, 1)
        c.px(6, 9, CYAN_HI); c.px(6, 10, CYAN); c.px(10, 9, CYAN_HI)
        c.px(5, 8, CYAN_HI)
        c = c.outline(OUT)
        if f == 1:
            c.px(6, 3, WHITE); c.px(7, 4, CYAN_HI)
        elif f == 2:
            c.px(6, 3, WHITE); c.px(7, 4, CYAN_HI)
            _spark(c, 13, 3, CYAN_HI, WHITE)
            _spark(c, 2, 11, CYAN, CYAN_HI)
        elif f == 3:
            c.px(10, 10, CYAN_HI); c.px(5, 5, CYAN_HI)
        frames.append(c.to_pil())
    return frames


def coin():
    frames = []
    for f in range(4):
        c = Canvas(12, 12)
        if f == 0:
            c.ellipse((1, 1, 10, 10), GOLD_D)
            c.ellipse((2, 2, 9, 9), GOLD)
            c.arc((2, 2, 9, 9), 190, 292, GOLD_HI, 1)
            c.px(3, 3, WHITE)
            c.px(5, 5, GOLD_D); c.px(6, 5, GOLD_D); c.px(5, 6, GOLD_HI); c.px(6, 6, GOLD_D)
            c.px(5, 7, GOLD_D); c.px(6, 7, GOLD_D)
            c.px(5, 4, GOLD_D)
        elif f == 1:
            c.ellipse((3, 1, 8, 10), GOLD_D)
            c.ellipse((4, 2, 7, 9), GOLD)
            c.line([(4, 3), (4, 5)], GOLD_HI, 1); c.px(5, 2, GOLD_HI)
            c.px(5, 5, GOLD_D); c.px(6, 5, GOLD_D); c.px(5, 6, GOLD_D); c.px(6, 6, GOLD_D)
        elif f == 2:
            c.rect((4, 1, 7, 10), GOLD_D)
            c.rect((5, 1, 6, 10), GOLD)
            c.line([(5, 2), (5, 4)], GOLD_HI, 1); c.px(6, 8, GOLD_D); c.px(6, 9, GOLD_D)
        else:
            c.ellipse((3, 1, 8, 10), GOLD_D)
            c.ellipse((4, 2, 7, 9), GOLD)
            c.line([(7, 3), (7, 5)], GOLD_HI, 1); c.px(6, 2, GOLD_HI)
            c.px(5, 5, GOLD_D); c.px(6, 5, GOLD_D); c.px(5, 6, GOLD_D); c.px(6, 6, GOLD_D)
        c = c.outline(OUT)
        frames.append(c.to_pil())
    return frames


def ancient_key():
    frames = []
    for f in range(4):
        c = Canvas(16, 16)
        c.ellipse((1, 1, 8, 8), GOLD)
        c.ellipse((3, 3, 6, 6), (0, 0, 0, 0))
        c.arc((1, 1, 8, 8), 190, 282, GOLD_HI, 1)
        c.line([(7, 8), (13, 14)], GOLD, 2)
        c.line([(8, 8), (13, 13)], GOLD_HI, 1)
        c.rect((10, 13, 13, 14), GOLD)
        c.rect((12, 11, 13, 12), GOLD)
        c.px(11, 14, GOLD_D); c.px(13, 13, GOLD_D); c.px(12, 11, GOLD_HI)
        c = c.outline(OUT)
        if f == 1:
            c.px(3, 2, GOLD_HI)
        elif f == 2:
            _spark(c, 3, 2, GOLD_HI, WHITE)
        elif f == 3:
            c.px(4, 2, WHITE); c.px(11, 9, GOLD_HI)
        frames.append(c.to_pil())
    return frames


def ember_ore():
    frames = []
    for f in range(4):
        c = Canvas(16, 16)
        c.poly([(3, 11), (5, 6), (9, 4), (12, 7), (13, 12), (9, 14), (5, 14)], D["ROCK1"])
        c.poly([(5, 6), (9, 4), (10, 7), (6, 9)], D["ROCK3"])
        c.poly([(10, 7), (12, 7), (13, 12), (9, 14)], D["ROCK0"])
        c.poly([(3, 11), (5, 8), (6, 12), (5, 14)], D["ROCK2"])
        hot = [D["LAVA1"], D["LAVA2"], D["LAVA3"], D["LAVA2"]][f]
        c.line([(6, 8), (8, 9), (7, 12)], hot, 1)
        c.line([(8, 9), (11, 10)], hot, 1)
        c.px(9, 6, D["LAVA3"] if f >= 1 else D["LAVA2"]); c.px(10, 12, D["LAVA2"])
        c.px(7, 10, D["LAVA4"] if f in (1, 2) else D["LAVA3"])
        c = c.outline(OUT)
        if f == 2:
            c.px(2, 5, D["LAVA3"]); c.px(14, 8, D["LAVA2"]); c.px(4, 3, D["LAVA2"])
        frames.append(c.to_pil())
    return frames


def drowned_pearl():
    frames = []
    for f in range(4):
        c = Canvas(16, 16)
        # open shell (two valves)
        c.poly([(8, 14), (1, 9), (2, 6), (5, 7), (8, 5), (11, 7), (14, 6), (15, 9)], DR["CORAL1"])
        c.poly([(8, 14), (2, 9), (5, 8), (8, 11)], DR["CORAL2"])
        c.poly([(8, 14), (14, 9), (11, 8), (8, 11)], DR["CORAL0"])
        c.line([(8, 13), (4, 8)], DR["CORAL3"], 1); c.line([(8, 13), (6, 8)], DR["CORAL2"], 1)
        c.line([(8, 13), (12, 8)], DR["CORAL0"], 1)
        for (x0, y0, x1, y1) in ((2, 6, 1, 8), (5, 7, 4, 9), (11, 7, 12, 9), (14, 6, 15, 8)):
            c.line([(x0, y0), (x1, y1)], DR["CORAL3"], 1)
        # pearl
        c.ellipse((5, 3, 10, 8), PEARL_D)
        c.ellipse((5, 3, 9, 7), PEARL)
        c.px(6, 4, WHITE); c.px(7, 4, WHITE); c.px(6, 5, WHITE)
        c.px(9, 7, PEARL_D)
        c = c.outline(OUT)
        if f == 1:
            c.px(4, 2, PEARL_D)
        elif f == 2:
            _spark(c, 5, 2, PEARL, WHITE); c.px(12, 4, PEARL_D)
        elif f == 3:
            c.px(11, 3, WHITE); c.px(3, 5, DR["GLOW2"])
        frames.append(c.to_pil())
    return frames


def knight_sigil():
    frames = []
    for f in range(4):
        c = Canvas(16, 16)
        c.poly([(3, 2), (12, 2), (12, 8), (8, 14), (3, 8)], (96, 100, 128, 255))
        c.poly([(4, 3), (11, 3), (11, 8), (8, 12), (4, 8)], (170, 178, 204, 255))
        c.poly([(4, 3), (7, 3), (7, 11), (4, 8)], (224, 230, 246, 255))
        c.line([(3, 2), (12, 2), (12, 8), (8, 14), (3, 8), (3, 2)], GOLD, 1)
        c.px(3, 2, GOLD_HI); c.px(12, 2, GOLD_HI)
        # hourglass crest
        c.line([(6, 5), (9, 5)], GOLD_D, 1); c.line([(6, 9), (9, 9)], GOLD_D, 1)
        c.px(6, 6, GOLD); c.px(9, 6, GOLD); c.px(7, 7, GOLD_HI); c.px(8, 7, GOLD_HI)
        c.px(6, 8, GOLD); c.px(9, 8, GOLD)
        c = c.outline(OUT)
        pts = [(5, 4), (9, 5), (6, 9), (10, 7)][f]
        if f in (1, 2):
            _spark(c, pts[0], pts[1], STEEL_L, WHITE)
        elif f == 3:
            c.px(pts[0], pts[1], WHITE)
        frames.append(c.to_pil())
    return frames


def lost_fragment():
    frames = []
    for f in range(4):
        yo = (0, -1, -1, 0)[f]
        c = Canvas(16, 16)
        c.poly([(8, 2 + yo), (12, 7 + yo), (9, 13 + yo), (5, 11 + yo), (4, 6 + yo)], MAG_MID)
        c.poly([(8, 2 + yo), (12, 7 + yo), (8, 8 + yo)], MAG)
        c.poly([(8, 2 + yo), (8, 8 + yo), (4, 6 + yo)], CYAN)
        c.line([(8, 2 + yo), (8, 8 + yo)], CYAN_HI, 1)
        c.line([(8, 8 + yo), (9, 13 + yo)], VIOLET_HI, 1)
        c.px(8, 3 + yo, WHITE); c.px(6, 6 + yo, CYAN_HI)
        c.poly([(9, 13 + yo), (12, 7 + yo), (11, 10 + yo)], MAG_MID)
        c = c.outline(OUT)
        if f in (0, 1):
            _spark(c, 3, 9, GOLD, WHITE)
        else:
            _spark(c, 12, 5, GOLD, WHITE)
        c.px(10, 12 + yo, WHITE)
        frames.append(c.to_pil())
    return frames


def time_shard():
    frames = []
    for f in range(4):
        c = Canvas(16, 16)
        c.rect((3, 2, 12, 3), GOLD)
        c.rect((3, 12, 12, 13), GOLD)
        c.line([(3, 2), (12, 2)], GOLD_HI, 1); c.line([(3, 12), (12, 12)], GOLD_HI, 1)
        c.line([(3, 3), (3, 12)], GOLD_D, 1); c.line([(12, 3), (12, 12)], GOLD_D, 1)
        c.poly([(4, 4), (11, 4), (8, 7), (8, 8), (11, 11), (4, 11), (7, 8), (7, 7)], GLASS_D)
        c.poly([(5, 5), (10, 5), (8, 7), (6, 7)], CYAN)
        c.poly([(5, 10), (10, 10), (8, 8), (7, 8)], CYAN_MID)
        c.px(8, 8, CYAN_HI); c.px(8, 9, CYAN_HI)
        c.px(6, 5, WHITE); c.px(6, 10, CYAN_HI)
        c = c.outline(OUT)
        if f == 1:
            c.px(13, 4, GOLD_HI)
        elif f == 2:
            _spark(c, 13, 4, GOLD_HI, WHITE); c.px(2, 10, GOLD_HI)
        elif f == 3:
            _spark(c, 2, 10, GOLD_HI, WHITE); c.px(11, 7, WHITE)
        frames.append(c.to_pil())
    return frames


def relic_compass():
    frames = []
    dirs = [(0, -1), (1, 0), (0, 1), (-1, 0)]
    for f in range(4):
        c = Canvas(16, 16)
        c.ellipse((1, 1, 14, 14), GOLD_D)
        c.ellipse((2, 2, 13, 13), GOLD)
        c.ellipse((3, 3, 12, 12), (34, 44, 90, 255))
        c.arc((3, 3, 12, 12), 200, 300, (66, 86, 148, 255), 1)
        for (tx, ty) in ((7, 4), (8, 4), (11, 7), (11, 8), (7, 11), (8, 11), (4, 7), (4, 8)):
            c.px(tx, ty, GOLD_HI)
        dx, dy = dirs[f]
        for k in (1, 2, 3, 4):
            c.px(7.5 + dx * k * 0.95, 7.5 + dy * k * 0.95, RED if k < 4 else RED_HI)
        for k in (1, 2):
            c.px(7.5 - dx * k * 1.1, 7.5 - dy * k * 1.1, STEEL_L)
        c.px(7, 7, WHITE); c.px(8, 8, WHITE)
        c = c.outline(OUT)
        _spark(c, 3, 3, GOLD_HI, WHITE) if f == 0 else None
        frames.append(c.to_pil())
    return frames


def relic_eye():
    frames = []
    for f in range(4):
        c = Canvas(16, 16)
        if f == 2:
            # closed eye with lashes
            c.line([(2, 8), (5, 10), (8, 10), (11, 10), (13, 8)], VIOLET_D, 2)
            c.line([(3, 9), (5, 10), (11, 10), (12, 9)], VIOLET, 1)
            c.px(4, 11, VIOLET_D); c.px(8, 11, VIOLET_D); c.px(12, 11, VIOLET_D)
            c.px(8, 9, GOLD_HI)
            c = c.outline(OUT)
        else:
            top, bot = (3, 12) if f == 0 else (4, 11)
            c.poly([(1, 8), (4, top), (8, top - 1), (12, top), (15, 8), (12, bot), (8, bot + 1), (4, bot)], VIOLET_D)
            c.poly([(2, 8), (4, top + 1), (8, top), (12, top + 1), (14, 8), (12, bot - 1), (8, bot), (4, bot - 1)], (228, 232, 250, 255))
            if f == 0:
                c.ellipse((5, 4, 10, 11), VIOLET)
                c.ellipse((6, 5, 9, 10), VIOLET_HI)
                c.rect((7, 6, 8, 9), (30, 20, 70, 255))
                c.px(6, 5, WHITE); c.px(9, 9, CYAN_HI)
            else:
                c.ellipse((5, 5, 10, 10), VIOLET)
                c.ellipse((6, 6, 9, 9), VIOLET_HI)
                c.rect((7, 6, 8, 8), (30, 20, 70, 255))
                c.px(6, 6, WHITE)
            c = c.outline(OUT)
            if f == 0:
                _spark(c, 13, 4, GOLD, WHITE)
        frames.append(c.to_pil())
    return frames


def armor_cloak():
    frames = []
    for f in range(4):
        c = Canvas(16, 16)
        c.poly([(8, 1), (12, 4), (13, 8), (14, 14), (10, 13), (8, 15), (6, 13), (2, 14), (3, 8), (4, 4)], (52, 42, 86, 255))
        c.poly([(4, 4), (6, 4), (4, 8), (4, 13), (2, 14), (3, 8)], (86, 72, 140, 255))
        c.poly([(8, 3), (10, 6), (10, 11), (8, 14), (6, 11), (6, 6)], (22, 17, 42, 255))
        c.line([(8, 1), (4, 4), (3, 8)], VIOLET_HI, 1)
        c.line([(8, 3), (6, 6), (6, 10)], VIOLET, 1)
        c.px(8, 9, GOLD_HI); c.px(8, 10, GOLD)
        c.px(11, 9, (70, 58, 116, 255)); c.px(11, 11, (70, 58, 116, 255))
        c = c.outline(OUT)
        if f in (1, 2):
            c.px(7, 7, CYAN_HI); c.px(9, 7, CYAN_HI)
        if f == 2:
            c.px(8, 9, WHITE)
        frames.append(c.to_pil())
    return frames


def armor_plate():
    frames = []
    for f in range(4):
        c = Canvas(16, 16)
        c.poly([(3, 2), (6, 3), (8, 4), (10, 3), (13, 2), (14, 6), (12, 9), (12, 13), (8, 14), (4, 13), (4, 9), (2, 6)], STEEL_D)
        c.poly([(4, 3), (7, 4), (8, 6), (8, 13), (5, 12), (5, 9), (3, 6)], STEEL)
        c.poly([(5, 4), (7, 5), (7, 7), (5, 7)], STEEL_L)
        c.line([(8, 4), (8, 13)], STEEL_L, 1)
        c.poly([(9, 5), (12, 4), (13, 3), (13, 6), (11, 8), (9, 8)], (110, 126, 164, 255))
        c.line([(4, 9), (12, 9)], GOLD, 1); c.px(8, 9, GOLD_HI)
        c.px(8, 5, GOLD_HI); c.px(8, 12, STEEL)
        c = c.outline(OUT)
        if f in (1, 2):
            _spark(c, 6, 5, STEEL_L, WHITE)
        if f == 3:
            c.px(9, 6, STEEL_L)
        frames.append(c.to_pil())
    return frames


def armor_boots():
    frames = []
    for f in range(4):
        c = Canvas(16, 16)
        c.poly([(7, 3), (11, 3), (11, 8), (14, 10), (14, 13), (5, 13), (6, 9)], (92, 66, 60, 255))
        c.poly([(7, 3), (9, 3), (9, 9), (7, 9)], (134, 100, 84, 255))
        c.line([(5, 12), (14, 12)], (46, 32, 38, 255), 1)
        c.line([(7, 3), (11, 3)], GOLD, 1); c.px(9, 4, GOLD_HI)
        c.px(8, 6, GOLD); c.px(8, 8, GOLD)
        # little wing
        c.poly([(3, 4), (7, 3), (6, 6), (2, 7)], STEEL_L)
        c.poly([(3, 6), (6, 7), (4, 9)], (150, 170, 210, 255))
        c.px(4, 4, WHITE)
        c = c.outline(OUT)
        if f in (1, 2):
            _spark(c, 4, 4, STEEL_L, WHITE)
        if f == 3:
            c.px(12, 10, (160, 124, 100, 255))
        frames.append(c.to_pil())
    return frames


# ---------------------------------------------------------------------------
# registry
# ---------------------------------------------------------------------------
def generate_all():
    out = {}

    def add(key, name, frame_fn, fps=6, category="Items", tags=None):
        frames = frame_fn()
        n = len(frames)
        out[key] = {
            "name": name, "category": category, "frames": frames, "fps": fps, "cols": n,
            "frame_size": frames[0].size,
            "tags": tags or {"loop": list(range(n))},
        }

    add("health_potion", "Health Potion", health_potion, fps=6)
    add("temporal_crystal", "Temporal Energy Crystal", temporal_crystal, fps=6)
    add("coin", "Ancient Coin", coin, fps=8)
    add("ancient_key", "Ancient Key", ancient_key, fps=4)
    add("ember_ore", "Ember Ore", ember_ore, fps=6, category="QuestItems")
    add("drowned_pearl", "Drowned Pearl", drowned_pearl, fps=6, category="QuestItems")
    add("knight_sigil", "Knight's Sigil", knight_sigil, fps=6, category="QuestItems")
    add("lost_fragment", "Lost Fragment", lost_fragment, fps=6, category="Collectibles")
    add("time_shard", "Relic: Shard of Hours", time_shard, fps=6, category="Relics")
    add("relic_compass", "Relic: Wayfinder Compass", relic_compass, fps=6, category="Relics")
    add("relic_eye", "Relic: Eye of Aeon", relic_eye, fps=5, category="Relics")
    add("armor_cloak", "Cloak of Hours", armor_cloak, fps=5, category="Armor")
    add("armor_plate", "Temporal Plate", armor_plate, fps=5, category="Armor")
    add("armor_boots", "Wanderer's Boots", armor_boots, fps=5, category="Armor")

    # weapons (24x24)
    add("sword_time", "Ancient Time Sword", lambda: _sword_frames(
        (STEEL, STEEL_L, STEEL_D, GOLD, GOLD_HI, (110, 78, 60, 255), CYAN_HI)), fps=6, category="Weapons")
    add("sword_tempered", "Tempered Time Blade", lambda: _sword_frames(
        ((176, 170, 196, 255), (240, 236, 255, 255), (104, 96, 140, 255), D["IRON2"], D["IRON4"], (92, 52, 44, 255), D["LAVA3"]), runes=True, aura=D["LAVA2"]), fps=6, category="Weapons")
    add("sword_eternal", "Eternal Edge", lambda: _sword_frames(
        ((226, 232, 252, 255), WHITE, (140, 150, 210, 255), GOLD, GOLD_HI, (72, 54, 124, 255), VIOLET_HI), runes=True, aura=VIOLET), fps=6, category="Weapons")
    return out


if __name__ == "__main__":
    import os
    import time
    from .pixelkit import render_sheet
    out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_preview_props")
    os.makedirs(out_dir, exist_ok=True)
    t0 = time.time()
    res = generate_all()
    # contact sheet at 4x
    gap = 8
    cells = []
    for k, v in res.items():
        sheet = render_sheet(v["frames"], v["cols"])
        cells.append((k, sheet))
    width = 480
    x = y = gap
    rowh = 0
    from PIL import Image
    board = Image.new("RGBA", (width, 520), (24, 20, 44, 255))
    for k, s in cells:
        s4 = s.resize((s.width * 3, s.height * 3), Image.NEAREST)
        if x + s4.width + gap > width:
            x = gap; y += rowh + gap; rowh = 0
        board.alpha_composite(s4, (x, y))
        x += s4.width + gap; rowh = max(rowh, s4.height)
    board.save(os.path.join(out_dir, "items_board.png"))
    print("items ok", len(res), round(time.time() - t0, 2), "s", board.size)
