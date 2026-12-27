extends Node2D
## World - one playable room: layered visuals, entities, abilities, combat, interaction flow.
## Driven by fixed 60 Hz steps from _process; HUD/menus just set `paused` / `in_dialogue`.

signal ending_requested
signal returned_to_title

const T := 16.0
const STEP := 1.0 / 60.0
# Scene templates (each wraps its actor / UI controller script)
const PlayerScene := preload("res://scenes/player/player.tscn")
const EnemyScene := preload("res://scenes/enemies/enemy.tscn")
const BossScene := preload("res://scenes/bosses/boss.tscn")
const HudScene := preload("res://scenes/ui/hud.tscn")
const TouchScene := preload("res://scenes/ui/touch.tscn")
const Props := preload("res://scripts/systems/props.gd")
const FxScript := preload("res://scripts/combat/combat_fx.gd")
const AbilityData := preload("res://scripts/abilities/ability_data.gd")

const FX_DEFS := {
	"sword_trail": ["vfx_sword_trail", 5, 5, 24.0, false],
	"hit_spark": ["vfx_hit_spark", 5, 5, 22.0, false],
	"death_motes": ["vfx_death_motes", 6, 6, 12.0, false],
	"heal": ["vfx_heal", 5, 5, 12.0, false],
	"freeze_burst": ["vfx_freeze_burst", 6, 6, 11.0, false],
	"rewind_ring": ["vfx_rewind_ring", 6, 6, 10.0, false],
	"shift_phase": ["vfx_shift_phase", 6, 6, 13.0, false],
	"break_shockwave": ["vfx_break_shockwave", 6, 6, 12.0, false],
	"temporal_explosion": ["vfx_temporal_explosion", 8, 8, 13.0, false],
	"projectile_orb": ["vfx_projectile_orb", 4, 4, 10.0, true],
	"projectile_timebolt": ["vfx_projectile_timebolt", 4, 4, 12.0, true],
	"boss_slam": ["vfx_boss_slam", 6, 6, 12.0, false],
	"boss_nova": ["vfx_boss_nova", 6, 6, 11.0, false],
	"dust": ["vfx_dust", 4, 4, 10.0, false],
	"embers": ["vfx_embers", 4, 4, 9.0, false],
	"frost": ["vfx_frost", 4, 4, 9.0, false],
	"motes": ["vfx_motes", 4, 4, 9.0, false],
}
const ANIM_SWAP := {46: 47, 47: 46, 48: 49, 49: 48, 50: 51, 51: 50}
const DIRS := ["forgotten", "forest", "depths", "frozen", "drowned", "fractured", "lasthour"]

# ---------------------------------------------------------------------------
var active := false
var paused := false
var in_dialogue := false
var god_mode := false
var hitstop := 0.0
var acc := 0.0
var time := 0.0
var bg_time := 0.0
var shake := 0.0
var freeze_flash := 0.0
var next_ghost_t := 0.0
var respawn_timer := -1.0
var boss_fight_damaged := false
var _rng := RandomNumberGenerator.new()

# room data
var rid := ""
var room: Dictionary = {}
var region := "forgotten"
var meta_region: Dictionary = {}
var W := 40
var H := 23
var back: Array = []
var deco: Array = []
var solid: Array = []
var plats: Array = []

# nodes
var bg_root: Node2D
var bg_layers: Array = []
var bg_tint: ColorRect
var world_root: Node2D
var ground_sprite: Sprite2D
var deco_sprite: Sprite2D
var deco_anim_sprite: Sprite2D
var deco_tex_a: ImageTexture
var deco_tex_b: ImageTexture
var entities: Node2D
var proj_root: Node2D
var fx_root: Node2D
var hud_layer: CanvasLayer
var hud
var touch_layer: CanvasLayer
var touch

# entities
var player = null
var boss = null
var enemies: Array = []
var props: Array = []
var blockers: Array = []
var gates: Array = []
var crackwalls: Array = []
var exit_zone = null
var projectiles: Array = []
var fxs: Array = []

# interaction prompt
var prompt_prop = null
var prompt_text := ""


func _ready() -> void:
	_rng.randomize()
	hud_layer = CanvasLayer.new()
	hud_layer.layer = 10
	add_child(hud_layer)
	hud = HudScene.instantiate()
	hud.world = self
	hud.set_anchors_preset(Control.PRESET_FULL_RECT)
	hud_layer.add_child(hud)
	touch_layer = CanvasLayer.new()
	touch_layer.layer = 12
	add_child(touch_layer)
	touch = TouchScene.instantiate()
	touch.world = self
	touch_layer.add_child(touch)


func _exit_tree() -> void:
	if hud != null:
		hud.queue_free()
	if touch != null:
		touch.queue_free()


# ---------------------------------------------------------------------------
# room lifecycle
# ---------------------------------------------------------------------------
func start(room_id: String, spawn_pos: Vector2, play_respawn: bool = false, from_dir: int = 1) -> void:
	active = true
	rid = room_id
	room = Game.rooms_data.rooms[rid]
	region = str(room.region)
	meta_region = Game.rooms_data.regions[region]
	W = int(room.w)
	H = int(room.h)
	back = room.back
	deco = room.deco
	solid = room.solid
	plats = room.plats
	paused = false
	in_dialogue = false
	hitstop = 0.0
	acc = 0.0
	respawn_timer = -1.0
	shake = 0.0
	freeze_flash = 0.0
	next_ghost_t = 0.0
	prompt_prop = null
	prompt_text = ""
	Game.S.room = rid
	Game.S.region = region
	Game.S.visited[rid] = true
	_build_room()
	player = PlayerScene.instantiate()
	player.init(self)
	entities.add_child(player)
	player.facing = from_dir
	player.revive_at(spawn_pos, play_respawn)
	_spawn_entities()
	_apply_music()
	hud.on_room_enter()
	if touch != null:
		touch.refresh()


func _clear_room() -> void:
	if world_root != null:
		world_root.queue_free()
	if bg_root != null:
		bg_root.queue_free()
	for p in _all_audio_fx():
		if p != null:
			p.queue_free()
	world_root = null
	bg_root = null
	player = null
	boss = null
	enemies.clear()
	props.clear()
	blockers.clear()
	gates.clear()
	crackwalls.clear()
	exit_zone = null
	projectiles.clear()
	fxs.clear()


func _all_audio_fx() -> Array:
	return []


