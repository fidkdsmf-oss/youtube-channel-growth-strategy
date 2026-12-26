class_name ObBarrels
extends Obstacle
## A stack of explosive barrels.

var _barrels: Array[RigidBody3D] = []
var _hit := false

func _ready() -> void:
	title = "EXPLOSIVES!"
	voice = "ob_barrels"
	color = Color("ff7a2f")
	var red := Util.material(Color(0.55, 0.035, 0.02), 0.35, 0.55)
	var band := Util.material(Color(0.07, 0.07, 0.08), 0.4, 0.7)
	var yellow := Util.material(Color(1.0, 0.72, 0.02), 0.5, 0.0, 0.25)
	var body_mesh := CylinderMesh.new()
	body_mesh.top_radius = 0.5
	body_mesh.bottom_radius = 0.5
	body_mesh.height = 1.25
	body_mesh.radial_segments = 24
	body_mesh.material = red
	var ring := CylinderMesh.new()
	ring.top_radius = 0.525
	ring.bottom_radius = 0.525
	ring.height = 0.09
	ring.radial_segments = 24
	ring.material = band
	var plate := BoxMesh.new()
	plate.size = Vector3(0.46, 0.46, 0.05)
	plate.material = yellow
	var shape := CylinderShape3D.new()
	shape.radius = 0.5
	shape.height = 1.25
	var spots := []
	for i in 7:
		spots.append(Vector3((i - 3) * 1.12, 0.63, 0))
	for i in 6:
		spots.append(Vector3((i - 2.5) * 1.12, 1.9, 0))
	for p in spots:
		var b := RigidBody3D.new()
		b.mass = 40.0
		b.collision_layer = 2
		b.collision_mask = 1 | 2
		b.freeze = true
		b.position = p
		var mi := MeshInstance3D.new()
		mi.mesh = body_mesh
		b.add_child(mi)
		for y in [-0.45, 0.0, 0.45]:
			var r := MeshInstance3D.new()
			r.mesh = ring
			r.position.y = y
			b.add_child(r)
		var tag := MeshInstance3D.new()
		tag.mesh = plate
		tag.position = Vector3(0, 0.02, -0.5)
		tag.rotation.z = PI / 4.0
		b.add_child(tag)
		var cs := CollisionShape3D.new()
		cs.shape = shape
		b.add_child(cs)
		add_child(b)
		_barrels.append(b)
	signpost("BOOM")

func track(run: CourseRun) -> void:
	if _hit or position.z - run.front_z() > 0.65:
		return
	_hit = true
	var v := run.vehicle
	var rng := RandomNumberGenerator.new()
	rng.seed = number * 31
	for b in _barrels:
		b.freeze = false
		b.sleeping = false
		var away := b.position.x - v.global_position.x
		b.linear_velocity = Vector3(away * rng.randf_range(1.5, 4.0), rng.randf_range(5.0, 15.0), rng.randf_range(4.0, 16.0))
		b.angular_velocity = Vector3(rng.randf_range(-9, 9), rng.randf_range(-9, 9), rng.randf_range(-9, 9))
	var at := global_position + Vector3(v.global_position.x, 1.2, 0)
	Fx.explosion(get_parent(), at)
	for side in [-2.8, 2.8]:
		get_tree().create_timer(0.09 + absf(side) * 0.01, false).timeout.connect(func():
			Fx.explosion(get_parent(), global_position + Vector3(side, 1.0, 0.6), 0.7))
	run.hit(self, 2.4, 0.08, "boom")
