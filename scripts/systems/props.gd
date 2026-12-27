extends Node2D
## World props: statue, npc, chest, gate, crackwall, portal, boss door, exit zone, pickups.
## Each prop is a child of the y-sorted entity container. `pos` is the node position:
## feet / baseline for props, centre for pickups.

class Prop extends Node2D:
	var world = null
	var ent: Dictionary = {}
	var pos := Vector2.ZERO
	var radius := 34.0
	var prop_kind := ""
	var alive := true

	func setup(w, e: Dictionary) -> void:
		world = w
		ent = e
		pos = Vector2(float(e.get("x", 0.0)), float(e.get("y", 0.0)))
		position = pos

	func tick(_dt: float) -> void:
		pass

	func get_prompt() -> String:
		return ""

	func interact(_w) -> void:
		pass

	func _anim(spr: Sprite2D, anim_frames: int, cols: int, fps: float) -> void:
		spr.hframes = max(1, cols)
		spr.vframes = max(1, int(ceil(anim_frames / float(max(1, cols)))))
		spr.frame = int(world.time * fps) % anim_frames


# ---------------------------------------------------------------------------
class Statue extends Prop:
	var spr: Sprite2D
	var glow_t := 0.0

	func setup(w, e: Dictionary) -> void:
		super.setup(w, e)
		radius = 40.0
		prop_kind = "statue"
		spr = Sprite2D.new()
		spr.texture = Game.tex("props/save_statue")
		spr.centered = false
		spr.position = Vector2(-16, -48)
		add_child(spr)

	func tick(dt: float) -> void:
		glow_t += dt
		_anim(spr, 4, 4, 5.0)
		spr.modulate = Color(1, 1, 1).lerp(Color(1.3, 1.3, 1.5), 0.5 + 0.5 * sin(glow_t * 2.0))

	func get_prompt() -> String:
		return "Rest at the Save Statue"

	func interact(w) -> void:
		w.rest_at(self)


# ---------------------------------------------------------------------------
class Npc extends Prop:
	var npc_id := ""
	var spr: Sprite2D
	var frames := 4
	var fps := 6.0
	var bob := 0.0

	func setup(w, e: Dictionary) -> void:
		super.setup(w, e)
		npc_id = str(e.get("id", "lyra"))
		radius = 42.0
		prop_kind = "npc"
		spr = Sprite2D.new()
		spr.centered = false
		spr.position = Vector2(-24, -64)
		match npc_id:
			"lyra":
				spr.texture = Game.tex("chars/lyra_idle")
				frames = 6
				fps = 8.0
			"blacksmith":
				spr.texture = Game.tex("chars/npc_blacksmith")
			"merchant":
				spr.texture = Game.tex("chars/npc_merchant")
			_:
				spr.texture = Game.tex("chars/npc_knight")
		spr.hframes = frames
		spr.vframes = 1
		spr.flip_h = true
		add_child(spr)

	func tick(dt: float) -> void:
		_anim(spr, frames, frames, fps)
		var pl = world.player
		if pl != null:
			if pl.pos.x > pos.x + 6.0:
				spr.flip_h = true
			elif pl.pos.x < pos.x - 6.0:
				spr.flip_h = false

	func get_prompt() -> String:
		match npc_id:
			"lyra": return "Talk to Lyra"
			"blacksmith": return "Talk to the Blacksmith"
			"merchant": return "Talk to the Lost Merchant"
			_: return "Talk to the Last Knight"

	func interact(w) -> void:
		w.talk_npc(self)


# ---------------------------------------------------------------------------
class Chest extends Prop:
	var spr: Sprite2D
	var opened := false
	var chest_id := ""

	func setup(w, e: Dictionary) -> void:
		super.setup(w, e)
		radius = 34.0
		prop_kind = "chest"
		chest_id = str(e.get("id", "chest"))
		opened = Game.flag("chest_" + chest_id)
		spr = Sprite2D.new()
		spr.texture = Game.tex("props/chest")
		spr.hframes = 2
		spr.vframes = 1
		spr.frame = 1 if opened else 0
		spr.centered = false
		spr.position = Vector2(-16, -32)
		add_child(spr)

	func set_open() -> void:
		opened = true
		spr.frame = 1

	func get_prompt() -> String:
		return "" if opened else "Open Chest"

	func interact(w) -> void:
		if not opened:
			w.open_chest(self)