func _build_room() -> void:
	_clear_room()
	# ---------- parallax background
	bg_root = Node2D.new()
	add_child(bg_root)
	move_child(bg_root, 0)
	bg_layers.clear()
	for i in 4:
		var s := Sprite2D.new()
		s.texture = Game.tex("bg/%s_L%d" % [region, i])
		s.centered = false
		s.position = Vector2(-160.0, -90.0)
		s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		bg_root.add_child(s)
		bg_layers.append(s)
	bg_tint = ColorRect.new()
	bg_tint.color = Color(0.03, 0.02, 0.08, 0.16)
	bg_tint.position = Vector2.ZERO
	bg_tint.size = Vector2(640, 360)
	bg_tint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bg_root.add_child(bg_tint)

	# ---------- world (offset so room y 4..364 fills the 360px screen)
	world_root = Node2D.new()
	world_root.position = Vector2(0, -4)
	add_child(world_root)

	var atlas: Image = Game.img("tiles/" + region)
	var pw := W * 16
	var ph := H * 16
	var ground_im := Image.create_empty(pw, ph, false, Image.FORMAT_RGBA8)
	var deco_im := Image.create_empty(pw, ph, false, Image.FORMAT_RGBA8)
	var deco_im_b := Image.create_empty(pw, ph, false, Image.FORMAT_RGBA8)
	for ty in H:
		for tx in W:
			var dst := Vector2i(tx * 16, ty * 16)
			_blit_tile(ground_im, atlas, int(back[ty][tx]), dst)
			_blit_tile(ground_im, atlas, int(plats[ty][tx]), dst)
			_blit_tile(ground_im, atlas, int(solid[ty][tx]), dst)
			var d := int(deco[ty][tx])
			if d >= 0:
				if ANIM_SWAP.has(d):
					_blit_tile(deco_im, atlas, d, dst)
					_blit_tile(deco_im_b, atlas, int(ANIM_SWAP[d]), dst)
				else:
					_blit_tile(deco_im, atlas, d, dst)
					_blit_tile(deco_im_b, atlas, d, dst)
	ground_sprite = Sprite2D.new()
	ground_sprite.texture = ImageTexture.create_from_image(ground_im)
	ground_sprite.centered = false
	ground_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	world_root.add_child(ground_sprite)

	entities = Node2D.new()
	entities.y_sort_enabled = true
	entities.z_index = 1
	world_root.add_child(entities)

	deco_sprite = Sprite2D.new()
	deco_sprite.texture = ImageTexture.create_from_image(deco_im)
	deco_sprite.centered = false
	deco_sprite.z_index = 2
	deco_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	world_root.add_child(deco_sprite)
	deco_tex_a = deco_sprite.texture
	deco_tex_b = ImageTexture.create_from_image(deco_im_b)
	deco_anim_sprite = Sprite2D.new()
	deco_anim_sprite.texture = deco_tex_b
	deco_anim_sprite.centered = false
	deco_anim_sprite.z_index = 2
	deco_anim_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	world_root.add_child(deco_anim_sprite)

	proj_root = Node2D.new()
	proj_root.z_index = 3
	world_root.add_child(proj_root)
	fx_root = Node2D.new()
	fx_root.z_index = 4
	world_root.add_child(fx_root)


func _blit_tile(dst: Image, atlas: Image, tid: int, at: Vector2i) -> void:
	if tid < 0:
		return
	var src := Rect2i((tid % 16) * 16, (tid / 16) * 16, 16, 16)
	if at.x + 16 <= dst.get_width() and at.y + 16 <= dst.get_height():
		dst.blend_rect(atlas, src, at)


func _spawn_entities() -> void:
	for e in room.entities:
		var t := str(e.get("t", ""))
		match t:
			"enemy":
				var en = EnemyScene.instantiate()
				entities.add_child(en)
				en.setup(self, e, DIRS.find(region))
				enemies.append(en)
			"boss":
				if Game.flag("boss_" + region):
					continue
				var b = BossScene.instantiate()
				entities.add_child(b)
				b.setup(self, e, str(e.kind))
				boss = b
			"statue":
				_add_prop(Props.Statue.new(), e)
			"npc":
				_add_prop(Props.Npc.new(), e)
			"chest":
				_add_prop(Props.Chest.new(), e)
			"gate":
				if not Game.flag("gate_" + str(e.id)):
					_add_prop(Props.Gate.new(), e)
			"crackwall":
				if not Game.flag("wall_" + str(e.id)):
					_add_prop(Props.Crackwall.new(), e)
			"portal":
				# locked Hour Gates are spawned hidden and revealed by on_boss_defeated;
				# once the Keeper's flag is saved they spawn visible on every re-entry
				var portal_ready: bool = str(e.get("requires", "")) == "" or Game.flag(str(e.requires))
				_add_prop(Props.Portal.new(), e)
				if not portal_ready:
					var pp = props[props.size() - 1]
					pp.visible = false
					pp.set_meta("hidden_until", str(e.requires))
			"bossdoor":
				_add_prop(Props.BossDoor.new(), e)
			"exit":
				var ex = Props.ExitZone.new()
				_add_prop(ex, e)
				exit_zone = ex
			"pickup":
				var uid := str(e.get("uid", ""))
				if uid != "" and Game.flag("got_" + uid):
					continue
				_add_prop(Props.Pickup.new(), e)


func _add_prop(p, e: Dictionary) -> void:
	p.setup(self, e)
	entities.add_child(p)
	props.append(p)


func _apply_music() -> void:
	if room.kind == "boss":
		if boss != null and boss.active:
			Game.play_music("music_boss_p2" if boss.phase == 2 else "music_boss", 0.4)
		elif boss != null and not boss.dead:
			# dormant: quiet ambience only until the fight begins
			Game.play_amb(str(meta_region.get("amb", "")))
			if Game.music_name != "" and not Game.music_name.begins_with("music_boss"):
				Game.play_music("music_lasthour" if region == "lasthour" else str(meta_region.music), 0.6)
			elif Game.music_name.begins_with("music_boss"):
				# don't blast boss music before the fight; keep a soft base
				Game.play_music(str(meta_region.music), 0.8)
		else:
			Game.play_music(str(meta_region.music), 0.6)
			Game.play_amb(str(meta_region.get("amb", "")))
	else:
		Game.play_music(str(meta_region.music), 0.6)
		Game.play_amb(str(meta_region.get("amb", "")))


# ---------------------------------------------------------------------------
# collision queries
# ---------------------------------------------------------------------------
func cell_solid(tx: int, ty: int) -> bool:
	if tx < 0 or ty < 0 or tx >= W or ty >= H:
		return true
	return int(solid[ty][tx]) >= 0


func rect_solid(r: Rect2) -> bool:
	var x0 := int(floor(r.position.x / T))
	var x1 := int(floor((r.position.x + r.size.x - 0.01) / T))
	var y0 := int(floor(r.position.y / T))
	var y1 := int(floor((r.position.y + r.size.y - 0.01) / T))
	for ty in range(y0, y1 + 1):
		for tx in range(x0, x1 + 1):
			if cell_solid(tx, ty):
				return true
	return false


func rect_blocked(r: Rect2, phase: bool = false) -> bool:
	if rect_solid(r):
		return true
	for b in blockers:
		if not is_instance_valid(b) or not b.active:
			continue
		if phase and not b.blocks_phase:
			continue
		if b.block_rect().intersects(r):
			return true
	return false


func point_solid(x: float, y: float) -> bool:
	return cell_solid(int(floor(x / T)), int(floor(y / T)))


func floor_at(x: float, y: float) -> bool:
	# solid or one-way platform ground at point
	var tx := int(floor(x / T))
	var ty := int(floor(y / T))
	if cell_solid(tx, ty):
		return true
	if tx >= 0 and tx < W and ty >= 0 and ty < H and int(plats[ty][tx]) >= 0 and y - ty * T <= 9.0:
		return true
	return false


# ---------------------------------------------------------------------------
# main loop
# ---------------------------------------------------------------------------
func _process(delta: float) -> void:
	bg_time += delta
	_update_bg()
	if not active:
		return
	if paused or in_dialogue:
		return
	acc += min(delta, 0.1)
	var guard := 0
	while acc >= STEP and guard < 6:
		acc -= STEP
		guard += 1
		if in_dialogue or paused:
			break
		step(STEP)
	_update_shake()


func _update_bg() -> void:
	for i in bg_layers.size():
		var s: Sprite2D = bg_layers[i]
		var dx := sin(bg_time * 0.17 + float(i) * 1.3) * (1.5 + float(i) * 2.6)
		var dy := cos(bg_time * 0.13 + float(i) * 0.7) * (0.8 + float(i) * 1.1)
		s.position = Vector2(-160.0 + dx, -90.0 + dy)


