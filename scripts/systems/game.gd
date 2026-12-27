extends Node
## FRACTURED TIME - global autoload: state, saves, settings, audio, input, fonts, UI helpers.

# ---------------------------------------------------------------------------
# static data tables
# ---------------------------------------------------------------------------
const SAVE_DIR := "user://saves"
const SETTINGS_PATH := "user://settings.json"
const FONT_PATH := "res://assets/ui/fonts/FracturedPixel.ttf"
const ART := "res://assets/"
const LEVELS_DIR := "res://levels/"
## Region key -> folder / file stem under res://levels/ (one level file per region).
const LEVEL_FILES := {
	"forgotten": "forgotten_kingdom", "forest": "eternal_forest", "depths": "burning_depths",
	"frozen": "frozen_era", "drowned": "drowned_city", "fractured": "fractured_realm", "lasthour": "last_hour",
}
## Logical texture keys used across the game -> physical folders inside res://assets/.
const TEX_FOLDERS := {
	"ui/": "ui/", "bg/": "backgrounds/", "nox/": "characters/nox/", "chars/": "characters/",
	"enemies/": "enemies/", "bosses/": "bosses/", "tiles/": "tilesets/", "vfx/": "effects/",
	"props/": "items/",
}
## World objects that live in assets/objects/ instead of assets/items/.
const OBJECT_TEXTURES := [
	"chest", "save_statue", "checkpoint", "portal", "gate_freeze", "gate_rewind", "gate_break",
	"gate_shift", "pickup_health", "pickup_energy",
]

const AbilityData := preload("res://scripts/abilities/ability_data.gd")
const REGION_ORDER := ["forgotten", "forest", "depths", "frozen", "drowned", "fractured", "lasthour"]
const REGION_NAMES := {
	"forgotten": "Forgotten Kingdom", "forest": "Eternal Forest", "depths": "Burning Depths",
	"frozen": "Frozen Era", "drowned": "Drowned City", "fractured": "Fractured Realm", "lasthour": "The Last Hour",
}
const REGION_SHORT := {
	"forgotten": "FORGOTTEN", "forest": "FOREST", "depths": "DEPTHS", "frozen": "FROZEN",
	"drowned": "DROWNED", "fractured": "FRACTURED", "lasthour": "LAST HOUR",
}
const BOSS_NAMES := {
	"hollow_king": "The Hollow King", "root_mother": "The Root Mother", "iron_devourer": "The Iron Devourer",
	"frost_widow": "The Frost Widow", "abyssal_saint": "The Abyssal Saint", "timeless_one": "The Timeless One",
	"eternal_king": "The Eternal King",
}

