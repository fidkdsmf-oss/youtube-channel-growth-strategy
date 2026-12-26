class_name ObLava
extends Obstacle
## A take-off ramp and a lava trench. Only enough speed gets the car across.

const RAMP := 6.0
const HEIGHT := 1.1

var width := 16.0
var _landed := false

func _ready() -> void:
	width = data.width
	length = RAMP + width
	title = "LAVA!"
	voice = "ob_lava"
	color = Color("ff5a1f")
	_ramp()
	Pit.build(self, RAMP, RAMP + width)
	signpost("LAVA\n%d m" % roundi(width))

func _ramp() -> void:
	var w := Arena.TRACK_WIDTH / 2.0 - 0.3
	var a := Vector3(-w, 0.0, 0)
	var b := Vector3(w, 0.0, 0)
	var c := Vector3(w, HEIGHT, RAMP)
	var d := Vector3(-w, HEIGHT, RAMP)
	var e := Vector3(-w, 0.0, RAMP)
	var f := Vector3(w, 0.0, RAMP)
	var body := StaticBody3D.new()
	add_child(body)
	var shape := ConvexPolygonShape3D.new()
	shape.points = PackedVector3Array([a, b, c, d, e, f, a - Vector3(0, 0.3, 0), b - Vector3(0, 0.3, 0)])
	var cs := CollisionShape3D.new()
	cs.shape = shape
	body.add_child(cs)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for tri in [[a, b, c], [a, c, d], [d, c, f], [d, f, e], [a, d, e], [b, f, c]]:
		for p in tri:
			st.add_vertex(p)
	st.generate_normals()
	var steel := Util.textured("steel", 0.55, Color(1.1, 1.05, 1.0))
	steel.cull_mode = BaseMaterial3D.CULL_DISABLED
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = steel
	add_child(mi)
	var tilt := atan(HEIGHT / RAMP)
	for i in 3:  # arrows painted on the ramp
		var z := 1.0 + i * 1.7
		for side in [-1.0, 1.0]:
			var bar := Util.box(self, Vector3(2.2, 0.03, 0.34), Vector3(side * 0.85, z / RAMP * HEIGHT + 0.03, z), Color(1.0, 0.72, 0.02))
			bar.rotation = Vector3(-tilt, side * 0.55, 0)
	for x in [-w, w]:
		var edge := Util.box(self, Vector3(0.22, 0.12, RAMP + 0.1), Vector3(x, HEIGHT / 2.0 + 0.05, RAMP / 2.0), Color(1.0, 0.72, 0.02))
		edge.rotation.x = -tilt

func track(run: CourseRun) -> void:
	var v := run.vehicle
	if _landed or v.global_position.z < position.z + RAMP + width:
		return
	if v.global_position.y < 1.0 and v.global_position.y > -0.6:
		_landed = true
		Fx.dust(get_parent(), v.global_position, Color(0.6, 0.55, 0.45), 40)
		run.hit(self, 0.6, 0.0, "land")
