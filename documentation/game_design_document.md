# FRACTURED TIME — Game Design Document

| Field | Value |
|---|---|
| Title | **FRACTURED TIME** |
| Genre | 2D Dark-Fantasy Anime Pixel-Art Metroidvania Action RPG |
| Engine | Godot **4.8** stable (GL Compatibility renderer) |
| Resolution | 640×360 viewport, 1280×720 window, `canvas_items` stretch, nearest-neighbour filtering |
| Frame rate | 60 FPS fixed-step simulation (1/60 s) |
| Target platforms | Windows (tested), Linux, Web, Android (export presets not bundled; touch controls included) |
| Players | Single-player |
| Status | Playable vertical slice through all seven regions — complete main story, 309-check automated self-test passing |
| License | MIT — see `LICENSE` |

---

## 1. High Concept

NOX, a silver-haired knight carrying a shattered time sword, wakes in a kingdom
whose hour has stopped. To escape the **Last Hour** and face the **Eternal
King**, NOX must cross seven dying eras, defeat the Keeper that rules each one,
and reclaim the four stolen temporal powers — **Time Freeze, Time Rewind, Time
Break and Time Shift**. Every recovered power not only transforms combat but
also unseals gates, vaults and secrets in regions already visited, opening the
classic Metroidvania loop of *acquire → backtrack → unlock → grow*.

Everything in the project — pixel art, animation, tilesets, parallax
backgrounds, UI, font, music, ambience and sound effects — is original and
generated from scratch by the accompanying Python pipeline using deterministic
seeds. No third-party assets are used.

## 2. Design Pillars

1. **Time is the verb.** Abilities are not just damage cooldowns; they alter
   space (Freeze, Break, Shift), undo mistakes (Rewind), solve traversal and
   gate puzzles, and combo with each other (freeze then shatter with Break and
   Shift through enemies).
2. **Readable dark-fantasy pixel art.** One unified 256-colour palette, 1-px
   outlines, no anti-aliasing, per-region accent ramps, and character sprites
   large enough (48×64 for NOX, 144×144 for bosses) to show anime-inspired
   detail at 1280×720.
3. **Moment-to-moment feel.** Coyote time, jump buffering, double jump, dash
   with i-frames, a 3-hit combo with hit-stop and screen shake, distinct
   animations and SFX for every action.
4. **Compact, complete world.** Seven regions × two rooms (explore room +
   boss arena) in a 40×23 tile grid (640×360, one screen per room), each
   handcrafted so every region can be finished in a short sitting while the
   whole arc feels like a full campaign.
5. **Testable from day one.** All gameplay runs through a deterministic
   `World.step(dt)` loop driven by an input abstraction (`Game.down()/just()`),
   so an automated headless self-test can simulate real play and verify it.

## 3. Setting & Narrative

> *The clock of the world struck midnight and never moved on.*

The Eternal King broke time to rule it forever. The hour shattered into seven
fragments, and each era froze in the state of its ruin, ruled by a Keeper who
hoards the stolen hours. NOX, a knight of the last order, wakes in the
**Forgotten Kingdom** with no memory of the final battle — only a shattered
sword that remembers every second it has cut, and a **Time Freeze** spark
still burning in their chest.

- **Act I — Reclaiming the hours:** Cross the first three eras. Each Keeper
  defeated returns an ability: the Hollow King (Rewind), the Root Mother
  (Break), the Iron Devourer (Shift). Every later region's seals are built
  around the powers already earned, so gates and vaults that look impossible
  on first sight open as the arsenal grows.
- **Act II — Strengthening NOX:** The Keepers of the Frozen Era, Drowned City
  and Fractured Realm grant raw power instead — +30 max temporal energy, +25
  max health, and Temporal Mastery (−20 % ability costs and cooldowns). Side
  quests with Lyra, the Blacksmith, the Lost Merchant and the Last Knight
  upgrade weapons, armor, relics and the potion flask.
- **Act III — The Last Hour:** With all four temporal powers and six Keepers
  behind them, NOX reaches the Threshold of the Final Hour, passes the four
  seals guarding the final door and faces the Eternal King — the Hollow King
  unmasked. The ending presents the restored hour and completion statistics.
  The seven Lost Fragments are optional collectibles tied to the `collector`
  achievement and the completion summary.

### Main Character — NOX

- **Role:** playable knight, last of a fallen order.
- **Look:** silver-white hair, glowing blue eyes, torn black cloak, dark
  armor with blue-violet accents, an ancient time sword, a glowing fractured
  mark on the chest.
