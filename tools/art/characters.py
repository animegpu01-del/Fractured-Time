"""Supporting cast sprites: LYRA, The Blacksmith, The Lost Merchant, The Last Knight."""
from __future__ import annotations

import math
from dataclasses import dataclass

from PIL import Image, ImageDraw

from .pixelkit import Canvas, add, rot, lerp, glow, star4, with_alpha, mix
from .palettes import LYRA as L, NOX as N, FORGOTTEN as F, FOREST as FO, DEPTHS as D, LASTHOUR as LH, FROZEN as FR

W, H = 48, 64
OUT = N["OUT"]


def _leg(c: Canvas, hip, foot, col, col_hi, col_sh, boot, boot_hi, width=2.5, front=True):
    # simple bent leg using knee at midpoint biased forward
    mx, my = (hip[0] + foot[0]) / 2 + 1.5, (hip[1] + foot[1]) / 2
    k = (mx, my)
    c.line([hip, k], col, int(width * 2))
    c.line([k, foot], col, int(width * 2) - 1)
    c.line([(hip[0] + 1, hip[1]), (k[0] + 1, k[1]), (foot[0] + 1, foot[1])], col_hi, 1)
    c.line([(hip[0] - 1, hip[1]), (k[0] - 1, k[1]), (foot[0] - 1, foot[1])], col_sh, 1)
    # boot
    fx, fy = foot
    c.poly([(fx - 2, fy - 2), (fx + 2, fy - 2), (fx + 5, fy + 1), (fx + 5, fy + 3), (fx - 3, fy + 3), (fx - 3, fy + 1)], boot)
    c.line([(fx - 2, fy + 2), (fx + 3, fy + 2)], boot_hi, 1)
    c.px(fx, fy - 1, boot_hi)


def _arm(c: Canvas, sh, hand, col, col_hi, col_sh, hand_col, bend=1.0, width=2.0):
    dx, dy = hand[0] - sh[0], hand[1] - sh[1]
    d = math.hypot(dx, dy) or 1
    l = min(d, 12.5)
    hx, hy = sh[0] + dx / d * l, sh[1] + dy / d * l
    nx, ny = -dy / d, dx / d
    ex, ey = (sh[0] + hx) / 2 + nx * 2.2 * bend, (sh[1] + hy) / 2 + ny * 2.2 * bend
    c.line([sh, (ex, ey)], col, int(width * 2))
    c.line([(ex, ey), (hx, hy)], col, int(width * 2) - 1)
    c.line([(sh[0] + 1, sh[1]), (ex + 1, ey), (hx, hy)], col_hi, 1)
    c.ellipse((hx - 1.5, hy - 1.5, hx + 1.5, hy + 1.5), hand_col)
    return (hx, hy)


# ===========================================================================
# LYRA — Keeper of the Fractured Timeline
# ===========================================================================
@dataclass
class LyraPose:
    bob: float = 0.0
    foot_b: tuple[float, float] = (20, 59)
    foot_f: tuple[float, float] = (29, 59)
    sway: float = 0.0
    hair: float = 0.0
    staff_raise: float = 0.0
    cast: float = 0.0
    t: float = 0.0
    blink: bool = False