func _update_shake() -> void:
	if world_root == null:
		return
	var off := Vector2.ZERO
	var bgoff := Vector2.ZERO
	if shake > 0.05:
		var amt: float = shake
		if Game.settings.get("shake", true):
			off = Vector2(_rng.randf_range(-amt, amt), _rng.randf_range(-amt, amt))
		shake = max(0.0, shake - 18.0 * STEP)
		bgoff = off * 0.4
	else:
		shake = 0.0
	world_root.position = Vector2(0, -4) + off.round()
	if bg_root != null:
		bg_root.position = bgoff.round()


func step(dt: float) -> void:
	if paused or in_dialogue:
		return
	# ---- respawn countdown (death animation plays out before the world resumes)
	if respawn_timer >= 0.0:
		respawn_timer -= dt
		if player != null and player.state == "dead":
			player.tick(dt)
		_tick_fx(dt)
		if respawn_timer <= 0.0:
			respawn_timer = -1.0
			_do_respawn()
		return
	# ---- hit-stop freeze frames
	if hitstop > 0.0:
		hitstop -= dt
		_tick_fx(dt)
		return
	time += dt
	Game.S.playtime = float(Game.S.playtime) + dt
	freeze_flash = max(0.0, freeze_flash - dt * 1.6)
	# animated deco frame toggle
	if deco_anim_sprite != null:
		var show_b := int(time * 3.2) % 2 == 1
		deco_anim_sprite.texture = deco_tex_b if show_b else deco_tex_a
		deco_anim_sprite.visible = true
		deco_sprite.texture = deco_tex_a

	# ---- player
	if player != null:
		player.tick(dt)
		if player.pos.y >= float(H * T) - 2.0 and player.state not in ["dead", "respawn"]:
			player.pit_fall()

	# ---- enemies
	var i := enemies.size() - 1
	while i >= 0:
		var e = enemies[i]
		if not is_instance_valid(e):
			enemies.remove_at(i)
			i -= 1
			continue
		e.tick(dt)
		if e.remove:
			e.queue_free()
			enemies.remove_at(i)
		i -= 1

	# ---- boss
	if boss != null and is_instance_valid(boss):
		if not boss.active and not boss.dead and player != null and player.is_alive():
			var trigger_x := 150.0 if room.kind == "boss" else 0.0
			if player.pos.x > trigger_x:
				_start_boss_fight()
		boss.tick(dt)
		if boss.active and not boss.dead and player != null and player.is_alive():
			_boss_contact()

	# ---- props
	for p in props:
		if is_instance_valid(p):
			p.tick(dt)

	# ---- projectiles
	_tick_projectiles(dt)

	# ---- fx
	_tick_fx(dt)

	# ---- exit zone (boss room back door)
	if exit_zone != null and player != null and player.is_alive():
		var blocked_exit: bool = boss != null and (boss.active or (boss.dead and boss.state_t < 2.2))
		if not blocked_exit and exit_zone.rect.intersects(player.hurt_rect()):
			_use_exit()

	# ---- prompt / interaction
	_update_prompt()


func _start_boss_fight() -> void:
	if boss == null or boss.active or boss.dead:
		return
	boss_fight_damaged = false
	boss.awake()
	Game.play_music("music_boss", 0.3)
	hud.show_boss_intro(str(boss.info.get("name", Game.BOSS_NAMES.get(boss.boss_key, ""))))
	if not room.get("_entered_intro", false):
		room["_entered_intro"] = true


func _boss_contact() -> void:
	if player == null or not player.is_alive():
		return
	if player.state in ["dash", "phase", "rewind"]:
		return
	if boss.dashing or boss.vortex:
		return
	var br: Rect2 = boss.hit_rect().grow(-14.0)
	if br.intersects(player.hurt_rect()):
		player.take_damage(float(boss.cfg.melee_dmg) * 0.45, boss.pos.x, {"knock": 1.1, "no_lift": true})


# ---------------------------------------------------------------------------
# fx helpers
# ---------------------------------------------------------------------------
func spawn_fx(kind: String, pos: Vector2, opts: Dictionary = {}) -> Variant:
	if not FX_DEFS.has(kind):
		return null
	var d: Array = FX_DEFS[kind]
	var fx = FxScript.new()
	var col: Color = opts.get("mod", Color.WHITE)
	var fade_out: float = float(opts.get("fade_out", 0.0))
	var life: float = float(opts.get("life", d[1] / d[3]))
	if fade_out <= 0.0 and not bool(d[4]):
		fade_out = min(0.12, life * 0.35)
	fx.setup(str(d[0]), int(d[1]), int(d[2]), float(d[3]), bool(d[4]), life, float(opts.get("scale", 1.0)))
	fx.base_mod = col
	fx.fade_out = float(opts.get("fade_out", fade_out))
	fx.fade_in = float(opts.get("fade_in", 0.0))
	fx.vel = opts.get("vel", Vector2.ZERO)
	fx.grav = float(opts.get("grav", 0.0))
	fx.flip_h = bool(opts.get("flip", false))
	if opts.has("follow"):
		fx.follow = opts.follow
		fx.follow_off = opts.get("follow_off", Vector2.ZERO)
	fx.position = pos
	fx_root.add_child(fx)
	fxs.append(fx)
	return fx


func spawn_particle(kind: String, pos: Vector2, vel: Vector2, opts: Dictionary = {}) -> void:
	var o := {"vel": vel, "life": float(opts.get("life", 0.38)), "fade_out": float(opts.get("fade_out", 0.28))}
	if opts.has("mod"):
		o["mod"] = opts.mod
	if kind in ["embers", "dust"]:
		o["grav"] = float(opts.get("grav", 180.0 if kind == "embers" else 60.0))
	spawn_fx(kind, pos, o)


func spawn_sword_trail(pos: Vector2, facing: int, finisher: bool) -> void:
	var p := pos + Vector2(float(facing) * 20.0, -22.0)
	var col := Color(0.62, 0.86, 1.0, 0.95) if finisher else Color(0.82, 0.9, 1.0, 0.8)
	spawn_fx("sword_trail", p, {"flip": facing < 0, "scale": 1.45 if finisher else 1.15, "mod": col, "life": 0.22})


func _tick_fx(dt: float) -> void:
	var i := fxs.size() - 1
	while i >= 0:
		var f = fxs[i]
		if not is_instance_valid(f):
			fxs.remove_at(i)
		else:
			f.tick(dt)
			if f.done:
				f.queue_free()
				fxs.remove_at(i)
		i -= 1


func _tick_projectiles(dt: float) -> void:
	var i := projectiles.size() - 1
	while i >= 0:
		var pr: Dictionary = projectiles[i]
		if bool(pr.dead):
			if is_instance_valid(pr.node):
				pr.node.queue_free()
			projectiles.remove_at(i)
			i -= 1
			continue
		pr.life -= dt
		if pr.life <= 0.0:
			pr.dead = true
		elif float(pr.frozen) > 0.0:
			pr.frozen = float(pr.frozen) - dt
			pr.node.modulate = Color(0.55, 0.82, 1.0, 1.0)
		else:
			pr.node.modulate = Color.WHITE
			pr.t = float(pr.t) + dt
			pr.node.frame = int(float(pr.t) * 10.0) % 4
			pr.pos += pr.vel * dt
			if pr.pos.x < 8.0 or pr.pos.x > float(W * T) - 8.0 or pr.pos.y < -30.0:
				pr.dead = true
			elif bool(pr.ceil) and pr.pos.y > float(pr.floor_y):
				_projectile_burst(pr, Vector2(0.85, 0.85))
				pr.dead = true
			elif rect_solid(Rect2(pr.pos.x - 3.0, pr.pos.y - 3.0, 6.0, 6.0)):
				_projectile_burst(pr, Vector2(0.7, 0.7))
				pr.dead = true
			elif _projectile_hits_player(pr):
				pr.dead = true
			if is_instance_valid(pr.node):
				pr.node.position = pr.pos
				pr.node.modulate = pr.col
		if pr.dead and is_instance_valid(pr.node):
			pr.node.queue_free()
		if pr.dead:
			projectiles.remove_at(i)
		i -= 1


