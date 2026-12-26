class_name ChoiceCells
extends Control
## The row of numbered boxes at the top of the screen: one per car, later filled with its result.

const BOX := Vector2(250, 250)
const GAP := 12.0
const NAMES := {"mini": "MINI", "taxi": "TAXI", "super": "SUPER", "monster": "MONSTER", "bus": "BUS"}
const YELLOW := Color("ffd21f")

var _boxes: Array[Panel] = []
var _styles: Array[StyleBoxFlat] = []
var _names: Array[Label] = []
var _results: Array[Label] = []

func setup(cars: Array) -> void:
	var x := (1080.0 - cars.size() * BOX.x - (cars.size() - 1) * GAP) / 2.0
	for i in cars.size():
		var box := Panel.new()
		box.position = Vector2(x + i * (BOX.x + GAP), 0)
		box.size = BOX
		box.pivot_offset = BOX / 2.0
		var style := StyleBoxFlat.new()
		style.set_corner_radius_all(28)
		box.add_theme_stylebox_override("panel", style)
		add_child(box)
		var picture := TextureRect.new()
		picture.texture = load("res://assets/ui/car_%s.png" % cars[i])
		picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		picture.position = Vector2(6, 40)
		picture.size = Vector2(238, 165)
		box.add_child(picture)
		_text(box, str(i + 1), Vector2(18, -4), Vector2(80, 80), 62, YELLOW, HORIZONTAL_ALIGNMENT_LEFT)
		_names.append(_text(box, NAMES[cars[i]], Vector2(0, 196), Vector2(BOX.x, 50), 34, Color.WHITE))
		_results.append(_text(box, "", Vector2(0, 182), Vector2(BOX.x, 70), 56, Color.WHITE))
		_boxes.append(box)
		_styles.append(style)
	set_active(-1)

func _text(parent: Control, text: String, at: Vector2, area: Vector2, font: int, color: Color,
		align := HORIZONTAL_ALIGNMENT_CENTER) -> Label:
	var l := Label.new()
	l.text = text
	l.position = at
	l.size = area
	l.horizontal_alignment = align
	l.add_theme_font_size_override("font_size", font)
	l.add_theme_color_override("font_color", color)
	l.add_theme_color_override("font_outline_color", Color.BLACK)
	l.add_theme_constant_override("outline_size", int(font * 0.22))
	parent.add_child(l)
	return l

func hide_all() -> void:
	for box in _boxes:
		box.visible = false

func pop(i: int) -> void:
	_boxes[i].visible = true
	_boxes[i].scale = Vector2(1.35, 1.35)
	create_tween().set_speed_scale(1.0 / maxf(Engine.time_scale, 0.05)) \
		.tween_property(_boxes[i], "scale", Vector2.ONE, 0.22)

## the car that is driving now gets a bright frame
func set_active(active: int) -> void:
	for i in _boxes.size():
		var on := i == active
		_boxes[i].visible = true
		_boxes[i].scale = Vector2.ONE * (1.06 if on else 1.0)
		_boxes[i].z_index = 1 if on else 0
		_styles[i].bg_color = Color(0.16, 0.19, 0.3, 0.95) if on else Color(0.05, 0.06, 0.1, 0.82)
		_styles[i].border_color = YELLOW if on else Color(1, 1, 1, 0.55)
		_styles[i].set_border_width_all(12 if on else 5)

func set_note(i: int, note: String) -> void:
	_names[i].text = note

func set_result(i: int, walls: int, total := Arena.WALL_COUNT) -> void:
	var color := Color("3cff6a") if walls >= total else Color("ff453a")
	_names[i].text = ""
	_results[i].text = "%d/%d" % [walls, total]
	_results[i].add_theme_color_override("font_color", color)
	_styles[i].border_color = color
	_styles[i].set_border_width_all(10)
