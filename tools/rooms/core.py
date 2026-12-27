"""Core room builder helpers for FRACTURED TIME (40 x 23 tiles of 16 px = 640 x 368)."""
from __future__ import annotations

W, H, T = 40, 23, 16

REGIONS = [
    dict(key="forgotten", name="Forgotten Kingdom", subtitle="Where the first hour fell silent",
         music="music_forgotten", amb="amb_forgotten", accent="#8fd8ff", boss="hollow_king",
         unlock="rewind", explore="Ashen Ramparts", boss_title="Throne of the Hollow King"),
    dict(key="forest", name="Eternal Forest", subtitle="Roots that remember every trespass",
         music="music_forest", amb="amb_forest", accent="#a6e06a", boss="root_mother",
         unlock="break", explore="Thornwild Verge", boss_title="Heart of the Eternal Forest"),
    dict(key="depths", name="Burning Depths", subtitle="Furnaces that devour time-blessed steel",
         music="music_depths", amb="amb_depths", accent="#ff9a3c", boss="iron_devourer",
         unlock="shift", explore="Cinder Foundry", boss_title="The Cinder Forge"),
    dict(key="frozen", name="Frozen Era", subtitle="An age held mid-breath in ice",
         music="music_frozen", amb="amb_frozen", accent="#bfe9ff", boss="frost_widow",
         unlock="energy30", explore="Glacier of Stilled Hours", boss_title="The Stilled Glacier"),
    dict(key="drowned", name="Drowned City", subtitle="Cathedrals beneath the tidal hour",
         music="music_drowned", amb="amb_drowned", accent="#6fe6e0", boss="abyssal_saint",
         unlock="hp25", explore="Sunken Nave", boss_title="The Abyssal Nave"),
    dict(key="fractured", name="Fractured Realm", subtitle="Where cause and consequence came undone",
         music="music_fractured", amb="amb_fractured", accent="#d58cff", boss="timeless_one",
         unlock="cooldown", explore="Shattered Causeway", boss_title="The Broken Axis"),
    dict(key="lasthour", name="The Last Hour", subtitle="The final stroke of midnight",
         music="music_lasthour", amb="amb_lasthour", accent="#ffd670", boss="eternal_king",
         unlock=None, explore="Threshold of the Final Hour", boss_title="The Last Hour"),
]
REGION_ORDER = [r["key"] for r in REGIONS]
BY_KEY = {r["key"]: r for r in REGIONS}


def px(tx, ty):
    return [tx * T + 8, ty * T]


def cell(tx, ty):
    return tx * T + 8, ty * T + 8


