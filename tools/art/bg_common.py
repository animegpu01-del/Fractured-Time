"""Shared helpers for FRACTURED TIME parallax backgrounds (480x270, horizontally tileable)."""
from __future__ import annotations

import math
import random

import numpy as np
from PIL import Image, ImageDraw

from .pixelkit import Canvas, glow, star4, with_alpha

W, H = 480, 270
BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], dtype=np.float32) / 16.0


# ---------------------------------------------------------------------------
# gradients, fog, translucent shapes
# ---------------------------------------------------------------------------
def band_grad(stops, w=W, h=H, sharp=1.0) -> Canvas:
    """Opaque vertical gradient built only from the given stop colours + ordered dither."""
    ts = [s[0] for s in stops]
    cols = [np.array(s[1][:3], dtype=np.uint8) for s in stops]
    ys = np.arange(h) / max(1, h - 1)
    pos = np.interp(ys, ts, np.arange(len(stops)))
    i0 = np.floor(pos).astype(int)
    i1 = np.minimum(i0 + 1, len(stops) - 1)
    f = np.clip((pos - i0) * sharp, 0, 1)[:, None]
    bm = np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    arr = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        m = bm[y] < f[y, 0]
        arr[y, :, :3] = np.where(m[:, None], cols[i1[y]], cols[i0[y]])
    arr[..., 3] = 255
    c = Canvas(w, h)
    c.set_arr(arr)
    return c


def blend_px(c: Canvas, x: int, y: int, col, a: int = 255) -> None:
    """Src-over composite a single pixel (alpha-aware for both opaque and transparent layers)."""
    x, y = int(x), int(y)
    if not (0 <= x < c.w and 0 <= y < c.h):
        return
    r, g, b, da = c.img.getpixel((x, y))
    if da == 0:
        c.img.putpixel((x, y), (col[0], col[1], col[2], a))
    elif da == 255 or a == 255:
        sa = a / 255.0
        nr = col[0] * sa + r * (1 - sa)
        ng = col[1] * sa + g * (1 - sa)
        nb = col[2] * sa + b * (1 - sa)
        c.img.putpixel((x, y), (int(nr), int(ng), int(nb), da))
    else:
        sa = a / 255.0
        dfa = da / 255.0
        oa = sa + dfa * (1 - sa)
        nr = (col[0] * sa + r * dfa * (1 - sa)) / oa
        ng = (col[1] * sa + g * dfa * (1 - sa)) / oa
        nb = (col[2] * sa + b * dfa * (1 - sa)) / oa
        c.img.putpixel((x, y), (int(nr), int(ng), int(nb), int(oa * 255)))


def fog(c: Canvas, y0: int, y1: int, col, alpha: int, density: float = 0.35, seed: int = 0, x0: int = 0, x1: int | None = None) -> None:
    """Banded, dithered mist strip."""
    rng = random.Random(seed)
    x1 = W if x1 is None else x1
    mid = (y0 + y1) / 2.0
    half = max(1.0, (y1 - y0) / 2.0)
    for y in range(y0, y1 + 1):
        p = density * (1.0 - abs(y - mid) / half) ** 0.8
        if p <= 0:
            continue
        for x in range(x0, x1):
            if rng.random() < p:
                blend_px(c, x, y, col, alpha)


def tint_poly(c: Canvas, pts, col, alpha: int, density: float = 1.0, seed: int = 0) -> None:
    """Rasterize a polygon and dither-composite it (light shafts, nebulae, molten glow...)."""
    mask = Image.new("L", (c.w, c.h), 0)
    ImageDraw.Draw(mask).polygon([(int(round(p[0])), int(round(p[1]))) for p in pts], fill=255)
    m = np.asarray(mask) > 0
    ys, xs = np.nonzero(m)
    if density >= 1.0:
        for y, x in zip(ys, xs):
            blend_px(c, int(x), int(y), col, alpha)
        return
    rng = random.Random(seed)
    for y, x in zip(ys, xs):
        if rng.random() < density:
            blend_px(c, int(x), int(y), col, alpha)


