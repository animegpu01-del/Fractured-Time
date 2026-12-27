extends Control
## Front-end: title, save slots, settings, credits, ending.

signal new_game(slot: int)
signal continue_game(slot: int)
signal quit_game
signal ending_done
signal back_to_title

const C_TEXT := Color(0.91, 0.9, 0.96)
const C_DIM := Color(0.6, 0.58, 0.75)
const C_GOLD := Color(1.0, 0.84, 0.44)
const C_BLUE := Color(0.6, 0.86, 1.0)
const C_RED := Color(1.0, 0.42, 0.48)
const C_GREEN := Color(0.58, 0.94, 0.65)
const SET_ROWS := ["Master Volume", "Music Volume", "SFX Volume", "Ambience Volume", "Screen Shake", "Touch Controls", "Back"]
const TITLE_BGS := ["forgotten", "lasthour"]

var screen := "title"
var t := 0.0
var sel := 0
var slot_mode := "load"
var slot_sel := 0
var slot_arm := false
var set_sel := 0
var hot: Array = []
var guard := 0.0
var bg_region := "forgotten"
var _prev_keys: Dictionary = {}
var _raw_now: Dictionary = {}
var click_x := 0.0            # x of the click being dispatched (settings sliders)


func _ready() -> void:
	position = Vector2.ZERO
	size = Vector2(640, 360)
	mouse_filter = Control.MOUSE_FILTER_STOP
	process_mode = Node.PROCESS_MODE_ALWAYS
	visible = false
	set_process(true)


func open_title() -> void:
	screen = "title"
	sel = 0
	guard = 0.2
	bg_region = TITLE_BGS[Game._rng.randi() % TITLE_BGS.size()]
	visible = true
	Game.play_music("music_menu", 0.8)
	Game.play_amb("")


func open_ending() -> void:
	screen = "ending"
	guard = 0.6
	visible = true
	Game.play_music("music_ending", 0.8)


func hide_menu() -> void:
	visible = false


# ---------------------------------------------------------------------------
func _sample_raw() -> void:
	for c in [KEY_A, KEY_D, KEY_Q, KEY_E]:
		var now := Input.is_key_pressed(c)
		_raw_now[c] = now and not bool(_prev_keys.get(c, false))
		_prev_keys[c] = now


func _raw_just(c: int) -> bool:
	return bool(_raw_now.get(c, false))


func _confirm() -> bool:
	return Game.just("accept") or Game.just("attack") or Game.just("interact")


func _title_items() -> Array:
	var out: Array = []
	if Game.latest_slot() > 0:
		out.append(["CONTINUE", "continue"])
	out.append(["NEW GAME", "new"])
	out.append(["LOAD GAME", "load"])
	out.append(["SETTINGS", "settings"])
	out.append(["CREDITS", "credits"])
	out.append(["QUIT", "quit"])
	return out


func _process(delta: float) -> void:
	if not visible:
		return
	t += delta
	guard = max(0.0, guard - delta)
	_sample_raw()
	if guard <= 0.0:
		_poll()
	queue_redraw()


