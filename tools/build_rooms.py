"""Generate the seven per-region level files under levels/<region>/<region>.json
(14 rooms: 7 explore rooms + 7 boss arenas).

Run:  C:\\tools\\python\\python.exe tools\\build_rooms.py   (from the repository root)
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.rooms import core, r_a, r_b  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEVELS = os.path.join(ROOT, "levels")
LEVEL_DIRS = {
    "forgotten": "forgotten_kingdom", "forest": "eternal_forest", "depths": "burning_depths",
    "frozen": "frozen_era", "drowned": "drowned_city", "fractured": "fractured_realm", "lasthour": "last_hour",
}

EXPLORE = [r_a.forgotten_explore, r_a.forest_explore, r_a.depths_explore, r_a.frozen_explore,
           r_b.drowned_explore, r_b.fractured_explore, r_b.lasthour_explore]


def build_all():
    rooms = {}
    for fn in EXPLORE:
        rm = fn()
        rooms[rm.rid] = rm.compile()
    for key in core.REGION_ORDER:
        rm = core.boss_room(key)
        rooms[rm.rid] = rm.compile()
    return rooms


def main():
    rooms = build_all()
    regions = {r["key"]: r for r in core.REGIONS}
    total_kb = 0
    for key in core.REGION_ORDER:
        ldir = LEVEL_DIRS[key]
        region_rooms = {rid: rm for rid, rm in rooms.items() if rm["region"] == key}
        payload = {"region": regions[key], "rooms": region_rooms}
        out_dir = os.path.join(LEVELS, ldir)
        os.makedirs(out_dir, exist_ok=True)
        out = os.path.join(out_dir, f"{ldir}.json")
        with open(out, "w", encoding="utf-8") as f:
            json.dump(payload, f, separators=(",", ":"))
        kb = os.path.getsize(out) // 1024
        total_kb += kb
        print(f"  levels/{ldir}/{ldir}.json : {len(region_rooms)} rooms, {kb} KB")
    print(f"level files written: {len(rooms)} rooms across {len(core.REGION_ORDER)} regions, {total_kb} KB")
    for rid, rm in rooms.items():
        kinds = {}
        for e in rm["entities"]:
            kinds[e["t"]] = kinds.get(e["t"], 0) + 1
        print(f"  {rid:22s} {rm['title']:32s} {kinds}")


if __name__ == "__main__":
    main()
