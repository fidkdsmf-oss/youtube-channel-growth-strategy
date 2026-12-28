class_name CourseDirector
extends ShortDirector
## Films a whole course video: a crash in the first two seconds, "choose one" with a flight over the
## course, every car in turn, the result and a call to comment. Voice and sounds are recorded with it.
##   godot --write-movie out.avi --fixed-fps 30 -- --autorun=course --mode=lava --seed=3
## --part=intro|<car id> films one piece only (--done=4,6 fills the cells of the earlier cars).

signal filmed(results: Array)

const CELL_NAMES := {"mini": "MINI", "taxi": "TAXI", "super": "SPORT", "monster": "TRUCK", "bus": "BUS"}
const FLYOVER_WORDS := {"glass": "GLASS", "barrels": "BOOM", "hammer": "HAMMER", "lava": "LAVA", "bridge": "BRIDGE"}
const FALL_VOICE := {"WRECKED": "res_wrecked", "MELTED": "res_melted", "TOO HEAVY": "res_heavy",
	"FLIPPED": "res_flipped", "STUCK": "res_stuck", "OFF TRACK": "res_flipped", "TIME OUT": "res_stuck"}

var course: Dictionary
var arena: Arena
var meta_path := ""
var quit_at_end := true
var results: Array = []

var voice: Voice
var cells: ChoiceCells
var attempt: CourseRun
var _callout: Label
var _shot_for := 0
var _wall_shots := 0
var _side := 1.0
var _station_z := 0.0
var _slow_until := 0.0
var _jump_slowed := false
var _snow: GPUParticles3D
var _holiday := false  # New Year cut: short opening, one high camera per car, a countdown to the last jump
var _count := 0

func _ready() -> void:
	super()
	voice = Voice.new()
	add_child(voice)
	cells = ChoiceCells.new()
	cells.position.y = 285
	cells.visible = false
	hud.add_child(cells)
	cells.setup(course.cars)
	_title.position.y = 80
	_callout = hud._label(690, 128, Color.WHITE)  # above the car, never over it
	_holiday = arena.theme == "holiday"
	if _holiday:
		_snow = Holiday.snow()
		add_child(_snow)

func _process(delta: float) -> void:
	_time += delta / maxf(Engine.time_scale, 0.05)
	voice.tick(_time)
	if _snow:  # the snow travels with the camera
		_snow.global_position = camera.global_position + camera.global_basis * Vector3(0, 0, -13.0) + Vector3(0, 5.0, 0)
	if attempt and is_instance_valid(attempt) and attempt.state == "running" and not attempt.fallen:
		sfx.engine_sound(true, attempt.vehicle.speed())
	else:
		sfx.engine_sound(false)

func _film() -> void:
	hud.clear()
	camera.rear = true
	camera.clear_view = true
	if arena.theme == "holiday":
		sfx.sleigh_bells(true)
	if part in ["", "intro"]:
		await _cold_open()
		await _lineup()
	else:
		_load_course()
	for i in course.cars.size():
		if part in ["", course.cars[i]]:
			await _car(i)
	if meta_path != "":
		var f := FileAccess.open(meta_path, FileAccess.WRITE)
		if f:
			f.store_string(Publish.text(course))
	_event("end")
	filmed.emit(results)
	if quit_at_end:
		get_tree().quit()

func _load_course() -> void:
	arena.configure(course.gaps, course.finish, course.trials.map(func(t): return t.z))

func _spawn_attempt(c: Dictionary, id: String) -> void:
	Engine.time_scale = 1.0
	if attempt:
		remove_child(attempt)
		attempt.queue_free()
	attempt = CourseRun.new()
	attempt.setup(c, id)
	add_child(attempt)
	attempt.impact.connect(_on_impact)
	if arena.theme == "holiday":
		Holiday.headlights(attempt.vehicle)

