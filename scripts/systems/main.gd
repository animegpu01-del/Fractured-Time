extends Node
## Entry point: front-end menu <-> gameplay <-> ending, plus CLI hooks
## (--selftest for automated verification, --shot=<name> for screenshots).

const MenuScene := preload("res://scenes/ui/menu.tscn")
const WorldScene := preload("res://scenes/levels/world.tscn")
const SelftestScript := preload("res://scripts/systems/selftest.gd")

var menu_layer: CanvasLayer
var menu
var world = null
var args: Dictionary = {}


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if str(a).begins_with("--"):
			var kv := str(a).substr(2).split("=", true, 1)
			args[kv[0]] = kv[1] if kv.size() > 1 else "1"
	if args.has("selftest"):
		Game.sim_mode = true
		var st = SelftestScript.new()
		st.main = self
		add_child(st)
		var code: int = await st.run()
		_release_audio()
		# let the audio server drain its stopped playbacks before the process exits
		await get_tree().create_timer(0.5).timeout
		get_tree().quit(code)
		return
	if args.has("shot"):
		await _run_shot(str(args.shot))
		_release_audio()
		# let the audio server drain its stopped playbacks before the process exits
		await get_tree().create_timer(0.5).timeout
		get_tree().quit(0)
		return
	_open_menu()


func _release_audio() -> void:
	# stop every player in the tree and drop its stream so nothing is held at exit
	_silence_players(self)
	Game.shutdown_audio()


func _silence_players(n: Node) -> void:
	if n is AudioStreamPlayer:
		var p: AudioStreamPlayer = n
		p.stop()
		p.stream = null
	for c in n.get_children():
		_silence_players(c)


func _open_menu() -> void:
	if menu_layer == null:
		menu_layer = CanvasLayer.new()
		menu_layer.layer = 20
		add_child(menu_layer)
		menu = MenuScene.instantiate()
		menu_layer.add_child(menu)
		menu.new_game.connect(_on_new_game)
		menu.continue_game.connect(_on_continue)
		menu.quit_game.connect(func(): get_tree().quit())
		menu.ending_done.connect(_on_ending_done)
	menu_layer.visible = true   # Return to Title re-enters here after _start_world() hid the layer
	menu.open_title()


func _on_new_game(slot: int) -> void:
	Game.new_game(slot)
	_start_world()


func _on_continue(slot: int) -> void:
	if not Game.load_slot(slot):
		Game.new_game(slot)
	_start_world()


func _start_world() -> void:
	if menu_layer != null:
		menu_layer.visible = false
		menu.hide_menu()
	_free_world()
	world = WorldScene.instantiate()
	add_child(world)
	world.ending_requested.connect(_on_ending)
	world.returned_to_title.connect(_on_returned_to_title)
	var rid := str(Game.S.get("room", "forgotten_explore"))
	if not Game.rooms_data.rooms.has(rid):
		rid = "forgotten_explore"
	var room: Dictionary = Game.rooms_data.rooms[rid]
	var sp: Array = room.get("spawn", [72, 304])
	if room.kind == "explore":
		# resume from a safe floor spawn; the save statue is beside the entrance
		sp = room.get("spawn", [72, 304])
	world.start(rid, Vector2(float(sp[0]), float(sp[1])), false, 1)


func _free_world() -> void:
	if world != null and is_instance_valid(world):
		world.active = false
		world.queue_free()
	world = null


func _on_ending() -> void:
	_free_world()
	if menu_layer != null:
		menu_layer.visible = true
		menu.open_ending()


func _on_ending_done() -> void:
	_open_menu()


func _on_returned_to_title() -> void:
	_free_world()
	Game.stop_all_audio()
	_open_menu()


# ---------------------------------------------------------------------------
# screenshots (dev tool)
# ---------------------------------------------------------------------------
func _shot_dir() -> String:
	var dir := ProjectSettings.globalize_path("res://").path_join("screenshots")
	DirAccess.make_dir_recursive_absolute(dir)
	return dir


func _capture(shot_name: String) -> void:
	await RenderingServer.frame_post_draw
	var im: Image = get_viewport().get_texture().get_image()
	var path := _shot_dir().path_join(shot_name + ".png")
	im.save_png(path)
	print("SHOT " + path + "  " + str(im.get_size()))


