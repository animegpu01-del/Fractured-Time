"""Multi-layer parallax backgrounds for FRACTURED TIME.

Every region gets 4 layers (480x270, horizontally tileable):
  L0_sky   : opaque banded gradient, stars, celestial bodies, haze
  L1_far   : distant ridges / skylines / islands        (parallax 0.25)
  L2_mid   : landmarks, ruins, trunks, structures       (parallax 0.50)
  L3_near  : dark foreground silhouettes & lights       (parallax 0.85)

generate_all(regions=None, preview_out=None) -> {key: {
    "name", "layers": [PIL RGBA x4], "layer_names": [..], "size": (480, 270),
    "parallax": [0.06, 0.25, 0.5, 0.85]}}
"""
from __future__ import annotations

import os

from PIL import Image

from .bg_common import W, H
from .bg_regions_a import bg_forgotten, bg_forest
from .bg_regions_b import bg_depths, bg_frozen
from .bg_regions_c import bg_drowned
from .bg_regions_d import bg_fractured, bg_lasthour

LAYER_NAMES = ("L0_sky", "L1_far", "L2_mid", "L3_near")
PARALLAX = (0.06, 0.25, 0.50, 0.85)

REGIONS = [
    ("forgotten", "Forgotten Kingdom", bg_forgotten),
    ("forest", "Eternal Forest", bg_forest),
    ("depths", "Burning Depths", bg_depths),
    ("frozen", "Frozen Era", bg_frozen),
    ("drowned", "Drowned City", bg_drowned),
    ("fractured", "Fractured Realm", bg_fractured),
    ("lasthour", "The Last Hour", bg_lasthour),
]
BY_KEY = {k: (name, fn) for k, name, fn in REGIONS}


def composite(layers, size=None):
    """Flatten [PIL RGBA x4] into one opaque RGBA image."""
    w, h = size or layers[0].size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    for l in layers:
        out.alpha_composite(l)
    return out


def generate_all(regions=None, preview_out=None):
    keys = [r[0] for r in REGIONS] if regions is None else list(regions)
    out = {}
    if preview_out:
        os.makedirs(preview_out, exist_ok=True)
    for key in keys:
        name, fn = BY_KEY[key]
        canvases = fn()
        layers = [c.to_pil() for c in canvases]
        out[key] = {
            "name": name,
            "layers": layers,
            "layer_names": list(LAYER_NAMES),
            "size": (W, H),
            "parallax": list(PARALLAX),
        }
        if preview_out:
            comp = composite(layers)
            comp.save(os.path.join(preview_out, f"{key}_comp.png"))
            # 2x nearest preview for quick inspection
            comp.resize((W * 2, H * 2), Image.NEAREST).save(os.path.join(preview_out, f"{key}_comp2x.png"))
            # seamless-wrap test strip: L1+L2+L3 over sky shifted by half width
            half = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            for l in layers:
                a = l.crop((W // 2, 0, W, H))
                b = l.crop((0, 0, W // 2, H))
                strip = Image.new("RGBA", (W, H))
                strip.paste(a, (0, 0))
                strip.paste(b, (W // 2, 0))
                half.alpha_composite(strip)
            half.save(os.path.join(preview_out, f"{key}_wrap.png"))
    return out