def draw_lyra(p: LyraPose) -> Canvas:
    c = Canvas(W, H)
    cx = 24.0
    hip = (cx, 42.5 + p.bob)
    sh = (cx + 0.5, 29.0 + p.bob)
    hc = (cx + 1.5, 21.0 + p.bob)

    # long back hair (lavender) flowing behind
    hair_c = Canvas(W, H)
    sw = p.sway + p.hair
    back_hair = [(hc[0] - 3, hc[1] - 6), (hc[0] - 8, hc[1] - 2), (hc[0] - 10 - sw, hc[1] + 8),
                 (hc[0] - 12 - sw * 1.4, hc[1] + 20), (hc[0] - 8 - sw * 1.1, hc[1] + 25),
                 (hc[0] - 5 - sw * 0.7, hc[1] + 21), (hc[0] - 3 - sw * 0.4, hc[1] + 26),
                 (hc[0] - 1, hc[1] + 17), (hc[0] + 1, hc[1] + 5)]
    hair_c.poly(back_hair, L["HAIR1"])
    hair_c.poly([(hc[0] - 4, hc[1] + 1), (hc[0] - 8 - sw * 0.6, hc[1] + 10), (hc[0] - 9 - sw, hc[1] + 20),
                 (hc[0] - 7 - sw, hc[1] + 23), (hc[0] - 5 - sw * 0.6, hc[1] + 15), (hc[0] - 3, hc[1] + 7)], L["HAIR0"])
    hair_c.line([(hc[0] - 6, hc[1] + 2), (hc[0] - 8 - sw * 0.7, hc[1] + 10), (hc[0] - 10 - sw, hc[1] + 19)], L["HAIR2"], 1)
    hair_c.line([(hc[0] - 4, hc[1] + 8), (hc[0] - 6 - sw * 0.8, hc[1] + 18)], L["HAIR2"], 1)
    hair_c.px(hc[0] - 11 - sw * 1.2, hc[1] + 21, L["HAIR3"])
    hair_o = hair_c.outline(OUT, 1)
    c.img.alpha_composite(hair_o.img)

    # flowing teal hooded mantle behind torso
    cloak = Canvas(W, H)
    cl = [(sh[0] - 4, sh[1] - 2), (sh[0] - 8 - sw * 0.5, sh[1] + 7), (sh[0] - 11 - sw, sh[1] + 20),
          (sh[0] - 13 - sw * 1.2, sh[1] + 27), (sh[0] - 8 - sw, sh[1] + 24), (sh[0] - 5, sh[1] + 28),
          (sh[0] - 2, sh[1] + 18), (sh[0] + 1, sh[1] + 8)]
    cloak.poly(cl, L["HOOD1"])
    cloak.poly([(sh[0] - 4, sh[1] + 1), (sh[0] - 8 - sw * 0.7, sh[1] + 12), (sh[0] - 10 - sw, sh[1] + 23),
                (sh[0] - 6, sh[1] + 22), (sh[0] - 3, sh[1] + 10)], L["HOOD2"])
    cloak.line([(sh[0] - 5, sh[1] + 2), (sh[0] - 9 - sw * 0.6, sh[1] + 13), (sh[0] - 12 - sw, sh[1] + 24)], L["HOOD3"], 1)
    cloak.line([(sh[0] - 11 - sw * 1.1, sh[1] + 26), (sh[0] - 8 - sw, sh[1] + 23)], L["GOLD1"], 1)
    cloak.px(sh[0] - 6, sh[1] + 15, L["TEAL1"])
    cloak.px(sh[0] - 7, sh[1] + 19, L["TEAL2"])
    cloak_o = cloak.outline(OUT, 1)
    c.img.alpha_composite(cloak_o.img)

    # back leg + front leg with pale stockings & dark boots
    leg_c = Canvas(W, H)
    _leg(leg_c, (hip[0] - 2, hip[1]), p.foot_b, L["DRESS0"], L["DRESS1"], L["DRESS0"], L["HOOD0"], L["HOOD3"], 2.2)
    _leg(leg_c, (hip[0] + 2, hip[1]), p.foot_f, L["DRESS1"], L["DRESS2"], L["DRESS0"], L["HOOD1"], L["HOOD3"], 2.3)
    c.img.alpha_composite(leg_c.outline(OUT, 1).img)

    # dress skirt (layered, bell shape, gold hem)
    skirt = Canvas(W, H)
    sk = [(hip[0] - 4, hip[1] - 1), (hip[0] + 4, hip[1] - 1), (hip[0] + 8 + p.sway * 1.4, hip[1] + 11),
          (hip[0] + 6 + p.sway * 1.4, hip[1] + 14), (hip[0] + 2, hip[1] + 12), (hip[0] - 2 + p.sway, hip[1] + 15),
          (hip[0] - 6 + p.sway, hip[1] + 13), (hip[0] - 8 + p.sway * 0.8, hip[1] + 12)]
    skirt.poly(sk, L["DRESS0"])
    skirt.poly([(hip[0] + 0.5, hip[1]), (hip[0] + 4, hip[1]), (hip[0] + 7 + p.sway * 1.3, hip[1] + 11),
                (hip[0] + 4 + p.sway * 1.2, hip[1] + 12), (hip[0] + 1, hip[1] + 8)], L["DRESS1"])
    skirt.line([(hip[0] + 2, hip[1] + 1), (hip[0] + 5, hip[1] + 10)], L["DRESS2"], 1)
    skirt.line([(hip[0] - 3, hip[1] + 2), (hip[0] - 5 + p.sway, hip[1] + 12)], L["HOOD3"], 1)
    # gold hem
    skirt.line([(hip[0] - 7 + p.sway * 0.9, hip[1] + 12), (hip[0] - 2 + p.sway, hip[1] + 14), (hip[0] + 2, hip[1] + 11),
                (hip[0] + 6 + p.sway * 1.3, hip[1] + 13), (hip[0] + 8 + p.sway * 1.3, hip[1] + 11)], L["GOLD1"], 1)
    skirt.px(hip[0] - 2 + p.sway, hip[1] + 14, L["GOLD2"])
    skirt.px(hip[0] + 4 + p.sway * 1.3, hip[1] + 12, L["GOLD2"])
    c.img.alpha_composite(skirt.outline(OUT, 1).img)

    # bodice / torso
    torso = Canvas(W, H)
    tb = [(hip[0] - 3.5, hip[1] - 1), (hip[0] + 3.5, hip[1] - 1), (sh[0] + 4.2, sh[1] + 1), (sh[0] + 2.5, sh[1] - 1),
          (sh[0] - 3.5, sh[1] - 1), (sh[0] - 4.5, sh[1] + 2)]
    torso.poly(tb, L["HOOD1"])
    torso.poly([(hip[0] + 0.5, hip[1] - 1), (hip[0] + 3.5, hip[1] - 1), (sh[0] + 4.0, sh[1] + 1), (sh[0] + 1.0, sh[1] + 1)], L["HOOD2"])
    # white collar / blouse
    torso.poly([(sh[0] - 3, sh[1]), (sh[0] + 3.5, sh[1]), (sh[0] + 2.5, sh[1] + 4), (sh[0], sh[1] + 4)], L["DRESS1"])
    torso.line([(sh[0] - 2, sh[1] + 1), (sh[0] + 2.5, sh[1] + 1)], L["DRESS2"], 1)
    # gold corset lacing
    for k in range(3):
        y = sh[1] + 6 + k * 2.5
        torso.line([(sh[0] - 1, y), (sh[0] + 1, y + 1)], L["GOLD1"], 1)
        torso.line([(sh[0] + 1, y), (sh[0] - 1, y + 1)], L["GOLD0"], 1)
    # gold belt + hanging charm
    torso.line([(hip[0] - 4, hip[1] - 1.5), (hip[0] + 4, hip[1] - 1.5)], L["GOLD1"], 2)
    torso.px(hip[0] + 1, hip[1] - 1, L["GOLD2"])
    torso.px(hip[0] + 2, hip[1] + 1, L["TEAL2"])
    torso.px(hip[0] + 2, hip[1] + 2, L["GOLD1"])
    c.img.alpha_composite(torso.outline(OUT, 1).img)

    # staff + lantern behind front arm (held in front/right)
    st_c = Canvas(W, H)
    raise_y = 0
    hand_staff = (sh[0] + 8.5, sh[1] + 6.0 - p.staff_raise * 6)
    sx = hand_staff[0] + p.staff_raise * 1.5
    top_y = 13 - p.staff_raise * 5
    bot_y = 61
    # shaft
    st_c.line([(sx + 2, bot_y), (sx, 33), (sx, top_y + 5)], L["GOLD0"], 3)
    st_c.line([(sx + 2, bot_y), (sx, 33), (sx, top_y + 5)], L["GOLD1"], 1)
    # ornate crescent at top
    st_c.line([(sx, top_y + 6), (sx - 3, top_y + 3), (sx - 4, top_y), (sx - 1, top_y - 3), (sx + 3, top_y - 4),
               (sx + 6, top_y - 1), (sx + 5, top_y + 3), (sx + 1, top_y + 5)], L["GOLD1"], 2)
    st_c.line([(sx - 2, top_y + 2), (sx - 3, top_y), (sx, top_y - 2), (sx + 3, top_y - 2), (sx + 4, top_y + 1)], L["GOLD2"], 1)
    # hanging lantern orb
    ox, oy = sx, top_y + 8
    st_c.px(ox, oy - 2, L["GOLD1"])
    st_c.ellipse((ox - 2.5, oy - 1, ox + 2.5, oy + 4.5), L["GOLD0"])
    st_c.ellipse((ox - 1.5, oy, ox + 1.5, oy + 3.5), L["TEAL1"])
    st_c.px(ox, oy + 1, L["TEAL2"])
    st_c.px(ox, oy + 2, L["GOLD2"])
    c.img.alpha_composite(st_c.outline(OUT, 1).img)

    # back arm (left, extended during casts or resting)
    arm_b = Canvas(W, H)
    if p.cast > 0.1:
        hand_b = (sh[0] - 8 - 3 * p.cast, sh[1] + 2 - 5 * p.cast)
    else:
        hand_b = (sh[0] - 5.0, sh[1] + 10.0)
    _arm(arm_b, (sh[0] - 3.5, sh[1] + 2), hand_b, L["HOOD1"], L["HOOD3"], L["HOOD0"], L["SKIN1"], -1.0, 2.0)
    c.img.alpha_composite(arm_b.outline(OUT, 1).img)

    # front arm holding staff
    arm_f = Canvas(W, H)
    actual = _arm(arm_f, (sh[0] + 3.5, sh[1] + 2), hand_staff, L["HOOD2"], L["HOOD3"], L["HOOD0"], L["SKIN1"], 1.0, 2.0)
    # pale cuff
    arm_f.line([(actual[0] - 1, actual[1] - 2), (actual[0] + 1, actual[1] - 2)], L["DRESS2"], 1)
    c.img.alpha_composite(arm_f.outline(OUT, 1).img)

    # hood + head
    head_c = Canvas(W, H)
    # hood back shape
    hood = [(hc[0] - 6, hc[1] + 3), (hc[0] - 7, hc[1] - 3), (hc[0] - 4, hc[1] - 8), (hc[0] + 1, hc[1] - 10),
            (hc[0] + 6, hc[1] - 7), (hc[0] + 7, hc[1] - 2), (hc[0] + 4, hc[1] - 4), (hc[0] - 2, hc[1] - 4), (hc[0] - 4, hc[1] + 1)]
    head_c.poly(hood, L["HOOD1"])
    head_c.poly([(hc[0] - 2, hc[1] - 8), (hc[0] + 1, hc[1] - 9), (hc[0] + 5, hc[1] - 6), (hc[0] + 2, hc[1] - 5),
                 (hc[0] - 3, hc[1] - 5)], L["HOOD2"])
    head_c.line([(hc[0] - 5, hc[1] - 2), (hc[0] - 4, hc[1] - 6), (hc[0] + 1, hc[1] - 8)], L["HOOD3"], 1)
    head_c.line([(hc[0] - 6, hc[1] + 2), (hc[0] - 4, hc[1] + 1)], L["GOLD1"], 1)
    # face
    face = [(hc[0] - 3.5, hc[1] - 2), (hc[0] + 2.5, hc[1] - 3.5), (hc[0] + 5.0, hc[1] - 1), (hc[0] + 4.8, hc[1] + 3.6),
            (hc[0] + 2.2, hc[1] + 5.6), (hc[0] - 1.8, hc[1] + 4.6), (hc[0] - 4.0, hc[1] + 1.5)]
    head_c.poly(face, L["SKIN1"])
    head_c.line([(hc[0] + 1.8, hc[1] - 2.2), (hc[0] + 4.2, hc[1] - 1.6)], L["SKIN2"], 1)
    head_c.px(hc[0] + 4.6, hc[1] + 1.4, L["SKIN0"])
    head_c.px(hc[0] + 2.6, hc[1] + 3.6, L["SKIN0"])
    head_c.px(hc[0] + 1.8, hc[1] + 3.8, L["SKIN0"])
    head_c.px(hc[0] - 0.5, hc[1] + 2.0, L["SKIN0"])
    c.img.alpha_composite(head_c.outline(OUT, 1).img)

    # front hair: lavender bangs and side locks framing face
    fh = Canvas(W, H)
    bang = [(hc[0] - 4, hc[1] - 3), (hc[0] - 5, hc[1] - 7), (hc[0] - 1, hc[1] - 9), (hc[0] + 4, hc[1] - 8),
            (hc[0] + 6, hc[1] - 4), (hc[0] + 5.5, hc[1] + 1), (hc[0] + 4.2, hc[1] - 2.0), (hc[0] + 3.4, hc[1] + 1.2),
            (hc[0] + 2.2, hc[1] - 2.6), (hc[0] + 0.6, hc[1] - 1.2), (hc[0] - 0.6, hc[1] - 3.6), (hc[0] - 2.8, hc[1] - 2.0),
            (hc[0] - 2.4, hc[1] + 4.2), (hc[0] - 1.2, hc[1] + 7.6), (hc[0] - 3.4, hc[1] + 4.6), (hc[0] - 4.2, hc[1] + 0.6)]
    fh.poly(bang, L["HAIR2"])
    fh.poly([(hc[0] - 4, hc[1] - 4), (hc[0] - 2, hc[1] - 7), (hc[0] + 2, hc[1] - 7), (hc[0] + 4, hc[1] - 5),
             (hc[0] + 1, hc[1] - 4.4), (hc[0] - 1, hc[1] - 5.6), (hc[0] - 3, hc[1] - 2.6)], L["HAIR3"])
    fh.line([(hc[0] - 2, hc[1] - 5), (hc[0] - 3, hc[1] - 1), (hc[0] - 3.2, hc[1] + 3)], L["HAIR1"], 1)
    fh.line([(hc[0] + 3.6, hc[1] - 6), (hc[0] + 4.4, hc[1] - 3.6), (hc[0] + 3.8, hc[1] - 0.6)], L["HAIR1"], 1)
    fh.px(hc[0] + 2.0, hc[1] - 6.8, L["HAIR3"])
    c.img.alpha_composite(fh.outline(OUT, 1).img)

    # golden eye, re-applied over bangs
    ex, ey = int(round(hc[0] + 2)), int(round(hc[1] + 0.6))
    if p.blink:
        c.line([(ex, ey), (ex + 2, ey)], OUT, 1)
    else:
        c.px(ex, ey, OUT)
        c.px(ex + 1, ey, L["EYE1"])
        c.px(ex + 2, ey, L["EYE0"])
        c.px(ex + 1, ey + 1, L["EYE0"])
        c.px(ex + 2, ey, L["EYE1"])
        if p.cast > 0.2:
            glow(c, ex + 1, ey, 3.0, L["EYE0"], 0.35 * p.cast, 3, seed=5)
            c.px(ex + 1, ey, L["EYE1"])
            c.px(ex + 2, ey, L["EYE1"])
    # small mysterious mark under eye
    c.px(ex - 2, ey + 2, L["TEAL1"])

    # lantern glow + cast FX
    gx, gy = ox, oy + 2
    if p.cast > 0.05:
        glow(c, gx, gy, 10 + 7 * p.cast, L["TEAL1"], 0.28 + 0.3 * p.cast, 5, seed=9)
        glow(c, gx, gy, 4 + 2 * p.cast, L["GOLD2"], 0.4 * p.cast, 3, seed=10)
        for k in range(int(6 + 10 * p.cast)):
            a = p.t * 3 + k * 1.7
            r = 8 + (k % 4) * 2.5 + 3 * p.cast
            rx = gx + math.cos(a) * r
            ry = gy + math.sin(a) * r * 0.75
            c.px(rx, ry, L["TEAL2"] if k % 2 else L["GOLD2"])
    else:
        glow(c, gx, gy, 5.5, L["TEAL1"], 0.28, 3, seed=9)
        c.px(gx, gy + 1, L["GOLD2"])
        c.px(gx, gy + 2, L["TEAL2"])

    # floating motes
    for k in range(5):
        x = 6 + (k * 9 + int(p.t * 4)) % 36
        y = 20 + (k * 13 + int(p.t * 7)) % 34
        c.px(x, y, with_alpha(L["TEAL2"] if k % 2 else L["HAIR3"], 170))
    return c


