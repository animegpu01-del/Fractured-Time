"""VFX sprite sheets for FRACTURED TIME (sword trails, impacts, projectiles, time abilities,
heal, death, particles, boss attack FX). All original, strict-pixel, transparent background."""
from __future__ import annotations

import math
import random

from .pixelkit import Canvas, glow, star4, with_alpha
from .palettes import (FORGOTTEN as F, FOREST as FO, DEPTHS as D, FROZEN as FR, DROWNED as DR,
                       FRACTURED as FX, LASTHOUR as LH)

WHITE = (244, 248, 255, 255)
GOLD_HI = LH["GOLD3"]; GOLD = LH["GOLD2"]; GOLD_D = LH["GOLD1"]
CYAN_HI = FX["CYAN3"]; CYAN = FX["CYAN2"]; CYAN_MID = FX["CYAN1"]; CYAN_DK = FX["CYAN0"]
MAG_HI = FX["MAGENTA3"]; MAG = FX["MAGENTA2"]; MAG_MID = FX["MAGENTA1"]
VIO_HI = (206, 184, 255, 255); VIO = (150, 118, 240, 255); VIO_MID = (100, 74, 196, 255); VIO_DK = (56, 38, 118, 255)
CRIM_HI = (255, 128, 110, 255); CRIM = LH["CRIMSON2"]; CRIM_D = LH["CRIMSON1"]; CRIM_DD = LH["CRIMSON0"]


def _ring(c: Canvas, cx: float, cy: float, r: float, col, thick: float = 1.0, a0: float = 0.0, a1: float = 360.0,
          squash: float = 1.0, dash: int = 0, phase: float = 0.0) -> None:
    if r <= 0:
        return
    step = max(0.35, 60.0 / max(1.0, r * 2.0))
    n = max(1, int(round(thick)))
    a = a0
    while a <= a1:
        if not dash or int((a + phase) / (360.0 / dash)) % 2 == 0:
            rad = math.radians(a)
            for k in range(n):
                rr = r + k
                c.px(cx + math.cos(rad) * rr, cy + math.sin(rad) * rr * squash, col)
        a += step


def _spark(c: Canvas, x: float, y: float, col, hi=WHITE) -> None:
    c.px(x, y, hi)
    c.px(x - 1, y, col); c.px(x + 1, y, col); c.px(x, y - 1, col); c.px(x, y + 1, col)


def _a(col, a):
    return with_alpha(col, int(max(0, min(255, a))))


# ---------------------------------------------------------------------------
# sword trail (48x48, 5 frames)
# ---------------------------------------------------------------------------
def sword_trail():
    frames = []
    cx, cy, R = 4.0, 44.0, 38.0
    for f in range(5):
        c = Canvas(48, 48)
        head = -92 + (f + 1) * 21.0
        span = min(150.0, 56 + f * 24.0)
        tail = head - span
        ang = tail
        while ang <= head:
            t = (head - ang) / span          # 0 = leading edge, 1 = old tail
            rad = math.radians(ang)
            width = 9.0 * (1.0 - t * 0.72)
            steps = max(2, int(width * 1.5))
            for k in range(steps):
                rr = R - k * (width / steps)
                frac = k / steps
                if frac < 0.18 and t < 0.5:
                    col, a = WHITE, 255
                elif frac < 0.42:
                    col, a = CYAN_HI, 255 * (1 - t * 0.5)
                elif frac < 0.75:
                    col, a = CYAN, 255 * (1 - t * 0.75)
                else:
                    col, a = CYAN_MID, 200 * (1 - t * 0.9)
                if (k + int(ang)) % 2 == 0 or frac < 0.5:
                    c.px(cx + math.cos(rad) * rr, cy + math.sin(rad) * rr, _a(col, a))
            ang += 0.6
        # leading edge glint
        hr = math.radians(head)
        _spark(c, cx + math.cos(hr) * (R - 2), cy + math.sin(hr) * (R - 2), CYAN_HI, WHITE)
        if f >= 1:
            tr = math.radians(head - span * 0.55)
            c.px(cx + math.cos(tr) * (R - 1), cy + math.sin(tr) * (R - 1), _a(CYAN_HI, 170))
            c.px(cx + math.cos(tr) * (R - 5), cy + math.sin(tr) * (R - 5), _a(CYAN, 170))
        # trailing motes
        rng = random.Random(f + 5)
        for k in range(4 + f):
            a2 = tail + rng.random() * span
            r2 = R + 2 + rng.random() * 4
            c.px(cx + math.cos(math.radians(a2)) * r2, cy + math.sin(math.radians(a2)) * r2, _a(CYAN_HI, 130 + f * 20))
        frames.append(c.to_pil())
    return frames