const WEAPONS := {
	"sword_time": {"name": "Sword of the Fallen Hour", "atk": 12, "desc": "An ancient time sword. Its edge remembers every second it has cut."},
	"sword_tempered": {"name": "Tempered Time Blade", "atk": 20, "desc": "Reforged with Ember Ore. Deals 20 attack and burns with borrowed seconds."},
	"sword_eternal": {"name": "Eternal Edge", "atk": 30, "desc": "A blade forged outside of time. Deals 30 attack; its strikes echo before they land."},
}
const ARMORS := {
	"armor_cloak": {"name": "Warden's Cloak", "desc": "+15 maximum health."},
	"armor_plate": {"name": "Chrono Plate", "desc": "Take 20% less damage from all attacks."},
	"armor_boots": {"name": "Fleetstep Boots", "desc": "Dash recharges 30% faster. +10% movement speed."},
}
const RELICS := {
	"relic_compass": {"name": "Fractured Compass", "desc": "+10% temporal energy regeneration. Marks hidden vaults on the map."},
	"relic_eye": {"name": "Eye of Aeons", "desc": "+20% temporal energy gained from every source."},
}
const ABILITIES := AbilityData.LIST
const ACHIEVEMENTS := [
	{"id": "awakening", "name": "Awakening", "desc": "Begin your journey through fractured time."},
	{"id": "first_blood", "name": "First Blood", "desc": "Defeat your first enemy."},
	{"id": "hollow_king", "name": "The Hollow Crown", "desc": "Defeat the Hollow King."},
	{"id": "root_mother", "name": "Grovekeeper", "desc": "Defeat the Root Mother."},
	{"id": "iron_devourer", "name": "Furnace Broken", "desc": "Defeat the Iron Devourer."},
	{"id": "frost_widow", "name": "Widow's End", "desc": "Defeat the Frost Widow."},
	{"id": "abyssal_saint", "name": "Fallen Saint", "desc": "Defeat the Abyssal Saint."},
	{"id": "timeless_one", "name": "Paradox", "desc": "Defeat the Timeless One."},
	{"id": "eternal_king", "name": "Eternal End", "desc": "Defeat the Eternal King."},
	{"id": "time_master", "name": "Master of Hours", "desc": "Awaken all four time abilities."},
	{"id": "treasure_hunter", "name": "Treasure Hunter", "desc": "Open 8 chests."},
	{"id": "collector", "name": "Keeper of Memory", "desc": "Collect all 7 Lost Fragments."},
	{"id": "blacksmith", "name": "Blacksmith's Friend", "desc": "Forge the Tempered Time Blade."},
	{"id": "gilded", "name": "Gilded Hour", "desc": "Hold 1000 coins at once."},
	{"id": "untouchable", "name": "Untouchable", "desc": "Defeat a boss without taking any damage."},
]
const ITEM_INFO := {
	"lost_fragment": {"name": "Lost Fragment", "icon": "ic_fragment"},
	"time_shard": {"name": "Time Shard", "icon": "ic_hourglass"},
	"ember_ore": {"name": "Ember Ore", "icon": "ic_crystal"},
	"drowned_pearl": {"name": "Drowned Pearl", "icon": "ic_star"},
	"knight_sigil": {"name": "Knight's Sigil", "icon": "ic_key"},
}

# ---------------------------------------------------------------------------
# runtime
# ---------------------------------------------------------------------------
var S: Dictionary = {}
var settings: Dictionary = {"master": 80, "music": 75, "sfx": 85, "amb": 70, "shake": true, "touch": "auto"}
var rooms_data: Dictionary = {}
var meta: Dictionary = {}
var toasts: Array = []
var awaken_queue: Array = []
var pending_save_flash := false
var txt_provider: Node = null   # set to null; used for ui sounds

var _tex: Dictionary = {}
var _img: Dictionary = {}
var _sb: Dictionary = {}
var _streams: Dictionary = {}
var _sfx_pool: Array = []
var _sfx_i := 0
var _sfx_frame: Dictionary = {}
var _frame := 0
var font: FontFile
var music_player: AudioStreamPlayer
var amb_player: AudioStreamPlayer
var music_name := ""
var music_base := ""
var amb_name := ""
var _music_tween: Tween
var _amb_tween: Tween
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_rng.randomize()
	_load_data()
	_load_settings()
	_setup_font()
	_setup_input()
	_setup_audio()
	S = default_state(1)


func _process(_delta: float) -> void:
	_frame += 1


func _load_data() -> void:
	# one level file per region: res://levels/<folder>/<folder>.json -> {"region": {...}, "rooms": {...}}
	rooms_data = {"w": 40, "h": 23, "tile": 16, "region_order": REGION_ORDER, "regions": {}, "rooms": {}}
	for r in REGION_ORDER:
		var stem: String = str(LEVEL_FILES[r])
		var path := "%s%s/%s.json" % [LEVELS_DIR, stem, stem]
		var txt := FileAccess.get_file_as_string(path)
		if txt == "":
			push_error("Missing level file: " + path)
			continue
		var lv = JSON.parse_string(txt)
		if typeof(lv) != TYPE_DICTIONARY or not lv.has("region") or not lv.has("rooms"):
			push_error("Invalid level file: " + path)
			continue
		rooms_data.regions[r] = lv.region
		for rid in lv.rooms:
			rooms_data.rooms[rid] = lv.rooms[rid]
	var m := FileAccess.get_file_as_string("res://levels/meta.json")
	meta = JSON.parse_string(m) if m != "" else {}
	if meta.has("bosses"):
		meta["bosses"].erase("_note")


