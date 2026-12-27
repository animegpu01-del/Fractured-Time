"""21 original enemies (3 per kingdom) with idle / move / attack / damage / death animations.

Every enemy sheet contains 13 frames, 8 columns:
  0-1 idle | 2-5 move | 6-8 attack | 9 damage | 10-12 death
Frames are 48x48.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .pixelkit import Canvas, add, rot, lerp, glow, star4, with_alpha, mix
from .palettes import FORGOTTEN as F, FOREST as FO, DEPTHS as D, FROZEN as FR, DROWNED as DR, FRACTURED as FX, LASTHOUR as LH, NOX as N

TOTAL_FRAMES = 13
ANIM_TAGS = [("idle", 0, 1), ("move", 2, 5), ("attack", 6, 8), ("damage", 9, 9), ("death", 10, 12)]
ANIM_FRAMES = {"idle": 2, "move": 4, "attack": 3, "damage": 1, "death": 3}
ANIM_OFFSETS = {"idle": 0, "move": 2, "attack": 6, "damage": 9, "death": 10}


def K(pal, d, a, b, c, cl, cl2, g, g2, e, w=None, m=None, m2=None):
    return dict(d=pal[d], a=pal[a], b=pal[b], c=pal[c], cl=pal[cl], cl2=pal[cl2], g=pal[g], g2=pal[g2],
                e=pal[e], w=pal[w or a], m=pal[m or d], m2=pal[m2 or c])


@dataclass
class EPose:
    anim: str
    i: int
    n: int

    @property
    def t(self) -> float:
        return self.i / self.n if self.n else 0.0

    @property
    def a(self) -> float:
        """attack intensity 0..1 (charge -> strike -> recover)."""
        if self.anim != "attack":
            return 0.0
        return [0.15, 0.65, 1.0][self.i % 3]


def _limb(c: Canvas, a, b, w, col, hi=None, sh=None):
    c.line([a, b], col, w)
    if hi is not None:
        c.line([(a[0], a[1] - 0.6), (b[0], b[1] - 0.6)], hi, 1)
    if sh is not None:
        c.line([(a[0], a[1] + w * 0.4), (b[0], b[1] + w * 0.4)], sh, 1)


def _outline_comp(base: Canvas, layer: Canvas, out):
    o = layer.outline(out, 1)
    base.img.alpha_composite(o.img)


# ---------------------------------------------------------------------------
# HUMANOIDS â€” knight / archer / priest / revenant / inquisitor / thrall
# ---------------------------------------------------------------------------
def _weapon(c: Canvas, kind: str, hand, ang: float, S: float, Kx: dict, glow_amt: float = 0.0):
    hx, hy = hand
    dx, dy = math.cos(ang), math.sin(ang)
    nx, ny = -dy, dx
    if kind in ("cleaver", "greatsword", "scythe", "axe"):
        L = (11 if kind == "cleaver" else 15) * S
        tip = (hx + dx * L, hy + dy * L)
        if kind == "cleaver":  # rusty broad cleaver
            c.line([(hx - dx * 3 * S, hy - dy * 3 * S), (hx + dx * 2 * S, hy + dy * 2 * S)], Kx["d"], int(2 * S))
            c.line([(hx + dx * 2 * S, hy + dy * 2 * S), tip], Kx["m2"], int(3 * S))
            c.line([(hx + dx * 2 * S + nx * 2 * S, hy + dy * 2 * S + ny * 2 * S), (tip[0] + nx * 2.4 * S, tip[1] + ny * 2.4 * S)], Kx["m2"], int(2 * S))
            c.line([(hx + dx * 2 * S, hy + dy * 2 * S), tip], Kx["w"], 1)
        elif kind == "greatsword":
            c.line([(hx - dx * 4 * S, hy - dy * 4 * S), (hx + dx * 2 * S, hy + dy * 2 * S)], Kx["d"], int(2 * S))
            c.line([(hx + dx * 1.2 * S - nx * 3 * S, hy + dy * 1.2 * S - ny * 3 * S), (hx + dx * 1.2 * S + nx * 3 * S, hy + dy * 1.2 * S + ny * 3 * S)], Kx["c"], int(1.5 * S))
            c.line([(hx + dx * 2 * S, hy + dy * 2 * S), tip], Kx["m2"], int(3 * S))
            c.line([(hx + dx * 2 * S, hy + dy * 2 * S), tip], Kx["c"], 1)
            c.line([(hx + dx * 2 * S + nx * 2.5 * S, hy + dy * 2 * S + ny * 2.5 * S), (tip[0] + nx * 1.5 * S, tip[1] + ny * 1.5 * S)], Kx["b"], 1)
        elif kind == "axe":
            c.line([(hx - dx * 4 * S, hy - dy * 4 * S), tip], Kx["m"], int(2 * S))
            c.line([(hx - dx * 4 * S, hy - dy * 4 * S), tip], Kx["m2"], 1)
            ax = (hx + dx * L * 0.82, hy + dy * L * 0.82)
            c.poly([add(ax, (nx * 2 * S, ny * 2 * S)), add(ax, (nx * 7 * S - dx * 1 * S, ny * 7 * S - dy * 1 * S)),
                    add(ax, (nx * 7 * S + dx * 4 * S, ny * 7 * S + dy * 4 * S)), add(ax, (nx * 1.5 * S + dx * 4 * S, ny * 1.5 * S + dy * 4 * S))], Kx["m2"])
            c.line([add(ax, (nx * 6 * S, ny * 6 * S)), add(ax, (nx * 6 * S + dx * 3 * S, ny * 6 * S + dy * 3 * S))], Kx["c"], 1)
        else:  # scythe
            c.line([(hx - dx * 4 * S, hy - dy * 4 * S), tip], Kx["m"], int(2 * S))
            c.line([(hx - dx * 4 * S, hy - dy * 4 * S), tip], Kx["m2"], 1)
            p0 = tip
            p1 = add(p0, (dx * 3 * S + nx * 9 * S, dy * 3 * S + ny * 9 * S))
            p2 = add(p0, (dx * 8 * S + nx * 12 * S, dy * 8 * S + ny * 12 * S))
            c.line([p0, p1, p2], Kx["m2"], int(2 * S))
            c.line([p0, p1, p2], Kx["w"], 1)
            c.px(p2[0], p2[1], Kx["e"])
    elif kind == "staff":
        top = (hx + dx * 2 * S + 4 * S, hy + dy * 2 * S - 15 * S)
        bot = (hx + dx * 2 * S - 2 * S, hy + dy * 2 * S + 10 * S)
        c.line([bot, top], Kx["d"], int(2 * S))
        c.line([bot, top], Kx["c"], 1)
        c.ellipse((top[0] - 3.2 * S, top[1] - 3.2 * S, top[0] + 3.2 * S, top[1] + 3.2 * S), Kx["m"])
        c.ellipse((top[0] - 2 * S, top[1] - 2 * S, top[0] + 2 * S, top[1] + 2 * S), Kx["g"])
        c.px(top[0], top[1] - 1, Kx["g2"])
        if glow_amt > 0:
            glow(c, top[0], top[1], 8 * glow_amt, Kx["g"], 0.4 * glow_amt, 4, seed=int(hx))
            c.px(top[0], top[1], Kx["g2"])
    elif kind == "mace":
        c.line([(hx - dx * 3 * S, hy - dy * 3 * S), (hx + dx * 11 * S, hy + dy * 11 * S)], Kx["m"], int(2 * S))
        c.ellipse((hx + dx * 11 * S - 3.2 * S, hy + dy * 11 * S - 3.2 * S, hx + dx * 11 * S + 3.2 * S, hy + dy * 11 * S + 3.2 * S), Kx["m2"])
        for k in range(6):
            aa = k * math.pi / 3
            c.px(hx + dx * 11 * S + math.cos(aa) * 4 * S, hy + dy * 11 * S + math.sin(aa) * 4 * S, Kx["c"])
    elif kind == "bow":
        c.arc((hx - 3 * S, hy - 9 * S, hx + 10 * S, hy + 9 * S), -70, 70, Kx["m"], int(2 * S))
        c.arc((hx - 3 * S, hy - 9 * S, hx + 10 * S, hy + 9 * S), -70, 70, Kx["c"], 1)
        c.line([(hx + 3 * S, hy - 8 * S), (hx - 1 * S, hy), (hx + 3 * S, hy + 8 * S)], Kx["w"], 1)
    elif kind == "orb":
        top = (hx + 1 * S, hy - 6 * S)
        glow(c, top[0], top[1], 6 + 5 * glow_amt, Kx["g"], 0.35 + 0.3 * glow_amt, 4, seed=5)
        c.ellipse((top[0] - 2.6 * S, top[1] - 2.6 * S, top[0] + 2.6 * S, top[1] + 2.6 * S), Kx["g"])
        c.px(top[0], top[1] - 1, Kx["g2"])


def _helm(c: Canvas, kind: str, hc, S: float, Kx: dict, facing_r: bool = True):
    hx, hy = hc
    r = 4.6 * S
    if kind == "squire":
        # rusty bucket helm with crest
        c.poly([(hx - r, hy - r * 0.6), (hx - r * 0.5, hy - r * 1.25), (hx + r * 0.6, hy - r * 1.2), (hx + r, hy - r * 0.4),
                (hx + r * 1.05, hy + r * 0.7), (hx + r * 0.4, hy + r), (hx - r * 0.6, hy + r * 0.9), (hx - r, hy + r * 0.5)], Kx["b"])
        c.poly([(hx - r * 0.7, hy - r * 0.8), (hx - r * 0.2, hy - r * 1.1), (hx + r * 0.5, hy - r), (hx + r, hy - r * 0.2), (hx + r * 0.3, hy - r * 0.3), (hx - r * 0.3, hy - r * 0.5)], Kx["c"])
        c.rect((hx - r * 0.1, hy - r * 0.1, hx + r * 0.95, hy + r * 0.25), Kx["d"])
        c.px(hx + r * 0.35, hy + r * 0.05, Kx["e"])
        c.px(hx + r * 0.62, hy + r * 0.05, Kx["e"])
        c.line([(hx - r * 0.6, hy - r * 0.4), (hx - r * 0.4, hy + r * 0.5)], Kx["c"], 1)
        c.line([(hx + r * 0.2, hy + r * 0.4), (hx + r * 0.2, hy + r * 0.9)], Kx["d"], 1)
        # crest fin
        c.poly([(hx - r * 0.4, hy - r * 1.15), (hx - r * 0.9, hy - r * 1.9), (hx + r * 0.2, hy - r * 1.45), (hx + r * 0.7, hy - r * 1.15)], Kx["cl2"])
    elif kind == "glacial":
        c.poly([(hx - r, hy - r * 0.4), (hx - r * 0.4, hy - r * 1.2), (hx + r * 0.6, hy - r * 1.15), (hx + r, hy - r * 0.3),
                (hx + r, hy + r * 0.8), (hx + r * 0.2, hy + r * 1.05), (hx - r * 0.7, hy + r * 0.85)], Kx["b"])
        c.poly([(hx - r * 0.6, hy - r * 0.7), (hx + r * 0.1, hy - r), (hx + r * 0.8, hy - r * 0.2), (hx + r * 0.2, hy - r * 0.15), (hx - r * 0.3, hy - r * 0.45)], Kx["c"])
        c.rect((hx - r * 0.05, hy - r * 0.15, hx + r * 0.95, hy + r * 0.2), Kx["d"])
        c.px(hx + r * 0.35, hy, Kx["e"]); c.px(hx + r * 0.68, hy, Kx["g2"])
        # ice horns
        c.poly([(hx - r * 0.5, hy - r), (hx - r * 1.5, hy - r * 2.2), (hx - r * 0.7, hy - r * 1.6), (hx + r * 0.1, hy - r * 1.05)], Kx["w"])
        c.poly([(hx + r * 0.4, hy - r * 1.05), (hx + r * 1.3, hy - r * 2.3), (hx + r * 0.9, hy - r * 1.1)], Kx["c"])
        c.px(hx - r * 1.3, hy - r * 2.0, Kx["g2"])
    elif kind == "skull":
        c.poly([(hx - r * 0.85, hy - r * 0.5), (hx - r * 0.3, hy - r * 1.15), (hx + r * 0.7, hy - r), (hx + r * 1.05, hy - r * 0.1),
                (hx + r * 0.9, hy + r * 0.5), (hx + r * 0.3, hy + r * 0.7), (hx + r * 0.2, hy + r * 1.15), (hx - r * 0.5, hy + r * 1.1), (hx - r * 0.8, hy + r * 0.4)], Kx["c"])
        c.poly([(hx - r * 0.6, hy - r * 0.6), (hx - r * 0.1, hy - r), (hx + r * 0.6, hy - r * 0.8), (hx + r * 0.2, hy - r * 0.35), (hx - r * 0.35, hy - r * 0.3)], Kx["b"])
        c.rect((hx + r * 0.05, hy - r * 0.2, hx + r * 0.45, hy + r * 0.2), Kx["d"])
        c.px(hx + r * 0.25, hy, Kx["e"]); c.px(hx + r * 0.65, hy - r * 0.05, Kx["e"])
        c.px(hx + r * 0.45, hy + r * 0.45, Kx["d"]); c.px(hx + r * 0.15, hy + r * 0.45, Kx["d"])
    elif kind == "fish":
        # bulbous fish-man head with big eye & fins
        c.ellipse((hx - r, hy - r, hx + r, hy + r * 0.9), Kx["b"])
        c.ellipse((hx - r * 0.5, hy - r * 0.7, hx + r * 0.8, hy + r * 0.1), Kx["c"])
        c.poly([(hx - r * 0.4, hy - r * 0.9), (hx - r * 1.1, hy - r * 1.9), (hx - r * 0.1, hy - r * 1.2), (hx + r * 0.5, hy - r * 1.8), (hx + r * 0.5, hy - r * 0.95)], Kx["cl2"])
        c.px(hx + r * 0.1, hy - r * 0.15, Kx["d"]); c.px(hx + r * 0.45, hy - r * 0.15, Kx["d"])
        c.px(hx + r * 0.3, hy - r * 0.15, Kx["e"])
        c.line([(hx + r * 0.1, hy + r * 0.45), (hx + r * 0.95, hy + r * 0.35)], Kx["d"], 1)
        c.px(hx + r * 0.4, hy + r * 0.32, Kx["c"]); c.px(hx + r * 0.7, hy + r * 0.34, Kx["c"])
    elif kind == "priest":
        # deep-sea mitre mask with tendrils
        c.poly([(hx - r, hy + r * 0.8), (hx - r * 1.05, hy - r * 0.3), (hx - r * 0.4, hy - r * 1.0), (hx - r * 0.2, hy - r * 1.9), (hx + r * 0.3, hy - r * 1.15),
                (hx + r * 1.0, hy - r * 0.5), (hx + r * 1.05, hy + r * 0.6), (hx + r * 0.3, hy + r * 1.1), (hx - r * 0.4, hy + r * 1.1)], Kx["cl"])
        c.poly([(hx - r * 0.6, hy - r * 0.2), (hx - r * 0.2, hy - r * 0.9), (hx + r * 0.1, hy - r * 1.5), (hx + r * 0.5, hy - r * 0.7), (hx + r * 0.8, hy - r * 0.2), (hx + r * 0.1, hy - r * 0.1)], Kx["cl2"])
        c.rect((hx - r * 0.2, hy + r * 0.05, hx + r * 0.95, hy + r * 0.55), Kx["d"])
        c.px(hx + r * 0.25, hy + r * 0.3, Kx["e"]); c.px(hx + r * 0.65, hy + r * 0.3, Kx["e"])
        c.px(hx + r * 0.45, hy - r * 0.3, Kx["g2"])
        c.line([(hx - r * 0.2, hy + r * 1.05), (hx - r * 0.5, hy + r * 1.8), (hx - r * 0.1, hy + r * 2.2)], Kx["cl2"], 1)
        c.line([(hx + r * 0.5, hy + r * 1.0), (hx + r * 0.7, hy + r * 1.7)], Kx["cl2"], 1)
    elif kind == "revenant":
        # clockwork knight helm with one glowing slit & golden crest
        c.poly([(hx - r, hy - r * 0.5), (hx - r * 0.4, hy - r * 1.2), (hx + r * 0.6, hy - r * 1.15), (hx + r * 1.05, hy - r * 0.2),
                (hx + r * 0.9, hy + r * 0.8), (hx + r * 0.1, hy + r * 1.05), (hx - r * 0.7, hy + r * 0.8)], Kx["b"])
        c.poly([(hx - r * 0.7, hy - r * 0.6), (hx - r * 0.2, hy - r * 1.05), (hx + r * 0.6, hy - r * 0.98), (hx + r * 0.15, hy - r * 0.5), (hx - r * 0.3, hy - r * 0.35)], Kx["c"])
        c.rect((hx - r * 0.05, hy - r * 0.05, hx + r * 0.95, hy + r * 0.28), Kx["d"])
        c.px(hx + r * 0.3, hy + r * 0.1, Kx["e"]); c.px(hx + r * 0.62, hy + r * 0.1, Kx["e"])
        # golden crown-like gear crest
        c.line([(hx - r * 0.5, hy - r * 1.1), (hx - r * 0.5, hy - r * 1.9), (hx - r * 0.1, hy - r * 1.4), (hx + r * 0.2, hy - r * 2.1), (hx + r * 0.5, hy - r * 1.35), (hx + r * 0.8, hy - r * 1.8), (hx + r * 0.7, hy - r * 1.05)], Kx["cl2"], 2)
        c.px(hx + r * 0.2, hy - r * 1.5, Kx["g2"])
        c.px(hx - r * 0.45, hy + r * 0.5, Kx["g2"])
    elif kind == "inquisitor":
        # tall golden mask + horned halo
        c.poly([(hx - r * 0.85, hy - r * 0.4), (hx - r * 0.3, hy - r * 1.25), (hx + r * 0.5, hy - r * 1.3), (hx + r * 0.95, hy - r * 0.4),
                (hx + r * 0.8, hy + r * 0.8), (hx + r * 0.1, hy + r * 1.25), (hx - r * 0.65, hy + r * 0.8)], Kx["c"])
        c.poly([(hx - r * 0.55, hy - r * 0.4), (hx - r * 0.1, hy - r * 0.95), (hx + r * 0.45, hy - r * 0.95), (hx + r * 0.2, hy - r * 0.35), (hx - r * 0.2, hy - r * 0.2)], Kx["w"])
        c.line([(hx + r * 0.0, hy - r * 0.25), (hx + r * 0.75, hy - r * 0.1)], Kx["d"], 1)
        c.px(hx + r * 0.3, hy - r * 0.14, Kx["e"]); c.px(hx + r * 0.6, hy - r * 0.1, Kx["e"])
        c.line([(hx - r * 0.1, hy + r * 0.5), (hx + r * 0.6, hy + r * 0.45)], Kx["d"], 1)
        # golden horns
        c.poly([(hx - r * 0.5, hy - r * 1.1), (hx - r * 1.7, hy - r * 2.6), (hx - r * 1.0, hy - r * 1.35), (hx - r * 0.1, hy - r * 1.2)], Kx["cl2"])
        c.poly([(hx + r * 0.3, hy - r * 1.2), (hx + r * 1.5, hy - r * 2.7), (hx + r * 0.95, hy - r * 1.25)], Kx["cl2"])
        c.px(hx - r * 1.55, hy - r * 2.45, Kx["g2"]); c.px(hx + r * 1.4, hy - r * 2.55, Kx["g2"])
    elif kind == "hood":
        c.poly([(hx - r, hy - r * 0.2), (hx - r * 0.6, hy - r * 1.1), (hx + r * 0.2, hy - r * 1.4), (hx + r * 0.9, hy - r * 0.7), (hx + r, hy + r * 0.3),
                (hx + r * 0.6, hy + r * 0.8), (hx - r * 0.4, hy + r * 0.9), (hx - r * 0.9, hy + r * 0.4)], Kx["cl2"])
        c.poly([(hx - r * 0.4, hy - r * 0.5), (hx + r * 0.15, hy - r * 0.95), (hx + r * 0.85, hy - r * 0.5), (hx + r * 0.8, hy + r * 0.25), (hx + r * 0.2, hy + r * 0.5), (hx - r * 0.3, hy + r * 0.1)], Kx["d"])
        c.px(hx + r * 0.25, hy - r * 0.15, Kx["e"]); c.px(hx + r * 0.58, hy - r * 0.15, Kx["e"])
        c.px(hx + r * 0.42, hy - r * 0.1, Kx["g2"])


def draw_humanoid(spec: dict, pose: EPose) -> Canvas:
    Kx = spec["K"]
    S = spec.get("size", 1.0)
    kind = spec.get("kind", "squire")
    weapon = spec.get("weapon", "cleaver")
    W = H = 48
    out = N["OUT"]
    c = Canvas(W, H)
    t = pose.t
    anim = pose.anim
    a = pose.a
    big = S > 1.05

    # --- motion parameters
    bob = 0.0
    stride = 0.0
    lunge = 0.0
    lean = spec.get("lean", 0.06)
    hunch = spec.get("hunch", 0.0)
    if anim == "idle":
        bob = math.sin(t * math.tau) * 0.8
    elif anim == "move":
        ph = t * math.tau
        bob = -abs(math.sin(ph)) * 1.4 * S
        stride = math.cos(ph)
        lean += 0.08
    elif anim == "attack":
        ph = [0.0, 0.7, 1.0][pose.i % 3]
        bob = -ph * 1.0 + 0.5
        lunge = 3.2 * ph
        lean = spec.get("lean", 0.06) + [(-0.14) * (1 - ph), 0.28 * ph, 0.18][pose.i % 3]
        stride = 0.6 * ph
    elif anim == "damage":
        bob = 1.2
        lean = -0.35
        lunge = -2.0
        stride = -0.5
    elif anim == "death":
        bob = 2.0 + t * 5.0
        lean = 0.2 + t * 0.9
        lunge = t * 2.0
        stride = 0.8

    hip_y = 44.0 - 11.0 * S + bob + hunch * 2.0
    hip = (24.0 + lunge - (2.3 if big else 1.6), hip_y)
    torso_len = 10.2 * S
    sh = add(hip, rot((-hunch * 3.0, -torso_len), lean))
    hc = add(sh, rot((1.4 * S - hunch * 2.0, -6.2 * S), lean * 0.6))
    if spec.get("float"):
        hip_y = 33.0 + math.sin(t * math.tau) * 2.0 - a * 1.5
        hip = (24.0 + lunge, hip_y)
        sh = add(hip, rot((0, -torso_len), lean))
        hc = add(sh, rot((1.4 * S, -6.2 * S), lean * 0.6))

    # --- back cloak / robe
    cl = Canvas(W, H)
    if spec.get("cape", True):
        sw = 2.0 + (3.0 if anim == "move" else 0.0) + a * 2.0 + (2.0 if anim == "damage" else 0.0) + t * 2.0 * (anim == "death")
        lift = (3.0 if anim == "move" else 0.0) + a * 1.5
        top = add(sh, rot((-3.0 * S, -0.5), lean))
        pts = [top, (sh[0] - 6.5 * S - sw, sh[1] + 6 * S), (hip[0] - 7 * S - sw, hip[1] + 9 * S - lift),
               (hip[0] - 9.5 * S - sw, hip[1] + 15 * S - lift), (hip[0] - 5 * S - sw * 0.7, hip[1] + 12 * S - lift * 0.5),
               (hip[0] - 2.5 * S - sw * 0.4, hip[1] + 16 * S - lift * 0.6), (hip[0] + 0.5 * S, hip[1] + 6 * S), add(hip, (2.0, -2.0))]
        cl.poly(pts, Kx["cl"])
        cl.poly([top, (sh[0] - 5 * S - sw * 0.7, sh[1] + 5 * S), (hip[0] - 5.5 * S - sw * 0.8, hip[1] + 10 * S - lift * 0.8),
                 (hip[0] - 2 * S - sw * 0.4, hip[1] + 7 * S), add(hip, (2.0, -2.0))], Kx["cl2"])
        cl.line([top, (sh[0] - 5 * S - sw * 0.7, sh[1] + 5 * S), (hip[0] - 5.5 * S - sw * 0.8, hip[1] + 10 * S - lift * 0.8)], Kx["g"], 1)
    elif spec.get("robe", False):
        sw = 2.0 + a * 2.5 + (2.0 if anim == "damage" else 0.0) + (3.0 if anim == "move" else 0.0)
        bot = (hip[0] + lunge, min(45.5, hip_y + 12.5 * S))
        pts = [add(sh, (-4.0 * S, 0)), add(sh, (4.2 * S, 0)), (hip[0] + 7.5 * S + sw, bot[1] - 1), (hip[0] + 4 * S + sw, bot[1] + 1),
               (hip[0] + 1.0, bot[1] - 1.5), (hip[0] - 2.0 + sw * 0.5, bot[1] + 1), (hip[0] - 6.5 * S + sw * 0.4, bot[1]), (hip[0] - 8.0 * S + sw * 0.2, bot[1] - 2)]
        cl.poly(pts, Kx["cl"])
        cl.poly([add(sh, (-2.5 * S, 1)), add(sh, (2.5 * S, 1)), (hip[0] + 3.5 * S + sw * 0.6, bot[1] - 1), (hip[0] - 1.0, bot[1] - 2), (hip[0] - 4.5 * S + sw * 0.3, bot[1] - 1)], Kx["cl2"])
        cl.line([add(sh, (-3.5 * S, 2)), (hip[0] - 6 * S, hip_y + 4), (hip[0] - 7 * S + sw * 0.2, bot[1] - 2)], Kx["g"], 1)
        cl.line([(hip[0] + 2.5 * S, hip_y + 2), (hip[0] + 5 * S + sw * 0.5, bot[1] - 2)], Kx["c"], 1)
        cl.line([(hip[0] + 4 * S + sw, bot[1] - 1), (hip[0] - 6.5 * S + sw * 0.4, bot[1] - 1)], Kx["w"], 1)
    _outline_comp(c, cl, out)

    # --- legs (skip for robes / floaters, draw small feet instead)
    if not spec.get("robe") and not spec.get("float"):
        lg = Canvas(W, H)
        fy = 44.0
        if hunch > 0.2:
            fb = (hip[0] - 5.5 * S + stride * 2.0, fy)
            ff = (hip[0] + 2.0 * S - stride * 2.0, fy)
            kb = ((hip[0] + fb[0]) / 2 - 1.5 + 4, (hip[0] * 0 + hip[1] + fy) / 2 + 1.5)
            kf = ((hip[0] + ff[0]) / 2 + 1.5 + 4.5, (hip[1] + fy) / 2 + 1.0)
            _limb(lg, (hip[0] - 2.0, hip[1]), kb, max(2, int(3 * S)), Kx["d"], Kx["a"])
            _limb(lg, kb, fb, max(2, int(2.4 * S)), Kx["d"], Kx["a"])
            _limb(lg, (hip[0] + 1.5, hip[1]), kf, max(2, int(3 * S)), Kx["a"], Kx["b"])
            _limb(lg, kf, ff, max(2, int(2.4 * S)), Kx["a"], Kx["b"])
            lg.rect((fb[0] - 3, fb[1] - 1, fb[0] + 4, fb[1] + 2), Kx["d"])
            lg.rect((ff[0] - 3, ff[1] - 1, ff[0] + 4, ff[1] + 2), Kx["a"])
        else:
            bobf = -max(0.0, math.sin(t * math.tau)) * 2.0 if anim == "move" else 0.0
            bobf2 = -max(0.0, -math.sin(t * math.tau)) * 2.0 if anim == "move" else 0.0
            fb = (hip[0] - 2.4 * S - stride * 5.0 * S, fy + bobf)
            ff = (hip[0] + 2.4 * S + stride * 5.0 * S, fy + bobf2)
            kb = ((hip[0] - 2.4 * S + fb[0]) / 2 + 1.5 * S + max(0, -stride) * 1.0, (hip[1] + fb[1]) / 2)
            kf = ((hip[0] + 2.4 * S + ff[0]) / 2 + 1.8 * S + max(0, stride) * 1.0, (hip[1] + ff[1]) / 2)
            _limb(lg, (hip[0] - 2.2 * S, hip[1]), kb, max(2, int(3.0 * S)), Kx["d"], Kx["a"])
            _limb(lg, kb, fb, max(2, int(2.5 * S)), Kx["d"], Kx["a"])
            _limb(lg, (hip[0] + 2.0 * S, hip[1]), kf, max(2, int(3.2 * S)), Kx["a"], Kx["b"])
            _limb(lg, kf, ff, max(2, int(2.7 * S)), Kx["a"], Kx["b"])
            # armored boots
            for fx, fy2, col in ((fb[0], fb[1], Kx["d"]), (ff[0], ff[1], Kx["m"])):
                lg.rect((fx - 2.5, fy2 - 1, fx + 3.5, fy2 + 2), col)
                lg.px(fx + 2.5, fy2 + 1, Kx["c"]); lg.px(fx + 1, fy2, Kx["b"])
            # knee guards
            lg.px(kb[0], kb[1] - 1, Kx["c"]); lg.px(kf[0], kf[1] - 1, Kx["c"])
        _outline_comp(c, lg, out)

    # --- floating ghost tail instead of legs
    if spec.get("float") and not spec.get("robe"):
        tl = Canvas(W, H)
        sw = math.sin(t * math.tau + 0.6) * 1.6
        y0 = hip_y + 2.0
        pts = [(hip[0] - 3.5, y0), (hip[0] + 3.5, y0), (hip[0] + 4.5 + sw, y0 + 5), (hip[0] + 2.5 + sw * 1.4, y0 + 9), (hip[0] + 0.5 + sw, y0 + 6.5),
               (hip[0] - 1.5 + sw * 1.2, y0 + 11), (hip[0] - 3.5 + sw * 0.8, y0 + 7), (hip[0] - 5.0 + sw * 0.5, y0 + 9)]
        tl.poly(pts, Kx["cl"])
        tl.line([(hip[0] - 1.5, y0 + 2), (hip[0] - 2.5 + sw, y0 + 7)], Kx["cl2"], 1)
        tl.px(hip[0] + 1.5 + sw, y0 + 8, Kx["g"])
        _outline_comp(c, tl, out)

    # --- torso
    tr = Canvas(W, H)
    def P(x, y):
        return add(hip, rot((x * S, y * S), lean))
    tr.poly([P(-4.2, -0.5), P(4.2, -0.5), P(5.4, -10.0), P(-5.2, -10.0)], Kx["a"])
    tr.poly([P(0.8, -0.5), P(4.2, -0.5), P(5.2, -9.8), P(1.4, -9.8)], Kx["b"])
    tr.line([P(3.2, -9.2), P(3.0, -2.0)], Kx["c"], 1)
    tr.poly([P(-5.2, -10.0), P(-4.2, -8.5), P(-3.6, -2.0), P(-4.2, -0.5)], Kx["d"])
    # belt / cloth
    tr.line([P(-4.4, -1.0), P(4.4, -1.0)], Kx["cl"], 2)
    tr.line([P(-3.6, -1.4), P(3.2, -1.4)], Kx["cl2"], 1)
    tr.px(*[int(round(v)) for v in P(1.0, -1.0)], Kx["w"])
    if kind == "squire":
        tr.line([P(-2.4, -8.6), P(0.2, -6.4), P(2.8, -8.6)], Kx["c"], 1)
        tr.px(*[int(round(v)) for v in P(0.2, -6.6)], Kx["e"])
    elif kind == "glacial":
        tr.poly([P(-2.6, -9.4), P(0.2, -6.2), P(3.0, -9.4), P(0.2, -7.6)], Kx["c"])
        tr.poly([P(-1.4, -8.6), P(0.2, -7.0), P(1.8, -8.6), P(0.2, -8.0)], Kx["g"])
        tr.px(*[int(round(v)) for v in P(0.2, -8.0)], Kx["g2"])
    elif kind in ("revenant", "inquisitor"):
        tr.line([P(-2.6, -8.8), P(0.2, -5.8), P(3.0, -8.8)], Kx["w"], 1)
        tr.poly([P(-1.2, -8.2), P(0.3, -4.9), P(2.0, -8.2), P(0.3, -7.0)], Kx["g"])
        tr.px(*[int(round(v)) for v in P(0.3, -7.0)], Kx["g2"])
    elif kind == "priest":
        tr.line([P(0.2, -10.0), P(0.2, -1.0)], Kx["cl2"], 1)
        tr.line([P(-2.2, -6.0), P(0.2, -4.6), P(2.4, -6.0)], Kx["w"], 1)
        tr.px(*[int(round(v)) for v in P(0.2, -7.2)], Kx["g2"])
    elif kind == "fish":
        tr.line([P(-3.0, -5.5), P(3.0, -5.5)], Kx["d"], 1)
        tr.line([P(-2.6, -3.8), P(2.8, -3.8)], Kx["d"], 1)
        tr.px(*[int(round(v)) for v in P(0.8, -6.6)], Kx["g"])
    elif kind == "skull":
        tr.line([P(-3.2, -3.2), P(0.0, -2.2), P(3.2, -3.2)], Kx["c"], 1)
        tr.line([P(0.0, -2.2), P(0.0, -0.8)], Kx["c"], 1)
    # tassets
    tr.poly([P(-4.4, -0.2), P(-1.2, -0.2), P(-2.4, 4.0), P(-5.6, 2.6)], Kx["d"])
    tr.poly([P(1.2, -0.2), P(4.6, -0.2), P(5.6, 2.6), P(2.4, 4.2)], Kx["b"])
    tr.line([P(1.8, 3.4), P(5.0, 2.4)], Kx["c"], 1)
    # tabard
    if spec.get("tabard", True):
        tb = [P(-1.0, 0.0), P(3.0, 0.0), P(3.6 + a * 0.8, 6.8), P(2.2, 5.6), P(1.6 + a * 0.4, 9.2), P(0.2, 6.2), P(-1.2, 7.4)]
        tr.poly(tb, Kx["cl"])
        tr.line([P(1.6, 0.8), P(2.4 + a * 0.6, 8.0)], Kx["cl2"], 1)
        if spec.get("emblem"):
            tr.px(*[int(round(v)) for v in P(1.6, 3.2)], Kx["w"])
    _outline_comp(c, tr, out)

    # --- back arm
    arm_b_len = 6.0 * S
    if spec.get("float"):
        hb = (sh[0] - 7.0 * S - a * 2, sh[1] + 5.0 * S + math.sin(t * math.tau) * 1.0)
    else:
        hb = (sh[0] - 5.5 * S - (2.0 * S if anim == "move" else 0.0) * stride, sh[1] + 8.5 * S - abs(stride) * 0.5)
    if anim == "attack":
        hb = (hb[0] - a * 1.5, hb[1] - a * 2.0)
    if anim == "damage":
        hb = (hb[0] - 2.0, hb[1] - 2.5)
    ab = Canvas(W, H)
    eb = ((sh[0] - 3.5 * S + hb[0]) / 2 - 1.2, (sh[1] + 2 * S + hb[1]) / 2 + 1.2)
    _limb(ab, add(sh, (-3.2 * S, 1.6 * S)), eb, max(2, int(2.6 * S)), Kx["d"], Kx["a"])
    _limb(ab, eb, hb, max(2, int(2.2 * S)), Kx["d"], Kx["a"])
    ab.ellipse((hb[0] - 1.8 * S, hb[1] - 1.8 * S, hb[0] + 1.8 * S, hb[1] + 1.8 * S), Kx["d"])
    _outline_comp(c, ab, out)

    # --- weapon & front arm
    sh_f = add(sh, rot((3.2 * S, 1.4 * S), lean))
    hand_f = spec.get("hand_rest", (6.0, 8.0))
    hx = sh_f[0] + hand_f[0] * S
    hy = sh_f[1] + hand_f[1] * S
    wang = spec.get("weapon_rest", 1.2)
    if anim == "idle":
        hy += math.sin(t * math.tau + 0.5) * 0.6
    elif anim == "move":
        hx += stride * 1.5 * S
        wang += stride * 0.12
    elif anim == "damage":
        hx -= 2.2; hy -= 2.0; wang = -0.6
    elif anim == "attack":
        if pose.i % 3 == 0:
            hx += (-1.5 + 0.6 * a) * S; hy += (-3.0 + 0.8 * a) * S; wang = spec.get("weapon_up", -2.1) + (1 - a) * 0.4
        elif pose.i % 3 == 1:
            hx += 3.0 * S; hy += 0.6 * S; wang = spec.get("weapon_up", -2.1) * 0.45 + spec.get("weapon_down", 0.9) * 0.55
        else:
            hx += 3.2 * S; hy += 2.2 * S; wang = spec.get("weapon_down", 0.9) + 0.15
    elif anim == "death":
        wang = 1.2 + t * 0.9; hy += t * 4.0 * S
    hand = (hx, hy)
    wc = Canvas(W, H)
    glow_amt = a if anim == "attack" else 0.0
    if weapon != "none":
        _weapon(wc, weapon, hand, wang, S, Kx, glow_amt)
    _outline_comp(c, wc, out)

    ac = Canvas(W, H)
    ef = ((sh_f[0] + hx) / 2 + 1.4 * S, (sh_f[1] + hy) / 2 + 1.4 * S)
    _limb(ac, sh_f, ef, max(2, int(2.8 * S)), Kx["a"], Kx["b"])
    _limb(ac, ef, hand, max(2, int(2.4 * S)), Kx["a"], Kx["b"])
    ac.ellipse((hx - 2.0 * S, hy - 2.0 * S, hx + 2.0 * S, hy + 2.0 * S), Kx["m"])
    ac.px(hx, hy - 1 * S, Kx["c"])
    if spec.get("bracer"):
        ac.line([(ef[0] - 1, ef[1]), (hx, hy)], Kx["w"], 1)
    _outline_comp(c, ac, out)

    # --- pauldron (front shoulder)
    if spec.get("pauldron", True):
        pl = Canvas(W, H)
        pp = add(sh, rot((2.6 * S, 0.0), lean))
        pl.poly([(pp[0] - 2.2 * S, pp[1] - 2.0 * S), (pp[0] + 2.6 * S, pp[1] - 2.6 * S), (pp[0] + 5.0 * S, pp[1] - 0.4 * S),
                 (pp[0] + 3.8 * S, pp[1] + 2.8 * S), (pp[0] + 0.8 * S, pp[1] + 2.2 * S)], Kx["b"])
        pl.poly([(pp[0] - 1.0 * S, pp[1] - 1.8 * S), (pp[0] + 2.4 * S, pp[1] - 2.2 * S), (pp[0] + 3.8 * S, pp[1] - 0.6 * S), (pp[0] + 1.2 * S, pp[1] + 0.2 * S)], Kx["c"])
        pl.line([(pp[0] + 0.2 * S, pp[1] + 1.6 * S), (pp[0] + 3.4 * S, pp[1] + 1.8 * S)], Kx["w"], 1)
        if spec.get("spikes"):
            pl.line([(pp[0] - 0.6 * S, pp[1] - 2.0 * S), (pp[0] - 2.0 * S, pp[1] - 5.0 * S)], Kx["c"], 1)
            pl.line([(pp[0] + 1.8 * S, pp[1] - 2.2 * S), (pp[0] + 3.0 * S, pp[1] - 5.0 * S)], Kx["c"], 1)
        _outline_comp(c, pl, out)

    # --- head + helm
    if spec.get("float"):
        # ghost skull sits inside a hood cowl
        hdc = Canvas(W, H)
        hdc.ellipse((hc[0] - 4.6 * S, hc[1] - 4.4 * S, hc[0] + 4.6 * S, hc[1] + 4.4 * S), Kx["cl2"])
        hdc.ellipse((hc[0] - 2.8 * S, hc[1] - 1.0 * S, hc[0] + 4.4 * S, hc[1] + 4.4 * S), Kx["d"])
        hdc.poly([(hc[0] - 4.0 * S, hc[1] - 1.0 * S), (hc[0], hc[1] - 3.6 * S), (hc[0] + 4.2 * S, hc[1] - 1.2 * S), (hc[0] + 2.0 * S, hc[1] + 0.4 * S), (hc[0] - 2.6 * S, hc[1] + 0.2 * S)], Kx["a"])
        hdc.px(hc[0] + 0.6 * S, hc[1] - 0.8 * S, Kx["e"]); hdc.px(hc[0] + 2.4 * S, hc[1] - 0.8 * S, Kx["e"])
        hdc.px(hc[0] + 1.5 * S, hc[1] + 1.2 * S, Kx["d"]); hdc.px(hc[0] + 2.6 * S, hc[1] + 1.2 * S, Kx["d"])
        _outline_comp(c, hdc, out)
    else:
        hdc = Canvas(W, H)
        hdc.poly([(hc[0] - 2.6 * S, hc[1] + 3.6 * S), (hc[0] + 2.2 * S, hc[1] + 3.8 * S), (hc[0] + 2.8 * S, hc[1] + 7.2 * S), (hc[0] - 2.8 * S, hc[1] + 6.8 * S)], Kx["a"])
        hdc.line([(hc[0] - 2.2 * S, hc[1] + 4.6 * S), (hc[0] + 2.0 * S, hc[1] + 4.8 * S)], Kx["d"], 1)
        _outline_comp(c, hdc, out)
        hd = Canvas(W, H)
        _helm(hd, kind, hc, S, Kx)
        _outline_comp(c, hd, out)

    # --- attack FX
    if anim == "attack":
        if weapon == "bow":
            if pose.i % 3 == 1:
                # nocked glowing arrow
                ax = hand[0] + 2 * S
                c.line([(ax, hand[1]), (ax + 12 * S, hand[1])], Kx["e"], 1)
                star4(c, int(ax + 12 * S), int(hand[1]), 2, Kx["g2"], Kx["g"], 255)
            elif pose.i % 3 == 2:
                ax = hand[0] + 15 * S
                c.line([(ax, hand[1]), (ax + 10 * S, hand[1])], Kx["g2"], 1)
                c.line([(ax + 2 * S, hand[1] + 1), (ax + 8 * S, hand[1] + 1)], with_alpha(Kx["g"], 170), 1)
                star4(c, int(ax + 10 * S), int(hand[1]), 2, Kx["e"], Kx["g"], 255)
        elif weapon in ("staff", "orb"):
            ox, oy = hand[0] + 2 * S, hand[1] - 6 * S
            glow(c, ox, oy, 10 * S * a, Kx["g"], 0.45 * a, 4, seed=7)
            for k in range(5):
                aa = k * 1.3 + a * 2
                c.px(ox + math.cos(aa) * 9 * a, oy + math.sin(aa) * 9 * a, Kx["g2"])
            if pose.i % 3 == 2:
                c.line([(ox + 5, oy), (ox + 17, oy)], with_alpha(Kx["g2"], 230), 1)
                star4(c, int(ox + 17), int(oy), 2, Kx["e"], Kx["g"], 255)
        else:
            # crescent slash trail in front
            if pose.i % 3 >= 1:
                cx, cy = hip[0] + 4 * S, sh[1] + 2 * S
                rad = 13 * S
                a0, a1 = (-2.4, 0.6) if pose.i % 3 == 1 else (-1.0, 1.3)
                steps = 18
                for k in range(steps):
                    tt = k / (steps - 1)
                    ang = a0 + (a1 - a0) * tt
                    rr = rad * (0.85 + 0.15 * math.sin(tt * math.pi))
                    c.px(cx + math.cos(ang) * rr, cy + math.sin(ang) * rr, with_alpha(Kx["g2"], 230))
                    c.px(cx + math.cos(ang) * (rr - 1.6), cy + math.sin(ang) * (rr - 1.6), with_alpha(Kx["g"], 190))
                    if k % 3 == 0:
                        c.px(cx + math.cos(ang) * (rr - 3.2), cy + math.sin(ang) * (rr - 3.2), with_alpha(Kx["g"], 110))
                if pose.i % 3 == 2:
                    star4(c, int(cx + 9 * S), int(cy + 4 * S), 3, Kx["e"], Kx["g"], 255)

    # --- extra FX for big enemies / death dissolve happens in post
    if anim == "attack" and pose.i == 2 and spec.get("slam"):
        glow(c, 30, 44, 9, Kx["g"], 0.35, 4, seed=3)
    return c


# ---------------------------------------------------------------------------
# BEASTS â€” crawler / hound / shardling / stalker
# ---------------------------------------------------------------------------
def draw_beast(spec: dict, pose: EPose) -> Canvas:
    Kx = spec["K"]
    S = spec.get("size", 1.0)
    style = spec.get("style", "hound")
    W = H = 48
    out = N["OUT"]
    c = Canvas(W, H)
    t = pose.t
    anim = pose.anim
    a = pose.a

    bob = math.sin(t * math.tau) * 0.7 if anim == "idle" else 0.0
    lunge = 0.0
    lift = 0.0
    jaw = 0.0
    if anim == "move":
        ph = t * math.tau
        bob = -abs(math.sin(ph)) * 1.6
        lunge = math.cos(ph) * 0.8
    elif anim == "attack":
        ph = [0.0, 0.7, 1.0][pose.i % 3]
        lunge = 5.0 * ph
        lift = -2.5 * ph
        jaw = 1.0 * ph
        bob = 0.5
    elif anim == "damage":
        lunge = -3.5; bob = 1.0; jaw = 0.3
    elif anim == "death":
        lift = t * 5.0; bob = 1.5 + t * 3; jaw = 0.5 + t * 0.5

    cy = 35.0 + bob * 0.5 - lift * 0.5
    cx = 23.0 + lunge - spec.get("xoff", 0.0) * S
    rx = spec.get("rx", 10.0) * S
    ry = spec.get("ry", 6.5) * S

    # ---- tail behind
    tl = Canvas(W, H)
    sw = math.sin(t * math.tau * (2 if anim == "move" else 1) + 0.4) * (3.0 if style != "stalker" else 1.5)
    if style == "crawler":
        # segmented thorn tail
        pts = [(cx - rx + 1, cy - 1), (cx - rx - 5, cy - 4 + sw * 0.4), (cx - rx - 9, cy - 8 + sw * 0.8)]
        tl.line(pts, Kx["a"], 3); tl.line(pts, Kx["b"], 1)
        tl.poly([(cx - rx - 9, cy - 8 + sw * 0.8), (cx - rx - 13, cy - 12 + sw), (cx - rx - 8, cy - 7 + sw * 0.8)], Kx["c"])
    elif style == "hound":
        pts = [(cx - rx + 1, cy - 1), (cx - rx - 4, cy - 5 + sw * 0.5), (cx - rx - 7, cy - 9 + sw), (cx - rx - 10, cy - 7 + sw * 1.3)]
        tl.line(pts, Kx["a"], 2); tl.line(pts, Kx["b"], 1)
        tl.poly([(cx - rx - 10, cy - 7 + sw * 1.3), (cx - rx - 13, cy - 11 + sw * 1.5), (cx - rx - 8, cy - 9 + sw * 1.2)], Kx["g"])
    elif style == "stalker":
        pts = [(cx - rx + 1, cy), (cx - rx - 5, cy - 3 + sw * 0.5), (cx - rx - 10, cy - 1 + sw), (cx - rx - 13, cy - 6 + sw * 1.2)]
        tl.line(pts, Kx["b"], 2); tl.line(pts, Kx["c"], 1)
        tl.poly([(cx - rx - 13, cy - 6 + sw * 1.2), (cx - rx - 16, cy - 11 + sw * 1.4), (cx - rx - 11, cy - 8 + sw * 1.2)], Kx["g"])
        tl.px(cx - rx - 15, cy - 11 + sw * 1.4, Kx["e"])
    _outline_comp(c, tl, out)

    # ---- legs
    lg = Canvas(W, H)
    fy = 44.0
    if style == "crawler":
        # six thin spider-like legs
        for k, (ox, back) in enumerate([(-8.5, 1), (-4.5, 1), (6.5, 0), (10.0, 0)]):
            phase = (1 if back else -1) * (k % 2) * (1 if anim == "move" else 0)
            sw2 = math.sin(t * math.tau) * 2.6 * phase + (lunge * 0.2)
            hipx = cx + ox * S
            knee = (hipx + (-2.5 if back else 2.5) * S + sw2 * 0.4 + (lunge * 0.4 if not back else 0), cy + 1)
            foot = (hipx - 3.0 * S + sw2 + (lunge * 0.6 if not back else 0), fy)
            _limb(lg, (hipx, cy + 2), knee, 2, Kx["d"], Kx["a"])
            _limb(lg, knee, foot, 2, Kx["a"], Kx["b"])
            lg.px(knee[0], knee[1], Kx["c"])
        # extra legs
        for k, ox in enumerate([(-6.5,), (8.5,)]):
            o = ox[0] * S
            sw2 = math.sin(t * math.tau + k * 1.7) * 2.0 * (1 if anim == "move" else 0) + lunge * 0.3
            hipx = cx + o
            _limb(lg, (hipx, cy + 1), (hipx + 3.5 * S + sw2, cy + 4), 2, Kx["d"], Kx["a"])
            _limb(lg, (hipx + 3.5 * S + sw2, cy + 4), (hipx + 4.0 * S + sw2 * 1.5, fy), 2, Kx["d"], Kx["a"])
    else:
        # quadruped legs: back pair and front pair
        ph = t * math.tau
        for j, (ox, col, hi, front) in enumerate([(-rx * 0.62, Kx["d"], Kx["a"], False), (rx * 0.62, Kx["a"], Kx["b"], True)]):
            swing = math.cos(ph + (0 if front else math.pi)) * 4.2 * S * (1 if anim == "move" else 0)
            hipx = cx + ox
            if anim == "attack" and front:
                kx = hipx + 4.5 * S + a * 2.5
                ky = cy + 3.5
                fx = kx + 2.0 * S + a * 3.0
                fyy = fy - a * 4.0
            elif anim == "damage":
                kx, ky, fx, fyy = hipx + 1.5, cy + 4.0, hipx - 2.0, fy
            else:
                kx = hipx + (1.8 if front else -1.8) * S + swing * 0.45
                ky = cy + 4.2 * S
                fx = hipx + swing + (lunge * 0.4 if front else 0)
                fyy = fy - (max(0.0, math.sin(ph + (0.4 if front else 2.2)) if anim == "move" else 0) * 3.2)
            _limb(lg, (hipx, cy + ry * 0.35), (kx, ky), max(2, int(2.8 * S)), col, hi)
            _limb(lg, (kx, ky), (fx, fyy), max(2, int(2.3 * S)), col, hi)
            # paw / claws
            lg.rect((fx - 2.5 * S, fyy - 1, fx + 3.2 * S, fyy + 1.5), col)
            lg.px(fx + 2.6 * S, fyy + 0.5, Kx["c"])
            if spec.get("claws"):
                lg.px(fx + 4.0 * S, fyy + 1, Kx["c"]); lg.px(fx + 3.4 * S, fyy, Kx["w"])
        # second pair slightly offset for depth
        for ox, front in [(-rx * 0.36, False), (rx * 0.36, True)]:
            swing = -math.cos(ph + (0 if front else math.pi)) * 3.6 * S * (1 if anim == "move" else 0)
            hipx = cx + ox
            kx = hipx + swing * 0.45 + (1.5 if front else -1.5)
            ky = cy + 4.4 * S
            fx = hipx + swing + (lunge * 0.35 if front else 0) + (1.2 * S if front else -1.2 * S)
            fyy = fy - (max(0.0, math.sin(ph + (2.6 if front else 0.8)) if anim == "move" else 0) * 2.4)
            _limb(lg, (hipx, cy + ry * 0.4), (kx, ky), max(2, int(2.6 * S)), Kx["d"], Kx["a"])
            _limb(lg, (kx, ky), (fx, fyy), max(2, int(2.1 * S)), Kx["d"], Kx["a"])
            lg.rect((fx - 2 * S, fyy - 1, fx + 2.8 * S, fyy + 1.5), Kx["d"])
    _outline_comp(c, lg, out)

    # ---- body
    bd = Canvas(W, H)
    bd.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), Kx["a"])
    bd.ellipse((cx - rx * 0.85, cy - ry, cx + rx * 0.7, cy - ry * 0.1), Kx["b"])
    bd.ellipse((cx - rx * 0.55, cy - ry * 0.92, cx + rx * 0.45, cy - ry * 0.35), Kx["c"])
    # belly shadow
    bd.line([(cx - rx * 0.7, cy + ry * 0.75), (cx, cy + ry * 0.95), (cx + rx * 0.7, cy + ry * 0.65)], Kx["d"], 1)

    if style == "crawler":
        # thorn/bark plates & glowing spore pods
        for k in range(5):
            ox = -rx * 0.8 + k * rx * 0.4
            bd.line([(cx + ox, cy - ry * 0.85), (cx + ox - 1, cy + ry * 0.2)], Kx["cl"], 1)
        for k in range(3):
            px_, py_ = cx - 4 + k * 4.5, cy - ry * 0.9
            bd.poly([(px_ - 2.2, py_ + 1), (px_, py_ - 4.5 - (k % 2) * 1.5), (px_ + 2.4, py_ + 1)], Kx["c"])
            bd.line([(px_, py_ - 4.2 - (k % 2) * 1.5), (px_ - 0.6, py_ - 1)], Kx["cl2"], 1)
        # glowing pods on back
        for k in range(3):
            px_, py_ = cx - 5 + k * 5, cy - 0.5 + (k % 2) * 1.2
            bd.ellipse((px_ - 1.6, py_ - 1.6, px_ + 1.6, py_ + 1.6), Kx["g"])
            bd.px(px_, py_ - 1, Kx["g2"])
        glow(bd, cx, cy, 11, Kx["g"], 0.14, 3, seed=2)
    elif style == "hound":
        # lava cracks
        for k in range(3):
            x0 = cx - rx * 0.6 + k * 4.5
            bd.line([(x0, cy - ry * 0.6), (x0 + 2, cy - 1), (x0 - 1, cy + 2), (x0 + 2.5, cy + ry * 0.6)], Kx["g"], 1)
            bd.px(x0 + 2, cy - 1, Kx["g2"])
        # spines
        for k in range(4):
            px_ = cx - rx * 0.7 + k * rx * 0.38
            bd.poly([(px_ - 1.8, cy - ry * 0.8), (px_ - 0.3, cy - ry - 3.2), (px_ + 2.0, cy - ry * 0.8)], Kx["d"])
    elif style == "stalker":
        # faceted crystal body + neon seams
        bd.poly([(cx - rx, cy + 1), (cx - rx * 0.55, cy - ry), (cx + rx * 0.45, cy - ry * 1.05), (cx + rx, cy - 1), (cx + rx * 0.6, cy + ry), (cx - rx * 0.5, cy + ry)], Kx["a"])
        bd.poly([(cx - rx * 0.55, cy - ry), (cx + rx * 0.45, cy - ry * 1.05), (cx + rx * 0.1, cy - 1), (cx - rx * 0.4, cy)], Kx["b"])
        bd.line([(cx - rx * 0.55, cy - ry), (cx + rx * 0.1, cy - 1), (cx + rx * 0.6, cy + ry)], Kx["c"], 1)
        bd.line([(cx + rx * 0.1, cy - 1), (cx + rx, cy - 1)], Kx["g"], 1)
        bd.line([(cx - rx * 0.5, cy + 1), (cx + rx * 0.1, cy - 1)], Kx["g2"], 1)
        bd.px(cx - 2, cy - 2, Kx["e"]); bd.px(cx + 3, cy - 2, Kx["e"])
        glow(bd, cx + 1, cy - 1, 8, Kx["g"], 0.16, 3, seed=4)
    elif style == "shard":
        # crystalline spider: gem abdomen + icy spines
        bd.poly([(cx - rx * 0.2, cy - ry), (cx + rx * 0.2, cy - ry), (cx + rx, cy), (cx + rx * 0.3, cy + ry), (cx - rx * 0.4, cy + ry), (cx - rx, cy)], Kx["a"])
        bd.poly([(cx - rx * 0.2, cy - ry), (cx + rx * 0.4, cy - ry * 0.5), (cx + rx * 0.2, cy), (cx - rx * 0.4, cy - 1)], Kx["b"])
        bd.poly([(cx - rx * 0.1, cy - ry * 0.8), (cx + rx * 0.1, cy - ry * 0.8), (cx + rx * 0.4, cy - ry * 0.2), (cx + 1, cy), (cx - rx * 0.4, cy - ry * 0.25)], Kx["c"])
        bd.poly([(cx - 2, cy - ry * 0.75), (cx - 7, cy - ry * 1.6), (cx + 1, cy - ry * 0.9)], Kx["b"])
        bd.poly([(cx + 2, cy - ry * 0.9), (cx + 6, cy - ry * 1.8), (cx + 7, cy - ry * 0.6)], Kx["c"])
        bd.px(cx - 3, cy + 1, Kx["g2"]); bd.px(cx + 4, cy + 1, Kx["g2"])
        glow(bd, cx + 1, cy, 8, Kx["g"], 0.18, 3, seed=6)
    _outline_comp(c, bd, out)

    # ---- head
    hd = Canvas(W, H)
    hx = cx + rx * 0.86 + (2.0 * a if style == "hound" else 0)
    hy = cy - (3.0 * S if style in ("crawler", "shard") else 1.0) - (a * 1.2)
    if style == "crawler":
        hd.poly([(hx - 5, hy - 2), (hx + 1, hy - 5), (hx + 7.5, hy - 1), (hx + 6.5, hy + 2.5), (hx - 0.5, hy + 3.8), (hx - 5.5, hy + 2)], Kx["a"])
        hd.poly([(hx - 2, hy - 2.8), (hx + 1, hy - 4.2), (hx + 5.6, hy - 1.4), (hx + 2, hy - 0.6)], Kx["b"])
        hd.poly([(hx + 6, hy + 0.4), (hx + 9.5, hy + 2.2), (hx + 5.6, hy + 2.6)], Kx["d"])
        hd.px(hx + 2.6, hy - 1.2, Kx["e"]); hd.px(hx + 4.2, hy - 0.6, Kx["e"])
        # mandibles
        hd.line([(hx + 6.2, hy + 2.0), (hx + 9.5, hy + 4.6 + jaw * 2)], Kx["c"], 1)
        hd.line([(hx + 4.5, hy + 3.0), (hx + 6.0, hy + 6.0 + jaw * 2)], Kx["c"], 1)
        hd.px(hx + 9.5, hy + 4.6 + jaw * 2, Kx["g2"])
        # frill crest
        hd.poly([(hx - 4, hy - 2.5), (hx - 7, hy - 7), (hx - 2, hy - 4.5), (hx + 0.5, hy - 7.5), (hx + 2.5, hy - 4.2)], Kx["cl2"])
    elif style == "shard":
        hd.poly([(hx - 5, hy - 1), (hx, hy - 4.5), (hx + 5, hy - 1.5), (hx + 4.8, hy + 2.2), (hx + 0.5, hy + 4), (hx - 4.6, hy + 2.2)], Kx["a"])
        hd.poly([(hx - 3.5, hy - 1.6), (hx, hy - 3.8), (hx + 3.8, hy - 1.4), (hx + 0.2, hy - 0.4)], Kx["b"])
        hd.px(hx + 1.0, hy + 0.4, Kx["e"]); hd.px(hx + 2.6, hy + 0.8, Kx["e"])
        hd.poly([(hx - 2, hy - 3.6), (hx - 5.5, hy - 8), (hx + 0.8, hy - 4.2)], Kx["c"])
        hd.poly([(hx + 1.6, hy - 3.8), (hx + 5.6, hy - 7.4), (hx + 4.2, hy - 2.2)], Kx["b"])
        hd.line([(hx + 4.5, hy + 2), (hx + 7.5, hy + 3.2 + jaw * 1.5)], Kx["c"], 1)
        hd.px(hx + 7.5, hy + 3.2 + jaw * 1.5, Kx["g2"])
    elif style == "stalker":
        # sleek blade-like head with visor
        hd.poly([(hx - 5, hy - 2.5), (hx + 2, hy - 4), (hx + 9, hy - 1), (hx + 8.5, hy + 1.5), (hx + 2, hy + 3.4), (hx - 4.5, hy + 2)], Kx["a"])
        hd.poly([(hx - 2, hy - 2.6), (hx + 3, hy - 3.0), (hx + 7.2, hy - 0.8), (hx + 1, hy - 0.4)], Kx["b"])
        hd.line([(hx + 0.5, hy + 0.2), (hx + 7.5, hy + 0.2)], Kx["d"], 1)
        hd.px(hx + 3, hy + 0.2, Kx["e"]); hd.px(hx + 5.5, hy + 0.2, Kx["e"])
        hd.line([(hx + 7.5, hy + 1.2), (hx + 10.5, hy + 2.4 + jaw)], Kx["g2"], 1)
        hd.poly([(hx - 2, hy - 3.0), (hx - 6.5, hy - 8.5), (hx + 1.5, hy - 3.6)], Kx["c"])
        hd.poly([(hx + 2.0, hy - 3.4), (hx + 3.5, hy - 9.0), (hx + 5.0, hy - 2.8)], Kx["b"])
        hd.px(hx - 6.5, hy - 8.5, Kx["g2"]); hd.px(hx + 3.5, hy - 9.0, Kx["e"])
    else:  # hound
        hd.poly([(hx - 5, hy - 3.5), (hx + 2.5, hy - 5.2), (hx + 8.5, hy - 2.4), (hx + 9.5, hy + 0.6), (hx + 5.0, hy + 1.6), (hx + 2.0, hy + 4.0 + jaw * 2.4), (hx - 3.6, hy + 3.4)], Kx["a"])
        hd.poly([(hx - 3, hy - 3.2), (hx + 2.4, hy - 4.5), (hx + 6.6, hy - 2.4), (hx + 1.5, hy - 1.2)], Kx["b"])
        # lower jaw
        hd.poly([(hx + 0.2, hy + 2.6), (hx + 6.5, hy + 2.0), (hx + 8.0, hy + 4.4 + jaw * 3.2), (hx + 2.5, hy + 4.4 + jaw * 2.2)], Kx["d"])
        # glowing mouth
        hd.poly([(hx + 1.5, hy + 1.6), (hx + 7.4, hy + 1.2), (hx + 6.5, hy + 2.6 + jaw * 2.2), (hx + 2.4, hy + 3.0 + jaw * 1.6)], Kx["g"])
        hd.line([(hx + 2.6, hy + 2.0), (hx + 2.0, hy + 2.8 + jaw * 1.5)], Kx["g2"], 1)
        hd.line([(hx + 5.2, hy + 1.8), (hx + 5.0, hy + 2.8 + jaw * 1.8)], Kx["g2"], 1)
        # fangs
        hd.px(hx + 3.6, hy + 2.4, (255, 255, 255, 255)); hd.px(hx + 6.4, hy + 2.2, (255, 255, 255, 255))
        # eye & horn
        hd.px(hx + 2.6, hy - 1.8, Kx["e"]); hd.px(hx + 3.6, hy - 1.6, Kx["e"])
        hd.poly([(hx - 1.2, hy - 4.4), (hx - 4.5, hy - 10.5), (hx + 0.8, hy - 4.8)], Kx["d"])
        hd.poly([(hx + 1.6, hy - 4.8), (hx + 5.0, hy - 10.2), (hx + 3.6, hy - 4.4)], Kx["b"])
    _outline_comp(c, hd, out)

    # fire/energy glow around attacking hound
    if style == "hound" and anim == "attack":
        glow(c, hx + 5, hy + 3 + jaw * 2, 8 + 4 * a, Kx["g"], 0.25 + 0.25 * a, 4, seed=pose.i + 2)
    if anim == "attack" and pose.i == 2:
        # lunge streak
        for k in range(3):
            c.line([(cx - rx - 6 - k * 3, cy - 4 + k * 4), (cx - rx - 1 - k * 2, cy - 4 + k * 4)], with_alpha(Kx["g"], 150 - k * 35), 1)
    return c


# ---------------------------------------------------------------------------
# FLYERS
# ---------------------------------------------------------------------------
def draw_flyer(spec: dict, pose: EPose) -> Canvas:
    Kx = spec["K"]
    kind = spec.get("style", "moth")
    W = H = 48
    out = N["OUT"]
    c = Canvas(W, H)
    t = pose.t
    anim = pose.anim
    a = pose.a

    cx, cy = 24.0, 23.0
    dx = dy = 0.0
    flap = math.sin(t * math.tau + 0.4) * 0.5 + 0.5
    wing_amp = 0.55
    if anim == "idle":
        cy += math.sin(t * math.tau) * 2.0
        flap = math.sin(t * math.tau * 0.5) * 0.5 + 0.5
        wing_amp = 0.3
    elif anim == "move":
        cy += math.sin(t * math.tau * 2) * 2.2 - 1.0
        dx = math.sin(t * math.tau) * 1.2
        flap = math.sin(t * math.tau * 2) * 0.5 + 0.5
        wing_amp = 0.8
    elif anim == "attack":
        ph = [0.0, 0.7, 1.0][pose.i % 3]
        dx = 4.5 * ph
        dy = -1.5 + 1.5 * ph
        flap = 0.9 - 0.3 * (pose.i % 3)
        wing_amp = 0.9
    elif anim == "damage":
        dx = -3.0; dy = 2.5; wing_amp = 0.25; flap = 0.3
    elif anim == "death":
        dy = t * 7.0 + 2.0
        dx = t * 1.5
        wing_amp = max(0.0, 0.4 - t * 0.4)
        flap = 0.5
    fx, fy = cx + dx, cy + dy

    if kind == "moth":
        wc = Canvas(W, H)
        ws = 0.45 + flap * wing_amp
        # upper wings
        for side, sgn in (("u", -1), ("l", 1)):
            pass
        # far upper wing
        wc.poly([(fx - 1, fy - 2), (fx - 9, fy - 11 - ws * 5), (fx - 15, fy - 9 - ws * 7), (fx - 14, fy - 1 - ws * 2), (fx - 5, fy + 1)], Kx["b"])
        wc.poly([(fx - 4, fy - 4), (fx - 10, fy - 9 - ws * 4), (fx - 13, fy - 7 - ws * 5), (fx - 9, fy - 3)], Kx["c"])
        # lower wing
        wc.poly([(fx - 8, fy - 1 - ws * 2), (fx - 15, fy - 4 - ws * 3), (fx - 13, fy + 4), (fx - 8, fy + 7), (fx - 4, fy + 3)], Kx["a"])
        wc.line([(fx - 9, fy + 1), (fx - 12, fy + 3)], Kx["c"], 1)
        # eye-spots
        wc.ellipse((fx - 10.5, fy - 8 - ws * 3.5, fx - 7.5, fy - 5 - ws * 3.5), Kx["g"])
        wc.px(fx - 9, fy - 7 - ws * 3.5, Kx["g2"])
        wc.ellipse((fx - 9, fy + 1, fx - 6.5, fy + 3.5), Kx["g"])
        wc.px(fx - 8, fy + 2, Kx["g2"])
        # antennae trail
        wc.line([(fx - 2, fy - 4), (fx - 5, fy - 10 - ws * 3)], Kx["d"], 1)
        wc.px(fx - 5, fy - 10 - ws * 3, Kx["g2"])
        wc.px(fx - 4, fy - 8 - ws * 2, Kx["e"])
        _outline_comp(c, wc, out)
        # near wing overlapping body
        wc2 = Canvas(W, H)
        wc2.poly([(fx + 1, fy - 2), (fx + 8, fy - 12 - ws * 5), (fx + 15, fy - 10 - ws * 8), (fx + 14, fy - 1 - ws * 3), (fx + 7, fy + 2)], Kx["b"])
        wc2.poly([(fx + 3, fy - 4), (fx + 8, fy - 10 - ws * 4), (fx + 12, fy - 8 - ws * 6), (fx + 10, fy - 3 - ws * 2)], Kx["c"])
        wc2.line([(fx + 2, fy - 2), (fx + 9, fy - 8 - ws * 4)], Kx["d"], 1)
        wc2.poly([(fx + 4, fy + 0), (fx + 14, fy - 5 - ws * 4), (fx + 15, fy + 3), (fx + 10, fy + 8), (fx + 5, fy + 4)], Kx["a"])
        wc2.line([(fx + 7, fy + 1), (fx + 11, fy + 3)], Kx["c"], 1)
        wc2.ellipse((fx + 8, fy - 8 - ws * 4, fx + 11.4, fy - 4.6 - ws * 4), Kx["g"])
        wc2.px(fx + 10, fy - 6 - ws * 4, Kx["g2"])
        wc2.ellipse((fx + 8.6, fy + 1.4, fx + 11.4, fy + 4.2), Kx["g"])
        wc2.px(fx + 10, fy + 3, Kx["g2"])
        # fuzzy wing dust
        for k in range(4):
            wc2.px(fx + 13 + (k % 2) * 2, fy - 8 - ws * 4 + k * 3, with_alpha(Kx["g2"], 200))
        _outline_comp(c, wc2, out)
        # body
        bd = Canvas(W, H)
        bd.ellipse((fx - 4, fy - 5, fx + 4.5, fy + 7), Kx["d"])
        bd.ellipse((fx - 2.5, fy - 4, fx + 3.2, fy + 4), Kx["a"])
        bd.line([(fx - 1, fy - 3), (fx - 1, fy + 4)], Kx["b"], 1)
        bd.line([(fx + 1.4, fy - 2), (fx + 1.4, fy + 4)], Kx["d"], 1)
        # eyes
        bd.px(fx + 1.6, fy - 2.6, Kx["e"]); bd.px(fx + 3.2, fy - 2.6, Kx["e"])
        bd.px(fx + 2.4, fy - 3.4, Kx["g2"])
        # fluff collar
        for k in range(3):
            bd.px(fx - 2 + k * 2, fy - 4.6, Kx["c"])
        _outline_comp(c, bd, out)
        if anim == "attack":
            glow(c, fx + 4, fy - 2, 7 + 5 * a, Kx["g"], 0.35 * a, 4, seed=pose.i)
            if pose.i % 3 == 2:
                for k in range(3):
                    star4(c, int(fx + 11 + k * 4), int(fy - 1 - k * 2 + (k % 2) * 3), 2, Kx["g2"], Kx["g"], 230 - k * 40)

    elif kind == "wisp":
        # floating spore lantern: bulb + leaves + trailing spores
        lc = Canvas(W, H)
        sway = math.sin(t * math.tau + 1.0) * 2.0
        # trailing spores / roots
        for k in (-1, 0, 1):
            lc.line([(fx + k * 3, fy + 7), (fx + k * 4 + sway * 0.6, fy + 12), (fx + k * 5 - sway * 0.5, fy + 16 + (k % 2))], Kx["a"], 1)
            lc.px(fx + k * 5 - sway * 0.5, fy + 17 + (k % 2), Kx["g2"])
        # leaves around top
        lc.poly([(fx - 2, fy - 5), (fx - 9, fy - 11 - a * 3), (fx - 5, fy - 4)], Kx["b"])
        lc.poly([(fx + 1, fy - 5), (fx + 8, fy - 12 - a * 3), (fx + 5, fy - 4)], Kx["b"])
        lc.poly([(fx - 4, fy - 3), (fx - 12, fy - 5 - a * 2), (fx - 6, fy)], Kx["a"])
        lc.poly([(fx + 3, fy - 3), (fx + 11, fy - 6 - a * 2), (fx + 6, fy)], Kx["a"])
        lc.line([(fx - 4, fy - 6), (fx - 7, fy - 8 - a * 2)], Kx["c"], 1)
        lc.line([(fx + 2, fy - 6), (fx + 6, fy - 9 - a * 2)], Kx["c"], 1)
        # bulb
        lc.poly([(fx - 6.5, fy), (fx - 4, fy - 6.5), (fx, fy - 8 + a), (fx + 4, fy - 6.5), (fx + 6.5, fy), (fx + 4.5, fy + 6), (fx, fy + 8.5), (fx - 4.5, fy + 6)], Kx["g"])
        lc.poly([(fx - 4.2, fy - 0.5), (fx - 2.6, fy - 5), (fx + 0.4, fy - 6 + a), (fx + 2.2, fy - 3.5), (fx + 1.2, fy + 1.5), (fx - 2.2, fy + 2.5)], Kx["g2"])
        lc.ellipse((fx - 1.8, fy - 2.8, fx + 1.8, fy + 1.4), Kx["d"])
        lc.px(fx - 0.6, fy - 1.4, Kx["e"]); lc.px(fx + 1.0, fy - 0.8, Kx["e"])
        lc.line([(fx - 3.6, fy + 4.2), (fx, fy + 6.8), (fx + 3.6, fy + 4.2)], Kx["a"], 1)
        _outline_comp(c, lc, out)
        glow(c, fx, fy, 11 + 5 * a, Kx["g"], 0.22 + 0.25 * a, 4, seed=3 + pose.i)
        # re-brighten core
        c.ellipse((fx - 2.2, fy - 2.8, fx + 2.2, fy + 1.8), Kx["g2"])
        c.px(fx, fy - 1, Kx["e"])
        for k in range(4):
            aa = k * 1.57 + t * 6
            c.px(fx + math.cos(aa) * (11 + 4 * a), fy + math.sin(aa) * (9 + 3 * a), with_alpha(Kx["g2"], 220))
        if anim == "attack" and pose.i % 3 == 2:
            star4(c, int(fx + 14), int(fy), 3, Kx["e"], Kx["g2"], 255)
            c.line([(fx + 7, fy), (fx + 16, fy)], with_alpha(Kx["g2"], 220), 1)

    elif kind == "bat":
        wc = Canvas(W, H)
        ws = 0.35 + flap * wing_amp
        # wings (both sides), membrane with ribs
        for sgn, front in ((-1, False), (1, True)):
            sx = fx + sgn * 4
            tipx = fx + sgn * (16 + 2 * ws)
            tipy = fy - 9 * ws - 3
            midx = fx + sgn * 11
            wc.poly([(sx, fy - 3), (midx, fy - 4 - 5 * ws), (tipx, tipy), (fx + sgn * 13, fy + 2 - 2 * ws), (fx + sgn * 11, fy + 5 + 2 * ws * 0.5), (fx + sgn * 4, fy + 2)], Kx["a"] if sgn < 0 else Kx["b"])
            wc.line([(sx, fy - 2), (midx, fy - 4 - 5 * ws), (tipx, tipy)], Kx["c"], 1)
            wc.line([(fx + sgn * 4, fy - 1), (fx + sgn * 11, fy + 4 + ws)], Kx["d"], 1)
            wc.line([(midx, fy - 4 - 5 * ws), (fx + sgn * 12, fy + 1 - ws)], Kx["d"], 1)
        _outline_comp(c, wc, out)
        bd = Canvas(W, H)
        # body
        bd.ellipse((fx - 5, fy - 4, fx + 5.5, fy + 6), Kx["a"])
        bd.ellipse((fx - 3, fy - 3.5, fx + 4.2, fy + 2), Kx["b"])
        # ears
        bd.poly([(fx - 4, fy - 3), (fx - 6.5, fy - 10), (fx - 1, fy - 4)], Kx["a"])
        bd.poly([(fx + 0.5, fy - 4), (fx + 3.5, fy - 10.5), (fx + 5, fy - 3)], Kx["a"])
        bd.line([(fx - 5.4, fy - 8), (fx - 4.4, fy - 5)], Kx["c"], 1)
        bd.line([(fx + 2.6, fy - 8.6), (fx + 2.2, fy - 5)], Kx["c"], 1)
        # face
        bd.px(fx - 1.2, fy - 1.6, Kx["e"]); bd.px(fx + 1.2, fy - 1.6, Kx["e"])
        bd.px(fx - 1.2, fy - 1.0, Kx["g"]); bd.px(fx + 1.2, fy - 1.0, Kx["g"])
        bd.px(fx, fy + 0.8, Kx["e"])
        bd.px(fx - 1.6, fy + 2.2, (255, 255, 255, 255)); bd.px(fx + 1.6, fy + 2.2, (255, 255, 255, 255))
        bd.line([(fx - 2.2, fy + 3.2), (fx, fy + 4.2), (fx + 2.2, fy + 3.2)], Kx["d"], 1)
        # belly lighter
        bd.ellipse((fx - 2.4, fy + 3, fx + 2.4, fy + 6), Kx["c"])
        _outline_comp(c, bd, out)
        if anim == "attack":
            glow(c, fx + 4, fy, 7 + 4 * a, Kx["g"], 0.3 * a, 4, seed=pose.i)
            if pose.i % 3 == 2:
                # sonic ring
                c.arc((fx + 2, fy - 8, fx + 18, fy + 8), -50, 50, Kx["g2"], 1)
                c.arc((fx + 4, fy - 5, fx + 14, fy + 5), -50, 50, Kx["e"], 1)

    elif kind == "jelly":
        jc = Canvas(W, H)
        pulse = math.sin(t * math.tau) * 1.2 if anim != "attack" else 1.5 + a * 1.5
        # tentacles
        for k in range(5):
            ox = fx - 8 + k * 4
            wave = math.sin(t * math.tau * 2 + k * 1.1) * 2.4
            length = 13 + (k % 2) * 4 - a * 3
            pts = [(ox, fy + 4), (ox + wave * 0.5, fy + 4 + length * 0.45), (ox + wave, fy + 4 + length)]
            jc.line(pts, Kx["a"] if k % 2 else Kx["b"], 2)
            jc.px(ox + wave, fy + 4 + length, Kx["g2"])
            jc.px(ox + wave * 0.5, fy + 4 + length * 0.45, Kx["g"])
        # dome
        dw = 11 + pulse * 0.6
        dh = 9 + pulse * 0.4 - a * 1.0
        jc.ellipse((fx - dw, fy - dh, fx + dw, fy + dh * 0.55), Kx["b"])
        jc.ellipse((fx - dw * 0.85, fy - dh * 0.95, fx + dw * 0.7, fy + dh * 0.1), Kx["c"])
        jc.ellipse((fx - dw * 0.55, fy - dh * 0.9, fx + dw * 0.25, fy - dh * 0.35), Kx["g"])
        # frilly rim
        for k in range(-4, 5):
            jc.px(fx + k * 2.6, fy + dh * 0.5 + (k % 2) * 1.2, Kx["cl2"])
        # inside glow & core
        jc.ellipse((fx - 4.5, fy - 4.5, fx + 4.5, fy + 3.5), Kx["g"])
        jc.ellipse((fx - 2.5, fy - 2.8, fx + 2.5, fy + 1.8), Kx["g2"])
        jc.px(fx, fy - 1, Kx["e"])
        jc.px(fx - 5.5, fy - 5, Kx["pearl"] if "pearl" in Kx else Kx["c"])
        jc.px(fx - 6.5, fy - 3.5, Kx["g2"])
        _outline_comp(c, jc, out)
        glow(c, fx, fy, 13 + 5 * a, Kx["g"], 0.20 + 0.22 * a, 4, seed=8 + pose.i)
        c.ellipse((fx - 2.6, fy - 2.8, fx + 2.6, fy + 2.0), Kx["g2"])
        c.px(fx, fy - 1, Kx["e"])
        # floating bubbles
        for k in range(4):
            bx = fx - 12 + (k * 8 + pose.i * 3) % 24
            by = fy - 16 + (k * 5 + pose.i) % 9
            c.px(bx, by, with_alpha(Kx["g2"], 200)); c.px(bx + 1, by, with_alpha(Kx["g"], 160))
        if anim == "attack" and pose.i % 3 == 2:
            for k in range(3):
                c.px(fx + 10 + k * 3, fy - 2 + k * 2 - (k % 2) * 3, Kx["e"])

    elif kind == "chrono":
        # floating clock-eye wisp
        ring_c = Canvas(W, H)
        spin = t * math.tau * (2 if anim == "move" else 0.6)
        # outer broken ring
        for k in range(24):
            ang = k / 24 * math.tau + spin * 0.4
            if k in (5, 6, 15, 16):
                continue
            px_ = fx + math.cos(ang) * 15
            py_ = fy + math.sin(ang) * 13
            ring_c.px(px_, py_, Kx["c"] if k % 3 else Kx["b"])
            ring_c.px(px_, py_ + 1, Kx["a"])
            if k % 4 == 0:
                ring_c.px(fx + math.cos(ang) * 12.5, fy + math.sin(ang) * 10.5, Kx["g2"])
        # orbiting shards
        for k in range(4):
            ang = k * 1.57 + spin
            sx = fx + math.cos(ang) * 12
            sy = fy + math.sin(ang) * 10
            ring_c.poly([(sx - 2, sy), (sx, sy - 3.5), (sx + 2, sy), (sx, sy + 2)], Kx["g"] if k % 2 else Kx["e"])
            ring_c.px(sx, sy - 1, Kx["g2"])
        _outline_comp(c, ring_c, out)
        bd = Canvas(W, H)
        bd.ellipse((fx - 8, fy - 8, fx + 8, fy + 8), Kx["a"])
        bd.ellipse((fx - 6.5, fy - 6.5, fx + 6.5, fy + 6.5), Kx["b"])
        bd.ellipse((fx - 4.6, fy - 4.6, fx + 4.6, fy + 4.6), Kx["d"])
        bd.ellipse((fx - 3.6, fy - 3.6, fx + 3.6, fy + 3.6), Kx["g"])
        bd.ellipse((fx - 2.4, fy - 2.4, fx + 2.4, fy + 2.4), Kx["e"])
        bd.px(fx + 0.8, fy - 0.4, Kx["d"]); bd.px(fx + 1.6, fy - 0.4, Kx["d"])
        # clock hands
        bd.line([(fx, fy), (fx + math.cos(spin * 2) * 3, fy + math.sin(spin * 2) * 3)], Kx["d"], 1)
        bd.line([(fx, fy), (fx + math.cos(-spin * 3) * 2, fy + math.sin(-spin * 3) * 2)], Kx["c"], 1)
        # crown ticks
        for k in range(4):
            ang = k * 1.57 + 0.78
            bd.px(fx + math.cos(ang) * 7.4, fy + math.sin(ang) * 7.4, Kx["c"])
        _outline_comp(c, bd, out)
        glow(c, fx, fy, 12 + 5 * a, Kx["g"], 0.2 + 0.25 * a, 4, seed=11 + pose.i)
        if anim == "attack" and pose.i % 3 == 2:
            tx, ty = fx + 16, fy - 2
            lc2 = Canvas(W, H)
            lc2.line([(tx - 6, ty), (tx + 6, ty)], Kx["e"], 1)
            lc2.line([(tx, ty - 4), (tx, ty + 4)], Kx["e"], 1)
            lc2.line([(tx - 4, ty - 2), (tx - 2, ty - 4)], Kx["g2"], 1); lc2.line([(tx + 2, ty + 4), (tx + 4, ty + 2)], Kx["g2"], 1)
            c.img.alpha_composite(lc2.img)

    else:  # eye â€” Pendulum Eye of the Last Hour
        ring_c = Canvas(W, H)
        spin = t * math.tau * (1.5 if anim == "move" else 0.4)
        # outer gold rings
        for k in range(30):
            ang = k / 30 * math.tau
            px_ = fx + math.cos(ang) * 14.5
            py_ = fy + math.sin(ang) * 13.5
            ring_c.px(px_, py_, Kx["c"] if k % 2 else Kx["b"])
            ring_c.px(px_, py_ + 1, Kx["d"])
        for k in range(8):
            ang = k / 8 * math.tau + spin
            gx = fx + math.cos(ang) * 16.5
            gy = fy + math.sin(ang) * 15.0
            ring_c.poly([(gx, gy - 2.6), (gx + 2.2, gy), (gx, gy + 2.6), (gx - 2.2, gy)], Kx["c"] if k % 2 else Kx["w"])
            ring_c.px(gx, gy - 1, Kx["g2"])
        ring_c.line([(fx, fy + 13), (fx + math.sin(spin * 2) * 5, fy + 21)], Kx["c"], 2)
        ring_c.poly([(fx + math.sin(spin * 2) * 5 - 3, fy + 20), (fx + math.sin(spin * 2) * 5 + 3, fy + 20), (fx + math.sin(spin * 2) * 5, fy + 24)], Kx["w"])
        _outline_comp(c, ring_c, out)
        bd = Canvas(W, H)
        # sclera + iris + slit
        bd.ellipse((fx - 11, fy - 7.5, fx + 11, fy + 7.5), Kx["b"])
        bd.ellipse((fx - 9.5, fy - 6.2, fx + 6.5, fy + 3.0), Kx["c"])
        bd.ellipse((fx - 4.5 - a * 1.5, fy - 4.5, fx + 5.5 - a * 1.5, fy + 4.5), Kx["cl"])
        bd.ellipse((fx - 3.0 - a * 1.5, fy - 3.2, fx + 4.4 - a * 1.5, fy + 3.4), Kx["g"])
        bd.poly([(fx + 0.6 - a * 1.5, fy - 3.4), (fx + 2.2 - a * 1.5, fy), (fx + 0.6 - a * 1.5, fy + 3.4), (fx - 0.6 - a * 1.5, fy), ], Kx["d"])
        bd.px(fx - 0.6 - a * 1.5, fy - 1.6, Kx["g2"]); bd.px(fx + 1.6 - a * 1.5, fy - 2.0, Kx["e"])
        # upper lid shadow
        bd.line([(fx - 10, fy - 3), (fx - 5, fy - 7), (fx + 5, fy - 7), (fx + 10, fy - 3)], Kx["d"], 2)
        bd.line([(fx - 8, fy - 5), (fx - 3, fy - 7.6)], Kx["c"], 1)
        _outline_comp(c, bd, out)
        glow(c, fx - a * 1.5, fy, 13 + 5 * a, Kx["g"], 0.18 + 0.22 * a, 4, seed=13 + pose.i)
        if anim == "attack" and pose.i % 3 == 2:
            bx, by = fx + 15, fy
            glow(c, bx, by, 7, Kx["g"], 0.45, 4, seed=4)
            c.ellipse((bx - 2.2, by - 2.2, bx + 2.2, by + 2.2), Kx["g2"])
            c.px(bx, by - 1, Kx["e"])
    return c


# ---------------------------------------------------------------------------
# CONSTRUCTS â€” Root Sentinel, Forge Golem, Shard Colossus
# ---------------------------------------------------------------------------
def draw_construct(spec: dict, pose: EPose) -> Canvas:
    Kx = spec["K"]
    style = spec.get("style", "golem")
    W = H = 48
    out = N["OUT"]
    c = Canvas(W, H)
    t = pose.t
    anim = pose.anim
    a = pose.a

    bob = math.sin(t * math.tau) * 0.8 if anim == "idle" else 0.0
    sway = math.sin(t * math.tau + 0.5) * 1.0 if anim == "idle" else 0.0
    lunge = 0.0
    arm_raise = 0.0
    arm_slam = 0.0
    if anim == "move":
        bob = -abs(math.sin(t * math.tau)) * 1.8
        sway = math.cos(t * math.tau) * 2.0
        lunge = 0.8
    elif anim == "attack":
        ph = [0.15, 0.7, 1.0][pose.i % 3]
        arm_raise = 1.0 if pose.i % 3 == 0 else 0.0
        arm_slam = 0.0 if pose.i % 3 == 0 else ph
        lunge = 2.5 * (0.0 if pose.i % 3 == 0 else ph)
        bob = 0.8
    elif anim == "damage":
        lunge = -2.5; bob = 1.2
    elif anim == "death":
        bob = 1.0 + t * 6.0; lunge = t * 1.5

    if style == "treant":
        # rooted legs
        lg = Canvas(W, H)
        for ox, w, col, hi in ((-7, 4, Kx["d"], Kx["a"]), (7, 5, Kx["a"], Kx["b"])):
            bx = 24 + ox + lunge * 0.4
            pts_r = [(bx - 1, 31), (bx - w - 1 + sway * 0.3, 44), (bx - w - 4, 46), (bx + w + 2, 46), (bx + w + 1 - sway * 0.3, 44), (bx + 2, 31)]
            lg.poly(pts_r, col)
            lg.line([(bx - w + 1, 34), (bx - w - 1 + sway * 0.3, 45)], hi, 1)
            lg.line([(bx + 1, 36), (bx + w, 45)], Kx["d"], 1)
            # root toes
            lg.line([(bx - w - 2, 45), (bx - w - 5, 46)], col, 2)
            lg.line([(bx + w + 1, 45), (bx + w + 4, 46)], col, 2)
        _outline_comp(c, lg, out)
        # back canopy & back arm
        bc = Canvas(W, H)
        cx0 = 24 + lunge - 1
        cy0 = 19 + bob * 0.5
        bc.line([(cx0 - 8, 24 + bob), (cx0 - 14 - arm_raise * 2, 30 - arm_raise * 12 + arm_slam * 16)], Kx["a"], 5)
        bc.line([(cx0 - 8, 24 + bob), (cx0 - 14 - arm_raise * 2, 30 - arm_raise * 12 + arm_slam * 16)], Kx["b"], 1)
        bc.ellipse((cx0 - 15 - sway * 0.5, cy0 - 11, cx0 + 6, cy0 + 2), Kx["cl"])
        bc.ellipse((cx0 - 11 - sway * 0.5, cy0 - 9, cx0 + 3, cy0 - 1), Kx["cl2"])
        for k in range(6):
            lx = cx0 - 13 + k * 3.4
            ly = cy0 - 12 + (k % 3) * 2.4
            bc.poly([(lx - 3, ly + 2), (lx, ly - 4), (lx + 3, ly + 2)], Kx["b"] if k % 2 else Kx["c"])
        _outline_comp(c, bc, out)
        # trunk torso
        tr = Canvas(W, H)
        tx = 24 + lunge + sway * 0.2
        pts_t = [(tx - 8, 42), (tx - 9, 32 + bob * 0.3), (tx - 6, 23 + bob * 0.5), (tx + 4, 22 + bob * 0.5), (tx + 9, 29 + bob * 0.3), (tx + 8, 42)]
        tr.poly(pts_t, Kx["a"])
        tr.poly([(tx - 5, 40), (tx - 6, 31 + bob * 0.3), (tx - 4, 25 + bob * 0.5), (tx + 2, 25 + bob * 0.5), (tx + 4, 32 + bob * 0.3), (tx + 3, 40)], Kx["b"])
        # bark grooves
        for k in range(4):
            yy = 27 + k * 3.6 + bob * 0.3
            tr.line([(tx - 6 + (k % 2), yy), (tx - 3, yy + 1.6), (tx - 3, yy + 3.6)], Kx["d"], 1)
            tr.line([(tx + 4, yy + 0.6), (tx + 6, yy + 2)], Kx["d"], 1)
        # hollow face with glowing amber eyes
        tr.poly([(tx - 4.5, 27 + bob * 0.4), (tx + 3.5, 26 + bob * 0.4), (tx + 4.2, 33 + bob * 0.4), (tx, 35.5 + bob * 0.4), (tx - 4.8, 32 + bob * 0.4)], Kx["d"])
        tr.px(tx - 1.6, 29.6 + bob * 0.4, Kx["e"]); tr.px(tx - 0.2, 29.6 + bob * 0.4, Kx["e"])
        tr.px(tx + 2.2, 29.2 + bob * 0.4, Kx["e"]); tr.px(tx + 3.2, 29.2 + bob * 0.4, Kx["e"])
        tr.line([(tx - 1, 32.4 + bob * 0.4), (tx + 2.4, 32 + bob * 0.4)], Kx["g"], 1)
        # moss & amber sap
        tr.px(tx - 5, 34, Kx["g2"]); tr.px(tx - 4, 36, Kx["g"]); tr.px(tx + 6, 30, Kx["cl2"])
        _outline_comp(c, tr, out)
        # front arm (giant branch club)
        fc = Canvas(W, H)
        shx, shy = tx + 6, 27 + bob * 0.5
        if arm_raise > 0.5:
            el = (shx + 7, shy - 7)
            hd = (shx + 9, shy - 14)
            club_end = (shx + 11, shy - 22)
        elif arm_slam > 0:
            el = (shx + 8, shy + 3 - 1 + arm_slam * 2)
            hd = (shx + 11 + arm_slam * 2, shy + 9 + arm_slam * 4)
            club_end = (shx + 13 + arm_slam * 3, shy + 17 + arm_slam * 5)
        else:
            el = (shx + 6, shy + 6 + sway * 0.5)
            hd = (shx + 8, shy + 12 + sway * 0.5)
            club_end = (shx + 9.5, shy + 20 + sway * 0.5)
        _limb_pts(fc, [(shx, shy), el, hd], 4, Kx["a"], Kx["b"])
        # club: thick gnarled wood
        fc.line([hd, club_end], Kx["d"], 5)
        fc.line([(hd[0] + 1, hd[1] - 1), (club_end[0] + 1, club_end[1] - 1)], Kx["b"], 2)
        fc.line([(hd[0] - 1, hd[1]), (club_end[0] - 1, club_end[1])], Kx["a"], 1)
        # club knots & glowing thorns
        for k in range(3):
            q = lerp(hd, club_end, 0.35 + k * 0.3)
            fc.poly([(q[0] - 3, q[1] + 1), (q[0] - 6.5, q[1] - 2), (q[0] - 2.5, q[1] - 2)], Kx["c"])
            fc.poly([(q[0] + 3, q[1]), (q[0] + 6, q[1] - 3), (q[0] + 2.5, q[1] - 2)], Kx["c"])
            fc.px(q[0] - 6, q[1] - 2, Kx["g2"]); fc.px(q[0] + 5.4, q[1] - 2.6, Kx["g2"])
            fc.px(q[0] + 0.6, q[1] + 0.4, Kx["g"])
        # shoulder foliage
        fc.poly([(shx - 3, shy - 2), (shx - 5, shy - 8), (shx, shy - 5), (shx + 3, shy - 9), (shx + 4, shy - 2)], Kx["b"])
        fc.px(shx + 1, shy - 5, Kx["c"])
        _outline_comp(c, fc, out)
        if arm_slam > 0.5:
            glow(c, club_end[0] + 2, 44, 10, Kx["g"], 0.35, 4, seed=pose.i)
            for k in range(4):
                c.px(club_end[0] - 4 - k * 2, 44 - (k % 2), Kx["g2"])
        # extra canopy leaves on top
        tp = Canvas(W, H)
        for k in range(5):
            lx = 24 + lunge - 9 + k * 4.4 + sway * 0.4
            ly = 13 + bob * 0.5 + (k % 2) * 1.8
            tp.poly([(lx - 3.5, ly + 3), (lx + (k - 2) * 0.6, ly - 4.5), (lx + 3.5, ly + 2.4)], Kx["c"] if k % 2 else Kx["b"])
        tp.px(24 + lunge - 1, 9 + bob * 0.5, Kx["cl2"])
        _outline_comp(c, tp, out)

    elif style == "golem":
        # blocky iron furnace golem
        lg = Canvas(W, H)
        for ox, col, hi in ((-7, Kx["d"], Kx["a"]), (7, Kx["a"], Kx["b"])):
            bx = 24 + ox + lunge * 0.3
            lg.rect((bx - 4.5, 31, bx + 4.5, 43), col)
            lg.rect((bx - 4.5, 31, bx - 2.5, 43), hi)
            lg.rect((bx - 5.5, 42, bx + 5.5, 46), Kx["d"])
            lg.line([(bx - 5, 44), (bx + 5, 44)], Kx["c"], 1)
            lg.px(bx - 3.5, 43, Kx["w"]); lg.px(bx + 3.5, 43, Kx["w"])
            lg.px(bx - 2, 35, Kx["w"]); lg.px(bx - 2, 39, Kx["w"])
        _outline_comp(c, lg, out)
        # back arm
        ba = Canvas(W, H)
        bsx, bsy = 24 + lunge - 11, 27 + bob
        if anim == "attack" and pose.i % 3 == 0:
            bsy -= 5
        ba.line([(bsx, bsy), (bsx - 4, bsy + 7), (bsx - 4, bsy + 14)], Kx["d"], 5)
        ba.line([(bsx - 1, bsy), (bsx - 5, bsy + 7), (bsx - 5, bsy + 14)], Kx["a"], 1)
        ba.rect((bsx - 8, bsy + 13, bsx, bsy + 19), Kx["a"])
        ba.line([(bsx - 7, bsy + 14), (bsx - 1, bsy + 14)], Kx["b"], 1)
        _outline_comp(c, ba, out)
        # torso block
        tr = Canvas(W, H)
        tx = 24 + lunge
        ty = 24 + bob
        tr.poly([(tx - 11, ty - 4), (tx + 11, ty - 4), (tx + 9, ty + 12), (tx - 9, ty + 12)], Kx["a"])
        tr.poly([(tx - 9, ty - 3), (tx + 10, ty - 3), (tx + 8, ty + 1), (tx - 8, ty + 1)], Kx["b"])
        tr.line([(tx - 9, ty + 11), (tx + 9, ty + 11)], Kx["d"], 2)
        tr.line([(tx - 8, ty + 3), (tx - 7, ty + 9)], Kx["c"], 1)
        # furnace grate in chest
        furn = 1.0 if anim != "damage" else 0.4
        tr.rect((tx - 5, ty + 3, tx + 5, ty + 9), Kx["d"])
        tr.rect((tx - 4, ty + 4, tx + 4, ty + 8), Kx["g"])
        tr.rect((tx - 2.5, ty + 5, tx + 2.5, ty + 7), Kx["g2"])
        for k in range(3):
            tr.line([(tx - 3 + k * 3, ty + 4), (tx - 3 + k * 3, ty + 8)], Kx["d"], 1)
        tr.px(tx, ty + 5, Kx["e"])
        # rivets
        for k in range(4):
            tr.px(tx - 8 + k * 5.2, ty - 2, Kx["w"])
            tr.px(tx - 7 + k * 5.0, ty + 10.5, Kx["w"])
        # shoulder stacks / chimneys
        tr.rect((tx - 11, ty - 9, tx - 5, ty - 4), Kx["a"]); tr.rect((tx - 10, ty - 8, tx - 6, ty - 5), Kx["b"])
        tr.rect((tx - 9, ty - 12, tx - 7, ty - 9), Kx["d"])
        tr.rect((tx + 5, ty - 8, tx + 11, ty - 4), Kx["a"]); tr.rect((tx + 6, ty - 7, tx + 10, ty - 5), Kx["b"])
        _outline_comp(c, tr, out)
        glow(c, tx, ty + 6, 11, Kx["g"], 0.22, 3, seed=pose.i + 2)
        # head (small, sunk into shoulders)
        hd = Canvas(W, H)
        hx_, hy_ = tx + 1, ty - 7
        hd.rect((hx_ - 4, hy_ - 4, hx_ + 5, hy_ + 2), Kx["a"])
        hd.rect((hx_ - 4, hy_ - 4, hx_ + 5, hy_ - 3), Kx["b"])
        hd.rect((hx_ - 2, hy_ - 1, hx_ + 4, hy_ + 1), Kx["d"])
        hd.px(hx_ + 0.5, hy_, Kx["e"]); hd.px(hx_ + 2.6, hy_, Kx["e"])
        hd.rect((hx_ - 1, hy_ - 7, hx_ + 2, hy_ - 4), Kx["a"])
        hd.line([(hx_ - 1, hy_ - 7), (hx_ + 2, hy_ - 7)], Kx["b"], 1)
        _outline_comp(c, hd, out)
        # front arm (massive piston hammer)
        fa = Canvas(W, H)
        if anim == "attack" and pose.i % 3 == 0:
            shx, shy = tx + 10, ty - 8
            el = (tx + 15, ty - 13)
            hd2 = (tx + 16, ty - 20)
            fist = (tx + 16, ty - 24)
        elif arm_slam > 0:
            shx, shy = tx + 10, ty - 1
            el = (tx + 14, ty + 4 + arm_slam * 2)
            hd2 = (tx + 15 + arm_slam, ty + 10 + arm_slam * 3)
            fist = (tx + 15 + arm_slam * 2, ty + 14 + arm_slam * 4)
        else:
            shx, shy = tx + 10, ty - 1 + bob * 0.2
            el = (tx + 14, ty + 4 + bob * 0.2)
            hd2 = (tx + 15, ty + 9 + bob * 0.2)
            fist = (tx + 15, ty + 13 + bob * 0.2)
        fa.line([shx and (shx, shy), el], Kx["b"], 5)
        fa.line([(shx + 1, shy - 1), (el[0] + 1, el[1] - 1)], Kx["c"], 1)
        fa.line([el, hd2], Kx["a"], 5)
        fa.line([(el[0] - 1, el[1]), (hd2[0] - 1, hd2[1])], Kx["c"], 1)
        fa.ellipse((el[0] - 2.5, el[1] - 2.5, el[0] + 2.5, el[1] + 2.5), Kx["w"])
        fa.px(el[0], el[1], Kx["d"])
        # huge fist block
        fx0, fy0 = fist
        fa.rect((fx0 - 5, fy0 - 4, fx0 + 5, fy0 + 4), Kx["a"])
        fa.rect((fx0 - 5, fy0 - 4, fx0 + 5, fy0 - 2), Kx["b"])
        fa.rect((fx0 - 4, fy0 + 2, fx0 + 4, fy0 + 4), Kx["d"])
        fa.line([(fx0 - 4, fy0 - 1), (fx0 + 4, fy0 - 1)], Kx["c"], 1)
        for k in range(3):
            fa.line([(fx0 - 2.5 + k * 2.5, fy0 + 1), (fx0 - 2.5 + k * 2.5, fy0 + 4)], Kx["d"], 1)
        fa.px(fx0 - 3, fy0 + 1, Kx["w"]); fa.px(fx0 + 3, fy0 + 1, Kx["w"])
        # knuckle glow slots
        fa.px(fx0 - 2, fy0 - 3, Kx["g2"]); fa.px(fx0 + 2, fy0 - 3, Kx["g2"])
        _outline_comp(c, fa, out)
        if arm_slam > 0.7 or (anim == "attack" and pose.i % 3 == 2):
            gy = min(45, fist[1] + 5)
            glow(c, fist[0] + 1, gy + 2, 11, Kx["g"], 0.42, 4, seed=6)
            for k in range(5):
                c.px(fist[0] - 2 + k * 2.4, 45 - (k % 2), Kx["g2"] if k % 2 else Kx["g"])
            c.line([(fist[0] - 4, 46), (fist[0] - 9, 45)], Kx["d"], 2)
            c.line([(fist[0] + 4, 46), (fist[0] + 9, 45)], Kx["d"], 2)
            c.px(fist[0] - 8, 45, Kx["g"])
        # smoke puffs from chimney
        for k in range(3):
            sx = tx - 8 + (k + pose.i) % 3
            sy = ty - 14 - k * 3.4
            c.px(sx, sy, with_alpha(Kx["c"], 150 - k * 35))
            c.px(sx + 1, sy, with_alpha(Kx["b"], 120 - k * 30))

    else:  # shard colossus (floating crystal giant)
        float_y = math.sin(t * math.tau) * 2.0 if anim != "death" else t * 5.0
        cx0 = 24 + lunge
        cy0 = 25 + float_y + bob * 0.4
        # orbiting shard halo
        hl = Canvas(W, H)
        spin = t * math.tau * 0.8 + a * 1.4
        for k in range(10):
            ang = k / 10 * math.tau + spin
            rr = 18 + (k % 2) * 2.5
            sx = cx0 + math.cos(ang) * rr
            sy = cy0 + 1 + math.sin(ang) * 11
            ll = 3.0 + (k % 3) * 1.2
            hl.poly([(sx, sy - ll), (sx + 1.8, sy), (sx, sy + ll), (sx - 1.8, sy)], Kx["b"] if k % 2 else Kx["a"])
            hl.px(sx, sy - ll * 0.5, Kx["c"] if k % 3 else Kx["g2"])
        _outline_comp(c, hl, out)
        # back shard arm
        ba = Canvas(W, H)
        if anim == "attack":
            off = (0.0, 0.0, 0.0)[pose.i % 3], (0.0, 0.0, 0.0)[pose.i % 3]
        # floating shoulder shards
        for sgn, col, hi in ((-1, Kx["a"], Kx["b"]), (1, Kx["b"], Kx["c"])):
            if anim == "attack" and pose.i % 3 == 0:
                ax, ay = cx0 + sgn * 10, cy0 - 15
            elif arm_slam > 0:
                ax, ay = cx0 + sgn * (15 + arm_slam * 2), cy0 + 3 + arm_slam * 6
            else:
                ax, ay = cx0 + sgn * (15 + math.sin(t * math.tau + sgn) * 1.0), cy0 + 1 + math.sin(t * math.tau + sgn * 2) * 1.5
            ba.poly([(cx0 + sgn * 8, cy0 - 3), (ax - 2.2, ay + 2.5), (ax + 1.2, ay - 3), (ax + 3.2, ay + 3), (cx0 + sgn * 8, cy0 + 4)], col)
            ba.line([(cx0 + sgn * 8, cy0 - 2), (ax, ay - 2.5)], hi, 1)
            ba.px(ax, ay, Kx["g2"])
            # orbiting small shards near arm
            for j in range(2):
                qx = ax + sgn * (3 + j * 3)
                qy = ay - 4 + j * 5
                ba.poly([(qx, qy - 2.4), (qx + 1.8, qy), (qx, qy + 2.4), (qx - 1.8, qy)], Kx["c"] if j else Kx["a"])
        _outline_comp(c, ba, out)
        # core torso â€” big faceted gem
        tr = Canvas(W, H)
        pts = [(cx0, cy0 - 12), (cx0 + 8, cy0 - 7), (cx0 + 9.5, cy0 + 2), (cx0 + 5, cy0 + 10), (cx0, cy0 + 13), (cx0 - 5, cy0 + 10), (cx0 - 9.5, cy0 + 2), (cx0 - 8, cy0 - 7)]
        tr.poly(pts, Kx["a"])
        tr.poly([(cx0, cy0 - 12), (cx0 + 8, cy0 - 7), (cx0 + 4, cy0 + 1), (cx0, cy0 - 1)], Kx["b"])
        tr.poly([(cx0, cy0 - 12), (cx0 - 8, cy0 - 7), (cx0 - 4, cy0 + 2), (cx0, cy0 - 1)], Kx["c"])
        tr.poly([(cx0, cy0 - 1), (cx0 + 4, cy0 + 1), (cx0 + 5, cy0 + 10), (cx0, cy0 + 13)], Kx["a"])
        tr.poly([(cx0, cy0 - 1), (cx0 - 4, cy0 + 2), (cx0 - 5, cy0 + 10), (cx0, cy0 + 13)], Kx["cl"])
        tr.line([(cx0, cy0 - 12), (cx0, cy0 - 1), (cx0, cy0 + 13)], Kx["c"], 1)
        tr.line([(cx0 - 8, cy0 - 7), (cx0 - 4, cy0 + 2), (cx0, cy0 + 13)], Kx["g"], 1)
        tr.line([(cx0 + 8, cy0 - 7), (cx0 + 4, cy0 + 1)], Kx["g2"], 1)
        # core eye / singularity
        core_x, core_y = cx0 + 1 + a * 1.5, cy0 + 1
        tr.ellipse((core_x - 4.2, core_y - 4.8, core_x + 4.2, core_y + 4.8), Kx["d"])
        tr.ellipse((core_x - 2.8, core_y - 3.4, core_x + 2.8, core_y + 3.4), Kx["g"])
        tr.ellipse((core_x - 1.2, core_y - 1.8, core_x + 1.2, core_y + 1.8), Kx["e"])
        _outline_comp(c, tr, out)
        glow(c, core_x, core_y, 13 + 4 * a, Kx["g"], 0.24 + 0.2 * a, 4, seed=9 + pose.i)
        c.ellipse((core_x - 2.6, core_y - 2.6, core_x + 2.6, core_y + 2.6), Kx["g"])
        c.ellipse((core_x - 1.2, core_y - 1.4, core_x + 1.2, core_y + 1.4), Kx["e"])
        # crown shards on top
        cr = Canvas(W, H)
        for k, (ox, hh) in enumerate([(-5, 6), (-1.5, 9), (2.5, 7.5), (6, 5)]):
            sx = cx0 + ox
            cr.poly([(sx - 2.4, cy0 - 10), (sx + (ox * 0.25), cy0 - 12 - hh), (sx + 2.4, cy0 - 10.5)], Kx["c"] if k % 2 else Kx["b"])
            cr.px(sx + ox * 0.2, cy0 - 12 - hh * 0.7, Kx["g2"])
        _outline_comp(c, cr, out)
        if anim == "attack" and pose.i % 3 == 2:
            # firing a shard volley forward
            for k in range(4):
                qx = cx0 + 12 + k * 5
                qy = cy0 - 6 + k * 3.4
                sh = Canvas(W, H)
                sh.poly([(qx + 3, qy), (qx, qy - 2.2), (qx - 2, qy), (qx, qy + 2.2)], Kx["g"] if k % 2 else Kx["e"])
                sh.px(qx, qy, Kx["g2"])
                c.img.alpha_composite(sh.img)
            glow(c, cx0 + 14, cy0 - 1, 8, Kx["g"], 0.35, 4, seed=pose.i + 5)
    return c


def _limb_pts(c: Canvas, pts, width, col, hi):
    c.line(pts, col, width)
    c.line([(p[0], p[1] - 1) for p in pts], hi, 1)


# ---------------------------------------------------------------------------
# ENEMY REGISTRY
# ---------------------------------------------------------------------------
def _e(key, name, region, style, builder, ai, Kx, **kw):
    spec = dict(key=key, name=name, region=region, style=style, builder=builder, ai=ai, K=Kx, **kw)
    return spec


ENEMIES: dict[str, dict] = {}


def _reg(spec):
    ENEMIES[spec["key"]] = spec


# --- Region 1: Forgotten Kingdom -------------------------------------------
_reg(_e("hollow_squire", "Hollow Squire", "forgotten", "squire", "humanoid", "walker",
         K(F, "STONE0", "STONE2", "STONE3", "STONE4", "BANNER0", "BANNER1", "CYAN1", "CYAN2", "CYAN3", "BANNER2", "STONE1", "STONE5"),
         kind="squire", weapon="cleaver", size=0.95, hand_rest=(6, 7), weapon_rest=0.9, weapon_up=-2.0, weapon_down=0.9, emblem=True))
_reg(_e("grave_moth", "Grave Moth", "forgotten", "moth", "flyer", "flyer_bomber",
         K(F, "NIGHT0", "BANNER0", "BANNER1", "BANNER2", "DUSK0", "DUSK1", "CYAN1", "CYAN2", "EMBER2", "BANNER3", "NIGHT1", "DUSK3")))
_reg(_e("bone_archer", "Bone Archer", "forgotten", "archer", "humanoid", "shooter",
         K(F, "STONE0", "STONE1", "STONE2", "STONE4", "DUSK0", "DUSK1", "EMBER1", "EMBER2", "MOON", "EMBER1", "WOOD1", "STONE5"),
         kind="skull", weapon="bow", size=0.98, hand_rest=(7.5, 7.0), weapon_rest=0.0, weapon_up=0.0, weapon_down=0.0, cape=False, pauldron=False,
         tabard=False, hand_aim=True))

# --- Region 2: Eternal Forest ----------------------------------------------
_reg(_e("thorn_crawler", "Thorn Crawler", "forest", "crawler", "beast", "walker",
         K(FO, "BARK0", "BARK2", "BARK3", "LEAF4", "LEAF0", "LEAF2", "GLOW1", "GLOW2", "SPORE2", "SPORE2", "BARK1", "BARK5"),
         size=1.0, rx=10.5, ry=6.0))
_reg(_e("spore_wisp", "Spore Wisp", "forest", "wisp", "flyer", "shooter_flyer",
         K(FO, "BARK1", "LEAF1", "LEAF3", "LEAF5", "GLOW0", "GLOW2", "SPORE1", "SPORE2", "SPORE3", "SPORE3", "GLOW0", "GLOW3")))
_reg(_e("root_sentinel", "Root Sentinel", "forest", "treant", "construct", "heavy",
         K(FO, "BARK0", "BARK2", "BARK3", "LEAF4", "BARK1", "LEAF2", "SPORE1", "SPORE2", "SPORE3", "LEAF5", "MOSS0", "MOSS2"),
         size=1.0))

# --- Region 3: Burning Depths ----------------------------------------------
_reg(_e("magma_hound", "Magma Hound", "depths", "hound", "beast", "charger",
         K(D, "ROCK0", "ROCK2", "ROCK3", "ROCK4", "NIGHT1", "ROCK1", "LAVA1", "LAVA3", "LAVA5", "ROCK5", "ASH0", "ROCK5"),
         size=1.02, rx=10.8, ry=6.2, claws=True))
_reg(_e("ash_wraith", "Ash Wraith", "depths", "wraith", "humanoid", "shooter_flyer",
         K(D, "NIGHT1", "NIGHT2", "ROCK3", "LAVA2", "IRON0", "NIGHT3", "LAVA1", "LAVA3", "LAVA4", "EMPTY" if False else "LAVA2", "ASH0", "ROCK5"),
         kind="hood", weapon="staff", float=True, size=0.95, hand_rest=(7.5, 2.5), weapon_rest=1.3, hand_aim=True, cape=True, pauldron=False, tabard=True))
_reg(_e("forge_golem", "Forge Golem", "depths", "golem", "construct", "heavy",
         K(D, "IRON0", "IRON1", "IRON2", "IRON4", "NIGHT1", "IRON3", "LAVA1", "LAVA3", "LAVA5", "IRON5", "LAVA0", "IRON5")))

# --- Region 4: Frozen Era --------------------------------------------------
_reg(_e("ice_shardling", "Ice Shardling", "frozen", "shard", "beast", "shooter",
         K(FR, "ICE0", "ICE1", "ICE2", "ICE4", "STONE1", "CRYSTAL1", "CRYSTAL1", "CRYSTAL2", "CRYSTAL3", "CRYSTAL3", "ICE0", "ICE5"),
         size=0.98, rx=9.5, ry=5.6))
_reg(_e("frost_bat", "Frost Bat", "frozen", "bat", "flyer", "flyer_dive",
         K(FR, "NIGHT1", "ICE1", "ICE2", "ICE4", "VIOLET0", "VIOLET1", "CRYSTAL1", "CRYSTAL2", "AURORA2", "CRYSTAL3", "ICE0", "ICE5")))
_reg(_e("glacial_knight", "Glacial Knight", "frozen", "glacial", "humanoid", "heavy",
         K(FR, "STONE0", "STONE2", "STONE3", "STONE4", "VIOLET0", "VIOLET1", "ICE2", "ICE4", "ICE5", "ICE3", "ICE1", "SILVER2"),
         kind="glacial", weapon="axe", size=1.18, hand_rest=(6.5, 7.5), weapon_rest=1.25, weapon_up=-2.0, weapon_down=1.0, slam=True, spikes=True, emblem=True))

# --- Region 5: Drowned City ------------------------------------------------
_reg(_e("drowned_thrall", "Drowned Thrall", "drowned", "thrall", "humanoid", "walker",
         K(DR, "TEAL0", "TEAL1", "TEAL2", "TEAL3", "CORAL0", "CORAL1", "GLOW1", "GLOW2", "GLOW3", "CORAL2", "STONE1", "TEAL4"),
         kind="fish", weapon="none", size=1.0, hunch=0.32, hand_rest=(7.5, 9.0), weapon_rest=1.2, cape=False, pauldron=False,
         tabard=False, hand_aim=True))
_reg(_e("abyss_jelly", "Abyss Jelly", "drowned", "jelly", "flyer", "shooter_flyer",
         K(DR, "DEEP1", "DEEP3", "DEEP4", "TEAL3", "TEAL0", "TEAL2", "GLOW1", "GLOW2", "GLOW3", "PEARL1", "VIOLET1", "TEAL4")))
_reg(_e("tide_priest", "Tide Priest", "drowned", "priest", "humanoid", "shooter",
         K(DR, "TEAL0", "STONE1", "STONE2", "STONE4", "TEAL0", "TEAL2", "GLOW1", "GLOW2", "GLOW3", "CORAL2", "CORAL0", "GOLD2"),
         kind="priest", weapon="staff", robe=True, cape=False, size=1.0, hand_rest=(7.5, 6.5), weapon_rest=1.35, hand_aim=True, pauldron=False,
         tabard=False, float=True))

# --- Region 6: Fractured Realm ---------------------------------------------
_reg(_e("rift_stalker", "Rift Stalker", "fractured", "stalker", "beast", "charger",
         K(FX, "GLASS0", "GLASS1", "GLASS2", "GLASS4", "VOID1", "GLASS1", "CYAN1", "CYAN2", "CYAN3", "MAGENTA2", "VOID1", "GLASS4"),
         size=1.05, rx=11.0, ry=5.6, claws=True))
_reg(_e("chrono_wisp", "Chrono Wisp", "fractured", "chrono", "flyer", "shooter_flyer",
         K(FX, "VOID2", "GLASS2", "GLASS3", "GLASS4", "VOID1", "GLASS1", "CYAN1", "CYAN2", "CYAN3", "GOLD2", "GLASS0", "MAGENTA2")))
_reg(_e("shard_colossus", "Shard Colossus", "fractured", "colossus", "construct", "heavy",
         K(FX, "VOID2", "GLASS2", "GLASS3", "GLASS4", "GLASS0", "GLASS1", "CYAN1", "CYAN2", "CYAN3", "MAGENTA2", "VOID1", "MAGENTA2")))

# --- Region 7: Last Hour ---------------------------------------------------
_reg(_e("hour_revenant", "Hour Revenant", "lasthour", "revenant", "humanoid", "walker",
         K(LH, "MARBLE0", "MARBLE1", "MARBLE2", "MARBLE4", "VOID2", "MARBLE2", "CYAN1", "CYAN2", "CYAN3", "CRIMSON1", "GOLD0", "GOLD2"),
         kind="revenant", weapon="greatsword", size=1.06, hand_rest=(6.2, 7.5), weapon_rest=1.2, weapon_up=-2.3, weapon_down=0.95,
         spikes=True, emblem=True, tabard=True, cape=True))
_reg(_e("pendulum_eye", "Pendulum Eye", "lasthour", "eye", "flyer", "shooter_flyer",
         K(LH, "VOID1", "VOID2", "MARBLE3", "GOLD2", "COSMIC1", "COSMIC2", "CRIMSON1", "CRIMSON2", "CYAN3", "GOLD3", "GOLD0", "GOLD3")))
_reg(_e("void_inquisitor", "Void Inquisitor", "lasthour", "inquisitor", "humanoid", "heavy",
         K(LH, "VOID1", "MARBLE1", "MARBLE2", "MARBLE4", "VOID2", "COSMIC1", "CRIMSON1", "CRIMSON2", "GOLD3", "GOLD2", "GOLD0", "GOLD3"),
         kind="inquisitor", weapon="scythe", size=1.16, hand_rest=(6.5, 7.5), weapon_rest=1.0, weapon_up=-2.2, weapon_down=1.05,
         spikes=True, emblem=True, cape=True, slab=True))


def draw_enemy(spec: dict, pose: EPose) -> Canvas:
    b = spec["builder"]
    if b == "humanoid":
        return draw_humanoid(spec, pose)
    if b == "beast":
        return draw_beast(spec, pose)
    if b == "flyer":
        return draw_flyer(spec, pose)
    return draw_construct(spec, pose)


def _post_fx(c: Canvas, pose: EPose, spec: dict) -> Canvas:
    W, H = c.w, c.h
    Kx = spec["K"]
    if pose.anim == "damage":
        arr = c.arr().astype(np.float32)
        m = arr[..., 3] > 0
        arr[m, :3] = arr[m, :3] * 0.3 + 255 * 0.7
        c.set_arr(np.clip(arr, 0, 255).astype(np.uint8))
        # hit burst
        star4(c, W - 10, H // 2 - 6, 4, (255, 255, 255, 255), Kx["g2"][:3] + (255,), 255)
        for k in range(4):
            ang = -0.9 + k * 0.5
            c.line([(W - 12 + math.cos(ang) * 4, H // 2 - 6 + math.sin(ang) * 4),
                    (W - 12 + math.cos(ang) * 10, H // 2 - 6 + math.sin(ang) * 10)], with_alpha(Kx["g2"], 230), 1)
        return c
    if pose.anim == "death":
        t = (pose.i + 1) / 3.0
        arr = c.arr()
        rng = np.random.default_rng(hash(spec["key"]) % 10000 + 7)
        noise = rng.random((H, W))
        yy = np.linspace(0, 1, H)[:, None]
        # dissolve starts at top-left, sweeping across
        sweep = 0.55 + 0.5 * t
        cc = np.linspace(0, 1, W)[None, :]
        cut = noise * 0.8 + (1 - yy) * 0.15 + (1 - cc) * 0.25
        arr[cut < (t * 1.05 - 0.05) * 0.95] *= 0  # remove pixels where noise below threshold
        # smarter: threshold mask upward drift
        arr2 = c.arr()
        row_phase = (rr := rng.random((H, W)))
        keep = (row_phase > (t * 1.15 - (1 - yy) * 0.35 - 0.02))
        # always keep a dissolving core for first frames
        arr2[~keep, 3] = 0
        c.set_arr(arr2)
        # drifting motes rising
        for k in range(int(8 + 20 * t)):
            r = np.random.default_rng(hash(spec["key"]) % 997 + k * 31 + pose.i * 7)
            x = int(r.integers(6, W - 6))
            y = int(H * 0.85 - r.random() * H * 0.75)
            col = Kx["g2"] if k % 3 == 0 else (Kx["g"] if k % 3 == 1 else Kx["c"])
            if 0 <= x < W and 0 <= y < H:
                c.px(x, y, with_alpha(col, int(235 - 90 * t)))
                if k % 4 == 0:
                    c.px(x, y - 1, with_alpha(col, 140))
        if pose.i == 1:
            glow(c, W / 2, H / 2, 12, Kx["g"], 0.18, 3, seed=pose.i + 2)
        return c
    if pose.anim == "attack" and pose.i == 2 and spec.get("ai") in ("shooter", "shooter_flyer"):
        # muzzle flash at the far right edge
        star4(c, W - 5, H // 2 - 4, 3, (255, 255, 255, 255), Kx["g2"][:3] + (255,), 235)
    return c


def draw_frame(spec: dict, anim: str, i: int) -> Canvas:
    n = ANIM_FRAMES[anim]
    pose = EPose(anim, i, n)
    c = draw_enemy(spec, pose)
    return _post_fx(c, pose, spec)


def generate_all():
    """Returns {key: {"name", "region", "ai", "frames": [PIL 13], "fps": 8}}."""
    out = {}
    for key, spec in ENEMIES.items():
        frames = []
        for anim in ("idle", "move", "attack", "damage", "death"):
            for i in range(ANIM_FRAMES[anim]):
                frames.append(draw_frame(spec, anim, i).to_pil())
        out[key] = {"name": spec["name"], "region": spec["region"], "ai": spec["ai"], "spec": spec,
                    "frames": frames, "fps": 8, "cols": 8, "tags": ANIM_TAGS, "frame_size": (48, 48)}
    return out

