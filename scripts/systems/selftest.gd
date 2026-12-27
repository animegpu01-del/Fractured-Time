extends Node
## Automated self-test:  godot --headless --path <repo root> -- --selftest
## Drives the real game code (World, HUD, menus, boss/enemy AI) with deterministic
## input (Game.sim_*) and checks state transitions.

const STEP := 1.0 / 60.0
const EnemyS := preload("res://scripts/enemies/enemy.gd")
const BossS := preload("res://scripts/bosses/boss.gd")

var main = null
var world = null
var checks := 0
var fails := 0


func check(cond: bool, label: String) -> void:
	checks += 1
	if cond:
		print("  ok   " + label)
	else:
		fails += 1
		print("  FAIL " + label)
		push_error("SELFTEST FAIL: " + label)


func approx(a: float, b: float, eps: float = 2.0) -> bool:
	return abs(a - b) <= eps


func steps(n: int) -> void:
	for i in n:
		world.step(STEP)
		Game.sim_clear_pressed()


func hold_steps(n: int, actions: Array) -> void:
	for a in actions:
		Game.sim_hold(a, true)
	for i in n:
		world.step(STEP)
		Game.sim_clear_pressed()
	for a in actions:
		Game.sim_hold(a, false)


func tap_steps(action: String, n: int = 2) -> void:
	Game.sim_tap(action)
	for i in n:
		world.step(STEP)
		Game.sim_clear_pressed()


func place(pos: Vector2) -> void:
	Game.sim_reset()
	world.player.revive_at(pos, false)
	world.player.history.clear()
	world.player.invuln = 0.0
	steps(3)


func wait(sec: float) -> void:
	await get_tree().create_timer(sec).timeout


func tap_hud(action: String, delay: float = 0.16) -> void:
	# wait out any UI input guard, then deliver a one-frame simulated tap
	if delay > 0.0:
		await get_tree().create_timer(delay).timeout
	Game.sim_tap(action)
	await get_tree().process_frame
	await get_tree().process_frame
	Game.sim_clear_pressed()
	await get_tree().process_frame


func _click_menu(mp: Vector2) -> void:
	# deliver a left mouse click in logical 640x360 coordinates to the front-end menu
	await get_tree().process_frame
	await get_tree().process_frame
	var ev := InputEventMouseButton.new()
	ev.button_index = MOUSE_BUTTON_LEFT
	ev.pressed = true
	ev.position = mp
	ev.global_position = mp
	main.menu._gui_input(ev)


func _click_hud(mp: Vector2) -> void:
	# deliver a left mouse click in logical 640x360 coordinates to the in-game HUD
	await get_tree().process_frame
	await get_tree().process_frame
	var ev := InputEventMouseButton.new()
	ev.button_index = MOUSE_BUTTON_LEFT
	ev.pressed = true
	ev.position = mp
	ev.global_position = mp
	world.hud._gui_input(ev)


func _bus_lin(bus_name: String) -> float:
	var idx := AudioServer.get_bus_index(bus_name)
	if idx < 0:
		return -1.0
	return db_to_linear(AudioServer.get_bus_volume_db(idx))


func find_enemy(eid: String):
	for e in world.enemies:
		if is_instance_valid(e) and e.eid == eid:
			return e
	return null


func find_prop(kind: String, id: String = ""):
	for p in world.props:
		if is_instance_valid(p) and p.prop_kind == kind:
			if id == "" or str(p.ent.get("id", "")) == id:
				return p
	return null


func _stand_left_of(e) -> void:
	# keep NOX planted just left of the sparring target (absorbs knockback drift in tests)
	var x2: float = clampf(e.pos.x - 26.0, 372.0, 592.0)
	world.player.pos = Vector2(x2, 304.0)
	world.player.position = world.player.pos
	world.player.vel = Vector2.ZERO
	world.player.facing = 1


func _combo_to(target: int, e) -> void:
	# wait for the late cancel window of the current swing, queue the next attack, let it begin
	var guard := 0
	while guard < 120:
		guard += 1
		_stand_left_of(e)
		if world.player.state == "attack" and world.player.attack_combo == target - 1 and world.player.state_t > 0.11:
			break
		world.step(STEP)
		Game.sim_clear_pressed()
	_stand_left_of(e)
	Game.sim_tap("attack")
	guard = 0
	while guard < 120:
		if world.player.state == "attack" and world.player.attack_combo == target:
			break
		guard += 1
		world.step(STEP)
		Game.sim_clear_pressed()
		_stand_left_of(e)


# ===========================================================================
func run() -> int:
	print("=== FRACTURED TIME SELFTEST ===")
	main._open_menu()
	await _test_assets()
	await _test_state()
	await _test_world_basics()
	await _test_combat()
	await _test_abilities()
	await _test_hud()
	await _test_quests()
	await _test_boss()
	await _test_death()
	await _test_all_keeps_and_ending()
	await _test_sandbox()
	await _test_regressions()
	_cleanup()
	print("=== SELFTEST RESULT: %d checks, %d failures ===" % [checks, fails])
	return 0 if fails == 0 else 1


# ===========================================================================
func _test_assets() -> void:
	print("[assets]")
	check(Game.rooms_data.get("rooms", {}).size() == 14, "levels/*/*.json provide 14 rooms")
	check(Game.rooms_data.get("regions", {}).size() == 7, "levels/*/*.json provide 7 regions")
	check(Game.meta.get("bosses", {}).size() == 7, "levels/meta.json has 7 bosses")
	check(Game.REGION_ORDER.size() == 7, "REGION_ORDER has 7 regions")
	for r in Game.REGION_ORDER:
		var reg: Dictionary = Game.rooms_data.regions.get(r, {})
		check(str(reg.get("boss", "")) != "" and str(reg.get("accent", "")) != "" and str(reg.get("music", "")) != "", "region meta: " + r)
		check(Game.rooms_data.rooms.has(r + "_explore") and Game.rooms_data.rooms.has(r + "_boss"), "rooms exist: " + r)
	# ---- textures
	var tex_list: Array = []
	for r in Game.REGION_ORDER:
		tex_list.append("tiles/" + r)
		for i in 4:
			tex_list.append("bg/%s_L%d" % [r, i])
	for n in ["idle", "walk", "run", "jump", "fall", "landing", "double_jump", "dash", "sword_attack", "sword_combo", "damage", "death", "respawn", "time_freeze", "time_rewind", "time_break", "time_shift"]:
		tex_list.append("nox/" + n)
	for n in ["lyra_idle", "lyra_walk", "lyra_cast", "npc_blacksmith", "npc_merchant", "npc_knight"]:
		tex_list.append("chars/" + n)
	for k in EnemyS.KINDS.keys():
		tex_list.append("enemies/" + str(k))
	for k in BossS.AI.keys():
		tex_list.append("bosses/" + str(k))
	for n in ["ancient_key", "armor_boots", "armor_cloak", "armor_plate", "checkpoint", "chest", "coin", "drowned_pearl", "ember_ore", "gate_break", "gate_freeze", "gate_rewind", "gate_shift", "health_potion", "knight_sigil", "lost_fragment", "pickup_energy", "pickup_health", "portal", "relic_compass", "relic_eye", "save_statue", "sword_eternal", "sword_tempered", "sword_time", "temporal_crystal", "time_shard"]:
		tex_list.append("props/" + n)
	for n in ["vfx_sword_trail", "vfx_hit_spark", "vfx_death_motes", "vfx_heal", "vfx_freeze_burst", "vfx_rewind_ring", "vfx_shift_phase", "vfx_break_shockwave", "vfx_temporal_explosion", "vfx_projectile_orb", "vfx_projectile_timebolt", "vfx_boss_slam", "vfx_boss_nova", "vfx_dust", "vfx_embers", "vfx_frost", "vfx_motes"]:
		tex_list.append("vfx/" + n)
	for n in ["logo", "emblem", "panel_dark", "panel_ornate", "panel_inset", "panel_card", "btn_normal", "btn_hover", "btn_pressed", "btn_disabled", "slot", "slot_empty", "slot_selected", "bar_frame_health", "bar_frame_energy", "bar_fill_hp", "bar_fill_energy", "bar_fill_boss", "bar_fill_cd", "boss_bar_frame", "ic_potion", "ic_fragment", "ic_crystal", "ic_coin", "ic_lock", "ic_star", "ic_skull", "ic_key", "ic_clock", "ic_heart", "ic_hourglass", "ic_map", "ic_scroll", "ic_gear", "ic_sword", "ic_armor", "ic_relic", "portrait_nox", "portrait_lyra", "portrait_blacksmith", "portrait_merchant", "portrait_knight", "ability_freeze", "ability_freeze_locked", "ability_rewind", "ability_rewind_locked", "ability_break", "ability_break_locked", "ability_shift", "ability_shift_locked"]:
		tex_list.append("ui/" + n)
	var missing: Array = []
	for rel in tex_list:
		if not ResourceLoader.exists(Game.art_path(str(rel))):
			missing.append(rel)
	check(missing.is_empty(), "all %d required textures exist%s" % [tex_list.size(), "" if missing.is_empty() else " (missing: %s)" % str(missing)])
	# ---- audio
	var aud: Array = ["music_menu", "music_ending", "music_piano_lyra", "music_boss", "music_boss_p2"]
	for r in Game.REGION_ORDER:
		aud.append("music_" + str(r))
		aud.append("amb_" + str(r))
	for s in ["ability_ready", "boss_die", "boss_nova", "boss_phase", "boss_projectile", "boss_roar", "boss_slam", "break", "break_wall", "chest", "coin", "dash", "death", "denied", "double_jump", "enemy_die", "enemy_hit", "freeze", "gate_open", "hit_heavy", "hurt", "jump", "land", "pickup_energy", "pickup_item", "portal", "potion", "respawn", "rewind", "save", "shift", "swing_1", "swing_2", "swing_3", "ui_back", "ui_close", "ui_move", "ui_open", "ui_select"]:
		aud.append("sfx_" + s)
	var miss_aud: Array = []
	for a in aud:
		if not ResourceLoader.exists("res://assets/audio/" + str(a) + ".wav"):
			miss_aud.append(a)
	check(miss_aud.is_empty(), "all %d audio files exist%s" % [aud.size(), "" if miss_aud.is_empty() else " (missing: %s)" % str(miss_aud)])
	check(Game.font != null and Game.text_w("FRACTURED", 10) > 20.0, "pixel font loaded and measuring")
	# styleboxes / helpers
	check(Game.sb("panel_ornate") != null and Game.tex("ui/logo") != null, "UI helpers resolve textures")
	check(EnemyS.KINDS.size() == 21, "21 enemy kinds")
	check(BossS.AI.size() == 7, "7 boss definitions")