# ---------------------------------------------------------------------------
# fonts / textures / UI helpers
# ---------------------------------------------------------------------------
func _setup_font() -> void:
	font = FontFile.new()
	var err := font.load_dynamic_font(FONT_PATH)
	if err != OK:
		push_error("Font load failed: %s" % err)
	font.antialiasing = TextServer.FONT_ANTIALIASING_NONE
	font.hinting = TextServer.HINTING_NONE
	font.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED
	font.force_autohinter = false
	font.generate_mipmaps = false
	font.oversampling = 1.0


## Resolve a logical texture key (e.g. "nox/idle", "props/gate_freeze", "vfx/vfx_heal")
## to its physical res:// path inside the organized assets/ tree.
func art_path(rel: String) -> String:
	for prefix in TEX_FOLDERS:
		if rel.begins_with(prefix):
			var name := rel.substr(prefix.length())
			if prefix == "props/" and name in OBJECT_TEXTURES:
				return ART + "objects/" + name + ".png"
			return ART + str(TEX_FOLDERS[prefix]) + name + ".png"
	return ART + rel + ".png"


func tex(rel: String) -> Texture2D:
	if _tex.has(rel):
		return _tex[rel]
	var path := art_path(rel)
	var t: Texture2D = load(path)
	if t == null:
		push_error("Missing texture: " + path)
	_tex[rel] = t
	return t


func img(rel: String) -> Image:
	if _img.has(rel):
		return _img[rel]
	var t: Texture2D = tex(rel)
	var im: Image = t.get_image() if t != null else null
	if im != null and im.is_compressed():
		im.decompress()
	_img[rel] = im
	return im


func sb(name: String) -> StyleBoxTexture:
	if _sb.has(name):
		return _sb[name]
	var s := StyleBoxTexture.new()
	s.texture = tex("ui/" + name)
	var m := 10
	var mv := 10
	match name:
		"panel_dark":
			m = 10; mv = 10
		"panel_ornate":
			m = 14; mv = 14
		"panel_inset":
			m = 5; mv = 5
		"panel_card":
			m = 5; mv = 5
		_:
			m = 8; mv = 6
	s.texture_margin_left = m
	s.texture_margin_right = m
	s.texture_margin_top = mv
	s.texture_margin_bottom = mv
	s.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_TILE_FIT
	s.axis_stretch_vertical = StyleBoxTexture.AXIS_STRETCH_MODE_TILE_FIT
	_sb[name] = s
	return s


func panel(ci: CanvasItem, r: Rect2, name: String = "panel_dark") -> void:
	ci.draw_style_box(sb(name), r)


func text_w(s: String, size: int = 10) -> float:
	return font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x


func dt(ci: CanvasItem, x: float, y: float, s: String, size: int = 10, col: Color = Color.WHITE) -> void:
	# draw text left-aligned; y is the TOP of the line box (baseline = y + 0.8*size)
	ci.draw_string(font, Vector2(floor(x), floor(y + size * 0.8)), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, col)


func dt_c(ci: CanvasItem, cx: float, y: float, s: String, size: int = 10, col: Color = Color.WHITE) -> void:
	ci.draw_string(font, Vector2(floor(cx - text_w(s, size) * 0.5), floor(y + size * 0.8)), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, col)


func dt_r(ci: CanvasItem, rx: float, y: float, s: String, size: int = 10, col: Color = Color.WHITE) -> void:
	ci.draw_string(font, Vector2(floor(rx - text_w(s, size)), floor(y + size * 0.8)), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, col)


func dt_sh(ci: CanvasItem, x: float, y: float, s: String, size: int = 10, col: Color = Color.WHITE, center: bool = false) -> void:
	# text with pixel drop shadow
	var w := text_w(s, size)
	var px := floor(x - (w * 0.5 if center else 0.0))
	ci.draw_string(font, Vector2(px + 1, floor(y + size * 0.8) + 1), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color(0.02, 0.01, 0.06, col.a))
	ci.draw_string(font, Vector2(px, floor(y + size * 0.8)), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, col)


