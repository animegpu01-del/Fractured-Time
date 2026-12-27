extends Node2D
## Enemy actor. `pos` = feet / bottom-centre in room pixels. Driven by World.step().
## Sheet: 8 cols x 2 rows of 48x48 frames (row-major): idle 0-1, move 2-5, attack 6-8, damage 9, death 10-12.

const KINDS := {
	"hollow_squire": {"ai": "walker", "hp": 26, "dmg": 8, "spd": 40, "hw": 11, "h": 30, "aggro": 120, "range": 30, "cd": 1.0},
	"grave_moth": {"ai": "flyer_bomber", "hp": 22, "dmg": 9, "spd": 52, "hw": 11, "h": 24, "aggro": 130, "range": 30, "cd": 0.0},
	"bone_archer": {"ai": "shooter", "hp": 24, "dmg": 8, "spd": 0, "hw": 11, "h": 30, "aggro": 210, "range": 200, "cd": 2.2},
	"thorn_crawler": {"ai": "walker", "hp": 30, "dmg": 9, "spd": 55, "hw": 12, "h": 26, "aggro": 130, "range": 30, "cd": 0.95},
	"spore_wisp": {"ai": "flyer_bomber", "hp": 26, "dmg": 10, "spd": 58, "hw": 11, "h": 24, "aggro": 140, "range": 30, "cd": 0.0},
	"root_sentinel": {"ai": "heavy", "hp": 60, "dmg": 12, "spd": 28, "hw": 16, "h": 42, "aggro": 160, "range": 46, "cd": 1.3},
	"magma_hound": {"ai": "charger", "hp": 36, "dmg": 11, "spd": 52, "hw": 13, "h": 28, "aggro": 175, "range": 40, "cd": 0.9},
	"ash_wraith": {"ai": "flyer_dive", "hp": 30, "dmg": 11, "spd": 64, "hw": 11, "h": 28, "aggro": 140, "range": 30, "cd": 1.2},
	"forge_golem": {"ai": "heavy", "hp": 70, "dmg": 14, "spd": 24, "hw": 17, "h": 44, "aggro": 160, "range": 48, "cd": 1.4},
	"ice_shardling": {"ai": "walker", "hp": 38, "dmg": 11, "spd": 44, "hw": 12, "h": 30, "aggro": 130, "range": 30, "cd": 0.95},
	"frost_bat": {"ai": "flyer_dive", "hp": 32, "dmg": 11, "spd": 66, "hw": 11, "h": 24, "aggro": 145, "range": 30, "cd": 1.1},
	"glacial_knight": {"ai": "heavy", "hp": 80, "dmg": 14, "spd": 30, "hw": 16, "h": 42, "aggro": 160, "range": 46, "cd": 1.25},
	"drowned_thrall": {"ai": "walker", "hp": 46, "dmg": 12, "spd": 40, "hw": 11, "h": 30, "aggro": 130, "range": 30, "cd": 0.95},
	"abyss_jelly": {"ai": "flyer_bomber", "hp": 36, "dmg": 12, "spd": 46, "hw": 11, "h": 26, "aggro": 140, "range": 30, "cd": 0.0},
	"tide_priest": {"ai": "shooter_flyer", "hp": 40, "dmg": 12, "spd": 34, "hw": 12, "h": 34, "aggro": 230, "range": 210, "cd": 2.4},
	"rift_stalker": {"ai": "charger", "hp": 50, "dmg": 14, "spd": 60, "hw": 12, "h": 28, "aggro": 180, "range": 40, "cd": 0.85},
	"chrono_wisp": {"ai": "shooter_flyer", "hp": 42, "dmg": 14, "spd": 44, "hw": 11, "h": 26, "aggro": 240, "range": 220, "cd": 2.2},
	"shard_colossus": {"ai": "heavy", "hp": 100, "dmg": 16, "spd": 26, "hw": 17, "h": 44, "aggro": 165, "range": 48, "cd": 1.3},
	"hour_revenant": {"ai": "walker", "hp": 62, "dmg": 15, "spd": 48, "hw": 11, "h": 30, "aggro": 135, "range": 30, "cd": 0.9},
	"pendulum_eye": {"ai": "shooter_flyer", "hp": 46, "dmg": 15, "spd": 40, "hw": 11, "h": 26, "aggro": 250, "range": 230, "cd": 2.1},
	"void_inquisitor": {"ai": "charger", "hp": 64, "dmg": 17, "spd": 58, "hw": 12, "h": 30, "aggro": 190, "range": 40, "cd": 0.8},
}
const ANIM_RANGES := {"idle": [0, 2, true], "move": [2, 4, true], "attack": [6, 3, false], "damage": [9, 1, false], "death": [10, 3, false]}

