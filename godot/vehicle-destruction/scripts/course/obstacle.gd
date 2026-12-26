class_name Obstacle
extends Node3D
## Base of every trial on a course. position.z is where it begins.

var data: Dictionary
var number := 1
var length := 1.0
var title := ""  # shouted on screen when the car gets close
var voice := ""  # narration key in audio/voice
var color := Color.WHITE

func setup(d: Dictionary, n: int) -> void:
	data = d
	number = n
	position.z = d.z

## Called while the vehicle is near (and for a while after it went past).
func track(_run: CourseRun) -> void:
	pass

## Moving parts. t = seconds since the car started.
func animate(_t: float) -> void:
	pass

func passed_by(v: Vehicle) -> bool:
	return v.global_position.z > position.z + length + 1.0 and v.global_position.y > -0.6

func signpost(what: String) -> void:
	var x := -8.9
	Util.cylinder(self, 0.06, 3.2, Vector3(x, 1.6, 0), Color(0.12, 0.12, 0.13))
	Util.box(self, Vector3(1.9, 1.0, 0.08), Vector3(x, 3.5, 0), Color(0.015, 0.02, 0.03))
	var label := Label3D.new()
	label.text = "%d\n%s" % [number, what]
	label.font_size = 96
	label.pixel_size = 0.0032
	label.line_spacing = -10.0
	label.outline_size = 0
	label.position = Vector3(x, 3.5, -0.05)
	label.rotation.y = PI
	label.visibility_range_end = 45.0
	add_child(label)

## A loose rigid piece that only collides with the ground (never pushes the car).
static func loose(parent: Node, mesh: Mesh, size: Vector3, at: Transform3D, weight: float, life := 6.0) -> RigidBody3D:
	var body := RigidBody3D.new()
	body.mass = weight
	body.collision_layer = 2
	body.collision_mask = 1
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	body.add_child(mi)
	Util.collision_box(body, size, Vector3.ZERO)
	parent.add_child(body)
	body.global_transform = at
	if life > 0.0:
		body.get_tree().create_timer(life, false).timeout.connect(body.queue_free)
	return body
