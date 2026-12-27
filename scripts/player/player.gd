extends Node2D
## NOX - player controller. Position `pos` is the feet (bottom-centre) in room pixels.
## All gameplay logic is driven by World.step() -> tick(dt).

const HW := 6.0
const BH := 28.0
const T := 16.0
const GRAV := 980.0
const MAX_FALL := 620.0
const RUN_SPD := 135.0
const JUMP_V := -335.0
const DJUMP_V := -300.0
const COYOTE := 0.1
const DASH_SPD := 300.0
const DASH_TIME := 0.17
const DASH_CD := 0.45
const PHASE_SPD := 560.0
const PHASE_TIME := 0.35
const REWIND_TIME := 0.45
const HIST_DT := 0.05
const HIST_MAX := 60
const AB_IDS := ["freeze", "rewind", "break", "shift"]
const ATK_DEFS := [
	{"sheet": "sword_attack", "start": 0, "count": 4, "fps": 16.0, "dur": 0.25, "hit": 0.05, "mult": 1.0},
	{"sheet": "sword_attack", "start": 0, "count": 4, "fps": 16.0, "dur": 0.25, "hit": 0.05, "mult": 1.1},
	{"sheet": "sword_combo", "start": 8, "count": 4, "fps": 11.0, "dur": 0.36, "hit": 0.08, "mult": 1.6},
]

var world = null
var pos := Vector2.ZERO
var vel := Vector2.ZERO
var facing := 1
var on_ground := false
var coyote := 0.0
var jump_buf := 0.0
var air_jumps := 1
var drop_t := 0.0
var state := "normal"     # normal, attack, dash, ability, rewind, phase, hurt, dead, respawn
var state_t := 0.0
var invuln := 0.0
var dash_cd := 0.0
var dash_dir := 1
var attack_combo := 0
var attack_hit := false
var combo_queued := false
var combo_window := 0.0
var attack_hit_ids: Dictionary = {}
var land_anim_t := 0.0
var djump_anim_t := 0.0
var ab_cd := [0.0, 0.0, 0.0, 0.0]
var ab_cd_max := [1.0, 1.0, 1.0, 1.0]
var ab_kind := -1
var ability_fired := false
var history: Array = []
var hist_t := 0.0
var rewind_from := Vector2.ZERO
var rewind_to := Vector2.ZERO
var rewind_from_hp := 100.0
var rewind_hp := 100.0
var rewind_t := 0.0
var phase_dir := Vector2.RIGHT
var phase_hit_ids: Dictionary = {}
var safe_pos := Vector2.ZERO
var last_hurt_t := 0.0
var sprite: Sprite2D

# animation
var anim_sheet := ""
var anim_start := 0
var anim_count := 0
var anim_fps := 8.0
var anim_loop := true
var anim_t := 0.0


func init(w) -> void:
	world = w
	sprite = Sprite2D.new()
	sprite.centered = false
	sprite.position = Vector2(-24, -64)
	add_child(sprite)
	z_index = 5
	_set_anim("idle", 0, 8, 8.0, true, true)


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
func is_alive() -> bool:
	return state != "dead"


func center() -> Vector2:
	return pos + Vector2(0, -BH * 0.5)


func mid() -> Vector2:
	return pos + Vector2(0, -16.0)


func hurt_rect() -> Rect2:
	return Rect2(pos.x - HW, pos.y - BH, HW * 2.0, BH)


func add_energy(amount: float) -> void:
	Game.S.energy = min(Game.max_energy(), float(Game.S.energy) + amount * Game.energy_gain_mult())


func _collides(r: Rect2, phase: bool = false) -> bool:
	return world.rect_blocked(r, phase)


