# FRACTURED TIME — Controls

All bindings below are the defaults registered at runtime by
`scripts/systems/game.gd::_setup_input()` (Godot `InputMap` actions). No
`project.godot` input map is required, so the bindings are identical on every
platform and can be edited in one place.

## 1. Gameplay

| Action (InputMap) | Keyboard | Gamepad | Touch overlay |
|---|---|---|---|
| Move left / right (`move_left`, `move_right`) | `A` / `D` or `←` / `→` | D-pad left/right, left stick X | ◀ ▶ pad (bottom-left, above ability bar) |
| Aim up / down for Time Shift (`move_up`, `move_down`) | `W` / `S` or `↑` / `↓` | D-pad up/down, left stick Y | — (defaults to facing) |
| Jump / Double jump (`jump`) | `Space`, `Z`, `K` | A | `JUMP` |
| Attack — 3-hit combo (`attack`) | `J`, `X` | X | `ATK` |
| Dash (`dash`) | `Shift`, `C` | B, RB | `DASH` |
| Interact / Talk / Advance, close dialogue (`interact`) | `W`, `↑`, `Enter` | Y | `USE` |
| Drink potion (`potion`) | `H`, `V` | LB | `POT` |
| Time Freeze (`ability_1`) | `Q`, `1` | — | First ability icon (hot zone over HUD) |
| Time Rewind (`ability_2`) | `E`, `2` | — | Second ability icon |
| Time Break (`ability_3`) | `R`, `3` | — | Third ability icon |
| Time Shift (`ability_4`) | `F`, `4` | — | Fourth ability icon |
| Inventory tab (`inventory`) | `I`, `Tab` | — | Pause → Inventory tab |
| Map tab (`map`) | `M` | Back | Pause → Map tab |
| Quests tab (`quests`) | `L` | — | Pause → Quests tab |
| Pause / System tab (`pause`) | `Esc`, `P` | Start | Pause → System tab |
| Menu confirm / accept (`accept`) | `Enter`, `Space`, `J`, `Z` | A | Tap button |
| Menu back / cancel (`back`) | `Esc`, `Backspace` | B | Back / System tab |
| Menu alt / secondary (`alt`) | `X`, `Delete` | X | — |

### Movement notes

- **Jump** has coyote time (0.1 s) and jump buffering (0.12 s): pressing Jump
  just before landing still jumps. Hold **Down** (`S` / `↓`) and press Jump
  while standing on a one-way platform to drop through it.
- **Double jump** is available once per airtime (`double_jump` animation).
- **Dash** lasts 0.17 s at 300 px/s, grants brief invulnerability and has a
  0.45 s cooldown (reduced by Fleetstep Boots).
- **Time Shift** phases NOX through enemies, projectiles and Shift seals for
  0.35 s at 560 px/s. Hold a direction (8-way) to steer; with no direction held
  it dashes toward the facing direction.

### Combat notes

- **3-hit sword combo**: `sword_attack` (ATK ×1.0) → `sword_attack` (ATK ×1.1)
  → `sword_combo` finisher (ATK ×1.6). Tap Attack again during the late cancel
  window of a swing to chain into the next strike.
- Each landed hit restores temporal energy, triggers hit-stop, knockback, a hit
  spark and a short screen shake (shake can be disabled in Settings).
- **Potions** heal 45 % of maximum health. A cast is refused with HUD feedback
  when you have no potions left.

## 2. Menus (front-end and pause)

Menus are operable with **keyboard, gamepad and mouse (left click)**; touch
devices use the same on-screen buttons as taps.

