class_name Vehicle
extends VehicleBody3D
## One self-driving vehicle built from primitives. Damage makes parts fall off; at 0 health it is wrecked.

signal wrecked

var id := ""
var info: Dictionary
var health := 100.0
var driving := false
var is_wrecked := false
var power := 1.0

var _parts: Array[Node3D] = []
var _smoke: CPUParticles3D

func setup(vehicle_id: String) -> void:
	id = vehicle_id
	info = VehicleCatalog.DATA[id]
	mass = info.mass
	collision_layer = 4
	collision_mask = 1  # bricks react to the car; wheels never ride on debris
	continuous_cd = true
	can_sleep = false
	var size: Vector3 = info.size
	var r: float = info.wheel_radius
	var floor_y := r * 0.85
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	center_of_mass = Vector3(0, floor_y + 0.1, 0)
	angular_damp = 2.0
	Util.collision_box(self, size, Vector3(0, floor_y + size.y / 2.0, 0))
	_build_body(size, floor_y)
	_build_wheels(size, r, floor_y)

func _part(size: Vector3, pos: Vector3, color: Color, detachable := true) -> MeshInstance3D:
	var m := Util.box(self, size, pos, color, 0.35)
	if detachable:
		_parts.append(m)
	return m

func _build_body(s: Vector3, y: float) -> void:
	var col: Color = info.color
	var glass := Color("9fdcff")
	var dark := Color("1d1f26")
	if id == "bus":
		_part(s, Vector3(0, y + s.y / 2.0, 0), col, false)
		for k in 6:
			for side in [-1.0, 1.0]:
				_part(Vector3(0.06, 0.8, 0.95), Vector3(side * (s.x / 2.0 + 0.02), y + s.y * 0.68, -3.2 + k * 1.2), glass)
		_part(Vector3(s.x * 0.86, 1.1, 0.06), Vector3(0, y + s.y * 0.65, s.z / 2.0 + 0.02), glass)
		_part(Vector3(s.x * 0.9, 0.2, s.z * 0.94), Vector3(0, y + s.y + 0.1, 0), Color("f2f2f2"))
	else:
		_part(Vector3(s.x, s.y * 0.55, s.z), Vector3(0, y + s.y * 0.28, 0), col, false)
		var cab_len := s.z * (0.42 if id == "monster" else 0.52)
		_part(Vector3(s.x * 0.92, s.y * 0.45, cab_len), Vector3(0, y + s.y * 0.76, -s.z * 0.08), col)
		_part(Vector3(s.x * 0.8, s.y * 0.34, 0.06), Vector3(0, y + s.y * 0.76, -s.z * 0.08 + cab_len / 2.0 + 0.02), glass)
		for side in [-1.0, 1.0]:
			_part(Vector3(0.06, s.y * 0.3, cab_len * 0.82), Vector3(side * (s.x * 0.46 + 0.02), y + s.y * 0.76, -s.z * 0.08), glass)
			_part(Vector3(0.1, 0.12, s.z * 0.6), Vector3(side * (s.x / 2.0 + 0.04), y + s.y * 0.2, 0), dark)
		_part(Vector3(s.x * 0.9, 0.1, s.z * 0.22), Vector3(0, y + s.y * 0.6, s.z * 0.37), col.darkened(0.15))
		if id == "taxi":
			_part(Vector3(0.8, 0.3, 0.45), Vector3(0, y + s.y + 0.15, -s.z * 0.08), Color("ffffff"))
	_part(Vector3(s.x + 0.15, 0.28, 0.25), Vector3(0, y + 0.2, s.z / 2.0 + 0.1), dark)
	_part(Vector3(s.x + 0.15, 0.28, 0.25), Vector3(0, y + 0.2, -s.z / 2.0 - 0.1), dark)
	for side in [-1.0, 1.0]:
		_part(Vector3(0.36, 0.22, 0.06), Vector3(side * s.x * 0.32, y + s.y * 0.3, s.z / 2.0 + 0.04), Color("fff6b0"))
		_part(Vector3(0.36, 0.22, 0.06), Vector3(side * s.x * 0.32, y + s.y * 0.3, -s.z / 2.0 - 0.04), Color("ff3030"))