- **Animations (17 sheets, 48×64 frames):** `idle`, `walk`, `run`, `jump`,
  `fall`, `landing`, `double_jump`, `dash`, `sword_attack`, `sword_combo`,
  `damage`, `death`, `respawn`, `time_freeze`, `time_rewind`, `time_break`,
  `time_shift`.
- **Voice/tone:** quiet, resolved; the story is told through Lyra's dialogue,
  NPC quests, item descriptions and the ending.

### Supporting Cast

| Character | Role | Location |
|---|---|---|
| **Lyra** | Story guide; explains each region's history and gives region-aware hints. First conversation plays her piano theme. | Forgotten Kingdom, waiting again at The Last Hour |
| **Blacksmith** | Forges the **Tempered Time Blade** (ATK 20) from 2 Ember Ore. | Burning Depths (Cinder Foundry) |
| **Lost Merchant** | Trades a Drowned Pearl for +1 potion capacity (max 3), or pays 150 coins if already maxed. Also offers one Ember Ore for 120 coins (once) while the Blacksmith's quest is still open and NOX holds fewer than 2 Ember Ore. | Drowned City (Sunken Nave) |
| **Last Knight** | Receives the Knight's Sigil; grants a permanent +3 ATK blessing and heals 25 HP. | Fractured Realm |

## 4. World Structure & Progression

Seven regions, each with an **explore room** (`<region>_explore`: entrance,
save statue, NPCs, a sealed optional vault, the main seal(s) blocking the
east path and the boss door) and a **boss arena** (`<region>_boss`: the
Keeper; a left-hand exit zone returns to the explore room, and a sealed
**Hour Gate** awakens when the Keeper falls). Entering the Hour Gate carries
NOX to the next region's explore room — or, from The Last Hour, to the
ending. The room graph is linear (no cross-region fast travel in the current
version); each region can still be backtracked from its boss arena to its
explore room before leaving.

| # | Region (folder) | Explore room / Boss arena | Keeper (HP, phase 2 at 50 %) | Attacks | Reward |
|---|---|---|---|---|---|
| 1 | **Forgotten Kingdom** (`forgotten_kingdom`) | Ashen Ramparts / Throne of the Hollow King | The Hollow King (420) | Cleave, Dash, Spectral Blades | **Time Rewind** |
| 2 | **Eternal Forest** (`eternal_forest`) | Thornwild Verge / Heart of the Eternal Forest | The Root Mother (520) | Bough Slam, Spore Storm, Root Spikes | **Time Break** |
| 3 | **Burning Depths** (`burning_depths`) | Cinder Foundry / The Cinder Forge | The Iron Devourer (640) | Claw Sweep, Flame Breath, Eruption | **Time Shift** |
| 4 | **Frozen Era** (`frozen_era`) | Glacier of Stilled Hours / The Stilled Glacier | The Frost Widow (760) | Scythe Sweep, Shard Fan, Blizzard | **+30 max temporal energy** |
| 5 | **Drowned City** (`drowned_city`) | Sunken Nave / The Abyssal Nave | The Abyssal Saint (880) | Crozier Sweep, Tide Vortex, Bubble Barrage | **+25 max health** |
| 6 | **Fractured Realm** (`fractured_realm`) | Shattered Causeway / The Broken Axis | The Timeless One (1020) | Blade Sweep, Clock Stop, Shard Rain | **Temporal Mastery** (−20 % ability costs & cooldowns) |
| 7 | **The Last Hour** (`last_hour`) | Threshold of the Final Hour / The Last Hour | The Eternal King (1280, three forms) | Greatsword Sweep, Final Hour, Hour Blades | Ending |

### Room contents (all 14 rooms)

| Entity | Count | Notes |
|---|---|---|
| Enemies | 28 (4 per explore room, none in boss arenas; all 21 kinds appear) | Each placed with l/r patrol bounds |
| Chests | 13 | 2 per region (one hidden vault + one eastern chest) except Drowned City, which has one hidden-vault chest |
| Seal gates | 18 total: Freeze 4, Rewind 4, Break 5, Shift 5 | Opened only by the matching ability within range |
| Crack walls | 1 | Drowned City main path; shattered by Time Break |
| Save statues | 7 | One per explore room |
| NPCs | 5 placements (Lyra ×2, Blacksmith, Merchant, Last Knight) | Side quests and story |
| Pickups | 102: 76 coins, 14 crystals, 7 Lost Fragments, 2 Ember Ore, 1 Drowned Pearl, 1 Knight's Sigil, 1 Time Shard | Collectibles & quest items |
| Hour Gates | 7 | One per boss arena; sealed until that Keeper is defeated; leads to the next region (final gate: ending) |
| Exit zones | 7 | One per boss arena; returns to the region's explore room |

