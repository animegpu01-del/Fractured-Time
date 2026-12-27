"""Explore rooms for regions 1-4: forgotten, forest, depths, frozen."""
from __future__ import annotations

from .core import (Room, BY_KEY, px, enemy, chest, pickup, coins, statue, npc, bossdoor, vault,
                   main_path, std_decor, tunnel)


# ---------------------------------------------------------------------------
# 1. FORGOTTEN KINGDOM - Ashen Ramparts
# ---------------------------------------------------------------------------
def forgotten_explore():
    r = Room("forgotten_explore", "forgotten", "explore", BY_KEY["forgotten"]["explore"])
    r.borders()
    r.floor()
    r.spawn = px(4, 19)
    r.boss_door_spawn = px(35, 19)
    # raised rampart ledge and stepping platforms
    r.fill(12, 17, 21, 18)
    r.plat(17, 19, 15)
    r.plat(25, 27, 16)
    r.plat(22, 24, 13)
    r.plat(19, 21, 11)
    # top-left double-jump route to a hidden fragment
    r.plat(2, 4, 15)
    r.plat(2, 4, 12)
    main_path(r, "forgotten", [(30, "freeze", "forgotten_main")])
    std_decor(r, right_start=33, pillars=(6, 23, 34), windows=(9, 27, 36))
    for b in ((11, 18), (24, 18), (36, 18)):
        r.brazier(*b)
    for s in ((20, 8), (14, 4), (31, 6), (3, 8), (26, 12)):
        r.sparkle(*s)

    npc(r, "lyra", 6)
    statue(r, "forgotten", 10)
    chest(r, "forgotten_secret", 20, 11, {"item": "relic_compass", "coins": 30})
    chest(r, "forgotten_c2", 34, 19, {"coins": 60, "crystals": 2})
    bossdoor(r, "forgotten", 37)

    pickup(r, "lost_fragment", 3, 11, "frag_forgotten")
    coins(r, 14, [17, 18, 19])
    coins(r, 15, [25, 27])
    pickup(r, "crystal", 26, 15)
    coins(r, 12, [22, 24])
    pickup(r, "crystal", 23, 12)
    coins(r, 14, [2, 3, 4])
    coins(r, 18, [8, 22, 33, 38])

    enemy(r, "forgotten_squire1", "hollow_squire", 16, 17, bound=(13, 20))
    enemy(r, "forgotten_archer1", "bone_archer", 19, 17, bound=(15, 20))
    enemy(r, "forgotten_moth1", "grave_moth", 25, 12, bound=(22, 29), fly=True)
    enemy(r, "forgotten_squire2", "hollow_squire", 26, 19, bound=(23, 29))
    return r


# ---------------------------------------------------------------------------
# 2. ETERNAL FOREST - Thornwild Verge
# ---------------------------------------------------------------------------
def forest_explore():
    r = Room("forest_explore", "forest", "explore", BY_KEY["forest"]["explore"])
    r.borders()
    r.floor()
    r.spawn = px(4, 19)
    r.boss_door_spawn = px(35, 19)
    r.deep_pit(15, 17)
    r.fill(21, 17, 25, 18)
    r.plat(23, 26, 14)
    r.plat(27, 29, 16)
    main_path(r, "forest", [(30, "rewind", "forest_main")])
    vault(r, "freeze", "forest_vault", "forest_secret", {"item": "armor_cloak", "coins": 40})
    std_decor(r, right_start=33, pillars=(13, 20, 28, 35), windows=(19, 36))
    for b in ((11, 18), (24, 16), (36, 18)):
        r.brazier(*b)
    for s in ((16, 9), (28, 7), (18, 4), (10, 10), (37, 16)):
        r.sparkle(*s)

    statue(r, "forest", 7)
    chest(r, "forest_c2", 34, 19, {"coins": 70, "crystals": 2})
    bossdoor(r, "forest", 37)

    pickup(r, "lost_fragment", 28, 15, "frag_forest")
    pickup(r, "crystal", 24, 13)
    coins(r, 13, [23, 25, 26])
    coins(r, 15, [27, 29])
    coins(r, 18, [3, 10, 19, 38])
    pickup(r, "crystal", 19, 12)

    enemy(r, "forest_crawler1", "thorn_crawler", 8, 19, bound=(5, 13))
    enemy(r, "forest_wisp1", "spore_wisp", 24, 11, bound=(19, 28), fly=True)
    enemy(r, "forest_crawler2", "thorn_crawler", 23, 17, bound=(21, 25))
    enemy(r, "forest_sentinel1", "root_sentinel", 27, 19, bound=(26, 29))
    return r