func _poll() -> void:
	match screen:
		"title":
			var items := _title_items()
			if Game.just("move_up"):
				sel = posmod(sel - 1, items.size()); Game.sfx("ui_move", -5.0)
			elif Game.just("move_down"):
				sel = posmod(sel + 1, items.size()); Game.sfx("ui_move", -5.0)
			elif _confirm():
				_title_action(sel)
		"slots":
			if Game.just("back") or Game.just("pause"):
				screen = "title"; sel = 0; guard = 0.15; Game.sfx("ui_back", -4.0)
				return
			if Game.just("move_left") or _raw_just(KEY_A):
				slot_sel = posmod(slot_sel - 1, 3); slot_arm = false; Game.sfx("ui_move", -5.0)
			elif Game.just("move_right") or _raw_just(KEY_D):
				slot_sel = posmod(slot_sel + 1, 3); slot_arm = false; Game.sfx("ui_move", -5.0)
			elif _confirm():
				_attempt_slot()
		"settings":
			if Game.just("back") or Game.just("pause"):
				screen = "title"; guard = 0.15; Game.sfx("ui_back", -4.0); Game.save_settings()
				return
			if Game.just("move_up"):
				set_sel = posmod(set_sel - 1, SET_ROWS.size()); Game.sfx("ui_move", -5.0)
			elif Game.just("move_down"):
				set_sel = posmod(set_sel + 1, SET_ROWS.size()); Game.sfx("ui_move", -5.0)
			elif _confirm():
				if set_sel == 4:
					Game.settings.shake = not bool(Game.settings.shake); Game.save_settings(); Game.sfx("ui_select", -4.0)
				elif set_sel == 5:
					_cycle_touch(1)
				elif set_sel == 6:
					screen = "title"; guard = 0.15; Game.sfx("ui_back", -4.0); Game.save_settings()
				return
			var dir := 0
			if Game.just("move_left"):
				dir = -1
			elif Game.just("move_right"):
				dir = 1
			if dir != 0:
				if set_sel <= 3:
					var keys := ["master", "music", "sfx", "amb"]
					var k: String = keys[set_sel]
					Game.settings[k] = clampi(int(Game.settings[k]) + dir * 5, 0, 100)
					Game.apply_audio()
					Game.save_settings()
					if set_sel == 2 or set_sel == 1:
						Game.sfx("ui_move", -3.0)
				elif set_sel == 5:
					_cycle_touch(dir)
				elif set_sel == 4:
					Game.settings.shake = not bool(Game.settings.shake); Game.save_settings()
		"credits":
			if _confirm() or Game.just("back") or Game.just("pause"):
				screen = "title"; guard = 0.2; Game.sfx("ui_back", -4.0)
		"ending":
			if _confirm() or Game.just("back") or Game.just("pause"):
				guard = 0.4
				ending_done.emit()


func _title_action(i: int) -> void:
	var items := _title_items()
	if i < 0 or i >= items.size():
		return
	Game.sfx("ui_select", -4.0)
	match str(items[i][1]):
		"continue":
			continue_game.emit(Game.latest_slot())
		"new":
			slot_mode = "new"; slot_sel = 0; slot_arm = false; screen = "slots"; guard = 0.15
		"load":
			slot_mode = "load"; slot_arm = false; screen = "slots"; guard = 0.15
			slot_sel = 0
			for k in 3:
				if Game.has_slot(k + 1):
					slot_sel = k
					break
		"settings":
			screen = "settings"; set_sel = 0; guard = 0.15
		"credits":
			screen = "credits"; guard = 0.2
		"quit":
			quit_game.emit()


func _attempt_slot() -> void:
	var slot := slot_sel + 1
	if slot_mode == "new":
		if Game.has_slot(slot) and not slot_arm:
			slot_arm = true
			Game.sfx("ui_move", -4.0)
			return
		Game.sfx("ui_select", -3.0)
		Game.sfx("portal", -8.0)
		new_game.emit(slot)
	else:
		if Game.has_slot(slot):
			Game.sfx("ui_select", -3.0)
			continue_game.emit(slot)
		else:
			Game.sfx("denied", -6.0)


func _cycle_touch(dir: int) -> void:
	var modes := ["auto", "on", "off"]
	var idx := modes.find(str(Game.settings.touch))
	if idx < 0:
		idx = 0
	Game.settings.touch = modes[posmod(idx + dir, 3)]
	Game.save_settings()
	Game.sfx("ui_select", -4.0)


# ---------------------------------------------------------------------------
func _gui_input(event: InputEvent) -> void:
	if not visible or guard > 0.0:
		return
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var mp: Vector2 = event.position
		click_x = mp.x
		for h in hot:
			if (h[0] as Rect2).has_point(mp):
				(h[1] as Callable).call()
				accept_event()
				return
		if screen == "ending":
			ending_done.emit()
		elif screen == "credits":
			_to_title()


