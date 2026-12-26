class_name Vehicle
extends VehicleBody3D
## One self-driving vehicle. The body crumples (morph targets), glass cracks and shatters,
## pieces fly off, and a wrecked vehicle loses a wheel and catches fire.

signal wrecked

const REST := 0.3
const DAMAGE_KEYS := ["front", "roof", "sides"]

var id := ""
var info: Dictionary
var health := 100.0
var driving := false
var is_wrecked := false
var power := 1.0
var size := Vector3(2, 1.4, 4)  # width, height, length of the body
var front_offset := 2.0

var _body: MeshInstance3D
var _glass: MeshInstance3D
var _sign: Node3D
var _wheels: Array[VehicleWheel3D] = []
var _damage_now := Vector3.ZERO
var _damage_want := Vector3.ZERO
var _cracked := false
var _shattered := false
var _smoke: CPUParticles3D

func setup(vehicle_id: String) -> void:
	id = vehicle_id
	info = VehicleCatalog.DATA[id]
	mass = info.mass
	collision_layer = 4
	collision_mask = 1  # bricks react to the car; wheels never ride on debris
	continuous_cd = true
	can_sleep = false
	var model: Node3D = load("res://assets/vehicles/%s.glb" % id).instantiate()
	add_child(model)
	_body = model.find_child("body", true, false) as MeshInstance3D
	_glass = model.find_child("glass", true, false) as MeshInstance3D
	var box: AABB = _body.transform * _body.get_aabb()
	size = box.size
	front_offset = box.end.z
	var floor_y := 0.3 if id == "bus" else 0.24
	if id == "monster":
		floor_y = 0.45
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	center_of_mass = Vector3(0, floor_y + 0.25, 0)
	angular_damp = 2.0
	var height := box.end.y - floor_y
	Util.collision_box(self, Vector3(size.x * 0.9, height, size.z * 0.97),
		Vector3(0, floor_y + height / 2.0, box.get_center().z))
	for wheel_name in ["wheel_fl", "wheel_fr", "wheel_rl", "wheel_rr"]:
		_build_wheel(model.find_child(wheel_name, true, false) as MeshInstance3D, wheel_name.begins_with("wheel_f"))
	if id == "taxi":
		_taxi_sign(box)

func _build_wheel(mesh: MeshInstance3D, front: bool) -> void:
	var hub := mesh.position
	var box := mesh.get_aabb()
	var wheel := VehicleWheel3D.new()
	wheel.position = hub + Vector3(0, REST - 0.05, 0)
	wheel.wheel_radius = box.size.y / 2.0
	wheel.wheel_rest_length = REST
	wheel.suspension_travel = 0.3
	wheel.suspension_stiffness = 45.0
	wheel.suspension_max_force = mass * 12.0
	wheel.damping_compression = 0.5
	wheel.damping_relaxation = 0.8
	wheel.wheel_friction_slip = 3.0
	wheel.wheel_roll_influence = 0.05
	wheel.use_as_traction = true
	wheel.use_as_steering = front
	wheel.set_meta("width", box.size.x)
	mesh.get_parent().remove_child(mesh)
	mesh.owner = null
	mesh.position = Vector3.ZERO
	wheel.add_child(mesh)
	add_child(wheel)
	_wheels.append(wheel)

func _taxi_sign(box: AABB) -> void:
	_sign = Node3D.new()
	_sign.position = Vector3(0, box.end.y + 0.07, -0.25)
	add_child(_sign)
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(1.0, 0.93, 0.7)
	m.emission_enabled = true
	m.emission = Color(1.0, 0.85, 0.45)
	m.emission_energy_multiplier = 0.7
	var mesh := BoxMesh.new()
	mesh.size = Vector3(0.62, 0.2, 0.24)
	mesh.material = m
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	_sign.add_child(mi)
	for side in [1.0, -1.0]:
		var label := Label3D.new()
		label.text = "TAXI"
		label.font_size = 96
		label.pixel_size = 0.0018
		label.modulate = Color(0.05, 0.05, 0.05)
		label.outline_size = 0
		label.position = Vector3(0, 0, side * 0.122)
		label.rotation.y = 0.0 if side > 0 else PI
		_sign.add_child(label)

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

func _process(delta: float) -> void:
	if _damage_now.is_equal_approx(_damage_want):
		return
	_damage_now = _damage_now.lerp(_damage_want, 1.0 - exp(-delta * 22.0))
	for mesh in [_body, _glass]:
		if mesh == null:
			continue
		for i in DAMAGE_KEYS.size():
			var key: int = mesh.find_blend_shape_by_name(DAMAGE_KEYS[i])
			if key >= 0:
				mesh.set_blend_shape_value(key, _damage_now[i])
	if _sign:
		_sign.position.y = front_sign_y() - _damage_now.y * 0.2
		_sign.rotation.z = _damage_now.y * 0.35

func front_sign_y() -> float:
	return (_body.transform * _body.get_aabb()).end.y + 0.07

## weights of the crumple morphs, for tests
func crumple_amount() -> Vector3:
	return _damage_want

func damage(amount: float) -> void:
	if is_wrecked:
		return
	health = maxf(0.0, health - amount)
	var d := (100.0 - health) / 100.0
	_damage_want = Vector3(
		clampf(d * 0.9 + 0.14, 0.0, 1.0),
		clampf((d - 0.3) * 1.0, 0.0, 0.7),
		clampf((d - 0.12) * 0.9, 0.0, 0.7))
	var nose := global_position + global_basis.z * front_offset + Vector3(0, size.y * 0.55, 0)
	Fx.sparks(get_parent(), nose, linear_velocity)
	_throw_metal(3 + int(amount / 12.0))
	if health < 82.0:
		_crack_glass()
	if health < 50.0:
		_shatter_glass()
		_start_smoke()
	if health <= 0.0:
		wreck()