Each region JSON (`levels/<folder>/<folder>.json`) stores the tile grid
layers (`back`, `plats`, `solid`, `deco`), spawn point, and entity list; a
rendered schematic of each room is included beside it as
`layout_<room_id>.png`.

### Seal Layout & Ability-Gated Exploration

Every explore room follows the same readable pattern:

- **Optional vault (west, elevated):** a single seal guarding a hidden chest
  with gear — Freeze (Eternal Forest), Rewind (Burning Depths), Break (Frozen
  Era, Fractured Realm), Shift (Drowned City, The Last Hour). Forgotten
  Kingdom's vault is an ungated platforming secret. The seal always matches an
  ability the player already owns or has just earned from the previous Keeper,
  so the vault is a test of using the new power.
- **Main path (east):** one or more seals (and in Drowned City a crack wall
  after the seals) blocking the corridor to the boss door and the eastern
  chest.

| Region | Vault seal → chest | Main-path seal(s) → boss door | Eastern chest |
|---|---|---|---|
| Forgotten Kingdom | none (platforming) → Fractured Compass + 30 coins | Freeze | 60 coins, 2 crystals |
| Eternal Forest | Freeze → Warden's Cloak + 40 coins | Rewind | 70 coins, 2 crystals |
| Burning Depths | Rewind → Chrono Plate + 50 coins | Break | 90 coins, 2 crystals |
| Frozen Era | Break → Fleetstep Boots + 60 coins | Shift | 100 coins, 2 crystals |
| Drowned City | Shift → Eye of Aeons + 70 coins | Freeze → Break → crack wall | — (single chest) |
| Fractured Realm | Break → Eternal Edge + 80 coins | Rewind → Shift | 120 coins, 3 crystals |
| The Last Hour | Shift → potion capacity +1, 150 coins, 2 crystals | Freeze → Rewind → Break → Shift | 200 coins, 3 crystals |

Because Hour Gates only open after a Keeper falls, a region's optional vault
can always be collected by walking back out of the boss arena before leaving
through the gate. The Fractured Compass relic brightens unopened hidden-vault
markers on the Map tab.

## 5. Core Gameplay Loop

1. **Explore** the region's explore room: read the room, fight enemies, find
   chests and vaults, talk to NPCs, rest at the save statue.
2. **Challenge the Keeper:** enter the boss door, survive the intro splash,
   learn the three attack patterns, break the 50 % phase threshold, and defeat
   the boss in its faster phase 2 (music switches to `music_boss_p2`).
3. **Claim the reward:** toast + awakening popup (ability or stat reward),
   Keeper achievement, +200 coins, Untouchable achievement if never hit, and
   the Hour Gate to the next region.