func _to_title() -> void:
	screen = "title"; guard = 0.2; Game.sfx("ui_back", -4.0)


func _hot(r: Rect2, cb: Callable) -> void:
	hot.append([r, cb])


func _title_click(i: int) -> void:
	sel = i
	_title_action(i)


func _slot_click(i: int) -> void:
	if slot_sel == i:
		_attempt_slot()
	else:
		slot_sel = i
		slot_arm = false
		Game.sfx("ui_move", -5.0)


func _cap_click(i: int) -> void:
	set_sel = i
	var keys := ["master", "music", "sfx", "amb"]
	if i <= 3:
		Game.settings[keys[i]] = clampi(int(Game.settings[keys[i]]) - 5, 0, 100)
		Game.apply_audio(); Game.save_settings()
		Game.sfx("ui_move", -4.0)
	elif i == 4:
		Game.settings.shake = not bool(Game.settings.shake); Game.save_settings(); Game.sfx("ui_select", -4.0)
	elif i == 5:
		_cycle_touch(1)
	elif i == 6:
		screen = "title"; guard = 0.15; Game.sfx("ui_back", -4.0); Game.save_settings()


func _set_slider(i: int) -> void:
	# the drawn bar spans x 348..428 (80 px); clicks in the surrounding hot zone clamp to 0/100
	set_sel = i
	var keys := ["master", "music", "sfx", "amb"]
	Game.settings[keys[i]] = clampi(int(round((click_x - 348.0) / 80.0 * 100.0)), 0, 100)
	Game.apply_audio()
	Game.save_settings()


# ---------------------------------------------------------------------------
# drawing
# ---------------------------------------------------------------------------
func _draw() -> void:
	hot.clear()
	match screen:
		"title": _draw_title()
		"slots": _draw_slots()
		"settings": _draw_settings()
		"credits": _draw_credits()
		"ending": _draw_ending()


func _draw_bg(region: String, dim: float, drift: float = 1.0) -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color(0.03, 0.02, 0.07, 1.0))
	for i in 4:
		var tex := Game.tex("bg/%s_L%d" % [region, i])
		var dx := sin(t * 0.16 + float(i) * 1.3) * (2.0 + float(i) * 3.0) * drift
		var dy := cos(t * 0.12 + float(i) * 0.7) * (1.0 + float(i) * 1.2) * drift
		draw_texture(tex, Vector2(floor(-160.0 + dx), floor(-90.0 + dy)))
	if dim > 0.0:
		draw_rect(Rect2(0, 0, 640, 360), Color(0.03, 0.02, 0.08, dim))


func _draw_motes(count: int, col: Color = Color(0.65, 0.85, 1.0)) -> void:
	for i in count:
		var seed_x := float((i * 137 + 31) % 640)
		var speed := 6.0 + float((i * 7) % 11)
		var y := 360.0 - fmod(float(i * 53) + t * speed, 380.0) + 10.0
		var x := seed_x + sin(t * 0.6 + float(i)) * 14.0
		var a: float = 0.25 + 0.55 * absf(sin(t * (1.2 + float(i % 5) * 0.3) + float(i)))
		var sz := 2.0 if i % 4 == 0 else 1.0
		draw_rect(Rect2(floor(x), floor(y), sz, sz), Color(col.r, col.g, col.b, a))


func _draw_title() -> void:
	_draw_bg(bg_region, 0.28)
	_draw_motes(34)
	# soft dark band behind the menu
	draw_rect(Rect2(0, 166, 640, 180), Color(0.02, 0.01, 0.06, 0.42))
	Game.draw_logo(self, 320, 18, 1.5)
	var items := _title_items()
	var n := items.size()
	var start_y := 176.0
	for i in n:
		var r := Rect2(230, start_y + float(i) * 26.0, 180, 22)
		var on := i == sel
		draw_style_box(Game.sb("btn_hover" if on else "btn_normal"), r)
		Game.dt_sh(self, 320, r.position.y + 6.0, str(items[i][0]), 10, C_GOLD if on else C_TEXT, true)
		if on and fmod(t, 1.2) < 0.8:
			Game.dt(self, r.position.x - 14, r.position.y + 6.0, "◆", 10, C_GOLD)
			Game.dt(self, r.position.x + r.size.x + 6, r.position.y + 6.0, "◆", 10, C_GOLD)
		_hot(r, _title_click.bind(i))
	Game.dt_c(self, 320, 342, "Arrows / WASD: Navigate    Enter / J: Select    Mouse: Click", 10, Color(0.72, 0.7, 0.88, 0.9))
	Game.dt(self, 10, 345, "v1.0", 10, Color(0.5, 0.48, 0.66, 0.8))