func _projectile_hits_player(pr: Dictionary) -> bool:
	if player == null or not player.is_alive():
		return false
	if player.state in ["phase", "rewind"]:
		return false
	var r: float = float(pr.radius)
	var pr_rect := Rect2(pr.pos.x - r, pr.pos.y - r, r * 2.0, r * 2.0)
	if pr_rect.intersects(player.hurt_rect().grow(-3.0)):
		if player.take_damage(float(pr.dmg), pr.pos.x - float(pr.vel.x) * 0.1):
			_projectile_burst(pr, Vector2(1.0, 1.0))
			return true
	return false


func _projectile_burst(pr: Dictionary, s: Vector2) -> void:
	spawn_fx("hit_spark", pr.pos, {"scale": float(pr.scale) * 0.9, "mod": pr.col})
	for k in 3:
		spawn_particle("motes" if k % 2 == 0 else "embers", pr.pos, Vector2(randf_range(-50, 50), randf_range(-50, 50)), {"mod": pr.col})


func spawn_projectile(from: Vector2, vel: Vector2, dmg: float, owner: String, opts: Dictionary = {}) -> void:
	var col: Color = opts.get("color", Color(1.0, 0.72, 0.35))
	var sc: float = float(opts.get("scale", 1.5))
	var spr := Sprite2D.new()
	spr.texture = Game.tex("vfx/vfx_projectile_orb")
	spr.hframes = 4
	spr.vframes = 1
	spr.frame = 0
	spr.scale = Vector2(sc, sc)
	spr.position = from
	spr.modulate = col
	spr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	proj_root.add_child(spr)
	var pr := {
		"node": spr, "pos": from, "vel": vel, "dmg": dmg, "owner": owner, "color": col, "col": col,
		"radius": float(opts.get("radius", 6.0)), "scale": sc, "frozen": 0.0,
		"life": float(opts.get("life", 6.0)), "ceil": bool(opts.get("ceil", false)),
		"floor_y": float(opts.get("floor_y", 304.0)), "dead": false, "t": 0.0,
	}
	projectiles.append(pr)


# ---------------------------------------------------------------------------
# prompts & props
# ---------------------------------------------------------------------------
func _update_prompt() -> void:
	prompt_prop = null
	prompt_text = ""
	if player == null or not player.is_alive() or player.state in ["dead", "respawn"]:
		return
	if room.kind == "boss" and boss != null and boss.active and not boss.dead:
		return
	var pc: Vector2 = player.mid()
	var best := 1e9
	for p in props:
		if not is_instance_valid(p) or not p.alive or not p.visible:
			continue
		var txt: String = p.get_prompt()
		if txt == "":
			continue
		if p.prop_kind == "crackwall" or p.prop_kind == "gate":
			continue
		var anchor: Vector2 = p.pos + (Vector2(0, -20.0) if p.prop_kind != "pickup" else Vector2.ZERO)
		if p.prop_kind == "portal":
			anchor = p.pos + Vector2(0, -24.0)
		var dx: float = abs(anchor.x - pc.x)
		var dy: float = abs(anchor.y - pc.y)
		if dx <= p.radius and dy <= 52.0:
			var d: float = Vector2(dx, dy * 0.5).length()
			if d < best:
				best = d
				prompt_prop = p
				prompt_text = txt
	if prompt_prop != null and Game.just("interact"):
		var pp = prompt_prop
		pp.interact(self)
		prompt_prop = null
		prompt_text = ""


func _use_exit() -> void:
	if player == null or not player.is_alive():
		return
	if exit_zone == null:
		return
	var target: String = exit_zone.target
	if target == "":
		return
	var troom: Dictionary = Game.rooms_data.rooms.get(target, {})
	var bsp: Array = troom.get("boss_door_spawn", [584, 304])
	transition_room(target, Vector2(float(bsp[0]), float(bsp[1])), -1)


func transition_room(target: String, pos: Vector2, facing: int = 1, play_respawn: bool = false) -> void:
	Game.sfx("portal", -6.0)
	start(target, pos, play_respawn, facing)


func enter_boss_room(door) -> void:
	var target: String = door.target
	var troom: Dictionary = Game.rooms_data.rooms.get(target, {})
	var sp: Array = troom.get("spawn", [88, 304])
	transition_room(target, Vector2(float(sp[0]), float(sp[1])), 1)


func use_portal(portal) -> void:
	if portal.requires != "" and not Game.flag(portal.requires):
		Game.sfx("denied", -6.0)
		toast("The Hour Gate is sealed by the Keeper's power.")
		return
	hud.flash_fade()
	if portal.target == "ending":
		active = false
		Game.S.ending = true
		Game.save_game()
		ending_requested.emit()
		return
	var target_room := str(portal.target) + "_explore"
	var troom: Dictionary = Game.rooms_data.rooms.get(target_room, {})
	var sp: Array = troom.get("spawn", [72, 304])
	Game.S.region = str(portal.target)
	transition_room(target_room, Vector2(float(sp[0]), float(sp[1])), 1)
	Game.save_game()
	Game.sfx("portal", -2.0)
	toast("Entered " + str(Game.REGION_NAMES.get(str(portal.target), str(portal.target))))


func toast(text: String) -> void:
	Game.toast(text)


# ---------------------------------------------------------------------------
# melee & abilities
# ---------------------------------------------------------------------------
func player_melee(hb: Rect2, dmg: float, facing: int, pl, hit_ids: Dictionary, finisher: bool) -> void:
	var landed := false
	for e in enemies:
		if not is_instance_valid(e) or e.dead or hit_ids.has(e.eid):
			continue
		if hb.intersects(e.hit_rect()):
			hit_ids[e.eid] = true
			var was_frozen: bool = e.frozen > 0.0
			e.take_damage(dmg, float(facing))
			landed = true
			var c: Vector2 = e.body_center()
			var col := Color(0.65, 0.9, 1.0) if was_frozen else Color(1.0, 0.9, 0.75)
			spawn_fx("hit_spark", c, {"scale": 1.35 if finisher else 1.0, "mod": col, "flip": facing < 0})
			for k in 3:
				var pk := "motes" if k % 2 == 0 else ("frost" if was_frozen else "embers")
				spawn_particle(pk, c + Vector2(randf_range(-8, 8), randf_range(-8, 8)), Vector2(float(facing) * randf_range(30.0, 90.0), randf_range(-80.0, -10.0)))
			pl.add_energy(6.0)
			Game.sfx("hit_heavy" if finisher else "enemy_hit", -4.0 if finisher else -7.0, 1.0, 0.08)
			hitstop = max(hitstop, 0.075 if finisher else 0.04)
			shake = max(shake, 2.6 if finisher else 1.2)
	if boss != null and is_instance_valid(boss) and boss.active and not boss.dead and not hit_ids.has("boss"):
		if hb.intersects(boss.hit_rect()):
			var was_frozen_b: bool = boss.frozen > 0.0
			var bd: float = boss.take_damage(dmg, float(facing))
			if bd > 0.0:
				hit_ids["boss"] = true
				landed = true
				var hx := clampf(pl.pos.x + float(facing) * 26.0, boss.pos.x - 34.0, boss.pos.x + 34.0)
				var colb := Color(0.65, 0.9, 1.0) if was_frozen_b else Color(1.0, 0.88, 0.7)
				spawn_fx("hit_spark", Vector2(hx, boss.pos.y - 46.0), {"scale": 1.7 if finisher else 1.3, "mod": colb, "flip": facing < 0})
				for k in 4:
					var pk2 := "motes" if k % 2 == 0 else ("frost" if was_frozen_b else "embers")
					spawn_particle(pk2, boss.pos + Vector2(randf_range(-24, 24), -randf_range(30.0, 80.0)), Vector2(float(facing) * randf_range(40.0, 110.0), randf_range(-90.0, -20.0)))
				pl.add_energy(6.0)
				Game.sfx("hit_heavy" if finisher else "enemy_hit", -3.0 if finisher else -6.0, 0.9, 0.06)
				hitstop = max(hitstop, 0.08 if finisher else 0.045)
				shake = max(shake, 3.6 if finisher else 1.8)
	if landed:
		pass