# ---------------------------------------------------------------------------
class Gate extends Prop:
	var gate_kind := "freeze"
	var gate_id := ""
	var spr: Sprite2D
	var blocks_phase := true
	var active := true

	func setup(w, e: Dictionary) -> void:
		super.setup(w, e)
		radius = 0.0
		prop_kind = "gate"
		gate_kind = str(e.get("kind", "freeze"))
		gate_id = str(e.get("id", "gate"))
		blocks_phase = gate_kind != "shift"
		# ent x,y = top-left of the 16 x 48 gate
		pos = Vector2(float(e.x) + 8.0, float(e.y) + float(e.get("h", 48)))
		position = pos
		spr = Sprite2D.new()
		spr.texture = Game.tex("props/gate_" + gate_kind)
		spr.hframes = 4
		spr.vframes = 1
		spr.centered = false
		spr.position = Vector2(-8, -48)
		add_child(spr)
		w.blockers.append(self)
		w.gates.append(self)

	func tick(_dt: float) -> void:
		_anim(spr, 4, 4, 6.0)
		var pulse := 0.5 + 0.5 * sin(world.time * 3.0 + pos.x * 0.05)
		spr.modulate = Color(1, 1, 1).lerp(Color(1.25, 1.25, 1.35), pulse)

	func block_rect() -> Rect2:
		return Rect2(pos.x - 8.0, pos.y - 48.0, 16.0, 48.0)

	func center() -> Vector2:
		return Vector2(pos.x, pos.y - 24.0)

	func open(by: String = "") -> void:
		if not active:
			return
		active = false
		world.blockers.erase(self)
		var fx_pos := center()
		match gate_kind:
			"freeze": world.spawn_fx("freeze_burst", fx_pos, {"scale": 1.6})
			"rewind": world.spawn_fx("rewind_ring", fx_pos, {"scale": 1.2})
			"break": world.spawn_fx("break_shockwave", fx_pos, {"scale": 1.2})
			_: world.spawn_fx("shift_phase", fx_pos, {"scale": 1.2})
		for i in 8:
			world.spawn_particle(["motes", "frost", "embers"][i % 3], fx_pos, Vector2(randf_range(-70, 70), randf_range(-90, 20)))
		alive = false
		queue_free()


# ---------------------------------------------------------------------------
class Crackwall extends Prop:
	var wall_id := ""
	var w_px := 16.0
	var h_px := 48.0
	var blocks_phase := true
	var active := true
	var spr: Sprite2D

	func setup(w, e: Dictionary) -> void:
		super.setup(w, e)
		radius = 0.0
		prop_kind = "crackwall"
		wall_id = str(e.get("id", "wall"))
		w_px = float(e.get("w", 16))
		h_px = float(e.get("h", 48))
		pos = Vector2(float(e.x) + w_px * 0.5, float(e.y) + h_px)
		position = pos
		# bake the visual from the tileset crack tiles (52 / 53)
		var atlas: Image = Game.img("tiles/" + str(w.region))
		var rows := int(h_px / 16.0)
		var cols := int(w_px / 16.0)
		var im := Image.create_empty(cols * 16, rows * 16, false, Image.FORMAT_RGBA8)
		for ry in rows:
			for cx in cols:
				var tid: int = 52 if ((ry + cx) % 2 == 0) else 53
				im.blit_rect(atlas, Rect2i((tid % 16) * 16, (tid / 16) * 16, 16, 16), Vector2i(cx * 16, ry * 16))
		spr = Sprite2D.new()
		spr.texture = ImageTexture.create_from_image(im)
		spr.centered = false
		spr.position = Vector2(-w_px * 0.5, -h_px)
		add_child(spr)
		w.blockers.append(self)
		w.crackwalls.append(self)

	func block_rect() -> Rect2:
		return Rect2(pos.x - w_px * 0.5, pos.y - h_px, w_px, h_px)

	func center() -> Vector2:
		return Vector2(pos.x, pos.y - h_px * 0.5)

	func shatter() -> void:
		if not active:
			return
		active = false
		world.blockers.erase(self)
		var c := center()
		world.spawn_fx("break_shockwave", c, {"scale": 1.2})
		for i in 10:
			world.spawn_particle("dust", c + Vector2(randf_range(-8, 8), randf_range(-16, 16)), Vector2(randf_range(-90, 90), randf_range(-120, -20)))
		alive = false
		queue_free()


# ---------------------------------------------------------------------------
class Portal extends Prop:
	var spr: Sprite2D
	var target := ""
	var label := ""
	var requires := ""

	func setup(w, e: Dictionary) -> void:
		super.setup(w, e)
		radius = 46.0
		prop_kind = "portal"
		target = str(e.get("to", ""))
		label = str(e.get("label", ""))
		requires = str(e.get("requires", ""))
		spr = Sprite2D.new()
		spr.texture = Game.tex("props/portal")
		spr.hframes = 6
		spr.vframes = 1
		spr.centered = false
		spr.position = Vector2(-20, -56)
		add_child(spr)

	func tick(dt: float) -> void:
		_anim(spr, 6, 6, 9.0)
		if randf() < dt * 4.0:
			world.spawn_fx("motes", pos + Vector2(randf_range(-16, 16), randf_range(-52, -8)), {"vel": Vector2(0, -18), "life": 0.7, "fade_out": 0.4})

	func get_prompt() -> String:
		return "Enter the Hour Gate" + ("  (%s)" % label if label != "" else "")

	func interact(w) -> void:
		w.use_portal(self)


