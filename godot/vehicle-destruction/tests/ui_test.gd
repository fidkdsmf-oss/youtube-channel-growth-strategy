extends SceneTree
## Needs a display. Uses the menu like a player: RESET, DRIVE, WATCH, SURPRISE ME, RECORD VIDEO.
## xvfb-run -a -s "-screen 0 1200x2000x24" godot -s tests/ui_test.gd
## (RECORD VIDEO is only started and then stopped: a full recording takes a long time without a GPU.)
var main: Node
var frames := 0
var failures := 0

func _initialize() -> void:
	main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)

func _check(what: String, ok: bool) -> void:
	print("%s: %s" % [what, "ok" if ok else "FAILED"])
	failures += 0 if ok else 1

func _process(_d: float) -> bool:
	frames += 1
	match frames:
		8:
			root.get_texture().get_image().save_png("user://menu.png")
			print("menu shot: ", ProjectSettings.globalize_path("user://menu.png"))
			main._on_menu("reset")
			_check("reset", main.menu.visible and main.run != null)
			main._on_menu("play")
			_check("drive", not main.menu.visible and main.run.challenge.vehicle == "mini")
		14:
			main._show_menu()
			main.menu.challenge.select(Course.MODES.keys().find("lava"))
			main.menu.checks["bus"].button_pressed = true
			main.menu.checks["super"].button_pressed = true
			main._on_menu("watch")
			_check("watch", not main.menu.visible and main.film != null and main.film.course.mode == "lava"
				and main.film.course.cars == ["super", "bus"])
		20:
			main._show_menu()
			_check("back to menu", main.menu.visible and main.film == null and Engine.time_scale == 1.0)
			main._on_menu("surprise")
			_check("surprise", main.menu.cars().is_empty())
			main._on_menu("record")
			_check("record starts", main._record_pid > 0)
		24:
			OS.kill(main._record_pid)
			print("failures: ", failures)
			quit(1 if failures else 0)
	return false
