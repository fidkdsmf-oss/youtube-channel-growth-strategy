class_name ShortDirector
extends Node
## Films a ready-made Short: a crash teaser, "pick one", five attempts back to back, and a call to comment.
##   godot --write-movie short.avi --fixed-fps 30 -- --autorun=short [--seed=N]
## --part=hook|mini|taxi|super|monster|bus films one piece only (--done=4,6 fills the score line).
## Every moment that needs a sound is printed as "EVENT <seconds> <name>".

var cars: Array = ["mini", "taxi", "super", "monster", "bus"]
const SHORT_NAMES := {"mini": "MINI", "taxi": "TAXI", "super": "SUPER", "monster": "MONSTER", "bus": "BUS"}
const FIRST_SHOT := {"mini": 0, "taxi": 4, "super": 1, "monster": 3, "bus": 2}
const QUESTION := "WHICH ONE BREAKS\nALL 10 WALLS?"

var camera: CameraDirector
var hud: Hud
var sfx: Sfx
var seed_value := 0
var part := ""
var done: Array = []  # walls broken by the earlier cars
var run: Run

var _time := 0.0
var _title: Label
var _name: Label
var _sub: Label
var _ladder: Label
var _result := {}

func _ready() -> void:
	_title = hud._label(130, 76, Color.WHITE)
	_title.size.y = 220
	_name = hud._label(345, 84, Color("ffd21f"))
	_sub = hud._label(770, 90, Color.WHITE)
	_ladder = hud._label(575, 42, Color("cfd6e6"))
	hud.confetti.z_index = -1  # stays behind the end card text
	_film.call_deferred()

func _process(delta: float) -> void:
	_time += delta / maxf(Engine.time_scale, 0.05)
	if run and is_instance_valid(run) and run.state == "running":
		sfx.engine_sound(true, run.vehicle.speed())
	else:
		sfx.engine_sound(false)

func _event(name: String) -> void:
	print("EVENT %.3f %s" % [_time, name])

func _wait(seconds: float) -> void:
	var end := _time + seconds
	while _time < end:
		await get_tree().process_frame

func _film() -> void:
	hud.clear()
	if part in ["", "hook"]:
		await _teaser()
		await _pick()
	for i in cars.size():
		if part in ["", cars[i]]:
			await _attempt(i)
	_event("end")
	get_tree().quit()

func _spawn(id: String, at_z: float) -> void:
	Engine.time_scale = 1.0
	if run:
		remove_child(run)
		run.queue_free()
	run = Run.new()
	run.setup(Challenge.make(id, seed_value, "normal"))
	run.countdown = 1e9
	add_child(run)
	run.vehicle.position.z = at_z
	for w in run.walls.duplicate():  # walls behind the start line of this take are removed
		if w.position.z < at_z + run.vehicle.front_offset + 1.0:
			run.walls.erase(w)
			w.queue_free()

func _go(speed: float) -> void:
	run.countdown = 0.6  # starts on the next physics tick
	run.vehicle.linear_velocity = Vector3(0, 0, speed)

func _clear_text() -> void:
	hud.clear()
	for l in [_title, _name, _sub, _ladder]:
		l.text = ""

## Cold open: the first frame already shows a truck about to hit a brick wall.
func _teaser() -> void:
	_clear_text()
	var wall_z := Arena.FIRST_WALL_Z + 3 * Arena.WALL_SPACING
	_spawn("monster", wall_z - 6.2)
	camera.follow(run.vehicle)
	camera.mode = "manual"
	_title.text = QUESTION
	_go(22.0)
	Engine.time_scale = 0.45
	_event("teaser")
	run.wall_hit.connect(func(_w, _h):
		_event("teaser_hit")
		sfx.play("crash"))
	var from := _time
	while _time < from + 1.6:
		var k := _time - from
		var truck := run.vehicle.global_position.z
		var focus := truck + lerpf(2.4, 0.8, clampf(k / 0.9, 0.0, 1.0))
		camera.global_position = Vector3(9.6 - k * 0.7, 3.7, focus - 5.0)
		camera.look_at(Vector3(0.0, 1.6, focus))
		await get_tree().process_frame
	Engine.time_scale = 1.0