func _set_anim(sheet: String, start: int, count: int, fps: float, loop: bool, force: bool = false) -> void:
	if not force and anim_sheet == sheet and anim_start == start and anim_count == count:
		return
	if anim_sheet != sheet:
		sprite.texture = Game.tex("nox/" + sheet)
	anim_sheet = sheet
	anim_start = start
	anim_count = count
	anim_fps = fps
	anim_loop = loop
	anim_t = 0.0
	# sheets with a start offset (sword_combo begins at frame 8) must expose the full strip
	sprite.hframes = start + count
	sprite.vframes = 1
	sprite.frame = start


func _advance_anim(dt: float) -> void:
	anim_t += dt
	var k := int(anim_t * anim_fps)
	if anim_loop:
		k = k % max(1, anim_count)
	else:
		k = min(k, anim_count - 1)
	sprite.frame = anim_start + k


# ---------------------------------------------------------------------------
# collision movement (manual, grid aligned)
# ---------------------------------------------------------------------------
func _move_x(dx: float, phase: bool = false) -> void:
	if dx == 0.0:
		return
	var target := pos.x + dx
	var r := Rect2(target - HW, pos.y - BH + 0.1, HW * 2.0, BH - 0.2)
	if _collides(r, phase):
		if dx > 0.0:
			target = floor((target + HW - 0.05) / T) * T - HW - 0.01
		else:
			target = (floor((target - HW + 0.05) / T) + 1.0) * T + HW + 0.01
		vel.x = 0.0
	pos.x = target


func _move_y(dy: float, phase: bool = false, plats_on: bool = true) -> void:
	if dy >= 0.0:
		var target := pos.y + dy
		var plat_land := false
		if plats_on and drop_t <= 0.0 and not phase:
			var x0 := int(floor((pos.x - HW + 0.5) / T))
			var x1 := int(floor((pos.x + HW - 0.5) / T))
			var ty0 := int(floor((pos.y + 0.01) / T))
			var ty1 := int(floor((target + 0.001) / T))
			for ty in range(ty0, ty1 + 1):
				if ty < 0 or ty >= world.H:
					continue
				for tx in range(x0, x1 + 1):
					if tx >= 0 and tx < world.W and world.plats[ty][tx] >= 0:
						var top: float = ty * T
						if top >= pos.y - 0.01 and top <= target:
							target = min(target, top)
							plat_land = true
		var r := Rect2(pos.x - HW + 0.05, target - BH + 0.05, HW * 2.0 - 0.1, BH - 0.1)
		if _collides(r, phase):
			var impact := vel.y
			target = floor((target - 0.05) / T) * T
			pos.y = target
			vel.y = 0.0
			_landed(impact)
		else:
			pos.y = target
			if plat_land:
				_landed(0.0)
	else:
		var target := pos.y + dy
		var r := Rect2(pos.x - HW + 0.05, target - BH + 0.05, HW * 2.0 - 0.1, BH - 0.1)
		if _collides(r, phase):
			var row := int(floor((target - BH + 0.05) / T))
			target = (row + 1.0) * T + BH + 0.01
			pos.y = target
			vel.y = 0.0
		else:
			pos.y = target


func _landed(impact: float) -> void:
	if not on_ground and impact > 250.0:
		Game.sfx("land", -8.0, 1.0, 0.08)
		world.spawn_fx("dust", pos + Vector2(-facing * 4.0, -2.0), {"life": 0.25})
		if state == "normal":
			land_anim_t = 0.16
	on_ground = true
	air_jumps = 1
	coyote = COYOTE
	drop_t = 0.0
	djump_anim_t = 0.0


func _on_platform_only() -> bool:
	var ty := int(floor((pos.y + 1.0) / T))
	if ty < 0 or ty >= world.H:
		return false
	var any_plat := false
	for tx in [int(floor((pos.x - HW + 0.5) / T)), int(floor((pos.x + HW - 0.5) / T))]:
		if tx >= 0 and tx < world.W and world.plats[ty][tx] >= 0:
			any_plat = true
	return any_plat


