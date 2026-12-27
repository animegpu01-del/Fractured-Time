extends Control
## On-screen touch controls (also clickable with the mouse for testing).
## Buttons synthesize InputEventAction so the same polling code drives gameplay.

var world = null
var pointers: Dictionary = {}   # pointer index -> action
var held_actions: Dictionary = {}


func _ready() -> void:
	position = Vector2.ZERO
	size = Vector2(640, 360)
	mouse_filter = Control.MOUSE_FILTER_STOP
	visible = false
	process_mode = Node.PROCESS_MODE_ALWAYS


func refresh() -> void:
	var on: bool = Game.touch_enabled()
	mouse_filter = Control.MOUSE_FILTER_STOP if on else Control.MOUSE_FILTER_IGNORE
	if not on:
		_release_all()


func _release_all() -> void:
	for a in held_actions.keys():
		_send(str(a), false)
	held_actions.clear()
	pointers.clear()


func _buttons() -> Array:
	# movement pad sits just above the HUD ability bar (y 324..359) on the left;
	# the ability hit zones lie directly over the HUD's own ability icons, which
	# already render cost, cooldown sweep and denial feedback (see hud.gd).
	var out: Array = [
		["move_left", Rect2(10, 270, 46, 46), "<", ""],
		["move_right", Rect2(102, 270, 46, 46), ">", ""],
		["jump", Rect2(566, 276, 56, 52), "JUMP", ""],
		["attack", Rect2(500, 290, 52, 48), "ATK", ""],
		["dash", Rect2(566, 222, 52, 38), "DASH", ""],
		["interact", Rect2(444, 250, 46, 34), "USE", ""],
		["potion", Rect2(444, 208, 46, 32), "POT", ""],
	]
	for i in 4:
		out.append(["ability_%d" % (i + 1), Rect2(4 + i * 29, 320, 28, 38), "", ""])
	return out


func _input(event: InputEvent) -> void:
	if not visible or not Game.touch_enabled():
		return
	if event is InputEventScreenTouch:
		if event.pressed:
			_down(event.index, event.position)
		else:
			_up(event.index)
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			_down(-1, event.position)
		else:
			_up(-1)


func _down(pid: int, pos: Vector2) -> void:
	if pointers.has(pid):
		return
	for b in _buttons():
		if (b[1] as Rect2).has_point(pos):
			var act: String = str(b[0])
			pointers[pid] = act
			if not held_actions.has(act):
				held_actions[act] = true
				_send(act, true)
			return


func _up(pid: int) -> void:
	if not pointers.has(pid):
		return
	var act: String = str(pointers[pid])
	pointers.erase(pid)
	var still := false
	for k in pointers:
		if str(pointers[k]) == act:
			still = true
	if not still and held_actions.has(act):
		held_actions.erase(act)
		_send(act, false)


func _send(action: String, pressed: bool) -> void:
	var ev := InputEventAction.new()
	ev.action = action
	ev.pressed = pressed
	ev.strength = 1.0 if pressed else 0.0
	Input.parse_input_event(ev)


func _process(_delta: float) -> void:
	if visible:
		queue_redraw()


func _draw() -> void:
	if not visible:
		return
	for b in _buttons():
		var act: String = str(b[0])
		if act.begins_with("ability_"):
			continue   # invisible hot zones over the HUD ability bar
		var r: Rect2 = b[1]
		var down := held_actions.has(act)
		var fill := Color(0.16, 0.14, 0.34, 0.62) if not down else Color(0.45, 0.4, 0.85, 0.75)
		draw_rect(r, fill)
		var border := Color(0.7, 0.66, 1.0, 0.55)
		draw_rect(Rect2(r.position.x, r.position.y, r.size.x, 1), border)
		draw_rect(Rect2(r.position.x, r.position.y + r.size.y - 1, r.size.x, 1), border)
		draw_rect(Rect2(r.position.x, r.position.y, 1, r.size.y), border)
		draw_rect(Rect2(r.position.x + r.size.x - 1, r.position.y, 1, r.size.y), border)
		var icon: String = str(b[3])
		var label: String = str(b[2])
		if icon != "":
			var owned: bool = Game.has_ability(icon.replace("ability_", ""))
			var tex_name := icon if owned else icon + "_locked"
			draw_texture(Game.tex("ui/" + tex_name), Vector2(r.position.x + 4, r.position.y + 4))
		else:
			Game.dt_c(self, r.position.x + r.size.x * 0.5, r.position.y + r.size.y * 0.5 - 5.0, label, 10, Color(0.95, 0.94, 1.0, 0.9))
