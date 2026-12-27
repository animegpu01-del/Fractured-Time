extends Sprite2D
## One-shot / short-lived visual effect sprite driven by World.step().

var frames := 1
var fps := 12.0
var t := 0.0
var loop := false
var life := 0.0          # total lifetime (<=0: one full pass of the frames)
var fade_in := 0.0
var fade_out := 0.0
var vel := Vector2.ZERO
var grav := 0.0
var base_mod := Color.WHITE
var follow: Node2D = null
var follow_off := Vector2.ZERO
var done := false
var wave := 0.0
var wave_speed := 0.0
var base_x := 0.0


func setup(sheet: String, p_frames: int, p_cols: int, p_fps: float, p_loop: bool = false, p_life: float = 0.0, p_scale: float = 1.0) -> void:
	texture = Game.tex("vfx/" + sheet)
	hframes = max(1, p_cols)
	vframes = max(1, int(ceil(p_frames / float(max(1, p_cols)))))
	frame = 0
	frames = p_frames
	fps = p_fps
	loop = p_loop
	life = p_life if p_life > 0.0 else (p_frames / p_fps)
	scale = Vector2(p_scale, p_scale)
	centered = true
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST


func tick(dt: float) -> void:
	t += dt
	if follow != null and is_instance_valid(follow):
		global_position = follow.global_position + follow_off + Vector2(0, -4)
	if vel != Vector2.ZERO or grav != 0.0:
		vel.y += grav * dt
		position += vel * dt
	if wave_speed != 0.0:
		position.x = base_x + sin(t * wave_speed) * wave
	if loop:
		frame = int(t * fps) % frames
	else:
		frame = min(frames - 1, int(t * fps))
	# alpha shaping
	var a := 1.0
	if fade_in > 0.0 and t < fade_in:
		a *= t / fade_in
	if fade_out > 0.0 and t > life - fade_out:
		a *= clampf((life - t) / fade_out, 0.0, 1.0)
	modulate = Color(base_mod.r, base_mod.g, base_mod.b, base_mod.a * a)
	if t >= life:
		done = true
