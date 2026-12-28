class_name CarDress
extends Node3D
## Everything that makes a car feel alive on a winter night, without touching its physics:
## snow thrown up by the rear wheels, tyre tracks, exhaust, glowing lamps and a body that squats
## under acceleration and dives when it is stopped.

var vehicle: Vehicle
var _spray: Array[GPUParticles3D] = []
var _exhaust: GPUParticles3D
var _tracks: MultiMesh
var _next := 0
var _last_z := -1e9
var _speed := 0.0
var _pitch := 0.0
var _pitch_speed := 0.0

const TRACKS := 420

static func attach(v: Vehicle) -> CarDress:
	var d := CarDress.new()
	d.vehicle = v
	v.add_child(d)
	return d

static func _dot(radius: float, color: Color) -> Mesh:
	var m := SphereMesh.new()
	m.radius = radius
	m.height = radius * 2.0
	m.radial_segments = 6
	m.rings = 3
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_color = color
	m.material = mat
	return m

func _emitter(at: Vector3, amount: int, life: float, mesh: Mesh, direction: Vector3, speed: Vector2, gravity: Vector3) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.position = at
	p.amount = amount
	p.lifetime = life
	p.local_coords = false
	p.visibility_aabb = AABB(Vector3(-20, -10, -30), Vector3(40, 20, 60))
	var m := ParticleProcessMaterial.new()
	m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	m.emission_sphere_radius = 0.18
	m.direction = direction
	m.spread = 28.0
	m.initial_velocity_min = speed.x
	m.initial_velocity_max = speed.y
	m.gravity = gravity
	m.scale_min = 0.5
	m.scale_max = 1.5
	p.process_material = m
	p.draw_pass_1 = mesh
	p.emitting = false
	add_child(p)
	return p

func _ready() -> void:
	var half := vehicle.size.x * 0.42
	var back := -vehicle.size.z * 0.34
	for side in [-1.0, 1.0]:
		_spray.append(_emitter(Vector3(side * half, 0.15, back - 0.35), 110, 0.6, _dot(0.05, Color(0.92, 0.95, 1.0, 0.85)),
			Vector3(0, 0.55, -1), Vector2(2.0, 6.0), Vector3(0, -7.0, 0)))
		# head and tail lamps that glow by themselves
		for lamp in [[vehicle.front_offset - 0.05, Color(1.0, 0.95, 0.8), 2.2], [vehicle.front_offset - vehicle.size.z + 0.04, Color(1.0, 0.08, 0.05), 3.0]]:
			var mi := MeshInstance3D.new()
			var ball := SphereMesh.new()
			ball.radius = 0.055
			ball.height = 0.11
			mi.mesh = ball
			mi.material_override = Util.material(lamp[1], 0.3, 0.0, lamp[2])
			mi.position = Vector3(side * vehicle.size.x * 0.34, minf(0.85, vehicle.size.y * 0.5), lamp[0])
			add_child(mi)
	_exhaust = _emitter(Vector3(-half * 0.6, 0.35, vehicle.front_offset - vehicle.size.z - 0.1), 34, 0.9,
		_dot(0.11, Color(0.6, 0.65, 0.75, 0.22)), Vector3(0, 0.25, -1), Vector2(0.8, 2.0), Vector3(0, 0.9, 0))
	_tracks = MultiMesh.new()
	_tracks.transform_format = MultiMesh.TRANSFORM_3D
	var quad := PlaneMesh.new()
	quad.size = Vector2(0.34, 0.55)
	var dark := StandardMaterial3D.new()
	dark.albedo_color = Color(0.015, 0.02, 0.03, 0.62)
	dark.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	dark.roughness = 0.25
	quad.material = dark
	_tracks.mesh = quad
	_tracks.instance_count = TRACKS
	_tracks.visible_instance_count = 0
	var node := MultiMeshInstance3D.new()
	node.multimesh = _tracks
	node.top_level = true
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-10, -1, -40), Vector3(20, 2, 400))
	add_child(node)

func _physics_process(delta: float) -> void:
	var speed := vehicle.speed()
	var accel := (speed - _speed) / maxf(delta, 0.001)
	_speed = speed
	var p := vehicle.global_position
	var grounded := p.y < 0.6 and p.y > -0.4
	var rolling := grounded and speed > 3.0 and not vehicle.is_wrecked
	for s in _spray:
		s.emitting = rolling
	_exhaust.emitting = vehicle.driving and not vehicle.is_wrecked
	# squat on launch, dive on impact: a damped spring on the body, the physics stays as it was
	var want := clampf(-accel * 0.0022, -0.05, 0.05)
	_pitch_speed += ((want - _pitch) * 90.0 - _pitch_speed * 11.0) * delta
	_pitch += _pitch_speed * delta
	for part in [vehicle._body, vehicle._glass]:
		if part:
			part.rotation.x = _pitch
	if rolling and p.z - _last_z > 0.5:
		_last_z = p.z
		var half := vehicle.size.x * 0.4
		for side in [-1.0, 1.0]:
			var at := vehicle.global_transform * Vector3(side * half, 0, -vehicle.size.z * 0.34)
			at.y = 0.022
			_tracks.set_instance_transform(_next % TRACKS, Transform3D(Basis(Vector3.UP, vehicle.global_rotation.y), at))
			_next += 1
		_tracks.visible_instance_count = mini(_next, TRACKS)
