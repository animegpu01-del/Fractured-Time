"""Pixel-art drawing kit for FRACTURED TIME.

Strict nearest-neighbour pixel drawing built on numpy + Pillow.
No anti-aliasing is ever used by the drawing primitives.
"""
from __future__ import annotations

import math
import random
from typing import Iterable, Sequence

import numpy as np
from PIL import Image, ImageDraw

RGBA = tuple[int, int, int, int]
Point = tuple[float, float]


def hexc(h: str, a: int = 255) -> RGBA:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def with_alpha(c: RGBA, a: int) -> RGBA:
    return (c[0], c[1], c[2], max(0, min(255, int(a))))


def mix(c1: RGBA, c2: RGBA, t: float) -> RGBA:
    return tuple(int(round(c1[i] * (1 - t) + c2[i] * t)) for i in range(3)) + (255,)


def shade(c: RGBA, f: float) -> RGBA:
    if f <= 1.0:
        return (int(c[0] * f), int(c[1] * f), int(c[2] * f), c[3])
    t = min(1.0, f - 1.0)
    return mix(c, (255, 255, 255, 255), t)


def rot(v: Point, ang: float) -> Point:
    c, s = math.cos(ang), math.sin(ang)
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def add(a: Point, b: Point) -> Point:
    return (a[0] + b[0], a[1] + b[1])


def lerp(a: Point, b: Point, t: float) -> Point:
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def cubic(p0: Point, p1: Point, p2: Point, p3: Point, t: float) -> Point:
    u = 1 - t
    return (
        u * u * u * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t * t * t * p3[0],
        u * u * u * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t * t * t * p3[1],
    )


def dilate_mask(mask: np.ndarray, diagonal: bool = False) -> np.ndarray:
    h, w = mask.shape
    out = np.zeros_like(mask)
    out[1:, :] |= mask[:-1, :]
    out[:-1, :] |= mask[1:, :]
    out[:, 1:] |= mask[:, :-1]
    out[:, :-1] |= mask[:, 1:]
    if diagonal:
        out[1:, 1:] |= mask[:-1, :-1]
        out[1:, :-1] |= mask[:-1, 1:]
        out[:-1, 1:] |= mask[1:, :-1]
        out[:-1, :-1] |= mask[1:, 1:]
    return out


