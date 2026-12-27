"""Render PIL layout schematics of every room (levels/<region>/layout_<room_id>.png).

Run:  C:\\tools\\python\\python.exe tools\\rooms_preview.py [room_id ...]
"""
from __future__ import annotations

import json
import os
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEVELS = os.path.join(ROOT, "levels")
LIB = os.path.join(ROOT, "art_library")
ASSETS = os.path.join(ROOT, "assets")
DIRS = {"forgotten": "forgotten_kingdom", "forest": "eternal_forest", "depths": "burning_depths",
        "frozen": "frozen_era", "drowned": "drowned_city", "fractured": "fractured_realm", "lasthour": "last_hour"}
LIB_DIRS = {"forgotten": "Forgotten_Kingdom", "forest": "Eternal_Forest", "depths": "Burning_Depths",
            "frozen": "Frozen_Era", "drowned": "Drowned_City", "fractured": "Fractured_Realm", "lasthour": "Last_Hour"}
GATE_COL = {"freeze": (140, 220, 255), "rewind": (190, 140, 255), "break": (255, 150, 90), "shift": (130, 255, 190)}
KIND_COL = {"coin": (255, 220, 90), "crystal": (120, 230, 255), "lost_fragment": (255, 130, 220),
            "time_shard": (200, 160, 255), "ember_ore": (255, 110, 50), "drowned_pearl": (200, 250, 255),
            "knight_sigil": (255, 220, 140)}


def render(rid, room, region, bg_cache):
    W, H, T = room["w"], room["h"], room["tile"]
    region_key = room["region"]
    atlas = Image.open(os.path.join(LIB, "Tilesets", LIB_DIRS[region_key],
                                    f"{region_key}_tileset.png")).convert("RGBA")
    tiles = [atlas.crop(((i % 16) * 16, (i // 16) * 16, (i % 16) * 16 + 16, (i // 16) * 16 + 16)) for i in range(64)]
    img = bg_cache[region_key].copy()
    d = ImageDraw.Draw(img)

    def layer(grid, dx=0, dy=0):
        for y, row in enumerate(grid):
            for x, tid in enumerate(row):
                if tid is None or tid < 0:
                    continue
                img.alpha_composite(tiles[tid], (x * T + dx, y * T + dy))

    layer(room["back"])
    layer(room["plats"])
    layer(room["solid"])
    layer(room["deco"])

    def rect(x, y, w, h, col, outline=None):
        d.rectangle([x, y, x + w - 1, y + h - 1], fill=col, outline=outline)

    for e in room["entities"]:
        t = e["t"]
        if t == "enemy":
            x, y = e["x"], e["y"]
            col = (255, 70, 70, 220)
            rect(x - 12, y - 30, 24, 30, col, (255, 255, 255, 255))
            if "l" in e:
                d.line([e["l"], y, e["rr"], y], fill=(255, 200, 200, 255), width=1)
        elif t == "boss":
            x, y = e["x"], e["y"]
            rect(x - 34, y - 78, 68, 78, (255, 60, 60, 160), (255, 255, 255, 255))
        elif t == "statue":
            rect(e["x"] - 16, e["y"] - 48, 32, 48, (255, 215, 100, 150), (255, 255, 255, 255))
        elif t == "npc":
            rect(e["x"] - 14, e["y"] - 54, 28, 54, (110, 220, 130, 150), (255, 255, 255, 255))
            d.text((e["x"] - 14, e["y"] - 66), e["id"][:7], fill=(255, 255, 255, 255))
        elif t == "chest":
            rect(e["x"] - 16, e["y"] - 28, 32, 28, (255, 240, 120, 210), (0, 0, 0, 255))
        elif t == "bossdoor":
            rect(e["x"] - 10, e["y"] - 36, 20, 36, (255, 100, 255, 190), (255, 255, 255, 255))
        elif t == "portal":
            rect(e["x"] - 18, e["y"] - 52, 36, 52, (160, 110, 255, 150), (255, 255, 255, 255))
        elif t == "gate":
            col = GATE_COL[e["kind"]]
            rect(e["x"], e["y"], 16, e["h"], col + (170,), (255, 255, 255, 255))
            d.text((e["x"] - 4, e["y"] - 12), e["kind"][:3], fill=col + (255,))
        elif t == "crackwall":
            rect(e["x"], e["y"], e["w"], e["h"], (255, 140, 60, 170), (255, 255, 255, 255))
        elif t == "pickup":
            col = KIND_COL.get(e["kind"], (255, 255, 255))
            r = 3 if e["kind"] == "coin" else 5
            rect(e["x"] - r, e["y"] - r, r * 2, r * 2, col + (255,), (0, 0, 0, 255))
        elif t == "exit":
            x, y, w, h = e["rect"]
            d.rectangle([x, y, x + w, y + h], outline=(100, 180, 255, 255), width=1)
    sx, sy = room["spawn"]
    rect(sx - 6, sy - 28, 12, 28, (90, 240, 255, 230), (255, 255, 255, 255))
    return img


def make_bg(region):
    canvas = Image.new("RGBA", (960, 540), (10, 8, 24, 255))
    for li in range(4):
        lay = Image.open(os.path.join(ASSETS, "backgrounds", f"{region}_L{li}.png")).convert("RGBA")
        canvas.alpha_composite(lay, (0, 0))
    return canvas.crop((160, 90, 800, 450))


def load_levels():
    data = {"regions": {}, "rooms": {}}
    for key, ldir in DIRS.items():
        with open(os.path.join(LEVELS, ldir, f"{ldir}.json"), encoding="utf-8") as f:
            lv = json.load(f)
        data["regions"][key] = lv["region"]
        data["rooms"].update(lv["rooms"])
    return data


def main():
    data = load_levels()
    bgs = {k: make_bg(k) for k in DIRS}
    want = sys.argv[1:]
    for rid, room in data["rooms"].items():
        if want and rid not in want:
            continue
        img = render(rid, room, data["regions"][room["region"]], bgs)
        out_dir = os.path.join(LEVELS, DIRS[room["region"]])
        os.makedirs(out_dir, exist_ok=True)
        out = os.path.join(out_dir, f"layout_{rid}.png")
        img.resize((1280, 720), Image.NEAREST).save(out)
        print("layout", out)


if __name__ == "__main__":
    main()
