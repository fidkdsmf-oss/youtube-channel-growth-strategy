class_name MainMenu
extends CanvasLayer

signal chosen(action: String)

const BUTTONS := [["WATCH THE VIDEO", "watch"], ["RECORD VIDEO", "record"], ["SURPRISE ME", "surprise"]]
const CLASSIC := [["DRIVE", "play"], ["RUN ALL", "all"], ["RESET", "reset"]]

var challenge: OptionButton
var picker: OptionButton  # the car of the classic DRIVE button
var checks := {}
var seed_box: SpinBox
var status: Label

func _ready() -> void:
	var box := VBoxContainer.new()
	box.position = Vector2(90, 30)
	box.size = Vector2(900, 0)
	box.add_theme_constant_override("separation", 12)
	add_child(box)
	_head(box, "WRECK TRIALS", 104, Color("ffd21f"))
	_head(box, "CHALLENGE", 44, Color.WHITE)
	challenge = OptionButton.new()
	for id in Course.MODES:
		challenge.add_item(Course.MODES[id].name)
	challenge.select(1)
	_big(challenge, 52)
	challenge.get_popup().add_theme_font_size_override("font_size", 52)
	box.add_child(challenge)
	_head(box, "CARS (none ticked = 4 random)", 44, Color.WHITE)
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 40)
	box.add_child(grid)
	for id in VehicleCatalog.ORDER:
		var check := CheckButton.new()
		check.text = VehicleCatalog.DATA[id].name
		check.custom_minimum_size = Vector2(430, 70)
		check.add_theme_font_size_override("font_size", 40)
		grid.add_child(check)
		checks[id] = check
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 20)
	box.add_child(row)
	var label := Label.new()
	label.text = "SEED"
	label.add_theme_font_size_override("font_size", 48)
	row.add_child(label)
	seed_box = SpinBox.new()
	seed_box.max_value = 99999
	seed_box.value = randi() % 1000
	seed_box.custom_minimum_size = Vector2(300, 80)
	seed_box.get_line_edit().add_theme_font_size_override("font_size", 48)
	row.add_child(seed_box)
	box.add_child(_button("NEW YEAR RACE 2027", "newyear", Vector2(900, 96), 52))
	for b in BUTTONS:
		box.add_child(_button(b[0], b[1], Vector2(900, 84), 46))
	_head(box, "FREE DRIVE", 40, Color(0.8, 0.85, 0.95))
	picker = OptionButton.new()
	for id in VehicleCatalog.ORDER:
		picker.add_item(VehicleCatalog.DATA[id].name)
	_big(picker, 40)
	picker.get_popup().add_theme_font_size_override("font_size", 40)
	box.add_child(picker)
	var classic := HBoxContainer.new()
	classic.add_theme_constant_override("separation", 20)
	box.add_child(classic)
	for b in CLASSIC:
		classic.add_child(_button(b[0], b[1], Vector2(286, 90), 40))
	var mixer := GridContainer.new()
	mixer.columns = 2
	mixer.add_theme_constant_override("h_separation", 30)
	box.add_child(mixer)
	for channel in Sfx.CHANNELS:
		var name := Label.new()
		name.text = {"SFX": "EFFECTS"}.get(channel, channel.to_upper())
		name.custom_minimum_size = Vector2(300, 40)
		name.add_theme_font_size_override("font_size", 32)
		mixer.add_child(name)
		var slider := HSlider.new()
		slider.max_value = 100
		slider.value = Sfx.volume(channel)
		slider.custom_minimum_size = Vector2(560, 40)
		slider.value_changed.connect(func(v: float): Sfx.set_volume(channel, v))
		mixer.add_child(slider)
	status = _head(box, "", 34, Color.WHITE)
	status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	status.custom_minimum_size = Vector2(900, 0)

func _head(box: Node, text: String, size: int, color: Color) -> Label:
	var l := Label.new()
	l.text = text
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.add_theme_color_override("font_outline_color", Color.BLACK)
	l.add_theme_constant_override("outline_size", int(size * 0.24))
	box.add_child(l)
	return l

func _big(control: Control, size: int) -> void:
	control.add_theme_font_size_override("font_size", size)

func _button(text: String, action: String, area: Vector2, size: int) -> Button:
	var btn := Button.new()
	btn.text = text
	btn.custom_minimum_size = area
	_big(btn, size)
	btn.pressed.connect(func(): chosen.emit(action))
	return btn

func mode_id() -> String:
	return Course.MODES.keys()[challenge.selected]

## the ticked cars; fewer than two ticked means a random line-up of four
func cars() -> Array:
	var out := VehicleCatalog.ORDER.filter(func(id): return checks[id].button_pressed)
	return out.slice(0, 4) if out.size() >= 2 else []

func scenario_seed() -> int:
	return int(seed_box.value)

func surprise() -> void:
	challenge.select(randi() % challenge.item_count)
	seed_box.value = randi() % 100000
	for id in checks:
		checks[id].button_pressed = false
	status.text = "New scenario: %s, seed %d" % [Course.MODES[mode_id()].name, scenario_seed()]

func vehicle_id() -> String:
	return VehicleCatalog.ORDER[picker.selected]
