extends Node3D
## Game flow: menu -> run(s) -> result. Command line (after "--"):
##   --autorun=random|all|mini|taxi|super|monster|bus  --seed=N      play without input, then quit
##   --autorun=short|choose [--part=..]   film a ready-made video (see short_director.gd, choose_director.gd)
##   --autorun=course --mode=walls|gauntlet|lava|bridge|boom [--cars=a,b,c,d] [--scenario=file.json]
##   --autorun=make [--mode=..|mix] [--count=N] [--plan=file.json --day=N]   finished MP4s (see maker.gd)

const SLOWMO_WALLS := [0, 3, 6, 9]

var arena: Arena
var camera: CameraDirector
var hud: Hud
var menu: MainMenu
var sfx: Sfx
var run: Run
var queue: Array = []
var results: Array = []
var autorun := ""
var seed_value := 0
var _slow := 0.0
var _wait := -1.0
var _record_pid := -1
var _record_file := ""
var _part := ""
var _done: Array = []
var film: CourseDirector
var options := {}  # every --name=value of the command line

func _ready() -> void:
	randomize()
	seed_value = randi() % 100000
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--") and "=" in a:
			options[a.substr(2, a.find("=") - 2)] = a.substr(a.find("=") + 1)
		if a.begins_with("--autorun="):
			autorun = a.get_slice("=", 1)
		elif a.begins_with("--seed="):
			seed_value = int(a.get_slice("=", 1))
		elif a.begins_with("--part="):
			_part = a.get_slice("=", 1)
		elif a.begins_with("--done="):
			_done = Array(a.get_slice("=", 1).split_floats(",", false)).map(func(n): return int(n))
	arena = Arena.new()
	add_child(arena)
	camera = CameraDirector.new()
	add_child(camera)
	sfx = Sfx.new()
	add_child(sfx)
	hud = Hud.new()
	add_child(hud)
	menu = MainMenu.new()
	menu.chosen.connect(_on_menu)
	add_child(menu)
	for channel in Sfx.CHANNELS:  # saved sliders, or --vol-music=40 and so on
		var saved := Sfx.volume(channel)
		Sfx.set_volume(channel, float(options.get("vol-" + channel.to_lower(), saved)), false)
	_show_menu()
	if autorun == "short" or autorun == "choose":
		_film_short()
	elif autorun == "course":
		film_course(course_from_options(), _part, _done, options.get("meta", ""))
	elif autorun == "make":
		_clear_run()
		menu.visible = false
		var maker := Maker.new()
		maker.main = self
		add_child(maker)
	elif autorun != "":
		_begin(autorun)

func _film_short() -> void:
	_clear_run()
	menu.visible = false
	var director: ShortDirector = ChooseDirector.new() if autorun == "choose" else ShortDirector.new()
	director.camera = camera
	director.hud = hud
	director.sfx = sfx
	director.seed_value = seed_value
	director.part = _part
	director.done = _done
	add_child(director)

func course_from_options() -> Dictionary:
	if options.has("scenario"):
		return _themed(Course.from_file(options.scenario, seed_value))
	var cars: Array = Array(String(options.get("cars", "")).split(",", false))
	var course := Course.make(options.get("mode", "gauntlet"), seed_value, cars)
	if options.has("question"):  # the headline on screen; "|" starts a new line
		course.question = String(options.question).replace("|", "\n")
	if options.has("title"):
		course.title = options.title
	return _themed(course)

## --theme=holiday: the same road on New Year's night
func _themed(course: Dictionary) -> Dictionary:
	if options.get("theme", "") == "holiday":
		course.theme = "holiday"
		course.hook = "intro_newyear"
		if not options.has("question"):
			course.question = "WHO MAKES IT\nTO 2027?"
	return course

## Plays a course video live (and records it, when the engine runs with --write-movie).
func film_course(course: Dictionary, part := "", done: Array = [], meta := "", quit_at_end := true) -> CourseDirector:
	stop_film()
	_clear_run()
	menu.visible = false
	hud.clear()
	arena.theme = course.get("theme", "")
	film = CourseDirector.new()
	film.course = course
	film.arena = arena
	film.camera = camera
	film.sfx = sfx
	film.hud = Hud.new()
	film.add_child(film.hud)
	film.seed_value = course.seed
	film.part = part
	film.done = done.duplicate()
	film.meta_path = meta
	film.quit_at_end = quit_at_end
	add_child(film)
	return film

func stop_film() -> void:
	if not film:
		return
	film.free()  # at once: a director that is only queued would run one more step outside the tree
	film = null
	Engine.time_scale = 1.0
	sfx.stop_all()
	camera.rear = false
	camera.clear_view = false
	arena.theme = ""
	arena.configure()

func _show_menu() -> void:
	stop_film()
	_clear_run()
	queue.clear()
	hud.clear()
	menu.visible = true
	_preview()