func _test_state() -> void:
	print("[state & saves]")
	for i in 3:
		Game.delete_slot(i + 1)
	Game.new_game(3)
	check(int(Game.S.slot) == 3 and str(Game.S.room) == "forgotten_explore", "new_game defaults")
	check(Game.has_ability("freeze") and not Game.has_ability("rewind") and not Game.has_ability("break") and not Game.has_ability("shift"), "starts with Freeze only")
	check(approx(Game.atk(), 12.0, 0.01) and approx(Game.max_hp(), 100.0, 0.01) and approx(Game.max_energy(), 100.0, 0.01), "base stats: 12 ATK / 100 HP / 100 energy")
	check(int(Game.S.potions) == 2 and int(Game.S.max_potions) == 2, "2 starting potions")
	check(Game.S.achievements.has("awakening"), "awakening achievement granted")
	check(Game.objective_text().contains("Hollow King"), "objective points at the Hollow King")
	Game.S.coins = 77
	Game.S.items["armor_cloak"] = 1
	Game.S.armor = "armor_cloak"
	Game.set_flag("boss_forgotten")
	Game.S.abilities["rewind"] = true
	Game.S.quest["blacksmith"] = 1
	check(Game.save_game(), "save_game() writes slot")
	check(Game.has_slot(3) and Game.latest_slot() == 3, "slot listed as latest")
	Game.new_game(1)
	check(Game.load_slot(3), "load_slot(3)")
	check(int(Game.S.coins) == 77 and str(Game.S.armor) == "armor_cloak" and Game.flag("boss_forgotten") and Game.has_ability("rewind") and int(Game.S.quest["blacksmith"]) == 1, "save state restored")
	check(approx(Game.max_hp(), 115.0, 0.01), "Warden's Cloak adds +15 max HP")
	check(Game.objective_text().contains("Root Mother"), "objective advances to Root Mother")
	# derived stats
	Game.S.items["armor_plate"] = 1; Game.S.armor = "armor_plate"
	check(approx(Game.dmg_taken_mult(), 0.8, 0.001), "Chrono Plate: -20% damage taken")
	Game.S.items["armor_boots"] = 1; Game.S.armor = "armor_boots"
	check(approx(Game.speed_mult(), 1.1, 0.001) and approx(Game.dash_cd_mult(), 0.7, 0.001), "Fleetstep Boots: speed +10%, dash cd -30%")
	Game.S.items["relic_eye"] = 1; Game.S.relic = "relic_eye"
	check(approx(Game.energy_gain_mult(), 1.2, 0.001), "Eye of Aeons: +20% energy gain")
	Game.S.items["relic_compass"] = 1; Game.S.relic = "relic_compass"
	check(approx(Game.energy_regen_mult(), 1.1, 0.001), "Fractured Compass: +10% energy regen")
	# settings
	var old_master := int(Game.settings.master)
	Game.settings.master = 55
	Game.save_settings()
	Game.settings.master = 10
	Game._load_settings()
	check(int(Game.settings.master) == 55, "settings persist to disk")
	Game.settings.master = old_master
	Game.save_settings()
	# equipment fallbacks
	Game.S.items.erase("armor_plate")
	check(not Game.owned_armors().has("armor_plate") and Game.owned_armors().has("armor_cloak"), "owned_armors reflects inventory")
	Game.delete_slot(3)
	Game.delete_slot(1)


# ===========================================================================
func _test_world_basics() -> void:
	print("[world basics & movement]")
	Game.new_game(3)
	Game.S.room = "forgotten_explore"
	Game.sim_reset()
	main._start_world()
	world = main.world
	check(world != null and world.rid == "forgotten_explore", "world started in forgotten_explore")
	check(world.hud != null and world.touch != null and main.menu != null and not main.menu.visible, "hud/touch attached, menu hidden")
	world.god_mode = true
	check(world.W == 40 and world.H == 23, "room dimensions 40x23")
	check(world.enemies.size() == 4, "4 enemies spawned (got %d)" % world.enemies.size())
	check(world.props.size() >= 15, "props spawned (%d)" % world.props.size())
	check(world.gates.size() == 1, "1 freeze gate present")
	check(world.player != null and world.player.is_alive(), "player spawned")
	check(not world.rect_solid(Rect2(80, 290, 12, 12)), "spawn area is free")
	check(world.cell_solid(20, 19) and world.cell_solid(10, 20), "floor row is solid")
	check(Game.S.visited.has("forgotten_explore"), "room marked visited")
	check(Game.music_name == "music_forgotten", "region music playing (%s)" % Game.music_name)
	check(Game.amb_name == "amb_forgotten", "region ambience playing (%s)" % Game.amb_name)
	check(world.bg_layers.size() == 4, "4 parallax background layers")
	world.god_mode = true
	# open stretch of ground east of the raised dais (cols 23..28, x 368..464)
	place(Vector2(380, 304))
	steps(8)
	check(world.player.on_ground and approx(world.player.pos.y, 304.0, 0.5), "player stands on floor y=304 (y=%.1f)" % world.player.pos.y)
	# run right
	var x0: float = world.player.pos.x
	hold_steps(28, ["move_right"])
	check(world.player.pos.x > x0 + 25.0, "runs right (dx=%.1f)" % (world.player.pos.x - x0))
	check(world.player.anim_sheet == "run" or world.player.anim_sheet == "walk", "run animation active (%s)" % world.player.anim_sheet)
	hold_steps(14, ["move_left"])
	check(world.player.facing == -1, "faces left when moving left")
	steps(20)
	# jump + double jump
	place(Vector2(380, 304))
	steps(4)
	Game.sim_tap("jump")
	steps(2)
	check(world.player.pos.y < 301.0 and world.player.vel.y < 0.0, "jump rises (y=%.1f vy=%.1f)" % [world.player.pos.y, world.player.vel.y])
	steps(8)
	check(world.player.air_jumps == 1, "one air jump available")
	Game.sim_tap("jump")
	steps(2)
	check(world.player.air_jumps == 0 and world.player.anim_sheet == "double_jump", "double jump activates (anim=%s)" % world.player.anim_sheet)
	steps(80)
	check(world.player.on_ground, "lands after double jump")
	# dash (face right first: a neutral dash keeps the facing direction)
	place(Vector2(380, 304))
	world.player.facing = 1
	steps(4)
	var dx0: float = world.player.pos.x
	Game.sim_tap("dash")
	steps(2)
	check(world.player.state == "dash", "dash state starts")
	steps(12)
	check(world.player.state == "normal" and world.player.pos.x > dx0 + 30.0, "dash moves ~50px and ends (dx=%.1f)" % (world.player.pos.x - dx0))
	check(world.player.dash_cd > 0.0, "dash cooldown running")
	# pause flag freezes stepping
	var px: float = world.player.pos.x
	world.paused = true
	Game.sim_hold("move_right", true)
	await get_tree().create_timer(0.15).timeout
	Game.sim_hold("move_right", false)
	check(approx(world.player.pos.x, px, 0.5), "world.paused halts simulation")
	world.paused = false