func _draw_slots() -> void:
	_draw_bg(bg_region, 0.62)
	_draw_motes(18)
	var title := "CHOOSE A SLOT" if slot_mode == "new" else "LOAD GAME"
	Game.dt_sh(self, 320, 32, title, 20, C_GOLD, true)
	var sub := "Begin a new journey through the fractured hours." if slot_mode == "new" else "Continue a saved journey."
	if slot_mode == "new":
		sub += "  Occupied slots will be overwritten."
	Game.dt_c(self, 320, 62, sub, 10, C_DIM)
	for i in 3:
		var slot := i + 1
		var info := Game.slot_info(slot)
		var has := not info.is_empty()
		var x := 56.0 + float(i) * 180.0
		var r := Rect2(x, 94, 168, 164)
		Game.panel(self, r, "panel_ornate")
		var on := i == slot_sel
		if on:
			_frame(r.grow(2.0), C_GOLD, 2.0)
		Game.dt(self, x + 16, 108, "SLOT %d" % slot, 20, C_GOLD if on else C_DIM)
		draw_rect(Rect2(x + 16, 130, 136, 1), Color(0.45, 0.4, 0.62, 0.8))
		if has:
			var rkey := str(info.get("region", "forgotten"))
			var rname := str(Game.REGION_NAMES.get(rkey, rkey))
			var rmeta: Dictionary = Game.rooms_data.regions.get(rkey, {})
			var accent := Color(str(rmeta.get("accent", "#8fd8ff")))
			var keepers := 0
			var flags: Dictionary = info.get("flags", {})
			for rk in Game.REGION_ORDER:
				if bool(flags.get("boss_" + rk, false)):
					keepers += 1
			var frags: Array = info.get("fragments", [])
			var chests := 0
			for fk in flags:
				if str(fk).begins_with("chest_") and bool(flags[fk]):
					chests += 1
			Game.dt(self, x + 16, 140, rname, 10, accent)
			Game.dt(self, x + 16, 156, "Lv. %d    Keepers %d/7" % [1 + keepers, keepers], 10, C_TEXT)
			Game.dt(self, x + 16, 170, "Time  %s" % Game.fmt_time(float(info.get("playtime", 0.0))), 10, C_TEXT)
			Game.dt(self, x + 16, 184, "Coins %d   Crystals %d" % [int(info.get("coins", 0)), int(info.get("crystals", 0))], 10, C_TEXT)
			Game.dt(self, x + 16, 198, "Fragments %d/7   Chests %d/13" % [frags.size(), chests], 10, C_TEXT)
			var ts := int(info.get("timestamp", 0))
			var ds := Time.get_datetime_string_from_unix_time(ts + 0, true) if ts > 0 else "-"
			Game.dt(self, x + 16, 218, "Saved %s" % ds.substr(0, 16), 10, C_DIM)
			Game.dt(self, x + 16, 234, "ATK %d  HP %d  Ach. %d/15" % [int(Game.WEAPONS.get(str(info.get("weapon", "sword_time")), {"atk": 12}).atk), int(float(info.get("max_hp", 100.0))), (info.get("achievements", []) as Array).size()], 10, C_DIM)
		else:
			Game.dt_c(self, x + 84, 166, "Empty", 20, Color(0.45, 0.42, 0.62))
			Game.dt_c(self, x + 84, 192, "No journey recorded", 10, C_DIM)
		_hot(r, _slot_click.bind(i))
	if slot_mode == "new" and Game.has_slot(slot_sel + 1) and slot_arm:
		var a := 0.65 + 0.35 * sin(t * 8.0)
		Game.dt_c(self, 320, 274, "Slot %d already holds a journey.  Press Enter again to overwrite it." % (slot_sel + 1), 10, Color(1.0, 0.55, 0.55, a))
	Game.dt_c(self, 320, 338, "A/D: Select Slot    Enter / J: Confirm    Esc: Back", 10, C_DIM)