class Canvas:
    def __init__(self, w: int, h: int, fill: RGBA | None = None):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), fill if fill else (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    # --- basics -----------------------------------------------------------
    def copy(self) -> "Canvas":
        c = Canvas(self.w, self.h)
        c.img = self.img.copy()
        c.d = ImageDraw.Draw(c.img)
        return c

    def arr(self) -> np.ndarray:
        return np.asarray(self.img, dtype=np.uint8).copy()

    def set_arr(self, arr: np.ndarray) -> None:
        self.img = Image.fromarray(arr.astype(np.uint8), "RGBA")
        self.d = ImageDraw.Draw(self.img)

    def px(self, x: float, y: float, c: RGBA) -> None:
        x, y = int(round(x)), int(round(y))
        if 0 <= x < self.w and 0 <= y < self.h:
            if len(c) == 3:
                c = (c[0], c[1], c[2], 255)
            self.img.putpixel((x, y), c)

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            p = self.img.getpixel((x, y))
            return p  # type: ignore[return-value]
        return (0, 0, 0, 0)

    def line(self, pts: Sequence[Point], color: RGBA, width: int = 1) -> None:
        if len(pts) < 2:
            return
        xy = [(int(round(p[0])), int(round(p[1]))) for p in pts]
        self.d.line(xy, fill=color, width=width)

    def poly(self, pts: Sequence[Point], color: RGBA) -> None:
        if len(pts) < 3:
            return
        xy = [(int(round(p[0])), int(round(p[1]))) for p in pts]
        self.d.polygon(xy, fill=color)

    def rect(self, box: tuple[float, float, float, float], color: RGBA) -> None:
        x0, y0, x1, y1 = [int(round(v)) for v in box]
        if x1 < x0:
            x0, x1 = x1, x0
        if y1 < y0:
            y0, y1 = y1, y0
        self.d.rectangle([x0, y0, x1, y1], fill=color)

    def ellipse(self, box: tuple[float, float, float, float], color: RGBA) -> None:
        x0, y0, x1, y1 = [int(round(v)) for v in box]
        if x1 < x0:
            x0, x1 = x1, x0
        if y1 < y0:
            y0, y1 = y1, y0
        self.d.ellipse([x0, y0, x1, y1], fill=color)

    def arc(self, box: tuple[float, float, float, float], start: float, end: float, color: RGBA, width: int = 1) -> None:
        x0, y0, x1, y1 = [int(round(v)) for v in box]
        self.d.arc([x0, y0, x1, y1], start, end, fill=color, width=width)

    def polyline(self, pts: Sequence[Point], color: RGBA, width: int = 1) -> None:
        self.line(pts, color, width)

    def points(self, pts: Iterable[Point], color: RGBA) -> None:
        for x, y in pts:
            self.px(x, y, color)

    # --- compositing ------------------------------------------------------
    def paste(self, other: "Canvas | Image.Image", pos: Point = (0, 0), alpha: bool = True) -> None:
        img = other.img if isinstance(other, Canvas) else other
        if alpha:
            self.img.alpha_composite(img, (int(round(pos[0])), int(round(pos[1]))))
        else:
            self.img.paste(img, (int(round(pos[0])), int(round(pos[1]))))
        self.d = ImageDraw.Draw(self.img)

    def paste_canvas(self, other: "Canvas") -> None:
        self.img.alpha_composite(other.img)
        self.d = ImageDraw.Draw(self.img)

    def outline(self, color: RGBA, thickness: int = 1, diagonal: bool = False) -> "Canvas":
        arr = self.arr()
        mask = arr[..., 3] > 20
        edge = np.zeros_like(mask)
        cur = mask.copy()
        for _ in range(thickness):
            nxt = dilate_mask(cur, diagonal)
            edge |= nxt & ~cur
            cur = nxt
        out = self.copy()
        out_arr = out.arr()
        out_arr[edge] = color
        # keep original pixels on top
        out_arr[mask] = arr[mask]
        out.set_arr(out_arr)
        return out

    def with_under(self, under: "Canvas") -> "Canvas":
        out = under.copy()
        out.img.alpha_composite(self.img)
        out.d = ImageDraw.Draw(out.img)
        return out

    def crop(self, box: tuple[int, int, int, int]) -> "Canvas":
        c = Canvas(box[2] - box[0], box[3] - box[1])
        c.img = self.img.crop(box)
        c.d = ImageDraw.Draw(c.img)
        return c

    def flipped(self, h: bool = True) -> "Canvas":
        c = Canvas(self.w, self.h)
        c.img = self.img.transpose(Image.Transpose.FLIP_LEFT_RIGHT if h else Image.Transpose.FLIP_TOP_BOTTOM)
        c.d = ImageDraw.Draw(c.img)
        return c

    def tint(self, color: RGBA, amount: float = 1.0) -> "Canvas":
        arr = self.arr().astype(np.float32)
        mask = arr[..., 3] > 0
        for i in range(3):
            arr[..., i] = np.where(mask, arr[..., i] * (1 - amount) + color[i] * amount, arr[..., i])
        c = Canvas(self.w, self.h)
        c.set_arr(np.clip(arr, 0, 255).astype(np.uint8))
        return c

    def silhouette(self, color: RGBA) -> "Canvas":
        arr = self.arr()
        mask = arr[..., 3] > 20
        arr[mask] = color
        c = Canvas(self.w, self.h)
        c.set_arr(arr)
        return c

    def fade(self, factor: float) -> "Canvas":
        arr = self.arr().astype(np.float32)
        arr[..., 3] *= factor
        c = Canvas(self.w, self.h)
        c.set_arr(np.clip(arr, 0, 255).astype(np.uint8))
        return c

    def shifted(self, dx: int, dy: int) -> "Canvas":
        c = Canvas(self.w, self.h)
        c.img.alpha_composite(self.img, (dx, dy)) if dx >= 0 and dy >= 0 else None
        if dx < 0 or dy < 0:
            # robust negative paste via PIL crop/offset
            tmp = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
            tmp.paste(self.img, (dx, dy))
            c.img = tmp
            c.d = ImageDraw.Draw(c.img)
        return c

    def to_pil(self) -> Image.Image:
        return self.img.copy()


# ---------------------------------------------------------------------------
# pixel glows and procedural textures
# ---------------------------------------------------------------------------
def glow(canvas: Canvas, cx: float, cy: float, radius: float, color: RGBA, strength: float = 0.7, steps: int = 6, jitter: int = 0, seed: int = 1) -> None:
    """Banded, pixel-aware radial glow (reads as pixel art, no blur)."""
    rng = random.Random(seed)
    arr = canvas.arr().astype(np.float32)
    h, w = arr.shape[:2]
    x0, x1 = max(0, int(cx - radius - 1)), min(w - 1, int(cx + radius + 1))
    y0, y1 = max(0, int(cy - radius - 1)), min(h - 1, int(cy + radius + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            d = math.hypot(x - cx, y - cy)
            if d > radius:
                continue
            # quantized falloff bands
            frac = 1.0 - d / max(0.001, radius)
            band = math.ceil(frac * steps) / steps
            a = strength * band * 255
            if jitter:
                a *= 1.0 - rng.random() * jitter
            a = int(max(0, min(255, a)))
            dst = arr[y, x]
            sa = a / 255.0
            da = dst[3] / 255.0
            oa = sa + da * (1 - sa)
            if oa <= 0:
                continue
            for i in range(3):
                arr[y, x, i] = (color[i] * sa + dst[i] * da * (1 - sa)) / oa
            arr[y, x, 3] = oa * 255
    canvas.set_arr(np.clip(arr, 0, 255).astype(np.uint8))


def star4(canvas: Canvas, cx: int, cy: int, size: int, core: RGBA, edge: RGBA | None = None, alpha: int = 255) -> None:
    edge = edge or core
    c = (core[0], core[1], core[2], alpha)
    e = (edge[0], edge[1], edge[2], int(alpha * 0.6))
    canvas.px(cx, cy, (255, 255, 255, alpha))
    for i in range(1, size + 1):
        f = int(255 * (1 - i / (size + 1)))
        cc = (edge[0], edge[1], edge[2], min(alpha, f))
        canvas.px(cx + i, cy, cc)
        canvas.px(cx - i, cy, cc)
        canvas.px(cx, cy + i, cc)
        canvas.px(cx, cy - i, cc)
    if size > 2:
        canvas.px(cx + 1, cy + 1, e)
        canvas.px(cx - 1, cy + 1, e)
        canvas.px(cx + 1, cy - 1, e)
        canvas.px(cx - 1, cy - 1, e)


def dither_rect(canvas: Canvas, box: tuple[int, int, int, int], c1: RGBA, c2: RGBA, density: float = 0.5, seed: int = 0) -> None:
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        for x in range(x0, x1):
            if 0 <= x < canvas.w and 0 <= y < canvas.h:
                pick = ((x + y) % 2 == 0) if density == 0.5 else (rng.random() < density)
                canvas.px(x, y, c2 if pick else c1)


def speckle(canvas: Canvas, box: tuple[int, int, int, int], colors: Sequence[RGBA], density: float = 0.05, seed: int = 0) -> None:
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        for x in range(x0, x1):
            if rng.random() < density:
                canvas.px(x, y, rng.choice(colors))


def render_sheet(frames: list[Image.Image], cols: int, bg: tuple[int, int, int, int] | None = None, pad: int = 0) -> Image.Image:
    if not frames:
        return Image.new("RGBA", (1, 1), (0, 0, 0, 0))
    fw, fh = frames[0].size
    rows = math.ceil(len(frames) / cols)
    sheet = Image.new("RGBA", (cols * (fw + pad), rows * (fh + pad)), bg if bg else (0, 0, 0, 0))
    for i, f in enumerate(frames):
        x = (i % cols) * (fw + pad)
        y = (i // cols) * (fh + pad)
        sheet.alpha_composite(f.convert("RGBA"), (x, y))
    return sheet


def make_preview(frames: list[Image.Image], cols: int, scale: int = 2, bg=(18, 16, 30, 255), path: str | None = None) -> Image.Image:
    sheet = render_sheet(frames, cols, bg, pad=0)
    out = sheet.resize((sheet.width * scale, sheet.height * scale), Image.Resampling.NEAREST)
    if path:
        out.save(path)
    return out


def pixelate_quantize(img: Image.Image, size: tuple[int, int], colors: int = 40, dither: bool = False) -> Image.Image:
    """Convert rich concept art into clean limited-palette pixel art."""
    img = img.convert("RGB").resize(size, Image.Resampling.LANCZOS)
    q = img.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG if dither else Image.Dither.NONE)
    return q.convert("RGBA")
