"""Build the complete FRACTURED TIME art library + engine-ready Godot assets.

Run:  C:\\tools\\python\\python.exe tools\\build_library.py   (from the repository root)
Outputs:
  art_library/    editable Pixelorama .pxo projects, PNG sheets, previews, mirrors, manifest
  assets/         engine-ready sprites, tilesets, backgrounds, previews and the pixel font
                  (characters/, enemies/, bosses/, tilesets/, backgrounds/, effects/, items/,
                   objects/, ui/, animations/, audio/ is handled by tools/audio.py)
  levels/meta.json  boss & region compendium consumed by the game
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PIL import Image

from tools import pxo
from tools.art import (nox, characters, enemies, bosses, tilesets, backgrounds,
                       props_items, props_objects, props_vfx, props_ui, pixelfont, palettes)
from tools.art.pixelkit import render_sheet

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "art_library")
GAME = ROOT
GASSETS = os.path.join(ROOT, "assets")

REGION_DIRS = {
    "forgotten": "Forgotten_Kingdom", "forest": "Eternal_Forest", "depths": "Burning_Depths",
    "frozen": "Frozen_Era", "drowned": "Drowned_City", "fractured": "Fractured_Realm", "lasthour": "Last_Hour",
}
REGION_NAMES = {
    "forgotten": "Forgotten Kingdom", "forest": "Eternal Forest", "depths": "Burning Depths",
    "frozen": "Frozen Era", "drowned": "Drowned City", "fractured": "Fractured Realm", "lasthour": "Last Hour",
}


def title_case(key: str) -> str:
    return "".join(w.capitalize() for w in key.replace("_", " ").split())


def palette_rgb():
    seen = []
    for nm in dir(palettes):
        v = getattr(palettes, nm)
        if isinstance(v, dict):
            for col in v.values():
                if isinstance(col, (tuple, list)) and len(col) >= 3:
                    rgb = (int(col[0]), int(col[1]), int(col[2]))
                    if rgb not in seen:
                        seen.append(rgb)
    return seen[:256]


PAL = palette_rgb()
MANIFEST: list[dict] = []


def ensure(path: str) -> str:
    os.makedirs(path, exist_ok=True)
    return path


def as_pil(img):
    return img.to_pil() if hasattr(img, "to_pil") else img


def save_png(img: Image.Image, *parts: str) -> str:
    path = os.path.join(*parts)
    ensure(os.path.dirname(path))
    img.save(path)
    return path


def mirror(src_png: str, rel: str, mirrors: list[str]) -> None:
    for m in mirrors:
        dst = os.path.join(LIB, m, rel)
        if os.path.abspath(dst) == os.path.abspath(src_png):
            continue
        ensure(os.path.dirname(dst))
        shutil.copyfile(src_png, dst)


def pxo_sheet(frames, rows=1, cols=None, bg=None):
    """Arrange frames exactly like Pixelorama 1.2.5's spritesheet exporter: with N rows
    (export_profile lines_count) frames fill each column top->bottom, then move right.
    If cols is given instead, rows = ceil(n / cols) (kept for single-row sheets)."""
    n = len(frames)
    if cols is not None:
        rows = max(1, -(-n // cols))
    rows = max(1, min(rows, n))
    ncols = -(-n // rows)
    fw, fh = frames[0].size
    sheet = Image.new("RGBA", (ncols * fw, rows * fh), bg or (0, 0, 0, 0))
    for i, fr in enumerate(frames):
        sheet.paste(as_pil(fr), ((i // rows) * fw, (i % rows) * fh))
    return sheet


def anim_preview(frames, rows=1, scale=2, bg=(20, 17, 36, 255)):
    sheet = pxo_sheet(frames, rows=rows, bg=bg)
    return sheet.resize((sheet.width * scale, sheet.height * scale), Image.NEAREST)


def add_anim(root_rel, name, frames, *, fps, cols, tags, palette=None, preview=True, game_sheet=None,
             mirror_sheet=True, export_single=False, extra=None, rows=1):
    """Write an animated/static sprite sheet asset with pxo + mirrors + manifest entry.
    cols = max frames per row (layout hint, used for aspect); rows = export lines_count (Pixelorama)."""
    frames = [as_pil(f) for f in frames]
    fw, fh = frames[0].size
    # single-row unless cols is smaller than frame count (e.g. bosses)
    rows_n = max(1, -(-len(frames) // cols)) if (rows == 1 and cols < len(frames)) else rows
    sheet = pxo_sheet(frames, rows=rows_n)
    rel_png = os.path.join(root_rel, f"{name}.png")
    png_path = save_png(sheet, LIB, rel_png)
    pxo_rel = os.path.join(root_rel, f"{name}.pxo")
    pxo_path = os.path.join(LIB, "Editable_PXO_Projects", pxo_rel)
    ensure(os.path.dirname(pxo_path))
    pxo.write_pxo(pxo_path, frames, fps=fps, tags=tags, palette_colors=palette or PAL, sheet_cols=cols,
                  export_name=name, size=(fw, fh))
    mirrors = ["Exported_PNG"]
    if mirror_sheet and len(frames) > 1:
        mirrors.append("SpriteSheets")
    mirror(png_path, rel_png, mirrors)
    preview_rel = None
    if preview and len(frames) > 1:
        pv = anim_preview(frames, rows=rows_n, scale=2 if fw <= 80 else 1)
        preview_rel = os.path.join(root_rel, name + ".png")
        save_png(pv, LIB, "Animation_Previews", preview_rel)
    MANIFEST.append({
        "id": os.path.join(root_rel, name).replace("\\", "/"), "name": extra.get("title", title_case(name)) if extra else title_case(name),
        "category": root_rel.replace("\\", "/"), "png": rel_png.replace("\\", "/"), "pxo": "Editable_PXO_Projects/" + pxo_rel.replace("\\", "/"),
        "preview": ("Animation_Previews/" + preview_rel.replace("\\", "/")) if preview_rel else None,
        "frame_size": [fw, fh], "frames": len(frames), "cols": cols, "sheet_cols": -(-len(frames) // rows_n), "sheet_rows": rows_n,
        "fps": fps, "tags": tags or [],
        **(extra or {}),
    })
    if game_sheet:
        # engine copies use the classic row-major layout (frame i -> col i % cols, row i // cols)
        save_png(render_sheet(frames, cols), GASSETS, game_sheet)
    return sheet


def main():
    t0 = time.time()
    if os.path.isdir(LIB):
        shutil.rmtree(LIB)
    ensure(LIB)
    for d in ("Editable_PXO_Projects", "Exported_PNG", "SpriteSheets", "Animation_Previews"):
        ensure(os.path.join(LIB, d))

    # ------------------------------------------------------------------ NOX
    print("[1/8] NOX ...", flush=True)
    rn = nox.generate_all()
    tags_map = {"idle", "walk", "run", "fall"}
    for anim, (cvs, fps, loop, cols) in rn.items():
        frames = [as_pil(c) for c in cvs]
        tags = [("loop", 1, len(frames))] if loop else []
        add_anim("Characters/NOX", anim, frames, fps=fps, cols=cols, tags=tags,
                 palette=[(c[0], c[1], c[2]) for c in nox.C.values() if isinstance(c, tuple) and len(c) >= 3],
                 game_sheet=f"characters/nox/{anim}.png", extra={"title": f"NOX - {anim}", "character": "NOX"})

    # ------------------------------------------------------- LYRA and NPCs
    print("[2/8] LYRA + NPCs ...", flush=True)
    rc = characters.generate_all()
    for k, (cvs, fps, loop, cols) in rc.items():
        frames = [as_pil(c) for c in cvs]
        tags = [("loop", 1, len(frames))] if loop else []
        if k.startswith("lyra_"):
            add_anim("Characters/LYRA", k, frames, fps=fps, cols=cols, tags=tags, game_sheet=f"characters/{k}.png",
                     extra={"title": f"LYRA - {k[5:]}", "character": "LYRA"})
        else:
            npc = {"blacksmith_idle": "Blacksmith", "merchant_idle": "Lost_Merchant", "last_knight_idle": "Last_Knight"}[k]
            game_name = {"Blacksmith": "npc_blacksmith", "Lost_Merchant": "npc_merchant", "Last_Knight": "npc_knight"}[npc]
            add_anim(f"Characters/NPCs/{npc}", k, frames, fps=fps, cols=cols, tags=tags, game_sheet=f"characters/{game_name}.png",
                     extra={"title": f"{npc.replace('_', ' ')} - idle", "character": npc.replace("_", " ")})

    # ------------------------------------------------------------ ENEMIES
    print("[3/8] Enemies ...", flush=True)
    re_ = enemies.generate_all()
    for k, v in re_.items():
        frames = [as_pil(f) for f in v["frames"]]
        tags = [(nm, a + 1, b + 1) for nm, a, b in v["tags"]]
        add_anim(os.path.join("Enemies", REGION_DIRS[v["region"]]), k, frames, fps=v["fps"], cols=v["cols"], tags=tags,
                 game_sheet=f"enemies/{k}.png",
                 extra={"title": v["name"], "region": v["region"], "ai": v["ai"], "loop_all": True})

    # -------------------------------------------------------------- BOSSES
    print("[4/8] Bosses ...", flush=True)
    rb = bosses.generate_all()
    for k, v in rb.items():
        frames = [as_pil(f) for f in v["frames"]]
        tags = [(nm, a + 1, b + 1) for nm, a, b in v["tags"]]
        spec = bosses.BY_KEY[k]
        add_anim(os.path.join("Bosses", REGION_DIRS[v["region"]]), k, frames, fps=v["fps"], cols=v["cols"], tags=tags,
                 game_sheet=f"bosses/{k}.png", preview=False,
                 extra={"title": v["name"], "region": v["region"], "hp": spec["hp"], "phase2": spec["phase2"],
                        "attacks": spec["attacks"], "desc": spec["desc"], "music": spec["music"]})

    # ------------------------------------------------------------ TILESETS
    print("[5/8] Tilesets ...", flush=True)
    rt = tilesets.generate_all()
    for region, v in rt.items():
        rdir = REGION_DIRS[region]
        atlas = v["atlas"]
        rel = os.path.join("Tilesets", rdir, f"{region}_tileset.png")
        png = save_png(atlas, LIB, rel)
        pxo_path = os.path.join(LIB, "Editable_PXO_Projects", "Tilesets", rdir, f"{region}_tileset.pxo")
        pxo.write_pxo(pxo_path, [atlas], fps=1.0, palette_colors=PAL, size=(256, 64), sheet_cols=1,
                      export_name=f"{region}_tileset")
        mirror(png, rel, ["Exported_PNG"])
        pv = atlas.resize((atlas.width * 4, atlas.height * 4), Image.NEAREST)
        pv_rel = os.path.join("Tilesets", rdir, f"{region}_tileset_preview.png")
        save_png(pv, LIB, "Animation_Previews", pv_rel)
        # individual tiles for convenience
        tiles_dir = ensure(os.path.join(LIB, "Exported_PNG", "Tilesets", rdir, "tiles"))
        for idx, t in enumerate(v["tiles"]):
            t.save(os.path.join(tiles_dir, f"{idx:02d}_{v['tile_names'][idx]}.png"))
        MANIFEST.append({"id": f"Tilesets/{rdir}/{region}_tileset", "name": f"{REGION_NAMES[region]} Tileset",
                         "category": f"Tilesets/{rdir}", "png": rel.replace("\\", "/"),
                         "pxo": f"Editable_PXO_Projects/Tilesets/{rdir}/{region}_tileset.pxo",
                         "preview": f"Animation_Previews/{pv_rel}".replace("\\", "/"),
                         "frame_size": [256, 64], "frames": 1, "cols": 1, "fps": 1, "tags": [],
                         "tile_size": [16, 16], "tile_count": 64, "tile_names": v["tile_names"]})
        save_png(atlas, GASSETS, f"tilesets/{region}.png")

    # --------------------------------------------------------- BACKGROUNDS
    print("[6/8] Backgrounds ...", flush=True)
    rbg = backgrounds.generate_all()
    for region, v in rbg.items():
        rdir = REGION_DIRS[region]
        layers = v["layers"]
        for li, limg in enumerate(layers):
            rel = os.path.join("Backgrounds", rdir, f"{v['layer_names'][li]}.png")
            png = save_png(limg, LIB, rel)
            mirror(png, rel, ["Exported_PNG"])
            save_png(limg.resize((limg.width * 2, limg.height * 2), Image.NEAREST), GASSETS, f"backgrounds/{region}_L{li}.png")
        comp = backgrounds.composite(layers)
        relc = os.path.join("Backgrounds", rdir, f"{region}_composite.png")
        pngc = save_png(comp, LIB, relc)
        mirror(pngc, relc, ["Exported_PNG"])
        save_png(comp.resize((comp.width * 2, comp.height * 2), Image.NEAREST), LIB, "Animation_Previews", "Backgrounds", rdir, f"{region}_composite_2x.png")
        pxo_path = os.path.join(LIB, "Editable_PXO_Projects", "Backgrounds", rdir, f"{region}_parallax.pxo")
        ensure(os.path.dirname(pxo_path))
        pxo.write_pxo(pxo_path, [[l for l in layers]], fps=1.0, layers=v["layer_names"], palette_colors=PAL,
                      size=(480, 270), sheet_cols=1, export_name=f"{region}_parallax")
        MANIFEST.append({"id": f"Backgrounds/{rdir}/{region}_parallax", "name": f"{REGION_NAMES[region]} Parallax Background",
                         "category": f"Backgrounds/{rdir}", "png": relc.replace("\\", "/"),
                         "pxo": f"Editable_PXO_Projects/Backgrounds/{rdir}/{region}_parallax.pxo",
                         "preview": f"Animation_Previews/Backgrounds/{rdir}/{region}_composite_2x.png",
                         "frame_size": [480, 270], "frames": 1, "cols": 1, "fps": 1, "tags": [],
                         "layers": v["layer_names"], "parallax": v["parallax"]})

    # ------------------------------------------------------- ITEMS / PROPS
    print("[7/8] Props (items, objects, VFX, UI) ...", flush=True)
    ri = props_items.generate_all()
    cat_dir = {"Items": "Items", "QuestItems": "Items/QuestItems", "Collectibles": "Items/Collectibles",
               "Relics": "Items/Relics", "Armor": "Armor", "Weapons": "Weapons"}
    for k, v in ri.items():
        frames = [as_pil(f) for f in v["frames"]]
        cdir = cat_dir[v["category"]]
        tags = [("loop", 1, len(frames))] if len(frames) > 1 else []
        add_anim(cdir, k, frames, fps=v["fps"], cols=v["cols"], tags=tags, game_sheet=f"items/{k}.png",
                 extra={"title": v["name"], "kind": "item"})
    ro = props_objects.generate_all()
    for k, v in ro.items():
        frames = [as_pil(f) for f in v["frames"]]
        tags = []
        for nm, idxs in (v.get("tags") or {}).items():
            for i in idxs:
                tags.append((nm, i + 1, i + 1))
        if not tags and len(frames) > 1:
            tags = [("loop", 1, len(frames))]
        add_anim("Items/Objects", k, frames, fps=v["fps"], cols=v["cols"], tags=tags, game_sheet=f"objects/{k}.png",
                 extra={"title": v["name"], "kind": "object"})
    rv = props_vfx.generate_all()
    for k, v in rv.items():
        frames = [as_pil(f) for f in v["frames"]]
        tags = [("once", 1, len(frames))] if v["tags"].get("play_once") else [("loop", 1, len(frames))]
        add_anim("Effects", k, frames, fps=v["fps"], cols=v["cols"], tags=tags, game_sheet=f"effects/{k}.png",
                 extra={"title": v["name"], "play_once": bool(v["tags"].get("play_once"))})

    ru = props_ui.generate_all()
    sub_map = {"UI/Panels": "Panels", "UI/Buttons": "Buttons", "UI/Slots": "Slots", "UI/Bars": "Bars",
               "UI/Abilities": "Abilities", "UI/Icons": "Icons", "UI/Branding": "Branding", "UI/Portraits": "Portraits"}
    for k, v in ru.items():
        img = v["image"]
        sub = sub_map.get(v["category"], "Misc")
        rel = os.path.join("UI", sub, f"{k}.png")
        png = save_png(img, LIB, rel)
        mirror(png, rel, ["Exported_PNG"])
        pxo_path = os.path.join(LIB, "Editable_PXO_Projects", "UI", sub, f"{k}.pxo")
        ensure(os.path.dirname(pxo_path))
        pxo.write_pxo(pxo_path, [img], fps=1.0, palette_colors=PAL, size=img.size, sheet_cols=1, export_name=k)
        save_png(img, GASSETS, f"ui/{k}.png")
        MANIFEST.append({"id": f"UI/{sub}/{k}", "name": v["name"], "category": f"UI/{sub}", "png": rel.replace("\\", "/"),
                         "pxo": f"Editable_PXO_Projects/UI/{sub}/{k}.pxo", "preview": None,
                         "frame_size": list(img.size), "frames": 1, "cols": 1, "fps": 1, "tags": [],
                         **({"nine_slice": list(v["margin"])} if v.get("margin") else {})})
    # font
    font_rel = os.path.join("UI", "Fonts", "FracturedPixel.ttf")
    font_path = os.path.join(LIB, font_rel)
    ensure(os.path.dirname(font_path))
    pixelfont.build_font(font_path)
    mirror(font_path, font_rel, ["Exported_PNG"])
    save_png  # noqa
    ensure(os.path.join(GASSETS, "ui", "fonts"))
    shutil.copyfile(font_path, os.path.join(GASSETS, "ui", "fonts", "FracturedPixel.ttf"))
    MANIFEST.append({"id": "UI/Fonts/FracturedPixel", "name": "Fractured Pixel Font (TTF)", "category": "UI/Fonts",
                     "png": font_rel.replace("\\", "/"), "pxo": None, "preview": None, "frame_size": None,
                     "frames": 0, "cols": 0, "fps": 0, "tags": []})

    # ------------------------------------------------------------ manifest
    print("[8/8] Manifest ...", flush=True)
    manifest = {
        "title": "FRACTURED TIME - Pixel Art Library",
        "version": "1.0",
        "reference_resolution": [320, 180],
        "runtime_resolution": [640, 360],
        "pixel_art": "100% original procedural pixel art generated with the FRACTURED TIME art pipeline (Python + strict pixel Canvas), authored as genuine Pixelorama 1.2.5 pxo_version 8 editable projects and exported PNG spritesheets. Custom pixel TTF built with fontTools.",
        "palette_colors": len(PAL),
        "counts": {},
        "assets": MANIFEST,
    }
    counts = {}
    for a in MANIFEST:
        top = a["category"].split("/")[0]
        counts[top] = counts.get(top, 0) + 1
    manifest["counts"] = counts
    with open(os.path.join(LIB, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1, ensure_ascii=False)
    # engine-side animation preview strips (copy of the library previews)
    print("[9/9] Engine previews & compendium ...", flush=True)
    anim_out = os.path.join(GASSETS, "animations")
    if os.path.isdir(anim_out):
        shutil.rmtree(anim_out)
    shutil.copytree(os.path.join(LIB, "Animation_Previews"), anim_out)
    # game data mini-manifest
    ensure(os.path.join(GAME, "levels"))
    bosses_meta = {b["key"]: {k: b[k] for k in ("name", "region", "hp", "phase2", "attacks", "desc", "music")} for b in bosses.BOSSES}
    with open(os.path.join(GAME, "levels", "meta.json"), "w", encoding="utf-8") as f:
        json.dump({"bosses": bosses_meta,
                   "regions": [{"key": k, "name": REGION_NAMES[k]} for k in ("forgotten", "forest", "depths", "frozen", "drowned", "fractured", "lasthour")]},
                  f, indent=1)
    print(f"library built: {len(MANIFEST)} assets, counts={counts}, {round(time.time() - t0, 1)}s")


if __name__ == "__main__":
    main()
