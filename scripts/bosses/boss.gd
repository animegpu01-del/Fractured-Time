extends Node2D
## Boss actor. 144x144 frames, 6x6 sheet: idle 0-3, move 4-7, attack 8-13, special 14-19,
## damage 20-21, phase 22-27, defeat 28-35.

const AI := {
	"hollow_king": {"melee": 78.0, "melee_dmg": 16.0, "a2": "dash", "a3": "fan3", "hw": 26.0, "h": 92.0, "spd": 46.0, "dash_spd": 330.0, "col": Color(0.86, 0.68, 1.0)},
	"root_mother": {"melee": 82.0, "melee_dmg": 16.0, "a2": "spikes4", "a3": "radial8", "hw": 32.0, "h": 98.0, "spd": 34.0, "dash_spd": 0.0, "col": Color(0.66, 0.96, 0.42)},
	"iron_devourer": {"melee": 90.0, "melee_dmg": 18.0, "a2": "fan5", "a3": "spikes5", "hw": 33.0, "h": 96.0, "spd": 38.0, "dash_spd": 0.0, "col": Color(1.0, 0.58, 0.22)},
	"frost_widow": {"melee": 76.0, "melee_dmg": 17.0, "a2": "fan5", "a3": "rain", "hw": 24.0, "h": 96.0, "spd": 52.0, "dash_spd": 0.0, "col": Color(0.62, 0.88, 1.0)},
	"abyssal_saint": {"melee": 84.0, "melee_dmg": 18.0, "a2": "vortex", "a3": "radial10x2", "hw": 26.0, "h": 100.0, "spd": 40.0, "dash_spd": 0.0, "col": Color(0.48, 0.96, 0.92)},
	"timeless_one": {"melee": 84.0, "melee_dmg": 19.0, "a2": "nova2", "a3": "rain", "hw": 24.0, "h": 100.0, "spd": 54.0, "dash_spd": 0.0, "col": Color(0.84, 0.58, 1.0)},
	"eternal_king": {"melee": 94.0, "melee_dmg": 22.0, "a2": "nova2", "a3": "radial12", "hw": 28.0, "h": 104.0, "spd": 48.0, "dash_spd": 0.0, "col": Color(1.0, 0.84, 0.42)},
}
const ATK_DUR := {"melee": 0.62, "dash": 0.72, "fan3": 0.7, "fan5": 0.7, "radial8": 0.72, "radial10x2": 0.74, "radial12": 0.76, "rain": 0.86, "spikes4": 0.92, "spikes5": 0.95, "vortex": 1.25, "nova2": 0.86}
const ANIM_RANGES := {
	"idle": [0, 4, true, 8.0], "move": [4, 4, true, 8.0], "attack": [8, 6, false, 10.0],
	"special": [14, 6, false, 9.5], "damage": [20, 2, false, 8.0], "phase": [22, 6, false, 8.0],
	"defeat": [28, 8, false, 9.0],
}

var world = null
var boss_key := ""
var info: Dictionary = {}
var cfg: Dictionary = {}
var pos := Vector2.ZERO
var floor_y := 304.0
var facing := -1
var hp := 420.0
var max_hp := 420.0
var phase := 1
var region_idx := 0
var state := "dormant"    # dormant, intro, idle, attack, phase, defeat
var state_t := 0.0
var active := false
var dead := false
var invuln := false
var cd := 0.8
var p2_mult := 1.0
var atk := ""
var attack_order := -1
var pending: Array = []
var dashing := false
var dash_dir := 1
var dash_hit := false
var vortex := false
var burst_xs: Array = []
var frozen := 0.0
var freeze_uses := 0
var stagger := 0.0
var flash := 0.0
var phase_fx_done := false
var t := 0.0
var rng := RandomNumberGenerator.new()
var _nova_offset := 0.0

var sprite: Sprite2D
var anim := "idle"
var anim_t := 0.0
var anim_loop := true
var anim_fps := 8.0


func setup(w, ent: Dictionary, key: String) -> void:
	world = w
	boss_key = key
	info = Game.meta.bosses.get(key, {})
	cfg = AI.get(key, AI["hollow_king"])
	region_idx = Game.REGION_ORDER.find(str(info.get("region", "forgotten")))
	if region_idx < 0:
		region_idx = 0
	pos = Vector2(float(ent.x), float(ent.y))
	floor_y = pos.y
	position = pos
	max_hp = float(info.get("hp", 420))
	hp = max_hp
	facing = -1
	rng.randomize()
	sprite = Sprite2D.new()
	sprite.texture = Game.tex("bosses/" + key)
	sprite.hframes = 6
	sprite.vframes = 6
	sprite.centered = false
	sprite.position = Vector2(-72, -144)
	add_child(sprite)
	z_index = 4
	_set_anim("idle")