func _test_combat() -> void:
	print("[combat]")
	world.start("forgotten_explore", Vector2(380, 304))
	world.god_mode = true
	Game.S.energy = 50.0
	Game.S.weapon = "sword_time"
	Game.set_flag("knight_blessing", false)
	var e = find_enemy("forgotten_squire2")
	check(e != null, "found target enemy (forgotten_squire2)")
	# freeze other enemies out of the way by moving the fight to the far right of the room
	place(Vector2(584.0, 304.0))
	e.pos = Vector2(608.0, 304.0)
	e.l = 580.0
	e.rr = 636.0
	e.mode = "idle"; e.mode_t = 0.0; e.cd = 9.0; e.knock_vx = 0.0; e.frozen = 0.0
	# park every other enemy out of reach so stray kills can't pollute the assertions
	var park_x := 60.0
	for o in world.enemies:
		if o != e:
			o.frozen = 999.0
			o.pos = Vector2(park_x, 288.0)
			o.position = o.pos
			park_x += 24.0
	world.player.facing = 1
	var k0: int = int(Game.S.kills)
	var hp0: float = e.hp
	var en0: float = float(Game.S.energy)
	Game.sim_tap("attack")
	steps(8)
	check(e.hp < hp0, "sword hit damages enemy (%.0f -> %.0f)" % [hp0, e.hp])
	check(approx(hp0 - e.hp, 12.0, 0.5), "first combo hit deals ATK (12) damage (dealt %.0f)" % (hp0 - e.hp))
	check(float(Game.S.energy) > en0 + 5.5, "sword hit restores +6 energy (%.1f -> %.1f)" % [en0, float(Game.S.energy)])
	# chain into combo hits 2 and 3 (hit-stop pauses the swing, so the helper waits for the window)
	_combo_to(1, e)
	check(world.player.state == "attack" and world.player.attack_combo == 1, "combo hit 2 starts (combo=%d)" % world.player.attack_combo)
	_combo_to(2, e)
	check(world.player.state == "attack" and world.player.attack_combo == 2, "combo finisher starts (combo=%d)" % world.player.attack_combo)
	check(world.player.anim_sheet == "sword_combo", "finisher uses sword_combo animation")
	for i in 34:
		_stand_left_of(e)
		world.step(STEP)
		Game.sim_clear_pressed()
	check(e.dead or e.hp < hp0 - 30.0, "3-hit combo deals heavy damage (hp=%.0f, dead=%s)" % [e.hp, str(e.dead)])
	steps(30)
	# finish the enemy off with more attacks
	var guard := 0
	while not e.dead and guard < 160:
		guard += 1
		_stand_left_of(e)
		if world.player.state == "normal":
			Game.sim_tap("attack")
		world.step(STEP)
		Game.sim_clear_pressed()
	check(e.dead, "enemy defeated after repeated strikes")
	check(int(Game.S.kills) == k0 + 1, "kill counter incremented (%d -> %d)" % [k0, int(Game.S.kills)])
	check(Game.S.achievements.has("first_blood"), "First Blood achievement")
	var drops: Array = []
	for p in world.props:
		if is_instance_valid(p) and p.prop_kind == "pickup" and p.uid == "" and not p.picked:
			drops.append(p)
	check(drops.size() >= 1, "enemy dropped loot (%d pickups)" % drops.size())
	steps(80)
	var coins0: int = int(Game.S.coins)
	for p in drops:
		if is_instance_valid(p) and p.prop_kind == "pickup" and not p.picked and p.kind == "coin" and float(Game.S.coins) == float(coins0):
			world.player.revive_at(Vector2(p.pos.x, 304.0), false)
			world.player.invuln = 0.0
			steps(70)
	check(int(Game.S.coins) > coins0, "coin drop auto-collected (%d -> %d)" % [coins0, int(Game.S.coins)])
	# taking damage
	world.god_mode = false
	world.player.revive_at(Vector2(300, 304), false)
	steps(4)
	world.player.invuln = 0.0
	var hp1: float = float(Game.S.hp)
	var ok: bool = world.player.take_damage(20.0, 260.0)
	check(ok and approx(float(Game.S.hp), hp1 - 20.0, 0.6) and world.player.state == "hurt" and world.player.invuln > 0.5, "player takes damage, hurt state, i-frames (hp %.0f -> %.0f)" % [hp1, float(Game.S.hp)])
	check(not world.player.take_damage(20.0, 260.0), "i-frames block follow-up damage")
	check(world.hud.hurt_t > 0.0, "HUD damage flash triggered")
	world.god_mode = true
	steps(20)


func _test_abilities() -> void:
	print("[abilities: Freeze / Rewind / Break / Shift]")
	# ---------- FREEZE
	world.start("forgotten_explore", Vector2(440, 304))
	world.god_mode = true
	Game.S.energy = 100.0
	place(Vector2(440.0, 304.0))
	check(world.gates.size() == 1 and find_prop("gate", "forgotten_main") != null, "freeze seal blocks the eastern vault")
	var sq = find_enemy("forgotten_squire2")
	sq.pos = Vector2(384.0, 304.0)
	sq.frozen = 0.0
	Game.sim_tap("ability_1")
	steps(14)
	check(Game.flag("gate_forgotten_main") and world.gates.size() == 0, "Time Freeze opens the Freeze seal")
	check(float(Game.S.energy) > 73.0 and float(Game.S.energy) < 79.0, "Freeze costs 25 energy (energy=%.1f)" % float(Game.S.energy))
	check(world.freeze_flash > 0.2, "freeze screen flash active")
	check(sq.frozen > 3.2, "nearby enemy frozen (~4s, frozen=%.2f)" % sq.frozen)
	check(world.player.ab_cd[0] > 5.0, "Freeze cooldown running (%.1fs)" % world.player.ab_cd[0])
	steps(6)   # let the cast animation finish (0.30s)
	check(world.player.state == "normal", "Freeze cast animation finishes")
	# cooldown rejection
	var e_before: float = float(Game.S.energy)
	Game.sim_tap("ability_1")
	steps(2)
	check(world.player.state == "normal" and world.hud.fail_idx == 0 and world.hud.fail_reason == "cooldown", "ability on cooldown is rejected with feedback")
	check(float(Game.S.energy) >= e_before - 0.01, "failed cast costs no energy")
	# frozen damage bonus +25%
	var hp0: float = sq.hp
	world.player_melee(Rect2(sq.pos.x - 20.0, sq.pos.y - 42.0, 70.0, 44.0), 12.0, 1, world.player, {}, false)
	check(approx(hp0 - sq.hp, 15.0, 0.6), "frozen enemy takes +25%% damage (dealt %.0f)" % (hp0 - sq.hp))
	steps(4)
	# frozen projectiles stop
	world.spawn_projectile(Vector2(360, 250), Vector2(120, 0), 5.0, "enemy", {"color": Color(1, 0.7, 0.3)})
	steps(4)
	check(world.projectiles.size() == 1, "projectile spawned")
	var pr: Dictionary = world.projectiles[0]
	pr.frozen = 2.0
	var prx: float = pr.pos.x
	steps(10)
	check(approx(float(pr.pos.x), prx, 0.01), "frozen projectile hangs in place")
	pr.dead = true
	steps(2)
	# frozen enemy thaw & resume
	sq.frozen = 0.05
	steps(6)
	check(sq.frozen <= 0.0 or sq.dead, "frozen timer thaws enemy")
	# ---------- REWIND
	world.start("forest_explore", Vector2(200, 304))
	world.god_mode = true
	Game.S.abilities["rewind"] = true
	Game.S.energy = 100.0
	Game.S.hp = 100.0
	place(Vector2(200.0, 304.0))
	steps(14)
	hold_steps(12, ["move_right"])
	Game.S.hp = 60.0
	steps(12)
	var moved_x: float = world.player.pos.x
	Game.sim_tap("ability_2")
	steps(4)
	check(world.player.state == "rewind", "Time Rewind enters rewind state")
	check(world.player.invuln > 0.2, "Rewind grants invulnerability")
	steps(30)
	check(world.player.state == "normal", "Rewind completes")
	check(world.player.pos.x < moved_x - 8.0, "Rewind restores past position (%.1f <- %.1f)" % [world.player.pos.x, moved_x])
	check(float(Game.S.hp) > 95.0, "Rewind restores HP (hp=%.0f)" % float(Game.S.hp))
	check(float(Game.S.energy) < 70.0 and float(Game.S.energy) > 62.0, "Rewind costs 35 energy (energy=%.1f)" % float(Game.S.energy))
	# rewind seal
	check(find_prop("gate", "forest_main") != null, "rewind seal present")
	Game.S.energy = 100.0
	world.player.ab_cd[1] = 0.0
	place(Vector2(440.0, 304.0))
	steps(8)
	Game.sim_tap("ability_2")
	steps(36)
	check(Game.flag("gate_forest_main"), "Rewind opens the Rewind seal")
	# ---------- BREAK
	world.start("depths_explore", Vector2(440, 304))
	world.god_mode = true
	Game.S.abilities["break"] = true
	Game.S.energy = 100.0
	place(Vector2(440.0, 304.0))
	var golem = find_enemy("depths_golem1")
	var g_hp0: float = golem.hp
	check(find_prop("gate", "depths_main") != null, "fracture seal present")
	Game.sim_tap("ability_3")
	steps(14)
	check(Game.flag("gate_depths_main"), "Time Break opens the Fracture seal")
	check(float(Game.S.energy) > 59.0 and float(Game.S.energy) < 65.0, "Break costs 40 energy (energy=%.1f)" % float(Game.S.energy))
	check(golem.hp < g_hp0 - 40.0 or golem.dead, "Break shockwave damages nearby enemy (%.0f -> %.0f)" % [g_hp0, golem.hp])
	check(golem.stun > 1.2 or golem.dead, "Break staggers enemy (stun=%.2f)" % golem.stun)
	steps(4)
	# crackwall + break seal
	world.start("drowned_explore", Vector2(470, 304))
	world.god_mode = true
	Game.S.abilities["break"] = true
	Game.S.energy = 100.0
	place(Vector2(470.0, 304.0))
	check(world.crackwalls.size() == 1, "cracked wall present in Drowned City")
	Game.sim_tap("ability_3")
	steps(14)
	check(Game.flag("wall_drowned_crack1") and world.crackwalls.size() == 0, "Break shatters the cracked wall")
	check(Game.flag("gate_drowned_gate_b"), "Break opens adjacent fracture seal")
	steps(3)
	# frozen enemy shatters under Break
	var thrall = find_enemy("drowned_thrall2")
	thrall.apply_freeze(4.0)
	world.player.revive_at(thrall.pos + Vector2(-30.0, 0.0), false)
	world.player.invuln = 0.0
	world.break_shockwave(thrall.body_center(), 92.0, world.player)
	check(thrall.dead, "Break shatters a frozen enemy instantly")
	# ---------- SHIFT
	world.start("frozen_explore", Vector2(440, 304))
	world.god_mode = true
	Game.S.abilities["shift"] = true
	Game.S.energy = 100.0
	place(Vector2(440.0, 304.0))
	check(find_prop("gate", "frozen_main") != null, "phase seal present")
	Game.sim_tap("ability_4")
	steps(3)
	check(world.player.state == "phase", "Time Shift enters phase state")
	steps(22)
	check(Game.flag("gate_frozen_main"), "Shift passes through & opens the Phase seal")
	check(world.player.pos.x > 500.0, "Shift dashes through the seal (x=%.1f)" % world.player.pos.x)
	check(float(Game.S.energy) > 53.0 and float(Game.S.energy) < 61.0, "Shift costs 45 energy (energy=%.1f)" % float(Game.S.energy))
	steps(20)
	# locked ability feedback (fresh game has only Freeze)
	Game.new_game(3)
	world.start("forgotten_explore", Vector2(200, 304))
	world.god_mode = true
	place(Vector2(200.0, 304.0))
	Game.sim_tap("ability_3")
	steps(2)
	check(world.hud.fail_idx == 2 and world.hud.fail_reason == "locked" and world.player.state == "normal", "locked ability rejected with feedback")