func _frame(r: Rect2, col: Color, th: float = 1.0) -> void:
	draw_rect(Rect2(r.position.x, r.position.y, r.size.x, th), col)
	draw_rect(Rect2(r.position.x, r.position.y + r.size.y - th, r.size.x, th), col)
	draw_rect(Rect2(r.position.x, r.position.y, th, r.size.y), col)
	draw_rect(Rect2(r.position.x + r.size.x - th, r.position.y, th, r.size.y), col)


func _draw_settings() -> void:
	_draw_bg(bg_region, 0.7)
	var r := Rect2(150, 44, 340, 264)
	Game.panel(self, r, "panel_ornate")
	Game.dt_c(self, 320, 58, "SETTINGS", 20, C_GOLD)
	draw_rect(Rect2(176, 82, 288, 1), Color(0.45, 0.4, 0.62, 0.8))
	var keys := ["master", "music", "sfx", "amb"]
	for i in SET_ROWS.size():
		var y := 96.0 + float(i) * 27.0
		var on := i == set_sel
		if on:
			draw_rect(Rect2(172, y - 4, 296, 23), Color(0.25, 0.22, 0.42, 0.6))
			Game.dt(self, 164, y + 2, ">", 10, C_GOLD)
		Game.dt(self, 178, y + 2, SET_ROWS[i], 10, C_GOLD if on else C_TEXT)
		if i <= 3:
			var v := int(Game.settings[keys[i]])
			draw_rect(Rect2(348, y + 3, 80, 9), Color(0.1, 0.08, 0.18, 1.0))
			draw_rect(Rect2(348, y + 3, floor(80.0 * v / 100.0), 9), Color(0.55, 0.82, 1.0, 0.95))
			_frame(Rect2(348, y + 3, 80, 9), Color(0.45, 0.42, 0.62), 1.0)
			Game.dt_r(self, 454, y + 2, "%d%%" % v, 10, C_TEXT)
			_hot(Rect2(344, y - 4, 130, 23), _set_slider.bind(i))
		elif i == 4:
			Game.dt_r(self, 440, y + 2, "ON" if bool(Game.settings.shake) else "OFF", 10, C_GREEN if bool(Game.settings.shake) else C_RED)
			_hot(Rect2(344, y - 4, 130, 23), _cap_click.bind(i))
		elif i == 5:
			Game.dt_r(self, 440, y + 2, str(Game.settings.touch).to_upper(), 10, C_BLUE)
			_hot(Rect2(344, y - 4, 130, 23), _cap_click.bind(i))
		else:
			Game.dt_r(self, 440, y + 2, "Esc", 10, C_DIM)
			_hot(Rect2(344, y - 4, 130, 23), _cap_click.bind(i))
	Game.dt_c(self, 320, 328, "W/S: Select    A/D: Adjust    Esc: Back", 10, C_DIM)