# ---------------------------------------------------------------------------
# main tick
# ---------------------------------------------------------------------------
func tick(dt: float) -> void:
	# timers
	invuln = max(0.0, invuln - dt)
	dash_cd = max(0.0, dash_cd - dt)
	drop_t = max(0.0, drop_t - dt)
	jump_buf = max(0.0, jump_buf - dt)
	land_anim_t = max(0.0, land_anim_t - dt)
	djump_anim_t = max(0.0, djump_anim_t - dt)
	last_hurt_t += dt
	for i in 4:
		ab_cd[i] = max(0.0, ab_cd[i] - dt)
	if state != "dead" and state != "rewind":
		Game.S.energy = min(Game.max_energy(), float(Game.S.energy) + 5.0 * Game.energy_regen_mult() * dt)
	match state:
		"dead":
			_tick_dead(dt)
		"respawn":
			_tick_respawn(dt)
		"hurt":
			_tick_hurt(dt)
		"dash":
			_tick_dash(dt)
		"attack":
			_tick_attack(dt)
		"ability":
			_tick_ability(dt)
		"rewind":
			_tick_rewind(dt)
		"phase":
			_tick_phase(dt)
		_:
			_tick_normal(dt)
	_tick_history(dt)
	_sync(dt)


func _tick_normal(dt: float) -> void:
	state_t += dt
	if combo_window > 0.0:
		combo_window -= dt
		if combo_window <= 0.0:
			attack_combo = 0
	var ix := Game.axis_x()
	var max_spd: float = RUN_SPD * Game.speed_mult()
	if Game.just("jump"):
		jump_buf = 0.12

	# ---- jump / drop-through
	if jump_buf > 0.0:
		if on_ground or coyote > 0.0:
			if Game.down("move_down") and _on_platform_only():
				drop_t = 0.22
				pos.y += 3.0
				on_ground = false
				coyote = 0.0
				jump_buf = 0.0
			else:
				vel.y = JUMP_V
				on_ground = false
				coyote = 0.0
				jump_buf = 0.0
				land_anim_t = 0.0
				_set_anim("jump", 0, 4, 10.0, false, true)
				Game.sfx("jump", -4.0, 1.0, 0.05)
				world.spawn_fx("dust", pos + Vector2(0, -1), {"life": 0.25})
		elif air_jumps > 0:
			air_jumps -= 1
			vel.y = DJUMP_V
			jump_buf = 0.0
			_set_anim("double_jump", 0, 6, 14.0, false, true)
			djump_anim_t = 6.0 / 14.0
			Game.sfx("double_jump", -4.0)
			world.spawn_fx("frost", mid(), {"scale": 1.5, "life": 0.3, "fade_out": 0.2})

	# ---- actions
	if Game.just("attack"):
		if combo_window > 0.0 and attack_combo < 2:
			_start_attack(attack_combo + 1)
		else:
			_start_attack(0)
		return
	if Game.just("dash") and dash_cd <= 0.0:
		_start_dash()
		return
	for i in 4:
		if Game.just("ability_%d" % (i + 1)):
			if _start_ability(i):
				return
	if Game.just("potion"):
		if int(Game.S.potions) > 0 and float(Game.S.hp) < Game.max_hp() - 0.5:
			Game.S.potions = int(Game.S.potions) - 1
			Game.S.hp = min(Game.max_hp(), float(Game.S.hp) + Game.max_hp() * 0.45)
			Game.sfx("potion")
			world.spawn_fx("heal", Vector2.ZERO, {"follow": self, "follow_off": Vector2(0, -8)})
			world.on_player_heal()
		elif int(Game.S.potions) <= 0:
			Game.sfx("denied", -8.0)
			world.notify_ability_fail(4, "potion")

	# ---- horizontal movement
	if ix != 0.0:
		facing = 1 if ix > 0.0 else -1
	var accel := 1900.0 if on_ground else 1250.0
	if ix != 0.0:
		vel.x = move_toward(vel.x, ix * max_spd, accel * dt)
	else:
		vel.x = move_toward(vel.x, 0.0, (2200.0 if on_ground else 700.0) * dt)

	# ---- vertical movement
	on_ground = false
	vel.y = min(vel.y + GRAV * dt, MAX_FALL)
	if vel.y < -120.0 and not Game.down("jump"):
		vel.y += 1500.0 * dt
	_move_x(vel.x * dt)
	_move_y(vel.y * dt)
	if not on_ground:
		coyote = max(0.0, coyote - dt)
		if state == "normal" and djump_anim_t <= 0.0:
			if vel.y < -30.0:
				_set_anim("jump", 0, 4, 10.0, false)
			else:
				_set_anim("fall", 0, 4, 10.0, true)
	else:
		safe_pos = pos
		if land_anim_t > 0.0 and abs(vel.x) < 40.0:
			_set_anim("landing", 0, 4, 14.0, false)
		elif abs(vel.x) > 92.0:
			_set_anim("run", 0, 8, 12.0, true)
		elif abs(vel.x) > 8.0:
			_set_anim("walk", 0, 8, 10.0, true)
		else:
			_set_anim("idle", 0, 8, 8.0, true)