# ===========================================================================
func _test_hud() -> void:
	print("[HUD, menus & popups]")
	Game.sim_reset()
	Game.new_game(3)
	Game.S.room = "forgotten_explore"
	Game.S.abilities["rewind"] = true
	Game.S.abilities["break"] = true
	Game.S.abilities["shift"] = true
	main._start_world()
	world = main.world
	world.god_mode = true
	world.start("forgotten_explore", Vector2(140, 304))
	world.god_mode = true
	Game.awaken_queue.clear()
	Game.toasts.clear()
	await wait(0.3)
	check(world.hud.screen == "game" and not world.paused, "HUD starts in game screen")
	var nt0: int = world.hud.toasts.size()
	Game.toast("Test toast")
	await wait(0.1)
	check(world.hud.toasts.size() == nt0 + 1 and str(world.hud.toasts[world.hud.toasts.size() - 1].text) == "Test toast", "toasts are picked up by the HUD")
	# inventory / tabs (tap_hud waits out the 0.12s input guard between presses)
	await tap_hud("inventory", 0.05)
	check(world.paused and world.hud.screen == "pause" and world.hud.tab == 0, "Inventory hotkey opens pause on Inventory tab")
	await tap_hud("move_right")
	check(world.hud.tab == 1, "Tab switch to Equipment")
	await tap_hud("move_down")
	check(world.hud.equip_sel == 1, "Equipment slot selection moves")
	# cycling equipment: own cloak, select armor slot -> cycles to cloak
	Game.S.items["armor_cloak"] = 1
	await tap_hud("move_right")
	check(str(Game.S.armor) == "armor_cloak", "cycling armor equips owned cloak")
	await tap_hud("move_right")
	check(str(Game.S.armor) == "", "cycling wraps back to no armor")
	await tap_hud("map")
	check(world.hud.tab == 2, "Map hotkey switches to Map tab")
	await tap_hud("quests")
	check(world.hud.tab == 3, "Quests hotkey switches to Quests tab")
	await tap_hud("pause")
	check(world.hud.screen == "game" and not world.paused, "Esc closes pause and resumes world")
	# system tab + save + settings
	await tap_hud("pause", 0.08)
	check(world.hud.screen == "pause" and world.hud.tab == 4, "Pause opens on System tab")
	await tap_hud("move_down")
	check(world.hud.sys_sel == 1, "System menu navigation (Save Game)")
	await tap_hud("accept")
	check(world.hud.msg_t > 0.0 and Game.has_slot(3), "Save Game writes the slot and shows confirmation")
	await tap_hud("move_down")
	check(world.hud.sys_sel == 2, "System menu navigation (Settings)")
	await tap_hud("accept")
	check(world.hud.in_settings, "Settings panel opens from pause")
	var m0 := int(Game.settings.master)
	await tap_hud("move_left")
	check(int(Game.settings.master) == max(0, m0 - 5), "Master volume slider steps down")
	await tap_hud("move_right")
	check(int(Game.settings.master) == m0, "Master volume slider steps up")
	for i in 4:
		await tap_hud("move_down")
	check(world.hud.set_sel == 4, "Settings navigation reaches Screen Shake")
	var sh0: bool = bool(Game.settings.shake)
	await tap_hud("accept")
	check(bool(Game.settings.shake) != sh0, "Screen Shake toggle works in pause settings")
	await tap_hud("accept")
	check(bool(Game.settings.shake) == sh0, "Screen Shake toggled back")
	await tap_hud("back")
	check(not world.hud.in_settings, "Esc/back leaves settings")
	await tap_hud("pause")
	check(world.hud.screen == "game" and not world.paused, "Pause closed after settings")
	await wait(0.15)
	# awakening popup
	Game.awaken_queue.append("rewind")
	await wait(0.25)
	check(world.hud.screen == "awaken" and str(world.hud.awaken_kind) == "rewind" and world.paused, "Awakening popup opens and pauses world")
	await wait(0.5)
	await tap_hud("accept", 0.02)
	check(world.hud.screen == "game" and not world.paused, "Awakening popup dismissed")
	await wait(0.25)
	# dialogue advance by input
	world.start("forgotten_explore", Vector2(120, 304))
	world.god_mode = true
	Game.awaken_queue.clear()
	await wait(0.25)
	var lyra = find_prop("npc", "lyra")
	world.talk_npc(lyra)
	check(world.hud.screen == "dialogue" and world.in_dialogue, "dialogue opens and freezes world")
	await wait(0.3)
	await tap_hud("interact", 0.02)
	check(world.hud.dlg_page == 1, "dialogue advances with Interact")
	world.hud.dlg_page = world.hud.dlg_pages.size() - 1
	await tap_hud("interact", 0.02)
	check(world.hud.screen == "game" and not world.in_dialogue, "last dialogue page closes dialogue")
	await wait(0.2)
	# touch overlay + synthesized action events (non-sim input path)
	Game.sim_reset()
	Game.sim_mode = false
	Game.settings.touch = "on"
	world.touch.refresh()
	await wait(0.15)
	check(world.touch.visible, "touch overlay visible when enabled")
	world.player.revive_at(Vector2(140, 304), false)
	await wait(0.15)
	var tx0: float = world.player.pos.x
	world.touch._down(-1, Vector2(120, 300))
	await wait(0.35)
	check(Input.is_action_pressed("move_right"), "touch button synthesizes action press")
	check(world.player.pos.x > tx0 + 5.0, "touch movement drives the player (dx=%.1f)" % (world.player.pos.x - tx0))
	world.touch._up(-1)
	await wait(0.1)
	check(not Input.is_action_pressed("move_right"), "touch button release clears action")
	Game.settings.touch = "auto"
	world.touch.refresh()
	Game.sim_mode = true
	await wait(0.15)
	check(not world.touch.visible, "touch overlay hidden when disabled")
	Game.sim_clear_pressed()


func _drain_dialogue(max_pages: int = 12) -> int:
	var n := 0
	while world.hud.screen == "dialogue" and n < max_pages:
		await wait(0.26)
		await tap_hud("interact")
		n += 1
	await wait(0.12)
	return n


