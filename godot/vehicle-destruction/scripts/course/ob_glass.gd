class_name ObGlass
extends Obstacle
## Four big panes in a steel frame that burst into a hundred shards.

const PANE := Vector2(2.45, 3.0)
const COLS := 5
const ROWS := 5

var _panes: Array[Node3D] = []
var _hit := false

static var _glass: StandardMaterial3D
static var _glint: StandardMaterial3D

static func glass_material() -> StandardMaterial3D:
	if _glass == null:
		_glass = StandardMaterial3D.new()
		_glass.albedo_color = Color(0.55, 0.85, 1.0, 0.34)
		_glass.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_glass.metallic = 0.7
		_glass.roughness = 0.04
		_glass.cull_mode = BaseMaterial3D.CULL_DISABLED
		_glint = StandardMaterial3D.new()
		_glint.albedo_color = Color(1, 1, 1, 0.38)
		_glint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_glint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_glint.cull_mode = BaseMaterial3D.CULL_DISABLED
	return _glass

func _ready() -> void:
	title = "GLASS!"
	voice = "ob_glass"
	color = Color("9fe8ff")
	var mat := glass_material()
	var steel := Util.textured("steel", 0.8, Color(0.85, 0.87, 0.92))
	for x in [-5.2, 5.2]:
		Util.textured_box(self, Vector3(0.22, 3.4, 0.22), Vector3(x, 1.7, 0), steel)
	Util.textured_box(self, Vector3(10.6, 0.22, 0.22), Vector3(0, 3.42, 0), steel)
	for i in 4:
		var pane := Node3D.new()
		pane.position = Vector3((i - 1.5) * (PANE.x + 0.08), PANE.y / 2.0 + 0.04, 0)
		add_child(pane)
		var sheet := BoxMesh.new()
		sheet.size = Vector3(PANE.x, PANE.y, 0.04)
		sheet.material = mat
		var mi := MeshInstance3D.new()
		mi.mesh = sheet
		pane.add_child(mi)
		for k in [[-0.45, 0.45, 1.3], [-0.1, 0.7, 0.8]]:  # reflections, so that the glass can be seen
			var streak := QuadMesh.new()
			streak.size = Vector2(0.09, k[2])
			streak.material = _glint
			var s := MeshInstance3D.new()
			s.mesh = streak
			s.position = Vector3(k[0], k[1], -0.03)
			s.rotation.z = -0.6
			pane.add_child(s)
		Util.box(pane, Vector3(0.08, PANE.y, 0.1), Vector3(PANE.x / 2.0 + 0.03, 0, 0), Color(0.55, 0.57, 0.6), 0.3)
		_panes.append(pane)
	signpost("GLASS")

func track(run: CourseRun) -> void:
	if _hit or position.z - run.front_z() > 0.25:
		return
	_hit = true
	var v := run.vehicle
	var piece := Vector3(PANE.x / COLS, PANE.y / ROWS, 0.035)
	var mesh := PrismMesh.new()
	mesh.size = Vector3(piece.x * 1.15, piece.y * 1.1, piece.z)
	mesh.material = glass_material()
	var rng := RandomNumberGenerator.new()
	rng.seed = number * 77
	for pane in _panes:
		pane.visible = false
		for c in COLS:
			for r in ROWS:
				var local := pane.position + Vector3((c + 0.5) * piece.x - PANE.x / 2.0, (r + 0.5) * piece.y - PANE.y / 2.0, 0)
				var shard := Obstacle.loose(self, mesh, piece, global_transform * Transform3D(Basis.IDENTITY, local), 1.0, 4.0)
				var near := clampf(1.0 - absf(local.x - v.global_position.x) / 4.0, 0.0, 1.0)
				shard.linear_velocity = v.linear_velocity * near * rng.randf_range(0.6, 1.25) \
					+ Vector3(local.x * rng.randf_range(0.3, 1.2), rng.randf_range(0.5, 6.0), rng.randf_range(-1.0, 4.0))
				shard.angular_velocity = Vector3(rng.randf_range(-12, 12), rng.randf_range(-12, 12), rng.randf_range(-12, 12))
	Fx.glass(get_parent(), global_position + Vector3(v.global_position.x, 1.6, 0), v.linear_velocity, Vector3(2.2, 1.2, 0.1))
	run.hit(self, 0.8, 0.03, "glass")