# ---------------------------------------------------------------------------
class BossDoor extends Prop:
	var target := ""
	var label := ""

	func setup(w, e: Dictionary) -> void:
		super.setup(w, e)
		radius = 36.0
		prop_kind = "bossdoor"
		target = str(e.get("to", ""))
		label = str(e.get("label", ""))
		# small animated sigil so the door reads clearly
		var fx = Sprite2D.new()
		fx.texture = Game.tex("props/portal")
		fx.hframes = 6
		fx.vframes = 1
		fx.centered = false
		fx.scale = Vector2(0.5, 0.5)
		fx.position = Vector2(-10, -20)
		fx.modulate = Color(1.0, 0.85, 0.5, 0.85)
		fx.name = "Sigil"
		add_child(fx)

	func tick(_dt: float) -> void:
		var s := get_node_or_null("Sigil")
		if s != null:
			s.frame = int(world.time * 8.0) % 6

	func get_prompt() -> String:
		return "Enter: " + label

	func interact(w) -> void:
		w.enter_boss_room(self)


# ---------------------------------------------------------------------------
class ExitZone extends Prop:
	var rect := Rect2()
	var target := ""

	func setup(w, e: Dictionary) -> void:
		super.setup(w, e)
		prop_kind = "exit"
		var r: Array = e.get("rect", [0, 0, 16, 16])
		rect = Rect2(float(r[0]), float(r[1]), float(r[2]), float(r[3]))
		target = str(e.get("to", ""))
		position = Vector2.ZERO
		pos = Vector2.ZERO


# ---------------------------------------------------------------------------
const PICKUP_DEFS := {
	"coin": {"tex": "props/coin", "size": 12, "fps": 8.0, "magnet": true},
	"crystal": {"tex": "props/temporal_crystal", "size": 16, "fps": 6.0, "magnet": true},
	"energy": {"tex": "props/pickup_energy", "size": 12, "fps": 8.0, "magnet": true},
	"heart": {"tex": "props/pickup_health", "size": 12, "fps": 8.0, "magnet": true},
	"lost_fragment": {"tex": "props/lost_fragment", "size": 16, "fps": 6.0, "magnet": true},
	"time_shard": {"tex": "props/time_shard", "size": 16, "fps": 6.0, "magnet": true},
	"ember_ore": {"tex": "props/ember_ore", "size": 16, "fps": 6.0, "magnet": true},
	"drowned_pearl": {"tex": "props/drowned_pearl", "size": 16, "fps": 6.0, "magnet": true},
	"knight_sigil": {"tex": "props/knight_sigil", "size": 16, "fps": 6.0, "magnet": true},
}


class Pickup extends Prop:
	var kind := "coin"
	var uid := ""
	var value := 5
	var spr: Sprite2D
	var bob := 0.0
	var vel := Vector2.ZERO
	var picked := false
	var collect_delay := 0.0

	func setup(w, e: Dictionary) -> void:
		super.setup(w, e)
		prop_kind = "pickup"
		kind = str(e.get("kind", "coin"))
		uid = str(e.get("uid", ""))
		value = int(e.get("value", 5))
		collect_delay = float(e.get("delay", 0.0))
		radius = 0.0
		bob = randf() * TAU
		var def: Dictionary = PICKUP_DEFS.get(kind, PICKUP_DEFS["coin"])
		spr = Sprite2D.new()
		spr.texture = Game.tex(def.tex)
		spr.hframes = 4
		spr.vframes = 1
		add_child(spr)
		if e.has("vel"):
			vel = e.vel

	func tick(dt: float) -> void:
		if picked:
			return
		if collect_delay > 0.0:
			collect_delay -= dt
		bob += dt
		_anim(spr, 4, 4, float(PICKUP_DEFS.get(kind, PICKUP_DEFS["coin"]).fps))
		spr.position.y = sin(bob * 3.0) * 1.6
		if vel != Vector2.ZERO:
			vel.y += 520.0 * dt
			pos += vel * dt
			# simple floor stop for drops
			if world.point_solid(pos.x, pos.y + 6.0) and vel.y > 0.0:
				pos.y = floor((pos.y + 6.0) / 16.0) * 16.0 - 6.0
				vel = Vector2.ZERO
			position = pos
		var pl = world.player
		if pl == null or not pl.is_alive() or collect_delay > 0.0:
			return
		var target: Vector2 = pl.pos + Vector2(0, -16)
		var d: float = pos.distance_to(target)
		var magnet: float = 56.0 if kind in ["coin", "crystal", "energy", "heart"] else 46.0
		if d < magnet:
			var spd: float = 140.0 + (magnet - d) * 6.0
			pos = pos.move_toward(target, spd * dt)
			position = pos
			if d < 14.0:
				picked = true
				world.collect_pickup(self)