func _test_quests() -> void:
	print("[NPCs, dialogue & side quests]")
	Game.sim_reset()
	# fresh conversation state: the HUD test already spoke to Lyra once
	Game.S.talked.clear()
	world.start("forgotten_explore", Vector2(140, 304))
	world.god_mode = true
	Game.awaken_queue.clear()
	await wait(0.25)
	# --- Lyra
	place(Vector2(126, 304))
	steps(3)
	check(world.prompt_text == "Talk to Lyra", "interact prompt detects Lyra ('%s')" % world.prompt_text)
	Game.sim_tap("interact")
	steps(2)
	check(world.hud.screen == "dialogue" and str(world.hud.dlg_speaker) == "Lyra", "interact opens Lyra dialogue")
	check(bool(Game.S.talked.get("lyra_intro", false)), "lyra_intro flag stored")
	check(Game.music_name == "music_piano_lyra" and Game.music_base == "music_forgotten", "first Lyra talk plays piano theme over base music (%s / %s)" % [Game.music_name, Game.music_base])
	check(world.hud.dlg_pages.size() == 5 and world.hud.dlg_portrait == "portrait_lyra", "Lyra intro has 5 pages + portrait")
	var gp := await _drain_dialogue()
	check(gp == 5 and world.hud.screen == "game" and not world.in_dialogue, "Lyra dialogue finishes after 5 advances (%d)" % gp)
	world.talk_npc(find_prop("npc", "lyra"))
	check(world.hud.screen == "dialogue" and world.hud.dlg_pages.size() == 2, "second Lyra talk gives region hints")
	await _drain_dialogue()
	# --- Blacksmith (Burning Depths)
	world.start("depths_explore", Vector2(120, 304))
	world.god_mode = true
	await wait(0.25)
	var bs = find_prop("npc", "blacksmith")
	world.talk_npc(bs)
	check(world.hud.dlg_pages.size() == 3 and int(Game.S.quest["blacksmith"]) == 1, "Blacksmith asks for 2 Ember Ore")
	await _drain_dialogue()
	Game.S.items["ember_ore"] = 1
	world.talk_npc(bs)
	check(not Game.S.items.has("sword_tempered") and world.hud.dlg_pages.size() == 2, "Blacksmith refuses with only 1 Ember Ore")
	await _drain_dialogue()
	Game.S.items["ember_ore"] = 2
	Game.S.coins = 50
	world.talk_npc(bs)
	check(Game.S.items.has("sword_tempered") and str(Game.S.weapon) == "sword_tempered", "Blacksmith forges the Tempered Time Blade")
	check(int(Game.S.items.get("ember_ore", 0)) == 0, "2 Ember Ore consumed")
	check(approx(Game.atk(), 20.0, 0.01), "Tempered Blade ATK 20 (atk=%.0f)" % Game.atk())
	check(int(Game.S.quest["blacksmith"]) == 2 and Game.S.achievements.has("blacksmith"), "Blacksmith quest complete + achievement")
	check(world.hud.dlg_pages.size() == 4, "forge dialogue plays (4 pages)")
	await _drain_dialogue()
	world.talk_npc(bs)
	check(world.hud.dlg_pages.size() == 2, "Blacksmith follow-up dialogue after forging")
	await _drain_dialogue()
	# --- Lost Merchant (Drowned City)
	world.start("drowned_explore", Vector2(120, 304))
	world.god_mode = true
	await wait(0.25)
	var mer = find_prop("npc", "merchant")
	world.talk_npc(mer)
	check(Game.flag("merchant_met") and int(Game.S.quest["merchant"]) == 1, "Merchant introduced")
	check(str(world.hud.dlg_speaker) == "Lost Merchant" and world.hud.dlg_pages.size() == 3, "Merchant intro dialogue (3 pages)")
	await _drain_dialogue()
	var mp0: int = int(Game.S.max_potions)
	Game.S.items["drowned_pearl"] = 1
	world.talk_npc(mer)
	check(Game.flag("merchant_pearls_done") and int(Game.S.quest["merchant"]) == 2, "Merchant pearl trade completes quest")
	check(int(Game.S.items.get("drowned_pearl", 0)) == 0, "Drowned Pearl consumed")
	check(int(Game.S.max_potions) == min(3, mp0 + 1), "Potion capacity +1 from Merchant (%d -> %d)" % [mp0, int(Game.S.max_potions)])
	check(world.hud.dlg_pages.size() == 3, "Merchant trade dialogue (3 pages)")
	await _drain_dialogue()
	# --- Last Knight (Fractured Realm)
	world.start("fractured_explore", Vector2(120, 304))
	world.god_mode = true
	await wait(0.25)
	var kn = find_prop("npc", "last_knight")
	world.talk_npc(kn)
	check(str(world.hud.dlg_speaker) == "Last Knight" and world.hud.dlg_portrait == "portrait_knight", "Last Knight dialogue with valid portrait")
	check(int(Game.S.quest["knight"]) == 1 and world.hud.dlg_pages.size() == 3, "Last Knight asks for the Sigil")
	await _drain_dialogue()
	var atk0: float = Game.atk()
	Game.S.items["knight_sigil"] = 1
	world.talk_npc(kn)
	check(Game.flag("knight_blessing") and int(Game.S.quest["knight"]) == 2, "Knight's Oath granted")
	check(approx(Game.atk(), atk0 + 3.0, 0.01), "Knight's Oath grants permanent +3 ATK (%.0f -> %.0f)" % [atk0, Game.atk()])
	check(int(Game.S.items.get("knight_sigil", 0)) == 0, "Knight's Sigil consumed")
	await _drain_dialogue()
	# --- Lyra at the Last Hour
	world.start("lasthour_explore", Vector2(120, 304))
	world.god_mode = true
	await wait(0.25)
	var lyra2 = find_prop("npc", "lyra")
	world.talk_npc(lyra2)
	check(world.hud.dlg_pages.size() == 3 and world.hud.dlg_speaker == "Lyra", "Lyra waits at the Last Hour")
	await _drain_dialogue()
	# --- chests & pickups via interaction
	world.start("forgotten_explore", Vector2(120, 304))
	world.god_mode = true
	Game.S.coins = 0
	Game.S.crystals = 0
	Game.S.items.erase("relic_compass")
	Game.S.relic = ""
	world.player.revive_at(Vector2(528, 304), false)
	world.player.invuln = 0.0
	steps(5)   # let nearby floor coins auto-collect before measuring the chest
	var chest = find_prop("chest", "forgotten_c2")
	check(world.prompt_text == "Open Chest", "chest prompt shown ('%s')" % world.prompt_text)
	var coins_b: int = int(Game.S.coins)
	var crys_b: int = int(Game.S.crystals)
	Game.sim_tap("interact")
	steps(2)
	check(Game.flag("chest_forgotten_c2") and chest.opened, "chest opens via interact")
	check(int(Game.S.coins) - coins_b == 60 and int(Game.S.crystals) - crys_b == 2, "chest loot granted (coins +%d, crystals +%d)" % [int(Game.S.coins) - coins_b, int(Game.S.crystals) - crys_b])
	check(Game.chest_count() == 1, "chest counter = 1")
	world.talk_npc(find_prop("npc", "lyra"))
	await _drain_dialogue()
	# static pickup persistence (lost fragment)
	world.start("forgotten_explore", Vector2(60, 304))
	world.god_mode = true
	var frag = null
	for p in world.props:
		if is_instance_valid(p) and p.prop_kind == "pickup" and p.uid == "frag_forgotten":
			frag = p
	check(frag != null, "lost_fragment pickup exists")
	if frag != null:
		world.player.revive_at(Vector2(frag.pos.x, frag.pos.y + 26.0), false)
		world.player.invuln = 0.0
		steps(40)
	check(Game.S.fragments.has("frag_forgotten"), "lost fragment collected")
	world.start("forgotten_explore", Vector2(60, 304))
	world.god_mode = true
	var frag2 = null
	for p in world.props:
		if is_instance_valid(p) and p.prop_kind == "pickup" and p.uid == "frag_forgotten":
			frag2 = p
	check(frag2 == null, "collected fragment does not respawn")
	# portal locked / open prompt is validated in boss test


