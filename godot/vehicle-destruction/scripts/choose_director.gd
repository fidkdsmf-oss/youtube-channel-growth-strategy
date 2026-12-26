class_name ChooseDirector
extends ShortDirector
## "Choose one": four cars lined up, then cars 1 to 4 hit the walls, filmed from above and behind.
##   godot --write-movie out.avi --fixed-fps 30 -- --autorun=choose [--seed=N]
## --part=lineup|mini|taxi|monster|bus films one piece only.

# two rows of two, read like text from the camera: 1 2 on the far row, 3 4 on the near row (+x is screen left)
const PLACES := [Vector3(2.3, 0.15, 16.0), Vector3(-2.3, 0.15, 16.0), Vector3(2.3, 0.15, 5.0), Vector3(-2.3, 0.15, 5.0)]

func _init() -> void:
	cars = ["mini", "taxi", "monster", "bus"]

func _film() -> void:
	hud.clear()
	camera.rear = true
	if part in ["", "lineup"]:
		await _lineup()
	for i in cars.size():
		if part in ["", cars[i]]:
			await _attempt(i)
	_event("end")
	get_tree().quit()

func _lineup() -> void:
	_clear_text()
	_spawn(cars[0], 0.0)
	var numbers: Array[Label3D] = []
	for i in cars.size():
		var car := run.vehicle
		if i > 0:
			car = Vehicle.new()
			car.setup(cars[i])
			run.add_child(car)
		car.position = PLACES[i]
		var number := Label3D.new()
		number.text = str(i + 1)
		number.font_size = 190
		number.outline_size = 60
		number.pixel_size = 0.01
		number.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		number.no_depth_test = true
		number.render_priority = 10
		number.outline_render_priority = 9
		number.modulate = Color("ffd21f")
		number.position = PLACES[i] + Vector3(0, car.size.y + 1.3, 0)
		run.add_child(number)
		numbers.append(number)
	camera.mode = "manual"
	_title.add_theme_font_size_override("font_size", 130)
	_title.text = "CHOOSE ONE"
	_event("lineup")
	var from := _time
	var shown := -1
	while _time < from + 4.2:
		var k := _time - from
		var now := int((k - 0.7) / 0.75) if k >= 0.7 else -1
		if now != shown and now < cars.size():
			shown = now
			_event("pick")
			_sub.position.y = 330
			_sub.text = "%d  %s" % [now + 1, VehicleCatalog.DATA[cars[now]].name]
		for i in numbers.size():
			numbers[i].scale = Vector3.ONE * (1.5 if i == shown and k < 3.7 else 1.0)
		camera.global_position = Vector3(0, 13.5, -7.5).lerp(Vector3(0, 12.0, -5.5), k / 4.2)
		camera.look_at(Vector3(0, 0.0, 9.0))
		await get_tree().process_frame
	_title.add_theme_font_size_override("font_size", 76)
