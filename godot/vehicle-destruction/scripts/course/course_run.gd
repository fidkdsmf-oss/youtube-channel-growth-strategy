class_name CourseRun
extends Node3D
## One vehicle's attempt at a course: builds the trials, applies damage, decides how it ends.

signal approach(obstacle: Obstacle)
signal impact(obstacle: Obstacle, kind: String)
signal cleared(count: int)
signal finished(result: Dictionary)

const START_Z := 9.0

var course: Dictionary
var car_id := ""
var vehicle: Vehicle
var obstacles: Array[Obstacle] = []
var count := 0
var elapsed := 0.0
var state := "waiting"
var fallen: Obstacle  # the trench the car is falling into
var _announced := 0
var _stuck := 0.0
var _falling := 0.0
var _clock := 0.0
var _last: Obstacle

func setup(c: Dictionary, car: String) -> void:
	course = c
	car_id = car

func _ready() -> void:
	for i in course.trials.size():
		var o := Course.obstacle(course.trials[i], i + 1)
		add_child(o)
		obstacles.append(o)
	vehicle = Vehicle.new()
	vehicle.setup(car_id)
	vehicle.position = Vector3(0, 0.15, START_Z)
	vehicle.wrecked.connect(func(): _end(false, "WRECKED"))
	add_child(vehicle)

func go() -> void:
	state = "running"
	vehicle.driving = true
	vehicle.linear_velocity = Vector3(0, 0, vehicle.info.top_speed * 0.7)

func front_z() -> float:
	return vehicle.global_position.z + vehicle.front_offset

## toughness = how much of the vehicle's strength the trial takes away, drag = fraction of speed lost
func hit(o: Obstacle, toughness: float, drag: float, kind: String) -> void:
	if state != "running":
		return
	_last = o
	impact.emit(o, kind)
	vehicle.damage(toughness * course.get("harsh", 1.0) / vehicle.info.strength * 100.0)
	if drag > 0.0:
		vehicle.apply_central_impulse(-vehicle.linear_velocity * vehicle.mass * drag)

func collapse(o: Obstacle) -> void:
	impact.emit(o, "collapse")

func _physics_process(delta: float) -> void:
	if state == "waiting":
		_clock += delta
		for o in obstacles:
			o.animate(_clock)
		return
	elapsed += delta
	for o in obstacles:
		o.animate(elapsed)
	if state != "running":
		return
	var p := vehicle.global_position
	for o in obstacles:
		if o.position.z - front_z() < 25.0 and p.z - (o.position.z + o.length) < 25.0:
			o.track(self)
			if state != "running":
				return
	if _announced < obstacles.size() and obstacles[_announced].position.z - front_z() < 17.0:
		approach.emit(obstacles[_announced])
		_announced += 1
	if count < obstacles.size() and obstacles[count].passed_by(vehicle) and not fallen:
		count += 1
		cleared.emit(count)
	if p.y < -1.3 and not fallen:
		for o in obstacles:
			if o.data.type in ["lava", "bridge"] and p.z > o.position.z - 2.0 and p.z < o.position.z + o.length + 3.0:
				fallen = o
		if fallen:
			impact.emit(fallen, "fall")
	if p.y < Pit.LEVEL + 0.6:
		_splash()
		return
	if fallen:  # hanging on the edge of the trench counts as lost, too
		_falling += delta
		if _falling > 2.2:
			_splash()
		return
	_stuck = _stuck + delta if absf(vehicle.speed()) < 1.5 and elapsed > 2.0 else 0.0
	# past every trial but limping: that still counts as made it
	if p.y > -0.5 and (p.z >= course.finish or (count == obstacles.size() and _stuck > 0.8)):
		_end(true, "FINISHED")
		return
	if _stuck > 1.6:
		_end(false, "STUCK")
	elif vehicle.global_basis.y.y < 0.25:
		_end(false, "FLIPPED")
	elif absf(p.x) > 8.5:
		_end(false, "OFF TRACK")
	elif elapsed > 45.0:
		_end(false, "TIME OUT")

func _splash() -> void:
	var at := vehicle.global_position
	at.y = Pit.LEVEL + 0.3
	Fx.explosion(self, at, 0.9)
	impact.emit(fallen, "splash")
	var reason := "MELTED"
	if fallen and fallen.data.type == "bridge" and vehicle.mass > fallen.data.capacity:
		reason = "TOO HEAVY"
	_end(false, reason)
	# the wreck settles into the lava
	vehicle.set_deferred("freeze", true)
	vehicle.create_tween().tween_property(vehicle, "position:y", vehicle.position.y - 0.9, 2.5)

func _end(success: bool, reason: String) -> void:
	if state != "running":
		return
	state = "done"
	if success:
		vehicle.driving = false
	else:
		vehicle.wreck()
	if not success:  # e.g. wrecked by the final landing: the last trial was not survived
		count = mini(count, obstacles.size() - 1)
	finished.emit({"vehicle": car_id, "name": vehicle.info.name, "success": success, "reason": reason,
		"cleared": count, "total": obstacles.size(), "time": snappedf(elapsed, 0.01)})