4. **Backtrack:** use new powers on earlier seals, cracked walls, NPC quests
   (Ember Ore, Drowned Pearl, Knight's Sigil) and hidden vaults.
5. **Repeat** until the Last Hour and the Eternal King.

## 6. Player Mechanics

### Base stats

| Stat | Base value | Notes |
|---|---|---|
| Max HP | 100 | +25 from Drowned City, +15 from Warden's Cloak |
| Max Temporal Energy | 100 | +30 from Frozen Era |
| Attack | 12 | Set by equipped weapon; +3 from Last Knight blessing |
| Potions | 2 | Heal 45 % max HP; expandable to 3 |
| Movement speed | 135 px/s | ×1.1 with Fleetstep Boots |
| Energy regen | 5 /s | ×1.1 with Fractured Compass |
| Energy per sword hit | +6 | ×1.2 with Eye of Aeons |

### Movement

- **Run:** 135 px/s, with acceleration and facing flip.
- **Jump:** −335 px/s on ground (coyote time 0.1 s, jump buffer 0.12 s),
  double jump −300 px/s once per airtime.
- **Drop-through:** Down + Jump on a one-way platform.
- **Dash:** 300 px/s for 0.17 s, 0.45 s cooldown, 0.22 s i-frames.
- **Collision:** hand-authored tile grid (`solid`, one-way `plats`, stairs,
  liquid, spikes, decorative layers) plus dynamic blockers (gates, boss
  barrier, destructible walls). No physics bodies — fully deterministic.
- **Hazards:** spikes hurt on contact; falling into a pit costs 15 HP and
  returns NOX to safe ground.

### Combat

- **3-hit combo** (`attack`):
  - Hit 1: `sword_attack` frames 0–3, 0.25 s, ATK ×1.0.
  - Hit 2: `sword_attack` frames 0–3, 0.25 s, ATK ×1.1.
  - Hit 3: `sword_combo` frames 8–11, 0.36 s, ATK ×1.6, wider reach.
  - Chaining works through a combo window; each hit adds +6 energy, hit-stop,
    knockback, hit spark, hit flash and a small screen shake.
- **Hurt / i-frames:** damage applies the Chrono Plate multiplier, triggers
  knockback and a short invulnerability window; `damage` animation plays.
- **Potion:** `H`/`V`, heals 45 % of max HP; refused with HUD feedback
  ("NO POTIONS") when empty.
- **Death & respawn:** death animation → countdown → respawn at the last save
  statue with full HP/energy/potions; deaths counter increments.
- **Save statues:** touch to fully restore, refill potions, autosave and set
  the respawn point. Saving manually during a live boss fight is blocked.

## 7. Time Abilities

Definitions live in `scripts/abilities/ability_data.gd` (single source of
truth consumed by `Game.ABILITIES`, the HUD and the awakening popup); runtime
behaviour lives in `scripts/player/player.gd` and `scripts/systems/world.gd`.

| Ability | ID / keys | Cost | Cooldown | Effect | Seal |
|---|---|---|---|---|---|
| **Time Freeze** | `freeze`, `Q` / `1` | 25 | 6 s | 160 px pulse: freezes enemies in place for 4 s (frozen enemies take +25 % damage), halts enemy projectiles for 3.5 s, opens Freeze seals within range, and freezes bosses for up to 2.5 s with diminishing returns (cannot freeze during phase transitions). | Freeze seal |
| **Time Rewind** | `rewind`, `E` / `2` | 35 | 10 s | Rewinds NOX over 0.45 s to where they stood up to 3 s ago (position history sampled at 0.05 s, up to 60 entries) and restores HP lost since then; 0.75 s invulnerability. Opens Rewind seals near the current or past position. | Rewind seal |
| **Time Break** | `break`, `R` / `3` | 40 | 8 s | 92 px shockwave: 30 + 1.5×ATK damage to enemies and 2 s stun, instantly shatters frozen enemies, destroys enemy projectiles, deals 30 + 1.2×ATK to a boss and staggers it, shatters Break seals and cracked walls; heavy screen shake. | Fracture seal / cracked walls |
| **Time Shift** | `shift`, `F` / `4` | 45 | 11 s | Phase out of time for 0.35 s at 560 px/s in 8 directions (facing direction if neutral), passing through enemies, projectiles and Shift seals; each enemy phased through takes 20 damage once (+4 energy, boss +6). 0.75 s invulnerability. | Phase seal |

**Failure feedback:** locked ("ABILITY LOCKED"), on cooldown ("RECHARGING"),
insufficient energy ("NOT ENOUGH ENERGY") — each flashes the HUD ability slot
red and plays the denied SFX; a failed cast costs nothing.

**Stacking combos:** Freeze a group → Break to shatter frozen enemies →
Shift through survivors → Rewind to undo a mistake. Temporal Mastery from the
Fractured Realm multiplies every cost and cooldown by 0.8.

## 8. Enemies

**21 kinds**, three per region, all sharing an 8×2 sheet layout (48×48 frames:
idle 0–1, move 2–5, attack 6–8, damage 9, death 10–12) and built from seven AI
archetypes:

| Archetype | Behaviour | Kinds |
|---|---|---|
| `walker` | Patrols, chases on aggro, melee lunge in range | Hollow Squire, Thorn Crawler, Ice Shardling, Drowned Thrall, Hour Revenant |
| `charger` | Winds up, then dashes at high speed | Magma Hound, Rift Stalker, Void Inquisitor |
| `heavy` | Slow, high HP, long melee reach | Root Sentinel, Forge Golem, Glacial Knight, Shard Colossus |
| `flyer_bomber` | Flies and drops explosive motes | Grave Moth, Spore Wisp, Abyss Jelly |
| `flyer_dive` | Hovers then dives at the player | Ash Wraith, Frost Bat |
| `shooter` / `shooter_flyer` | Keeps distance / floats and fires projectiles | Bone Archer, Tide Priest, Chrono Wisp, Pendulum Eye |

Stats scale by region from HP 22–26 / DMG 8–9 (Forgotten Kingdom) up to HP
46–64 / DMG 15–17 (The Last Hour). Each region's explore room contains four
enemies placed with l/r patrol bounds. Every kill drops coins (3+); the drop
roll additionally has a 10 % chance of a crystal, a 10 % chance of a healing
heart when NOX is hurt, and a 24 % chance of an energy mote. Enemies can be
frozen, stunned, shattered by Break, phased through by Shift, grant +6 energy
per sword hit and trigger the `first_blood` achievement.

## 9. Bosses

Seven Keepers (`scripts/bosses/boss.gd`, 6×6 sheets of 144×144 frames: idle
0–3, move 4–7, attack 8–13, special 14–19, damage 20–21, phase 22–27, defeat
28–35). Every boss has three telegraphed attack patterns (melee, special 1,
special 2) rotated in sequence, a barrier-locked arena, a phase transition at
50 % HP with new faster patterns, a HUD boss bar with delayed damage trail,
an intro name splash, and dynamic music (`music_boss` → `music_boss_p2`).

| Keeper | Region | HP | Pattern identities (phase 1 → phase 2) |
|---|---|---|---|
| The Hollow King | Forgotten Kingdom | 420 | Cleave, Dash, Spectral Blades (3-blade fan) |
| The Root Mother | Eternal Forest | 520 | Bough Slam, Spore Storm, Root Spikes |
| The Iron Devourer | Burning Depths | 640 | Claw Sweep, Flame Breath, Eruption (ground spikes) |
| The Frost Widow | Frozen Era | 760 | Scythe Sweep, Shard Fan, Blizzard |
| The Abyssal Saint | Drowned City | 880 | Crozier Sweep, Tide Vortex, Bubble Barrage |
| The Timeless One | Fractured Realm | 1020 | Blade Sweep, Clock Stop, Shard Rain |
| The Eternal King | The Last Hour | 1280 | Greatsword Sweep, Final Hour (double nova), Hour Blades (12-way radial) |

Boss interactions: bosses cannot be frozen while invulnerable/dormant/in
phase transition; freeze duration is 2.5 s and halves on repeated casts
(1.0 → 0.5 → 0.25 → 0.12 multiplier). Break deals heavy damage and staggers.
Rewards: +200 coins, region flag, reward unlock, Keeper achievement,
**Untouchable** achievement if the fight ended without taking damage, and the
Hour Gate/portal reveal.

## 10. Items, Equipment, Economy & Collectibles

### Weapons (ATK)

| Weapon | ATK | Source |
|---|---|---|
| Sword of the Fallen Hour | 12 | Starting weapon |
| Tempered Time Blade | 20 | Blacksmith quest (2 Ember Ore) |
| Eternal Edge | 30 | Fractured Realm secret vault |

### Armor

| Armor | Effect | Source |
|---|---|---|
| Warden's Cloak | +15 max HP | Eternal Forest hidden vault (Freeze seal) |
| Chrono Plate | −20 % damage taken | Burning Depths hidden vault (Rewind seal) |
| Fleetstep Boots | +10 % speed, −30 % dash cooldown | Frozen Era hidden vault (Break seal) |

### Relics

| Relic | Effect | Source |
|---|---|---|
| Fractured Compass | +10 % energy regen; brightens unopened hidden-vault chest markers on the Map tab | Forgotten Kingdom platforming secret |
| Eye of Aeons | +20 % energy gained from every source | Drowned City hidden vault (Shift seal) |

### Consumables, currency & quest items

- **Health Potion** — heals 45 % max HP; capacity 2 (3 with flask upgrade).
- **Coins** — currency (Merchant sells Ember Ore for 120; chests, pickups and
  kills drop coins; `gilded` achievement at 1 000 held).
- **Temporal Crystals** — rare collectible/currency (HUD counter).
- **Lost Fragments (7)** — one per region; collecting all seven unlocks the
  `collector` achievement and is tracked in the ending statistics.
- **Time Shard** — unique collectible in the Fractured Realm; collecting it
  restores 40 temporal energy and plays the ability-ready fanfare.
- **Quest items:** Ember Ore (2 in Burning Depths + 1 purchasable from the
  Lost Merchant), Drowned Pearl (Drowned City), Knight's Sigil (Fractured
  Realm).