# ---------------------------------------------------------------------------
# hit spark (32x32, 5 frames)
# ---------------------------------------------------------------------------
def hit_spark():
    frames = []
    cx = cy = 16
    for f in range(5):
        c = Canvas(32, 32)
        if f == 0:
            star4(c, cx, cy, 5, WHITE, GOLD_HI)
            _ring(c, cx, cy, 4, CYAN_HI, 1, dash=8)
        elif f == 1:
            star4(c, cx, cy, 10, WHITE, GOLD_HI)
            for k in range(8):
                a = math.radians(k * 45 + 22)
                c.px(cx + math.cos(a) * 7, cy + math.sin(a) * 7, WHITE)
                c.px(cx + math.cos(a) * 8, cy + math.sin(a) * 8, CYAN_HI)
            _ring(c, cx, cy, 6, CYAN_HI, 2)
            _ring(c, cx, cy, 9, CYAN_MID, 1, dash=12)
        elif f == 2:
            star4(c, cx, cy, 7, CYAN_HI, CYAN)
            _ring(c, cx, cy, 11, CYAN_HI, 1, dash=12)
            _ring(c, cx, cy, 8, _a(CYAN, 190), 1, dash=8)
            for k in range(8):
                a = math.radians(k * 45)
                c.px(cx + math.cos(a) * 13, cy + math.sin(a) * 13, GOLD_HI)
        elif f == 3:
            star4(c, cx, cy, 4, CYAN_HI, CYAN)
            _ring(c, cx, cy, 14, _a(CYAN, 190), 1, dash=8)
            _ring(c, cx, cy, 11, _a(CYAN_MID, 140), 1, dash=6, phase=15)
            for k in range(6):
                a = math.radians(k * 60 + 15)
                c.px(cx + math.cos(a) * (15 + (k % 2) * 2), cy + math.sin(a) * (15 + (k % 2) * 2), _a(GOLD_HI, 200))
        else:
            _ring(c, cx, cy, 15, _a(CYAN_MID, 120), 1, dash=6)
            for k in range(6):
                a = math.radians(k * 60 + 30)
                c.px(cx + math.cos(a) * (13 + (k % 3) * 2), cy + math.sin(a) * (13 + (k % 3) * 2), _a(CYAN, 150))
            c.px(cx, cy, _a(CYAN_HI, 120))
        frames.append(c.to_pil())
    return frames


# ---------------------------------------------------------------------------
# enemy death motes (48x48, 6 frames)
# ---------------------------------------------------------------------------
def death_motes():
    frames = []
    rng = random.Random(77)
    parts = [(rng.uniform(0, math.tau), rng.uniform(0.5, 1.5), rng.uniform(0, 4), rng.choice((1, 1, 2))) for _ in range(26)]
    for f in range(6):
        c = Canvas(48, 48)
        cx, cy = 24, 30
        if f <= 2:
            _ring(c, cx, cy, 5 + f * 4, _a(VIO_HI, 230 - f * 60), 1, dash=10, phase=f * 9)
        # smoke blobs
        for k in range(7):
            a = k / 7 * math.tau + f * 0.4
            r = 4 + f * 3.4
            bx, by = cx + math.cos(a) * r * 0.9, cy - f * 2.2 + math.sin(a) * r * 0.55
            rad = max(1.0, 4.6 - f * 0.6)
            c.ellipse((bx - rad, by - rad * 0.8, bx + rad, by + rad * 0.8), _a(VIO_MID if k % 2 else VIO_DK, 190 - f * 28))
            c.px(bx - rad * 0.3, by - rad * 0.4, _a(VIO, 200 - f * 30))
        # motes rising
        for (a, sp, d, sz) in parts:
            t = f + d
            mx = cx + math.cos(a) * (3 + t * sp * 3.2)
            my = cy + math.sin(a) * 3 - t * 2.6 * sp
            if 0 <= mx < 48 and 0 <= my < 48:
                col = [VIO_HI, CYAN_HI, MAG_HI, WHITE][int(a * 3) % 4]
                c.px(mx, my, _a(col, 255 - f * 34))
                if sz == 2 and f < 3:
                    c.px(mx - 1, my, _a(col, 160 - f * 30)); c.px(mx, my - 1, _a(col, 160 - f * 30))
        if f <= 1:
            glow(c, cx, cy, 12 - f * 3, VIO, 0.34, 3, seed=f + 1)
            star4(c, cx, cy, 5 - f * 2, WHITE, VIO_HI)
        frames.append(c.to_pil())
    return frames