func _pick() -> void:
	for i in cars.size():
		_clear_text()
		_spawn(cars[i], 0.0)
		_title.text = QUESTION
		hud.big.text = str(i + 1)
		hud.big.add_theme_color_override("font_color", Color.WHITE)
		hud.pop(hud.big)
		_sub.position.y = 1330
		_sub.text = run.vehicle.info.name
		camera.follow(run.vehicle)
		camera.mode = "manual"
		_event("pick")
		var from := _time
		while _time < from + 0.55:
			var k := _time - from
			var size := 1.0 + maxf(0.0, run.vehicle.size.z - 4.2) * 0.13
			var a := 0.5 + k * 0.55
			var p := run.vehicle.global_position
			camera.global_position = p + Vector3(sin(a) * 7.4, 1.9, cos(a) * 7.4) * size
			camera.look_at(p + Vector3(0, run.vehicle.size.y * 0.55, 0))
			await get_tree().process_frame

func _attempt(i: int) -> void:
	var id: String = cars[i]
	_clear_text()
	_spawn(id, 9.0)
	_result = {}
	camera.follow(run.vehicle)
	camera.shot = FIRST_SHOT[id]
	camera.chase()
	camera.snap()
	_title.text = QUESTION
	_name.text = "%d  %s" % [i + 1, run.vehicle.info.name]
	_ladder.text = _score_line()
	hud.running(0, 100.0)
	hud.counter.position.y = 455
	hud.bar.position.y = 551
	hud.bar_back.position.y = 545
	_ladder.position.y = 600
	run.wall_hit.connect(_on_wall)
	run.finished.connect(func(r): _result = r)
	_go(run.vehicle.info.top_speed * 0.7)
	_event("start_" + id)
	while _result.is_empty():
		await get_tree().process_frame
	await _finale(i)

func _score_line() -> String:
	var text := []
	for j in done.size():
		text.append("%s %s" % [SHORT_NAMES[cars[j]], done[j]])
	return "   ".join(text)

func _on_wall(w: BrickWall, health: float) -> void:
	hud.running(run.walls_broken, health)
	hud.pop(hud.counter)
	sfx.play("crash", 0.0, randf_range(0.85, 1.15))
	camera.shake(0.7)
	_event("wall %d" % (w.index + 1))
	if run.walls_broken % 3 == 0:
		camera.next_shot()

func _finale(i: int) -> void:
	var won: bool = _result.success
	done.append(_result.walls)
	_event(("win " if won else "wreck ") + str(_result.walls))
	camera.shake(1.0)
	camera.ending()
	Engine.time_scale = 0.3
	hud.clear()
	_ladder.text = ""
	hud.big.text = "%d/10" % _result.walls
	hud.big.add_theme_color_override("font_color", Color("3cff6a") if won else Color("ff453a"))
	hud.pop(hud.big)
	_sub.position.y = 690
	_sub.text = "ALL WALLS!" if won else _result.reason + "!"
	sfx.play("win" if won else "fail")
	await _wait(0.8)
	Engine.time_scale = 1.0
	if not won:
		await _wait(0.75)
		return
	hud.confetti.emitting = true
	await _wait(1.5)
	# end card
	_clear_text()
	var lines := ["DID YOU PICK IT?", ""]
	for j in done.size():
		lines.append("%d  %s   %d/10" % [j + 1, SHORT_NAMES[cars[cars.size() - done.size() + j]], done[j]])
	lines.append("")
	lines.append("COMMENT YOUR NUMBER")
	hud._place_banner(150, 860)
	hud.banner_text.add_theme_font_size_override("font_size", 64)
	hud.banner_text.text = "\n".join(lines)
	hud.banner.scale = Vector2.ONE
	hud.banner.visible = true
	_event("endcard")
	await _wait(2.6)