func _draw_credits() -> void:
	_draw_bg(bg_region, 0.72)
	_draw_motes(14)
	var r := Rect2(90, 28, 460, 302)
	Game.panel(self, r, "panel_ornate")
	Game.dt_sh(self, 320, 42, "CREDITS", 20, C_GOLD, true)
	var lines := [
		["FRACTURED TIME - Echoes of the Last Hour", C_BLUE],
		["A dark-fantasy anime pixel-art 2D Metroidvania action RPG", C_TEXT],
		["", C_TEXT],
		["DESIGN  -  PROGRAMMING  -  PIXEL ART  -  STORY", C_GOLD],
		["Created from scratch for this world: seven regions, seven Keepers,", C_TEXT],
		["one fractured hour and the Timebearer who must mend it.", C_TEXT],
		["", C_TEXT],
		["ART  Pixelorama 1.2.5 projects (.pxo), exported PNGs and spritesheets", C_TEXT],
		["ENGINE  Godot Engine 4.8  -  640x360 pixels, nearest-neighbour, 60 FPS", C_TEXT],
		["AUDIO  59 original tracks and effects: score, ambience and SFX", C_TEXT],
		["320x180 reference resolution  -  16 px modular tiles  -  167 library assets", C_TEXT],
		["", C_TEXT],
		["NOX  -  LYRA  -  Blacksmith  -  Lost Merchant  -  Last Knight", C_GOLD],
		["and the Keepers: Hollow King, Root Mother, Iron Devourer, Frost Widow,", C_DIM],
		["Abyssal Saint, Timeless One, Eternal King", C_DIM],
		["", C_TEXT],
		["Thank you for playing.", C_GOLD],
	]
	var y := 72.0
	for ln in lines:
		if str(ln[0]) != "":
			Game.dt_c(self, 320, y, str(ln[0]), 10, ln[1])
		y += 13.0
	Game.dt_c(self, 320, 342, "Enter / Esc: Back", 10, C_DIM)


func _draw_ending() -> void:
	# starlit dawn backdrop
	draw_rect(Rect2(0, 0, 640, 360), Color(0.04, 0.03, 0.1, 1.0))
	for i in 6:
		var band := Color(0.08 + 0.02 * i, 0.06 + 0.025 * i, 0.16 + 0.03 * i, 1.0)
		draw_rect(Rect2(0, 360.0 - float(i + 1) * 60.0, 640, 60), band)
	_draw_motes(46, Color(1.0, 0.85, 0.55))
	draw_texture_rect(Game.tex("ui/emblem"), Rect2(288, 12, 64, 64), false)
	Game.dt_sh(self, 320, 84, "THE LAST HOUR ENDS", 30, C_GOLD, true)
	Game.dt_c(self, 320, 122, "The Eternal King is fallen. For the first time in a thousand years, the clock moves forward.", 10, C_BLUE)
	var story := "The stolen hours slip free of the broken crown and drift back to their rightful places. Lyra's bells ring across seven regions as dawn climbs over the Forgotten Kingdom. Nox lowers the Eternal Edge - and for the first time, the sword does not hum with borrowed time. It is simply morning."
	var lines := Game.wrap(story, 10, 500.0)
	for i in min(lines.size(), 5):
		Game.dt_c(self, 320, 140.0 + float(i) * 13.0, lines[i], 10, C_TEXT)
	var S = Game.S
	var pr := Rect2(190, 214, 260, 78)
	Game.panel(self, pr, "panel_inset")
	var stat_lines := [
		"Playtime %s    Deaths %d    Kills %d" % [Game.fmt_time(float(S.playtime)), int(S.deaths), int(S.kills)],
		"Keepers %d/7    Chests %d/13    Fragments %d/7" % [Game.bosses_defeated(), Game.chest_count(), S.fragments.size()],
		"Coins %d    Crystals %d    Achievements %d/15" % [int(S.coins), int(S.crystals), S.achievements.size()],
		"Time Shards awakened %d" % S.shards.size(),
	]
	for i in stat_lines.size():
		Game.dt_c(self, 320, 224.0 + float(i) * 15.0, stat_lines[i], 10, C_GOLD if i == 0 else C_TEXT)
	var br := Rect2(250, 304, 140, 22)
	draw_style_box(Game.sb("btn_hover"), br)
	Game.dt_c(self, 320, 310, "RETURN TO TITLE", 10, C_GOLD)
	_hot(br, func(): ending_done.emit())
	Game.dt_c(self, 320, 340, "Thank you for playing FRACTURED TIME.", 10, C_DIM)