func wreck() -> void:
	if is_wrecked:
		return
	is_wrecked = true
	health = 0.0
	_damage_want = Vector3(1.0, 0.8, 0.8)
	_shatter_glass()
	_start_smoke()
	_throw_metal(14)
	var nose := global_position + global_basis.z * (front_offset * 0.7) + Vector3(0, size.y * 0.75, 0)
	Fx.sparks(get_parent(), nose, linear_velocity, 160)
	Fx.fire(self, Vector3(0, size.y * 0.65 + (0.5 if id == "monster" else 0.0), front_offset * 0.62))
	Fx.smoke(self, Vector3(0, size.y * 0.9, front_offset * 0.6), true)
	_lose_wheel()
	linear_velocity *= 0.6
	apply_impulse(Vector3(randf_range(-0.6, 0.6), 1.8, 0) * mass, global_basis.z * 1.5)
	wrecked.emit()

func _crack_glass() -> void:
	if _cracked or _glass == null:
		return
	_cracked = true
	var cracks := StandardMaterial3D.new()
	cracks.albedo_texture = Fx.crack_texture()
	cracks.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	cracks.uv1_triplanar = true
	cracks.uv1_scale = Vector3.ONE * 0.9
	cracks.roughness = 0.35
	cracks.cull_mode = BaseMaterial3D.CULL_DISABLED
	cracks.render_priority = 1
	cracks.grow = true
	cracks.grow_amount = 0.004
	for i in _glass.mesh.get_surface_count():
		var base: BaseMaterial3D = _glass.get_active_material(i).duplicate()
		base.next_pass = cracks
		_glass.set_surface_override_material(i, base)

func _shatter_glass() -> void:
	if _shattered:
		return
	_shattered = true
	var pos := global_position + Vector3(0, size.y * 0.75, 0)
	Fx.glass(get_parent(), pos, linear_velocity, Vector3(size.x * 0.45, size.y * 0.15, size.z * 0.3))
	if _glass == null:
		return
	# tinted see-through glass disappears; opaque glass (no interior behind it) stays crazed
	var mat := _glass.get_active_material(0) as BaseMaterial3D
	if mat and mat.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
		_glass.visible = false

## Irregular painted-metal fragments torn off the body.
func _throw_metal(count: int) -> void:
	var paint := Util.material(info.color, 0.3, 0.6)
	var dark := Util.material(Color(0.03, 0.03, 0.035), 0.6, 0.3)
	for i in count:
		var piece := Vector3(randf_range(0.12, 0.45), randf_range(0.015, 0.05), randf_range(0.08, 0.3))
		var debris := RigidBody3D.new()
		debris.mass = 6.0
		debris.collision_layer = 2
		debris.collision_mask = 1
		var mesh := PrismMesh.new()
		mesh.size = Vector3(piece.x, piece.z, piece.y)
		mesh.left_to_right = randf()
		mesh.material = paint if i % 3 else dark
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.rotation.x = PI / 2.0
		debris.add_child(mi)
		Util.collision_box(debris, piece, Vector3.ZERO)
		get_parent().add_child(debris)
		debris.global_position = global_position + global_basis * Vector3(
			randf_range(-0.5, 0.5) * size.x, randf_range(0.5, 0.9) * size.y, randf_range(0.2, 0.5) * size.z)
		debris.linear_velocity = linear_velocity * 0.7 + Vector3(randf_range(-6, 6), randf_range(3, 9), randf_range(-3, 4))
		debris.angular_velocity = Vector3(randf_range(-12, 12), randf_range(-12, 12), randf_range(-12, 12))

func _lose_wheel() -> void:
	if _wheels.size() < 4:
		return
	var wheel := _wheels[randi() % 2]
	_wheels.erase(wheel)
	var mesh := wheel.get_child(0) as MeshInstance3D
	var at := mesh.global_transform
	var free_wheel := RigidBody3D.new()
	free_wheel.mass = mass * 0.03
	free_wheel.collision_layer = 2
	free_wheel.collision_mask = 1
	var shape := CylinderShape3D.new()
	shape.radius = wheel.wheel_radius
	shape.height = wheel.get_meta("width")
	var cs := CollisionShape3D.new()
	cs.shape = shape
	cs.rotation.z = PI / 2.0
	free_wheel.add_child(cs)
	get_parent().add_child(free_wheel)
	free_wheel.global_transform = at
	wheel.remove_child(mesh)
	free_wheel.add_child(mesh)
	mesh.transform = Transform3D.IDENTITY
	var side := signf((global_transform.affine_inverse() * at.origin).x)
	free_wheel.linear_velocity = linear_velocity * 0.8 + global_basis.x * side * 3.5 + Vector3(0, 3.0, 0)
	free_wheel.angular_velocity = global_basis.x * (speed() / wheel.wheel_radius)
	remove_child(wheel)
	wheel.queue_free()

func _start_smoke() -> void:
	if _smoke:
		return
	_smoke = Fx.smoke(self, Vector3(0, size.y * 0.75 + (0.4 if id == "monster" else 0.0), front_offset * 0.55))