func _set_anim(a: String, force: bool = false) -> void:
	if anim == a and not force:
		return
	anim = a
	anim_t = 0.0
	var r: Array = ANIM_RANGES[a]
	anim_loop = bool(r[2])
	anim_fps = float(r[3])


func _advance(dt: float) -> void:
	anim_t += dt
	var r: Array = ANIM_RANGES[anim]
	var k := int(anim_t * anim_fps)
	if anim_loop:
		k = k % int(r[1])
	else:
		k = min(k, int(r[1]) - 1)
	sprite.frame = int(r[0]) + k


func mid() -> Vector2:
	return pos + Vector2(0, -float(cfg.h) * 0.5)


func hit_width() -> float:
	return float(cfg.hw)


func hit_height() -> float:
	return float(cfg.h)


func hit_rect() -> Rect2:
	return Rect2(pos.x - hit_width(), pos.y - hit_height(), hit_width() * 2.0, hit_height())


func is_alive() -> bool:
	return not dead


func schedule(time: float, cb: Callable) -> void:
	pending.append({"t": time, "cb": cb})


func _process_events() -> void:
	var i := pending.size() - 1
	while i >= 0:
		if state_t >= float(pending[i].t):
			var cb: Callable = pending[i].cb
			pending.remove_at(i)
			cb.call()
		i -= 1


# ---------------------------------------------------------------------------
func awake() -> void:
	if active or dead:
		return
	active = true
	state = "intro"
	state_t = 0.0
	_set_anim("special", true)
	Game.sfx("boss_roar")
	world.shake = max(world.shake, 4.0)


func apply_freeze(sec: float) -> bool:
	if dead or not active or invuln or state in ["dormant", "intro", "phase"]:
		return false
	var dims := [1.0, 0.5, 0.25, 0.12]
	var dur: float = sec * float(dims[min(freeze_uses, 3)])
	freeze_uses += 1
	frozen = max(frozen, dur)
	return true


func apply_stun(sec: float) -> void:
	if dead or invuln or state in ["dormant", "intro", "phase"]:
		return
	stagger = max(stagger, sec)


func take_damage(amount: float, _dir: float, _opts: Dictionary = {}) -> float:
	if dead or not active or invuln or state in ["dormant", "intro", "phase"]:
		return 0.0
	if frozen > 0.0:
		amount *= 1.25
	amount = max(1.0, round(amount))
	hp -= amount
	flash = 0.12
	if hp <= 0.0:
		hp = 0.0
		_start_defeat()
		return amount
	if phase == 1 and hp <= max_hp * float(info.get("phase2", 0.5)):
		_start_phase2()
	return amount


# ---------------------------------------------------------------------------
func tick(dt: float) -> void:
	t += dt
	if flash > 0.0:
		flash -= dt
	if state == "defeat":
		state_t += dt
		_advance(dt)
		if state_t > 1.0:
			sprite.modulate = Color(1, 1, 1, clampf(1.0 - (state_t - 1.0) / 0.9, 0.4, 1.0))
		position = pos
		return
	if state == "dormant":
		_advance(dt)
		position = pos
		return
	if frozen > 0.0:
		frozen -= dt
		position = pos
		return
	if stagger > 0.0:
		stagger -= dt
		position = pos
		return
	state_t += dt
	match state:
		"intro":
			if state_t >= 0.75:
				_to_idle(0.35)
		"idle":
			_tick_idle(dt)
		"attack":
			_tick_attack(dt)
		"phase":
			_tick_phase(dt)
	_advance(dt)
	position = pos
	_sync()


func _sync() -> void:
	sprite.flip_h = facing < 0
	if state == "defeat":
		return
	if frozen > 0.0:
		sprite.modulate = Color(0.52, 0.8, 1.0) if int(frozen * 9.0) % 2 == 0 else Color(0.72, 0.9, 1.0)
	elif stagger > 0.0:
		sprite.modulate = Color(1.9, 1.9, 1.9) if int(stagger * 18.0) % 2 == 0 else Color.WHITE
	elif flash > 0.0:
		sprite.modulate = Color(2.2, 2.2, 2.2)
	elif invuln:
		sprite.modulate = Color(1.25, 1.1, 1.3)
	else:
		sprite.modulate = Color.WHITE