# ---------------------------------------------------------------------------
# heal (32x48, 5 frames)
# ---------------------------------------------------------------------------
def heal():
    frames = []
    rng = random.Random(12)
    cols_x = [8, 12, 16, 20, 24]
    offs = [rng.randint(0, 10) for _ in cols_x]
    for f in range(5):
        c = Canvas(32, 48)
        _ring(c, 16, 42, 5 + f * 2.4, _a(CYAN_HI, 220 - f * 40), 1, squash=0.35, dash=14, phase=f * 6)
        for i, x0 in enumerate(cols_x):
            y = 44 - ((f * 7 + offs[i]) % 34)
            col = [CYAN_HI, WHITE, CYAN, FO["GLOW3"]][i % 4]
            if y > 2:
                c.px(x0, y, col); c.px(x0 - 1, y, col); c.px(x0 + 1, y, col); c.px(x0, y - 1, col); c.px(x0, y + 1, col)
                c.px(x0, y, WHITE)
            y2 = 44 - ((f * 7 + offs[i] + 17) % 40)
            if y2 > 2:
                c.px(x0 + (1 if i % 2 else -1), y2, _a(CYAN_HI, 150))
        for k in range(6):
            a = k * 1.047 + f * 0.5
            px_, py_ = 16 + math.cos(a) * (6 + f * 1.8), 30 + math.sin(a) * (11 + f * 1.2)
            c.px(px_, py_, _a(CYAN_HI if k % 2 else FO["GLOW3"], 230 - f * 30))
        if f in (1, 2):
            glow(c, 16, 30, 14, CYAN_MID, 0.28, 4, seed=f + 2)
            star4(c, 16, 22, 3, WHITE, CYAN_HI)
        frames.append(c.to_pil())
    return frames


# ---------------------------------------------------------------------------
# FREEZE burst (64x64, 6 frames)
# ---------------------------------------------------------------------------
def freeze_burst():
    frames = []
    ICE0, ICE1, ICE2, ICE3, ICE4, ICE5 = [FR[f"ICE{i}"] for i in range(6)]
    for f in range(6):
        c = Canvas(64, 64)
        cx = cy = 32
        if f == 0:
            glow(c, cx, cy, 18, FR["CRYSTAL1"], 0.6, 4, seed=2)
            star4(c, cx, cy, 9, WHITE, ICE5)
            _ring(c, cx, cy, 6, ICE5, 2)
        else:
            r = 7 + f * 4.6
            a_ring = 255 - f * 36
            _ring(c, cx, cy, r, _a(ICE5, a_ring), 2, dash=24, phase=f * 11)
            _ring(c, cx, cy, r - 3, _a(ICE3, a_ring - 40), 1, dash=16, phase=f * 17)
            _ring(c, cx, cy, r + 3, _a(FR["CRYSTAL2"], a_ring - 50), 1, dash=12)
            # radial ice shards
            n = 10
            for k in range(n):
                a = k / n * math.tau + 0.31
                d0 = 4 + f * 3.0
                ln = (10 if k % 2 == 0 else 6) * (1.0 - max(0, f - 3) * 0.3)
                ca, sa = math.cos(a), math.sin(a)
                tx, ty = cx + ca * (d0 + ln), cy + sa * (d0 + ln)
                bx, by = cx + ca * d0, cy + sa * d0
                w = 2.2 if k % 2 == 0 else 1.5
                col = ICE4 if f < 4 else ICE2
                c.poly([(bx - sa * w, by + ca * w), (tx, ty), (bx + sa * w, by - ca * w)], _a(col, 255 - max(0, f - 3) * 60))
                c.line([(bx, by), (tx, ty)], _a(WHITE if f < 3 else ICE5, 255 - max(0, f - 3) * 70), 1)
            if f <= 2:
                star4(c, cx, cy, 8 - f * 2, WHITE, ICE5)
                glow(c, cx, cy, 16 - f * 2, FR["CRYSTAL1"], 0.4, 4, seed=f + 3)
            # snow dust
            rng = random.Random(f + 9)
            for k in range(14):
                a = rng.random() * math.tau; rr = r + rng.uniform(-4, 8)
                c.px(cx + math.cos(a) * rr, cy + math.sin(a) * rr, _a(ICE5, 200 - f * 26))
        frames.append(c.to_pil())
    return frames