func wrap(s: String, size: int, max_w: float) -> PackedStringArray:
	var out := PackedStringArray()
	for para in s.split("\n"):
		var words := para.split(" ")
		var line := ""
		for w in words:
			var cand := w if line == "" else line + " " + w
			if text_w(cand, size) > max_w and line != "":
				out.append(line)
				line = w
			else:
				line = cand
		out.append(line)
	return out


func draw_bar_frame(ci: CanvasItem, frame_name: String, fill_name: String, x: float, y: float, frac: float, inner: Rect2, fill_col: Color = Color.WHITE) -> void:
	ci.draw_texture(tex("ui/" + frame_name), Vector2(x, y))
	var w := int(floor(inner.size.x * clamp(frac, 0.0, 1.0)))
	var fx := x + inner.position.x
	var fy := y + inner.position.y
	var ft := tex("ui/" + fill_name)
	var done := 0
	while done < w:
		var seg: int = min(8, w - done)
		ci.draw_texture_rect_region(ft, Rect2(fx + done, fy, seg, inner.size.y), Rect2(0, 0, seg, 8), fill_col)
		done += seg


func draw_logo(ci: CanvasItem, cx: float, y: float, scale: float = 1.0) -> void:
	var t := tex("ui/logo")
	var w := 240.0 * scale
	var h := 96.0 * scale
	ci.draw_texture_rect(t, Rect2(floor(cx - w * 0.5), y, w, h), false, Color.WHITE)


# ---------------------------------------------------------------------------
# settings
# ---------------------------------------------------------------------------
func _load_settings() -> void:
	if FileAccess.file_exists(SETTINGS_PATH):
		var d = JSON.parse_string(FileAccess.get_file_as_string(SETTINGS_PATH))
		if d is Dictionary:
			for k in d:
				settings[k] = d[k]
	for k in ["master", "music", "sfx", "amb"]:
		settings[k] = int(settings[k])


func save_settings() -> void:
	var f := FileAccess.open(SETTINGS_PATH, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(settings))
		f.close()
	apply_audio()


func apply_audio() -> void:
	_set_bus("Master", settings.master)
	_set_bus("Music", settings.music)
	_set_bus("SFX", settings.sfx)
	_set_bus("Ambience", settings.amb)


func _set_bus(bus_name: String, pct: int) -> void:
	var idx := AudioServer.get_bus_index(bus_name)
	if idx < 0:
		return
	AudioServer.set_bus_mute(idx, pct <= 0)
	AudioServer.set_bus_volume_db(idx, linear_to_db(clampf(pct / 100.0, 0.0001, 1.0)))


func touch_enabled() -> bool:
	if settings.touch == "on":
		return true
	if settings.touch == "off":
		return false
	return DisplayServer.is_touchscreen_available()


# ---------------------------------------------------------------------------
# input map
# ---------------------------------------------------------------------------
func _setup_input() -> void:
	_keys("move_left", [KEY_A, KEY_LEFT], [JOY_BUTTON_DPAD_LEFT], [[JOY_AXIS_LEFT_X, -1.0]])
	_keys("move_right", [KEY_D, KEY_RIGHT], [JOY_BUTTON_DPAD_RIGHT], [[JOY_AXIS_LEFT_X, 1.0]])
	_keys("move_up", [KEY_W, KEY_UP], [JOY_BUTTON_DPAD_UP], [[JOY_AXIS_LEFT_Y, -1.0]])
	_keys("move_down", [KEY_S, KEY_DOWN], [JOY_BUTTON_DPAD_DOWN], [[JOY_AXIS_LEFT_Y, 1.0]])
	_keys("jump", [KEY_SPACE, KEY_Z, KEY_K], [JOY_BUTTON_A])
	_keys("attack", [KEY_J, KEY_X], [JOY_BUTTON_X])
	_keys("interact", [KEY_W, KEY_UP, KEY_ENTER], [JOY_BUTTON_Y])
	_keys("dash", [KEY_SHIFT, KEY_C], [JOY_BUTTON_B, JOY_BUTTON_RIGHT_SHOULDER])
	_keys("potion", [KEY_H, KEY_V], [JOY_BUTTON_LEFT_SHOULDER])
	_keys("ability_1", [KEY_1, KEY_Q], [])
	_keys("ability_2", [KEY_2, KEY_E], [])
	_keys("ability_3", [KEY_3, KEY_R], [])
	_keys("ability_4", [KEY_4, KEY_F], [])
	_keys("pause", [KEY_ESCAPE, KEY_P], [JOY_BUTTON_START])
	_keys("map", [KEY_M], [JOY_BUTTON_BACK])
	_keys("inventory", [KEY_I, KEY_TAB], [])
	_keys("quests", [KEY_L], [])
	_keys("accept", [KEY_ENTER, KEY_SPACE, KEY_J, KEY_Z], [JOY_BUTTON_A])
	_keys("back", [KEY_ESCAPE, KEY_BACKSPACE], [JOY_BUTTON_B])
	_keys("alt", [KEY_X, KEY_DELETE], [JOY_BUTTON_X])


