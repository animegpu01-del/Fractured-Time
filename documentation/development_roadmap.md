# FRACTURED TIME — Development Roadmap & Status

Last updated: December 2026 · Engine: Godot **4.8** stable (GL Compatibility) ·
Status: **playable, content-complete vertical slice** (all seven regions,
seven Keepers, ending, saves, menus, touch controls, 309-check self-test).

---

## 1. Current Status at a Glance

| Area | State | Notes |
|---|---|---|
| Core loop (explore → boss → power → next era) | ✅ Complete | 7 regions / 14 rooms, 7 two-phase Keepers |
| Player movement & combat | ✅ Complete | Run, jump, double jump, dash, drop-through, 3-hit combo, potions |
| Time abilities | ✅ Complete | Freeze, Rewind, Break, Shift — combat, gates, crack walls, boss interactions |
| Enemies | ✅ Complete | 21 kinds across 7 AI archetypes |
| Bosses | ✅ Complete | 7 Keepers × 3 telegraphed patterns, phase 2 at 50 % HP, boss bar, intro splash |
| Items, equipment, quests | ✅ Complete | 3 weapons, 3 armors, 2 relics, 13 chests, 4 NPCs / 3 side quests |
| Menus, HUD, saves, settings | ✅ Complete | Title, 3 slots, settings, credits, ending, 5-tab pause, touch overlay |
| Art library | ✅ Complete | 167 assets / 1 202 files, 166 Pixelorama `.pxo` sources, manifest |
| Audio | ✅ Complete | 59 WAVs: 12 music, 7 ambience, 40 SFX |
| Automated self-test | ✅ 309 checks, 0 failures | `godot --headless --path . -- --selftest` (exit code 0) |
| Screenshots | ✅ 32 captures | `screenshots/` at 1280×720 |
| Export presets (Windows/Linux/Web/Android) | ⬜ Not bundled | Project opens and runs from source in Godot 4.8; export templates not included |
| Cross-region fast travel / larger maps | ⬜ Not implemented | Rooms are single-screen (640×360); room graph is linear with optional per-region backtracking from boss arena to explore room |
| Gamepad bindings for time abilities | ⬜ Not bound by default | Gamepad covers movement, combat, interact and menus; abilities are keyboard / touch only |

---

## 2. Completed Milestones

### M0 — Pre-production (foundations)
- Chose Godot 4.8 (GL Compatibility) for broad compatibility and small footprint.
- Defined the 640×360 / 1280×720 pixel pipeline, `canvas_items` stretch,
  nearest-neighbour filtering and a deterministic 60 Hz simulation step.
- Wrote the procedural Python pipeline (`tools/`): strict pixel canvas,
  palettes, Pixelorama `.pxo` v8 writer, numpy/scipy audio synthesis.

### M1 — Production art library
- NOX: 17 animation sheets (48×64 frames) + portraits/busts.
- Lyra, Blacksmith, Lost Merchant, Last Knight: sprites, portraits, busts.
- 21 enemy sheets (8×2 frames of 48×48), 7 boss sheets (6×6 frames of 144×144).
- 7 modular tilesets sharing one 64-tile ID set; 7 regions × 4 parallax
  background layers; 17 VFX sheets; 17 item + 10 object sheets; 57 UI PNGs;
  custom **Fractured Pixel** TTF font.
- Every asset saved as editable `.pxo`, exported PNG, mirrored in
  `Exported_PNG/`, previewed in `Animation_Previews/`, indexed in
  `manifest.json` (0 missing paths).

### M2 — Audio
- 12 music tracks (7 region themes, title, ending, Lyra's piano theme, boss +
  phase-2 boss variant), 7 ambience loops, 40 SFX — all synthesized from scratch.
- Runtime buses (Music / SFX / Ambience), crossfades, 14-player SFX pool.

### M3 — Gameplay
- `World` single-room engine with tile collision, one-way platforms,
  drop-through, hazards, pits, parallax background, y-sorted entities.
- `Player`: movement tech, 3-hit combo, potions, death/respawn, history
  buffer for rewind, all four time abilities.
- `Enemy`: 7 AI archetypes, freeze/stun/shatter, drops.
- `Boss`: 7 Keepers with telegraphed pattern rotation, barrier arena, phase 2,
  intro/defeat sequences, music switch.
- `Props`: statues, chests, NPCs, seal gates, crack walls, boss doors, Hour
  Gates, exit zones, pickups; 18 gates + 1 crack wall across 14 rooms.
- `Game` autoload: state, saves, settings, input map, audio, texture caches,
  achievements (15), ability/stat queries.

### M4 — UI / UX
- Title, save slots (with overwrite confirmation), settings, credits, ending.
- HUD: health/energy bars, potions, ability bar with cost/cooldown/denial
  feedback, counters, banner, boss bar, toasts, dialogue with portraits,
  awakening overlay.
- Five-tab pause menu (Inventory, Equipment, Map, Quests, System).
- Touch overlay (movement pad, ability hot zones, action cluster).