func _build_wheels(s: Vector3, r: float, floor_y: float) -> void:
	var w: float = info.wheel_width
	var zs := [s.z / 2.0 - r * 1.1, -s.z / 2.0 + r * 1.1]
	for zi in 2:
		for side in [-1.0, 1.0]:
			var wheel := VehicleWheel3D.new()
			var rest := 0.3
			wheel.position = Vector3(side * (s.x / 2.0 + w * 0.3), floor_y + rest * 0.4, zs[zi])
			wheel.wheel_radius = r
			wheel.wheel_rest_length = rest
			wheel.suspension_travel = 0.3
			wheel.suspension_stiffness = 45.0
			wheel.suspension_max_force = mass * 12.0
			wheel.damping_compression = 0.5
			wheel.damping_relaxation = 0.8
			wheel.wheel_friction_slip = 3.0
			wheel.wheel_roll_influence = 0.05
			wheel.use_as_traction = true
			wheel.use_as_steering = zi == 0
			add_child(wheel)
			var tyre := Util.cylinder(wheel, r, w, Vector3.ZERO, Color("18181c"))
			tyre.rotation_degrees.z = 90
			var hub := Util.cylinder(wheel, r * 0.45, w + 0.04, Vector3.ZERO, Color("d5d8df"))
			hub.rotation_degrees.z = 90
			Util.box(wheel, Vector3(w + 0.08, r * 0.75, r * 0.14), Vector3.ZERO, Color("7d828c"))

func speed() -> float:
	return linear_velocity.dot(global_transform.basis.z)

func _physics_process(_delta: float) -> void:
	if not is_wrecked:
		# stabiliser: gently pull the car back upright and damp roll/yaw wobble
		var tilt := global_basis.y.cross(Vector3.UP)
		apply_torque((tilt * 14.0 - Vector3(angular_velocity.x * 1.5, angular_velocity.y * 2.0, angular_velocity.z * 3.0)) * mass)
	if is_wrecked or not driving:
		engine_force = 0.0
		brake = mass * 0.02 if is_wrecked else mass * 0.05
		return
	brake = 0.0
	var top: float = info.top_speed * power
	engine_force = info.engine * power if speed() < top else 0.0
	# keep to the middle of the track
	var heading := global_transform.basis.z
	var want := clampf(-global_position.x * 0.05, -0.2, 0.2)
	steering = clampf((want - heading.x) * 0.8, -0.3, 0.3)

func damage(amount: float) -> void:
	if is_wrecked:
		return
	var before := health
	health = maxf(0.0, health - amount)
	var lost := int((before - health) / 100.0 * _parts.size() * 0.7) + 1
	for i in lost:
		_drop_part()
	if health < 45.0:
		_start_smoke()
	if health <= 0.0:
		wreck()

func wreck() -> void:
	if is_wrecked:
		return
	is_wrecked = true
	health = 0.0
	_start_smoke()
	for i in 6:
		_drop_part()
	linear_velocity *= 0.5
	apply_impulse(Vector3(randf_range(-1, 1), 2.5, 0) * mass, global_transform.basis.z * 1.5)
	wrecked.emit()

func _drop_part() -> void:
	if _parts.is_empty():
		return
	var mesh: MeshInstance3D = _parts.pop_at(randi() % _parts.size())
	var debris := RigidBody3D.new()
	debris.mass = 8.0
	debris.collision_layer = 2
	debris.collision_mask = 1 | 2
	get_parent().add_child(debris)
	debris.global_transform = mesh.global_transform
	var box_mesh := mesh.mesh as BoxMesh
	mesh.reparent(debris)
	mesh.transform = Transform3D.IDENTITY
	Util.collision_box(debris, box_mesh.size, Vector3.ZERO)
	debris.linear_velocity = linear_velocity * 0.7 + Vector3(randf_range(-6, 6), randf_range(3, 9), randf_range(-3, 3))
	debris.angular_velocity = Vector3(randf_range(-8, 8), randf_range(-8, 8), randf_range(-8, 8))

func _start_smoke() -> void:
	if _smoke:
		return
	_smoke = CPUParticles3D.new()
	var s := SphereMesh.new()
	s.radius = 0.3
	s.height = 0.6
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.25, 0.25, 0.27, 0.55)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	s.material = m
	_smoke.mesh = s
	_smoke.amount = 40
	_smoke.lifetime = 1.6
	_smoke.local_coords = false
	_smoke.direction = Vector3.UP
	_smoke.initial_velocity_min = 1.5
	_smoke.initial_velocity_max = 3.0
	_smoke.gravity = Vector3(0, 1.0, 0)
	_smoke.scale_amount_min = 0.6
	_smoke.scale_amount_max = 2.0
	_smoke.position = Vector3(0, info.size.y + 0.6, info.size.z * 0.3)
	add_child(_smoke)