# ---------------------------------------------------------------------------
# 3. BURNING DEPTHS - Cinder Foundry
# ---------------------------------------------------------------------------
def depths_explore():
    r = Room("depths_explore", "depths", "explore", BY_KEY["depths"]["explore"])
    r.borders()
    r.floor()
    r.spawn = px(4, 19)
    r.boss_door_spawn = px(35, 19)
    vault(r, "rewind", "depths_vault", "depths_secret", {"item": "armor_plate", "coins": 50})
    r.liquid(13, 15, 20, 21)
    r.liquid(23, 25, 20, 21)
    r.plat(13, 15, 17)
    r.plat(18, 21, 13)
    r.plat(23, 25, 16)
    r.plat(27, 29, 15)
    main_path(r, "depths", [(30, "break", "depths_main")])
    std_decor(r, right_start=33, pillars=(11, 20, 34), windows=(28, 36))
    for b in ((11, 18), (22, 18), (36, 18)):
        r.brazier(*b)
    for s in ((14, 14), (24, 13), (20, 8), (31, 5), (5, 5)):
        r.sparkle(*s)

    npc(r, "blacksmith", 5)
    statue(r, "depths", 8)
    chest(r, "depths_c2", 34, 19, {"coins": 90, "crystals": 2})
    bossdoor(r, "depths", 37)
    pickup(r, "lost_fragment", 7, 13, "frag_depths")
    pickup(r, "ember_ore", 19, 12, "q_ember1")
    pickup(r, "ember_ore", 28, 14, "q_ember2")
    pickup(r, "crystal", 14, 16)
    pickup(r, "crystal", 24, 15)
    coins(r, 12, [18, 20, 21])
    coins(r, 14, [27, 29])
    coins(r, 15, [23, 25])
    coins(r, 18, [3, 12, 17, 22, 38])

    enemy(r, "depths_hound1", "magma_hound", 18, 19, bound=(16, 22))
    enemy(r, "depths_wraith1", "ash_wraith", 19, 10, bound=(16, 22), fly=True)
    enemy(r, "depths_golem1", "forge_golem", 27, 19, bound=(26, 29))
    enemy(r, "depths_wraith2", "ash_wraith", 35, 11, bound=(33, 38), fly=True)
    return r


# ---------------------------------------------------------------------------
# 4. FROZEN ERA - Glacier of Stilled Hours
# ---------------------------------------------------------------------------
def frozen_explore():
    r = Room("frozen_explore", "frozen", "explore", BY_KEY["frozen"]["explore"])
    r.borders()
    r.floor()
    r.spawn = px(4, 19)
    r.boss_door_spawn = px(35, 19)
    r.deep_pit(14, 16)
    r.deep_pit(24, 26)
    r.plat(13, 17, 14)
    main_path(r, "frozen", [(30, "shift", "frozen_main")])
    vault(r, "break", "frozen_vault", "frozen_secret", {"item": "armor_boots", "coins": 60})
    std_decor(r, right_start=33, pillars=(11, 22, 34), windows=(19, 28, 36))
    for b in ((11, 18), (28, 18), (36, 18)):
        r.brazier(*b)
    for s in ((15, 9), (25, 8), (31, 5), (5, 6), (21, 15)):
        r.sparkle(*s)

    statue(r, "frozen", 7)
    chest(r, "frozen_c2", 34, 19, {"coins": 100, "crystals": 2})
    bossdoor(r, "frozen", 37)
    pickup(r, "lost_fragment", 15, 13, "frag_frozen")
    pickup(r, "crystal", 22, 18)
    pickup(r, "crystal", 28, 18)
    coins(r, 13, [13, 14, 16, 17])
    coins(r, 18, [3, 10, 38])
    coins(r, 17, [13, 15])

    enemy(r, "frozen_shard1", "ice_shardling", 7, 19, bound=(5, 12))
    enemy(r, "frozen_knight1", "glacial_knight", 20, 19, bound=(18, 23))
    enemy(r, "frozen_bat1", "frost_bat", 19, 11, bound=(17, 23), fly=True)
    enemy(r, "frozen_bat2", "frost_bat", 35, 11, bound=(33, 38), fly=True)
    return r