# ---------------------------------------------------------------------------
# REWIND ring (64x64, 6 frames)
# ---------------------------------------------------------------------------
def rewind_ring():
    frames = []
    for f in range(6):
        c = Canvas(64, 64)
        cx = cy = 32
        r = 8 + f * 4.2
        fade = 255 if f < 4 else 255 - (f - 3) * 55
        _ring(c, cx, cy, r, _a(VIO_HI, fade), 2)
        _ring(c, cx, cy, r - 4, _a(VIO, fade - 30), 1, dash=18, phase=-f * 14)
        _ring(c, cx, cy, r * 0.62, _a(CYAN_HI, fade - 40), 1, dash=12, phase=f * 18)
        _ring(c, cx, cy, r * 0.34, _a(GOLD_HI, fade - 20), 1, dash=6, phase=-f * 22)
        # clock tick marks, rotating counter-clockwise (backwards in time)
        for k in range(24):
            a = k / 24 * math.tau - f * 0.16
            r0, r1 = r + 2, r + (6 if k % 3 == 0 else 4)
            c.line([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a) * r1, cy + math.sin(a) * r1)], _a(GOLD_HI if k % 3 == 0 else VIO_HI, fade - 20), 1)
        # counter-clockwise arrow heads on the outer ring
        for k in range(2):
            a = f * 0.9 + k * math.pi + 0.6
            tipx, tipy = cx + math.cos(a) * r, cy + math.sin(a) * r
            for da in (-0.16, 0.16):
                c.line([(tipx, tipy), (cx + math.cos(a + da) * (r + 4), cy + math.sin(a + da) * (r + 4))], _a(WHITE, fade), 1)
                c.line([(tipx, tipy), (cx + math.cos(a + da) * (r - 2), cy + math.sin(a + da) * (r - 2))], _a(WHITE, fade), 1)
        # central hourglass glyph
        gs = 1.0 - max(0, f - 3) * 0.25
        h = int(7 * gs); w = int(5 * gs)
        if f < 5 and h >= 2:
            c.line([(cx - w - 2, cy - h - 1), (cx + w + 2, cy - h - 1)], GOLD, 1)
            c.line([(cx - w - 2, cy + h + 1), (cx + w + 2, cy + h + 1)], GOLD, 1)
            c.line([(cx - w, cy - h), (cx, cy), (cx - w, cy + h)], _a(VIO_HI, fade), 1)
            c.line([(cx + w, cy - h), (cx, cy), (cx + w, cy + h)], _a(VIO, fade), 1)
            c.px(cx, cy, WHITE)
            c.px(cx - 1, cy - h + 2, CYAN_HI); c.px(cx - 1, cy + h - 1, CYAN_HI); c.px(cx, cy + h - 2, GOLD_HI)
        if f <= 1:
            glow(c, cx, cy, 12, VIO, 0.36, 3, seed=f + 2)
        # reversed motes spiralling inward
        for k in range(10):
            a = k * 0.63 - f * 0.5
            rr = (34 - f * 4.4) - (k % 3) * 3
            c.px(cx + math.cos(a) * rr, cy + math.sin(a) * rr, _a(VIO_HI if k % 2 else CYAN_HI, fade - 30))
        frames.append(c.to_pil())
    return frames


# ---------------------------------------------------------------------------
# SHIFT phase glitch (48x64, 6 frames)
# ---------------------------------------------------------------------------
def shift_phase():
    frames = []
    for f in range(6):
        c = Canvas(48, 64)
        spread = (0, 3, 5, 8, 11, 14)[f]
        fade = (200, 240, 255, 220, 150, 80)[f]
        # three glitch copies of a standing silhouette
        for copy in (-1, 1, 0):
            ox = copy * spread
            col = MAG if copy < 0 else (CYAN if copy > 0 else VIO_MID)
            hi = MAG_HI if copy < 0 else (CYAN_HI if copy > 0 else VIO_HI)
            if copy == 0 and f >= 4:
                col, hi = _a(col, fade), _a(hi, fade)
            elif copy != 0:
                col, hi = _a(col, fade if f < 4 else fade - 20), _a(hi, fade)
            cx = 24 + ox
            # head / hood
            c.ellipse((cx - 6, 5, cx + 6, 17), col)
            # torso
            c.poly([(cx - 7, 16), (cx + 7, 16), (cx + 9, 34), (cx - 9, 34)], col)
            # cloak flare trailing left
            c.poly([(cx - 7, 18), (cx - 15, 30), (cx - 17, 46), (cx - 9, 42), (cx - 6, 34)], col)
            # legs
            c.poly([(cx - 8, 34), (cx - 1, 34), (cx - 2, 56), (cx - 8, 60), (cx - 10, 44)], col)
            c.poly([(cx + 1, 34), (cx + 8, 34), (cx + 9, 46), (cx + 8, 60), (cx + 2, 56)], col)
            # highlights
            c.line([(cx - 6, 6), (cx - 7, 16)], hi, 1)
            c.line([(cx - 7, 17), (cx - 9, 34)], hi, 1)
            c.px(cx - 2, 11, WHITE if copy == 0 else hi); c.px(cx + 2, 11, WHITE if copy == 0 else hi)
            c.line([(cx - 1, 36), (cx - 2, 54)], hi, 1)
        # horizontal phase scanlines cutting the figure
        for k in range(7):
            y = (k * 9 + f * 5) % 62
            x0 = 30 + ((k * 13 + f * 7) % 10)
            ln = 6 + (k % 3) * 3
            c.line([(x0, y), (x0 + ln, y)], _a(WHITE, 220 - f * 15), 1)
            c.px(x0 - 2, y, CYAN_HI)
        # floating diamond shards
        for k in range(6):
            a = k * 1.047 + f * 0.7
            sx = 24 + math.cos(a) * (14 + f * 1.5)
            sy = 32 + math.sin(a) * (22 + f * 1.0)
            c.px(sx, sy, _a(MAG_HI if k % 2 else CYAN_HI, 240 - f * 24))
            c.px(sx - 1, sy, _a(MAG if k % 2 else CYAN, 200 - f * 24))
            c.px(sx + 1, sy, _a(CYAN if k % 2 else MAG, 200 - f * 24))
        glow(c, 24, 32, 20, VIO if f % 2 == 0 else MAG_MID, 0.20 * (1 - f * 0.12), 3, seed=f + 3)
        frames.append(c.to_pil())
    return frames