func _gate_label(kind: String) -> String:
	return AbilityData.seal_label(kind)


func _open_gate(g, by: String = "") -> void:
	if not is_instance_valid(g) or not g.active:
		return
	var kind: String = g.gate_kind
	Game.set_flag("gate_" + g.gate_id)
	gates.erase(g)
	g.open(by)
	var pitch := 1.0
	match kind:
		"freeze": pitch = 1.2
		"rewind": pitch = 0.85
		"break": pitch = 0.7
		"shift": pitch = 1.35
	Game.sfx("gate_open", -3.0, pitch)
	toast("The %s dissolves." % _gate_label(kind))
	shake = max(shake, 2.0)


func freeze_pulse(center: Vector2, radius: float, _pl) -> void:
	freeze_flash = 1.0
	spawn_fx("freeze_burst", center, {"scale": 5.2, "mod": Color(0.62, 0.88, 1.0, 0.75), "life": 0.55})
	shake = max(shake, 1.6)
	for g in gates.duplicate():
		if is_instance_valid(g) and g.active and g.gate_kind == "freeze" and g.center().distance_to(center) <= radius + 26.0:
			_open_gate(g, "freeze")
	for e in enemies:
		if is_instance_valid(e) and not e.dead and e.body_center().distance_to(center) <= radius + 12.0:
			if e.apply_freeze(4.0):
				spawn_fx("freeze_burst", e.body_center(), {"scale": 1.15, "mod": Color(0.72, 0.92, 1.0, 0.95)})
				spawn_fx("frost", e.body_center(), {"scale": 1.8, "life": 0.45, "fade_out": 0.3, "mod": Color(0.75, 0.92, 1.0, 0.9)})
	for pr in projectiles:
		if pr.owner != "player" and not bool(pr.dead) and pr.pos.distance_to(center) <= radius + 26.0:
			pr.frozen = max(float(pr.frozen), 3.5)
			spawn_fx("frost", pr.pos, {"scale": 1.1, "life": 0.35, "fade_out": 0.25})
	if boss != null and is_instance_valid(boss) and boss.active and not boss.dead and boss.pos.distance_to(center) <= 300.0:
		if boss.apply_freeze(2.5):
			spawn_fx("freeze_burst", boss.mid(), {"scale": 2.6, "mod": Color(0.72, 0.92, 1.0, 0.95)})
			for k in 8:
				spawn_particle("frost", boss.pos + Vector2(randf_range(-34, 34), -randf_range(10.0, 90.0)), Vector2(randf_range(-40, 40), randf_range(-60, -10)), {"mod": Color(0.8, 0.94, 1.0)})


func rewind_pulse(p: Vector2, radius: float) -> void:
	spawn_fx("rewind_ring", p, {"scale": (radius * 2.2) / 64.0, "mod": Color(0.8, 0.62, 1.0, 0.7), "life": 0.45})
	for g in gates.duplicate():
		if is_instance_valid(g) and g.active and g.gate_kind == "rewind" and g.center().distance_to(p) <= radius + 24.0:
			_open_gate(g, "rewind")


func break_shockwave(center: Vector2, radius: float, pl) -> void:
	spawn_fx("break_shockwave", center, {"scale": (radius * 2.7) / 64.0, "mod": Color(1.0, 0.72, 0.42, 0.95), "life": 0.5})
	spawn_fx("temporal_explosion", center, {"scale": 1.9, "mod": Color(1.0, 0.7, 0.4, 0.9)})
	shake = max(shake, 5.0)
	for g in gates.duplicate():
		if is_instance_valid(g) and g.active and g.gate_kind == "break" and g.center().distance_to(center) <= radius + 34.0:
			_open_gate(g, "break")
	for cw in crackwalls.duplicate():
		if is_instance_valid(cw) and cw.active and cw.center().distance_to(center) <= radius + 38.0:
			_break_wall(cw)
	var dmg: float = 30.0 + 1.5 * Game.atk()
	var hit_any := false
	for e in enemies:
		if not is_instance_valid(e) or e.dead:
			continue
		if e.body_center().distance_to(center) <= radius + 14.0:
			hit_any = true
			if e.frozen > 0.0:
				spawn_fx("freeze_burst", e.body_center(), {"scale": 1.3})
				e.shatter()
				spawn_fx("hit_spark", e.body_center(), {"scale": 1.5, "mod": Color(0.7, 0.92, 1.0)})
			else:
				var dir: float = 1.0 if e.pos.x >= center.x else -1.0
				e.take_damage(dmg, dir)
				e.apply_stun(2.0)
				if not e.dead and not e.fly:
					e.knock_vx = dir * 150.0
				spawn_fx("hit_spark", e.body_center(), {"scale": 1.6, "mod": Color(1.0, 0.72, 0.42)})
	if boss != null and is_instance_valid(boss) and boss.active and not boss.dead and boss.pos.distance_to(center) <= radius + 76.0:
		var bdir: float = 1.0 if boss.pos.x >= center.x else -1.0
		if boss.take_damage(30.0 + 1.2 * Game.atk(), bdir) > 0.0:
			boss.apply_stun(0.45)
			hit_any = true
			spawn_fx("hit_spark", boss.mid(), {"scale": 2.4, "mod": Color(1.0, 0.72, 0.45)})
			spawn_fx("freeze_burst", boss.mid(), {"scale": 2.0, "mod": Color(1.0, 0.7, 0.4, 0.85)})
	for pr in projectiles.duplicate():
		if not bool(pr.dead) and pr.pos.distance_to(center) <= radius + 14.0:
			_projectile_burst(pr, Vector2(1.0, 1.0))
			pr.dead = true
	if pl != null:
		pl.add_energy(0.0)
	if hit_any:
		hitstop = max(hitstop, 0.065)
		Game.sfx("hit_heavy", -2.0)


func _break_wall(cw) -> void:
	if not is_instance_valid(cw) or not cw.active:
		return
	Game.set_flag("wall_" + cw.wall_id)
	crackwalls.erase(cw)
	cw.shatter()
	Game.sfx("break_wall", -2.0)
	toast("The cracked wall shatters!")
	shake = max(shake, 4.0)


func phase_touch(pl, hit_ids: Dictionary) -> void:
	var hr: Rect2 = pl.hurt_rect().grow(5.0)
	for g in gates.duplicate():
		if is_instance_valid(g) and g.active and g.gate_kind == "shift" and g.block_rect().grow(7.0).intersects(hr):
			_open_gate(g, "shift")
	for e in enemies:
		if not is_instance_valid(e) or e.dead or hit_ids.has(e.eid):
			continue
		if e.contact_rect().grow(6.0).intersects(hr):
			hit_ids[e.eid] = true
			var dir: float = 1.0 if e.pos.x >= pl.pos.x else -1.0
			e.take_damage(20.0, dir)
			spawn_fx("hit_spark", e.body_center(), {"scale": 1.25, "mod": Color(0.6, 0.86, 1.0), "flip": dir < 0.0})
			Game.sfx("enemy_hit", -7.0, 1.25)
			pl.add_energy(4.0)
			hitstop = max(hitstop, 0.035)
	if boss != null and is_instance_valid(boss) and boss.active and not boss.dead and not hit_ids.has("boss"):
		if boss.hit_rect().grow(8.0).intersects(hr):
			if boss.take_damage(20.0, 1.0 if boss.pos.x >= pl.pos.x else -1.0) > 0.0:
				hit_ids["boss"] = true
				spawn_fx("hit_spark", boss.mid(), {"scale": 2.0, "mod": Color(0.6, 0.86, 1.0)})
				Game.sfx("hit_heavy", -6.0, 1.15)
				pl.add_energy(6.0)
				hitstop = max(hitstop, 0.05)