def hline_fade(c: Canvas, y: int, x0: int, x1: int, col, a0: int, a1: int, density: float = 1.0, seed: int = 0) -> None:
    rng = random.Random(seed + y * 7)
    n = max(1, x1 - x0)
    for x in range(x0, x1 + 1):
        t = (x - x0) / n
        a = int(a0 + (a1 - a0) * t)
        if a <= 0:
            continue
        if density < 1.0 and rng.random() > density:
            continue
        blend_px(c, x, y, col, a)


# ---------------------------------------------------------------------------
# stars
# ---------------------------------------------------------------------------
def add_stars(c: Canvas, seed: int, n: int, y_max: int, dim, mid, bright, big: int = 5, y_min: int = 0, opaque: bool = False) -> None:
    """Scatter stars across [0,W) with horizontal wrap. opaque=True keeps alpha=255 (sky layer)."""
    rng = random.Random(seed)
    for k in range(n):
        x = rng.randint(0, W - 1)
        y = rng.randint(y_min, y_max)
        r = rng.random()
        col = dim if r < 0.62 else (mid if r < 0.92 else bright)
        is_big = r > 0.975
        for ox in (-W, 0, W):
            if is_big:
                # plus-shaped twinkle
                for dx, dy, cc in ((0, 0, bright), (1, 0, mid), (-1, 0, mid), (0, 1, mid), (0, -1, mid),
                                   (2, 0, dim), (-2, 0, dim), (0, 2, dim), (0, -2, dim)):
                    if opaque:
                        c.px(x + ox + dx, y + dy, cc)
                    else:
                        c.px(x + ox + dx, y + dy, with_alpha(cc, 255 if abs(dx) + abs(dy) == 0 else 190))
            else:
                c.px(x + ox, y, col)
                if k % 7 == 0:
                    c.px(x + ox + 1, y, dim)


# ---------------------------------------------------------------------------
# periodic ridges (seamless across the wrap)
# ---------------------------------------------------------------------------
def periodic_ridge(rng: random.Random, n: int, base: float, amp: float,
                   harmonics=((1, 0.5), (2, 0.28), (3, 0.16), (5, 0.08)), bias: float = 0.0) -> list[float]:
    ph = [rng.random() * math.tau for _ in harmonics]
    out = []
    for i in range(n):
        t = i / n
        v = sum(a * math.sin(math.tau * h * t + p) for (h, a), p in zip(harmonics, ph))
        out.append(base - bias - v * amp)
    return out


def ridge_y(ys: list[float], x: float, w: int = W) -> float:
    n = len(ys)
    t = (x % w) / w * n
    i = int(t) % n
    j = (i + 1) % n
    f = t - int(t)
    return ys[j] if f > 0.5 else ys[i]


def draw_ridge(c: Canvas, ys: list[float], col, rim=None, rim2=None, bottom: int | None = None,
               shade=None, shade_depth: int = 0) -> None:
    """Fill columns below a periodic ridge, with optional dithered rim & under-shade."""
    bottom = c.h - 1 if bottom is None else bottom
    n = len(ys)
    for x in range(c.w):
        t = x / c.w * n
        i = int(t) % n
        j = (i + 1) % n
        y0 = int(round(ys[j] if (t - int(t)) > 0.5 else ys[i]))
        c.rect((x, y0, x, bottom), col)
        if rim is not None:
            c.px(x, y0, rim if (x * 5 + y0) % 3 else (rim2 or rim))
            if rim2 is not None and x % 4 == 0:
                c.px(x, y0 + 1, rim2)
        if shade is not None and shade_depth:
            for k in range(1, shade_depth + 1):
                if (x + k) % 2 == 0:
                    c.px(x, y0 + k, shade)