func _prep_world_with_state(rid: String, pos: Vector2, rich: bool = true) -> void:
	Game.new_game(3)
	if rich:
		var S = Game.S
		S.visited = {"forgotten_explore": true, "forgotten_boss": true, "forest_explore": true, "forest_boss": true, "depths_explore": true}
		S.flags["boss_forgotten"] = true
		S.flags["boss_forest"] = true
		S.flags["chest_forgotten_secret"] = true
		S.flags["chest_forgotten_c2"] = true
		S.flags["chest_forest_secret"] = true
		S.fragments = ["frag_forgotten", "frag_forest"]
		S.coins = 486
		S.crystals = 9
		S.abilities["rewind"] = true
		S.abilities["break"] = true
		S.abilities["shift"] = true
		S.max_energy = 130.0
		S.energy = 96.0
		S.hp = 78.0
		S.max_hp = 110.0
		S.items["relic_compass"] = 1
		S.relic = "relic_compass"
		S.items["armor_cloak"] = 1
		S.armor = "armor_cloak"
		S.items["sword_tempered"] = 1
		S.weapon = "sword_tempered"
		S.items["armor_plate"] = 1
		S.items["armor_boots"] = 1
		S.items["relic_eye"] = 1
		S.items["ember_ore"] = 1
		S.items["drowned_pearl"] = 1
		S.quest = {"blacksmith": 1, "merchant": 1, "knight": 1}
		S.achievements = ["awakening", "first_blood", "hollow_king", "root_mother", "blacksmith", "time_master"]
		S.kills = 23
		S.deaths = 2
		S.playtime = 3725.0
		S.potions = 2
		S.max_potions = 3
		S.room = rid
		S.region = str(Game.rooms_data.rooms[rid].region)
		if str(S.region) != "" and str(rid).ends_with("_boss"):
			S.flags.erase("boss_" + str(S.region))
	_free_world()
	if menu_layer != null:
		menu_layer.visible = false
	world = WorldScene.instantiate()
	add_child(world)
	world.ending_requested.connect(_on_ending)
	world.returned_to_title.connect(_on_returned_to_title)
	world.start(rid, pos, false, 1)