func notify_ability_fail(idx: int, reason: String) -> void:
	hud.ability_fail(idx, reason)


# ---------------------------------------------------------------------------
# pickups, chests, pickups drops
# ---------------------------------------------------------------------------
func item_count(k: String) -> int:
	return int(Game.S.items.get(k, 0))


func item_display_name(k: String) -> String:
	if Game.WEAPONS.has(k):
		return str(Game.WEAPONS[k].name)
	if Game.ARMORS.has(k):
		return str(Game.ARMORS[k].name)
	if Game.RELICS.has(k):
		return str(Game.RELICS[k].name)
	if Game.ITEM_INFO.has(k):
		return str(Game.ITEM_INFO[k].name)
	return k.capitalize()


func spawn_pickup_drop(kind: String, pos: Vector2, vel: Vector2, value: int = 5) -> void:
	var p = Props.Pickup.new()
	p.setup(self, {"t": "pickup", "kind": kind, "x": pos.x, "y": pos.y, "vel": vel, "value": value, "delay": 0.35})
	entities.add_child(p)
	props.append(p)


func collect_pickup(p) -> void:
	p.picked = true
	p.visible = false
	p.alive = false
	var kind: String = p.kind
	var uid: String = p.uid
	if uid != "":
		if Game.flag("got_" + uid):
			return
		Game.set_flag("got_" + uid)
	match kind:
		"coin":
			Game.S.coins = int(Game.S.coins) + int(p.value)
			Game.sfx("coin", -8.0, 1.0, 0.1)
			Game.check_achievements()
		"crystal":
			Game.S.crystals = int(Game.S.crystals) + 1
			toast("Temporal Crystal (%d)" % int(Game.S.crystals))
			Game.sfx("pickup_item", -6.0, 1.25)
			spawn_fx("motes", p.pos, {"scale": 1.3, "mod": Color(0.55, 0.88, 1.0)})
		"energy":
			if player != null:
				player.add_energy(15.0)
			Game.sfx("pickup_energy", -7.0)
			spawn_fx("motes", p.pos, {"scale": 1.2, "mod": Color(0.5, 0.85, 1.0)})
		"heart":
			Game.S.hp = min(Game.max_hp(), float(Game.S.hp) + 12.0)
			Game.sfx("pickup_energy", -7.0, 0.8)
			spawn_fx("heal", p.pos + Vector2(0, 10), {"scale": 0.7})
		"lost_fragment":
			if not Game.S.fragments.has(uid):
				Game.S.fragments.append(uid)
			toast("Lost Fragment recovered (%d/7)" % Game.S.fragments.size())
			Game.sfx("pickup_item", -2.0)
			spawn_fx("temporal_explosion", p.pos, {"scale": 0.9, "mod": Color(1.0, 0.62, 0.9, 0.9)})
			Game.check_achievements()
		"time_shard":
			if not Game.S.shards.has(uid):
				Game.S.shards.append(uid)
			if player != null:
				player.add_energy(40.0)
			toast("Time Shard awakened - the hours bend to your will.")
			Game.sfx("ability_ready", -2.0)
			spawn_fx("rewind_ring", p.pos, {"scale": 1.8, "mod": Color(0.85, 0.7, 1.0, 0.9)})
		"ember_ore":
			Game.S.items["ember_ore"] = item_count("ember_ore") + 1
			toast("Ember Ore ×%d - the Blacksmith in the Burning Depths wants this." % item_count("ember_ore"))
			Game.sfx("pickup_item", -3.0, 0.9)
		"drowned_pearl":
			Game.S.items["drowned_pearl"] = item_count("drowned_pearl") + 1
			toast("Drowned Pearl ×%d - the Lost Merchant in the Drowned City covets this." % item_count("drowned_pearl"))
			Game.sfx("pickup_item", -3.0, 1.1)
		"knight_sigil":
			Game.S.items["knight_sigil"] = item_count("knight_sigil") + 1
			toast("Knight's Sigil - return it to the Last Knight in the Fractured Realm.")
			Game.sfx("pickup_item", -3.0, 0.8)


func open_chest(chest) -> void:
	if chest.opened:
		return
	chest.set_open()
	Game.set_flag("chest_" + chest.chest_id)
	var loot: Dictionary = chest.ent.get("loot", {})
	var parts: Array = []
	if loot.has("coins"):
		var c := int(loot.coins)
		Game.S.coins = int(Game.S.coins) + c
		parts.append("%d coins" % c)
	if loot.has("crystals"):
		var cr := int(loot.crystals)
		Game.S.crystals = int(Game.S.crystals) + cr
		parts.append("%d crystal%s" % [cr, "" if cr == 1 else "s"])
	if loot.has("potion_max"):
		var pm := int(loot.potion_max)
		if int(Game.S.max_potions) < 3:
			Game.S.max_potions = min(3, int(Game.S.max_potions) + pm)
			Game.S.potions = int(Game.S.max_potions)
			parts.append("Potion capacity +%d" % pm)
		else:
			Game.S.coins = int(Game.S.coins) + 150
			parts.append("150 coins")
	if loot.has("item"):
		var it := str(loot.item)
		Game.S.items[it] = 1
		var equipped_txt := ""
		if Game.WEAPONS.has(it) and it == "sword_eternal":
			Game.S.weapon = it
			equipped_txt = " (equipped)"
		elif Game.ARMORS.has(it):
			if str(Game.S.armor) == "":
				Game.S.armor = it
				equipped_txt = " (equipped)"
		elif Game.RELICS.has(it):
			if str(Game.S.relic) == "":
				Game.S.relic = it
				equipped_txt = " (equipped)"
		Game.S.hp = min(Game.max_hp(), float(Game.S.hp))
		parts.append(item_display_name(it) + equipped_txt)
	Game.sfx("chest", -2.0)
	Game.sfx("coin", -8.0, 1.2)
	spawn_fx("temporal_explosion", chest.pos + Vector2(0, -24), {"scale": 0.9, "mod": Color(1.0, 0.86, 0.5, 0.9)})
	for k in 10:
		spawn_particle("motes" if k % 2 == 0 else "embers", chest.pos + Vector2(randf_range(-10, 10), -20), Vector2(randf_range(-70, 70), randf_range(-130, -50)))
	toast("Chest opened: " + ", ".join(parts))
	Game.check_achievements()


# ---------------------------------------------------------------------------
# statues, NPCs & quests
# ---------------------------------------------------------------------------
func rest_at(statue) -> void:
	if player == null:
		return
	player.rest_full()
	Game.S.checkpoint_room = rid
	Game.S.checkpoint = [statue.pos.x + 24.0, statue.pos.y]
	Game.S.checkpoint_id = str(statue.ent.get("id", ""))
	Game.S.checkpoint_region = region
	Game.save_game()
	Game.sfx("save", -2.0)
	spawn_fx("heal", statue.pos + Vector2(0, -26), {"scale": 1.4})
	for k in 12:
		spawn_particle("motes", statue.pos + Vector2(randf_range(-16, 16), randf_range(-44, -6)), Vector2(randf_range(-20, 20), randf_range(-70, -24)), {"mod": Color(0.72, 0.9, 1.0)})
	hud.on_saved()
	toast("Progress saved - HP, energy and potions restored.")