func _keys(action: String, keys: Array, buttons: Array = [], axes: Array = []) -> void:
	if InputMap.has_action(action):
		InputMap.erase_action(action)
	InputMap.add_action(action, 0.4)
	for k in keys:
		var ev := InputEventKey.new()
		ev.physical_keycode = k
		InputMap.action_add_event(action, ev)
	for b in buttons:
		var jb := InputEventJoypadButton.new()
		jb.button_index = b
		InputMap.action_add_event(action, jb)
	for a in axes:
		var jm := InputEventJoypadMotion.new()
		jm.axis = a[0]
		jm.axis_value = a[1]
		InputMap.action_add_event(action, jm)


# deterministic input hooks used by the automated self-test (sim_mode) and normal play
var sim_mode := false
var sim_held: Dictionary = {}
var sim_pressed: Dictionary = {}


func sim_reset() -> void:
	sim_held.clear()
	sim_pressed.clear()


func sim_hold(action: String, on: bool = true) -> void:
	if on:
		sim_held[action] = true
	else:
		sim_held.erase(action)


func sim_tap(action: String) -> void:
	sim_pressed[action] = true


func sim_clear_pressed() -> void:
	sim_pressed.clear()


func down(action: String) -> bool:
	if sim_mode:
		return bool(sim_held.get(action, false)) or bool(sim_pressed.get(action, false))
	return Input.is_action_pressed(action)


func just(action: String) -> bool:
	if sim_mode:
		return bool(sim_pressed.get(action, false))
	return Input.is_action_just_pressed(action)


func axis_x() -> float:
	return (1.0 if down("move_right") else 0.0) - (1.0 if down("move_left") else 0.0)


func axis_y() -> float:
	return (1.0 if down("move_down") else 0.0) - (1.0 if down("move_up") else 0.0)


# ---------------------------------------------------------------------------
# audio
# ---------------------------------------------------------------------------
func _setup_audio() -> void:
	for bus_name in ["Music", "SFX", "Ambience"]:
		if AudioServer.get_bus_index(bus_name) < 0:
			AudioServer.add_bus()
			var idx := AudioServer.bus_count - 1
			AudioServer.set_bus_name(idx, bus_name)
			AudioServer.set_bus_send(idx, "Master")
	music_player = AudioStreamPlayer.new()
	music_player.bus = "Music"
	music_player.volume_db = 0.0
	add_child(music_player)
	music_player.finished.connect(_on_music_finished)
	amb_player = AudioStreamPlayer.new()
	amb_player.bus = "Ambience"
	amb_player.volume_db = -6.0
	add_child(amb_player)
	for i in 14:
		var p := AudioStreamPlayer.new()
		p.bus = "SFX"
		add_child(p)
		_sfx_pool.append(p)
	apply_audio()


func _raw_stream(audio_name: String) -> AudioStream:
	var key := "raw:" + audio_name
	if _streams.has(key):
		return _streams[key]
	var s: AudioStream = load("res://assets/audio/%s.wav" % audio_name)
	_streams[key] = s
	return s


