# FRACTURED TIME

**An original 2D Dark Fantasy Anime Pixel Art Metroidvania Action RPG.**

Built in **Godot 4.8** and shipped with its complete **Pixelorama 1.2.5** production art library. Every sprite, animation, tileset, parallax background, UI panel, portrait, pixel font, music track, ambience loop and sound effect in this repository is original and generated from scratch by the bundled Python pipeline — no third-party assets are used.

| | |
|---|---|
| **Engine** | Godot 4.8 stable (GL Compatibility) |
| **Resolution** | 640×360 viewport, 1280×720 window, nearest-neighbour pixels |
| **Content** | 7 regions · 14 rooms · 21 enemy kinds · 7 two-phase Keepers · 59 audio tracks |
| **Art library** | 167 assets / 1,202 files — 166 editable Pixelorama `.pxo` projects + custom pixel TTF font |
| **Code** | 13 GDScript files (~6,950 lines incl. the 309-check self-test) |
| **Status** | Playable from title screen to ending; `--selftest` → **309 checks, 0 failures** |
| **License** | MIT (see [LICENSE](LICENSE)) |

---

## Screenshots & Gameplay Previews

All captures are real in-game 1280×720 screenshots produced by the built-in `--shot=<name>` tool (see `screenshots/`).

| Title screen | Exploration — Forgotten Kingdom |
|---|---|
| ![Title screen](screenshots/title.png) | ![Exploring the Forgotten Kingdom](screenshots/explore.png) |

| Boss battle — The Hollow King | Dialogue with Lyra |
|---|---|
| ![Boss battle](screenshots/boss.png) | ![Dialogue with Lyra](screenshots/dialogue.png) |

| Exploration — The Last Hour | Time Rewind awakening |
|---|---|
| ![The Last Hour](screenshots/explore_lasthour.png) | ![Temporal Awakening popup](screenshots/awaken.png) |

| Pause — Inventory | Pause — Equipment |
|---|---|
| ![Inventory tab](screenshots/inventory.png) | ![Equipment tab](screenshots/equipment.png) |

| Pause — Map | Pause — Quests |
|---|---|
| ![Map tab](screenshots/map.png) | ![Quests tab](screenshots/quests.png) |

| Touch controls overlay | Ending & completion stats |
|---|---|
| ![Touch controls](screenshots/touch.png) | ![Ending screen](screenshots/ending.png) |

<details>
<summary><strong>All 32 screenshots (menus, every pause tab, all 14 rooms)</strong></summary>

**Menus & system screens**

| | |
|---|---|
| ![Save slots — load](screenshots/slots_load.png) | ![New game overwrite confirmation](screenshots/slots_new_confirm.png) |
| ![Settings](screenshots/settings_menu.png) | ![System menu](screenshots/system.png) |
| ![Pause settings](screenshots/settings_pause.png) | ![Credits](screenshots/credits.png) |

**All seven regions — explore rooms & Keeper arenas**

| Region | Explore room | Keeper arena |
|---|---|---|
| Forgotten Kingdom | ![Forgotten Kingdom explore](screenshots/room_forgotten_explore.png) | ![Forgotten Kingdom boss](screenshots/room_forgotten_boss.png) |
| Eternal Forest | ![Eternal Forest explore](screenshots/room_forest_explore.png) | ![Eternal Forest boss](screenshots/room_forest_boss.png) |
| Burning Depths | ![Burning Depths explore](screenshots/room_depths_explore.png) | ![Burning Depths boss](screenshots/room_depths_boss.png) |
| Frozen Era | ![Frozen Era explore](screenshots/room_frozen_explore.png) | ![Frozen Era boss](screenshots/room_frozen_boss.png) |
| Drowned City | ![Drowned City explore](screenshots/room_drowned_explore.png) | ![Drowned City boss](screenshots/room_drowned_boss.png) |
| Fractured Realm | ![Fractured Realm explore](screenshots/room_fractured_explore.png) | ![Fractured Realm boss](screenshots/room_fractured_boss.png) |
| The Last Hour | ![The Last Hour explore](screenshots/room_lasthour_explore.png) | ![The Last Hour boss](screenshots/room_lasthour_boss.png) |

</details>

---

## Story

> *The clock of the world struck midnight and never moved on.*