### Chests & vaults

13 chests in total: one hidden-vault chest per region (gear or potion
upgrade) plus one eastern chest per explore room (coins + crystals), except
Drowned City which has only its hidden-vault chest (Eye of Aeons + 70 coins).
Vaults sit at the west end of each explore room behind a single time seal or
platforming challenge (see the seal layout table in §4). Opening 8 chests
unlocks `treasure_hunter`.

## 11. Quests & NPC Dialogue

- **Main objective:** `Game.objective_text()` always points to the next
  undefeated Keeper ("Defeat The Hollow King in Forgotten Kingdom."). The
  Quests tab shows the per-region objective list and side-quest status.
- **Lyra (main story):** 5-page intro dialogue in Forgotten Kingdom (with
  portrait), region-aware hints on repeat visits, and a final scene at the
  Last Hour. First talk plays the one-shot piano theme `music_piano_lyra`
  before resuming the region theme.
- **Blacksmith (side quest):** asks for 2 Ember Ore; refuses politely with
  one ore; forging plays a 4-page sequence, grants the Tempered Time Blade and
  the `blacksmith` achievement; follow-up dialogue afterwards.
- **Lost Merchant (side quest):** first meeting introduces his stall and the
  Drowned Pearl trade; handing over a Drowned Pearl expands the potion flask
  to 3 (or pays 150 coins if already at 3). Independently, once per save he
  offers one Ember Ore for 120 coins when the player has not yet forged the
  Tempered Time Blade, owns fewer than 2 Ember Ore and can afford it.