func _to_idle(new_cd: float) -> void:
	state = "idle"
	state_t = 0.0
	cd = new_cd
	pending.clear()
	dashing = false
	vortex = false
	_set_anim("idle")


func _tick_idle(dt: float) -> void:
	cd -= dt
	var pl = world.player
	if pl == null:
		_set_anim("idle")
		return
	var dx: float = pl.pos.x - pos.x
	if abs(dx) > 4.0:
		facing = 1 if dx > 0.0 else -1
	if abs(dx) > 86.0:
		pos.x = clampf(pos.x + float(facing) * float(cfg.spd) * p2_mult * dt, 56.0, 584.0)
		_set_anim("move")
	else:
		_set_anim("idle")
	if cd <= 0.0 and pl.is_alive():
		_start_attack()


func _start_attack() -> void:
	attack_order = (attack_order + 1) % 3
	pending.clear()
	burst_xs.clear()
	dashing = false
	vortex = false
	state = "attack"
	state_t = 0.0
	var pl = world.player
	if pl != null:
		var dx: float = pl.pos.x - pos.x
		if abs(dx) > 2.0:
			facing = 1 if dx > 0.0 else -1
	if attack_order == 0:
		atk = "melee"
	elif attack_order == 1:
		atk = str(cfg.a2)
	else:
		atk = str(cfg.a3)
	var use_attack_anim := atk in ["melee", "dash"]
	_set_anim("attack" if use_attack_anim else "special", true)
	match atk:
		"melee":
			schedule(0.30, Callable(self, "_ev_melee"))
		"dash":
			schedule(0.26, Callable(self, "_ev_dash_start"))
			schedule(0.64, Callable(self, "_ev_dash_end"))
		"fan3":
			schedule(0.32, Callable(self, "_ev_fan").bind(3, 15.0))
		"fan5":
			schedule(0.32, Callable(self, "_ev_fan").bind(5, 16.0))
		"radial8":
			schedule(0.34, Callable(self, "_ev_radial").bind(8, rng.randf() * TAU, 112.0, 1.6))
		"radial10x2":
			var off := rng.randf() * TAU
			schedule(0.34, Callable(self, "_ev_radial").bind(10, off, 116.0, 1.8))
			schedule(0.58, Callable(self, "_ev_radial").bind(10, off + TAU / 20.0, 128.0, 1.3))
		"radial12":
			schedule(0.36, Callable(self, "_ev_radial").bind(12, rng.randf() * TAU, 124.0, 2.0))
		"rain":
			schedule(0.28, Callable(self, "_ev_rain"))
		"spikes4":
			schedule(0.26, Callable(self, "_ev_spikes_tele").bind(4))
			schedule(0.78, Callable(self, "_ev_spikes_hit"))
		"spikes5":
			schedule(0.26, Callable(self, "_ev_spikes_tele").bind(5))
			schedule(0.80, Callable(self, "_ev_spikes_hit"))
		"vortex":
			schedule(0.28, Callable(self, "_ev_vortex_start"))
			schedule(1.08, Callable(self, "_ev_vortex_burst"))
		"nova2":
			schedule(0.34, Callable(self, "_ev_nova").bind(12, 104.0, 2.2))
			schedule(0.60, Callable(self, "_ev_nova2").bind(12, 116.0, 1.8))


func _tick_attack(dt: float) -> void:
	_process_events()
	if dashing:
		pos.x = clampf(pos.x + float(dash_dir) * float(cfg.dash_spd) * p2_mult * dt, 56.0, 584.0)
		if world.time > world.next_ghost_t:
			world.next_ghost_t = world.time + 0.045
			world.spawn_fx("dust", pos + Vector2(-dash_dir * 10.0, -4.0), {"life": 0.3})
		var pl = world.player
		if pl != null and not dash_hit and hit_rect().grow(-6.0).intersects(pl.hurt_rect()):
			if pl.take_damage(float(cfg.melee_dmg) * 1.1, pos.x - float(dash_dir) * 24.0, {"knock": 1.8}):
				dash_hit = true
				world.shake = max(world.shake, 5.0)
		if pos.x <= 56.5 or pos.x >= 583.5:
			dashing = false
			world.shake = max(world.shake, 4.0)
	elif vortex:
		var pl2 = world.player
		if pl2 != null and pl2.is_alive():
			var dirx: float = sign(pos.x - pl2.pos.x)
			pl2.pos.x = clampf(pl2.pos.x + dirx * 76.0 * dt, 24.0, 616.0)
			if int(t * 40.0) % 4 == 0:
				world.spawn_fx("motes", Vector2(pl2.pos.x + randf_range(-30, 30), pl2.pos.y - randf_range(4, 40)), {"vel": Vector2(dirx * 40.0, 0), "life": 0.35, "fade_out": 0.2, "mod": Color(0.5, 0.95, 0.92, 0.8)})
	var dur: float = float(ATK_DUR.get(atk, 0.75))
	if state_t >= dur:
		_to_idle((0.85 if phase == 1 else 0.62) / p2_mult * 1.25)


