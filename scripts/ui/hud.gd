extends Control
## HUD + pause menus + dialogue + awakening overlay + (in-game) touch toggle.
## Drawn procedurally every frame from Game.S and the World state.

const TABS := ["INVENTORY", "EQUIPMENT", "MAP", "QUESTS", "SYSTEM"]
const EQUIP_KEYS := ["weapon", "armor", "relic"]
const SET_ROWS := ["Master Volume", "Music Volume", "SFX Volume", "Ambience Volume", "Screen Shake", "Touch Controls", "Back"]
const C_TEXT := Color(0.91, 0.9, 0.96)
const C_DIM := Color(0.58, 0.56, 0.72)
const C_GOLD := Color(1.0, 0.84, 0.44)
const C_BLUE := Color(0.56, 0.85, 1.0)
const C_RED := Color(1.0, 0.4, 0.46)
const C_GREEN := Color(0.56, 0.94, 0.63)
const C_PURPLE := Color(0.8, 0.56, 1.0)
const T_STR := ["", "FORGOTTEN", "FOREST", "DEPTHS", "FROZEN", "DROWNED", "FRACTURED", "LAST HOUR"]

var world = null
var screen := "game"          # game, dialogue, pause, awaken
var t_anim := 0.0
var guard := 0.0

# transient hud timers
var banner_t := 0.0
var banner_title := ""
var banner_sub := ""
var hurt_t := 0.0
var fade_t := 0.0
var saved_t := 0.0
var fail_idx := -1
var fail_reason := ""
var fail_t := 0.0
var boss_intro_t := 0.0
var boss_intro_name := ""
var boss_intro_sub := ""
var toasts: Array = []
var hot: Array = []           # [Rect2, Callable] filled during _draw
var click_x := 0.0            # x of the click being dispatched (settings sliders)

# dialogue
var dlg_speaker := ""
var dlg_portrait := ""
var dlg_pages: Array = []
var dlg_page := 0
var dlg_guard := 0.0

# pause
var tab := 0
var equip_sel := 0
var sys_sel := 0
var in_settings := false
var set_sel := 0
var msg_t := 0.0
var msg_text := ""

# awakening
var awaken_kind := ""
var awaken_guard := 0.0


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_process(true)


func say(text: String) -> void:
	msg_text = text
	msg_t = 1.8


# ---------------------------------------------------------------------------
# notifications from World
# ---------------------------------------------------------------------------
func on_room_enter() -> void:
	var meta: Dictionary = world.meta_region
	if world.room.kind == "boss":
		banner_title = str(meta.get("boss_title", world.room.title))
		banner_sub = str(meta.get("name", "")) + "  -  " + str(meta.get("subtitle", ""))
	else:
		banner_title = str(meta.get("name", ""))
		banner_sub = str(world.room.title) + "  -  " + str(meta.get("subtitle", ""))
	# a live Keeper gets the boss intro splash instead of the region banner
	var live_boss: bool = world.room.kind == "boss" and world.boss != null and is_instance_valid(world.boss) and not world.boss.dead
	banner_t = 0.0 if live_boss else 3.6
	hurt_t = 0.0
	boss_intro_t = 0.0
	fail_t = 0.0


func show_boss_intro(bname: String) -> void:
	boss_intro_name = bname
	boss_intro_sub = "KEEPER OF " + str(world.meta_region.get("name", "")).to_upper()
	boss_intro_t = 1.9


func on_boss_phase(_p: int, _b) -> void:
	pass


func on_boss_defeated() -> void:
	boss_intro_t = 0.0


func on_saved() -> void:
	saved_t = 1.8


func on_hurt(_dmg: float) -> void:
	hurt_t = 0.65


func on_respawned() -> void:
	hurt_t = 0.0
	fail_t = 0.0
	boss_intro_t = 0.0


func ability_fail(idx: int, reason: String) -> void:
	fail_idx = idx
	fail_reason = reason
	fail_t = 1.0


func flash_fade() -> void:
	fade_t = 0.55


func toast(text: String) -> void:
	Game.toast(text)


func open_dialogue(speaker: String, portrait: String, pages: Array) -> void:
	dlg_speaker = speaker
	dlg_portrait = portrait
	dlg_pages = pages
	dlg_page = 0
	dlg_guard = 0.2
	screen = "dialogue"
	Game.sfx("ui_open", -4.0)
	_apply_freeze()


func open_pause(new_tab: int) -> void:
	tab = clampi(new_tab, 0, TABS.size() - 1)
	screen = "pause"
	guard = 0.12
	in_settings = false
	sys_sel = 0
	Game.sfx("ui_open", -4.0)
	_apply_freeze()


func close_pause() -> void:
	screen = "game"
	in_settings = false
	Game.sfx("ui_close", -5.0)
	_apply_freeze()


func _apply_freeze() -> void:
	if world == null:
		return
	world.paused = screen == "pause" or screen == "awaken"
	world.in_dialogue = screen == "dialogue"


# ---------------------------------------------------------------------------
# per-frame input
# ---------------------------------------------------------------------------
func _process(delta: float) -> void:
	t_anim += delta
	guard = max(0.0, guard - delta)
	banner_t = max(0.0, banner_t - delta)
	hurt_t = max(0.0, hurt_t - delta)
	fade_t = max(0.0, fade_t - delta)
	saved_t = max(0.0, saved_t - delta)
	fail_t = max(0.0, fail_t - delta)
	boss_intro_t = max(0.0, boss_intro_t - delta)
	msg_t = max(0.0, msg_t - delta)
	dlg_guard = max(0.0, dlg_guard - delta)
	awaken_guard = max(0.0, awaken_guard - delta)
	var i := toasts.size() - 1
	while i >= 0:
		toasts[i].t -= delta
		if toasts[i].t <= 0.0:
			toasts.remove_at(i)
		i -= 1
	while Game.toasts.size() > 0:
		var txt = Game.toasts.pop_front()
		toasts.append({"text": str(txt), "t": 3.8})
		if toasts.size() > 5:
			toasts.pop_front()
	_sample_raw()
	if world != null and world.active:
		_poll_input()
		if world.touch != null:
			world.touch.visible = Game.touch_enabled() and screen == "game" and world.player != null and world.player.is_alive() and world.respawn_timer < 0.0
	queue_redraw()


func _poll_input() -> void:
	match screen:
		"game":
			if world.respawn_timer < 0.0 and world.player != null and world.player.is_alive() and guard <= 0.0:
				if Game.awaken_queue.size() > 0:
					_begin_awaken()
				elif Game.just("pause"):
					open_pause(4)
				elif Game.just("inventory"):
					open_pause(0)
				elif Game.just("map"):
					open_pause(2)
				elif Game.just("quests"):
					open_pause(3)
		"awaken":
			if awaken_guard <= 0.0 and (Game.just("interact") or Game.just("accept") or Game.just("attack") or Game.just("jump") or Game.just("back")):
				screen = "game"
				guard = 0.15
				Game.sfx("ui_close", -4.0)
				_apply_freeze()
		"dialogue":
			if dlg_guard <= 0.0 and (Game.just("interact") or Game.just("accept") or Game.just("attack") or Game.just("jump")):
				dlg_page += 1
				if dlg_page >= dlg_pages.size():
					screen = "game"
					guard = 0.1
					Game.sfx("ui_close", -5.0)
					_apply_freeze()
				else:
					Game.sfx("ui_move", -6.0)
		"pause":
			if guard > 0.0:
				return
			if in_settings:
				_settings_input()
			else:
				_pause_input()