var world = null
var eid := ""
var kind := ""
var cfg: Dictionary = {}
var pos := Vector2.ZERO
var home_x := 0.0
var home_y := 0.0
var l := 0.0
var rr := 0.0
var fly := false
var facing := -1
var spd := 40.0
var dmg := 8.0
var hp := 26.0
var max_hp := 26.0
var region_idx := 0
var hw := 11.0
var bh := 30.0

var mode := "idle"
var mode_t := 0.0
var cd := 0.0
var frozen := 0.0
var stun := 0.0
var flash := 0.0
var dead := false
var death_t := 0.0
var remove := false
var dead_silent := false
var t := 0.0
var phase_off := 0.0
var attack_done := false
var charge_hit := false
var dive_hit := false
var dive_vel := Vector2.ZERO
var target_pos := Vector2.ZERO
var tele_y := 0.0
var knock_vx := 0.0
var mode_t_hurt := 0.0
var patrol_sign := 1

var sprite: Sprite2D
var anim := "idle"
var anim_t := 0.0


func setup(w, ent: Dictionary, p_region_idx: int) -> void:
	world = w
	eid = str(ent.get("id", "enemy"))
	kind = str(ent.get("kind", "hollow_squire"))
	cfg = KINDS.get(kind, KINDS["hollow_squire"])
	region_idx = p_region_idx
	pos = Vector2(float(ent.x), float(ent.y))
	position = pos
	home_x = pos.x
	home_y = pos.y
	l = float(ent.get("l", max(24.0, pos.x - 90.0)))
	rr = float(ent.get("rr", min(616.0, pos.x + 90.0)))
	fly = str(cfg.ai) in ["flyer_bomber", "shooter_flyer", "flyer_dive"]
	facing = -1
	patrol_sign = 1 if randf() > 0.5 else -1
	spd = float(cfg.spd)
	dmg = float(cfg.dmg) + float(region_idx)
	max_hp = round(float(cfg.hp) * (1.0 + 0.35 * float(region_idx)))
	hp = max_hp
	hw = float(cfg.hw)
	bh = float(cfg.h)
	phase_off = randf() * TAU
	cd = randf_range(0.3, 1.0)
	t = randf() * 3.0
	sprite = Sprite2D.new()
	sprite.texture = Game.tex("enemies/" + kind)
	sprite.hframes = 8
	sprite.vframes = 2
	sprite.centered = false
	sprite.position = Vector2(-24, -48)
	add_child(sprite)
	z_index = 2
	_set_anim("idle")


func _set_anim(a: String) -> void:
	if anim == a:
		return
	anim = a
	anim_t = 0.0


func _advance(dt: float) -> void:
	anim_t += dt
	var r: Array = ANIM_RANGES[anim]
	var k := int(anim_t * 8.0)
	if bool(r[2]):
		k = k % int(r[1])
	else:
		k = min(k, int(r[1]) - 1)
	sprite.frame = int(r[0]) + k


func is_alive() -> bool:
	return not dead


func body_center() -> Vector2:
	return pos + Vector2(0, -bh * 0.5)


func hit_rect() -> Rect2:
	return Rect2(pos.x - hw, pos.y - bh, hw * 2.0, bh)