func talk_npc(npc) -> void:
	var id: String = npc.npc_id
	var speaker := "Lyra"
	var pages: Array = []
	match id:
		"lyra":
			speaker = "Lyra"
			if rid == "lasthour_explore":
				if Game.flag("boss_lasthour"):
					pages = [
						"Nox... the bells are ringing again. Real bells. Do you hear them?",
						"The Last Hour is over. Whatever waits beyond that gate, we face it with the morning.",
					]
				else:
					pages = [
						"This is the threshold of the final hour. The Eternal King waits beyond the eastern door.",
						"Everything you have awakened - Freeze, Rewind, Break, Shift - he has spent a thousand years hoarding. None of it belongs to him.",
						"Rest at the statue. Then go and end it, Nox.",
					]
			elif not bool(Game.S.talked.get("lyra_intro", false)):
				Game.S.talked["lyra_intro"] = true
				Game.play_music("music_piano_lyra", 0.4, true, str(meta_region.music))
				pages = [
					"Nox... you're awake. The bells have been silent for a hundred years, and yet here you stand.",
					"This is the Forgotten Kingdom, where the first hour fell. The Hollow King squats upon a throne of stolen moments, and time itself is bleeding out.",
					"You carry the last Time Sword. With it you can bend the hours - the Keepers of each era hoard the pieces of the broken clock.",
					"The statue beside me remembers those who rest. Touch it and it will bind your progress.",
					"The eastern seal is held by a Time Freeze. Press Q to still the moment, and walk right through. Go, Nox. Find the Hollow King.",
				]
				toast("NEW OBJECTIVE: " + Game.objective_text())
			else:
				pages = _lyra_hint()
		"blacksmith":
			speaker = "Blacksmith"
			if Game.S.items.has("sword_tempered"):
				pages = [
					"The Tempered Time Blade still sings, eh? I can hear it from here.",
					"Keep it oiled with starlight and it will never dull. Now leave an old man to his forge.",
				]
			elif item_count("ember_ore") >= 2:
				Game.S.items["ember_ore"] = item_count("ember_ore") - 2
				Game.S.items["sword_tempered"] = 1
				Game.S.weapon = "sword_tempered"
				Game.S.quest["blacksmith"] = 2
				pages = [
					"Two shards of Ember Ore! The heart of a star that burned out too soon. Hand them here.",
					"[the anvil rings like a bell struck at midnight]",
					"There. The Tempered Time Blade. Attack 20 - she cuts deeper and truer than that old edge.",
					"Go and let the Keepers taste it.",
				]
				toast("FORGED: Tempered Time Blade (ATK 20) - equipped")
				Game.unlock("blacksmith")
				Game.sfx("chest", -2.0)
				Game.save_game()
			else:
				Game.S.quest["blacksmith"] = max(1, int(Game.S.quest.get("blacksmith", 0)))
				var need := 2 - item_count("ember_ore")
				if item_count("ember_ore") > 0:
					pages = [
						"One Ember Ore! Good eyes. But one shard is a trinket - I need two to reforge your sword.",
						"There's another shard on a high ledge past the main seal. Freeze, rewind, break, shift - use whatever the hour gives you.",
					]
				else:
					pages = [
						"Hmph. A Time Sword, and not even a good one. That edge wouldn't cut warm butter.",
						"Bring me 2 Ember Ore from these depths and I'll temper it into something the Keepers will remember. They glow like coals - you can't miss them.",
						"Short on luck? The Lost Merchant in the Drowned City sells a shard, if you have the coin.",
					]
					toast("SIDE QUEST: Bring 2 Ember Ore to the Blacksmith (%d/2)" % item_count("ember_ore"))
		"merchant":
			speaker = "Lost Merchant"
			if not Game.flag("merchant_met"):
				Game.set_flag("merchant_met")
				Game.S.quest["merchant"] = max(1, int(Game.S.quest.get("merchant", 0)))
				pages = [
					"Oh! A customer - and not a drowned thing wearing a customer's face. Welcome to my little stall at the end of the world.",
					"I trade in curiosities. Bring me a Drowned Pearl and I'll brew you a tonic that lets you carry one more potion.",
					"The pearls glint on the high ledges of this city. A Time Shift - F - will carry you through the seals that guard them.",
				]
			elif item_count("drowned_pearl") >= 1 and not Game.flag("merchant_pearls_done"):
				Game.S.items["drowned_pearl"] = item_count("drowned_pearl") - 1
				Game.set_flag("merchant_pearls_done")
				Game.S.quest["merchant"] = 2
				var reward_txt := ""
				if int(Game.S.max_potions) < 3:
					Game.S.max_potions = min(3, int(Game.S.max_potions) + 1)
					Game.S.potions = int(Game.S.max_potions)
					reward_txt = "Potion capacity increased! You can now carry %d potions." % int(Game.S.max_potions)
					toast("Potion capacity +1 (max %d)" % int(Game.S.max_potions))
				else:
					Game.S.coins = int(Game.S.coins) + 150
					reward_txt = "You already carry all the potions a body can hold - so take 150 coins instead."
					toast("+150 coins")
				pages = [
					"A Drowned Pearl! Still wet with a century of tide. A pleasure doing business.",
					"[he uncorks a vial that smells of storms] " + reward_txt,
					"Safe travels, living coin. Try not to spend yourself all at once.",
				]
				Game.sfx("chest", -3.0)
			elif Game.flag("merchant_pearls_done"):
				pages = [
					"Back again? The tide hasn't swallowed me yet. Business is slow, what with everyone being drowned.",
					"Keep an eye out for the Saint below. He hoards hours like a miser hoards coins - especially other people's.",
				]
			else:
				pages = [
					"No pearl yet? Look to the high ledges, friend. Shift through the teal seals and you'll find it.",
					"A pearl for a potion - that's the fairest trade at the end of the world.",
				]
			# Ember Ore offer (fallback for the Blacksmith quest)
			if not Game.flag("merchant_ore_sold") and not Game.S.items.has("sword_tempered") and item_count("ember_ore") < 2 and int(Game.S.coins) >= 120:
				Game.S.coins = int(Game.S.coins) - 120
				Game.S.items["ember_ore"] = item_count("ember_ore") + 1
				Game.set_flag("merchant_ore_sold")
				pages.append("And look here - an Ember Ore shard, still warm. 120 coins, and it's yours. The Blacksmith in the Burning Depths will know what to do with it.")
				toast("Bought Ember Ore for 120 coins (%d/2)" % item_count("ember_ore"))
				Game.sfx("coin", -4.0)
		"last_knight":
			speaker = "Last Knight"
			if Game.flag("knight_blessing"):
				pages = [
					"The Knight's Oath is in your blade now. I can see it - a second edge, thin as a vow.",
					"Finish it, Timebearer. My order and I will hold the door until the hour turns.",
				]
			elif item_count("knight_sigil") >= 1:
				Game.S.items["knight_sigil"] = item_count("knight_sigil") - 1
				Game.set_flag("knight_blessing")
				Game.S.quest["knight"] = 2
				Game.S.hp = min(Game.max_hp(), float(Game.S.hp) + 25.0)
				pages = [
					"...the Sigil of my order. You truly walked the broken causeway and returned with it.",
					"Then receive the Knight's Oath. A blade bound by vow cuts deeper than one bound by steel. Your attack rises by 3.",
					"Go to the Last Hour, Nox. End the Eternal King's vigil.",
				]
				toast("KNIGHT'S OATH: Attack +3 permanently")
				Game.sfx("ability_ready", -2.0)
				Game.save_game()
			else:
				Game.S.quest["knight"] = max(1, int(Game.S.quest.get("knight", 0)))
				pages = [
					"Hold, traveler. I am what remains of the Order of the Clock. The rest of us... the rest of us are minutes now.",
					"Our Sigil fell when the axis broke. It lies somewhere in this Fractured Realm, guarded by a seal of two natures.",
					"Bring it to me and I will teach your sword the Knight's Oath. A blade bound by vow cuts deeper than one bound by steel.",
				]
				toast("SIDE QUEST: Recover the Knight's Sigil in the Fractured Realm")
	var portrait := "portrait_" + ("knight" if id == "last_knight" else id)
	hud.open_dialogue(speaker, portrait, pages)