func _begin_awaken() -> void:
	awaken_kind = str(Game.awaken_queue.pop_front())
	screen = "awaken"
	awaken_guard = 0.35
	Game.sfx("ability_ready", -1.0)
	_apply_freeze()


var _prev_keys: Dictionary = {}
var _raw_now: Dictionary = {}


func _sample_raw() -> void:
	for c in [KEY_A, KEY_D, KEY_Q, KEY_E]:
		var now := Input.is_key_pressed(c)
		_raw_now[c] = now and not bool(_prev_keys.get(c, false))
		_prev_keys[c] = now


func _raw_just(c: int) -> bool:
	return bool(_raw_now.get(c, false))


func _pause_input() -> void:
	if Game.just("pause") or Game.just("back"):
		close_pause()
		return
	if _raw_just(KEY_Q):
		tab = posmod(tab - 1, TABS.size()); Game.sfx("ui_move", -6.0); return
	if _raw_just(KEY_E):
		tab = posmod(tab + 1, TABS.size()); Game.sfx("ui_move", -6.0); return
	if Game.just("inventory"):
		if tab == 0: close_pause(); return
		tab = 0; Game.sfx("ui_move", -6.0); return
	if Game.just("map"):
		tab = 2; Game.sfx("ui_move", -6.0); return
	if Game.just("quests"):
		tab = 3; Game.sfx("ui_move", -6.0); return
	if tab != 1:
		if Game.just("move_left"):
			tab = posmod(tab - 1, TABS.size()); Game.sfx("ui_move", -6.0); return
		if Game.just("move_right"):
			tab = posmod(tab + 1, TABS.size()); Game.sfx("ui_move", -6.0); return
	match tab:
		1:
			if Game.just("move_up"):
				equip_sel = posmod(equip_sel - 1, 3); Game.sfx("ui_move", -6.0)
			elif Game.just("move_down"):
				equip_sel = posmod(equip_sel + 1, 3); Game.sfx("ui_move", -6.0)
			elif Game.just("move_left"):
				_cycle_equip(-1)
			elif Game.just("move_right"):
				_cycle_equip(1)
		4:
			if Game.just("move_up"):
				sys_sel = posmod(sys_sel - 1, 4); Game.sfx("ui_move", -6.0)
			elif Game.just("move_down"):
				sys_sel = posmod(sys_sel + 1, 4); Game.sfx("ui_move", -6.0)
			elif _confirm():
				_system_action()


func _confirm() -> bool:
	return Game.just("accept") or Game.just("attack")


func _system_action() -> void:
	match sys_sel:
		0:
			close_pause()
		1:
			var b = world.boss
			if b != null and b.active and not b.dead:
				Game.sfx("denied", -4.0)
				say("Cannot save during a boss battle!")
				return
			if Game.save_game():
				on_saved()
				Game.sfx("save", -3.0)
				say("Game saved.")
			else:
				say("Save failed.")
		2:
			in_settings = true
			set_sel = 0
			Game.sfx("ui_open", -5.0)
		3:
			if Game.save_game():
				toast("Saved.")
			world.active = false
			Game.stop_music(0.3)
			world.returned_to_title.emit()


func _settings_input() -> void:
	if Game.just("back") or Game.just("pause"):
		in_settings = false
		Game.sfx("ui_back", -5.0)
		Game.save_settings()
		return
	if Game.just("move_up"):
		set_sel = posmod(set_sel - 1, SET_ROWS.size()); Game.sfx("ui_move", -6.0)
	elif Game.just("move_down"):
		set_sel = posmod(set_sel + 1, SET_ROWS.size()); Game.sfx("ui_move", -6.0)
	elif _confirm():
		if set_sel == 4:
			Game.settings.shake = not bool(Game.settings.shake); Game.sfx("ui_select", -5.0); Game.save_settings()
		elif set_sel == 5:
			_cycle_touch(1)
		elif set_sel == 6:
			in_settings = false; Game.sfx("ui_back", -5.0); Game.save_settings()
		return
	var dir := 0
	if Game.just("move_left"):
		dir = -1
	elif Game.just("move_right"):
		dir = 1
	if dir == 0:
		return
	if set_sel <= 3:
		var keys := ["master", "music", "sfx", "amb"]
		var k: String = keys[set_sel]
		Game.settings[k] = clampi(int(Game.settings[k]) + dir * 5, 0, 100)
		Game.apply_audio()
		Game.save_settings()
		if set_sel == 2:
			Game.sfx("ui_move", -4.0)
	elif set_sel == 5:
		_cycle_touch(dir)
	elif set_sel == 4:
		Game.settings.shake = not bool(Game.settings.shake)
		Game.save_settings()


func _cycle_touch(dir: int) -> void:
	var modes := ["auto", "on", "off"]
	var idx := modes.find(str(Game.settings.touch))
	if idx < 0:
		idx = 0
	Game.settings.touch = modes[posmod(idx + dir, 3)]
	Game.save_settings()
	Game.sfx("ui_select", -5.0)


func _cycle_equip(dir: int) -> void:
	var lists := [Game.owned_weapons(), Game.owned_armors(), Game.owned_relics()]
	var arr: Array = lists[equip_sel]
	var key: String = EQUIP_KEYS[equip_sel]
	var cur := str(Game.S[key])
	var idx := arr.find(cur)
	if idx < 0:
		idx = 0
	idx = posmod(idx + dir, arr.size())
	var nxt := str(arr[idx])
	if nxt == cur:
		Game.sfx("denied", -8.0)
		return
	Game.S[key] = nxt
	Game.S.hp = min(Game.max_hp(), float(Game.S.hp))
	Game.sfx("ui_select", -4.0)


# ---------------------------------------------------------------------------
# mouse hotzones
# ---------------------------------------------------------------------------
func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		if guard > 0.0 or world == null or not world.active:
			return
		var mp: Vector2 = event.position
		click_x = mp.x
		for h in hot:
			if (h[0] as Rect2).has_point(mp):
				var cb: Callable = h[1]
				cb.call()
				accept_event()
				return
		if screen == "dialogue" and dlg_guard <= 0.0:
			dlg_page += 1
			if dlg_page >= dlg_pages.size():
				screen = "game"
				guard = 0.1
				_apply_freeze()
		elif screen == "awaken" and awaken_guard <= 0.0:
			screen = "game"
			guard = 0.15
			_apply_freeze()