func contact_rect() -> Rect2:
	if fly:
		return Rect2(pos.x - hw - 2.0, pos.y - bh - 8.0, hw * 2.0 + 4.0, bh + 6.0)
	return Rect2(pos.x - hw - 2.0, pos.y - bh - 2.0, hw * 2.0 + 4.0, bh + 4.0)


# ---------------------------------------------------------------------------
func take_damage(amount: float, dir: float, _opts: Dictionary = {}) -> float:
	if dead:
		return 0.0
	var was_frozen := frozen > 0.0
	if was_frozen:
		amount *= 1.25
	amount = max(1.0, round(amount))
	hp -= amount
	flash = 0.12
	if not fly and not was_frozen:
		knock_vx = dir * (36.0 if str(cfg.ai) == "heavy" else 120.0)
	if hp <= 0.0:
		_die(false)
	elif not was_frozen and stun <= 0.0:
		mode = "hurt"
		mode_t = 0.0
		_set_anim("damage")
	return amount


func apply_freeze(sec: float) -> bool:
	if dead:
		return false
	frozen = max(frozen, sec)
	mode = "idle"
	mode_t = 0.0
	return true


func apply_stun(sec: float) -> void:
	if dead:
		return
	stun = max(stun, sec)


func shatter() -> void:
	if dead:
		return
	if frozen > 0.0:
		world.spawn_fx("freeze_burst", body_center(), {"scale": 1.2})
		world.spawn_fx("frost", body_center(), {"scale": 2.0, "life": 0.4, "fade_out": 0.25})
	_die(false)


func _die(silent: bool) -> void:
	if dead:
		return
	dead = true
	dead_silent = silent
	death_t = 0.0
	hp = 0.0
	_set_anim("death")
	anim_t = 0.0
	world.on_enemy_killed(self, silent)


# ---------------------------------------------------------------------------
func tick(dt: float) -> void:
	t += dt
	if dead:
		death_t += dt
		_advance(dt)
		pos.x += knock_vx * dt
		knock_vx = move_toward(knock_vx, 0.0, 420.0 * dt)
		position = pos
		if dead_silent:
			visible = false
		else:
			sprite.modulate = Color(1, 1, 1, clampf(1.0 - (death_t - 0.28) / 0.16, 0.0, 1.0))
		if death_t >= 0.44:
			remove = true
		return
	if flash > 0.0:
		flash -= dt
	if frozen > 0.0:
		frozen -= dt
		sprite.modulate = Color(0.55, 0.82, 1.0, 1.0) if int(frozen * 9.0) % 2 == 0 else Color(0.74, 0.9, 1.0, 1.0)
		position = pos
		return
	if stun > 0.0:
		stun -= dt
		sprite.modulate = Color(1.8, 1.8, 1.8) if int(stun * 16.0) % 2 == 0 else Color.WHITE
		_set_anim("idle")
		_advance(dt)
		position = pos
		return
	sprite.modulate = Color(2.4, 2.4, 2.4) if flash > 0.0 else Color.WHITE
	_ai(dt)
	_advance(dt)
	position = pos


func _ledge_ahead(dir: int) -> bool:
	var fx: float = pos.x + float(dir) * (hw + 4.0)
	return not world.point_solid(fx, pos.y + 3.0)


func _ai(dt: float) -> void:
	if mode == "hurt":
		mode_t += dt
		_knock(dt)
		_set_anim("damage")
		if mode_t >= 0.18:
			mode = "idle"
			mode_t = 0.0
		return
	cd = max(0.0, cd - dt)
	var pl = world.player
	var p_alive: bool = pl != null and pl.is_alive()
	var pc := Vector2.ZERO
	var dx := 9999.0
	var dy := 9999.0
	if pl != null:
		pc = pl.center()
		dx = pl.pos.x - pos.x
		dy = pl.pos.y - pos.y
	match str(cfg.ai):
		"walker", "heavy":
			_ai_walker(dt, pl, p_alive, dx, dy)
		"charger":
			_ai_charger(dt, pl, p_alive, dx, dy)
		"flyer_bomber":
			_ai_bomber(dt, pl, pc, p_alive, dx, dy)
		"shooter", "shooter_flyer":
			_ai_shooter(dt, pl, p_alive, dx, dy)
		"flyer_dive":
			_ai_dive(dt, pl, pc, p_alive, dx, dy)