func _lyra_hint() -> Array:
	match Game.next_boss_region():
		"forgotten":
			return [
				"The Hollow King's throne lies past the eastern vault, beyond that Freeze seal.",
				"Remember: Time Freeze stops foes and their projectiles - and frozen enemies shatter under a heavier blow.",
			]
		"forest":
			return [
				"The Eternal Forest lies east of here. Its Keeper, the Root Mother, buries trespassers in thorns.",
				"Your new Rewind (E) turns back the last three seconds - your wounds with them. Step through purple seals with it, and it can undo a fatal mistake.",
			]
		"depths":
			return [
				"The Burning Depths are next. The Iron Devourer eats steel and time-blessed flesh alike.",
				"Time Break (R) shatters seals of fracture, cracked walls, projectiles - and frozen foes. It will stagger even a Keeper.",
			]
		"frozen":
			return [
				"An age of ice holds the Frost Widow. She weaves the cold into blades.",
				"Time Shift (F) lets you walk straight through enemies and seals as if you were a rumor. Use wisely - it costs much.",
			]
		"drowned":
			return [
				"The Drowned City waits beneath the tide, and the Abyssal Saint waits beneath the city.",
				"Every Keeper you defeat loosens the clock's grip. A Time Shard in the Last Hour could restore much of your strength.",
			]
		"fractured":
			return [
				"The Fractured Realm is where cause and consequence came undone. The Timeless One lives there - outside of moments.",
				"Seek the Last Knight in that realm. Broken as he is, his oath still holds power.",
			]
		"lasthour":
			return [
				"The Last Hour, Nox. The Eternal King is waiting, and he has had a thousand years to prepare.",
				"Rest at the statue. Bring potions. And do not let him touch you - his crown is heavy with stolen time.",
			]
	return ["The Keepers are silent. The bells are ringing, Nox. Go home - through the Hour Gate in the Last Hour."]


# ---------------------------------------------------------------------------
# callbacks from actors
# ---------------------------------------------------------------------------
func on_enemy_killed(enemy, silent: bool) -> void:
	Game.S.kills = int(Game.S.kills) + 1
	var c: Vector2 = enemy.body_center()
	spawn_fx("death_motes", c, {"scale": 1.0, "mod": Color(0.85, 0.85, 1.0, 0.95)})
	if not silent:
		for k in 6:
			spawn_particle("motes" if k % 2 == 0 else "embers", c, Vector2(randf_range(-80, 80), randf_range(-110, -20)), {"mod": Color(0.85, 0.8, 1.0)})
		Game.sfx("enemy_die", -6.0, 1.0, 0.08)
		var idx: int = max(0, DIRS.find(region))
		for k in _rng.randi_range(2, 4):
			spawn_pickup_drop("coin", enemy.pos + Vector2(0, -14), Vector2(_rng.randf_range(-80, 80), _rng.randf_range(-170, -90)), 3 + idx)
		var r := _rng.randf()
		if r < 0.10:
			spawn_pickup_drop("crystal", enemy.pos + Vector2(0, -14), Vector2(_rng.randf_range(-40, 40), -150.0), 1)
		elif r < 0.20 and float(Game.S.hp) < Game.max_hp():
			spawn_pickup_drop("heart", enemy.pos + Vector2(0, -14), Vector2(_rng.randf_range(-40, 40), -150.0), 1)
		elif r < 0.44:
			spawn_pickup_drop("energy", enemy.pos + Vector2(0, -14), Vector2(_rng.randf_range(-40, 40), -150.0), 1)
	Game.check_achievements()


func on_boss_phase2(b) -> void:
	Game.play_music("music_boss_p2", 0.25)
	toast("The Keeper's fury awakens!")
	hud.on_boss_phase(2, b)


func on_boss_defeated(b) -> void:
	var key: String = b.boss_key
	Game.set_flag("boss_" + region)
	Game.S.coins = int(Game.S.coins) + 200
	var bname: String = str(b.info.get("name", Game.BOSS_NAMES.get(key, key)))
	toast("%s defeated!  +200 coins" % bname)
	var unlock = meta_region.get("unlock", null)
	if unlock != null and str(unlock) != "":
		Game.apply_unlock(str(unlock))
	if not boss_fight_damaged:
		Game.unlock("untouchable")
	Game.unlock(key)
	Game.check_achievements()
	for p in props:
		if is_instance_valid(p) and p.has_meta("hidden_until"):
			p.visible = true
			p.remove_meta("hidden_until")
			spawn_fx("temporal_explosion", p.pos + Vector2(0, -28), {"scale": 1.6, "mod": Color(0.8, 0.7, 1.0, 0.9)})
	shake = max(shake, 6.0)
	spawn_fx("temporal_explosion", b.mid(), {"scale": 2.4, "mod": Color(1.0, 0.86, 0.6, 1.0)})
	Game.play_music(str(meta_region.music), 1.2)
	Game.save_game()
	hud.on_boss_defeated()


func on_player_hurt(dmg: float, from_enemy: bool) -> void:
	if boss != null and is_instance_valid(boss) and boss.active and not boss.dead:
		boss_fight_damaged = true
	if from_enemy and player != null:
		spawn_fx("hit_spark", player.mid(), {"scale": 1.4, "mod": Color(1.0, 0.35, 0.35)})
		for k in 4:
			spawn_particle("embers", player.mid(), Vector2(randf_range(-90, 90), randf_range(-110, -20)), {"mod": Color(1.0, 0.5, 0.45)})
		shake = max(shake, 4.0)
	if hud != null:
		hud.on_hurt(dmg)


func on_player_died() -> void:
	Game.S.deaths = int(Game.S.deaths) + 1
	respawn_timer = 1.35
	shake = max(shake, 5.0)
	spawn_fx("death_motes", player.mid(), {"scale": 1.8, "mod": Color(0.8, 0.85, 1.0, 0.9)})


func _do_respawn() -> void:
	var croom := str(Game.S.checkpoint_room)
	if croom == "" or not Game.rooms_data.rooms.has(croom):
		croom = "forgotten_explore"
	var cp: Array = Game.S.checkpoint
	var cpos := Vector2(float(cp[0]), float(cp[1]))
	Game.S.hp = Game.max_hp()
	Game.S.energy = Game.max_energy()
	Game.S.potions = int(Game.S.max_potions)
	if croom == rid and room.kind != "boss" and player != null:
		player.revive_at(cpos, true)
		spawn_fx("heal", cpos + Vector2(0, -20), {"scale": 1.6})
		Game.sfx("respawn", -2.0)
		hud.on_respawned()
	else:
		start(croom, cpos, true, 1)
		Game.sfx("respawn", -2.0)
		hud.on_respawned()


func on_player_heal() -> void:
	if player != null:
		for k in 5:
			spawn_particle("motes", player.mid() + Vector2(randf_range(-10, 10), randf_range(-16, 12)), Vector2(randf_range(-16, 16), randf_range(-50, -20)), {"mod": Color(0.6, 1.0, 0.7)})