func _start_attack(idx: int) -> void:
	var def: Dictionary = ATK_DEFS[idx]
	state = "attack"
	state_t = 0.0
	attack_combo = idx
	attack_hit = false
	combo_queued = false
	attack_hit_ids = {}
	combo_window = 0.0
	land_anim_t = 0.0
	_set_anim(str(def.sheet), int(def.start), int(def.count), float(def.fps), false, true)
	Game.sfx(["swing_1", "swing_2", "swing_3"][idx], -3.0 if idx == 2 else -6.0, 1.0, 0.06)


func _tick_attack(dt: float) -> void:
	state_t += dt
	var def: Dictionary = ATK_DEFS[attack_combo]
	if state_t < 0.12 and on_ground:
		vel.x = facing * 82.0
	else:
		vel.x = move_toward(vel.x, 0.0, 1500.0 * dt)
	on_ground = false
	vel.y = min(vel.y + GRAV * dt, MAX_FALL)
	_move_x(vel.x * dt)
	_move_y(vel.y * dt)
	if not on_ground:
		coyote = max(0.0, coyote - dt)
	if state_t >= float(def.hit) and not attack_hit:
		attack_hit = true
		var hb: Rect2
		if facing > 0:
			hb = Rect2(pos.x + 4.0, pos.y - 32.0, 36.0, 28.0)
		else:
			hb = Rect2(pos.x - 40.0, pos.y - 32.0, 36.0, 28.0)
		var dmg: float = Game.atk() * float(def.mult)
		world.spawn_sword_trail(pos, facing, attack_combo == 2)
		world.player_melee(hb, dmg, facing, self, attack_hit_ids, attack_combo == 2)
	if Game.just("attack") and attack_combo < 2 and state_t > float(def.dur) * 0.4:
		combo_queued = true
	if state_t > float(def.dur) * 0.68:
		if Game.just("dash") and dash_cd <= 0.0:
			_start_dash()
			return
		if Game.just("jump") and (on_ground or air_jumps > 0):
			jump_buf = 0.12
			_end_attack()
			return
	if state_t >= float(def.dur):
		if combo_queued and attack_combo < 2:
			_start_attack(attack_combo + 1)
		else:
			_end_attack()


func _end_attack() -> void:
	state = "normal"
	state_t = 0.0
	combo_window = 0.28 if attack_combo < 2 else 0.0
	if attack_combo >= 2:
		attack_combo = 0