The **Eternal King** broke time to rule it forever. The hour shattered into seven fragments, and each era froze in the moment of its ruin, ruled by a Keeper who hoards the stolen hours. You are **NOX**, a knight of the last order, who wakes in the **Forgotten Kingdom** with no memory of the final battle — only a shattered time sword that remembers every second it has cut, and a **Time Freeze** spark still burning in your chest.

Cross seven dying ages, defeat the Keeper of each era, and reclaim the four temporal powers — **Freeze, Rewind, Break and Shift** — to reach **The Last Hour** and face the Eternal King, the Hollow King unmasked.

---

## Main Character — NOX

| | |
|---|---|
| ![NOX portrait](assets/ui/portrait_nox.png) | **NOX** — silver-white hair, glowing blue eyes, torn black cloak, dark armor with blue-violet accents and a glowing fractured mark on the chest. Wields an ancient time sword. |
| **Animation set** | 17 handcrafted sheets at 48×64 frames: `idle`, `walk`, `run`, `jump`, `fall`, `landing`, `double_jump`, `dash`, `sword_attack`, `sword_combo`, `damage`, `death`, `respawn`, `time_freeze`, `time_rewind`, `time_break`, `time_shift`. |
| **Supporting cast** | **Lyra** (story guide with her own piano theme), the **Blacksmith** (forges the Tempered Time Blade), the **Lost Merchant** (trades potions and Ember Ore) and the **Last Knight** (grants the Knight's Oath). |

---

## Gameplay Features

- **Classic ability-gated Metroidvania progression** — every Keeper returns a power that opens previously impossible seals and vaults, with optional sealed vaults and hidden chests in every explore room.
- **Responsive action-platforming** — run, coyote time, jump buffering, double jump, drop-through platforms, dash with i-frames, and pits that cost health instead of lives.
- **3-hit sword combo** — two quick slashes into a wider finisher, with hit-stop, knockback, hit flashes, energy gain and screen shake.
- **Four time-bending abilities** that work in combat, on bosses, on gates and on cracked walls (full table below).
- **21 enemy kinds** across 7 AI archetypes (walker, charger, heavy, flyer-bomber, flyer-diver, shooter, flying caster) with per-region stats, freeze/stun/shatter reactions and item drops.
- **7 two-phase Keepers** — three telegraphed attack patterns each, barrier-locked arenas, boss bar, intro splash, dynamic boss music switch at the 50 % phase transition, and an **Untouchable** achievement for a flawless kill.
- **Equipment & collectibles** — 3 weapons, 3 armors, 2 relics, 13 chests, 7 Lost Fragments, a Time Shard, coins, crystals and 15 achievements.
- **NPCs & side quests** — forge the Tempered Time Blade, expand the potion flask, earn the Knight's Oath blessing, and follow Lyra's region-aware hints.
- **Three save slots + autosaves** — save statues restore HP, energy and potions and act as respawn points; settings persist separately.
- **Complete front-end & menus** — title, save slots, settings (4 volume sliders, screen-shake toggle, touch controls Auto/On/Off), credits, ending with completion stats, five-tab pause menu (Inventory, Equipment, Map, Quests, System) and a full **touch overlay**.
- **Keyboard, gamepad, mouse and touch** support with a custom pixel font, 9-slice UI, dialogue portraits and an ability awakening overlay.
- **100 % original audio** — 12 music tracks (region themes, title, ending, Lyra's piano theme, boss and phase-2 boss themes), 7 ambience loops and 40 SFX.

---

## Time Abilities

| Ability | Keys | Cost / Cooldown | Effect | Opens |
|---|---|---|---|---|
| **Time Freeze** | `Q` / `1` | 25 energy / 6 s | 160 px pulse: freezes enemies for 4 s (+25 % damage taken), halts enemy projectiles, freezes bosses up to 2.5 s with diminishing returns. | Freeze seals |
| **Time Rewind** | `E` / `2` | 35 energy / 10 s | Rewind 0.45 s back to where you stood up to 3 s ago and restore HP lost since then; 0.75 s invulnerability. | Rewind seals |
| **Time Break** | `R` / `3` | 40 energy / 8 s | 92 px shockwave: 30 + 1.5×ATK damage and 2 s stun, shatters frozen enemies and projectiles, staggers bosses, destroys cracked walls. | Fracture seals, cracked walls |
| **Time Shift** | `F` / `4` | 45 energy / 11 s | Phase out of time for 0.35 s at 560 px/s in 8 directions, passing through enemies, projectiles and seals; 20 damage to each foe phased through. | Phase seals |

Failed casts never consume energy and show explicit HUD feedback (*ABILITY LOCKED*, *RECHARGING*, *NOT ENOUGH ENERGY*). Each ability has its own animation, VFX sheet, palette treatment and sound effect.

---

## The Seven Kingdoms

| # | Region | Explore room · Keeper arena | Keeper | Reward |
|---|---|---|---|---|
| 1 | **Forgotten Kingdom** | Ashen Ramparts · Throne of the Hollow King | The Hollow King | **Time Rewind** |
| 2 | **Eternal Forest** | Thornwild Verge · Heart of the Eternal Forest | The Root Mother | **Time Break** |
| 3 | **Burning Depths** | Cinder Foundry · The Cinder Forge | The Iron Devourer | **Time Shift** |
| 4 | **Frozen Era** | Glacier of Stilled Hours · The Stilled Glacier | The Frost Widow | **+30 max temporal energy** |
| 5 | **Drowned City** | Sunken Nave · The Abyssal Nave | The Abyssal Saint | **+25 max health** |
| 6 | **Fractured Realm** | Shattered Causeway · The Broken Axis | The Timeless One | **Temporal Mastery** (−20 % ability costs & cooldowns) |
| 7 | **The Last Hour** | Threshold of the Final Hour · The Last Hour | The Eternal King | Ending |

Each region has its own tileset, four parallax background layers, ambient loop, music theme, accent colour, three enemy kinds and NPC or vault content. Explore rooms hide an optional sealed vault (weapons, armor, relics, potion capacity) and one or more main-path seals blocking the boss door; every cracked wall and seal is opened by the matching time ability. Defeating a Keeper awakens the **Hour Gate** to the next era — or, in The Last Hour, to the ending.

---

## Enemies & Bosses

**Enemies — 21 kinds, 3 per region.** Each is an 8×2 sheet (48×48 frames: idle, move, attack, damage, death) driven by one of seven AI archetypes:

| Archetype | Enemies |
|---|---|
| Walker | Hollow Squire, Thorn Crawler, Ice Shardling, Drowned Thrall, Hour Revenant |
| Charger | Magma Hound, Rift Stalker, Void Inquisitor |
| Heavy | Root Sentinel, Forge Golem, Glacial Knight, Shard Colossus |
| Flying bomber | Grave Moth, Spore Wisp, Abyss Jelly |
| Flying diver | Ash Wraith, Frost Bat |
| Shooter | Bone Archer |
| Flying caster | Tide Priest, Chrono Wisp, Pendulum Eye |

**Bosses — 7 Keepers.** 144×144 frames on 6×6 sheets (idle, move, attack, special, damage, phase transition, defeat). Every Keeper rotates three telegraphed attacks, enters a faster **phase 2** at 50 % HP with a named transition and the phase-2 boss theme, and must be beaten inside a sealed arena.

| Keeper | HP | Attack patterns |
|---|---|---|
| The Hollow King | 420 | Cleave · Dash · Spectral Blades |
| The Root Mother | 520 | Bough Slam · Spore Storm · Root Spikes |
| The Iron Devourer | 640 | Claw Sweep · Flame Breath · Eruption |
| The Frost Widow | 760 | Scythe Sweep · Shard Fan · Blizzard |
| The Abyssal Saint | 880 | Crozier Sweep · Tide Vortex · Bubble Barrage |
| The Timeless One | 1020 | Blade Sweep · Clock Stop · Shard Rain |
| The Eternal King | 1280 | Greatsword Sweep · Final Hour · Hour Blades |

---

## Controls

| Action | Keyboard | Gamepad | Touch |
|---|---|---|---|
| Move | `A` / `D` or `←` / `→` | D-pad / left stick | ◀ ▶ pad |
| Jump / Double jump | `Space`, `Z`, `K` | A | `JUMP` |
| Attack (3-hit combo) | `J`, `X` | X | `ATK` |
| Dash | `Shift`, `C` | B / RB | `DASH` |
| Interact / Talk / Advance dialogue | `W`, `↑`, `Enter` | Y | `USE` |
| Potion | `H`, `V` | LB | `POT` |
| Time Freeze | `Q` / `1` | — | Ability icon hot zone |
| Time Rewind | `E` / `2` | — | Ability icon hot zone |
| Time Break | `R` / `3` | — | Ability icon hot zone |
| Time Shift | `F` / `4` | — | Ability icon hot zone |
| Inventory tab | `I`, `Tab` | — | Pause tab |
| Map tab | `M` | Back | Pause tab |
| Quests tab | `L` | — | Pause tab |
| Pause / System tab | `Esc`, `P` | Start | Pause |

- Hold **Down + Jump** on a one-way platform to drop through it.
- Menus work with keyboard (`WASD`/arrows + `Enter`/`Space`, `Esc` back), gamepad and mouse (left click).
- Full reference, menu navigation tables, touch overlay layout and developer CLI flags: [`documentation/controls.md`](documentation/controls.md).

---

## Installation

### Requirements

- **Godot 4.8 stable** (standard build, not .NET) — [godotengine.org/download](https://godotengine.org/download/). The project targets `4.8` / GL Compatibility; it has been imported, tested and screenshotted on Godot 4.8 stable on Windows.
- A GPU/driver supporting OpenGL 3.3 / GLES3 (or ANGLE on Windows).
- No plugins or addons are required. No Python installation is needed to play or open the project in Godot — Python 3.12 with Pillow, numpy, scipy, soundfile and fontTools is only needed for the optional regeneration tools in `tools/`.
- Disk space: ~40 MB for the repository (plus ~13 MB for Godot's import cache created on first open).

### Play from the editor

1. Download or clone this repository (`git clone https://github.com/animegpu01-del/Fractured-Time.git`).
2. Launch Godot 4.8, click **Import**, choose `project.godot` at the repository root and confirm.
3. Wait for the first import to finish, then press **F5** (or the Play button). The main scene is `scenes/main/main.tscn`; the `Game` autoload loads regions, assets and the pixel font automatically.

The first launch after cloning runs 395 import steps (335 PNGs, 59 WAVs and the pixel TTF font); this takes a moment and creates the ignored `.godot/` cache. All `.import` and `.uid` files are already committed, so import settings and UIDs stay stable. `art_library/` contains a `.gdignore` file so Godot does not scan the 1,202 Pixelorama source/export files.

### Play from the command line

```powershell
# from the repository root
godot --path .                       # windowed 1280x720
godot --headless --path . --import   # optional: pre-build the import cache
```

### Exporting

No export presets are bundled. In Godot, open **Project → Export**, add a preset (Windows Desktop, Linux, Web or Android) and install the matching export templates; the project uses only the GL Compatibility renderer and has no platform-specific code. Touch controls enable automatically on touch devices, and can be forced in **Settings → Touch Controls → On**.

---

## Godot 4 Requirements

| Item | Value |
|---|---|
| Minimum engine | Godot **4.8** stable (project `config/features = "4.8", "GL Compatibility"`, `config_version = 5`) |
| Renderer | GL Compatibility (OpenGL 3.3 / GLES3) |
| Main scene | `res://scenes/main/main.tscn` (`Node` + `scripts/systems/main.gd`) |
| Autoload | `Game` → `res://scripts/systems/game.gd` |
| Window | 640×360 viewport, 1280×720 override, `canvas_items` stretch, `keep` aspect, default texture filter Nearest |
| Input | Registered at runtime in `Game._setup_input()` — nothing to configure in Project Settings |
| Fonts / textures | `FontFile.load_dynamic_font("res://assets/ui/fonts/FracturedPixel.ttf")`; all textures loaded via `Game.tex()` |
| Audio | Standard WAV imports routed to `Music`, `SFX`, `Ambience` buses created at runtime |
| Debug setting | `[debug] gdscript/warnings/inference_on_variant=0` |
| Save data | `user://saves/slot_<n>.json` and `user://settings.json` (created at runtime) |

---

## Repository Structure

```
Fractured-Time/
├─ project.godot                     Godot 4.8 project configuration
├─ README.md · LICENSE · .gitignore
├─ assets/
│  ├─ characters/                    NOX (nox/ — 17 sheets), Lyra, Blacksmith, Lost Merchant, Last Knight
│  ├─ enemies/                       21 enemy spritesheets (8×2 frames)
│  ├─ bosses/                        7 Keeper spritesheets (6×6 frames, 144×144)
│  ├─ tilesets/                      7 region tilesets (shared 64-tile modular atlas)
│  ├─ backgrounds/                   28 parallax layers (7 regions × 4)
│  ├─ animations/                    102 animation preview strips
│  ├─ effects/                       17 VFX spritesheets
│  ├─ items/                         17 item sheets (swords, armor, relics, pickups, quest items)
│  ├─ objects/                       10 world object sheets (statue, chest, seals, Hour Gate, motes)
│  ├─ audio/                         59 WAVs — region/boss/menu/ending music, ambience, SFX
│  └─ ui/                            57 UI PNGs (panels, bars, icons, portraits, logo) + fonts/FracturedPixel.ttf
├─ scenes/
│  ├─ main/main.tscn                 entry scene (front-end ↔ world ↔ ending, CLI hooks)
│  ├─ levels/world.tscn              playable room host
│  ├─ player/player.tscn             NOX actor
│  ├─ enemies/enemy.tscn             enemy actor
│  ├─ bosses/boss.tscn               Keeper actor
│  └─ ui/                            hud.tscn, menu.tscn, touch.tscn
├─ scripts/
│  ├─ systems/                       game.gd (autoload), main.gd, world.gd, props.gd, selftest.gd
│  ├─ player/player.gd               movement, combat, abilities, rewind history
│  ├─ combat/combat_fx.gd            pooled VFX sprite
│  ├─ enemies/enemy.gd               21 kinds, 7 AI archetypes
│  ├─ bosses/boss.gd                 7 Keepers, pattern rotation, phase 2
│  ├─ abilities/ability_data.gd      ability definitions & seal labels (single source of truth)
│  └─ ui/                            hud.gd, menu.gd, touch.gd
├─ levels/
│  ├─ meta.json                      boss stat blocks, region compendium
│  ├─ forgotten_kingdom/             forgotten_kingdom.json + layout_forgotten_{explore,boss}.png
│  ├─ eternal_forest/                eternal_forest.json + layout previews
│  ├─ burning_depths/                burning_depths.json + layout previews
│  ├─ frozen_era/                    frozen_era.json + layout previews
│  ├─ drowned_city/                  drowned_city.json + layout previews
│  ├─ fractured_realm/               fractured_realm.json + layout previews
│  └─ last_hour/                     last_hour.json + layout previews
├─ documentation/
│  ├─ game_design_document.md        full design specification
│  ├─ controls.md                    controls, menus, touch, CLI reference
│  └─ development_roadmap.md         status, known limitations, future plans
├─ screenshots/                      32 verified 1280×720 captures
├─ art_library/                      Pixelorama 1.2.5 production library (166 .pxo projects, PNG exports,
│                                    spritesheets, animation previews, manifest.json — 1,202 files + .gdignore)
└─ tools/                            Optional Python regeneration pipeline (art, audio, rooms, previews)
```

---

## Art Library & Audio

- **Pixelorama library (`art_library/`)** — 167 assets across 1,202 files (plus a `.gdignore` marker so Godot skips this folder): 166 editable `.pxo` projects (`Editable_PXO_Projects/`, Pixelorama 1.2.5, `pxo_version` 8) plus the generated `FracturedPixel.ttf`. Each asset also exists as a PNG sheet in its category folder, a mirror in `Exported_PNG/`, an animation preview in `Animation_Previews/` (copied to `assets/animations/`), combined category sheets in `SpriteSheets/` and an entry in `manifest.json` (frame size, frame count, FPS, tags, paths — 0 missing).
- **Unified palette** — 256-colour dark-fantasy palette with per-region accent ramps: Forgotten `#8fd8ff`, Forest `#a6e06a`, Depths `#ff9a3c`, Frozen `#bfe9ff`, Drowned `#6fe6e0`, Fractured `#d58cff`, Last Hour `#ffd670`.
- **Pixel font** — `FracturedPixel.ttf`, a 6×8-style TTF built with fontTools, crisp at 10/20/30/40 px, covering ASCII plus `× • ← ↑ → ↓ ◆ ♥ ✓ ✖`.
- **Audio (`assets/audio/`, 59 WAVs at 22,050 Hz mono)** — 12 music tracks (`music_<region>` ×7, `music_menu`, `music_ending`, `music_piano_lyra`, `music_boss`, `music_boss_p2`), 7 ambience loops (`amb_<region>`) and 40 SFX (`sfx_*`), synthesized with numpy/scipy. Boss fights switch to `music_boss_p2` when the Keeper enters phase 2 and return to the region theme afterwards.

---

## Regenerating Assets (Optional)

All generators are deterministic (fixed seeds) and write directly into this repository layout:

```powershell
# from the repository root; Python 3.12 with Pillow, numpy, scipy, soundfile, fontTools
python tools/build_library.py    # art_library/ + assets/ (sprites, tilesets, backgrounds, ui, animations, levels/meta.json)
python tools/audio.py            # assets/audio/*.wav
python tools/build_rooms.py      # levels/<region>/<region>.json + levels/meta.json
python tools/rooms_preview.py    # levels/<region>/layout_<room_id>.png
```

`tools/build_library.py` calls `tools/art/pixelfont.py` for the font; `tools/pxo.py` writes the Pixelorama ZIP container directly. Re-run Godot's import (`godot --headless --path . --import`) afterwards.

---

## Testing & Verification

```powershell
# Automated integration self-test — drives the real game code with simulated input
godot --headless --path . -- --selftest
# -> === SELFTEST RESULT: 309 checks, 0 failures ===   (exit code 0)
```

The suite covers asset existence (levels, textures via `Game.art_path()`, audio, font), state/save/settings round-trips, world & movement, combat, all four abilities, HUD/menus/popups/touch input, NPCs & side quests, the full Hollow King fight, statues/death/respawn, all seven Keepers & the ending flow, and an AI sandbox that ticks every enemy and boss through all states. It creates and removes save slot 3 while running, so real saves are untouched.

```powershell
# Refresh a screenshot (windowed, 1280x720) -> screenshots/<name>.png
godot --path . -- --shot=title
godot --path . -- --shot=room_fractured_boss
```

Shot names: `title`, `slots`, `settings_menu`, `credits`, `ending`, `explore`, `explore2`, `boss`, `dialogue`, `inventory`, `equipment`, `map`, `quests`, `system`, `awaken`, `touch`, and `room_<room_id>` for any of the 14 rooms.

Verification performed on this restructured project (Godot 4.8 stable, Windows): `--headless --import` completed without errors; `--headless -- --selftest` reported 309 checks / 0 failures with exit code 0; screenshot captures reproduced correctly from the new folder layout. See the [Development Status](#development-status) for what was and was not tested.

---

## Development Status

**Playable, content-complete vertical slice.** The entire arc — title → Forgotten Kingdom → … → The Last Hour → ending → return to title — is implemented and verified. Detailed status, limitations and future plans live in [`documentation/development_roadmap.md`](documentation/development_roadmap.md).

- **Implemented & tested:** all 7 regions and 14 rooms, 21 enemies, 7 bosses, 4 abilities, 3 weapons / 3 armors / 2 relics, 4 NPCs and 3 side quests, 13 chests, 15 achievements, 3 save slots + autosaves, settings, achievements, full UI/HUD/pause/touch, 59 audio files, 32 screenshots, regeneration pipeline.
- **Known limitations:** rooms are single-screen (640×360, no scrolling camera); the region graph is linear with optional per-region backtracking from the boss arena back to the explore room (no cross-region fast travel); levels are JSON tile grids rather than Godot `TileMapLayer` scenes; the four abilities have no default gamepad buttons (keyboard/touch only); export presets/templates are not bundled; English only; audio is synthesized with no voice acting.
- **Not claimed as tested:** Linux/macOS/Web/Android execution, exported binaries, physical touchscreen hardware (touch input is covered by synthetic events in the self-test and the overlay screenshot), physical gamepads.

---

## Documentation

- [`documentation/game_design_document.md`](documentation/game_design_document.md) — high concept, pillars, narrative, world/seal layout, mechanics, abilities, enemies, bosses, items, UI, art & audio direction, technical architecture, testing.
- [`documentation/controls.md`](documentation/controls.md) — keyboard/gamepad/touch/mouse bindings, menu navigation, CLI flags.
- [`documentation/development_roadmap.md`](documentation/development_roadmap.md) — completed milestones, current status, known limitations, future roadmap, verification commands.

---

## Credits & License

- **Design, programming, pixel art, animation, UI, music, sound & writing** — created for this project with the bundled procedural pipeline (Python 3.12, Pillow, numpy, scipy, soundfile, fontTools) and authored as Pixelorama 1.2.5 projects. No third-party art, audio, fonts or code are included.
- **Engine** — [Godot Engine](https://godotengine.org) 4.8 (MIT license).
- **Art tool** — [Pixelorama](https://www.pixelorama.com) 1.2.5 `.pxo` format.
- **License** — this repository is released under the **MIT License**; see [`LICENSE`](LICENSE). Copyright (c) 2026 animegpu01-del.

*FRACTURED TIME — all art, audio, code and text in this repository are original works created for this project.*