func _hot(r: Rect2, cb: Callable) -> void:
	hot.append([r, cb])


# ---------------------------------------------------------------------------
# drawing
# ---------------------------------------------------------------------------
func _draw() -> void:
	hot.clear()
	if world == null or not world.active:
		return
	if screen == "pause":
		# the pause overlay owns the whole screen: no HUD/toasts bleeding through behind it
		_draw_pause()
	else:
		_draw_game_hud()
		if screen == "dialogue":
			_draw_dialogue()
		elif screen == "awaken":
			_draw_awaken()
	if fade_t > 0.0:
		var a: float = clampf(fade_t / 0.55, 0.0, 1.0) * 0.9
		draw_rect(Rect2(0, 0, 640, 360), Color(0.02, 0.01, 0.05, a))


func _stat_right(rx: float, y: float, icon: String, text: String, col: Color) -> float:
	var w := Game.text_w(text, 10)
	var total := w + 19.0
	var x := rx - total
	draw_texture(Game.tex("ui/" + icon), Vector2(x, y - 2))
	Game.dt_sh(self, x + 18.0, y, text, 10, col)
	return x - 8.0


func _fail_text(reason: String) -> String:
	match reason:
		"energy": return "NOT ENOUGH ENERGY"
		"cooldown": return "RECHARGING"
		"locked": return "ABILITY LOCKED"
		"potion": return "NO POTIONS"
	return "DENIED"


func _draw_game_hud() -> void:
	var S = Game.S
	var pl = world.player
	var accent := Color(str(world.meta_region.get("accent", "#8fd8ff")))
	# frozen moment tint
	if world.freeze_flash > 0.01:
		draw_rect(Rect2(0, 0, 640, 360), Color(0.45, 0.75, 1.0, 0.15 * world.freeze_flash))
	# hurt / low health vignette bands
	var low := 0.0
	if float(S.hp) > 0.0 and float(S.hp) / Game.max_hp() < 0.3 and world.respawn_timer < 0.0:
		low = 0.10 + 0.07 * sin(t_anim * 6.0)
	var red_a: float = clampf(hurt_t * 0.55, 0.0, 0.45) + low
	if red_a > 0.01:
		for i in 4:
			var th := 24.0 - float(i) * 6.0
			var a := red_a * (1.0 - float(i) * 0.28)
			if th <= 0.0:
				continue
			var col := Color(0.85, 0.08, 0.18, a)
			draw_rect(Rect2(0, 0, 640, th), col)
			draw_rect(Rect2(0, 360 - th, 640, th), col)
			draw_rect(Rect2(0, th, th * 0.7, 360 - th * 2.0), col)
			draw_rect(Rect2(640 - th * 0.7, th, th * 0.7, 360 - th * 2.0), col)

	# ---- top-left vitals
	var mhp: float = Game.max_hp()
	var hp: float = float(S.hp)
	Game.draw_bar_frame(self, "bar_frame_health", "bar_fill_hp", 8, 6, hp / max(1.0, mhp), Rect2(15, 4, 64, 6))
	Game.dt_sh(self, 95, 8, "%d/%d" % [int(ceil(hp)), int(mhp)], 10, Color(1.0, 0.9, 0.92))
	Game.draw_bar_frame(self, "bar_frame_energy", "bar_fill_energy", 8, 22, float(S.energy) / max(1.0, Game.max_energy()), Rect2(15, 4, 64, 6))
	Game.dt_sh(self, 95, 24, "%d/%d" % [int(float(S.energy)), int(Game.max_energy())], 10, Color(0.85, 0.95, 1.0))
	draw_texture(Game.tex("ui/ic_potion"), Vector2(140, 19))
	Game.dt_sh(self, 158, 21, "x%d" % int(S.potions), 10, Color(0.9, 1.0, 0.9))

	# ---- top-right counters
	var rx := 632.0
	rx = _stat_right(rx, 8, "ic_fragment", "%d/7" % S.fragments.size(), Color(1.0, 0.72, 0.9))
	rx = _stat_right(rx, 8, "ic_crystal", "%d" % int(S.crystals), Color(0.6, 0.9, 1.0))
	rx = _stat_right(rx, 8, "ic_coin", "%d" % int(S.coins), Color(1.0, 0.88, 0.5))

	# ---- toasts (below counters, right aligned)
	for i in toasts.size():
		var t: Dictionary = toasts[i]
		var a: float = clampf(float(t.t) / 0.5, 0.0, 1.0)
		var txt: String = str(t.text)
		var tw := Game.text_w(txt, 10)
		var tx := 632.0 - tw
		var ty := 30.0 + float(i) * 14.0
		draw_rect(Rect2(tx - 8, ty - 2, tw + 14, 13), Color(0.03, 0.02, 0.08, 0.72 * a))
		Game.dt_r(self, 630, ty, txt, 10, Color(0.98, 0.94, 0.82, a))

	# ---- ability bar (bottom-left)
	if pl != null:
		for i in 4:
			var ab: Dictionary = Game.ABILITIES[i]
			var sx := 8.0 + float(i) * 29.0
			var sy := 325.0
			var owned: bool = Game.has_ability(str(ab.id))
			draw_texture(Game.tex("ui/slot_empty"), Vector2(sx - 1, sy - 1))
			var icon_name := "ability_" + str(ab.id) + ("" if owned else "_locked")
			draw_texture(Game.tex("ui/" + icon_name), Vector2(sx, sy))
			if owned:
				var cd: float = float(pl.ab_cd[i])
				if cd > 0.0:
					var frac: float = clampf(cd / max(0.01, float(pl.ab_cd_max[i])), 0.0, 1.0)
					var h: float = floor(22.0 * frac)
					draw_rect(Rect2(sx, sy + 22.0 - h, 22, h), Color(0.02, 0.02, 0.08, 0.78))
					Game.dt_c(self, sx + 11, sy + 6, str(int(ceil(cd))), 10, Color(1, 1, 1, 0.96))
				elif float(S.energy) < Game.ability_cost(i):
					draw_rect(Rect2(sx, sy, 22, 22), Color(0.05, 0.02, 0.1, 0.45))
			Game.dt_c(self, sx + 11, sy + 24, str(ab.key), 10, Color(0.88, 0.85, 1.0, 0.95) if owned else Color(0.45, 0.43, 0.6, 0.8))
			if fail_idx == i and fail_t > 0.0:
				var fa: float = clampf(fail_t * 2.2, 0.0, 1.0)
				var ftxt := _fail_text(fail_reason)
				var fw := Game.text_w(ftxt, 10)
				var fx := clampf(sx + 11.0 - fw * 0.5, 4.0, 636.0 - fw)
				Game.dt_sh(self, fx, sy - 13, ftxt, 10, Color(1.0, 0.42, 0.48, fa))

	# ---- interact prompt
	if screen == "game" and world.prompt_text != "" and pl != null and pl.is_alive():
		var ptxt: String = "[W] " + str(world.prompt_text)
		var ptw: float = float(Game.text_w(ptxt, 10))
		var pbw: float = ptw + 22.0
		var pbx: float = floorf(320.0 - pbw * 0.5)
		Game.panel(self, Rect2(pbx, 298, pbw, 21), "panel_inset")
		Game.dt_sh(self, pbx + 11.0, 303, ptxt, 10, Color(0.95, 0.93, 1.0))

	# ---- region / room banner
	if banner_t > 0.0 and screen == "game":
		var ba: float = clampf(minf(banner_t, 3.6 - banner_t) / 0.5, 0.0, 1.0)
		draw_rect(Rect2(0, 54, 640, 48), Color(0.02, 0.015, 0.06, 0.6 * ba))
		draw_rect(Rect2(120, 54, 400, 1), Color(accent.r, accent.g, accent.b, 0.75 * ba))
		draw_rect(Rect2(120, 101, 400, 1), Color(accent.r, accent.g, accent.b, 0.75 * ba))
		Game.dt_sh(self, 320, 58, banner_title, 20, Color(1, 0.96, 0.9, ba), true)
		Game.dt_c(self, 320, 85, banner_sub, 10, Color(accent.r, accent.g, accent.b, ba))

	# ---- saved flash
	if saved_t > 0.0:
		var sa: float = clampf(minf(saved_t, 1.8 - saved_t) / 0.4, 0.0, 1.0)
		Game.dt_sh(self, 320, 112, "GAME SAVED", 10, Color(1.0, 0.88, 0.55, sa), true)

	# ---- boss bar
	var b = world.boss
	if b != null and is_instance_valid(b) and (b.active or b.dead) and not (b.dead and b.state_t > 2.6):
		var ba2 := 1.0
		if b.dead:
			ba2 = clampf(1.0 - (b.state_t - 1.9) / 0.7, 0.0, 1.0)
		var bx := 232.0
		var by := 24.0
		var bfrac: float = clampf(b.hp / max(1.0, b.max_hp), 0.0, 1.0)
		draw_texture(Game.tex("ui/boss_bar_frame"), Vector2(bx, by), Color(1, 1, 1, ba2))
		var bw := int(floor(152.0 * bfrac))
		var done := 0
		var ft := Game.tex("ui/bar_fill_boss")
		while done < bw:
			var seg: int = min(8, bw - done)
			draw_texture_rect_region(ft, Rect2(bx + 12 + done, by + 9, seg, 6), Rect2(0, 0, seg, 8), Color(1, 1, 1, ba2))
			done += seg
		var bn := str(b.info.get("name", "")).to_upper()
		if b.phase == 2:
			bn += "  -  II"
		Game.dt_sh(self, 320, 8, bn, 10, Color(1.0, 0.9, 0.75, ba2), true)
		if not b.dead and ba2 > 0.5:
			if b.frozen > 0.0:
				Game.dt_c(self, 320, 49, "FROZEN  %.1fs" % b.frozen, 10, Color(0.62, 0.88, 1.0, 0.95))
			elif b.invuln:
				Game.dt_c(self, 320, 49, "INVULNERABLE", 10, Color(1.0, 0.6, 0.7, 0.95))
			elif b.stagger > 0.0:
				Game.dt_c(self, 320, 49, "STAGGERED", 10, Color(1.0, 0.82, 0.45, 0.95))

	# ---- boss intro splash
	if boss_intro_t > 0.0 and screen == "game":
		var ia: float = clampf(minf(boss_intro_t, 1.9 - boss_intro_t) / 0.35, 0.0, 1.0)
		draw_rect(Rect2(0, 138, 640, 62), Color(0.02, 0.01, 0.05, 0.68 * ia))
		draw_rect(Rect2(90, 138, 460, 1), Color(1.0, 0.82, 0.5, 0.8 * ia))
		draw_rect(Rect2(90, 199, 460, 1), Color(1.0, 0.82, 0.5, 0.8 * ia))
		Game.dt_sh(self, 320, 145, boss_intro_name.to_upper(), 20, Color(1.0, 0.92, 0.78, ia), true)
		Game.dt_c(self, 320, 175, boss_intro_sub, 10, Color(0.95, 0.62, 0.62, ia))

	# ---- death overlay
	if pl != null:
		var da := 0.0
		if pl.state == "dead":
			da = clampf(pl.state_t / 0.7, 0.0, 1.0)
		if da > 0.0:
			draw_rect(Rect2(0, 0, 640, 360), Color(0.03, 0.0, 0.04, da * 0.8))
			if da > 0.45:
				Game.dt_sh(self, 320, 148, "TIME CLAIMS YOU", 20, Color(1.0, 0.5, 0.58, clampf((da - 0.45) * 2.5, 0.0, 1.0)), true)
				Game.dt_c(self, 320, 178, "The last Save Statue calls you back...", 10, Color(0.86, 0.82, 0.95, clampf((da - 0.45) * 2.5, 0.0, 1.0)))


