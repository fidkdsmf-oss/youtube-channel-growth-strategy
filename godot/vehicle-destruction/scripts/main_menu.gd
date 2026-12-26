class_name MainMenu
extends CanvasLayer

signal chosen(action: String)

const BUTTONS := [["PLAY", "play"], ["RANDOM CHALLENGE", "random"], ["RUN ALL VEHICLES", "all"],
	["RECORD MODE", "record"], ["RESET ARENA", "reset"]]

var picker: OptionButton
var status: Label
var record_toggle: CheckButton

func _ready() -> void:
	var box := VBoxContainer.new()
	box.position = Vector2(140, 520)
	box.size = Vector2(800, 0)
	box.add_theme_constant_override("separation", 28)
	add_child(box)
	var head := Label.new()
	head.text = "VEHICLE\nDESTRUCTION"
	head.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	head.add_theme_font_size_override("font_size", 104)
	head.add_theme_color_override("font_color", Color("ffd21f"))
	head.add_theme_color_override("font_outline_color", Color.BLACK)
	head.add_theme_constant_override("outline_size", 24)
	box.add_child(head)
	picker = OptionButton.new()
	for id in VehicleCatalog.ORDER:
		picker.add_item(VehicleCatalog.DATA[id].name)
	picker.add_theme_font_size_override("font_size", 52)
	picker.get_popup().add_theme_font_size_override("font_size", 52)
	box.add_child(picker)
	for b in BUTTONS:
		var btn := Button.new()
		btn.text = b[0]
		btn.custom_minimum_size = Vector2(800, 120)
		btn.add_theme_font_size_override("font_size", 56)
		btn.pressed.connect(func(): chosen.emit(b[1]))
		box.add_child(btn)
	status = Label.new()
	status.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	status.custom_minimum_size = Vector2(800, 0)
	status.add_theme_font_size_override("font_size", 34)
	status.add_theme_color_override("font_outline_color", Color.BLACK)
	status.add_theme_constant_override("outline_size", 10)
	box.add_child(status)

func vehicle_id() -> String:
	return VehicleCatalog.ORDER[picker.selected]
