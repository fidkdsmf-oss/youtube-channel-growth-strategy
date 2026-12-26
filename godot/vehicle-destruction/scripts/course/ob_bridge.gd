class_name ObBridge
extends Obstacle
## A plank bridge over lava with a weight limit. Too heavy and it gives way underneath.

const STEP := 1.2
const WIDTH := 9.4

var capacity := 2000.0
var _planks: Array[StaticBody3D] = []
var _collapsing := false
var _mesh: BoxMesh

func _ready() -> void:
	length = data.length
	capacity = data.capacity
	title = "MAX %s TONS!" % _tons(capacity)
	voice = "ob_bridge"
	color = Color("e0a35a")
	Pit.build(self, 0.0, length)
	var count := int(round(length / STEP))
	_mesh = BoxMesh.new()
	_mesh.size = Vector3(WIDTH, 0.24, STEP - 0.14)
	_mesh.material = Util.textured("wood", 0.55, Color(1.3, 0.95, 0.65))
	for i in count:
		var p := StaticBody3D.new()
		p.position = Vector3(0, -0.12, (i + 0.5) * length / count)
		var mi := MeshInstance3D.new()
		mi.mesh = _mesh
		p.add_child(mi)
		Util.collision_box(p, Vector3(WIDTH, 0.24, length / count), Vector3.ZERO)
		add_child(p)
		_planks.append(p)
	for x in [-WIDTH / 2.0 - 0.1, WIDTH / 2.0 + 0.1]:
		var posts := maxi(2, int(length / 5.0) + 1)
		for i in posts:
			Util.cylinder(self, 0.11, 1.5, Vector3(x, 0.55, i * length / (posts - 1)), Color(0.22, 0.13, 0.06))
		for y in [0.75, 1.2]:
			Util.box(self, Vector3(0.07, 0.07, length), Vector3(x, y, length / 2.0), Color(0.33, 0.24, 0.12), 0.9)
	# the weight limit, readable from the start of the run
	for x in [-6.2, 6.2]:
		Util.cylinder(self, 0.09, 4.6, Vector3(x, 2.3, -1.0), Color(0.12, 0.12, 0.13))
	Util.box(self, Vector3(12.6, 1.15, 0.12), Vector3(0, 4.55, -1.0), Color(0.9, 0.62, 0.02))
	var label := Label3D.new()
	label.text = "MAX %s TONS" % _tons(capacity)
	label.font_size = 170
	label.pixel_size = 0.0052
	label.modulate = Color(0.03, 0.03, 0.03)
	label.outline_size = 0
	label.position = Vector3(0, 4.55, -1.08)
	label.rotation.y = PI
	add_child(label)

static func _tons(kg: float) -> String:
	return str(snappedf(kg / 1000.0, 0.1)).trim_suffix(".0")

func _break(p: StaticBody3D, kick: float) -> void:
	if not is_instance_valid(p) or p.is_queued_for_deletion():
		return
	var at := p.global_transform
	p.queue_free()
	var piece := Obstacle.loose(self, _mesh, _mesh.size, at, 30.0, 4.0)
	piece.linear_velocity = Vector3(randf_range(-1.0, 1.0), kick, randf_range(-1.0, 1.0))
	piece.angular_velocity = Vector3(randf_range(-5, 5), randf_range(-1, 1), randf_range(-3, 3))

func track(run: CourseRun) -> void:
	var v := run.vehicle
	var car := v.global_position.z - position.z
	if car < 0.0 or _collapsing:
		return
	var heavy := v.mass > capacity
	if heavy and car > length * clampf(capacity / v.mass, 0.2, 0.65):
		_collapsing = true
		run.collapse(self)
		var rear := car - v.size.z / 2.0 - 2.0
		for i in _planks.size():
			var p := _planks[i]
			if not is_instance_valid(p) or p.position.z < rear:
				continue
			var delay: float = 0.012 * absf(p.position.z - car)
			get_tree().create_timer(delay + 0.001, false).timeout.connect(_break.bind(p, -2.0))
		return
	for p in _planks:  # planks fall away just behind the car
		if is_instance_valid(p) and p.position.z < car - v.size.z / 2.0 - 2.5 and int(p.position.z / STEP) % 3 != 0:
			_break(p, -1.0)
