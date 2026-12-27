extends RefCounted
## Temporal ability definitions - single source of truth for NOX's four time powers.
##
## Consumed by the `Game` autoload (`Game.ABILITIES`, cost / cooldown queries), the HUD
## ability bar and the awakening popup. Runtime behaviour lives in
## `scripts/player/player.gd` (`_start_ability`, `_begin_rewind`, `_begin_phase`) and
## `scripts/systems/world.gd` (`freeze_pulse`, `rewind_pulse`, `break_shockwave`, `phase_touch`).

## Ability order matches the HUD slots, the Q/E/R/F (1/2/3/4) hotkeys and save flags.
const ORDER := ["freeze", "rewind", "break", "shift"]

const LIST := [
	{"id": "freeze", "name": "Time Freeze", "cost": 25.0, "cd": 6.0, "key": "Q", "key2": "1",
	 "desc": "Freeze nearby foes and projectiles in stilled time for 4 seconds. Frozen enemies take +25% damage."},
	{"id": "rewind", "name": "Time Rewind", "cost": 35.0, "cd": 10.0, "key": "E", "key2": "2",
	 "desc": "Rewind yourself three seconds into the past, restoring your position and wounds."},
	{"id": "break", "name": "Time Break", "cost": 40.0, "cd": 8.0, "key": "R", "key2": "3",
	 "desc": "Shatter the moment. A shockwave deals heavy damage, stuns foes and breaks seals, walls and frozen enemies."},
	{"id": "shift", "name": "Time Shift", "cost": 45.0, "cd": 11.0, "key": "F", "key2": "4",
	 "desc": "Phase out of time and dash through enemies, projectiles and shift seals."},
]

## Display label for the time seal opened by an ability ("Fracture Seal" for Time Break).
const SEAL_LABELS := {
	"freeze": "Time Freeze Seal",
	"rewind": "Rewind Seal",
	"break": "Fracture Seal",
	"shift": "Phase Seal",
}


static func seal_label(kind: String) -> String:
	return str(SEAL_LABELS.get(kind, "Time Seal"))