# ---------------------------------------------------------------------------
# BREAK shockwave (64x64, 6 frames)
# ---------------------------------------------------------------------------
def break_shockwave():
    frames = []
    rng = random.Random(33)
    shards = [(rng.random() * math.tau, rng.uniform(0.55, 1.0), rng.choice((1, 2)), rng.choice((GOLD_HI, MAG_HI, CYAN_HI, VIO_HI))) for _ in range(18)]
    for f in range(6):
        c = Canvas(64, 64)
        cx = cy = 32
        r = 8 + f * 4.6
        fade = 255 if f < 4 else 255 - (f - 3) * 60
        if f == 0:
            star4(c, cx, cy, 11, WHITE, GOLD_HI)
            _ring(c, cx, cy, 6, GOLD_HI, 2, dash=10)
            glow(c, cx, cy, 20, GOLD, 0.4, 4, seed=2)
        else:
            _ring(c, cx, cy, r, _a(GOLD_HI, fade), 2, dash=16, phase=f * 13)
            _ring(c, cx, cy, r + 3, _a(CRIM, fade - 40), 1, dash=26, phase=-f * 9)
            _ring(c, cx, cy, r - 4, _a(VIO, fade - 30), 1, dash=10, phase=f * 21)
            # fracture spikes radiating
            for k in range(12):
                a = k / 12 * math.tau + 0.26
                d0 = max(2, r - 6)
                d1 = r + (6 if k % 2 == 0 else 3) * (1.0 - max(0, f - 3) * 0.4)
                c.line([(cx + math.cos(a) * d0, cy + math.sin(a) * d0), (cx + math.cos(a) * d1, cy + math.sin(a) * d1)], _a(GOLD_HI if k % 2 == 0 else MAG_HI, fade), 1)
            # flying glass shards
            for (a, sp, sz, col) in shards:
                d = 4 + (f + 0.5) * 5.4 * sp
                px_, py_ = cx + math.cos(a) * d, cy + math.sin(a) * d
                c.px(px_, py_, _a(col, 250 - f * 30))
                if sz == 2 and f < 4:
                    c.px(px_ + 1, py_, _a(col, 200 - f * 30)); c.px(px_, py_ + 1, _a(WHITE, 220 - f * 30))
            if f == 1:
                star4(c, cx, cy, 7, WHITE, MAG_HI)
        frames.append(c.to_pil())
    return frames