def anim_lyra_idle() -> list[Canvas]:
    out = []
    for i in range(6):
        t = i / 6
        bob = 0.5 * math.sin(t * math.tau)
        out.append(draw_lyra(LyraPose(bob=bob, sway=1.2 + 0.8 * math.sin(t * math.tau + 0.5), hair=0.7 * math.sin(t * math.tau + 1.0),
                                      t=t, blink=(i == 4))))
    return out


def anim_lyra_walk() -> list[Canvas]:
    out = []
    for i in range(6):
        t = i / 6
        ph = t * math.tau
        out.append(draw_lyra(LyraPose(bob=-0.8 + 0.8 * abs(math.sin(ph)), foot_b=(20 - 5 * math.cos(ph), 59 - max(0, -math.sin(ph)) * 2.5),
                                      foot_f=(29 + 5 * math.cos(ph), 59 - max(0, math.sin(ph)) * 2.5),
                                      sway=4.0 + 1.5 * math.sin(ph * 2), hair=1.2 + 0.7 * math.sin(ph * 2 + 0.4), t=t)))
    return out


def anim_lyra_cast() -> list[Canvas]:
    specs = [0.2, 0.6, 1.0, 1.0, 0.7, 0.3]
    out = []
    for i, s in enumerate(specs):
        out.append(draw_lyra(LyraPose(bob=-0.8 * s, sway=2.0 + 2.0 * s, hair=1.0 + 1.5 * s, staff_raise=s, cast=s, t=i / 6)))
    return out


