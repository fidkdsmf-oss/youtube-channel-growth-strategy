class_name Hud
extends CanvasLayer
## Vertical overlay: title, countdown, wall counter, health bar, result banner.
## Text is kept away from the right edge and the bottom, where Shorts puts its buttons.

var title: Label
var vehicle_name: Label
var big: Label
var counter: Label
var bar_back: ColorRect
var bar: ColorRect
var banner: Panel
var banner_text: Label
var slow: Label
var confetti: CPUParticles2D

func _ready() -> void:
	title = _label(150, 80, Color.WHITE)
	vehicle_name = _label(260, 100, Color("ffd21f"))
	big = _label(340, 300, Color.WHITE)
	counter = _label(420, 64, Color.WHITE)
	slow = _label(1450, 52, Color("9fe8ff"))
	bar_back = _rect(Vector2(190, 510), Vector2(700, 40), Color(0, 0, 0, 0.6))
	bar = _rect(Vector2(196, 516), Vector2(688, 28), Color("32d74b"))
	banner = Panel.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.05, 0.06, 0.1, 0.85)
	sb.set_corner_radius_all(48)
	sb.set_border_width_all(10)
	sb.border_color = Color("ffd21f")
	banner.add_theme_stylebox_override("panel", sb)
	banner.position = Vector2(80, 560)
	banner.size = Vector2(920, 620)
	add_child(banner)
	banner_text = Label.new()
	banner_text.size = banner.size
	banner_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	banner_text.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	banner_text.add_theme_font_size_override("font_size", 84)
	banner.add_child(banner_text)
	confetti = CPUParticles2D.new()
	confetti.position = Vector2(540, -20)
	confetti.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	confetti.emission_rect_extents = Vector2(540, 10)
	confetti.amount = 160
	confetti.lifetime = 4.0
	confetti.gravity = Vector2(0, 500)
	confetti.spread = 180.0
	confetti.initial_velocity_max = 200.0
	confetti.angular_velocity_max = 400.0
	confetti.scale_amount_min = 10.0
	confetti.scale_amount_max = 22.0
	confetti.hue_variation_min = -1.0
	confetti.hue_variation_max = 1.0
	confetti.color = Color("ff4060")
	confetti.emitting = false
	add_child(confetti)
	clear()

func _label(y: float, size: int, color: Color) -> Label:
	var l := Label.new()
	l.position = Vector2(0, y)
	l.size = Vector2(1080, size * 1.4)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.add_theme_color_override("font_outline_color", Color.BLACK)
	l.add_theme_constant_override("outline_size", int(size * 0.22))
	add_child(l)
	return l

func _rect(pos: Vector2, size: Vector2, color: Color) -> ColorRect:
	var r := ColorRect.new()
	r.position = pos
	r.size = size
	r.color = color
	add_child(r)
	return r

func clear() -> void:
	for l in [title, vehicle_name, big, counter, slow]:
		l.text = ""
	banner.visible = false
	bar.visible = false
	bar_back.visible = false
	confetti.emitting = false

func intro(challenge: Dictionary) -> void:
	clear()
	title.text = challenge.title
	vehicle_name.text = VehicleCatalog.DATA[challenge.vehicle].name

func pop(label: Label) -> void:
	label.pivot_offset = label.size / 2.0
	label.scale = Vector2(1.5, 1.5)
	_tween().tween_property(label, "scale", Vector2.ONE, 0.25)

func countdown(text: String) -> void:
	big.text = text
	big.add_theme_color_override("font_color", Color("3cff6a") if text == "GO!" else Color.WHITE)
	pop(big)

func running(walls: int, health: float) -> void:
	counter.text = "WALLS  %d / %d" % [walls, Arena.WALL_COUNT]
	bar.visible = true
	bar_back.visible = true
	bar.size.x = 688.0 * health / 100.0
	bar.color = Color("ff453a").lerp(Color("32d74b"), health / 100.0)

func result(r: Dictionary) -> void:
	# the banner sits on top, so that the wreck or the winner stays visible below it
	for l in [title, vehicle_name, big, counter, slow]:
		l.text = ""
	bar.visible = false
	bar_back.visible = false
	_place_banner(220, 520)
	banner.visible = true
	banner.pivot_offset = banner.size / 2.0
	banner.scale = Vector2(0.2, 0.2)
	_tween().set_trans(Tween.TRANS_BACK).tween_property(banner, "scale", Vector2.ONE, 0.4)
	if r.success:
		banner_text.text = "WINNER!\n%s\nBROKE ALL %d\n%.1f s" % [r.name, r.walls, r.time]
		confetti.emitting = true
	else:
		banner_text.text = "%s!\n%s\nBROKE %d / %d\nPICK ANOTHER?" % [r.reason, r.name, r.walls, Arena.WALL_COUNT]

func leaderboard(results: Array) -> void:
	clear()
	var sorted := results.duplicate()
	sorted.sort_custom(func(a, b): return a.walls > b.walls if a.walls != b.walls else a.time < b.time)
	var text := "FINAL SCORE\n"
	for i in sorted.size():
		text += "\n%d. %s  %d" % [i + 1, sorted[i].name, sorted[i].walls]
	text += "\n\nWHO WAS YOURS?"
	_place_banner(520, 760)
	banner.visible = true
	banner.scale = Vector2.ONE
	banner_text.text = text
	title.text = "CHAMPION"
	vehicle_name.text = sorted[0].name
	confetti.emitting = true

func _place_banner(y: float, height: float) -> void:
	banner.position.y = y
	banner.size.y = height
	banner_text.size = banner.size

## UI animations keep normal speed during slow motion
func _tween() -> Tween:
	return create_tween().set_speed_scale(1.0 / maxf(Engine.time_scale, 0.05))
