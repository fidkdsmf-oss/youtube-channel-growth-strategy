extends SceneTree
## Needs a display. Checks the menu, RESET ARENA, PLAY and RECORD MODE like a user would.
## godot -s tests/ui_test.gd
var main: Node
var frames := 0
var step := 0

func _initialize() -> void:
	main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)

func _process(_d: float) -> bool:
	frames += 1
	if step == 0 and frames == 30:
		root.get_texture().get_image().save_png("user://menu.png")
		print("menu shot: ", ProjectSettings.globalize_path("user://menu.png"))
		main._on_menu("reset")
		print("reset ok: ", main.menu.visible and main.run != null)
		main._on_menu("play")
		print("play ok: ", not main.menu.visible and main.run.challenge.vehicle == "mini")
		step = 1
	elif step == 1 and frames == 60:
		main._show_menu()
		main._on_menu("record")
		print("record started: ", main._record_pid > 0, " ", main._record_file)
		step = 2
	elif step == 2 and frames > 90 and main._record_pid == -1:
		print("record finished: ", FileAccess.file_exists(main._record_file), " ", main.menu.status.text.get_slice("\n", 0))
		return true
	return frames > 200000