| Screen | Navigation | Confirm | Back |
|---|---|---|---|
| Title (Continue*, New Game, Load Game, Settings, Credits, Quit — *Continue appears when a save exists) | `W`/`S`, `↑`/`↓`, mouse hover | `Enter`/`Space`/`J`/`Z`, `X`, left click | — |
| Save slots (3 slots) | `A`/`D`, `←`/`→`, hover | `Enter`/`Space`/`J`/`Z`, click (click again to confirm overwrite) | `Esc` / Backspace / `P` |
| Settings | `W`/`S` row, `A`/`D` adjust sliders (±5) / toggle / cycle Touch mode, left click | `Enter`/`Space`/`J`/`Z`, click | `Esc` / Backspace / `P` |
| Credits | — | `Enter`/`Space`/`J`/`Z`, click (returns to title) | `Esc` / Backspace / `P` |
| Ending | — | `Enter`/`Space`/`J`/`Z`, click (returns to title) | `Esc` / Backspace / `P` |
| Pause — tabs (Inventory, Equipment, Map, Quests, System) | `A`/`D` or `Q`/`E` switch tabs, `Tab`/`I`/`M`/`L` jump to a tab, click tab | — | `Esc` / `P` closes pause |
| Equipment tab | `W`/`S` select slot, `A`/`D` cycle owned gear | — | `Esc` |
| System tab (Resume, Save Game, Settings, Return to Title) | `W`/`S` select, left click | `Enter`/`Space`/`J`/`X` | `Esc` returns to game |
| Awakening popup | — | `Enter`/`Space`/`J`/`Z`, Interact, left click to dismiss | — |
| Dialogue | — | `Enter`/`Space`/`J`/`Z`, Interact, left click advances; last page closes | — |

A short **input guard** (≈0.15–0.25 s) is applied whenever a screen opens so a
button press that closed one screen does not accidentally trigger the next.

### Settings

- Master Volume, Music Volume, SFX Volume, Ambience Volume (sliders, 0–100).
- Screen Shake (On/Off) — stored as `settings.shake`; respected by the world
  camera/HUD shake.
- Touch Controls: `Auto` (show on touchscreen devices), `On`, `Off`.
- Settings are saved to `user://settings.json` and reloaded on start.

### Pause tabs

| Tab | Key | Contents |
|---|---|---|
| Inventory | `I`, `Tab` | Relics/quest items, Lost Fragments, Time Shards, potions, coins, crystals, stats (kills, deaths, playtime, achievements) |
| Equipment | — | Weapon / Armor / Relic slots, owned options, stat summary |
| Map | `M` | Seven-region world map, visited rooms, current room marker, vault hints with Fractured Compass |
| Quests | `L` | Current main objective per region and side-quest status |
| System | `Esc`, `P` | Resume, Save Game (blocked during a live boss fight), Settings, Return to Title + controls reference, slot/playtime/Keeper counters |

## 3. Touch overlay

Enable it in **Settings → Touch Controls** (`Auto` / `On` / `Off`) or force it
for screenshots with `--shot=touch`.

- **Left pad**: `<` and `>` movement buttons (y 270–316, bottom-left).
- **Ability bar hot zones**: invisible zones laid over the HUD's own four
  ability icons at the bottom-left (y 320–358) — the HUD already renders cost,
  cooldown sweep and rejection feedback there.
- **Right cluster**: `USE` (interact), `POT` (potion), `DASH`, `ATK`, `JUMP`.
- Buttons synthesize `InputEventAction`, so gameplay code is identical for
  touch, mouse and keyboard; mouse clicks work on the overlay for desktop
  testing.

## 4. Command-line arguments (developer tools)

Pass arguments after `--` when launching Godot from a terminal:

```powershell
# Automated self-test (headless; 309 checks, exit code 0 on success)
godot --headless --path . -- --selftest

# Screenshot capture (windowed, 1280x720) -> screenshots/<name>.png
godot --path . -- --shot=title
godot --path . -- --shot=room_fractured_boss
```

Available shot names: `title`, `slots` (writes `slots_load` and
`slots_new_confirm`), `settings_menu`, `credits`, `ending`, `explore`,
`explore2` (`explore_lasthour`), `boss`, `dialogue`, `inventory`, `equipment`,
`map`, `quests`, `system` (writes `system` and `settings_pause`), `awaken`,
`touch`, and `room_<room_id>` for any of the 14 rooms
(`forgotten_explore`, `forgotten_boss`, `forest_explore`, …, `lasthour_boss`).

The `--selftest` and `--shot` paths create and delete save slot 3 while they
run, so they never overwrite a real player save. Slot 1/2 are only touched by
the `slots` shot (created, screenshotted, deleted).