class Room:
    def __init__(self, rid, region, kind, title):
        self.rid, self.region, self.kind, self.title = rid, region, kind, title
        self.solid = [[False] * W for _ in range(H)]
        self.plats = [[False] * W for _ in range(H)]
        self.back = [[-1] * W for _ in range(H)]
        self.front = [[-1] * W for _ in range(H)]
        self.ents = []
        self.spawn = px(4, 19)
        self.boss_door_spawn = px(35, 19)
        self.boss_spawn = None

    # ---- grid helpers
    def fill(self, x0, y0, x1, y1, v=True):
        for y in range(max(0, y0), min(H - 1, y1) + 1):
            for x in range(max(0, x0), min(W - 1, x1) + 1):
                self.solid[y][x] = v

    def carve(self, x0, y0, x1, y1):
        self.fill(x0, y0, x1, y1, False)

    def plat(self, x0, x1, y):
        for x in range(x0, x1 + 1):
            self.plats[y][x] = True

    def borders(self):
        self.fill(0, 0, 39, 0)
        self.fill(0, 0, 0, 22)
        self.fill(39, 0, 39, 22)

    def floor(self, x0=0, x1=39, top=19):
        self.fill(x0, top, x1, 22)

    def wall_fill(self, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if y == y0:
                    self.back[y][x] = 20
                else:
                    self.back[y][x] = 21 if ((x * 7 + y * 5) % 7 < 4) else 22

    def band(self, x0, x1, y0=12, y1=18, skip=()):
        skip = set(skip)
        for x in range(x0, x1 + 1):
            if x in skip:
                continue
            for y in range(y0, y1 + 1):
                if self.back[y][x] == 31:
                    continue
                if y == y0:
                    tid = 20
                else:
                    tid = 21 if ((x * 7 + y * 3) % 5 < 3) else 22
                self.back[y][x] = tid

    def pillar(self, x, y0=9, y1=18):
        for y in range(y0, y1 + 1):
            self.back[y][x] = 28 if y == y0 else (30 if y == y1 else 29)

    def window(self, x, y0=13, n=3):
        for i in range(n):
            self.back[y0 + i][x] = 31

    def liquid(self, x0, x1, y0=20, y1=21, top_tid=56, body_tid=57):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                self.solid[y][x] = False
            self.front[y0][x] = top_tid
            for y in range(y0 + 1, y1 + 1):
                self.front[y][x] = body_tid

    def deep_pit(self, x0, x1, top=19):
        self.fill(x0, top, x1, 22, False)

    def brazier(self, x, y=18):
        self.front[y][x] = 46

    def sparkle(self, x, y):
        self.front[y][x] = 50

    def deco_tile(self, x, y, tid):
        self.front[y][x] = tid

    # ---- compile to json dict
    def compile(self):
        solid = [[-1] * W for _ in range(H)]
        plats = [[-1] * W for _ in range(H)]

        def is_solid(x, y):
            if x < 0 or x >= W or y >= H:
                return True
            if y < 0:
                return True
            return self.solid[y][x]

        for y in range(H):
            for x in range(W):
                if self.solid[y][x]:
                    up = is_solid(x, y - 1)
                    dn = is_solid(x, y + 1)
                    lo = is_solid(x - 1, y) if x - 1 >= 0 else True
                    ro = is_solid(x + 1, y) if x + 1 < W else True
                    lo_out = (x - 1 < 0) or self.solid[y][x - 1]
                    ro_out = (x + 1 >= W) or self.solid[y][x + 1]
                    if not up:
                        if not lo_out and not ro_out:
                            tid = 11
                        elif not lo_out:
                            tid = 0
                        elif not ro_out:
                            tid = 3
                        else:
                            tid = 1 if ((x * 5 + y * 3) % 2) else 2
                    elif not dn:
                        if not lo_out and not ro_out:
                            tid = 11
                        elif not lo_out:
                            tid = 8
                        elif not ro_out:
                            tid = 10
                        else:
                            tid = 9
                    elif not lo_out:
                        tid = 6
                    elif not ro_out:
                        tid = 7
                    else:
                        h = (x * 73 + y * 151 + x * y * 7) % 11
                        tid = 4 if h < 5 else (5 if h < 9 else 12)
                    solid[y][x] = tid
        for y in range(H):
            x = 0
            while x < W:
                if self.plats[y][x]:
                    x0 = x
                    while x < W and self.plats[y][x]:
                        x += 1
                    x1 = x - 1
                    if x0 == x1:
                        plats[y][x0] = 14
                    else:
                        plats[y][x0] = 13
                        for xx in range(x0 + 1, x1):
                            plats[y][xx] = 14
                        plats[y][x1] = 15
                else:
                    x += 1
        return {
            "id": self.rid, "region": self.region, "kind": self.kind, "title": self.title,
            "w": W, "h": H, "tile": T,
            "back": self.back, "deco": self.front, "solid": solid, "plats": plats,
            "entities": self.ents, "spawn": self.spawn, "boss_door_spawn": self.boss_door_spawn,
        }


# ---------------------------------------------------------------------------
# entity helpers
# ---------------------------------------------------------------------------
def enemy(r, eid, kind, tx, ty, bound=None, fly=False, **kw):
    x, y = px(tx, ty)
    e = {"t": "enemy", "id": eid, "kind": kind, "x": x, "y": y}
    if bound:
        e["l"], e["rr"] = bound[0] * T, bound[1] * T + T
    if fly:
        e["fly"] = True
    e.update(kw)
    r.ents.append(e)
    return e


def chest(r, cid, tx, ty, loot, facing=1):
    e = {"t": "chest", "id": cid, "x": tx * T + 8, "y": ty * T, "loot": loot}
    r.ents.append(e)
    return e


def pickup(r, kind, tx, ty, uid=None):
    x, y = cell(tx, ty)
    e = {"t": "pickup", "kind": kind, "x": x, "y": y}
    if uid:
        e["uid"] = uid
    r.ents.append(e)
    return e


def coins(r, ty, cols):
    for c in cols:
        pickup(r, "coin", c, ty)


def statue(r, sid, tx, ty=19):
    r.ents.append({"t": "statue", "id": sid, "x": tx * T + 8, "y": ty * T})


def npc(r, nid, tx, ty=19):
    r.ents.append({"t": "npc", "id": nid, "x": tx * T + 8, "y": ty * T})


def bossdoor(r, region, tx=37, ty=19):
    r.back[ty - 2][tx] = 33
    r.back[ty - 1][tx] = 32
    r.ents.append({"t": "bossdoor", "id": f"{region}_bossdoor", "x": tx * T + 8, "y": ty * T,
                   "to": f"{region}_boss", "label": BY_KEY[region]["boss_title"]})


def vault(r, gate_kind, gate_id, chest_id, loot, window_col=6, step=True):
    """Upper-left sealed vault: floor row 14 (cols 1..9), doorway col 9 rows 11..13 with a gate,
    outer ledge cols 10..12 rows 14..15 and a step platform row 16 cols 13..15."""
    r.fill(1, 14, 9, 14)
    r.fill(9, 8, 9, 13)
    r.fill(9, 11, 9, 13, False)
    r.fill(1, 7, 9, 7)
    r.fill(10, 14, 12, 15)
    if step:
        r.plat(13, 15, 16)
    r.wall_fill(1, 8, 8, 13)
    if window_col:
        r.window(window_col, 9, 3)
    r.ents.append({"t": "gate", "id": gate_id, "kind": gate_kind, "x": 9 * T, "y": 11 * T, "h": 48})
    chest(r, chest_id, 4, 14, loot)


def tunnel(r, cols, rows=(16, 17, 18)):
    for c in cols:
        for y in rows:
            r.solid[y][c] = False
            r.back[y][c] = 21 if (c * 3 + y) % 2 else 22


def main_path(r, region, gates, crackwalls=(), wall_cols=(30, 31, 32)):
    """Tall wall with a 3-tile corridor at floor level.  gates: [(col, kind, id)],
    crackwalls: [(col, id)]."""
    c0, c1 = wall_cols[0], wall_cols[-1]
    r.fill(c0, 8, c1, 18)
    tunnel(r, list(range(c0, c1 + 1)))
    for col, kind, gid in gates:
        r.ents.append({"t": "gate", "id": gid, "kind": kind, "x": col * T, "y": 16 * T, "h": 48})
    for col, wid in crackwalls:
        r.ents.append({"t": "crackwall", "id": wid, "x": col * T, "y": 16 * T, "w": T, "h": 48})
    return c1


def std_decor(r, right_start=33, pillars=(6, 23, 34), windows=(9, 27, 36), band_right=38, skip=()):
    r.band(1, 29, 12, 18, skip=tuple(pillars) + tuple(skip))
    r.band(right_start, band_right, 12, 18, skip=tuple(pillars) + tuple(skip))
    for w in windows:
        r.window(w, 13, 3)
    for p in pillars:
        r.pillar(p, 9, 18)


def boss_room(region):
    meta = BY_KEY[region]
    r = Room(f"{region}_boss", region, "boss", meta["boss_title"])
    r.borders()
    r.floor()
    r.spawn = px(5, 19)
    r.boss_door_spawn = px(36, 19)
    idx = REGION_ORDER.index(region)
    nxt = REGION_ORDER[idx + 1] if idx + 1 < len(REGION_ORDER) else None
    # entry door decor (left wall)
    r.back[17][2] = 33
    r.back[18][2] = 32
    # grand back wall
    r.wall_fill(1, 2, 38, 18)
    for (x, w0, n) in ((8, 7, 4), (16, 7, 4), (23, 7, 4), (31, 7, 4)):
        r.window(x, w0, n)
    for p in (5, 12, 27, 34):
        r.pillar(p, 4, 18)
    for b in (15, 24):
        r.back[8][b] = 59
        r.back[9][b] = 59
    # platforms for dodging
    r.plat(5, 8, 15)
    r.plat(29, 32, 15)
    # sconces
    for bx in (4, 13, 26, 35):
        r.brazier(bx, 18)
    r.sparkle(18, 11)
    r.sparkle(22, 6)
    # entities
    r.ents.append({"t": "boss", "kind": meta["boss"], "x": 21 * T + 8, "y": 19 * T})
    r.ents.append({"t": "exit", "id": f"{region}_exit", "rect": [20, 240, 38, 64], "to": f"{region}_explore"})
    label = 'End of the Hour' if nxt is None else BY_KEY[nxt]["name"]
    r.ents.append({"t": "portal", "id": f"portal_{region}", "x": 34 * T + 8, "y": 19 * T, "to": nxt or "ending",
                   "label": label, "requires": f"boss_{region}"})
    r.sparkle(34, 13)
    r.sparkle(11, 16)
    r.sparkle(28, 17)
    return r