# ---------------------------------------------------------------------------
# temporal explosion (64x64, 8 frames)
# ---------------------------------------------------------------------------
def temporal_explosion():
    frames = []
    rng = random.Random(51)
    shards = [(rng.random() * math.tau, rng.uniform(0.5, 1.05), rng.choice((VIO_HI, CYAN_HI, MAG_HI, WHITE, GOLD_HI))) for _ in range(26)]
    for f in range(8):
        c = Canvas(64, 64)
        cx = cy = 32
        if f == 0:
            glow(c, cx, cy, 24, VIO, 0.5, 5, seed=2)
            star4(c, cx, cy, 12, WHITE, CYAN_HI)
            _ring(c, cx, cy, 7, CYAN_HI, 2)
            star4(c, cx - 10, cy - 8, 3, WHITE, GOLD_HI); star4(c, cx + 11, cy + 7, 3, WHITE, MAG_HI)
        else:
            r = 8 + f * 3.6
            fade = max(30, 255 - f * 30)
            _ring(c, cx, cy, r, _a(CYAN_HI, fade), 2, dash=28, phase=f * 15)
            _ring(c, cx, cy, r + 3, _a(VIO_HI, fade - 30), 1, dash=14, phase=-f * 11)
            _ring(c, cx, cy, r * 0.66, _a(MAG, fade - 50), 1, dash=18, phase=f * 23)
            _ring(c, cx, cy, r * 0.34, _a(GOLD_HI, fade - 40), 1, dash=8, phase=-f * 17)
            for (a, sp, col) in shards:
                d = 5 + f * 3.9 * sp
                if d < 34:
                    px_, py_ = cx + math.cos(a) * d, cy + math.sin(a) * d
                    c.px(px_, py_, _a(col, max(40, 250 - f * 26)))
                    if sp > 0.8 and f < 5:
                        c.px(px_ - 1, py_, _a(col, 170 - f * 25)); c.px(px_, py_ + 1, _a(col, 170 - f * 25))
            if f <= 2:
                glow(c, cx, cy, 26 - f * 3, CYAN_MID if f % 2 else MAG_MID, 0.34 - f * 0.08, 4, seed=f + 3)
                star4(c, cx, cy, 11 - f * 3, WHITE, CYAN_HI)
            elif f <= 4:
                _ring(c, cx, cy, r * 0.45, _a(WHITE, fade - 60), 1, dash=6)
        frames.append(c.to_pil())
    return frames


# ---------------------------------------------------------------------------
# projectiles (16x16, 4 frames loop)
# ---------------------------------------------------------------------------
def projectile_orb():
    frames = []
    for f in range(4):
        c = Canvas(16, 16)
        glow(c, 8, 8, 7, MAG_MID, 0.5, 3, seed=f + 1)
        c.ellipse((4, 4, 11, 11), MAG_MID)
        c.ellipse((5, 5, 10, 10), MAG)
        c.ellipse((6, 6, 9, 9), MAG_HI)
        c.px(6, 6, WHITE); c.px(7, 6, WHITE); c.px(6, 7, WHITE)
        c.px(10, 10, VIO_MID); c.px(11, 11, VIO_DK)
        for k in range(3):
            a = f * 1.571 + k * 2.094
            px_, py_ = 8 + math.cos(a) * 6.4, 8 + math.sin(a) * 6.4
            c.px(px_, py_, VIO_HI if k % 2 else CYAN_HI)
        frames.append(c.to_pil())
    return frames


def projectile_timebolt():
    frames = []
    for f in range(4):
        c = Canvas(16, 16)
        c.poly([(3, 8), (8, 5), (14, 8), (8, 11)], CYAN_MID)
        c.poly([(5, 8), (9, 6), (14, 8), (9, 10)], CYAN)
        c.line([(6, 8), (13, 8)], CYAN_HI, 1)
        c.line([(8, 8), (12, 8)], WHITE, 1)
        c.px(1, 8, _a(CYAN_MID, 150)); c.px(2, 7, _a(CYAN, 180)); c.px(2, 9, _a(CYAN, 180))
        c.px(5, 7, CYAN_HI); c.px(5, 9, CYAN_HI)
        for k in range(3):
            px_ = 3 + ((f + k) * 3) % 11
            py_ = 5 if k % 2 else 11
            c.px(px_, py_, _a(CYAN_HI if k % 2 else MAG_HI, 220 - k * 40))
        frames.append(c.to_pil())
    return frames


# ---------------------------------------------------------------------------
# boss slam & boss nova
# ---------------------------------------------------------------------------
def boss_slam():
    frames = []
    rng = random.Random(91)
    debris = [(rng.uniform(-1, 1), rng.uniform(0.5, 1.0), rng.choice((CRIM_HI, GOLD_HI, CRIM, GOLD))) for _ in range(26)]
    for f in range(6):
        c = Canvas(96, 48)
        cx, ground = 48, 42
        rx = 8 + f * 7.4
        fade = 255 if f < 4 else 255 - (f - 3) * 65
        # ground shock arcs
        _ring(c, cx, ground, rx, _a(CRIM_HI, fade), 3, a0=180, a1=360, squash=0.42)
        _ring(c, cx, ground, rx + 3, _a(GOLD_HI, fade - 30), 1, a0=180, a1=360, squash=0.42, dash=16, phase=f * 12)
        _ring(c, cx, ground, max(1, rx - 5), _a(CRIM, fade - 40), 1, a0=180, a1=360, squash=0.42, dash=10, phase=-f * 8)
        if f == 0:
            star4(c, cx, ground - 4, 9, WHITE, GOLD_HI)
            glow(c, cx, ground, 22, CRIM, 0.4, 4, seed=2)
        # debris spat up
        for (dirx, sp, col) in debris:
            dx = dirx * (5 + f * 8.4 * sp)
            dy = -(6 + f * 5.2 * sp) * (1.0 - min(1.0, f * 0.14)) - 2 * (1 - abs(dirx))
            px_, py_ = cx + dx, ground + dy
            if 0 <= px_ < 96 and 2 <= py_ < 48:
                c.px(px_, py_, _a(col, max(40, 250 - f * 28)))
                if sp > 0.75 and f < 4:
                    c.px(px_ + 1, py_, _a(col, 180 - f * 30))
        # ground dust
        for k in range(10):
            dx = (k - 4.5) * rx * 0.22
            c.px(cx + dx, ground + 1 + (k % 2), _a(F["STONE2"], fade - 40))
        frames.append(c.to_pil())
    return frames