# ---------------------------------------------------------------------------
# dialogue
# ---------------------------------------------------------------------------
func _draw_dialogue() -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color(0.02, 0.01, 0.05, 0.35))
	var r := Rect2(36, 232, 568, 116)
	Game.panel(self, r, "panel_ornate")
	# portrait (framed inset first, then the 64x64 bust on top)
	Game.panel(self, Rect2(48, 248, 68, 68), "panel_inset")
	draw_texture(Game.tex("ui/" + dlg_portrait), Vector2(50, 250))
	# name
	Game.dt(self, 128, 250, dlg_speaker, 20, C_GOLD)
	draw_rect(Rect2(128, 272, 452, 1), Color(0.45, 0.4, 0.6, 0.7))
	var page := str(dlg_pages[min(dlg_page, dlg_pages.size() - 1)])
	var lines := Game.wrap(page, 10, 452.0)
	var y := 280.0
	for i in min(lines.size(), 4):
		Game.dt(self, 128, y, lines[i], 10, C_TEXT)
		y += 13.0
	# page dots (bottom-left of the text column) / continue indicator (bottom-right)
	var total := dlg_pages.size()
	for i in total:
		var dx := 128.0 + float(i) * 7.0
		var on := i == dlg_page
		draw_rect(Rect2(dx, 334, 4, 4), C_GOLD if on else Color(0.35, 0.32, 0.5))
	if fmod(t_anim, 0.9) < 0.6:
		Game.dt_r(self, 588, 328, "[W] Continue", 10, Color(0.75, 0.72, 0.9))


# ---------------------------------------------------------------------------
# pause overlay + tabs
# ---------------------------------------------------------------------------
func _frame(r: Rect2, col: Color, th: float = 1.0) -> void:
	draw_rect(Rect2(r.position.x, r.position.y, r.size.x, th), col)
	draw_rect(Rect2(r.position.x, r.position.y + r.size.y - th, r.size.x, th), col)
	draw_rect(Rect2(r.position.x, r.position.y, th, r.size.y), col)
	draw_rect(Rect2(r.position.x + r.size.x - th, r.position.y, th, r.size.y), col)