- **Last Knight (side quest):** asks for the Knight's Sigil; grants a
  permanent +3 ATK blessing and heals 25 HP.

Dialogues pause the world, show speaker name + portrait (when available) and
advance with Interact/confirm/click; the final page closes the box.

## 12. UI / UX

- **Title screen:** animated parallax backdrop (Forgotten Kingdom or Last
  Hour), logo, Continue (when a save exists), New Game, Load Game, Settings,
  Credits, Quit.
- **Save slots:** 3 slots with level, playtime, Keeper count, fragments,
  coins and timestamp; overwrite confirmation requires a second press.
- **Settings:** Master/Music/SFX/Ambience sliders, Screen Shake toggle, Touch
  Controls (Auto/On/Off); persisted to `user://settings.json`.
- **Credits & Ending:** dedicated screens drawn with the pixel font;
  the ending shows playtime, Keepers, fragments, coins, kills, deaths and
  achievements, then returns to the title.
- **In-game HUD:** health bar, temporal energy bar, potion count, four
  ability icons with cost, cooldown sweep and rejection flash, coin/crystal
  counters, region entry banner, interaction prompt, boss bar + name, toasts,
  dialogue panel with inset portrait, ability awakening overlay, touch toggle.
- **Pause menu (5 tabs):** Inventory, Equipment, Map, Quests, System — opened
  straight to the matching tab with `I`/`M`/`L`/`Esc`, navigable by keyboard,
  gamepad, mouse or touch.
- **Touch overlay:** movement pad, ability hot zones over the HUD bar and
  JUMP/ATK/DASH/USE/POT buttons; synthesizes the same InputMap actions.

## 13. Art Direction & Asset Library

- **Palette:** unified 256-colour dark-fantasy palette (`tools/art/palettes.py`)
  — per-region accent ramps over shared charcoal/indigo/ash foundations.
  Region accents: Forgotten `#8fd8ff`, Forest `#a6e06a`, Depths `#ff9a3c`,
  Frozen `#bfe9ff`, Drowned `#6fe6e0`, Fractured `#d58cff`, Last Hour `#ffd670`.
- **NOX:** 17 animation sheets at 48×64 per frame, 3/4 side view.
- **Supporting cast:** Lyra (idle/walk/cast), Blacksmith, Lost Merchant, Last
  Knight — sprites, dialogue portraits, busts.
- **Enemies:** 21 sheets (8×2 frames of 48×48).
- **Bosses:** 7 sheets (6×6 frames of 144×144).
- **Tilesets:** 7 region atlases sharing one 64-tile ID scheme (ground, walls,
  platforms, stairs, ladders/vines, background architecture, doors, gates,
  banners, animated tiles, spikes, liquid, cracked walls, runes, secret
  walls) so rooms are authored once and re-skinned per era.
- **Backgrounds:** 4 parallax layers per region (far sky, mid, near,
  foreground) at 960×540 full-resolution copies, drifting at different rates.
- **Effects:** 17 VFX sheets (sword trail, hit spark, death motes, heal,
  freeze burst, rewind ring, shift phase, break shockwave, temporal explosion,
  projectile orb/timebolt, boss slam/nova, dust, embers, frost, motes).
- **UI:** 57 PNGs — 9-slice panels/buttons, bars, icons, 13 portraits, logo,
  emblem — plus the custom **Fractured Pixel** TTF (6×8 style, built with
  fontTools, crisp at 10/20/30/40 px, covering ASCII plus
  `× • ← ↑ → ↓ ◆ ♥ ✓ ✖`).
- **Pixelorama sources:** the full production library lives in `art_library/`
  with 166 editable `.pxo` projects (Pixelorama 1.2.5, `pxo_version` 8),
  mirrored PNG exports, combined spritesheets, animation preview strips and a
  `manifest.json` index (167 assets, 1 202 files, 0 missing paths).

## 14. Audio Direction

59 original WAV files (22 050 Hz mono, synthesized with numpy/scipy in
`tools/audio.py`), routed through three runtime buses (Music, SFX, Ambience)
under Master, each with an independent volume slider:

