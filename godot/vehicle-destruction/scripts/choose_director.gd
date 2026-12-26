class_name ChooseDirector
extends ShortDirector
## "Choose one": the cars sit in cells at the top while the camera flies over the trials,
## then cars 1 to 4 hit the walls, filmed from above and behind.
##   godot --write-movie out.avi --fixed-fps 30 -- --autorun=choose [--seed=N]
## --part=lineup|mini|taxi|monster|bus films one piece only (--done=4,6 fills the earlier cells).

const ANGLES := [0, 1, 0, 2]  # behind, left, behind, right

const TIER_COLORS := [Color("e0a35a"), Color("ff6a45"), Color("d8cfb0"), Color("e8edf2"), Color("7fc8ff")]

var cells: ChoiceCells
var _caption: Label

func _init() -> void:
	cars = ["mini", "taxi", "monster", "bus"]

func _ready() -> void:
	super()
	cells = ChoiceCells.new()
	cells.position.y = 285
	hud.add_child(cells)
	cells.setup(cars)
	_title.position.y = 85
	_caption = hud._label(1420, 150, Color.WHITE)

func _film() -> void:
	hud.clear()
	camera.rear = true
	if part in ["", "lineup"]:
		await _trials()
	for i in cars.size():
		if part in ["", cars[i]]:
			await _attempt(i)
	_event("end")
	get_tree().quit()

## The hook: the four choices pop in and the camera flies over everything they will have to get through.
func _trials() -> void:
	_clear_text()
	_spawn(cars[0], 0.0)
	run.vehicle.visible = false
	camera.mode = "manual"
	cells.hide_all()
	_title.add_theme_font_size_override("font_size", 130)
	_title.text = "CHOOSE ONE"
	_event("lineup")
	var from := _time
	var popped := 0
	var tier := -1
	while _time < from + 5.4:
		var k := _time - from
		if popped < cars.size() and k >= 0.15 + popped * 0.28:
			cells.pop(popped)
			popped += 1
			_event("pick")
		var z := 8.0 + k * 3.0
		if k > 1.3:
			z = lerpf(11.9, 156.0, smoothstep(0.0, 1.0, (k - 1.3) / 4.1))
		camera.global_position = Vector3(0, 8.5, z)
		camera.look_at(Vector3(0, 0.6, z + 18.0))
		var ahead := clampi(ceili((z + 13.0 - Arena.FIRST_WALL_Z) / Arena.WALL_SPACING), 0, Arena.WALL_COUNT - 1)
		var now: int = Challenge.LAYOUT[ahead]
		if k < 1.3:
			_caption.text = "10 WALLS"
		elif now != tier:
			tier = now
			_caption.text = BrickWall.TIERS[tier].name
			_caption.add_theme_color_override("font_color", TIER_COLORS[tier])
			hud.pop(_caption)
			_event("tier %d" % tier)
		await get_tree().process_frame
	_caption.text = ""
	_title.add_theme_font_size_override("font_size", 76)

func _attempt(i: int) -> void:
	var id: String = cars[i]
	_clear_text()
	_caption.text = ""
	_spawn(id, 9.0)
	_result = {}
	camera.follow(run.vehicle)
	camera.angle = 0
	camera.chase()
	camera.snap()
	_title.text = QUESTION
	cells.set_active(i)
	for j in done.size():
		cells.set_result(j, done[j])
	hud.running(0, 100.0)
	hud.counter.position.y = 552
	hud.bar_back.position.y = 640
	hud.bar.position.y = 646
	run.wall_hit.connect(_on_wall)
	run.finished.connect(func(r): _result = r)
	_go(run.vehicle.info.top_speed * 0.7)
	_event("start_" + id)
	while _result.is_empty():
		await get_tree().process_frame
	await _finale(i)

## every second wall is a hard cut to the next camera angle
func _on_wall(w: BrickWall, health: float) -> void:
	super(w, health)
	if run.walls_broken % 2 == 0:
		camera.angle = ANGLES[(run.walls_broken / 2) % ANGLES.size()]
		camera.snap()

func _finale(i: int) -> void:
	var won: bool = _result.success
	done.append(_result.walls)
	_event(("win " if won else "wreck ") + str(_result.walls))
	camera.shake(1.0)
	camera.ending()
	Engine.time_scale = 0.3
	hud.clear()
	cells.set_result(i, _result.walls)
	hud.big.position.y = 560
	hud.big.text = "%d/10" % _result.walls
	hud.big.add_theme_color_override("font_color", Color("3cff6a") if won else Color("ff453a"))
	hud.pop(hud.big)
	_sub.position.y = 880
	_sub.text = "ALL WALLS!" if won else _result.reason + "!"
	sfx.play("win" if won else "fail")
	await _wait(0.8)
	Engine.time_scale = 1.0
	if i < cars.size() - 1:
		await _wait(0.75)
		return
	hud.confetti.emitting = true
	await _wait(1.5)
	_clear_text()
	hud._place_banner(590, 340)
	hud.banner_text.add_theme_font_size_override("font_size", 64)
	hud.banner_text.text = "DID YOU PICK IT?\n\nCOMMENT YOUR NUMBER"
	hud.banner.scale = Vector2.ONE
	hud.banner.visible = true
	_event("endcard")
	await _wait(2.6)