# ===========================================================================
func _test_boss() -> void:
	print("[boss: Hollow King]")
	Game.sim_reset()
	Game.S.flags.erase("boss_forgotten")
	Game.S.flags.erase("untouchable")
	Game.S.achievements.erase("hollow_king")
	Game.S.achievements.erase("untouchable")
	Game.S.abilities["rewind"] = false
	Game.S.weapon = "sword_time"
	Game.S.energy = 100.0
	Game.S.hp = 100.0
	world.start("forgotten_boss", Vector2(88, 304))
	world.god_mode = true
	check(world.room.kind == "boss" and world.boss != null, "boss spawned in throne room")
	check(not world.boss.active and world.boss.state == "dormant", "boss dormant before trigger")
	steps(6)
	check(not world.boss.active, "dormant boss ignores player at entrance")
	world.player.revive_at(Vector2(170, 304), false)
	steps(3)
	check(world.boss.active and world.boss.state == "intro", "boss awakens when player advances")
	check(Game.music_name == "music_boss", "boss music starts (%s)" % Game.music_name)
	check(world.hud.boss_intro_t > 0.0 and str(world.hud.boss_intro_name) == "The Hollow King", "boss intro splash")
	steps(50)
	check(world.boss.state == "idle", "boss idle after intro (%s)" % world.boss.state)
	check(is_equal_approx(world.boss.hp, world.boss.max_hp) and approx(world.boss.max_hp, 420.0, 0.1), "Hollow King has 420 HP")
	# melee damage from the player
	place(world.boss.pos + Vector2(-42, 0))
	world.player.facing = 1
	var hp0: float = world.boss.hp
	Game.sim_tap("attack")
	steps(8)
	check(world.boss.hp < hp0, "sword damages boss (%.0f -> %.0f)" % [hp0, world.boss.hp])
	steps(22)
	# freeze diminishing returns on boss
	world.boss.frozen = 0.0
	world.boss.freeze_uses = 0
	var f0: bool = world.boss.apply_freeze(2.5)
	var d1: float = world.boss.frozen
	world.boss.frozen = 0.0
	var f1: bool = world.boss.apply_freeze(2.5)
	var d2: float = world.boss.frozen
	world.boss.frozen = 0.0
	var f2: bool = world.boss.apply_freeze(2.5)
	var d3: float = world.boss.frozen
	check(f0 and f1 and f2 and approx(d1, 2.5, 0.01) and approx(d2, 1.25, 0.01) and approx(d3, 0.625, 0.01), "boss freeze durations diminish (%.2f, %.2f, %.2f)" % [d1, d2, d3])
	world.boss.frozen = 0.0
	steps(3)
	# phase 2
	world.boss.take_damage(world.boss.max_hp * 0.55, 1.0)
	check(world.boss.phase == 2 and world.boss.invuln and world.boss.state == "phase", "boss enters phase 2 at 50% HP")
	check(Game.music_name == "music_boss_p2", "phase 2 music switches (%s)" % Game.music_name)
	check(world.boss.take_damage(50.0, 1.0) == 0.0, "boss is invulnerable during phase shift")
	steps(60)
	check(not world.boss.invuln and world.boss.state == "idle", "boss vulnerable after phase shift (%s)" % world.boss.state)
	# stagger via Break-style stun
	world.boss.apply_stun(0.45)
	check(world.boss.stagger > 0.0, "boss can be staggered")
	steps(32)
	# defeat
	Game.S.coins = 0
	world.boss.take_damage(99999.0, 1.0)
	check(world.boss.dead and world.boss.state == "defeat", "boss defeated")
	check(Game.flag("boss_forgotten") and Game.S.achievements.has("hollow_king"), "boss flag + Keeper achievement")
	check(Game.S.achievements.has("untouchable"), "Untouchable achievement (no damage taken)")
	check(int(Game.S.coins) == 200, "boss rewards +200 coins (%d)" % int(Game.S.coins))
	check(Game.has_ability("rewind") and Game.awaken_queue.has("rewind"), "Rewind unlocked and queued for awakening popup")
	check(Game.music_name == "music_forgotten", "music returns to region theme (%s)" % Game.music_name)
	var portal = find_prop("portal")
	check(portal != null and portal.visible, "Hour Gate portal revealed")
	check(world.hud.boss_intro_t == 0.0, "boss intro splash cleared")
	steps(140)
	# portal prompt + use
	world.player.revive_at(Vector2(540, 304), false)
	steps(3)
	check(world.prompt_text.contains("Hour Gate"), "portal prompt shown ('%s')" % world.prompt_text)
	Game.sim_tap("interact")
	steps(2)
	check(world.rid == "forest_explore" and Game.S.region == "forest", "portal leads to Eternal Forest (rid=%s)" % world.rid)
	check(Game.S.visited.has("forest_explore") and Game.flag("boss_forgotten"), "next region visited and flags kept")
	world.god_mode = true
	# re-enter the cleared boss room through the boss door, then leave via the exit zone
	world.start("forgotten_explore", Vector2(568, 304))
	world.god_mode = true
	steps(3)
	var bd = find_prop("bossdoor", "forgotten_bossdoor")
	check(bd != null, "boss door present in explore room")
	world.enter_boss_room(bd)
	check(world.rid == "forgotten_boss" and world.boss == null, "defeated boss does not respawn")
	var portal2 = find_prop("portal")
	check(portal2 != null and portal2.visible, "portal open on re-entry")
	world.god_mode = true
	world.player.revive_at(Vector2(66, 304), false)
	world.god_mode = true
	hold_steps(24, ["move_left"])
	check(world.rid == "forgotten_explore" and world.player.pos.x > 480.0 and world.player.pos.x < 596.0, "exit zone returns to explore room (rid=%s x=%.0f)" % [world.rid, world.player.pos.x])


func _test_death() -> void:
	print("[statues, death & respawn]")
	Game.sim_reset()
	world.start("forest_explore", Vector2(120, 304))
	world.god_mode = true
	steps(3)
	Game.S.energy = 10.0
	Game.S.potions = 0
	Game.S.hp = 55.0
	var statue = find_prop("statue", "forest")
	check(statue != null, "save statue present")
	world.rest_at(statue)
	check(Game.S.checkpoint_room == "forest_explore" and approx(float(Game.S.checkpoint[0]), statue.pos.x + 24.0, 0.1), "statue sets checkpoint")
	check(float(Game.S.hp) == Game.max_hp() and float(Game.S.energy) == Game.max_energy() and int(Game.S.potions) == int(Game.S.max_potions), "statue restores HP, energy & potions")
	check(world.hud.saved_t > 0.0, "saved flash shown")
	var info: Dictionary = Game.slot_info(3)
	check(str(info.get("checkpoint_room", "")) == "forest_explore" and str(info.get("checkpoint_id", "")) == "forest", "rest autosaves checkpoint to disk")
	# movement restore after rest (world remains playable)
	world.player.revive_at(Vector2(200, 304), false)
	steps(4)
	check(world.player.is_alive() and world.player.on_ground, "player active after resting")
	# pit fall (god mode must be off: the void respects no invulnerability)
	world.god_mode = false
	var hp1: float = float(Game.S.hp)
	world.player.pit_fall()
	check(float(Game.S.hp) <= hp1 - 14.5 and approx(world.player.pos.x, 200.0, 0.5), "pit fall costs 15 HP and returns to safe ground (hp=%.0f)" % float(Game.S.hp))
	world.god_mode = true
	steps(30)
	# death and respawn in the same room
	world.god_mode = false
	world.player.revive_at(Vector2(300, 304), false)
	world.player.invuln = 0.0
	Game.S.hp = 6.0
	var deaths0: int = int(Game.S.deaths)
	world.player.take_damage(50.0, 250.0, {"raw": true})
	check(world.player.state == "dead" and world.respawn_timer > 0.0 and int(Game.S.deaths) == deaths0 + 1, "fatal damage -> death + respawn timer")
	steps(34)
	check(world.player.state_t > 0.3, "death animation advances (state_t=%.2f)" % world.player.state_t)
	steps(64)
	check(world.player.is_alive() and player_state_safe() == "respawn", "player respawns with respawn animation (%s)" % player_state_safe())
	check(approx(world.player.pos.x, float(Game.S.checkpoint[0]), 2.0) and float(Game.S.hp) == Game.max_hp() and float(Game.S.energy) == Game.max_energy(), "respawn at statue with full HP & energy")
	steps(66)
	check(player_state_safe() == "normal", "respawn animation finishes")
	# death in a boss room returns to the checkpoint room
	world.start("forest_boss", Vector2(88, 304))
	world.god_mode = false
	world.player.invuln = 0.0
	world.player.take_damage(999.0, 300.0, {"raw": true})
	steps(105)
	check(world.rid == "forest_explore" and player_state_safe() != "dead", "death in boss room returns to checkpoint room (rid=%s)" % world.rid)
	world.god_mode = true
	steps(60)
	# potion
	world.god_mode = false
	world.player.revive_at(Vector2(420, 304), false)
	world.player.invuln = 0.0
	Game.S.potions = 2
	Game.S.hp = 30.0
	Game.sim_tap("potion")
	steps(2)
	check(approx(float(Game.S.hp), 30.0 + Game.max_hp() * 0.45, 2.0) and int(Game.S.potions) == 1, "potion heals 45%% max HP (hp=%.0f, potions=%d)" % [float(Game.S.hp), int(Game.S.potions)])
	world.god_mode = true


func player_state_safe() -> String:
	if world == null or world.player == null or not is_instance_valid(world.player):
		return "none"
	return str(world.player.state)