- **12 music tracks:** 7 region themes (layered bass, arpeggio, pad, melody
  in dark-fantasy minor modes), title/menu theme, ending theme, Lyra's
  one-shot piano theme, boss theme and a phase-2 boss variant. Boss fights
  crossfade to the phase-2 track on transition and return to the region theme
  afterwards.
- **7 ambience loops** (`amb_<region>`): wind, forest, forge, blizzard, tide,
  static, ticking clock.
- **40 SFX:** 3 sword swings, hit, heavy hit, dash, jump, double jump, land,
  hurt, death, respawn, potion, denied, ability ready, save, pickup item/energy,
  coin, chest, portal, gate open, wall break, UI move/select/back/open/close,
  enemy hit/death, boss roar/slam/nova/projectile/phase/die, and signature
  sounds for Freeze, Rewind, Break and Shift.

Music and ambience fades use tweens; SFX use a 14-player pool with per-frame
dedup. All players are stopped and their streams released before exit
(`Game.shutdown_audio()`), preventing audio leaks on shutdown.

## 15. Technical Design

### Project layout

```
project.godot              Godot 4.8 project (autoload: Game; main scene: scenes/main/main.tscn)
scenes/                    main, levels (world), player, enemies, bosses, ui (hud, menu, touch)
scripts/systems/           game (autoload), main, world, props, selftest
scripts/player/            player.gd — NOX controller, combat, abilities, history
scripts/enemies/           enemy.gd — 21 kinds, 6 AI archetypes
scripts/bosses/            boss.gd — 7 Keepers, 3 patterns each, two/three phases
scripts/abilities/         ability_data.gd — ability definitions & seal labels
scripts/combat/            combat_fx.gd — pooled sprite effects
scripts/ui/                hud.gd, menu.gd, touch.gd
levels/                    meta.json + <region>/<region>.json + layout_<room_id>.png
assets/                    characters, enemies, bosses, tilesets, backgrounds, effects,
                           items, objects, ui (+ fonts), animations, audio
art_library/               Pixelorama .pxo library, exports, spritesheets, previews, manifest
tools/                     Python regeneration pipeline (art, audio, rooms, previews)
screenshots/               32 verified 1280×720 captures
documentation/             game_design_document.md, controls.md, development_roadmap.md
```

### Runtime architecture

- **Autoload `Game`** (`scripts/systems/game.gd`): persistent state (`Game.S`),
  save/load, settings, input map setup, SFX/music/ambience players, texture
  and stylebox caches, logical→physical asset path resolution
  (`Game.art_path()`), ability/stat queries, achievements, toasts and
  deterministic input simulation hooks (`sim_mode`, `sim_hold`, `sim_tap`).
- **`Main`** (`scenes/main/main.tscn` + `scripts/systems/main.gd`): switches
  between front-end `Menu` (`scenes/ui/menu.tscn`) and `World`
  (`scenes/levels/world.tscn`), routes signals (new game, continue, ending,
  return to title), and implements CLI hooks (`--selftest`, `--shot=<name>`).
- **`World`**: builds one room from JSON — parallax `bg_root` layers, tile
  `ground_sprite`/`deco_sprite`, y-sorted `entities` container, `proj_root`,
  `fx_root`, HUD and Touch `CanvasLayer`s — then runs `_process()` as a fixed
  60 Hz accumulator calling `step(STEP)`, which ticks the player, enemies,
  boss, projectiles, effects, gates, pickups and room transitions.
- **Actors:** `Player` (`scenes/player/player.tscn`), `Enemy`
  (`scenes/enemies/enemy.tscn`), `Boss` (`scenes/bosses/boss.tscn`) are
  `Node2D` scenes with matching sprite/animation state machines; `Props`
  (`scripts/systems/props.gd`) builds statues, NPCs, chests, gates, crack
  walls, boss doors, portals, exits and pickups; `combat_fx.gd` is a pooled
  `Sprite2D` effect.
- **UI:** `HUD` (`scenes/ui/hud.tscn`, `Control`) draws the game HUD, pause
  tabs, dialogue, awakening overlay and in-pause settings procedurally each
  frame from `Game.S` and world state; `Menu` (`scenes/ui/menu.tscn`) draws
  title, slots, settings, credits and ending; `Touch` (`scenes/ui/touch.tscn`)
  overlays touch/click buttons that inject InputMap actions.

### Data formats

- **Level files:** `levels/<folder>/<folder>.json` →
  `{"region": {key, name, subtitle, music, amb, accent, boss, unlock, explore,
  boss_title}, "rooms": {<room_id>: {rid, region, kind, title, w, h, tile,
  spawn, music, amb, layers...}}}`. Regions are discovered in the fixed
  `Game.REGION_ORDER`; room ids are `<region>_explore` and `<region>_boss`.