func _knock(dt: float) -> void:
	if fly or abs(knock_vx) < 1.0:
		return
	var nx: float = clampf(pos.x + knock_vx * dt, l + hw, rr - hw)
	# never get pushed off a ledge
	if world.point_solid(nx, pos.y + 3.0):
		pos.x = nx
	knock_vx = move_toward(knock_vx, 0.0, 520.0 * dt)


# --------------------------------------------------------------------------- walker / heavy
func _ai_walker(dt: float, pl, p_alive: bool, dx: float, dy: float) -> void:
	var aggro := float(cfg.aggro)
	var reach := float(cfg.range)
	if mode == "attack":
		mode_t += dt
		_set_anim("attack")
		if not attack_done and mode_t >= 0.19:
			attack_done = true
			var rr2 := reach + 12.0
			var ax: float = pos.x - 4.0 if facing > 0 else pos.x - rr2 + 4.0
			var ar := Rect2(ax, pos.y - bh - 2.0, rr2, bh + 6.0)
			if pl != null and p_alive and ar.intersects(pl.hurt_rect()):
				pl.take_damage(dmg, pos.x)
			world.spawn_fx("hit_spark", Vector2(pos.x + facing * (reach * 0.6), pos.y - bh * 0.5), {"mod": Color(1.0, 0.75, 0.5, 0.9)})
		if mode_t >= 0.38:
			mode = "idle"
			mode_t = 0.0
			cd = float(cfg.cd)
		return
	_knock(dt)
	if p_alive and abs(dx) < aggro and abs(dy) < 50.0:
		facing = 1 if dx > 0.0 else -1
		if abs(dx) < reach and cd <= 0.0:
			mode = "attack"
			mode_t = 0.0
			attack_done = false
			_set_anim("attack")
			if str(cfg.ai) == "heavy":
				Game.sfx("swing_3", -10.0, 0.65)
			return
		if abs(dx) > reach * 0.72:
			var mul := 1.45 if str(cfg.ai) == "walker" else 1.1
			var step: float = float(facing) * spd * mul * dt
			var nx: float = pos.x + step
			if nx > l + hw and nx < rr - hw and not _ledge_ahead(facing):
				pos.x = nx
			_set_anim("move")
		else:
			_set_anim("idle")
	else:
		# patrol slowly
		if abs(knock_vx) < 5.0:
			var nx: float = pos.x + float(facing) * spd * 0.55 * dt
			if nx < l + hw or nx > rr - hw or _ledge_ahead(facing):
				facing = -facing
			else:
				pos.x = nx
		_set_anim("move")


# --------------------------------------------------------------------------- charger
func _ai_charger(dt: float, pl, p_alive: bool, dx: float, dy: float) -> void:
	var aggro := float(cfg.aggro)
	match mode:
		"wind":
			mode_t += dt
			_set_anim("attack")
			if mode_t < 0.32 and p_alive:
				facing = 1 if dx > 0.0 else -1
			if int(mode_t * 60.0) % 3 == 0:
				world.spawn_particle("embers", pos + Vector2(-facing * 10.0, -6.0), Vector2(-facing * 30.0, -20.0))
			if mode_t >= 0.5:
				mode = "charge"
				mode_t = 0.0
				charge_hit = false
				Game.sfx("dash", -6.0, 0.6)
		"charge":
			mode_t += dt
			_set_anim("move")
			var nx: float = pos.x + float(facing) * spd * 3.2 * dt
			var blocked := nx < l + hw or nx > rr - hw or _ledge_ahead(facing)
			if not blocked:
				pos.x = nx
			if pl != null and p_alive and not charge_hit and contact_rect().intersects(pl.hurt_rect()):
				if pl.take_damage(dmg, pos.x - float(facing) * 10.0, {"knock": 1.4}):
					charge_hit = true
			if blocked or mode_t >= 0.6:
				mode = "recover"
				mode_t = 0.0
				cd = float(cfg.cd)
				knock_vx = 0.0
		"recover":
			mode_t += dt
			_set_anim("idle")
			if mode_t >= 0.45:
				mode = "patrol"
				mode_t = 0.0
		_:
			_knock(dt)
			if p_alive and abs(dx) < aggro and abs(dy) < 50.0 and cd <= 0.0:
				facing = 1 if dx > 0.0 else -1
				mode = "wind"
				mode_t = 0.0
				charge_hit = false
				_set_anim("attack")
				return
			if abs(knock_vx) < 5.0:
				var nx: float = pos.x + float(facing) * spd * 0.6 * dt
				if nx < l + hw or nx > rr - hw or _ledge_ahead(facing):
					facing = -facing
				else:
					pos.x = nx
			_set_anim("move")