## The first two seconds: a heavy vehicle goes through glass, explosives and a brick wall at once.
func _cold_open() -> void:
	_clear_text()
	cells.visible = false
	arena.configure([], 90.0, [30.0, 36.0])
	var car: String = course.cars[0]
	for id in ["bus", "monster"]:
		if id in course.cars:
			car = id
	var teaser := {"finish": 80.0, "trials": [{"type": "glass", "z": 30.0}, {"type": "barrels", "z": 31.8},
		{"type": "wall", "z": 36.0, "tier": 1, "luck": 1.0}]}
	_spawn_attempt(teaser, car)
	var v := attempt.vehicle
	v.position.z = 30.0 - v.front_offset - 3.6
	attempt.go()
	v.linear_velocity = Vector3(0, 0, 24.0)
	camera.follow(v)
	camera.mode = "manual"
	Engine.time_scale = 0.5
	_title.add_theme_font_size_override("font_size", 92)
	_title.text = course.question
	_event("teaser")
	sfx.play("whoosh", 2.0)
	voice.say(course.hook)
	var from := _time
	while _time < from + 1.7:
		var k := _time - from
		var jitter := Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * 0.22 * clampf(1.0 - (k - 0.35) * 1.8, 0.0, 1.0) \
			* (1.0 if k > 0.35 else 0.0)
		# ride high behind the car: it stays in front of the wreckage, inside the glass frame's posts
		var at := v.global_position
		camera.global_position = Vector3(4.2 - k * 0.6, 5.4 + k * 0.3, at.z - 8.0)
		camera.look_at(Vector3(at.x * 0.5, 1.3, at.z + 2.4) + jitter)
		camera._hide_close_debris(camera.global_position)
		await get_tree().process_frame
	Engine.time_scale = 1.0
	camera._show_hidden()

## "Choose one": the cells pop in while the camera flies over everything that is waiting.
func _lineup() -> void:
	if _holiday:
		await _quick_pick()
		return
	_clear_text()
	_load_course()
	_spawn_attempt(course, course.cars[0])
	attempt.vehicle.visible = false
	camera.mode = "manual"
	cells.visible = true
	cells.hide_all()
	_weights()
	_title.add_theme_font_size_override("font_size", 130)
	_title.text = "CHOOSE ONE"
	_event("lineup")
	sfx.play("boom")
	voice.interrupt()
	voice.say("choose", 0.6)
	var from := _time
	var popped := 0
	var seen := []
	var shown := ""
	var end_z: float = maxf(20.0, course.trials[-1].z - 14.0)
	while _time < from + 2.7:
		var k := _time - from
		if popped < course.cars.size() and k >= 0.05 + popped * 0.16:
			cells.pop(popped)
			popped += 1
			sfx.play("whoosh", -8.0, 1.5)
		var z := 8.0 + k * 4.0
		if k > 0.6:
			z = lerpf(10.4, end_z, smoothstep(0.0, 1.0, (k - 0.6) / 2.1))
		camera.global_position = Vector3(0, 9.6, z)
		camera.look_at(Vector3(0, 0.3, z + 19.0))
		for o in attempt.obstacles:
			if o.position.z + o.length > z + 12.0:
				var type: String = o.data.type
				var word: String = BrickWall.TIERS[o.data.tier].name if type == "wall" else FLYOVER_WORDS[type]
				if word != shown:
					shown = word
					_callout.text = word
					_callout.add_theme_color_override("font_color", o.color)
					hud.pop(_callout)
					sfx.play("whoosh", -10.0)
					if type != "wall" and not seen.has(type):
						seen.append(type)
						voice.say(o.voice, 0.5)
				break
		await get_tree().process_frame
	_callout.text = ""

## New Year opening: the four cars and three seconds to choose, over a fast flight.
func _quick_pick() -> void:
	_clear_text()
	_load_course()
	_spawn_attempt(course, course.cars[0])
	attempt.vehicle.visible = false
	camera.mode = "manual"
	cells.visible = true
	cells.hide_all()
	_title.add_theme_font_size_override("font_size", 130)
	_title.text = "PICK ONE"
	_event("lineup")
	sfx.play("boom")
	voice.interrupt()
	voice.say("choose", 0.6)
	var from := _time
	var popped := 0
	var shown := 4
	var end_z: float = maxf(20.0, course.trials[-1].z - 14.0)
	while _time < from + 1.8:
		var k := _time - from
		if popped < course.cars.size() and k >= popped * 0.12:
			cells.pop(popped)
			popped += 1
			sfx.play("whoosh", -8.0, 1.5)
		var number := 3 - int(k / 0.6)
		if number < shown and number > 0:
			shown = number
			_callout.text = str(number)
			_callout.add_theme_font_size_override("font_size", 220)
			_callout.add_theme_color_override("font_color", Color("ffd21a"))
			hud.pop(_callout)
		camera.global_position = Vector3(0, 9.6, lerpf(8.0, end_z, smoothstep(0.0, 1.0, k / 1.8)))
		camera.look_at(Vector3(0, 0.3, camera.global_position.z + 19.0))
		await get_tree().process_frame
	_callout.text = ""

## weights matter where there is a bridge
func _weights() -> void:
	if course.trials.all(func(t): return t.type != "bridge"):
		return
	for i in course.cars.size():
		var id: String = course.cars[i]
		cells.set_note(i, "%s %st" % [CELL_NAMES[id], ObBridge._tons(VehicleCatalog.DATA[id].mass)])