- **Compendium:** `levels/meta.json` → boss stat blocks
  (`name, region, hp, phase2, attacks, desc, music`) and region summaries.
- **Saves:** JSON at `user://saves/slot_<n>.json` (3 manual slots; autosaves
  at save statues, Keeper defeats, Hour Gate travel, Blacksmith forging and
  the Last Knight's blessing). Fields include
  room, region, checkpoint room/position, hp/energy/potions, coins, crystals,
  fragments, flags, abilities, quests, items, equipped weapon/armor/relic,
  visited rooms, kills, deaths, playtime, achievements, cost/cd multipliers.
- **Settings:** JSON at `user://settings.json`.

### Asset resolution

Scripts refer to logical texture keys (`"nox/idle"`, `"props/gate_freeze"`,
`"vfx/vfx_heal"`, `"bg/forgotten_L0"`, `"tiles/forgotten"`, `"ui/logo"`).
`Game.art_path()` maps them onto the organized repository folders:
`nox/` → `assets/characters/nox/`, `chars/` → `assets/characters/`,
`props/` → `assets/items/` or `assets/objects/` (statues, chests, gates,
portals, pickups), and the rest one-to-one (`enemies/`, `bosses/`,
`tilesets/`, `backgrounds/`, `effects/`, `ui/`). Audio streams load from
`res://assets/audio/<name>.wav`; the font from
`res://assets/ui/fonts/FracturedPixel.ttf`.

### Performance notes

Textures, images, styleboxes and audio streams are cached; SFX players are
pooled; each room is a single 640×360 screen rebuilt on transition; tile
rendering uses image blits into one `ImageTexture` per room; VFX sprites are
recycled in `fxs`.

## 16. Testing & Quality Assurance

`godot --headless --path . -- --selftest` runs a deterministic integration
suite against the real game code (simulated input through `Game.sim_*`):
**309 checks, 0 failures, exit code 0** (Godot 4.8 stable, headless):

1. **Assets** — all 7 level files/14 rooms/7 regions, compendium, every
   referenced texture via `Game.art_path()`, every audio file, the pixel font.
2. **State & saves** — defaults, flags, inventory, equipment bonuses, save/
   load round-trip, slot management, settings persistence, achievements.
3. **World & movement** — room load, collision, run, jump, double jump, dash,
   drop-through, pit fall, pause.
4. **Combat** — sword hits, energy gain, 3-hit combo, enemy defeat, drops,
   damage, i-frames, HUD feedback.
5. **Abilities** — Freeze, Rewind, Break, Shift effects, costs, cooldowns,
   rejections, gate opening, boss interactions.
6. **HUD, menus & popups** — pause tabs, equipment cycling, system menu, save
   confirm, settings sliders/toggles, awakening popup, dialogue advance,
   touch overlay synthetic input.
7. **NPCs, quests & chests** — Lyra intro/piano/hints, Blacksmith forge,
   Merchant trade & flask upgrade, Last Knight blessing, chest opening.
8. **Boss: Hollow King** — full two-phase fight, barrier, Hour Gate reveal,
   region transition, re-entry, exit zone.
9. **Statues, death & respawn** — heal/refill, pit falls, death countdown,
   respawn animation, boss-room checkpoint respawn.
10. **All 7 Keepers, unlocks & ending flow** — phase 2, rewards, gate chain,
    ending screen, title navigation, New Game / Continue / Return to Title.
11. **AI sandbox** — all 21 enemies ticked through every state; all 7 bosses
    cycled through three attacks and phase transitions.

Visual QA: `--shot=<name>` produces 32 verified 1280×720 captures stored in
`screenshots/` (title, menus, all pause tabs, dialogue, awakening, boss,
ending, touch overlay, both modes for all 14 rooms).

Regeneration pipeline (optional, Python 3.12 + Pillow, numpy, scipy,
soundfile, fontTools): `tools/build_library.py` → art library + `assets/`,
`tools/audio.py` → `assets/audio/`, `tools/build_rooms.py` →
`levels/<region>/<region>.json`, `tools/rooms_preview.py` → layout PNGs.
All generators are deterministic.

## 17. Known Limitations & Future Work

See `documentation/development_roadmap.md` for the full backlog. Highlights:

- Rooms are one screen each (no scrolling camera) and levels are stored as
  JSON tile grids rather than Godot `TileMap` scenes; no in-game level editor.
- Gamepad bindings exist for movement/combat/menus, but the four time
  abilities are keyboard/touch only (no default joypad buttons).
- Audio is synthesized chiptune-style; there is no voice acting.
- Export presets and store art are not included.