# ===========================================================================
func _test_all_keeps_and_ending() -> void:
	print("[all 7 Keepers, unlocks & ending flow]")
	Game.sim_reset()
	Game.new_game(3)
	world = null
	main._start_world()
	world = main.world
	world.god_mode = true
	for i in 7:
		var r: String = str(Game.REGION_ORDER[i])
		Game.awaken_queue.clear()
		world.start(r + "_boss", Vector2(88, 304))
		world.god_mode = true
		Game.S.hp = Game.max_hp()
		world.player.revive_at(Vector2(190, 304), false)
		steps(3)
		var b = world.boss
		check(b != null and b.active, r + ": keeper engages")
		if b == null:
			continue
		steps(50)
		b.take_damage(b.max_hp * 0.6, 1.0)
		check(b.phase == 2, r + ": phase 2 reached")
		steps(62)
		b.take_damage(b.max_hp * 2.0, 1.0)
		check(b.dead and Game.flag("boss_" + r), r + ": keeper defeated & flag set")
		check(Game.S.achievements.has(str(b.boss_key)), r + ": keeper achievement unlocked")
		match r:
			"forgotten":
				check(Game.has_ability("rewind"), "unlock: Rewind")
			"forest":
				check(Game.has_ability("break"), "unlock: Break")
			"depths":
				check(Game.has_ability("shift"), "unlock: Shift")
			"frozen":
				check(approx(float(Game.S.max_energy), 130.0, 0.01), "unlock: +30 max energy (%.0f)" % float(Game.S.max_energy))
			"drowned":
				check(approx(float(Game.S.max_hp), 125.0, 0.01), "unlock: +25 max HP (%.0f)" % float(Game.S.max_hp))
			"fractured":
				check(approx(float(Game.S.cost_mult), 0.8, 0.001) and approx(float(Game.S.cd_mult), 0.8, 0.001), "unlock: -20% ability cost & cooldown")
		steps(130)
		var portal = find_prop("portal")
		check(portal != null and portal.visible, r + ": Hour Gate revealed")
		if portal == null:
			continue
		if r != "lasthour":
			world.use_portal(portal)
			var nxt: String = str(Game.REGION_ORDER[i + 1])
			check(world.rid == nxt + "_explore" and str(Game.S.region) == nxt, r + ": portal leads to " + nxt)
			world.god_mode = true
		else:
			# ---- final portal -> ending
			world.use_portal(portal)
			world = null
			await get_tree().process_frame
			check(Game.S.ending and Game.flag("boss_lasthour") and Game.S.achievements.has("eternal_king"), "ending state saved")
			check(main.world == null and main.menu != null and main.menu.visible and main.menu.screen == "ending", "ending screen shown")
			check(Game.music_name == "music_ending", "ending music playing (%s)" % Game.music_name)
			Game.sim_reset()
			await wait(0.85)
			await tap_hud("accept", 0.02)
			await wait(0.12)
			check(main.menu.screen == "title" and main.menu.visible, "ending returns to title")
			check(Game.music_name == "music_menu", "menu music resumes (%s)" % Game.music_name)
			# ---- title navigation with no saves: New Game is the first entry
			for k in 3:
				Game.delete_slot(k + 1)
			main.menu.open_title()
			await wait(0.35)
			var items0: Array = main.menu._title_items()
			check(str(items0[0][1]) == "new", "title offers NEW GAME first when no saves exist")
			await tap_hud("accept", 0.02)
			check(main.menu.screen == "slots" and main.menu.slot_mode == "new", "title: New Game opens slots")
			await wait(0.3)
			await tap_hud("accept", 0.02)
			await wait(0.15)
			check(main.world != null and main.menu != null and not main.menu.visible, "slot confirm starts a new game")
			world = main.world
			world.god_mode = true
			check(world.rid == "forgotten_explore" and int(Game.S.slot) == 1 and Game.has_ability("freeze") and not Game.has_ability("rewind"), "new game starts fresh in Forgotten Kingdom")
			await wait(0.3)
			# ---- pause -> System -> Return to Title
			await tap_hud("pause", 0.05)
			check(world.hud.screen == "pause" and world.hud.tab == 4, "pause opens (System tab)")
			await tap_hud("move_down")
			await tap_hud("move_down")
			await tap_hud("move_down")
			check(world.hud.sys_sel == 3, "selected Return to Title")
			await tap_hud("accept")
			world = null
			await wait(0.2)
			check(main.world == null and main.menu.visible and main.menu.screen == "title", "Return to Title goes back to title")
			check(Game.has_slot(1) and Game.latest_slot() == 1, "progress saved on exit")
			# ---- Continue from title
			await wait(0.35)
			var items: Array = main.menu._title_items()
			check(str(items[0][1]) == "continue", "title shows CONTINUE when a save exists")
			await tap_hud("accept", 0.02)
			await wait(0.15)
			check(main.world != null and not main.menu.visible and int(Game.S.slot) == 1, "Continue loads the save")
			world = main.world
			world.god_mode = true
			check(world.rid == "forgotten_explore", "Continue resumes in saved room")


# ===========================================================================
func _test_sandbox() -> void:
	print("[AI sandbox: 21 enemies + 7 boss attack sets]")
	Game.sim_reset()
	if main.world == null:
		Game.new_game(3)
		main._start_world()
	world = main.world
	world.start("forgotten_explore", Vector2(140, 304))
	world.god_mode = true
	place(Vector2(150.0, 304.0))
	Game.S.hp = Game.max_hp()
	var test_ens: Array = []
	for k in EnemyS.KINDS.keys():
		var cfg: Dictionary = EnemyS.KINDS[k]
		var ai := str(cfg.ai)
		var is_fly: bool = ai in ["flyer_bomber", "shooter_flyer", "flyer_dive"]
		var en = EnemyS.new()
		world.entities.add_child(en)
		en.setup(world, {"t": "enemy", "id": "test_" + str(k), "kind": str(k), "x": 250.0, "y": 220.0 if is_fly else 304.0, "l": 216.0, "rr": 420.0}, 2)
		world.enemies.append(en)
		test_ens.append(en)
	for i in 300:
		world.step(STEP)
		Game.sim_clear_pressed()
	var alive_n := 0
	for e in test_ens:
		if is_instance_valid(e) and not e.dead:
			alive_n += 1
	check(test_ens.size() == 21, "spawned all 21 enemy kinds together")
	check(alive_n >= 17, "21 enemy AIs ran 5s (bombers self-destruct): %d standing" % alive_n)
	# kill them all through the damage API to verify death paths
	for e in test_ens:
		if is_instance_valid(e) and not e.dead:
			e.take_damage(9999.0, 1.0)
	steps(40)
	var gone := 0
	for e in test_ens:
		if not is_instance_valid(e) or e.remove:
			gone += 1
	check(gone == 21, "all sandbox enemies cleaned up after death (%d/21)" % gone)
	# ---- boss attack patterns
	for key in BossS.AI.keys():
		var reg: String = str(Game.meta.bosses[key].region)
		Game.S.flags.erase("boss_" + reg)
		Game.S.flags.erase("untouchable")
		world.start(reg + "_boss", Vector2(88, 304))
		world.god_mode = true
		Game.S.hp = Game.max_hp()
		var b = world.boss
		if b == null:
			check(false, str(key) + ": boss spawned")
			continue
		world.player.revive_at(b.pos + Vector2(-56.0, 0.0), false)
		var n := 0
		while n < 900 and b.attack_order < 2 and not b.dead:
			world.step(STEP)
			Game.sim_clear_pressed()
			n += 1
			if n % 30 == 0 and world.player != null and world.player.is_alive():
				var npos: Vector2 = world.player.pos
				npos.x = clampf(b.pos.x - 56.0, 40.0, 600.0)
				npos.y = 304.0
				world.player.pos = npos
				world.player.position = npos
		check(b.attack_order >= 2, "%s: cycled all 3 attack patterns (%d steps, order=%d)" % [str(key), n, b.attack_order])
		# phase 2 attack rotation
		world.player.pos = Vector2(120.0, 304.0)
		b.take_damage(b.max_hp * 0.6, 1.0)
		var m := 0
		while m < 260 and not b.dead:
			world.step(STEP)
			Game.sim_clear_pressed()
			m += 1
		check(b.phase == 2 and not b.invuln, "%s: survived phase 2 attack cycle (%d steps)" % [str(key), m])
	# restore a clean state for cleanup
	Game.sim_reset()