func _car(i: int) -> void:
	var id: String = course.cars[i]
	_clear_text()
	_callout.text = ""
	_spawn_attempt(course, id)
	var total: int = course.trials.size()
	_result = {}
	_shot_for = 0
	_wall_shots = 0
	_jump_slowed = false
	_slow_until = 0.0
	camera.follow(attempt.vehicle)
	camera.angle = 5 if _holiday else 0
	camera.lateral = [0.0, 4.5, -4.5, 3.0][i % 4]
	_count = 0
	camera.chase()
	camera.snap()
	_title.add_theme_font_size_override("font_size", 72)
	_title.text = course.question
	cells.visible = true
	_weights()
	cells.set_active(i)
	for j in done.size():
		cells.set_result(j, done[j], total)
	_progress(0)
	hud.counter.position.y = 552
	hud.bar_back.position.y = 640
	hud.bar.position.y = 646
	attempt.approach.connect(_on_approach)
	attempt.cleared.connect(_progress)
	attempt.finished.connect(func(r): _result = r)
	voice.interrupt()
	voice.say("last" if i == course.cars.size() - 1 else "n%d" % (i + 1), 0.6)
	voice.say("car_" + id, 2.0)
	sfx.play("whoosh")
	attempt.go()
	_event("start_" + id)
	while _result.is_empty():
		_direct()
		await get_tree().process_frame
	await _car_end(i)

func _progress(count: int) -> void:
	hud.running(count, attempt.vehicle.health)
	hud.counter.visible = not _holiday
	hud.counter.text = "%d / %d" % [count, course.trials.size()]
	hud.pop(hud.counter)

func _on_approach(o: Obstacle) -> void:
	if _holiday:  # no labels for trials: the picture says it, and only the countdown gets big text
		return
	_callout.text = o.title
	_callout.add_theme_font_size_override("font_size", 96 if o.title.length() > 8 else 128)  # the pop must fit too
	_callout.add_theme_color_override("font_color", o.color)
	hud.pop(_callout)
	if o.data.type != "wall" or _wall_shots % 2 == 0:
		voice.say(o.voice, 0.3)

func _on_impact(o: Obstacle, kind: String) -> void:
	match kind:
		"wall":
			sfx.play("crash", 0.0, randf_range(0.85, 1.15))
			sfx.play("bricks", -4.0, randf_range(0.85, 1.15))
		"glass":
			sfx.play("glass", 1.0, randf_range(0.9, 1.1))
			sfx.play("crash", -8.0, 1.3)
			if attempt.car_id == course.cars[0]:
				_slowmo(0.5, 0.35)
		"boom":
			sfx.play("explosion", 2.0, randf_range(0.9, 1.1))
			sfx.play("crash", -5.0, 0.9)
			if attempt.car_id == course.cars[0]:
				_slowmo(0.5, 0.35)
		"clang":
			sfx.play("clang", 1.0)
			sfx.play("crash", -3.0, 0.8)
			_slowmo(0.45, 0.4)
		"land":
			sfx.play("boom", -2.0, 1.2)
			sfx.play("crash", -10.0, 0.7)
		"collapse":
			sfx.play("snap", 1.0)
			get_tree().create_timer(0.25, false).timeout.connect(sfx.play.bind("snap", -1.0, 0.8))
		"fall":
			sfx.play("whoosh", 0.0, 0.6)
		"splash":
			sfx.play("splash", 1.0)
			sfx.play("explosion", -5.0, 0.7)
	camera.shake(0.8 if kind != "land" else 0.4)
	if attempt.state == "running" and part != "intro" and hud.bar.visible:
		hud.bar.size.x = 688.0 * attempt.vehicle.health / 100.0
		hud.bar.color = Color("ff453a").lerp(Color("32d74b"), attempt.vehicle.health / 100.0)

func _slowmo(scale: float, seconds: float) -> void:
	Engine.time_scale = scale
	_slow_until = _time + seconds