# ===========================================================================
# Generic NPC construction helpers
# ===========================================================================
def _portrait_crop(c: Canvas, cx=23, cy=18, size=30) -> Image.Image:
    x0 = max(0, min(W - size, cx - size // 2))
    y0 = max(0, min(H - size, cy - size // 2))
    crop = c.img.crop((x0, y0, x0 + size, y0 + size))
    return crop.resize((64, 64), Image.Resampling.NEAREST)


def _finish(c: Canvas) -> Canvas:
    return c


# --- The Blacksmith --------------------------------------------------------
def draw_blacksmith(frame: int = 0) -> Canvas:
    c = Canvas(W, H)
    OUTB = F["OUT"]
    swing = [0.0, 0.3, 0.9, 0.45][frame % 4] if frame is not None else 0.0
    # heavy legs
    legs = Canvas(W, H)
    for sx, col, hi in ((17, F["STONE2"], F["STONE3"]), (27, F["STONE3"], F["STONE4"])):
        legs.rect((sx, 42, sx + 7, 59), col)
        legs.rect((sx, 44, sx + 2, 59), hi)
        legs.rect((sx - 1, 56, sx + 10, 61), F["STONE0"])  # boots
        legs.line([(sx - 1, 57), (sx + 8, 57)], F["STONE2"], 1)
    c.img.alpha_composite(legs.outline(OUTB, 1).img)
    # apron / barrel torso
    torso = Canvas(W, H)
    torso.poly([(14, 28), (32, 28), (35, 43), (11, 43)], F["DUSK0"])
    torso.poly([(15, 29), (21, 29), (20, 42), (12, 42)], F["DUSK1"])
    torso.line([(22, 30), (22, 43)], F["DUSK0"], 1)
    # leather apron
    torso.poly([(20, 32), (31, 32), (33, 52), (27, 54), (20, 51)], F["STONE1"])
    torso.poly([(21, 33), (25, 33), (25, 50), (21, 49)], F["STONE2"])
    torso.line([(24, 32), (26, 40)], F["STONE0"], 1)
    # pocket & tools
    torso.rect((27, 43, 31, 47), F["STONE0"])
    torso.px(29, 43, F["GOLD1"]); torso.px(29, 42, F["GOLD1"]); torso.px(29, 41, F["IRON4"] if "IRON4" in F else F["STONE4"])
    # heavy belt
    torso.rect((11, 43, 35, 45), D["IRON0"])
    torso.rect((24, 42, 28, 46), F["GOLD1"])
    torso.px(26, 44, F["GOLD2"])
    # massive shoulders & arms
    # back arm (left) resting on hip
    torso.poly([(8, 30), (15, 29), (14, 39), (8, 40), (6, 35)], F["DUSK0"])
    torso.poly([(14, 34), (10, 41), (7, 44), (5, 42), (9, 37)], F["SKIN0"])
    # front arm (right) holds hammer: angle changes with swing
    shoulder = (30, 32)
    if swing <= 0.3:
        elbow = (37, 37 + swing * 8)
        hand = (38, 43 + swing * 10)
    else:
        elbow = (37, 29 + (1 - swing) * 14)
        hand = (36, 27 + (1 - swing) * 16)
    torso.poly([(28, 29), (36, 30), (39, 36), (34, 38), (29, 35)], F["DUSK1"])
    torso.line([(30, 30), (35, 31), (37, 35)], F["DUSK2"], 1)
    torso.line([shoulder, elbow, hand], F["SKIN0"], 5)
    torso.line([(shoulder[0], shoulder[1] - 1), (elbow[0], elbow[1] - 1), (hand[0], hand[1] - 1)], F["SKIN1"], 1)
    # bracer
    torso.line([(elbow[0] - 1, elbow[1] + 1), (hand[0] - 1, hand[1] - 2)], F["STONE1"], 2)
    torso.rect((elbow[0] - 2, elbow[1] - 1, elbow[0] + 1, elbow[1] + 2), F["GOLD1"])
    c.img.alpha_composite(torso.outline(OUTB, 1).img)
    # hammer in front hand
    hm = Canvas(W, H)
    hdir = [(1, -1), (0.7, -0.7), (0.2, -1), (0.5, -0.85)][frame % 4]
    hx, hy = hand[0] + 3, hand[1] - 2
    hx2, hy2 = hx + hdir[0] * 13, hy + hdir[1] * 13 - 5
    hm.line([(hx - 2, hy + 4), (hx2, hy2)], F["BARK3"] if "BARK3" in F else F["GOLD0"], 3)
    hm.line([(hx - 2, hy + 4), (hx2, hy2)], F["GOLD1"], 1)
    # hammer head perpendicular
    ax, ay = -hdir[1], hdir[0]
    hm.line([(hx2 - ax * 6, hy2 - ay * 6), (hx2 + ax * 6, hy2 + ay * 6)], F["STONE0"], 6)
    hm.line([(hx2 - ax * 6, hy2 - ay * 6 - 1), (hx2 + ax * 6, hy2 + ay * 6 - 1)], F["STONE3"], 1)
    hm.line([(hx2 - ax * 4, hy2 - ay * 4 + 1), (hx2 + ax * 3, hy2 + ay * 3 + 1)], F["STONE4"], 1)
    hm.px(hx2 - ax * 6 - 1, hy2 - ay * 6 - 1, F["STONE5"])
    c.img.alpha_composite(hm.outline(OUTB, 1).img)
    # head: bald top, big grey beard, bushy brows
    hd = Canvas(W, H)
    hd.ellipse((16, 11, 31, 28), F["SKIN0"])
    hd.poly([(17, 14), (20, 10), (28, 10), (31, 14), (29, 17), (26, 14), (22, 15), (18, 17)], F["SKIN0"])
    hd.line([(21, 11), (26, 11)], F["SKIN2"] if "SKIN2" in F else F["STONE5"], 1)
    # beard
    hd.poly([(16, 22), (20, 23), (26, 24), (31, 21), (32, 28), (29, 34), (25, 37), (21, 34), (17, 29)], F["STONE3"])
    hd.poly([(19, 25), (24, 26), (28, 24), (29, 29), (25, 34), (21, 31)], F["STONE4"])
    hd.line([(23, 26), (24, 33)], F["STONE2"], 1)
    hd.line([(26, 26), (27, 31)], F["STONE2"], 1)
    hd.line([(29, 22), (31, 24)], F["STONE2"], 1)
    # brows, nose, eye
    hd.line([(22, 18), (25, 18)], F["STONE4"], 2)
    hd.line([(26, 18), (29, 18)], F["STONE4"], 2)
    hd.px(24, 20, OUTB); hd.px(27, 20, OUTB)
    hd.px(25, 22, F["STONE1"]); hd.px(26, 23, F["STONE1"])
    hd.px(24, 24, F["STONE1"]); hd.px(27, 24, F["STONE1"])
    # headband
    hd.line([(16, 15), (31, 15)], F["GOLD0"], 2)
    hd.px(23, 15, F["GOLD2"]); hd.px(24, 15, F["GOLD2"])
    c.img.alpha_composite(hd.outline(OUTB, 1).img)
    # sparks from hammer strike
    if frame % 4 == 2:
        for k in range(6):
            c.px(43 - k, 48 - k * 2 + (k % 2), with_alpha(F["EMBER2"] if k % 2 else F["EMBER1"], 230))
        star4(c, 43, 49, 3, F["EMBER2"], F["EMBER1"], 220)
    return c


# --- The Lost Merchant ------------------------------------------------------
def draw_merchant(frame: int = 0) -> Canvas:
    c = Canvas(W, H)
    OUTC = FO["OUT"]
    f = frame % 4
    bob = [0, 0.6, 0, -0.4][f]
    # huge backpack loaded with curiosities
    bag = Canvas(W, H)
    bag.rect((5, 24, 19, 46), FO["BARK1"])
    bag.rect((7, 26, 17, 44), FO["BARK2"])
    bag.rect((3, 20, 17, 30), FO["SPORE0"])
    bag.rect((4, 21, 15, 27), FO["SPORE1"])
    bag.line([(4, 26), (16, 26)], FO["SPORE2"], 1)
    bag.rect((9, 17, 15, 23), FO["GLOW0"])
    bag.rect((10, 18, 14, 21), FO["GLOW2"])
    bag.px(12, 20, FO["GLOW3"])
    # rolled rug on top
    bag.rect((6, 14, 18, 18), FO["CORAL1"] if "CORAL1" in FO else FO["BARK3"])
    bag.line([(7, 15), (17, 15)], FO["SPORE2"], 1)
    bag.px(18, 16, FO["GLOW2"]); bag.px(5, 16, FO["GLOW2"])
    # lantern on side
    bag.line([(4, 30), (2, 34)], FO["SPORE1"], 2)
    bag.ellipse((0, 34, 5, 40), FO["SPORE0"])
    bag.ellipse((1, 35, 4, 39), FO["SPORE2"])
    bag.px(2, 37, FO["SPORE3"])
    # dangling charms
    bag.line([(17, 38), (17, 43)], FO["SPORE2"], 1); bag.px(17, 44, FO["GLOW2"])
    bag.line([(18, 34), (18, 38)], FO["SPORE1"], 1); bag.px(18, 39, FO["SPORE3"])
    c.img.alpha_composite(bag.outline(OUTC, 1).img)
    # short legs & boots
    lg = Canvas(W, H)
    lg.rect((22, 48, 26, 58), FO["BARK1"]); lg.rect((28, 48, 32, 58), FO["BARK2"])
    lg.rect((20, 56, 27, 61), FO["BARK0"]); lg.rect((27, 56, 35, 61), FO["BARK0"])
    lg.line([(20, 59), (26, 59)], FO["BARK3"], 1); lg.line([(28, 59), (34, 59)], FO["BARK3"], 1)
    c.img.alpha_composite(lg.outline(OUTC, 1).img)
    # layered cloak / robe
    robe = Canvas(W, H)
    robe.poly([(22, 26 + bob), (34, 27 + bob), (38, 46), (33, 55), (28, 51), (23, 56), (18, 47)], FO["NIGHT2"])
    robe.poly([(24, 28 + bob), (31, 28 + bob), (35, 45), (30, 51), (26, 46), (21, 46)], FO["DUSK"] if "DUSK" in FO else FO["LEAF0"])
    robe.line([(24, 30 + bob), (22, 46), (19, 52)], FO["GLOW0"], 1)
    robe.line([(31, 30 + bob), (34, 45), (33, 52)], FO["LEAF2"], 1)
    # belts with pouches
    robe.line([(21, 41), (36, 42)], FO["BARK3"], 2)
    robe.px(30, 42, FO["SPORE2"]); robe.rect((25, 42, 28, 46), FO["BARK2"])
    robe.px(26, 43, FO["SPORE1"])
    # scarf
    robe.poly([(24, 27 + bob), (35, 28 + bob), (36, 32 + bob), (27, 33 + bob), (22, 31 + bob)], FO["BARK3"])
    robe.line([(26, 29 + bob), (34, 30 + bob)], FO["SPORE2"], 1)
    c.img.alpha_composite(robe.outline(OUTC, 1).img)
    # arm holding lantern staff out to the right (beckoning)
    arm = Canvas(W, H)
    wave = [0.0, 0.6, 1.0, 0.5][f]
    hand = (37 + wave * 2, 35 - wave * 5 + bob)
    arm.line([(33, 32 + bob), (36, 36 + bob), hand], FO["NIGHT2"], 4)
    arm.line([(33, 31 + bob), (36, 35 + bob), (hand[0], hand[1] - 1)], FO["LEAF2"], 1)
    arm.ellipse((hand[0] - 1.5, hand[1] - 1.5, hand[0] + 1.5, hand[1] + 1.5), FO["BARK4"])
    # staff
    sx, sy = hand[0] + 1, hand[1]
    arm.line([(sx, 58), (sx, sy - 7)], FO["BARK2"], 2)
    arm.line([(sx, 58), (sx, sy - 7)], FO["BARK4"], 1)
    arm.arc((sx - 4, sy - 11, sx + 4, sy - 5), 160, 30, FO["BARK4"], 2)
    arm.ellipse((sx - 2.5, sy - 5, sx + 2.5, sy + 2), FO["SPORE1"])
    arm.ellipse((sx - 1.5, sy - 4, sx + 1.5, sy - 1), FO["SPORE2"])
    arm.px(sx, sy - 3, FO["SPORE3"])
    c.img.alpha_composite(arm.outline(OUTC, 1).img)
    glow(c, sx, sy - 2, 8, FO["SPORE1"], 0.28, 4, seed=4 + f)
    # hooded head with glowing eyes & mask
    hd = Canvas(W, H)
    hood = [(22, 27 + bob), (20, 20 + bob), (23, 13 + bob), (29, 12 + bob), (35, 17 + bob), (35, 26 + bob), (31, 29 + bob), (26, 27 + bob)]
    hd.poly(hood, FO["NIGHT3"])
    hd.poly([(23, 21 + bob), (24, 15 + bob), (29, 14 + bob), (34, 18 + bob), (32, 24 + bob), (27, 27 + bob), (24, 25 + bob)], FO["BARK0"])
    hd.line([(22, 20 + bob), (24, 14 + bob), (29, 13 + bob), (34, 17 + bob)], FO["LEAF2"], 1)
    # face shadow & eyes
    hd.poly([(25, 19 + bob), (33, 18 + bob), (34, 23 + bob), (30, 28 + bob), (26, 26 + bob)], FO["NIGHT0"])
    hd.px(28, 22 + bob, FO["SPORE2"]); hd.px(30, 22 + bob, FO["SPORE2"])
    hd.px(29, 22 + bob, FO["SPORE3"])
    # scarf mask
    hd.poly([(25, 25 + bob), (30, 26 + bob), (34, 24 + bob), (33, 28 + bob), (27, 30 + bob)], FO["BARK3"])
    hd.line([(27, 26 + bob), (31, 27 + bob)], FO["BARK5"] if "BARK5" in FO else FO["BARK4"], 1)
    # hood tip & trinkets
    hd.poly([(23, 14 + bob), (19, 11 + bob), (24, 11 + bob)], FO["NIGHT3"])
    hd.px(21, 12 + bob, FO["SPORE2"])
    c.img.alpha_composite(hd.outline(OUTC, 1).img)
    return c


# --- The Last Knight --------------------------------------------------------
def draw_last_knight(frame: int = 0) -> Canvas:
    c = Canvas(W, H)
    OUTF = FR["OUT"]
    f = frame % 4
    br = [0, 0.5, 0.2, 0.6][f]
    # tattered cape
    cp = Canvas(W, H)
    cp.poly([(16, 26), (25, 24), (22 + br, 46), (16 + br, 56), (11 + br, 52), (7 + br, 59), (5 + br, 50), (3 + br, 40), (8, 31)], FR["VIOLET0"])
    cp.poly([(15, 28), (20, 26), (18 + br, 45), (12 + br, 52), (9 + br, 46), (7, 36)], FR["VIOLET1"])
    cp.line([(9, 32), (7 + br, 42), (6 + br, 51)], FR["VIOLET2"], 1)
    cp.line([(15, 28), (15 + br * 0.5, 44)], FR["STONE2"], 1)
    # ragged holes
    cp.rect((11 + br, 46, 12 + br, 48), (0, 0, 0, 0))
    c.img.alpha_composite(cp.outline(OUTF, 1).img)
    # legs in old plate armor
    lg = Canvas(W, H)
    lg.rect((17, 42, 22, 58), FR["STONE1"]); lg.rect((26, 42, 31, 58), FR["STONE2"])
    lg.rect((18, 43, 20, 55), FR["STONE3"]); lg.rect((27, 43, 29, 55), FR["STONE4"])
    lg.rect((15, 55, 23, 61), FR["STONE0"]); lg.rect((26, 55, 35, 61), FR["STONE1"])
    lg.line([(15, 58), (22, 58)], FR["STONE3"], 1); lg.line([(27, 58), (34, 58)], FR["STONE4"], 1)
    lg.rect((20, 42, 22, 45), FR["SILVER0"]); lg.rect((27, 42, 29, 45), FR["SILVER1"])
    c.img.alpha_composite(lg.outline(OUTF, 1).img)
    # torn tabard
    tb = Canvas(W, H)
    tb.poly([(20, 38), (30, 38), (32, 49), (28, 46), (26, 52), (23, 47), (20, 50)], FR["VIOLET1"])
    tb.poly([(23, 39), (27, 39), (28, 46), (25, 48), (23, 44)], FR["STONE4"])
    tb.line([(24, 40), (25, 45)], FR["SILVER1"], 1)
    tb.px(25, 41, FR["GOLD2"])
    c.img.alpha_composite(tb.outline(OUTF, 1).img)
    # torso cuirass
    tr = Canvas(W, H)
    tr.poly([(15, 27), (33, 27), (35, 39), (17, 40)], FR["STONE1"])
    tr.poly([(20, 28), (32, 28), (33, 38), (21, 39)], FR["STONE2"])
    tr.poly([(23, 29), (30, 29), (31, 36), (24, 37)], FR["STONE3"])
    tr.line([(23, 29), (26, 33), (24, 37)], FR["STONE4"], 1)
    tr.line([(19, 31), (20, 38)], FR["STONE4"], 1)
    # golden scar / crest across breastplate
    tr.line([(28, 30), (31, 34), (29, 38)], FR["GOLD1"], 1)
    tr.rect((17, 39, 35, 41), FR["STONE0"]); tr.px(26, 40, FR["GOLD2"]); tr.px(25, 40, FR["GOLD1"])
    # big tattered shoulder mantle (left)
    tr.poly([(10, 27), (18, 25), (21, 31), (16, 35), (11, 32)], FR["STONE2"])
    tr.poly([(11, 28), (17, 27), (19, 31), (15, 33)], FR["STONE3"])
    tr.line([(11, 29), (16, 27)], FR["STONE4"], 1)
    c.img.alpha_composite(tr.outline(OUTF, 1).img)
    # left arm resting on greatsword planted in ground
    arm_l = Canvas(W, H)
    arm_l.line([(15, 32), (12, 39), (13, 45)], FR["STONE2"], 4)
    arm_l.line([(14, 32), (11, 39), (12, 45)], FR["STONE3"], 1)
    arm_l.ellipse((10, 44, 16, 50), FR["STONE0"])
    c.img.alpha_composite(arm_l.outline(OUTF, 1).img)
    # greatsword (blade planted downward at x=11)
    sw = Canvas(W, H)
    sw.line([(12, 43), (9, 60)], FR["SILVER0"], 4)
    sw.line([(12, 43), (9, 60)], FR["STONE3"], 2)
    sw.line([(11, 44), (8, 59)], FR["SILVER2"], 1)
    sw.line([(6, 43), (17, 41)], FR["STONE0"], 3)
    sw.line([(6, 42), (16, 40)], FR["GOLD1"], 1)
    sw.px(11, 42, FR["SILVER2"]); sw.px(10, 40, FR["GOLD2"])
    sw.line([(6, 14), (11, 37)], FR["STONE1"], 3)
    sw.line([(6, 14), (11, 37)], FR["GOLD0"], 1)
    sw.px(6, 13, FR["GOLD2"]); sw.px(8, 12, FR["SILVER1"]); sw.px(9, 11, FR["SILVER1"])
    c.img.alpha_composite(sw.outline(OUTF, 1).img)
    # right gauntlet over crossguard
    arm_r = Canvas(W, H)
    arm_r.line([(32, 31), (28, 36), (16, 41)], FR["STONE2"], 4)
    arm_r.line([(31, 30), (27, 35), (17, 40)], FR["STONE3"], 1)
    arm_r.ellipse((14, 39, 20, 44), FR["STONE0"]); arm_r.px(16, 41, FR["STONE4"]); arm_r.px(17, 42, FR["STONE4"])
    c.img.alpha_composite(arm_r.outline(OUTF, 1).img)
    # horned, broken helm
    hd = Canvas(W, H)
    hd.poly([(20, 21), (21, 14), (27, 11), (33, 14), (35, 21), (33, 27), (27, 30), (22, 27)], FR["STONE1"])
    hd.poly([(23, 14), (27, 12), (32, 15), (33, 20), (29, 20), (26, 17), (24, 21)], FR["STONE2"])
    hd.line([(23, 14), (27, 12), (32, 15)], FR["STONE4"], 1)
    # visor slit with pale blue eyes
    hd.rect((25, 21, 34, 23), OUTF)
    hd.px(29, 21, FR["ICE4"]); hd.px(31, 22, FR["ICE3"]); hd.px(28, 22, FR["ICE2"])
    # breathing holes
    hd.px(28, 26, OUTF); hd.px(30, 27, OUTF); hd.px(32, 26, OUTF)
    hd.line([(26, 24), (33, 24)], FR["STONE3"], 1)
    # crest ridge
    hd.line([(25, 13), (26, 10), (29, 9), (31, 11)], FR["SILVER1"], 1)
    # broken left horn / intact right horn
    hd.poly([(21, 14), (16, 10), (12, 11), (16, 14), (18, 16), (21, 18)], FR["GOLD0"])
    hd.line([(21, 14), (16, 10), (12, 11)], FR["GOLD1"], 1)
    hd.poly([(32, 13), (36, 8), (40, 5), (38, 10), (35, 15)], FR["GOLD0"])
    hd.line([(33, 12), (36, 8), (40, 5)], FR["GOLD1"], 1)
    hd.px(40, 5, FR["GOLD2"])
    c.img.alpha_composite(hd.outline(OUTF, 1).img)
    # snow motes
    for k in range(4):
        x = 4 + (k * 11 + f * 3) % 40
        y = 14 + (k * 13 + f * 5) % 36
        c.px(x, y, with_alpha(FR["ICE4"], 170))
    return c


def anim_idle_frames(draw_fn, n=4, **kw):
    return [draw_fn(i, **kw) for i in range(n)]


def generate_all():
    return {
        "lyra_idle": (anim_lyra_idle(), 8, True, 6),
        "lyra_walk": (anim_lyra_walk(), 10, True, 6),
        "lyra_cast": (anim_lyra_cast(), 10, False, 6),
        "blacksmith_idle": ([draw_blacksmith(0), draw_blacksmith(1), draw_blacksmith(2), draw_blacksmith(3)], 6, True, 4),
        "merchant_idle": ([draw_merchant(i) for i in range(4)], 6, True, 4),
        "last_knight_idle": ([draw_last_knight(i) for i in range(4)], 6, True, 4),
    }