# ---------------------------------------------------------------------------
func _start_dash() -> void:
	var ix := Game.axis_x()
	dash_dir = facing
	if abs(ix) > 0.1:
		dash_dir = 1 if ix > 0.0 else -1
	facing = dash_dir
	state = "dash"
	state_t = 0.0
	combo_window = 0.0
	attack_combo = 0
	dash_cd = DASH_CD * Game.dash_cd_mult()
	invuln = max(invuln, 0.22)
	vel = Vector2.ZERO
	land_anim_t = 0.0
	_set_anim("dash", 0, 4, 14.0, false, true)
	Game.sfx("dash", -3.0)
	world.spawn_fx("frost", mid(), {"vel": Vector2(-dash_dir * 60.0, 0), "life": 0.28, "fade_out": 0.2, "mod": Color(0.8, 0.9, 1.0, 0.8)})


func _tick_dash(dt: float) -> void:
	state_t += dt
	on_ground = false
	_move_x(dash_dir * DASH_SPD * dt)
	vel = Vector2.ZERO
	if world.time > world.next_ghost_t:
		world.next_ghost_t = world.time + 0.035
		world.spawn_fx("shift_phase", mid(), {"scale": 0.8, "life": 0.22, "fade_out": 0.18, "mod": Color(0.6, 0.75, 1.0, 0.35)})
	if state_t >= DASH_TIME:
		state = "normal"
		state_t = 0.0
		vel.x = dash_dir * RUN_SPD * Game.speed_mult() * 0.85


# ---------------------------------------------------------------------------
func _start_ability(idx: int) -> bool:
	var id: String = AB_IDS[idx]
	if not Game.has_ability(id):
		Game.sfx("denied", -8.0)
		world.notify_ability_fail(idx, "locked")
		return false
	if ab_cd[idx] > 0.0:
		Game.sfx("denied", -10.0)
		world.notify_ability_fail(idx, "cooldown")
		return false
	var cost: float = Game.ability_cost(idx)
	if float(Game.S.energy) < cost:
		Game.sfx("denied", -8.0)
		world.notify_ability_fail(idx, "energy")
		return false
	Game.S.energy = float(Game.S.energy) - cost
	ab_cd[idx] = Game.ability_cd(idx)
	ab_cd_max[idx] = ab_cd[idx]
	ab_kind = idx
	ability_fired = false
	combo_window = 0.0
	attack_combo = 0
	land_anim_t = 0.0
	match idx:
		0:
			state = "ability"; state_t = 0.0
			_set_anim("time_freeze", 0, 6, 12.0, false, true)
			Game.sfx("freeze")
		1:
			state = "rewind"; state_t = 0.0
			_begin_rewind()
		2:
			state = "ability"; state_t = 0.0
			_set_anim("time_break", 0, 6, 12.0, false, true)
			Game.sfx("break")
		3:
			state = "phase"; state_t = 0.0
			_begin_phase()
	return true


func _tick_ability(dt: float) -> void:
	state_t += dt
	on_ground = false
	vel.x = move_toward(vel.x, 0.0, 1600.0 * dt)
	vel.y = min(vel.y + GRAV * dt, MAX_FALL)
	_move_x(vel.x * dt)
	_move_y(vel.y * dt)
	if ab_kind == 0 and not ability_fired and state_t >= 0.16:
		ability_fired = true
		world.freeze_pulse(center(), 160.0, self)
	elif ab_kind == 2 and not ability_fired and state_t >= 0.20:
		ability_fired = true
		world.break_shockwave(center(), 92.0, self)
	if state_t >= 0.30:
		state = "normal"
		state_t = 0.0


func _begin_rewind() -> void:
	rewind_from = pos
	rewind_to = pos
	rewind_from_hp = float(Game.S.hp)
	rewind_hp = rewind_from_hp
	rewind_t = 0.0
	history.sort_custom(func(a, b): return a.t < b.t)
	if history.size() > 0:
		rewind_to = history[0].p
		rewind_hp = max(rewind_from_hp, float(history[0].hp))
	invuln = max(invuln, 0.75)
	_set_anim("time_rewind", 0, 6, 12.0, false, true)
	Game.sfx("rewind")
	world.spawn_fx("rewind_ring", rewind_to + Vector2(0, -16.0), {"scale": 3.0})
	world.rewind_pulse(pos, 140.0)
	world.rewind_pulse(rewind_to, 140.0)