### M5 — Polish & verification
- Visual polish pass (ending screen, dialogue portrait layering, pause tabs,
  map "YOU ARE HERE" badge, boss intro vs. region banner, touch layout).
- Audio shutdown cleanup.
- Deterministic `--selftest` suite: **309 checks, 0 failures**.
- 32 verified 1280×720 captures via `--shot=<name>`.

### M6 — Repository publication
- Restructured into the public repository layout (`assets/`, `scenes/`,
  `scripts/`, `levels/`, `documentation/`, `screenshots/`, `art_library/`,
  `tools/`), per-region level files, scene templates, README, LICENSE (MIT),
  Godot 4 `.gitignore`, design documentation.
- Re-verified in Godot 4.8 from the restructured project (import, selftest,
  screenshot spot checks) before the initial commit.

---

## 3. Known Limitations

- **Single-screen rooms.** Each room is exactly one 640×360 screen (40×23
  tiles); there is no scrolling camera or larger Metroidvania map. The game
  compensates with dense per-screen content and a compact 14-room structure.
- **Linear region graph.** Each Keeper's Hour Gate leads forward only; there
  is no cross-region fast travel after leaving a region. Optional vaults and
  the eastern chest can be collected before taking the gate (the boss arena
  exit returns to the region's explore room).
- **Levels are JSON tile grids**, regenerated with `tools/build_rooms.py`
  rather than edited as Godot `TileMapLayer` scenes; the Godot editor shows
  the room dynamically at runtime.
- **Simple sprites for one-time effects.** Explosions and bursts are
  animated sprites, not particle systems.
- **Audio is synthesized chiptune-style**; there is no voice acting or
  recorded instruments.
- **Gamepad:** movement, jump, attack, dash, interact, potion and menu
  actions have joypad bindings; the four time abilities have no default
  gamepad buttons (keyboard `Q/E/R/F` or touch hot zones).
- **Export presets / templates** are not bundled, and no store pages, capsule
  art or trailers are included.
- **Saves are plain JSON** (`user://saves/slot_<n>.json`, merged over the
  default state on load) — readable and editable by hand; there is no
  encryption or checksum, and the stored `version: 1` field is informational
  (no migration logic exists yet).
- **Localization:** English only.

---

## 4. Future Roadmap (post-publication ideas)

### Near term — polish & accessibility
- [ ] Gamepad bindings for the four abilities (e.g. D-pad diagonals or
      modifier + face buttons) and an in-game remapping screen.
- [ ] Screen-shake intensity slider and flash-reduction option.
- [ ] Option to hold-to-advance or skip dialogue; dialogue log in the pause
      menu.
- [ ] Extra save-slot metadata (region names, completion %) and manual delete
      slot action.
- [ ] Optional boss rush / Keeper rematch from the title after the ending.

### Content — more of the fractured world
- [ ] Multi-screen explore rooms with 2D scrolling camera and transitions
      between sub-rooms within a region.
- [ ] Cross-region fast travel via a restored Hour Gate hub, enabling true
      Metroidvania backtracking into earlier regions once a region is cleared.
- [ ] A new ability tier (e.g. Time Echo — a decoy that repeats the last 2 s
      of attacks) with matching seals and vaults.
- [ ] Additional hidden bosses / optional Keepers, an arena challenge mode
      with fixed loadouts and leaderboard-ready clear times.
- [ ] Hard mode / New Game+ carrying equipment with scaled Keepers.
- [ ] More NPC side quests and a fragment-collection reward scene.

### Technical — engine & tooling
- [ ] Versioned save migration and save validation.
- [ ] Optional conversion of the JSON rooms into Godot `TileMapLayer` scenes
      for editor-driven level design (keeping the JSON pipeline as import).
- [ ] Export presets for Windows, Linux, Web and Android, plus CI workflow
      that runs `--headless --import` and `--selftest` on pushes.
- [ ] Sprite-sheet atlas packing and texture compression for web/mobile
      builds (desktop keeps lossless nearest-neighbour).
- [ ] Localization scaffolding (CSV string tables) for additional languages.
- [ ] Broader automated test coverage: deterministic RNG seed in selftest,
      enumerated all-room traversal checks, save corruption recovery tests.

---

## 5. How to Verify the Current State

```powershell
# from the repository root (requires Godot 4.8 on PATH or full path to it)
godot --headless --path . --import          # first-time import (creates .godot/, ignored by git)
godot --headless --path . -- --selftest     # 309 checks, exit code 0 on success
godot --path .                              # play the game
godot --path . -- --shot=title              # refresh screenshots/title.png
```

Regenerate content (optional; requires Python 3.12 with Pillow, numpy, scipy,
soundfile and fontTools):

```powershell
python tools/build_library.py   # art library + assets/ (characters, enemies, bosses, tilesets, ...)
python tools/audio.py           # assets/audio/*.wav
python tools/build_rooms.py     # levels/<region>/<region>.json + levels/meta.json
python tools/rooms_preview.py   # levels/<region>/layout_<room_id>.png
```

See `documentation/controls.md` for the full control reference and
`documentation/game_design_document.md` for the complete design specification.