# --------------------------------------------------------------------------- attack events
func _dmg_to_player(base: float) -> float:
	return base + float(region_idx) * 0.0 + (2.0 if phase == 2 else 0.0)


func _ev_melee() -> void:
	var r: float = float(cfg.melee)
	var ax: float = (pos.x - 8.0) if facing > 0 else (pos.x - r)
	var ar := Rect2(ax, floor_y - 98.0, r + 8.0, 100.0)
	var pl = world.player
	if pl != null and pl.is_alive() and ar.intersects(pl.hurt_rect()):
		pl.take_damage(_dmg_to_player(float(cfg.melee_dmg)), pos.x, {"knock": 1.5})
	pos.x = clampf(pos.x + float(facing) * 10.0, 56.0, 584.0)
	world.spawn_fx("boss_slam", Vector2(pos.x + float(facing) * r * 0.55, floor_y - 34.0), {"scale": 1.25, "flip": facing < 0, "mod": Color(1, 1, 1, 0.9)})
	Game.sfx("boss_slam", -2.0)
	world.shake = max(world.shake, 3.5)


func _ev_dash_start() -> void:
	dashing = true
	dash_dir = facing
	dash_hit = false
	Game.sfx("boss_roar", -7.0, 1.45)


func _ev_dash_end() -> void:
	dashing = false


func _ev_fan(count: int, spread_deg: float) -> void:
	var pl = world.player
	if pl == null:
		return
	var from: Vector2 = pos + Vector2(float(facing) * 16.0, -float(cfg.h) * 0.55)
	var base: float = (pl.center() - from).angle()
	var spread := deg_to_rad(spread_deg)
	var col: Color = cfg.col
	for i in count:
		var ang: float = base + (float(i) - float(count - 1) * 0.5) * spread
		world.spawn_projectile(from, Vector2(cos(ang), sin(ang)) * (150.0 + (18.0 if phase == 2 else 0.0)), _dmg_to_player(12.0), "boss", {"color": col, "scale": 2.0, "radius": 8.0})
	world.spawn_fx("motes", from, {"scale": 1.8, "life": 0.3, "fade_out": 0.2, "mod": col})
	Game.sfx("boss_projectile", -3.0, 1.0, 0.06)


func _ev_radial(count: int, offset: float, speed: float, fx_scale: float) -> void:
	var col: Color = cfg.col
	var from: Vector2 = pos + Vector2(0, -float(cfg.h) * 0.5)
	var sp: float = speed * (1.08 if phase == 2 else 1.0)
	for i in count:
		var ang: float = offset + float(i) * TAU / float(count)
		world.spawn_projectile(from, Vector2(cos(ang), sin(ang)) * sp, _dmg_to_player(11.0), "boss", {"color": col, "scale": 2.0, "radius": 8.0})
	world.spawn_fx("boss_nova", from, {"scale": fx_scale, "mod": Color(col.r, col.g, col.b, 0.9)})
	world.shake = max(world.shake, 2.5)
	Game.sfx("boss_nova", -5.0, 1.0, 0.05)


func _ev_nova(count: int, speed: float, fx_scale: float) -> void:
	_nova_offset = rng.randf() * TAU
	_ev_radial(count, _nova_offset, speed, fx_scale)


func _ev_nova2(count: int, speed: float, fx_scale: float) -> void:
	_ev_radial(count, _nova_offset + TAU / (float(count) * 2.0), speed, fx_scale)


func _ev_rain() -> void:
	var pl = world.player
	var col: Color = cfg.col.lerp(Color(0.75, 0.92, 1.0), 0.5)
	var n := 9
	var xs: Array = []
	var px: float = pl.pos.x if pl != null else 320.0
	xs.append(clampf(px, 60.0, 580.0))
	xs.append(clampf(px - 34.0, 60.0, 580.0))
	xs.append(clampf(px + 34.0, 60.0, 580.0))
	for i in n - 3:
		xs.append(rng.randf_range(56.0, 584.0))
	for x in xs:
		world.spawn_projectile(Vector2(float(x), 0.0), Vector2(rng.randf_range(-12.0, 12.0), 190.0 + rng.randf_range(0.0, 50.0)), _dmg_to_player(11.0), "boss", {"color": col, "scale": 1.8, "radius": 7.0, "ceil": true})
		world.spawn_fx("frost", Vector2(float(x), floor_y - 6.0), {"life": 0.45, "fade_out": 0.3, "mod": Color(col.r, col.g, col.b, 0.6)})
	Game.sfx("boss_projectile", -4.0, 1.25, 0.08)