func _tab_click(i: int) -> void:
	if tab != i:
		tab = i
		in_settings = false
		Game.sfx("ui_move", -6.0)


func _sys_click(i: int) -> void:
	sys_sel = i
	_system_action()


func _set_click(i: int) -> void:
	set_sel = i
	Game.sfx("ui_move", -6.0)
	if i == 4:
		Game.settings.shake = not bool(Game.settings.shake)
		Game.save_settings()
		Game.sfx("ui_select", -5.0)
	elif i == 5:
		_cycle_touch(1)
	elif i == 6:
		in_settings = false
		Game.sfx("ui_back", -5.0)
		Game.save_settings()


func _set_slider(i: int) -> void:
	# the drawn bar spans x 320..480 (160 px); clicks in the surrounding hot zone clamp to 0/100
	set_sel = i
	var keys := ["master", "music", "sfx", "amb"]
	var k: String = keys[i]
	Game.settings[k] = clampi(int(round((click_x - 320.0) / 160.0 * 100.0)), 0, 100)
	Game.apply_audio()
	Game.save_settings()


func _draw_pause() -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color(0.03, 0.02, 0.07, 0.84))
	for i in TABS.size():
		var r := Rect2(56.0 + float(i) * 106.0, 9.0, 100.0, 22.0)
		var sbn := "btn_hover" if (i == tab and not in_settings) else "btn_normal"
		draw_style_box(Game.sb(sbn), r)
		Game.dt_c(self, r.position.x + 50.0, 15.0, TABS[i], 10, C_GOLD if (i == tab and not in_settings) else C_DIM)
		_hot(r, _tab_click.bind(i))
	Game.panel(self, Rect2(56, 38, 528, 292), "panel_dark")
	if in_settings:
		_draw_settings()
	else:
		match tab:
			0: _draw_inv()
			1: _draw_equip()
			2: _draw_map()
			3: _draw_quests()
			4: _draw_system()
	var hint := "Q/E: Switch Tab   Enter/J: Select   Esc: Close"
	if tab == 1 and not in_settings:
		hint = "A/D: Change Gear   W/S: Select Slot   Q/E: Switch Tab   Esc: Close"
	elif in_settings:
		hint = "W/S: Select   A/D: Adjust   Esc: Back"
	Game.dt_c(self, 320, 338, hint, 10, C_DIM)


func _draw_settings() -> void:
	Game.dt_c(self, 320, 50, "SETTINGS", 20, C_GOLD)
	var keys := ["master", "music", "sfx", "amb"]
	for i in SET_ROWS.size():
		var y := 88.0 + float(i) * 26.0
		var sel := i == set_sel
		if sel:
			draw_rect(Rect2(140, y - 4, 360, 22), Color(0.25, 0.22, 0.42, 0.55))
			Game.dt(self, 128, y + 1, ">", 10, C_GOLD)
		Game.dt(self, 146, y + 1, SET_ROWS[i], 10, C_GOLD if sel else C_TEXT)
		if i <= 3:
			var v := int(Game.settings[keys[i]])
			draw_rect(Rect2(320, y + 3, 160, 8), Color(0.1, 0.08, 0.18, 1.0))
			draw_rect(Rect2(320, y + 3, floor(160.0 * v / 100.0), 8), Color(0.55, 0.82, 1.0, 0.95))
			_frame(Rect2(320, y + 3, 160, 8), Color(0.45, 0.42, 0.62), 1.0)
			Game.dt_r(self, 530, y + 1, "%d%%" % v, 10, C_TEXT)
			_hot(Rect2(316, y - 4, 220, 22), _set_slider.bind(i))
		elif i == 4:
			Game.dt_r(self, 480, y + 1, "ON" if bool(Game.settings.shake) else "OFF", 10, C_GREEN if bool(Game.settings.shake) else C_RED)
			_hot(Rect2(316, y - 4, 220, 22), _set_click.bind(i))
		elif i == 5:
			var tm := str(Game.settings.touch)
			Game.dt_r(self, 480, y + 1, tm.to_upper(), 10, C_BLUE)
			_hot(Rect2(316, y - 4, 220, 22), _set_click.bind(i))
		else:
			Game.dt_r(self, 480, y + 1, "Esc", 10, C_DIM)
			_hot(Rect2(316, y - 4, 220, 22), _set_click.bind(i))


func _draw_item_frame(it: String, x: float, y: float, sz: float = 24.0) -> void:
	if Game.WEAPONS.has(it):
		var t := Game.tex("props/" + it)
		var fr := int(t_anim * 5.0) % 4
		draw_texture_rect_region(t, Rect2(x, y, sz, sz), Rect2(fr * 24, 0, 24, 24))
	else:
		var t2 := Game.tex("props/" + it)
		draw_texture_rect_region(t2, Rect2(x + sz * 0.15, y + sz * 0.15, sz * 0.7, sz * 0.7), Rect2(0, 0, 16, 16))