# --------------------------------------------------------------------------- flyer bomber
func _ai_bomber(dt: float, pl, pc: Vector2, p_alive: bool, dx: float, dy: float) -> void:
	var bc: Vector2 = pos + Vector2(0, -12.0)
	if mode == "fuse":
		mode_t += dt
		_set_anim("attack")
		if mode_t >= 0.55:
			world.spawn_fx("temporal_explosion", bc, {"scale": 1.6, "mod": Color(1.0, 0.62, 0.4, 1.0)})
			world.spawn_fx("boss_nova", bc, {"scale": 0.8, "mod": Color(1.0, 0.62, 0.3, 0.9)})
			Game.sfx("break", -8.0, 1.35)
			world.shake = max(world.shake, 2.5)
			if pl != null and p_alive and bc.distance_to(pc) < 46.0:
				pl.take_damage(dmg, pos.x, {"knock": 1.1})
			_die(true)
		return
	var aggro := float(cfg.aggro) * 1.25
	if pl != null and p_alive and abs(dx) < aggro and abs(dy) < 150.0:
		facing = 1 if dx > 0.0 else -1
		var to_pc: Vector2 = pc - bc
		if to_pc.length() < 30.0 and cd <= 0.0:
			mode = "fuse"
			mode_t = 0.0
			_set_anim("attack")
			return
		if to_pc.length() >= 1.0:
			var sp: float = spd * (1.0 + 0.2 * mode_t)
			pos += to_pc.normalized() * sp * dt
		_set_anim("move")
	else:
		if mode_t > 60.0:
			mode_t = 0.0
		var hx: float = clampf(home_x + sin(t * 0.8 + phase_off) * 26.0, l + 18.0, rr - 18.0)
		pos.x = move_toward(pos.x, hx, spd * 0.6 * dt)
		pos.y = move_toward(pos.y, home_y - 16.0 + sin(t * 2.2 + phase_off) * 5.0, spd * 0.6 * dt)
		_set_anim("move")
	pos.x = clampf(pos.x, max(l + 14.0, 20.0), min(rr - 14.0, 620.0))
	pos.y = clampf(pos.y, 34.0, 292.0)


# --------------------------------------------------------------------------- shooters
func _ai_shooter(dt: float, pl, p_alive: bool, dx: float, dy: float) -> void:
	if mode == "attack":
		mode_t += dt
		_set_anim("attack")
		if not attack_done and mode_t >= 0.20:
			attack_done = true
			_fire_at_player(pl, 148.0)
		if mode_t >= 0.42:
			mode = "idle"
			mode_t = 0.0
		return
	if str(cfg.ai) == "shooter_flyer":
		if pl != null and p_alive:
			facing = 1 if dx > 0.0 else -1
			var dirx := 0.0
			if abs(dx) < 118.0:
				dirx = -sign(dx)
			elif abs(dx) > 165.0 and abs(dx) < 320.0:
				dirx = sign(dx)
			pos.x = clampf(pos.x + dirx * spd * dt, l + 16.0, rr - 16.0)
			pos.y = home_y - 22.0 + sin(t * 2.0 + phase_off) * 5.0
		_set_anim("move")
	else:
		if pl != null:
			facing = 1 if dx > 0.0 else -1
		_set_anim("idle")
	if pl != null and p_alive and abs(dx) < float(cfg.range) and abs(dy) < 130.0 and cd <= 0.0:
		mode = "attack"
		mode_t = 0.0
		attack_done = false
		cd = float(cfg.cd)
		_set_anim("attack")