func _looped_stream(audio_name: String) -> AudioStream:
	var key := "loop:" + audio_name
	if _streams.has(key):
		return _streams[key]
	var s := _raw_stream(audio_name)
	if s is AudioStreamWAV:
		var d: AudioStreamWAV = s.duplicate()
		d.loop_mode = AudioStreamWAV.LOOP_FORWARD
		d.loop_begin = 0
		d.loop_end = max(1, int(d.get_length() * d.mix_rate))
		_streams[key] = d
		return d
	_streams[key] = s
	return s


func sfx(audio_name: String, vol_db: float = 0.0, pitch: float = 1.0, pitch_rand: float = 0.04) -> void:
	if _sfx_frame.get(audio_name, -10) == _frame:
		return
	_sfx_frame[audio_name] = _frame
	var s := _raw_stream("sfx_" + audio_name)
	if s == null:
		return
	var p: AudioStreamPlayer = _sfx_pool[_sfx_i]
	_sfx_i = (_sfx_i + 1) % _sfx_pool.size()
	p.stream = s
	p.volume_db = vol_db
	p.pitch_scale = max(0.05, pitch * (1.0 + _rng.randf_range(-pitch_rand, pitch_rand)))
	p.play()


func play_music(track: String, fade: float = 0.5, one_shot: bool = false, base: String = "") -> void:
	if track == "":
		return
	if one_shot:
		music_name = track
		music_base = base
		if _music_tween != null and _music_tween.is_valid():
			_music_tween.kill()
		music_player.stream = _raw_stream(track)
		music_player.volume_db = -24.0
		music_player.play()
		_music_tween = create_tween()
		_music_tween.tween_property(music_player, "volume_db", 0.0, fade)
		return
	music_base = track
	if track == music_name and music_player.playing:
		return
	music_name = track
	if _music_tween != null and _music_tween.is_valid():
		_music_tween.kill()
	music_player.stream = _looped_stream(track)
	music_player.volume_db = -26.0
	music_player.play()
	_music_tween = create_tween()
	_music_tween.tween_property(music_player, "volume_db", 0.0, fade)


func stop_music(fade: float = 0.4) -> void:
	music_name = ""
	music_base = ""
	if _music_tween != null and _music_tween.is_valid():
		_music_tween.kill()
	_music_tween = create_tween()
	_music_tween.tween_property(music_player, "volume_db", -50.0, fade)
	_music_tween.tween_callback(music_player.stop)


func _on_music_finished() -> void:
	# one-shot track (LYRA piano) ended: return to the base track
	if music_name != music_base and music_base != "":
		var b := music_base
		music_name = ""
		play_music(b, 0.8)


func play_amb(amb: String) -> void:
	if amb == amb_name:
		return
	amb_name = amb
	if _amb_tween != null and _amb_tween.is_valid():
		_amb_tween.kill()
	if amb == "":
		_amb_tween = create_tween()
		_amb_tween.tween_property(amb_player, "volume_db", -50.0, 0.5)
		_amb_tween.tween_callback(amb_player.stop)
		return
	amb_player.stream = _looped_stream(amb)
	amb_player.volume_db = -40.0
	amb_player.play()
	_amb_tween = create_tween()
	_amb_tween.tween_property(amb_player, "volume_db", -6.0, 0.9)


func stop_all_audio() -> void:
	stop_music(0.2)
	play_amb("")


## Immediate silence used right before the process exits (no fades, streams released).
func shutdown_audio() -> void:
	if _music_tween != null and _music_tween.is_valid():
		_music_tween.kill()
	if _amb_tween != null and _amb_tween.is_valid():
		_amb_tween.kill()
	music_name = ""
	music_base = ""
	amb_name = ""
	for p in _sfx_pool:
		if p != null:
			p.stop()
			p.stream = null
	if music_player != null:
		music_player.stop()
		music_player.stream = null
	if amb_player != null:
		amb_player.stop()
		amb_player.stream = null
	_streams.clear()