func _draw_inv() -> void:
	var S = Game.S
	# ---- left: profile + stats
	Game.panel(self, Rect2(70, 50, 68, 68), "panel_inset")
	draw_texture(Game.tex("ui/portrait_nox"), Vector2(72, 52))
	Game.dt(self, 146, 52, "NOX", 20, C_GOLD)
	Game.dt(self, 146, 74, "Timebearer", 10, C_BLUE)
	Game.dt(self, 146, 88, "Lv. %d" % (1 + Game.bosses_defeated()), 10, C_DIM)
	var lines := [
		"ATK  %d" % int(Game.atk()),
		"MAX HP  %d" % int(Game.max_hp()),
		"MAX ENERGY  %d" % int(Game.max_energy()),
		"POTIONS  %d/%d" % [int(S.potions), int(S.max_potions)],
		"KILLS  %d" % int(S.kills),
		"DEATHS  %d" % int(S.deaths),
		"TIME  %s" % Game.fmt_time(float(S.playtime)),
		"CHESTS  %d/13" % Game.chest_count(),
		"KEEPERS  %d/7" % Game.bosses_defeated(),
	]
	for i in lines.size():
		Game.dt(self, 70, 128.0 + float(i) * 13.0, lines[i], 10, C_TEXT)
	Game.dt(self, 70, 254, "OBJECTIVE", 10, C_GOLD)
	var obj := Game.wrap(Game.objective_text(), 10, 172.0)
	for i in min(obj.size(), 4):
		Game.dt(self, 70, 268.0 + float(i) * 12.0, obj[i], 10, C_TEXT)
	# ---- right: fragments, quest items, treasures
	var rx := 256.0
	Game.dt(self, rx, 50, "LOST FRAGMENTS  %d/7" % S.fragments.size(), 10, C_GOLD)
	for i in 7:
		var sx := rx + float(i) * 28.0
		draw_texture(Game.tex("ui/slot_empty"), Vector2(sx, 64))
		var reg: String = Game.REGION_ORDER[i]
		if S.fragments.has("frag_" + reg):
			draw_texture_rect_region(Game.tex("props/lost_fragment"), Rect2(sx + 4, 68, 16, 16), Rect2(0, 0, 16, 16))
		else:
			draw_texture(Game.tex("ui/ic_lock"), Vector2(sx + 4, 68), Color(1, 1, 1, 0.35))
	Game.dt(self, rx, 96, "QUEST ITEMS", 10, C_GOLD)
	var qi := 0
	for it in ["ember_ore", "drowned_pearl", "knight_sigil"]:
		var cnt := int(S.items.get(it, 0))
		var iy := 110.0 + float(qi) * 15.0
		draw_texture_rect_region(Game.tex("props/" + it), Rect2(rx, iy, 14, 14), Rect2(0, 0, 16, 16), Color(1, 1, 1, 1.0 if cnt > 0 else 0.35))
		Game.dt(self, rx + 20, iy, "%s  x%d" % [str(Game.ITEM_INFO[it].name), cnt], 10, C_TEXT if cnt > 0 else C_DIM)
		qi += 1
	Game.dt(self, rx, 160, "TREASURES", 10, C_GOLD)
	var ry := 174.0
	var any_it := false
	for it in ["sword_tempered", "sword_eternal", "armor_cloak", "armor_plate", "armor_boots", "relic_compass", "relic_eye"]:
		if not S.items.has(it):
			continue
		any_it = true
		_draw_item_frame(it, rx, ry - 2.0, 20.0)
		var equipped: bool = str(S.weapon) == it or str(S.armor) == it or str(S.relic) == it
		var nm := str(Game.WEAPONS.get(it, Game.ARMORS.get(it, Game.RELICS.get(it, {name: it}))).name)
		Game.dt(self, rx + 26, ry + 2, nm, 10, C_TEXT)
		if equipped:
			Game.dt_r(self, 566, ry + 2, "equipped", 10, C_GOLD)
		ry += 18.0   # all 7 treasures stay above the coins & crystals strip at y 302
	if not any_it:
		Game.dt(self, rx, ry, "No treasures found yet.", 10, C_DIM)
	# coins & crystals strip
	draw_texture(Game.tex("ui/ic_crystal"), Vector2(rx, 302))
	Game.dt(self, rx + 18, 305, "%d" % int(S.crystals), 10, C_BLUE)
	draw_texture(Game.tex("ui/ic_coin"), Vector2(rx + 56, 302))
	Game.dt(self, rx + 74, 305, "%d" % int(S.coins), 10, C_GOLD)


func _draw_equip() -> void:
	var S = Game.S
	var lists := [Game.owned_weapons(), Game.owned_armors(), Game.owned_relics()]
	var heads := ["WEAPON", "ARMOR", "RELIC"]
	var keys := ["weapon", "armor", "relic"]
	for i in 3:
		var x := 68.0 + float(i) * 174.0
		var r := Rect2(x, 48, 162, 240)
		if i == equip_sel:
			draw_style_box(Game.sb("panel_inset"), r)
			_frame(r, C_GOLD)
		else:
			draw_style_box(Game.sb("panel_inset"), r)
		Game.dt_c(self, x + 81, 56, heads[i], 10, C_GOLD if i == equip_sel else C_DIM)
		var arr: Array = lists[i]
		var cur := str(S[keys[i]])
		var idx := arr.find(cur)
		if idx < 0:
			idx = 0
		# icon
		if cur == "":
			Game.dt_c(self, x + 81, 98, "- none -", 10, C_DIM)
		elif Game.WEAPONS.has(cur):
			var t := Game.tex("props/" + cur)
			var fr := int(t_anim * 6.0) % 4
			draw_texture_rect_region(t, Rect2(x + 57, 82, 48, 48), Rect2(fr * 24, 0, 24, 24))
		else:
			draw_texture_rect_region(Game.tex("props/" + cur), Rect2(x + 57, 82, 48, 48), Rect2(0, 0, 16, 16))
		# name
		var nm := "Nothing Equipped"
		var desc := "Choose a slot with W/S, then press A/D to equip an item you own."
		if Game.WEAPONS.has(cur):
			nm = str(Game.WEAPONS[cur].name)
			desc = str(Game.WEAPONS[cur].desc)
		elif Game.ARMORS.has(cur):
			nm = str(Game.ARMORS[cur].name)
			desc = str(Game.ARMORS[cur].desc)
		elif Game.RELICS.has(cur):
			nm = str(Game.RELICS[cur].name)
			desc = str(Game.RELICS[cur].desc)
		var nlines := Game.wrap(nm, 10, 146.0)
		var ny := 138.0
		for ln in nlines:
			Game.dt_c(self, x + 81, ny, ln, 10, C_TEXT)
			ny += 12.0
		var dlines := Game.wrap(desc, 10, 146.0)
		var dy := ny + 6.0
		for k in min(dlines.size(), 7):
			Game.dt_c(self, x + 81, dy, dlines[k], 10, C_DIM)
			dy += 12.0
		# pager
		if arr.size() > 1:
			Game.dt_c(self, x + 81, 268, "<  %d / %d  >" % [idx + 1, arr.size()], 10, C_BLUE if i == equip_sel else C_DIM)
		else:
			Game.dt_c(self, x + 81, 268, "1 / 1", 10, C_DIM)
	# summary strip
	var sum1 := "ATK %d   MAX HP %d   DMG TAKEN %d%%   DASH CD %.2fs" % [int(Game.atk()), int(Game.max_hp()), int(round(Game.dmg_taken_mult() * 100.0)), 0.45 * Game.dash_cd_mult()]
	var sum2 := "SPEED x%.1f   ENERGY REGEN x%.2f   ENERGY GAIN x%.2f" % [Game.speed_mult(), Game.energy_regen_mult(), Game.energy_gain_mult()]
	Game.dt_c(self, 320, 296, sum1, 10, C_TEXT)
	Game.dt_c(self, 320, 310, sum2, 10, C_DIM)