# ---------------------------------------------------------------------------
# sky elements
# ---------------------------------------------------------------------------
def cloud(c: Canvas, x: float, y: float, w: float, h: float, col, hi=None, lo=None, dx: float = 0, seed: int = 1) -> None:
    rng = random.Random(seed)
    cx0 = x + dx
    n = max(4, int(w // 11))
    bumps = []
    for k in range(n):
        u = (k + 0.5) / n
        env = math.sin(u * math.pi) ** 0.7
        cx = cx0 + u * w
        bump = h * (0.35 + 0.65 * rng.random()) * env
        rx = w / n * (0.8 + rng.random() * 0.5)
        bumps.append((cx, rx, bump))
        c.ellipse((cx - rx, y - bump * 0.55, cx + rx, y + h * 0.42), col)
    c.rect((cx0 + w * 0.08, y, cx0 + w * 0.92, y + h * 0.4), col)
    if lo:
        c.line([(cx0 + w * 0.06, y + h * 0.42), (cx0 + w * 0.94, y + h * 0.42)], lo, 2)
        for k in range(n // 2):
            qx = cx0 + w * (0.12 + 0.76 * rng.random())
            c.line([(qx, y + h * 0.42 + 2), (qx + w * 0.08, y + h * 0.42 + 2)], lo, 1)
    if hi:
        for (cx, rx, bump) in bumps:
            if rng.random() < 0.72:
                c.line([(cx - rx * 0.45, y - bump * 0.62), (cx + rx * 0.1, y - bump * 0.78)], hi, 1)
                c.line([(cx + rx * 0.2, y - bump * 0.7), (cx + rx * 0.55, y - bump * 0.5)], hi, 1)
            if rng.random() < 0.4:
                c.px(cx - rx * 0.2, y - bump * 0.86, hi)


# ---------------------------------------------------------------------------
# vegetation & architecture helpers
# ---------------------------------------------------------------------------
def dead_tree(c: Canvas, x: float, base_y: float, h: float, col, dx: float = 0, lean: float = 0.0,
              seed: int = 1, thick: int = 4, depth_max: int = 4, twig=None) -> None:
    rng = random.Random(seed)

    def branch(px, py, ang, ln, th, depth):
        if ln < 3.2 or depth > depth_max:
            return
        nx = px + math.cos(ang) * ln
        ny = py + math.sin(ang) * ln
        c.line([(px, py), (nx, ny)], col, max(1, int(round(th))) if th >= 1.5 else 1)
        if depth >= depth_max - 1 and twig is not None:
            c.px(nx, ny, twig)
        kids = 1 + (1 if depth % 2 == 0 else 0)
        for k in range(kids):
            side = -1 if (k + depth) % 2 == 0 else 1
            a2 = ang + side * rng.uniform(0.38, 0.85)
            branch(nx, ny, a2, ln * rng.uniform(0.58, 0.74), th * 0.62, depth + 1)
        if depth <= 1:
            branch(nx, ny, ang + rng.uniform(-0.22, 0.22), ln * rng.uniform(0.6, 0.72), th * 0.7, depth + 1)

    branch(x + dx, base_y, -math.pi / 2 + lean, h * 0.4, thick, 0)


def pine(c: Canvas, x: float, base_y: float, h: float, col, hi=None, snow=None, dx: float = 0, tiers: int = 4, w: float | None = None) -> None:
    cx = x + dx
    w = w or h * 0.48
    c.rect((cx - max(1, w * 0.05), base_y - h * 0.2, cx + max(1, w * 0.05), base_y), col)
    for k in range(tiers):
        t0 = k / tiers
        top_y = base_y - h + t0 * h * 0.74
        bot_y = base_y - h + (k + 1.35) / tiers * h * 0.74
        half = (w * 0.5) * (0.3 + 0.7 * (k + 1) / tiers)
        c.poly([(cx, top_y), (cx + half, bot_y), (cx + half * 0.45, bot_y - 1.5), (cx - half * 0.45, bot_y - 1.5), (cx - half, bot_y)], col)
        c.poly([(cx, top_y), (cx + half, bot_y), (cx + half * 0.45, bot_y - 1.5)], col)
        if hi is not None:
            c.line([(cx, top_y + 1), (cx + half * 0.42, bot_y - 3)], hi, 1)
        if snow is not None:
            c.line([(cx, top_y + 1), (cx - half * 0.5, bot_y - 3)], snow, 1)
            c.line([(cx + half * 0.1, top_y + (bot_y - top_y) * 0.45), (cx + half * 0.6, top_y + (bot_y - top_y) * 0.8)], snow, 1)


def foliage(c: Canvas, cx: float, cy: float, rx: float, ry: float, col, hi=None, lo=None, dx: float = 0,
            seed: int = 0, n: int | None = None) -> None:
    """Lumpy leaf canopy blob with highlight / shadow lobes and ragged edge pixels."""
    rng = random.Random(seed)
    cx += dx
    n = n or max(4, int(rx * ry / 170))
    c.ellipse((cx - rx, cy - ry * 0.75, cx + rx, cy + ry * 0.75), col)
    lobes = []
    for k in range(n):
        ang = rng.random() * math.tau
        rr = rng.random() ** 0.6
        bx = cx + math.cos(ang) * rx * 0.9 * rr
        by = cy + math.sin(ang) * ry * 0.68 * rr
        r = rng.uniform(ry * 0.26, ry * 0.52)
        lobes.append((bx, by, r))
        c.ellipse((bx - r, by - r * 0.82, bx + r, by + r * 0.82), col)
    for (bx, by, r) in lobes:
        if hi is not None and by < cy + ry * 0.1 and rng.random() < 0.72:
            c.ellipse((bx - r * 0.55, by - r * 0.62, bx + r * 0.15, by - r * 0.12), hi)
            if rng.random() < 0.4:
                c.px(bx - r * 0.3, by - r * 0.7, hi)
        if lo is not None and by > cy and rng.random() < 0.65:
            c.ellipse((bx - r * 0.35, by + r * 0.15, bx + r * 0.55, by + r * 0.55), lo)
    for k in range(int(n * 2.2)):
        ang = rng.random() * math.tau
        bx = cx + math.cos(ang) * rx * 1.05
        by = cy + math.sin(ang) * ry * 0.86
        c.px(bx, by, col)
        if hi is not None and rng.random() < 0.25:
            c.px(bx, by - 1, hi)
        if lo is not None and rng.random() < 0.25:
            c.px(bx, by + 1, lo)


def tower(c: Canvas, x: float, base_y: float, w: float, h: float, col, hi=None, lo=None, roof=None,
          roof_h: float = 0, spire: bool = True, crenels: int = 0, wins=(), win_col=None, win_col2=None,
          dx: float = 0, banner=None, bands: int = 0, band_col=None, skirt: float = 0.0) -> None:
    """Generic silhouette tower. wins = [(ox, oy, ww, wh, lit 0..3)] relative to tower centre & top."""
    cx = x + dx
    x0, x1 = cx - w / 2.0, cx + w / 2.0
    top = base_y - h
    if skirt:
        c.poly([(x0 - skirt, base_y), (x0, base_y - h * 0.32), (x1, base_y - h * 0.32), (x1 + skirt, base_y)], col)
    c.rect((x0, top, x1, base_y), col)
    if hi is not None:
        c.line([(x0, top), (x0, base_y)], hi, 1)
        if w > 10:
            c.line([(x0 + 2, top + 2), (x0 + 2, base_y)], hi, 1)
    if lo is not None and w > 8:
        c.rect((x1 - 2, top, x1, base_y), lo)
    if band_col is not None:
        for k in range(bands):
            by = top + h * (k + 1) / (bands + 1)
            c.line([(x0 - 1, by), (x1 + 1, by)], band_col, 2)
            c.line([(x0 - 1, by + 2), (x1 + 1, by + 2)], lo or col, 1)
    if crenels:
        mw = w / (crenels * 2 - 1)
        for k in range(crenels):
            mx = x0 - 1 + k * mw * 2
            c.rect((mx, top - 5, mx + mw, top), col)
            if hi is not None:
                c.px(mx, top - 5, hi)
        if hi is not None:
            c.line([(x0, top - 1), (x1, top - 1)], hi, 1)
    if roof is not None and roof_h > 0:
        if spire:
            c.poly([(x0 - max(2, w * 0.16), top - (5 if crenels else 0)), (cx, top - roof_h), (x1 + max(2, w * 0.16), top - (5 if crenels else 0))], roof)
            if hi is not None:
                c.line([(x0 - max(2, w * 0.16) + 1, top - (5 if crenels else 0)), (cx, top - roof_h)], hi, 1)
                c.px(cx, top - roof_h - 1, hi)
                c.line([(cx, top - roof_h - 1), (cx, top - roof_h - 6)], hi, 1)
        else:
            c.poly([(x0 - 2, top), (x0 + w * 0.2, top - roof_h), (x1 - w * 0.2, top - roof_h), (x1 + 2, top)], roof)
            if hi is not None:
                c.line([(x0 - 1, top - 1), (x0 + w * 0.2, top - roof_h)], hi, 1)
    for (ox, oy, ww, wh, lit) in wins:
        wx, wy = cx + ox - ww / 2.0, top + oy
        # pointed window
        c.rect((wx, wy + 1, wx + ww - 1, wy + wh - 1), (win_col or col))
        c.px(wx, wy + 1, col)
        c.px(wx + ww - 1, wy + 1, col)
        c.line([(wx + (ww - 1) / 2.0, wy - 1), (wx + 1, wy + 1)], (win_col or col), 1)
        c.line([(wx + (ww - 1) / 2.0 + 1, wy - 1), (wx + ww - 2, wy + 1)], (win_col or col), 1)
        if lit >= 2 and win_col2 is not None:
            c.px(wx + (ww - 1) / 2.0, wy + 2, win_col2)
            c.line([(wx + (ww - 1) / 2.0, wy + 2), (wx + (ww - 1) / 2.0, wy + wh - 2)], col, 1)
    if banner is not None:
        bx = cx
        c.line([(bx - 3, top + 6), (bx + 3, top + 6)], banner, 2)
        c.poly([(bx - 2.5, top + 7), (bx + 2.5, top + 7), (bx + 2.5, top + 22), (bx, top + 19), (bx - 2.5, top + 22)], banner)
        c.line([(bx - 1, top + 8), (bx - 1, top + 20)], with_alpha((255, 255, 255, 255), 70), 1)


def arch_frame(c: Canvas, x: float, base_y: float, w: float, h: float, col, hi=None, lo=None,
               thickness: float = 4.0, pointed: bool = True, dx: float = 0, jag: int = 0, seed: int = 0,
               cut_col=(0, 0, 0, 0)) -> None:
    """Draw a gothic arch outline (outer filled, inner cut transparent)."""
    cx = x + dx
    x0, x1 = cx - w / 2.0, cx + w / 2.0
    spring = base_y - h * 0.58
    peak = base_y - h

    def shape(a, b, sp, pk):
        if pointed:
            return [(a, base_y), (a, sp), (a + (cx - a) * 0.35, sp - (sp - pk) * 0.45), (cx, pk),
                    (b - (b - cx) * 0.35, sp - (sp - pk) * 0.45), (b, sp), (b, base_y)]
        return [(a, base_y), (a, sp + 2), (a + (cx - a) * 0.08, sp - (sp - pk) * 0.2), (a + (cx - a) * 0.3, pk + (sp - pk) * 0.22),
                (cx, pk), (b - (b - cx) * 0.3, pk + (sp - pk) * 0.22), (b - (b - cx) * 0.08, sp - (sp - pk) * 0.2), (b, sp + 2), (b, base_y)]

    c.poly(shape(x0, x1, spring, peak), col)
    if hi is not None:
        c.line([(x0, base_y), (x0, spring), shape(x0, x1, spring, peak)[2], (cx, peak)], hi, 1)
    if lo is not None:
        c.line([(x1, base_y), (x1, spring)], lo, 2)
    c.poly(shape(x0 + thickness, x1 - thickness, spring + 1, peak + thickness * 1.7), cut_col)
    # capital blocks
    for px_ in (x0, x1):
        c.rect((px_ - 2, spring - 1, px_ + 2, spring + 2), col)
        if hi is not None:
            c.line([(px_ - 2, spring - 1), (px_ + 2, spring - 1)], hi, 1)
    if jag:
        rng = random.Random(seed)
        pts = [(x0 - 2, peak - 2)]
        t = 0.0
        while t < 1.0:
            t += rng.uniform(0.12, 0.25)
            pts.append((x0 - 2 + (x1 - x0 + 4) * min(1.0, t), peak - 2 + rng.uniform(-2, jag)))
        pts += [(x1 + 2, peak - jag - 8), (x1 + 2, peak - 3), (x0 - 2, peak - 3)]
        c.poly(pts, cut_col)


def gear_shape(c: Canvas, cx: float, cy: float, r: float, teeth: int, col, tooth: float | None = None,
               hole: float | None = None, hi=None, lo=None, thick: float | None = None, phase: float = 0.0, dx: float = 0, cut=(0, 0, 0, 0)) -> None:
    cx += dx
    tooth = tooth if tooth is not None else r * 0.22
    thick = thick if thick is not None else r * 0.18
    for k in range(teeth):
        aa = k / teeth * math.tau + phase
        # tooth as a small rotated rectangle-ish poly
        ca, sa = math.cos(aa), math.sin(aa)
        hw = thick * 0.42
        pts = []
        for (rr, off) in ((r - 1, -hw), (r + tooth, -hw * 0.72), (r + tooth, hw * 0.72), (r - 1, hw)):
            pts.append((cx + ca * rr - sa * off, cy + sa * rr + ca * off))
        c.poly(pts, col)
    c.ellipse((cx - r, cy - r, cx + r, cy + r), col)
    if hi is not None:
        c.arc((cx - r + 1, cy - r + 1, cx + r - 1, cy + r - 1), 185, 285, hi, 1)
        for k in range(0, teeth, 2):
            aa = k / teeth * math.tau + phase
            c.px(cx + math.cos(aa) * (r + tooth - 1), cy + math.sin(aa) * (r + tooth - 1), hi)
    if lo is not None:
        c.arc((cx - r + 1, cy - r + 1, cx + r - 1, cy + r - 1), 10, 100, lo, 2)
    hole = hole if hole is not None else r * 0.28
    c.ellipse((cx - hole, cy - hole, cx + hole, cy + hole), cut)
    if hole > 2:
        c.arc((cx - hole, cy - hole, cx + hole, cy + hole), 0, 360, lo or col, 1)
    # spokes
    for k in range(teeth // 2 if teeth >= 8 else 4):
        aa = k / (teeth // 2 if teeth >= 8 else 4) * math.tau + phase * 0.5
        c.line([(cx + math.cos(aa) * hole, cy + math.sin(aa) * hole), (cx + math.cos(aa) * (r - 1), cy + math.sin(aa) * (r - 1))], col, max(2, int(r * 0.08)))


def bubble(c: Canvas, x: float, y: float, r: float, col, hi=None, dx: float = 0) -> None:
    cx = x + dx
    c.arc((cx - r, y - r, cx + r, y + r), 0, 360, col, 1)
    if hi is not None:
        c.px(cx - r * 0.45, y - r * 0.45, hi)
        if r > 2:
            c.px(cx - r * 0.2, y - r * 0.65, hi)
    if r >= 3:
        c.px(cx + r * 0.3, y + r * 0.55, col)


def crystal(c: Canvas, x: float, base_y: float, h: float, w: float, col, hi, lo, glint=None, dx: float = 0, cut=(0, 0, 0, 0)) -> None:
    cx = x + dx
    tip = (cx + w * 0.1, base_y - h)
    c.poly([(cx - w / 2, base_y), (cx - w * 0.42, base_y - h * 0.62), tip, (cx + w * 0.36, base_y - h * 0.7), (cx + w / 2, base_y)], col)
    c.poly([(cx - w / 2, base_y), (cx - w * 0.42, base_y - h * 0.62), tip, (cx + w * 0.05, base_y - h * 0.5), (cx - w * 0.08, base_y)], hi)
    c.poly([(cx + w * 0.05, base_y - h * 0.5), tip, (cx + w * 0.36, base_y - h * 0.7), (cx + w / 2, base_y), (cx + w * 0.12, base_y)], lo)
    if glint is not None:
        c.px(tip[0], tip[1], glint)
        c.px(cx - w * 0.16, base_y - h * 0.55, glint)
        c.px(cx + w * 0.02, base_y - h * 0.3, glint)


def fern(c: Canvas, x: float, base: float, h: float, col, hi=None, sgn: int = 1, seed: int = 0, dx: float = 0, fronds: int = 5) -> None:
    """Silhouette fern / palm frond cluster."""
    rng = random.Random(seed)
    cx = x + dx
    for f in range(fronds):
        ang = -math.pi / 2 + (f - (fronds - 1) / 2.0) * 0.38 + rng.uniform(-0.08, 0.08)
        ln = h * rng.uniform(0.68, 1.0)
        pts = []
        for t in range(0, 13):
            tt = t / 12.0
            px_ = cx + math.cos(ang) * ln * tt + sgn * 0.34 * tt * tt * ln
            py_ = base + math.sin(ang) * ln * tt + 0.22 * tt * tt * ln
            pts.append((px_, py_))
        c.line(pts, col, 1)
        for j in range(2, 12, 1):
            qx, qy = pts[j]
            ll = (1 - j / 12.5) * 6.5 + 1.5
            side = 1 if (j + f) % 2 else -1
            c.line([(qx, qy), (qx - ll, qy + ll * 0.32 + 1.2)], col, 2)
            c.line([(qx, qy), (qx + ll, qy + ll * 0.32 + 1.2)], col, 2)
            if hi is not None:
                c.px(qx - ll * 0.55, qy + 1.0, hi)
                c.px(qx + ll * 0.55, qy + 1.0, hi)
        if hi is not None:
            c.px(pts[-1][0], pts[-1][1], hi)


def wisp(c: Canvas, x: float, y: float, col, hi, r: float = 6.0, seed: int = 1, dx: float = 0, strength: float = 0.55) -> None:
    """Small glowing mote (works on transparent layers)."""
    cx = x + dx
    glow(c, cx, y, r, col, strength, 3, seed=seed)
    c.px(cx, y, hi)
    c.px(cx - 1, y, col)
    c.px(cx + 1, y, col)
    c.px(cx, y - 1, col)
    c.px(cx, y + 1, col)
    if r >= 8:
        c.px(cx - 2, y, with_alpha(col, 170))
        c.px(cx + 2, y, with_alpha(col, 170))
        c.px(cx, y - 2, with_alpha(col, 170))
        c.px(cx, y + 2, with_alpha(col, 170))


def to_layers(render_fn, region: str, factors=(0.06, 0.25, 0.5, 0.85), names=("sky", "far", "mid", "near")):
    """Run a region builder returning 4 Canvases -> dict."""
    canvases = render_fn()
    layers = []
    for k, cv in enumerate(canvases):
        layers.append({"name": f"L{k}_{names[k]}", "image": cv.to_pil(), "parallax": factors[k]})
    return {"region": region, "size": (W, H), "layers": layers}