func _test_regressions() -> void:
	# Regression coverage for the QA-round mouse/UI fixes (hot zones filled during _draw).
	print("[QA regressions: mouse sliders, pause settings Back, return to title]")
	Game.sim_reset()
	Game.sim_mode = true
	Game.awaken_queue.clear()
	# ------------------------------------------------------------------
	# Front-end SETTINGS: hot zone x 344..474, drawn bar x 348..428 (80 px), row y = 96 + i*27
	main._open_menu()
	await wait(0.3)
	main.menu.screen = "settings"
	main.menu.set_sel = 0
	main.menu.guard = 0.0
	await get_tree().process_frame
	await get_tree().process_frame
	check(main.menu.hot.size() == 7, "front-end settings registers 7 mouse hot zones (got %d)" % main.menu.hot.size())
	await _click_menu(Vector2(388.0, 100.0))
	check(int(Game.settings.master) == 50, "front-end Master click on bar midpoint sets 50%% (got %d)" % int(Game.settings.master))
	check(absf(_bus_lin("Master") - 0.5) < 0.01 and not AudioServer.is_bus_mute(AudioServer.get_bus_index("Master")), "Master bus gain follows the slider (%.3f linear)" % _bus_lin("Master"))
	await _click_menu(Vector2(428.0, 127.0))
	check(int(Game.settings.music) == 100, "front-end Music click at bar right end sets 100%% (got %d)" % int(Game.settings.music))
	await _click_menu(Vector2(364.0, 154.0))
	check(int(Game.settings.sfx) == 20, "front-end SFX click at 20%% of the bar sets 20%% (got %d)" % int(Game.settings.sfx))
	await _click_menu(Vector2(408.0, 181.0))
	check(int(Game.settings.amb) == 75, "front-end Ambience click at 75%% of the bar sets 75%% (got %d)" % int(Game.settings.amb))
	await _click_menu(Vector2(470.0, 100.0))
	check(int(Game.settings.master) == 100, "front-end Master click right of the bar clamps to 100%% (got %d)" % int(Game.settings.master))
	await _click_menu(Vector2(345.0, 100.0))
	check(int(Game.settings.master) == 0 and AudioServer.is_bus_mute(AudioServer.get_bus_index("Master")), "front-end Master click left of the bar clamps to 0%% and mutes the bus (got %d)" % int(Game.settings.master))
	await _click_menu(Vector2(388.0, 100.0))
	check(int(Game.settings.master) == 50 and not AudioServer.is_bus_mute(AudioServer.get_bus_index("Master")), "front-end Master click back to 50% unmutes the bus")
	var sd: Variant = JSON.parse_string(FileAccess.get_file_as_string("user://settings.json"))
	check(sd is Dictionary and int(sd.get("master", -1)) == 50 and int(sd.get("music", -1)) == 100 and int(sd.get("sfx", -1)) == 20 and int(sd.get("amb", -1)) == 75, "mouse slider changes are persisted to settings.json")
	var sh0: bool = bool(Game.settings.shake)
	await _click_menu(Vector2(400.0, 96.0 + 4.0 * 27.0 + 8.0))
	check(bool(Game.settings.shake) == not sh0, "front-end Screen Shake row click toggles")
	await _click_menu(Vector2(400.0, 96.0 + 4.0 * 27.0 + 8.0))
	check(bool(Game.settings.shake) == sh0, "front-end Screen Shake toggled back")
	await _click_menu(Vector2(400.0, 96.0 + 5.0 * 27.0 + 8.0))
	check(str(Game.settings.touch) == "on", "front-end Touch Controls row click cycles auto -> on (%s)" % str(Game.settings.touch))
	await _click_menu(Vector2(400.0, 96.0 + 5.0 * 27.0 + 8.0))
	await _click_menu(Vector2(400.0, 96.0 + 5.0 * 27.0 + 8.0))
	check(str(Game.settings.touch) == "auto", "front-end Touch Controls cycles back to auto (%s)" % str(Game.settings.touch))
	await _click_menu(Vector2(400.0, 96.0 + 6.0 * 27.0 + 8.0))
	check(main.menu.screen == "title", "front-end settings Back row click returns to title (%s)" % main.menu.screen)
	# ------------------------------------------------------------------
	# Pause: tabs y 9..31 (x 56 + i*106, w 100), System options x 210..430 y 84 + i*30 (h 24),
	# settings rows y = 88 + i*26 (hot x 316..536, h 22), drawn bar x 320..480 (160 px)
	Game.new_game(2)
	Game.S.room = "forgotten_explore"
	main._start_world()
	world = main.world
	world.god_mode = true
	Game.awaken_queue.clear()
	await wait(0.45)
	world.hud.open_pause(4)
	await wait(0.25)
	check(world.hud.screen == "pause" and world.hud.tab == 4 and world.paused, "pause opens on System tab and freezes the world")
	await _click_hud(Vector2(320.0, 156.0))
	check(world.hud.in_settings and world.paused, "pause System 'Settings' click opens the settings panel")
	await get_tree().process_frame
	await get_tree().process_frame
	check(world.hud.hot.size() == 12, "pause settings registers 12 hot zones: 5 tabs + 7 rows (got %d)" % world.hud.hot.size())
	await _click_hud(Vector2(400.0, 93.0))
	check(int(Game.settings.master) == 50, "pause Master click on bar midpoint sets 50%% (got %d)" % int(Game.settings.master))
	check(absf(_bus_lin("Master") - 0.5) < 0.01, "Master bus gain follows pause slider (%.3f linear)" % _bus_lin("Master"))
	await _click_hud(Vector2(480.0, 119.0))
	check(int(Game.settings.music) == 100, "pause Music click at bar right end sets 100%% (got %d)" % int(Game.settings.music))
	await _click_hud(Vector2(352.0, 145.0))
	check(int(Game.settings.sfx) == 20, "pause SFX click at 20%% of the bar sets 20%% (got %d)" % int(Game.settings.sfx))
	await _click_hud(Vector2(440.0, 171.0))
	check(int(Game.settings.amb) == 75, "pause Ambience click at 75%% of the bar sets 75%% (got %d)" % int(Game.settings.amb))
	check(absf(_bus_lin("SFX") - 0.2) < 0.01 and absf(_bus_lin("Ambience") - 0.75) < 0.01, "SFX/Ambience bus gains follow pause sliders (%.2f / %.2f)" % [_bus_lin("SFX"), _bus_lin("Ambience")])
	await _click_hud(Vector2(530.0, 93.0))
	check(int(Game.settings.master) == 100, "pause Master click right of the bar clamps to 100%% (got %d)" % int(Game.settings.master))
	await _click_hud(Vector2(318.0, 93.0))
	check(int(Game.settings.master) == 0 and AudioServer.is_bus_mute(AudioServer.get_bus_index("Master")), "pause Master click left of the bar clamps to 0%% and mutes (got %d)" % int(Game.settings.master))
	await _click_hud(Vector2(400.0, 93.0))
	check(int(Game.settings.master) == 50 and world.hud.set_sel == 0, "pause Master back to 50%% (got %d, selected row %d)" % [int(Game.settings.master), world.hud.set_sel])
	var sh1: bool = bool(Game.settings.shake)
	await _click_hud(Vector2(400.0, 88.0 + 4.0 * 26.0 + 5.0))
	check(bool(Game.settings.shake) == not sh1, "pause Screen Shake row click toggles (%s -> %s)" % [str(sh1), str(Game.settings.shake)])
	await _click_hud(Vector2(400.0, 88.0 + 4.0 * 26.0 + 5.0))
	check(bool(Game.settings.shake) == sh1, "pause Screen Shake toggled back")
	await _click_hud(Vector2(400.0, 88.0 + 5.0 * 26.0 + 5.0))
	check(str(Game.settings.touch) == "on", "pause Touch Controls row click cycles auto -> on (%s)" % str(Game.settings.touch))
	await _click_hud(Vector2(400.0, 88.0 + 5.0 * 26.0 + 5.0))
	await _click_hud(Vector2(400.0, 88.0 + 5.0 * 26.0 + 5.0))
	check(str(Game.settings.touch) == "auto", "pause Touch Controls cycles back to auto (%s)" % str(Game.settings.touch))
	await _click_hud(Vector2(426.0, 250.0))
	check(not world.hud.in_settings and world.hud.screen == "pause" and world.paused, "pause settings Back row click closes settings and stays paused [in_settings=%s screen=%s]" % [str(world.hud.in_settings), world.hud.screen])
	await _click_hud(Vector2(106.0, 20.0))
	check(world.hud.tab == 0 and not world.hud.in_settings, "tab click switches to Inventory (%d)" % world.hud.tab)
	await _click_hud(Vector2(506.0, 20.0))
	check(world.hud.tab == 4, "tab click switches back to System (%d)" % world.hud.tab)
	# Return to Title via mouse on the System option: the title layer must come back visible
	await _click_hud(Vector2(320.0, 186.0))
	await wait(0.35)
	check(main.world == null, "Return to Title frees the running world")
	check(main.menu_layer != null and main.menu_layer.visible and main.menu.visible, "title layer and menu are visible after Return to Title")
	check(main.menu.screen == "title", "menu is back on the title screen (%s)" % main.menu.screen)
	await get_tree().process_frame
	await get_tree().process_frame
	var items: Array = main.menu._title_items()
	check(items.size() == 6 and str(items[0][1]) == "continue", "title lists CONTINUE first when a save exists (%d items)" % items.size())
	check(main.menu.hot.size() == items.size(), "title hot zones are rebuilt after returning (%d/%d)" % [main.menu.hot.size(), items.size()])
	var cont_r: Rect2 = main.menu.hot[0][0]
	await _click_menu(cont_r.position + cont_r.size * 0.5)
	await wait(0.35)
	check(main.world != null and main.menu_layer.visible == false, "clicking CONTINUE on the restored title starts the world again")
	world = main.world
	check(world != null and world.rid == "forgotten_explore" and int(Game.S.slot) == 2, "CONTINUE resumed slot 2 in %s" % (str(world.rid) if world != null else "null"))


func _cleanup() -> void:
	if main.world != null and is_instance_valid(main.world):
		main.world.active = false
	for i in 3:
		Game.delete_slot(i + 1)
	Game.settings.master = 80
	Game.settings.music = 75
	Game.settings.sfx = 85
	Game.settings.amb = 70
	Game.settings.shake = true
	Game.settings.touch = "auto"
	Game.save_settings()
	Game.stop_all_audio()
	Game.sim_reset()
	Game.sim_mode = false
	Game.new_game(1)
	print("[cleanup] test slots deleted, settings restored")