func _draw_map() -> void:
	var S = Game.S
	var regions: Dictionary = Game.rooms_data.regions
	var x0 := 65.0
	var cw := 66.0
	var chh := 58.0
	var gap := 8.0
	var row_y := [68.0, 142.0]
	# connector lines first
	for i in 7:
		var cx := x0 + float(i) * (cw + gap)
		if S.visited.has(Game.REGION_ORDER[i] + "_explore"):
			draw_rect(Rect2(cx + cw * 0.5 - 1.0, row_y[0] + chh, 2, row_y[1] - row_y[0] - chh), Color(0.5, 0.45, 0.72, 0.8))
		if i < 6:
			var v1: bool = S.visited.has(Game.REGION_ORDER[i] + "_boss")
			var v2: bool = S.visited.has(Game.REGION_ORDER[i + 1] + "_explore")
			if v1 and v2:
				draw_rect(Rect2(cx + cw, row_y[1] + chh * 0.5 - 1.0, gap, 2), Color(0.5, 0.45, 0.72, 0.8))
	for i in 7:
		var rkey: String = Game.REGION_ORDER[i]
		var meta: Dictionary = regions[rkey]
		var accent := Color(str(meta.get("accent", "#8fd8ff")))
		var cx := x0 + float(i) * (cw + gap)
		for row in 2:
			var rid2: String = rkey + ("_explore" if row == 0 else "_boss")
			var r := Rect2(cx, row_y[row], cw, chh)
			var visited: bool = S.visited.has(rid2)
			var cur: bool = world.rid == rid2
			if not visited:
				Game.panel(self, r, "panel_inset")
				Game.dt_c(self, cx + cw * 0.5, r.position.y + 12, "? ? ?", 10, Color(0.4, 0.38, 0.55))
				draw_texture(Game.tex("ui/ic_lock"), Vector2(cx + cw * 0.5 - 6, r.position.y + 30), Color(1, 1, 1, 0.3))
				continue
			Game.panel(self, r, "panel_card")
			draw_rect(Rect2(cx + 3, row_y[row] + 3, cw - 6, chh - 6), Color(accent.r, accent.g, accent.b, 0.10))
			Game.dt_c(self, cx + cw * 0.5, r.position.y + 6, Game.REGION_SHORT[rkey], 10, accent)
			if row == 0:
				Game.dt_c(self, cx + cw * 0.5, r.position.y + 18, "EXPLORE", 10, C_DIM)
				# fragment marker
				var has_frag: bool = S.fragments.has("frag_" + rkey)
				draw_texture(Game.tex("ui/ic_fragment"), Vector2(cx + 7, row_y[row] + 36), Color(1, 1, 1, 1.0 if has_frag else 0.28))
				# chest markers
				var c1: bool = Game.flag("chest_" + rkey + "_secret")
				var c2: bool = Game.flag("chest_" + rkey + "_c2")
				var comp: bool = str(S.relic) == "relic_compass"
				draw_texture(Game.tex("ui/ic_star"), Vector2(cx + 25, row_y[row] + 36), Color(1.0, 0.85, 0.45, 1.0 if c1 else (0.65 if comp else 0.3)))
				draw_texture(Game.tex("ui/ic_star"), Vector2(cx + 43, row_y[row] + 36), Color(1.0, 0.85, 0.45, 1.0 if c2 else 0.3))
				if c1 and c2:
					Game.dt_c(self, cx + cw * 0.5, r.position.y + 29, "ALL CHESTS", 10, Color(0.65, 0.95, 0.7))
			else:
				var bdef: bool = Game.flag("boss_" + rkey)
				Game.dt_c(self, cx + cw * 0.5, r.position.y + 18, "KEEPER", 10, C_DIM)
				draw_texture(Game.tex("ui/ic_skull"), Vector2(cx + cw * 0.5 - 8, r.position.y + 33), Color(1, 0.85, 0.8, 1.0 if bdef else 0.32))
				if bdef:
					Game.dt_r(self, cx + cw - 6, r.position.y + 36, "OK", 10, C_GREEN)
				else:
					draw_texture(Game.tex("ui/ic_lock"), Vector2(cx + 6, r.position.y + 34), Color(1, 1, 1, 0.35))
			if cur:
				_frame(r.grow(2.0), C_GOLD, 2.0)
				# gold badge straddling the card's bottom border
				var bw := Game.text_w("YOU ARE HERE", 10) + 10.0
				var bx := cx + cw * 0.5 - bw * 0.5
				var by: float = float(row_y[row]) + chh - 6.0
				draw_rect(Rect2(bx, by, bw, 12), Color(0.09, 0.07, 0.17))
				_frame(Rect2(bx, by, bw, 12), Color(1.0, 0.84, 0.44, 0.85), 1.0)
				Game.dt_c(self, cx + cw * 0.5, by + 2.0, "YOU ARE HERE", 10, C_GOLD)
	# legend + info
	Game.dt(self, 70, 214, "LEGEND", 10, C_GOLD)
	draw_texture(Game.tex("ui/ic_fragment"), Vector2(122, 212))
	Game.dt(self, 140, 215, "Lost Fragment", 10, C_DIM)
	draw_texture(Game.tex("ui/ic_star"), Vector2(224, 212))
	Game.dt(self, 242, 215, "Chest opened", 10, C_DIM)
	draw_texture(Game.tex("ui/ic_skull"), Vector2(330, 212))
	Game.dt(self, 348, 215, "Keeper defeated", 10, C_DIM)
	_frame(Rect2(444, 212, 14, 13), C_GOLD)
	Game.dt(self, 464, 215, "Current location", 10, C_DIM)
	var room_title := str(world.room.get("title", world.rid))
	var line := "CURRENT: %s  -  %s" % [room_title, str(world.meta_region.get("name", ""))]
	Game.dt(self, 70, 238, line, 10, C_TEXT)
	Game.dt(self, 70, 252, str(world.meta_region.get("subtitle", "")), 10, C_DIM)
	Game.dt(self, 70, 272, "Lost Fragments %d/7    Chests %d/13    Keepers %d/7" % [S.fragments.size(), Game.chest_count(), Game.bosses_defeated()], 10, C_TEXT)
	var tip := "Fractured Compass: hidden vault chests shimmer brighter on the map."
	if str(S.relic) != "relic_compass":
		tip = "Equip the Fractured Compass to reveal hidden vault chests on the map."
	elif Game.chest_count() >= 13:
		tip = "Every chest in the fractured world has been opened."
	Game.dt(self, 70, 290, tip, 10, C_BLUE if str(S.relic) == "relic_compass" else C_DIM)
	Game.dt(self, 70, 306, "Objective: " + Game.objective_text(), 10, C_DIM)


func _quest_line(title: String, status: String, done: bool) -> Array:
	return [title, status, done]