func _run_shot(name: String) -> void:
	await get_tree().process_frame
	if name.begins_with("room_"):
		# dev helper: --shot=room_<room_id> captures any of the 14 rooms as authored
		var rid_s := name.substr(5)
		if not Game.rooms_data.rooms.has(rid_s):
			push_error("Unknown room: " + rid_s)
			return
		var rdata: Dictionary = Game.rooms_data.rooms[rid_s]
		var rsp: Array = rdata.get("spawn", [72, 304])
		var px_s: float = (float(rsp[0]) + 68.0) if str(rdata.kind) == "explore" else 210.0
		_prep_world_with_state(rid_s, Vector2(px_s, 304.0), false)
		await get_tree().create_timer(0.9).timeout
		await _capture(name)
		Game.delete_slot(3)
		return
	match name:
		"title":
			_open_menu()
			await get_tree().create_timer(0.6).timeout
			await _capture("title")
		"slots":
			Game.new_game(1); Game.S.coins = 320; Game.S.playtime = 1400.0; Game.S.flags["boss_forgotten"] = true; Game.S.visited["forgotten_explore"] = true; Game.S.fragments = ["frag_forgotten"]; Game.save_game()
			Game.new_game(2); Game.S.coins = 1240; Game.S.playtime = 7300.0; Game.S.flags["boss_forgotten"] = true; Game.S.flags["boss_forest"] = true; Game.S.flags["boss_depths"] = true; Game.S.fragments = ["frag_forgotten", "frag_forest", "frag_depths"]; Game.S.visited["forgotten_explore"] = true; Game.S.weapon = "sword_tempered"; Game.save_game()
			_open_menu()
			await get_tree().process_frame
			menu.screen = "slots"
			menu.slot_mode = "load"
			menu.slot_sel = 1
			await get_tree().create_timer(0.4).timeout
			await _capture("slots_load")
			menu.slot_mode = "new"
			menu.guard = 0.0
			menu._attempt_slot()
			await get_tree().create_timer(0.3).timeout
			await _capture("slots_new_confirm")
			Game.delete_slot(1)
			Game.delete_slot(2)
		"settings_menu":
			_open_menu()
			await get_tree().process_frame
			menu.screen = "settings"
			await get_tree().create_timer(0.4).timeout
			await _capture("settings_menu")
		"credits":
			_open_menu()
			await get_tree().process_frame
			menu.screen = "credits"
			await get_tree().create_timer(0.4).timeout
			await _capture("credits")
		"ending":
			_open_menu()   # the ending is presented by the menu layer after the world is freed
			await get_tree().process_frame
			_prep_world_with_state("lasthour_explore", Vector2(72, 304), true)
			await get_tree().process_frame
			Game.S.achievements = ["awakening", "first_blood", "hollow_king", "root_mother", "iron_devourer", "frost_widow", "abyssal_saint", "timeless_one", "eternal_king", "time_master", "treasure_hunter", "collector", "blacksmith", "gilded"]
			Game.S.coins = 1280
			Game.S.flags["boss_lasthour"] = true
			for r in Game.REGION_ORDER:
				Game.S.flags["boss_" + r] = true
			Game.S.fragments = ["frag_forgotten", "frag_forest", "frag_depths", "frag_frozen", "frag_drowned", "frag_fractured", "frag_lasthour"]
			_on_ending()
			await get_tree().create_timer(0.5).timeout
			await _capture("ending")
		"explore":
			_prep_world_with_state("forgotten_explore", Vector2(380, 304), true)
			await get_tree().create_timer(0.55).timeout
			Input.action_press("move_right")
			await get_tree().create_timer(0.35).timeout
			Input.action_release("move_right")
			await get_tree().create_timer(0.15).timeout
			await _capture("explore")
		"explore2":
			_prep_world_with_state("lasthour_explore", Vector2(380, 304), true)
			await get_tree().create_timer(0.6).timeout
			await _capture("explore_lasthour")
		"boss":
			_prep_world_with_state("forgotten_boss", Vector2(200, 304), true)
			await get_tree().create_timer(1.0).timeout
			await _capture("boss")
		"dialogue":
			_prep_world_with_state("forgotten_explore", Vector2(150, 304), true)
			await get_tree().create_timer(0.3).timeout
			var lyra = null
			for pr in world.props:
				if is_instance_valid(pr) and pr.prop_kind == "npc" and str(pr.ent.get("id", "")) == "lyra":
					lyra = pr
			if lyra != null:
				world.talk_npc(lyra)
			await get_tree().create_timer(0.45).timeout
			await _capture("dialogue")
		"inventory":
			_prep_world_with_state("drowned_explore", Vector2(200, 304), true)
			await get_tree().create_timer(0.35).timeout
			world.hud.open_pause(0)
			await get_tree().create_timer(0.35).timeout
			await _capture("inventory")
		"equipment":
			_prep_world_with_state("drowned_explore", Vector2(200, 304), true)
			await get_tree().create_timer(0.35).timeout
			world.hud.open_pause(1)
			await get_tree().create_timer(0.35).timeout
			await _capture("equipment")
		"map":
			_prep_world_with_state("drowned_explore", Vector2(200, 304), true)
			await get_tree().create_timer(0.35).timeout
			world.hud.open_pause(2)
			await get_tree().create_timer(0.35).timeout
			await _capture("map")
		"quests":
			_prep_world_with_state("fractured_explore", Vector2(200, 304), true)
			await get_tree().create_timer(0.35).timeout
			world.hud.open_pause(3)
			await get_tree().create_timer(0.35).timeout
			await _capture("quests")
		"system":
			_prep_world_with_state("frozen_explore", Vector2(200, 304), true)
			await get_tree().create_timer(0.35).timeout
			world.hud.open_pause(4)
			await get_tree().create_timer(0.35).timeout
			await _capture("system")
			world.hud.in_settings = true
			world.hud.set_sel = 1
			await get_tree().create_timer(0.25).timeout
			await _capture("settings_pause")
		"awaken":
			Game.new_game(3)
			Game.S.abilities["rewind"] = true
			_prep_world_with_state("forest_explore", Vector2(200, 304), false)
			await get_tree().process_frame
			Game.sim_mode = false
			Game.awaken_queue.append("rewind")
			await get_tree().create_timer(0.6).timeout
			await _capture("awaken")
		"touch":
			Game.settings.touch = "on"
			_prep_world_with_state("forgotten_explore", Vector2(380, 304), true)
			await get_tree().create_timer(0.55).timeout
			await _capture("touch")
			Game.settings.touch = "auto"
		_:
			push_error("Unknown shot: " + name)
	Game.delete_slot(3)