def boss_nova():
    frames = []
    for f in range(6):
        c = Canvas(80, 80)
        cx = cy = 40
        r = 6 + f * 6.2
        fade = 255 if f < 4 else 255 - (f - 3) * 60
        if f == 0:
            glow(c, cx, cy, 18, CRIM, 0.5, 4, seed=2)
            star4(c, cx, cy, 10, WHITE, CRIM_HI)
        _ring(c, cx, cy, r, _a(CRIM_HI, fade), 3, dash=22, phase=f * 14)
        _ring(c, cx, cy, r + 4, _a(CRIM, fade - 30), 2, dash=14, phase=-f * 10)
        _ring(c, cx, cy, r * 0.6, _a(GOLD_HI, fade - 50), 1, dash=10, phase=f * 20)
        _ring(c, cx, cy, max(1, r - 6), _a(CRIM_D, fade - 60), 1, dash=8)
        for k in range(16):
            a = k / 16 * math.tau + f * 0.12
            px_, py_ = cx + math.cos(a) * (r + 7), cy + math.sin(a) * (r + 7)
            c.px(px_, py_, _a(GOLD_HI if k % 2 else CRIM_HI, fade - 20))
        if 1 <= f <= 3:
            star4(c, cx, cy, 9 - f * 2, WHITE, CRIM_HI)
            glow(c, cx, cy, 14 - f, CRIM, 0.3 - f * 0.06, 3, seed=f + 3)
        frames.append(c.to_pil())
    return frames


# ---------------------------------------------------------------------------
# particles (16x16, 4 frames)
# ---------------------------------------------------------------------------
def _puff_frames(cols, spread=4.0, rise=0.0, grav=0.0, seed=1, n=6, size=1.6):
    frames = []
    rng = random.Random(seed)
    seeds = [(rng.random() * math.tau, rng.uniform(0.5, 1.0), rng.uniform(0, 1.4), rng.choice((1, 1, 2)), rng.randint(0, 3)) for _ in range(n)]
    for f in range(4):
        c = Canvas(16, 16)
        for (a, sp, delay, sz, ci) in seeds:
            t = f + delay
            px_ = 8 + math.cos(a) * t * spread * sp * 0.6
            py_ = 9 + math.sin(a) * t * spread * sp * 0.42 - t * rise * sp + grav * t * t * 0.5
            col = cols[ci % len(cols)]
            al = 255 - f * 52
            c.px(px_, py_, _a(col, al))
            if sz == 2 and f < 3:
                c.px(px_ - 1, py_, _a(col, al - 40)); c.px(px_, py_ - 1, _a(col, al - 40))
            if f <= 1 and sz == 2:
                c.px(px_ + 1, py_, _a(WHITE, al - 60))
        frames.append(c.to_pil())
    return frames


def particles_dust():
    return _puff_frames([F["STONE3"], F["STONE2"], F["DUSK1"], F["STONE4"]], spread=5.0, seed=4, n=7, size=2)


def particles_embers():
    frames = []
    rng = random.Random(8)
    pts = [(rng.randint(2, 13), rng.randint(4, 12), rng.randint(0, 3), rng.choice((D["LAVA2"], D["LAVA3"], D["LAVA4"], GOLD_HI))) for _ in range(8)]
    for f in range(4):
        c = Canvas(16, 16)
        for (x, y, ph, col) in pts:
            yy = (y - (f + ph) * 1.6) % 16
            c.px(x + ((f + ph) % 2), yy, _a(col, 255 - (f * 46) % 180))
            c.px(x + ((f + ph) % 2), (yy + 1) % 16, _a(D["LAVA1"], 190 - f * 30))
        frames.append(c.to_pil())
    return frames