func _draw_quests() -> void:
	var S = Game.S
	# ---- left column: quests
	Game.dt(self, 70, 50, "MAIN OBJECTIVE", 10, C_GOLD)
	var obj := Game.wrap(Game.objective_text(), 10, 230.0)
	for i in min(obj.size(), 3):
		Game.dt(self, 70, 65.0 + float(i) * 12.0, obj[i], 10, C_TEXT)
	Game.dt(self, 70, 106, "Keepers defeated: %d / 7" % Game.bosses_defeated(), 10, C_BLUE)
	Game.dt(self, 70, 124, "SIDE QUESTS", 10, C_GOLD)
	var quests: Array = []
	# blacksmith
	var bs_ore := int(S.items.get("ember_ore", 0))
	if S.items.has("sword_tempered"):
		quests.append(["The Blacksmith's Forge", "Complete. The Tempered Time Blade was forged (ATK 20).", true])
	else:
		var q := "Bring 2 Ember Ore to the Blacksmith in the Burning Depths. (%d/2)" % bs_ore
		if int(S.quest.get("blacksmith", 0)) == 0:
			q = "Not started. Seek the Blacksmith in the Burning Depths."
		quests.append(["The Blacksmith's Forge", q, false])
	# merchant
	if Game.flag("merchant_pearls_done"):
		quests.append(["The Lost Merchant's Tonic", "Complete. The potion tonic was brewed.", true])
	else:
		var q2 := "Bring a Drowned Pearl to the Lost Merchant in the Drowned City."
		if int(S.quest.get("merchant", 0)) == 0:
			q2 = "Not started. A merchant waits in the Drowned City."
		quests.append(["The Lost Merchant's Tonic", q2, false])
	# knight
	if Game.flag("knight_blessing"):
		quests.append(["The Last Knight's Oath", "Complete. The Knight's Oath grants +3 ATK.", true])
	else:
		var q3 := "Recover the Knight's Sigil in the Fractured Realm."
		if int(S.quest.get("knight", 0)) == 0:
			q3 = "Not started. A lone knight lingers in the Fractured Realm."
		quests.append(["The Last Knight's Oath", q3, false])
	var qy := 140.0
	for qd in quests:
		Game.dt(self, 70, qy, ("[DONE] " if bool(qd[2]) else "[ ] ") + str(qd[0]), 10, C_GREEN if bool(qd[2]) else C_GOLD)
		qy += 13.0
		var sl := Game.wrap(str(qd[1]), 10, 230.0)
		for ln in sl:
			Game.dt(self, 78, qy, ln, 10, C_DIM if not bool(qd[2]) else Color(0.62, 0.85, 0.68))
			qy += 12.0
		qy += 6.0
	# ---- right column: achievements
	var unlocked: int = int(S.achievements.size())
	Game.dt(self, 326, 50, "ACHIEVEMENTS  %d/%d" % [unlocked, Game.ACHIEVEMENTS.size()], 10, C_GOLD)
	for i in Game.ACHIEVEMENTS.size():
		var a: Dictionary = Game.ACHIEVEMENTS[i]
		var got: bool = S.achievements.has(str(a.id))
		var ay := 66.0 + float(i) * 16.5
		if got:
			draw_rect(Rect2(322, ay - 2, 244, 14), Color(0.28, 0.24, 0.12, 0.35))
		Game.dt(self, 326, ay, "✓" if got else "✖", 10, C_GOLD if got else Color(0.4, 0.38, 0.55))
		Game.dt(self, 340, ay, str(a.name), 10, C_TEXT if got else C_DIM)


func _draw_system() -> void:
	Game.dt_c(self, 320, 50, "PAUSE", 20, C_GOLD)
	var opts := ["Resume", "Save Game", "Settings", "Return to Title"]
	for i in opts.size():
		var r := Rect2(210, 84.0 + float(i) * 30.0, 220, 24)
		draw_style_box(Game.sb("btn_hover" if i == sys_sel else "btn_normal"), r)
		Game.dt_c(self, 320, r.position.y + 7, opts[i], 10, C_GOLD if i == sys_sel else C_TEXT)
		_hot(r, _sys_click.bind(i))
	if msg_t > 0.0:
		Game.dt_c(self, 320, 208, msg_text, 10, C_GOLD if msg_t > 0.6 else Color(1.0, 0.84, 0.44, clampf(msg_t / 0.6, 0.0, 1.0)))
	Game.panel(self, Rect2(90, 226, 460, 92), "panel_inset")
	Game.dt_c(self, 320, 234, "CONTROLS", 10, C_GOLD)
	Game.dt_c(self, 320, 250, "Move A/D  -  Jump Space/Z  -  Attack J/X  -  Dash Shift/C  -  Potion H/V", 10, C_TEXT)
	Game.dt_c(self, 320, 264, "Time Abilities Q/E/R/F (or 1/2/3/4)  -  Interact W/Enter", 10, C_TEXT)
	Game.dt_c(self, 320, 278, "Inventory I/Tab  -  Map M  -  Quests L  -  Pause Esc/P", 10, C_TEXT)
	Game.dt_c(self, 320, 296, "Slot %d   -   Playtime %s   -   Keepers %d/7" % [int(Game.S.slot), Game.fmt_time(float(Game.S.playtime)), Game.bosses_defeated()], 10, C_DIM)


# ---------------------------------------------------------------------------
# ability awakening overlay
# ---------------------------------------------------------------------------
func _draw_awaken() -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color(0.02, 0.01, 0.06, 0.66))
	var r := Rect2(160, 80, 320, 200)
	Game.panel(self, r, "panel_ornate")
	var ids := ["freeze", "rewind", "break", "shift"]
	var idx := ids.find(awaken_kind)
	var title := "TEMPORAL AWAKENING"
	var nm := ""
	var desc := ""
	var footer := ""
	var icon := ""
	var use_ability_icon := false
	if idx >= 0:
		var ab: Dictionary = Game.ABILITIES[idx]
		nm = str(ab.name).to_upper()
		desc = str(ab.desc)
		footer = "Cost %d energy   -   Cooldown %.1fs   -   Key %s" % [int(Game.ability_cost(idx)), Game.ability_cd(idx), str(ab.key)]
		icon = "ability_" + str(ab.id)
		use_ability_icon = true
	else:
		match awaken_kind:
			"energy30":
				nm = "HOURGLASS UNBOUND"
				desc = "Maximum Temporal Energy increased by 30. The hours pool deeper within you."
				icon = "ic_hourglass"
			"hp25":
				nm = "LIFE EXTENDED"
				desc = "Maximum Health increased by 25. You can endure a little more of forever."
				icon = "ic_heart"
			"cooldown":
				nm = "TEMPORAL MASTERY"
				desc = "Ability costs and cooldowns reduced by 20%. Time answers you faster now."
				icon = "ic_clock"
			_:
				nm = "POWER AWAKENS"
				desc = "The fractured hour bends to your will."
				icon = "ic_star"
	Game.dt_c(self, 320, 94, title, 10, C_GOLD)
	if use_ability_icon:
		draw_texture_rect(Game.tex("ui/" + icon), Rect2(296, 112, 48, 48), false)
	else:
		draw_texture_rect(Game.tex("ui/" + icon), Rect2(296, 112, 48, 48), false)
	Game.dt_c(self, 320, 170, nm, 20, C_BLUE)
	var lines := Game.wrap(desc, 10, 268.0)
	for i in min(lines.size(), 3):
		Game.dt_c(self, 320, 200.0 + float(i) * 13.0, lines[i], 10, C_TEXT)
	if footer != "":
		Game.dt_c(self, 320, 244, footer, 10, C_GOLD)
	if fmod(t_anim, 0.9) < 0.6:
		Game.dt_c(self, 320, 262, "Press any key", 10, C_DIM)