## Picks the camera for whatever the car is heading into.
func _direct() -> void:
	var v := attempt.vehicle
	var at := v.global_position
	if Engine.time_scale < 1.0 and _time > _slow_until:
		Engine.time_scale = 1.0
	if attempt.fallen:
		if _shot_for != -1:
			_shot_for = -1
			camera.stand_at(Vector3(9.5, 6.0, at.z + 0.5))
		return
	if _holiday:
		_countdown()
		return
	if camera.mode == "station" and at.z > _station_z + 2.5:
		camera.chase()
		camera.angle = 0
		camera.snap()
	var next: Obstacle
	for o in attempt.obstacles:
		if at.z < o.position.z + o.length + 3.0:
			next = o
			break
	if next == null:
		return
	var type: String = next.data.type
	var reach := 9.0 if type in ["glass", "barrels"] else 14.0
	if next.number != _shot_for and next.position.z - attempt.front_z() < reach:
		_shot_for = next.number
		_side = -_side
		var z := next.position.z
		_station_z = z
		match type:
			"glass":
				camera.stand_at(Vector3(_side * 3.8, 3.0, z + 8.5))
			"barrels":
				camera.stand_at(Vector3(_side * 8.3, 4.0, z + 5.5))
			_:
				camera.chase()
				camera.angle = {"wall": ChooseDirector.ANGLES[_wall_shots % 4], "hammer": 0, "lava": 3, "bridge": 4}[type]
				camera.snap()
				if type == "wall":
					_wall_shots += 1
	# one slow-motion flight per car: over the first long jump
	if type == "lava" and not _jump_slowed and next.data.width >= 20.0 and at.y > 0.8 \
			and at.z > next.position.z + ObLava.RAMP + 2.0:
		_jump_slowed = true
		_slowmo(0.5, 0.6)

## 3-2-1 before the last car reaches the last jump
func _countdown() -> void:
	if attempt.car_id != course.cars[-1]:
		return
	var last: Obstacle = attempt.obstacles[-1]
	var left := last.position.z + ObLava.RAMP - attempt.front_z()
	if left <= 0.0:
		if _count > 0:
			_count = -1
			_callout.text = ""
			camera.angle = 3
		return
	var seconds := ceili(left / maxf(8.0, attempt.vehicle.speed()))
	if seconds <= 3 and (_count == 0 or seconds < _count):
		if _count == 0:
			_event("countdown")
		_count = seconds
		_callout.text = str(seconds)
		_callout.add_theme_font_size_override("font_size", 240)
		_callout.add_theme_color_override("font_color", Color("ffd21a"))
		hud.pop(_callout)
		sfx.play("boom", -4.0, 1.4)

func _car_end(i: int) -> void:
	var won: bool = _result.success
	var total: int = _result.total
	done.append(_result.cleared)
	results.append(_result)
	print("RESULT ", JSON.stringify(_result))
	_event(("win " if won else "wreck ") + str(_result.cleared))
	Engine.time_scale = 0.35
	camera.shake(1.0)
	if attempt.fallen:
		camera.stand_at(Vector3(9.5, 6.0, attempt.vehicle.global_position.z + 0.5))
	else:
		camera.ending()
	hud.clear()
	_callout.text = ""
	cells.set_result(i, _result.cleared, total)
	hud.big.position.y = 560
	hud.big.text = "%d/%d" % [_result.cleared, total]
	hud.big.add_theme_color_override("font_color", Color("3cff6a") if won else Color("ff453a"))
	hud.pop(hud.big)
	_sub.position.y = 880
	_sub.text = "MADE IT!" if won else _result.reason + "!"
	sfx.play("win" if won else "fail")
	if won:
		sfx.play("cheer", -2.0)
		_fireworks(3)
	voice.interrupt()
	voice.say("res_win" if won else FALL_VOICE.get(_result.reason, "res_wrecked"), 0.6)
	if not won and _result.cleared == total - 1:
		voice.say("res_close", 2.0)
	await _wait(0.5)
	Engine.time_scale = 1.0
	if i < course.cars.size() - 1:
		await _wait(0.65)
		return
	hud.confetti.emitting = true
	await _wait(0.9)
	_clear_text()
	hud._place_banner(590, 340)
	hud.banner_text.add_theme_font_size_override("font_size", 64)
	hud.banner_text.text = "DID YOU GUESS RIGHT?\n\nCOMMENT YOUR NUMBER"
	if arena.theme == "holiday":
		hud.banner_text.text = "HAPPY NEW YEAR!\n\nCOMMENT YOUR NUMBER"
		_fireworks(8)
	hud.banner.scale = Vector2.ONE
	hud.banner.visible = true
	voice.say("cta_newyear" if arena.theme == "holiday" else ("cta_guess" if int(course.seed) % 2 else "cta_which"))
	_event("endcard")
	await _wait(2.5)

## New Year videos only: bursts ahead of the camera, one after another.
func _fireworks(count: int) -> void:
	if arena.theme != "holiday":
		return
	for i in count:
		var ahead := -camera.global_basis.z
		ahead.y = 0.0
		var at := camera.global_position + ahead.normalized() * randf_range(16.0, 26.0) \
			+ camera.global_basis.x * randf_range(-6.0, 6.0) + Vector3(0, randf_range(-1.0, 3.0), 0)
		get_tree().create_timer(0.02 + i * 0.28, false).timeout.connect(func():
			Holiday.firework(self, at, Holiday.COLORS[i % Holiday.COLORS.size()])
			sfx.play("explosion", -14.0, randf_range(1.5, 1.9)))