# ---------------------------------------------------------------------------
# state, saves
# ---------------------------------------------------------------------------
func default_state(slot: int) -> Dictionary:
	return {
		"slot": slot, "coins": 0, "crystals": 0, "fragments": [], "shards": [], "items": {},
		"flags": {}, "visited": {}, "abilities": {"freeze": true, "rewind": false, "break": false, "shift": false},
		"max_hp": 100.0, "hp": 100.0, "max_energy": 100.0, "energy": 100.0, "potions": 2, "max_potions": 2,
		"weapon": "sword_time", "armor": "", "relic": "",
		"quest": {"blacksmith": 0, "merchant": 0, "knight": 0},
		"kills": 0, "deaths": 0, "playtime": 0.0, "room": "forgotten_explore", "region": "forgotten",
		"checkpoint_room": "forgotten_explore", "checkpoint": [72.0, 304.0], "checkpoint_id": "",
		"checkpoint_region": "forgotten", "cost_mult": 1.0, "cd_mult": 1.0, "achievements": [],
		"timestamp": 0, "talked": {}, "ending": false, "version": 1,
	}


func new_game(slot: int) -> void:
	S = default_state(slot)
	toasts.clear()
	awaken_queue.clear()
	unlock("awakening")


func _slot_path(slot: int) -> String:
	return "%s/slot_%d.json" % [SAVE_DIR, slot]


func has_slot(slot: int) -> bool:
	return FileAccess.file_exists(_slot_path(slot))


func slot_info(slot: int) -> Dictionary:
	if not has_slot(slot):
		return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string(_slot_path(slot)))
	if not (d is Dictionary):
		return {}
	return d


func latest_slot() -> int:
	var best := 0
	var best_t := -1
	for i in 3:
		var d := slot_info(i + 1)
		if not d.is_empty() and int(d.get("timestamp", 0)) > best_t:
			best_t = int(d.get("timestamp", 0))
			best = i + 1
	return best


func save_game() -> bool:
	if S.is_empty() or int(S.get("slot", 0)) <= 0:
		return false
	S["timestamp"] = int(Time.get_unix_time_from_system())
	DirAccess.make_dir_recursive_absolute(SAVE_DIR)
	var f := FileAccess.open(_slot_path(int(S.slot)), FileAccess.WRITE)
	if f == null:
		return false
	f.store_string(JSON.stringify(S))
	f.close()
	return true


func load_slot(slot: int) -> bool:
	var d := slot_info(slot)
	if d.is_empty():
		return false
	var base := default_state(slot)
	for k in d:
		if d[k] is Dictionary and base.get(k) is Dictionary and k in ["abilities", "quest", "items", "flags", "visited", "talked"]:
			var merged: Dictionary = base[k]
			for kk in d[k]:
				merged[kk] = d[k][kk]
			base[k] = merged
		else:
			base[k] = d[k]
	S = base
	S["slot"] = slot
	toasts.clear()
	awaken_queue.clear()
	return true


func delete_slot(slot: int) -> void:
	if has_slot(slot):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(_slot_path(slot)))


func fmt_time(sec: float) -> String:
	var t := int(max(0.0, sec))
	return "%d:%02d:%02d" % [t / 3600, (t / 60) % 60, t % 60]


# ---------------------------------------------------------------------------
# derived stats
# ---------------------------------------------------------------------------
func atk() -> float:
	var w: Dictionary = WEAPONS.get(str(S.get("weapon", "sword_time")), WEAPONS["sword_time"])
	return float(w.atk) + (3.0 if bool(S.get("flags", {}).get("knight_blessing", false)) else 0.0)


func weapon_name() -> String:
	return WEAPONS.get(str(S.get("weapon", "sword_time")), WEAPONS["sword_time"]).name


func max_hp() -> float:
	return float(S.max_hp) + (15.0 if str(S.armor) == "armor_cloak" else 0.0)


func max_energy() -> float:
	return float(S.max_energy)


func dmg_taken_mult() -> float:
	return 0.8 if str(S.armor) == "armor_plate" else 1.0