func _ev_spikes_tele(count: int) -> void:
	var pl = world.player
	var px: float = pl.pos.x if pl != null else 320.0
	burst_xs.clear()
	if count == 4:
		burst_xs = [px, px - 58.0, px + 58.0, rng.randf_range(70.0, 570.0)]
	else:
		burst_xs = [px, px - 66.0, px + 66.0, px - 33.0, px + 33.0]
	var col: Color = cfg.col
	for i in burst_xs.size():
		var x: float = clampf(float(burst_xs[i]), 52.0, 588.0)
		burst_xs[i] = x
		world.spawn_fx("boss_slam", Vector2(x, floor_y - 30.0), {"scale": 1.5, "life": 0.56, "fade_out": 0.1, "mod": Color(col.r, col.g, col.b, 0.85)})
	Game.sfx("boss_roar", -9.0, 1.3)


func _ev_spikes_hit() -> void:
	var pl = world.player
	var col: Color = cfg.col
	for xv in burst_xs:
		var x: float = float(xv)
		world.spawn_fx("hit_spark", Vector2(x, floor_y - 24.0), {"scale": 1.6, "mod": Color(col.r, col.g, col.b, 0.9)})
		for i in 3:
			world.spawn_particle("dust" if i % 2 == 0 else "embers", Vector2(x + randf_range(-20, 20), floor_y - 6.0), Vector2(randf_range(-60, 60), randf_range(-130, -40)))
		if pl != null and pl.is_alive() and abs(pl.pos.x - x) < 40.0 and pl.pos.y > floor_y - 70.0:
			pl.take_damage(_dmg_to_player(15.0), x, {"knock": 0.8})
	Game.sfx("boss_slam", -3.0, 0.95, 0.06)
	world.shake = max(world.shake, 4.0)


func _ev_vortex_start() -> void:
	vortex = true
	Game.sfx("boss_roar", -5.0, 0.7)


func _ev_vortex_burst() -> void:
	vortex = false
	_ev_radial(10, rng.randf() * TAU, 122.0, 2.4)
	var pl = world.player
	if pl != null and pl.is_alive() and abs(pl.pos.x - pos.x) < 56.0 and pl.pos.y > floor_y - 80.0:
		pl.take_damage(_dmg_to_player(14.0), pos.x, {"knock": 2.2})
	world.shake = max(world.shake, 5.0)


# ---------------------------------------------------------------------------
func _start_phase2() -> void:
	phase = 2
	invuln = true
	state = "phase"
	state_t = 0.0
	frozen = 0.0
	stagger = 0.0
	dashing = false
	vortex = false
	pending.clear()
	phase_fx_done = false
	p2_mult = 1.25
	_set_anim("phase", true)
	Game.sfx("boss_phase")
	world.on_boss_phase2(self)


func _tick_phase(_dt: float) -> void:
	if state_t >= 0.25 and not phase_fx_done:
		phase_fx_done = true
		var c := mid()
		world.spawn_fx("boss_nova", c, {"scale": 3.0, "mod": Color(1.0, 0.72, 0.92, 0.9)})
		world.shake = max(world.shake, 6.0)
		var pl = world.player
		if pl != null and pl.is_alive() and abs(pl.pos.x - pos.x) < 126.0 and pl.pos.y > floor_y - 140.0:
			pl.take_damage(10.0, pos.x, {"knock": 2.2})
	if state_t >= 0.9:
		invuln = false
		attack_order = 2
		_to_idle(0.45)


func _start_defeat() -> void:
	state = "defeat"
	dead = true
	invuln = true
	state_t = 0.0
	frozen = 0.0
	stagger = 0.0
	dashing = false
	vortex = false
	pending.clear()
	p2_mult = 1.0
	_set_anim("defeat", true)
	Game.sfx("boss_die")
	world.spawn_fx("boss_nova", mid(), {"scale": 2.4, "mod": Color(1.0, 0.9, 0.6, 0.9)})
	world.shake = max(world.shake, 7.0)
	world.on_boss_defeated(self)