func _fire_at_player(pl, speed: float) -> void:
	if pl == null:
		return
	var from: Vector2 = pos + Vector2(float(facing) * 10.0, -24.0 if not fly else -14.0)
	var dir: Vector2 = (pl.center() - from)
	if dir.length() < 1.0:
		dir = Vector2(float(facing), 0)
	dir = dir.normalized()
	var col := Color(1.0, 0.72, 0.35)
	match region_idx:
		3: col = Color(0.55, 0.85, 1.0)
		4: col = Color(0.4, 0.95, 0.9)
		5: col = Color(0.82, 0.55, 1.0)
		6: col = Color(1.0, 0.85, 0.45)
	world.spawn_projectile(from, dir * speed, dmg, "enemy", {"color": col, "scale": 1.5, "radius": 6.0})
	Game.sfx("boss_projectile", -13.0, 1.35)
	world.spawn_fx("motes", from, {"scale": 1.2, "life": 0.25, "fade_out": 0.2, "mod": col})


# --------------------------------------------------------------------------- flyer dive
func _ai_dive(dt: float, pl, pc: Vector2, p_alive: bool, dx: float, dy: float) -> void:
	var hx: float = clampf(home_x, l + 16.0, rr - 16.0)
	match mode:
		"tele":
			mode_t += dt
			_set_anim("attack")
			pos.y = tele_y + sin(t * 44.0) * 1.5
			pos.x = clampf(home_x + sin((t - mode_t) * 0.9 + phase_off) * 46.0, l + 16.0, rr - 16.0)
			if mode_t >= 0.45:
				mode = "dive"
				mode_t = 0.0
				dive_hit = false
				var from: Vector2 = pos + Vector2(0, -12.0)
				dive_vel = (target_pos - from).normalized() * 265.0
				Game.sfx("dash", -8.0, 1.45)
		"dive":
			mode_t += dt
			_set_anim("move")
			pos += dive_vel * dt
			pos.x = clampf(pos.x, 22.0, 618.0)
			pos.y = clampf(pos.y, 34.0, 300.0)
			if pl != null and p_alive and not dive_hit and contact_rect().intersects(pl.hurt_rect()):
				if pl.take_damage(dmg, pos.x - dive_vel.x * 0.1, {"knock": 1.1}):
					dive_hit = true
			if mode_t > 0.1 and (world.point_solid(pos.x, pos.y + 6.0) or world.rect_solid(Rect2(pos.x - 4.0, pos.y - 24.0, 8.0, 10.0))) or mode_t >= 0.5:
				mode = "return"
				mode_t = 0.0
				cd = float(cfg.cd)
				world.spawn_fx("dust", pos + Vector2(0, -6.0), {"life": 0.3})
		"return":
			mode_t += dt
			_set_anim("move")
			var dest := Vector2(hx, home_y - 22.0)
			pos = pos.move_toward(dest, 130.0 * dt)
			if pos.distance_to(dest) < 5.0 or mode_t > 1.6:
				mode = "hover"
				mode_t = 0.0
		_:
			pos.x = clampf(home_x + sin(t * 0.9 + phase_off) * 46.0, l + 16.0, rr - 16.0)
			pos.y = home_y - 22.0 + sin(t * 2.4 + phase_off) * 5.0
			_set_anim("move")
			if pl != null and p_alive and abs(dx) < float(cfg.aggro) and abs(dy) < 130.0 and cd <= 0.0:
				mode = "tele"
				mode_t = 0.0
				tele_y = pos.y
				target_pos = pc + Vector2(0, 8.0 * 0.0)
				facing = 1 if dx > 0.0 else -1
				_set_anim("attack")
