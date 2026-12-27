"""Explore rooms for regions 5-7: drowned, fractured, lasthour."""
from __future__ import annotations

from .core import (Room, BY_KEY, px, enemy, chest, pickup, coins, statue, npc, bossdoor, vault,
                   main_path, std_decor)


# ---------------------------------------------------------------------------
# 5. DROWNED CITY - Sunken Nave
# ---------------------------------------------------------------------------
def drowned_explore():
    r = Room("drowned_explore", "drowned", "explore", BY_KEY["drowned"]["explore"])
    r.borders()
    r.floor()
    r.spawn = px(3, 19)
    r.boss_door_spawn = px(35, 19)
    vault(r, "shift", "drowned_vault", "drowned_secret", {"item": "relic_eye", "coins": 70})
    r.liquid(12, 15, 20, 21)
    r.plat(12, 15, 17)
    r.plat(23, 26, 14)
    r.plat(17, 19, 12)
    main_path(r, "drowned", [(30, "freeze", "drowned_gate_f"), (31, "break", "drowned_gate_b")],
              crackwalls=[(33, "drowned_crack1")], wall_cols=(30, 31, 32, 33))
    std_decor(r, right_start=34, pillars=(11, 21, 34), windows=(27, 36))
    for b in ((11, 18), (22, 18), (36, 18)):
        r.brazier(*b)
    for s in ((14, 14), (24, 11), (18, 9), (31, 5), (5, 5)):
        r.sparkle(*s)

    npc(r, "merchant", 5)
    statue(r, "drowned", 8)
    bossdoor(r, "drowned", 37)
    pickup(r, "drowned_pearl", 24, 13, "q_pearl")
    pickup(r, "lost_fragment", 18, 11, "frag_drowned")
    pickup(r, "crystal", 14, 16)
    pickup(r, "crystal", 25, 18)
    coins(r, 13, [23, 25, 26])
    coins(r, 16, [12, 15])
    coins(r, 11, [17, 19])
    coins(r, 18, [3, 17, 20, 28, 38])

    enemy(r, "drowned_thrall1", "drowned_thrall", 9, 19, bound=(6, 11))
    enemy(r, "drowned_jelly1", "abyss_jelly", 18, 10, bound=(16, 24), fly=True)
    enemy(r, "drowned_thrall2", "drowned_thrall", 20, 19, bound=(17, 22))
    enemy(r, "drowned_priest1", "tide_priest", 27, 19, bound=(24, 29))
    return r


# ---------------------------------------------------------------------------
# 6. FRACTURED REALM - Shattered Causeway
# ---------------------------------------------------------------------------
def fractured_explore():
    r = Room("fractured_explore", "fractured", "explore", BY_KEY["fractured"]["explore"])
    r.borders()
    r.floor()
    r.spawn = px(3, 19)
    r.boss_door_spawn = px(35, 19)
    r.deep_pit(12, 27)
    r.fill(17, 17, 19, 22)
    r.plat(13, 15, 17)
    r.plat(22, 24, 17)
    r.plat(25, 27, 15)
    vault(r, "break", "fractured_vault", "fractured_secret", {"item": "sword_eternal", "coins": 80}, step=False)
    main_path(r, "fractured", [(30, "rewind", "fractured_gate_r"), (31, "shift", "fractured_gate_s")])
    std_decor(r, right_start=33, pillars=(16, 23, 35), windows=(29, 36))
    for b in ((11, 18), (29, 18), (36, 18)):
        r.brazier(*b)
    for s in ((13, 13), (23, 12), (26, 10), (18, 12), (31, 5), (5, 5)):
        r.sparkle(*s)

    npc(r, "last_knight", 5)
    statue(r, "fractured", 8)
    chest(r, "fractured_c2", 34, 19, {"coins": 120, "crystals": 3})
    bossdoor(r, "fractured", 37)
    pickup(r, "knight_sigil", 26, 14, "q_sigil")
    pickup(r, "lost_fragment", 18, 16, "frag_fractured")
    pickup(r, "crystal", 14, 16)
    pickup(r, "crystal", 23, 16)
    coins(r, 16, [13, 15, 17, 19])
    coins(r, 16, [22, 24])
    coins(r, 14, [25, 27])
    coins(r, 18, [33, 38])

    enemy(r, "fractured_stalker1", "rift_stalker", 9, 19, bound=(7, 11))
    enemy(r, "fractured_colossus1", "shard_colossus", 18, 17, bound=(17, 19))
    enemy(r, "fractured_wisp1", "chrono_wisp", 15, 11, bound=(13, 21), fly=True)
    enemy(r, "fractured_wisp2", "chrono_wisp", 25, 10, bound=(22, 29), fly=True)
    return r


# ---------------------------------------------------------------------------
# 7. THE LAST HOUR - Threshold of the Final Hour
# ---------------------------------------------------------------------------
def lasthour_explore():
    r = Room("lasthour_explore", "lasthour", "explore", BY_KEY["lasthour"]["explore"])
    r.borders()
    r.floor()
    r.spawn = px(3, 19)
    r.boss_door_spawn = px(35, 19)
    r.deep_pit(19, 20)
    r.plat(18, 21, 16)
    r.fill(23, 17, 25, 18)
    r.plat(26, 28, 14)
    vault(r, "shift", "lasthour_vault", "lasthour_secret", {"potion_max": 1, "coins": 150, "crystals": 2})
    main_path(r, "lasthour", [(30, "freeze", "lasthour_gate_f"), (31, "rewind", "lasthour_gate_r"),
                              (32, "break", "lasthour_gate_b"), (33, "shift", "lasthour_gate_s")],
              wall_cols=(30, 31, 32, 33))
    std_decor(r, right_start=34, pillars=(11, 21, 34), windows=(27, 36))
    for b in ((11, 18), (22, 18), (36, 18)):
        r.brazier(*b)
    for s in ((27, 11), (19, 13), (31, 5), (5, 5), (15, 7)):
        r.sparkle(*s)

    npc(r, "lyra", 5)
    statue(r, "lasthour", 8)
    chest(r, "lasthour_c2", 34, 19, {"coins": 200, "crystals": 3})
    bossdoor(r, "lasthour", 37)
    pickup(r, "lost_fragment", 27, 13, "frag_lasthour")
    pickup(r, "time_shard", 7, 13, "shard_lasthour")
    pickup(r, "crystal", 19, 15)
    pickup(r, "crystal", 24, 16)
    coins(r, 13, [26, 28])
    coins(r, 15, [18, 20])
    coins(r, 16, [23, 25])
    coins(r, 18, [10, 16, 22, 38])

    enemy(r, "lasthour_revenant1", "hour_revenant", 13, 19, bound=(10, 17))
    enemy(r, "lasthour_eye1", "pendulum_eye", 15, 10, bound=(11, 18), fly=True)
    enemy(r, "lasthour_eye2", "pendulum_eye", 23, 9, bound=(17, 28), fly=True)
    enemy(r, "lasthour_inquisitor1", "void_inquisitor", 27, 19, bound=(26, 29))
    return r