func speed_mult() -> float:
	return 1.1 if str(S.armor) == "armor_boots" else 1.0


func dash_cd_mult() -> float:
	return 0.7 if str(S.armor) == "armor_boots" else 1.0


func energy_regen_mult() -> float:
	return 1.1 if str(S.relic) == "relic_compass" else 1.0


func energy_gain_mult() -> float:
	return 1.2 if str(S.relic) == "relic_eye" else 1.0


func ability_cost(idx: int) -> float:
	return ABILITIES[idx].cost * float(S.get("cost_mult", 1.0))


func ability_cd(idx: int) -> float:
	return ABILITIES[idx].cd * float(S.get("cd_mult", 1.0))


func has_ability(id: String) -> bool:
	return bool(S.abilities.get(id, false))


func owned_weapons() -> Array:
	var out: Array = ["sword_time"]
	for k in ["sword_tempered", "sword_eternal"]:
		if S.items.has(k):
			out.append(k)
	return out


func owned_armors() -> Array:
	var out: Array = [""]
	for k in ["armor_cloak", "armor_plate", "armor_boots"]:
		if S.items.has(k):
			out.append(k)
	return out


func owned_relics() -> Array:
	var out: Array = [""]
	for k in ["relic_compass", "relic_eye"]:
		if S.items.has(k):
			out.append(k)
	return out


# flags / achievements
func flag(f: String) -> bool:
	return bool(S.flags.get(f, false))


func set_flag(f: String, v: bool = true) -> void:
	S.flags[f] = v


func chest_count() -> int:
	var n := 0
	for k in S.flags:
		if str(k).begins_with("chest_") and bool(S.flags[k]):
			n += 1
	return n


func bosses_defeated() -> int:
	var n := 0
	for r in REGION_ORDER:
		if flag("boss_" + r):
			n += 1
	return n


func next_boss_region() -> String:
	for r in REGION_ORDER:
		if not flag("boss_" + r):
			return r
	return ""


func has_achievement(id: String) -> bool:
	return S.achievements.has(id)


func unlock(id: String) -> bool:
	if S.achievements.has(id):
		return false
	S.achievements.append(id)
	for a in ACHIEVEMENTS:
		if a.id == id:
			toasts.append("ACHIEVEMENT: " + str(a.name))
	sfx("ability_ready", -6.0, 1.2)
	return true


func check_achievements() -> void:
	if int(S.kills) >= 1:
		unlock("first_blood")
	if chest_count() >= 8:
		unlock("treasure_hunter")
	if S.fragments.size() >= 7:
		unlock("collector")
	if int(S.coins) >= 1000:
		unlock("gilded")
	var all_ab := true
	for a in ABILITIES:
		if not has_ability(a.id):
			all_ab = false
	if all_ab:
		unlock("time_master")


func toast(text: String) -> void:
	toasts.append(text)


func apply_unlock(kind: String) -> String:
	match kind:
		"rewind":
			S.abilities["rewind"] = true
			awaken_queue.append("rewind")
		"break":
			S.abilities["break"] = true
			awaken_queue.append("break")
		"shift":
			S.abilities["shift"] = true
			awaken_queue.append("shift")
		"energy30":
			S.max_energy = float(S.max_energy) + 30.0
			S.energy = max_energy()
			toast("MAX TEMPORAL ENERGY +30")
		"hp25":
			S.max_hp = float(S.max_hp) + 25.0
			S.hp = max_hp()
			toast("MAX HEALTH +25")
		"cooldown":
			S.cost_mult = 0.8
			S.cd_mult = 0.8
			toast("TEMPORAL MASTERY: ABILITY COSTS & COOLDOWNS -20%")
	check_achievements()
	return str(kind)


func objective_text() -> String:
	var r := next_boss_region()
	if r == "":
		return "All seven Keepers have fallen. The Last Hour is silent."
	var bname: String = BOSS_NAMES.get(str(rooms_data.regions[r].boss), str(rooms_data.regions[r].boss))
	return "Defeat %s in %s." % [bname, str(rooms_data.regions[r].name)]