func _tick_rewind(dt: float) -> void:
	state_t += dt
	rewind_t += dt
	var k := clampf(rewind_t / REWIND_TIME, 0.0, 1.0)
	pos = rewind_from.lerp(rewind_to, k)
	Game.S.hp = clampf(lerpf(rewind_from_hp, rewind_hp, k), 1.0, Game.max_hp())
	if int(state_t * 60.0) % 4 == 0:
		world.spawn_fx("shift_phase", mid(), {"scale": 0.8, "life": 0.28, "fade_out": 0.2, "mod": Color(0.75, 0.55, 1.0, 0.45)})
	if k >= 1.0:
		pos = rewind_to
		Game.S.hp = clampf(rewind_hp, 1.0, Game.max_hp())
		history.clear()
		vel = Vector2.ZERO
		state = "normal"
		state_t = 0.0


func _begin_phase() -> void:
	var ix := Game.axis_x()
	var iy := Game.axis_y()
	var d := Vector2(ix, iy)
	if d == Vector2.ZERO:
		d = Vector2(facing, 0.0)
	d = d.normalized()
	phase_dir = d
	if d.x > 0.1:
		facing = 1
	elif d.x < -0.1:
		facing = -1
	phase_hit_ids = {}
	invuln = max(invuln, 0.75)
	vel = Vector2.ZERO
	on_ground = false
	_set_anim("time_shift", 0, 6, 12.0, false, true)
	Game.sfx("shift")
	world.spawn_fx("shift_phase", mid(), {"scale": 1.0, "fade_out": 0.25})


func _tick_phase(dt: float) -> void:
	state_t += dt
	_move_x(phase_dir.x * PHASE_SPD * dt, true)
	if abs(phase_dir.y) > 0.01:
		_move_y(phase_dir.y * PHASE_SPD * dt, true, false)
	if int(state_t * 60.0) % 3 == 0:
		world.spawn_fx("shift_phase", mid(), {"scale": 0.9, "life": 0.26, "fade_out": 0.2, "mod": Color(0.6, 0.85, 1.0, 0.42)})
	world.phase_touch(self, phase_hit_ids)
	if state_t >= PHASE_TIME:
		state = "normal"
		state_t = 0.0
		vel = phase_dir * RUN_SPD * 0.9
		phase_hit_ids = {}


# ---------------------------------------------------------------------------
func take_damage(amount: float, from_x: float, opts: Dictionary = {}) -> bool:
	if state == "dead" or state == "respawn":
		return false
	if invuln > 0.0 or state == "rewind" or state == "phase":
		return false
	if world.god_mode:
		return false
	var dmg: float = amount * Game.dmg_taken_mult()
	if bool(opts.get("raw", false)):
		dmg = amount
	dmg = max(1.0, round(dmg))
	Game.S.hp = max(0.0, float(Game.S.hp) - dmg)
	last_hurt_t = 0.0
	world.on_player_hurt(dmg, not bool(opts.get("pit", false)))
	if float(Game.S.hp) <= 0.0:
		_die()
		return true
	invuln = max(invuln, 1.0)
	state = "hurt"
	state_t = 0.0
	var kb: float = float(opts.get("knock", 1.0))
	var dir: float = sign(pos.x - from_x)
	if dir == 0.0:
		dir = -float(facing)
	vel = Vector2(dir * 150.0 * kb, -150.0 if not bool(opts.get("no_lift", false)) else 0.0)
	combo_window = 0.0
	attack_combo = 0
	_set_anim("damage", 0, 3, 12.0, false, true)
	Game.sfx("hurt", -2.0)
	return true