func _preview() -> void:
	run = Run.new()
	run.setup(Challenge.make(menu.vehicle_id(), 1, "normal"))
	run.countdown = 1e9
	add_child(run)
	camera.follow(run.vehicle)
	camera.ending()

func _clear_run() -> void:
	Engine.time_scale = 1.0
	_slow = 0.0
	_wait = -1.0
	sfx.engine_sound(false)
	if run:
		remove_child(run)
		run.queue_free()
		run = null

func _on_menu(action: String) -> void:
	match action:
		"watch":
			var d := film_course(Course.make(menu.mode_id(), menu.scenario_seed(), menu.cars()), "", [], "", false)
			d.filmed.connect(func(_r):
				if film == d:
					_show_menu.call_deferred())
		"newyear":  # the show tuned for New Year: one winner, and it starts last
			options["theme"] = "holiday"
			var show := _themed(Course.make("boom", 12, ["super", "taxi", "mini", "monster"]))
			options.erase("theme")
			var night := film_course(show, "", [], "", false)
			night.filmed.connect(func(_r):
				if film == night:
					_show_menu.call_deferred())
		"surprise":
			menu.surprise()
		"play":
			_begin(menu.vehicle_id())
		"random":
			seed_value = randi() % 100000
			_begin("random")
		"all":
			seed_value = randi() % 100000
			_begin("all")
		"record":
			_record()
		"reset":
			_show_menu()
			menu.status.text = "Arena reset."

func _record() -> void:
	if _record_pid > 0 and OS.is_process_running(_record_pid):
		menu.status.text = "Already recording, please wait."
		return
	var job := Recorder.record(menu.mode_id(), menu.cars(), menu.scenario_seed())
	_record_pid = job.pid
	_record_file = job.status
	menu.status.text = "Making a video, this takes a while..." if _record_pid > 0 else "Could not start the recorder."

## what = "random", "all" or a vehicle id
func _begin(what: String) -> void:
	_clear_run()
	menu.visible = false
	results.clear()
	queue.clear()
	if what == "all":
		for id in VehicleCatalog.ORDER:
			queue.append(Challenge.make(id, seed_value, "normal"))
	elif what == "random":
		queue.append(Challenge.make("", seed_value))
	else:
		queue.append(Challenge.make(what, seed_value, "normal"))
	_next_run()

func _next_run() -> void:
	_clear_run()
	run = Run.new()
	run.setup(queue.pop_front())
	add_child(run)
	hud.intro(run.challenge)
	camera.follow(run.vehicle)
	run.countdown_step.connect(func(t):
		hud.countdown(t)
		sfx.play("go" if t == "GO!" else "beep"))
	run.started.connect(func():
		camera.chase()
		hud.running(0, 100.0))
	run.wall_hit.connect(_on_wall)
	run.finished.connect(_on_finished)

func _on_wall(w: BrickWall, health: float) -> void:
	hud.running(run.walls_broken, health)
	hud.pop(hud.counter)
	sfx.play("crash", 0.0, randf_range(0.85, 1.15))
	camera.shake(0.7)
	if w.index in SLOWMO_WALLS:
		_slowmo(0.3, 1.1)
	if w.index % 2 == 1:
		camera.next_shot()

func _slowmo(scale: float, seconds: float) -> void:
	Engine.time_scale = scale
	_slow = seconds
	hud.slow.text = "SLOW-MO"

func _on_finished(r: Dictionary) -> void:
	results.append(r)
	ResultsLog.add(r)
	print("RESULT ", JSON.stringify(r))
	hud.running(r.walls, run.vehicle.health)
	sfx.engine_sound(false)
	sfx.play("win" if r.success else "fail")
	if not r.success:
		sfx.play("crash", 2.0, 0.7)
	camera.shake(1.0)
	_slowmo(0.25, 1.6)
	camera.ending()
	hud.result(r)
	_wait = 5.0

func _process(delta: float) -> void:
	var real := delta / maxf(Engine.time_scale, 0.05)
	if _record_pid > 0:
		var news := FileAccess.get_file_as_string(_record_file).strip_edges()
		if not OS.is_process_running(_record_pid):
			_record_pid = -1
			menu.status.text = news if news.begins_with("SAVED") else "Recording failed."
		elif news != "":
			menu.status.text = news
	if _slow > 0.0:
		_slow -= real
		if _slow <= 0.0:
			Engine.time_scale = 1.0
			hud.slow.text = ""
	if run and run.state != "countdown":
		if run.state == "running":
			sfx.engine_sound(true, run.vehicle.speed())
	if hud.big.text == "GO!" and run and run.elapsed > 0.6:
		hud.big.text = ""
	if _wait > 0.0:
		_wait -= real
		if _wait <= 0.0:
			_after_result()

func _after_result() -> void:
	if not queue.is_empty():
		_next_run()
	elif results.size() > 1 and not hud.title.text == "CHAMPION":
		hud.leaderboard(results)
		sfx.play("win")
		_wait = 5.0
	elif autorun != "":
		get_tree().quit()
	else:
		_show_menu()

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		_show_menu()