def particles_frost():
    frames = []
    rng = random.Random(14)
    pts = [(rng.randint(2, 13), rng.randint(2, 12), rng.randint(0, 3), rng.choice((FR["ICE5"], FR["ICE3"], FR["CRYSTAL3"], WHITE))) for _ in range(7)]
    for f in range(4):
        c = Canvas(16, 16)
        for i, (x, y, ph, col) in enumerate(pts):
            yy = (y + (f + ph) * 1.5) % 15 + 1
            xx = (x + (f + ph) * (1 if i % 2 else -1)) % 16
            c.px(xx, yy, _a(col, 255 - f * 40))
            if i % 3 == 0:
                c.px(xx - 1, yy, _a(col, 170 - f * 30)); c.px(xx + 1, yy, _a(col, 170 - f * 30))
                c.px(xx, yy - 1, _a(col, 170 - f * 30)); c.px(xx, yy + 1, _a(col, 170 - f * 30))
        frames.append(c.to_pil())
    return frames


def particles_motes():
    frames = []
    for f in range(4):
        c = Canvas(16, 16)
        for k, (x, y, col) in enumerate(((4, 12, CYAN_HI), (9, 9, VIO_HI), (12, 13, MAG_HI), (6, 6, GOLD_HI), (11, 4, CYAN_HI))):
            yo = (y - f * 2 - k) % 16
            _spark(c, x, yo, col, WHITE if k % 2 == 0 else col)
        frames.append(c.to_pil())
    return frames


def generate_all():
    out = {}
    once = {"play_once": True}

    def add(key, name, fn, fps, tags=None, category="Effects"):
        frames = fn()
        n = len(frames)
        out[key] = {"name": name, "category": category, "frames": frames, "fps": fps, "cols": n,
                    "frame_size": frames[0].size, "tags": tags or {"loop": list(range(n))}}

    add("vfx_sword_trail", "Sword Trail", sword_trail, 24, tags=once)
    add("vfx_hit_spark", "Impact Spark", hit_spark, 22, tags=once)
    add("vfx_death_motes", "Enemy Death Motes", death_motes, 12, tags=once)
    add("vfx_heal", "Heal Aura", heal, 12, tags=once)
    add("vfx_freeze_burst", "Freeze Burst", freeze_burst, 11, tags=once)
    add("vfx_rewind_ring", "Rewind Ring", rewind_ring, 10, tags=once)
    add("vfx_shift_phase", "Shift Phase", shift_phase, 13, tags=once)
    add("vfx_break_shockwave", "Break Shockwave", break_shockwave, 12, tags=once)
    add("vfx_temporal_explosion", "Temporal Explosion", temporal_explosion, 13, tags=once)
    add("vfx_projectile_orb", "Void Orb Projectile", projectile_orb, 10)
    add("vfx_projectile_timebolt", "Time Bolt Projectile", projectile_timebolt, 12)
    add("vfx_boss_slam", "Boss Ground Slam", boss_slam, 12, tags=once)
    add("vfx_boss_nova", "Boss Nova", boss_nova, 11, tags=once)
    add("vfx_dust", "Dust Particles", particles_dust, 10, tags=once)
    add("vfx_embers", "Ember Particles", particles_embers, 9, tags=once)
    add("vfx_frost", "Frost Particles", particles_frost, 9, tags=once)
    add("vfx_motes", "Time Mote Particles", particles_motes, 9, tags=once)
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
    # board: large sheets at 2x stacked
    big = ["vfx_sword_trail", "vfx_hit_spark", "vfx_death_motes", "vfx_heal", "vfx_freeze_burst", "vfx_rewind_ring",
           "vfx_shift_phase", "vfx_break_shockwave", "vfx_temporal_explosion", "vfx_projectile_orb", "vfx_projectile_timebolt",
           "vfx_boss_slam", "vfx_boss_nova", "vfx_dust", "vfx_embers", "vfx_frost", "vfx_motes"]
    W = 1040
    x = y = 6; rowh = 0
    board = Image.new("RGBA", (W, 1400), (22, 18, 40, 255))
    for k in big:
        v = res[k]
        s = render_sheet(v["frames"], v["cols"])
        s2 = s.resize((s.width * 2, s.height * 2), Image.NEAREST)
        if x + s2.width + 6 > W:
            x = 6; y += rowh + 6; rowh = 0
        board.alpha_composite(s2, (x, y))
        x += s2.width + 6; rowh = max(rowh, s2.height)
    board = board.crop((0, 0, W, y + rowh + 6))
    board.save(os.path.join(out_dir, "vfx_board.png"))
    print("vfx ok", len(res), round(time.time() - t0, 2), "s", board.size)
