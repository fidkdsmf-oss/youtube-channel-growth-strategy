class_name Run
extends Node3D
## One attempt: builds walls and a vehicle, applies impact damage, decides win or failure.

signal countdown_step(text: String)
signal started
signal wall_hit(wall: BrickWall, health: float)
signal finished(result: Dictionary)

var challenge: Dictionary
var vehicle: Vehicle
var walls: Array[BrickWall] = []
var walls_broken := 0
var elapsed := 0.0
var countdown := 3.6
var state := "countdown"
var _stuck := 0.0
var _last_step := 99
var _after := 0.0

func setup(c: Dictionary) -> void:
	challenge = c

func _ready() -> void:
	for i in Challenge.LAYOUT.size():
		var w := BrickWall.new()
		w.setup(i, Challenge.LAYOUT[i], challenge.toughness * challenge.luck[i])
		w.position = Vector3(0, 0, Arena.FIRST_WALL_Z + i * Arena.WALL_SPACING)
		w.reached.connect(_on_wall)
		add_child(w)
		walls.append(w)
	vehicle = Vehicle.new()
	vehicle.setup(challenge.vehicle)
	vehicle.power = challenge.power
	vehicle.position = Vector3(0, 0.15, 0)
	vehicle.wrecked.connect(func(): _end(false, "WRECKED"))
	add_child(vehicle)

func front_z() -> float:
	return vehicle.global_position.z + vehicle.info.size.z / 2.0

func _physics_process(delta: float) -> void:
	if state == "countdown":
		countdown -= delta
		var step := ceili(countdown - 0.6)
		if step != _last_step and step <= 3 and step >= 0:
			_last_step = step
			countdown_step.emit(str(step) if step > 0 else "GO!")
			if step == 0:
				state = "running"
				vehicle.driving = true
				started.emit()
		return
	if state != "running":
		_after += delta
		return
	elapsed += delta
	for w in walls:
		w.track(front_z(), vehicle.speed())
	if vehicle.global_position.z >= Arena.FINISH_Z:
		_end(true, "FINISHED")
		return
	_stuck = _stuck + delta if absf(vehicle.speed()) < 1.5 and elapsed > 2.0 else 0.0
	if _stuck > 2.0:
		_end(false, "STUCK")
	elif vehicle.global_basis.y.y < 0.3 or vehicle.global_position.y < -3.0:
		_end(false, "FLIPPED")
	elif absf(vehicle.global_position.x) > 8.0:
		_end(false, "OFF TRACK")
	elif elapsed > 40.0:
		_end(false, "TIME OUT")

func _on_wall(w: BrickWall) -> void:
	var cost: float = w.toughness / (vehicle.info.strength * challenge.strength) * 100.0
	vehicle.damage(cost)
	# heavier walls slow lighter vehicles more
	var drag := clampf(w.toughness * 260.0 / vehicle.mass, 0.04, 0.55)
	vehicle.apply_central_impulse(-vehicle.linear_velocity * vehicle.mass * drag)
	if not vehicle.is_wrecked:
		walls_broken += 1
		wall_hit.emit(w, vehicle.health)

func _end(success: bool, reason: String) -> void:
	if state == "done":
		return
	state = "done"
	if success:
		vehicle.driving = false
	else:
		vehicle.wreck()
	finished.emit({"vehicle": challenge.vehicle, "name": vehicle.info.name, "success": success, "reason": reason,
		"walls": walls_broken, "time": snappedf(elapsed, 0.01), "seed": challenge.seed, "modifier": challenge.modifier})