func _tick_hurt(dt: float) -> void:
	state_t += dt
	on_ground = false
	vel.x = move_toward(vel.x, 0.0, 520.0 * dt)
	vel.y = min(vel.y + GRAV * dt, MAX_FALL)
	_move_x(vel.x * dt)
	_move_y(vel.y * dt)
	if state_t >= 0.22:
		state = "normal"
		state_t = 0.0


func _die() -> void:
	state = "dead"
	state_t = 0.0
	Game.S.hp = 0.0
	vel = Vector2(-facing * 50.0, -130.0)
	_set_anim("death", 0, 8, 10.0, false, true)
	Game.sfx("death")
	world.on_player_died()


func _tick_dead(dt: float) -> void:
	state_t += dt
	vel.x = move_toward(vel.x, 0.0, 300.0 * dt)
	vel.y = min(vel.y + GRAV * dt, MAX_FALL)
	_move_x(vel.x * dt)
	_move_y(vel.y * dt)


func revive_at(p: Vector2, play_anim: bool = true) -> void:
	pos = p
	position = p
	vel = Vector2.ZERO
	history.clear()
	hist_t = 0.0
	invuln = 1.8
	sprite.modulate = Color.WHITE
	combo_window = 0.0
	attack_combo = 0
	ab_kind = -1
	drop_t = 0.0
	coyote = 0.0
	jump_buf = 0.0
	djump_anim_t = 0.0
	land_anim_t = 0.0
	on_ground = false
	air_jumps = 1
	safe_pos = p
	phase_hit_ids = {}
	world.next_ghost_t = 0.0
	if play_anim:
		state = "respawn"
		state_t = 0.0
		_set_anim("respawn", 0, 9, 10.0, false, true)
	else:
		state = "normal"
		state_t = 0.0


func _tick_respawn(dt: float) -> void:
	state_t += dt
	on_ground = false
	vel.x = 0.0
	vel.y = min(vel.y + GRAV * dt, MAX_FALL)
	_move_y(vel.y * dt)
	if state_t >= 0.9:
		state = "normal"
		state_t = 0.0


func pit_fall() -> void:
	pos = safe_pos
	position = pos
	vel = Vector2.ZERO
	history.clear()
	invuln = 1.2
	if state == "dead":
		return
	if world.god_mode:
		return
	Game.S.hp = max(1.0, float(Game.S.hp) - 15.0)
	last_hurt_t = 0.0
	world.on_player_hurt(15.0, false)
	state = "hurt"
	state_t = 0.0
	invuln = 1.2
	_set_anim("damage", 0, 3, 12.0, false, true)
	Game.sfx("hurt", -4.0)
	world.hud.toast("The void bites. -15 HP")


func rest_full() -> void:
	Game.S.hp = Game.max_hp()
	Game.S.energy = Game.max_energy()
	Game.S.potions = int(Game.S.max_potions)


# ---------------------------------------------------------------------------
func _tick_history(dt: float) -> void:
	if state in ["dead", "respawn", "rewind"]:
		return
	hist_t += dt
	if hist_t >= HIST_DT:
		hist_t -= HIST_DT
		history.append({"t": world.time, "p": pos, "hp": float(Game.S.hp)})
		while history.size() > HIST_MAX:
			history.remove_at(0)


func _sync(dt: float) -> void:
	position = pos
	sprite.flip_h = facing < 0
	if state == "phase":
		sprite.modulate = Color(0.5, 0.88, 1.0, 0.62)
	elif state == "rewind":
		sprite.modulate = Color(0.82, 0.66, 1.0, 0.78 + 0.22 * sin(state_t * 42.0))
	elif invuln > 0.0 and state != "respawn":
		sprite.modulate = Color.WHITE if (int(invuln * 26.0) % 2 == 0) else Color(1.0, 0.62, 0.62, 0.55)
	else:
		sprite.modulate = Color.WHITE
	_advance_anim(dt)
