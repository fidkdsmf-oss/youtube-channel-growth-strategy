class_name Arena
extends Node3D
## Static world: photo sky and sun, asphalt road, guardrails, forest, start and finish.

const TRACK_WIDTH := 10.0
const START_Z := 0.0
const FIRST_WALL_Z := 30.0
const WALL_SPACING := 15.0
const WALL_COUNT := 10
const FINISH_Z := FIRST_WALL_Z + WALL_SPACING * WALL_COUNT + 6.0

## compass direction of the sun inside assets/tex/sky.jpg and how far the sky is turned
const SKY_TURN := PI
const SUN_DIRECTION := Vector3(0.34, 0.77, -0.54)

const PIT_HALF := 12.5  # trenches reach this far to each side of the middle of the road

## Courses change these through configure(); the defaults build the classic ten-wall road.
var gaps: Array[Vector2] = []  # (from z, to z) of trenches cut across the road
var finish_z := FINISH_Z
var marks: Array = []  # z of every obstacle (tyre stacks stand beside them)
var theme := ""  # "holiday" = New Year night, see holiday.gd

func _ready() -> void:
	_build()

## Rebuild the world for another course.
func configure(new_gaps: Array[Vector2] = [], new_finish := FINISH_Z, new_marks: Array = []) -> void:
	gaps = new_gaps
	finish_z = new_finish
	marks = new_marks
	for c in get_children():
		remove_child(c)
		c.queue_free()
	_build()

## The stretches of [from, to] that are not over a trench.
func _solid(from: float, to: float) -> Array[Vector2]:
	var out: Array[Vector2] = []
	var at := from
	for g in gaps:
		if g.x > at:
			out.append(Vector2(at, minf(g.x, to)))
		at = maxf(at, g.y)
	if at < to:
		out.append(Vector2(at, to))
	return out

func over_gap(z: float, margin := 0.0) -> bool:
	for g in gaps:
		if z > g.x - margin and z < g.y + margin:
			return true
	return false

func _build() -> void:
	_environment()
	_road()
	_lines()
	_roadside()
	if theme != "holiday":  # winter has its own forest, see winter.gd
		_forest()
	if theme == "holiday":
		Holiday.decorate(self)

func _environment() -> void:
	if theme == "holiday":
		Holiday.environment(self)
		return
	var sky_mat := PanoramaSkyMaterial.new()
	sky_mat.panorama = load("res://assets/tex/sky.jpg")
	var sky := Sky.new()
	sky.sky_material = sky_mat
	sky.radiance_size = Sky.RADIANCE_SIZE_256
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.sky_rotation = Vector3(0, SKY_TURN, 0)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.85
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = 1.6
	env.ssao_enabled = true
	env.ssao_radius = 0.9
	env.ssao_intensity = 2.2
	env.ssr_enabled = true
	env.ssr_max_steps = 48
	env.glow_enabled = true
	env.glow_intensity = 0.35
	env.glow_bloom = 0.02
	env.fog_enabled = true
	env.fog_light_color = Color(0.66, 0.74, 0.84)
	env.fog_density = 0.0022
	env.fog_sky_affect = 0.0
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.06
	env.adjustment_saturation = 1.04
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.light_energy = 1.25
	sun.light_color = Color(1.0, 0.94, 0.84)
	sun.shadow_enabled = true
	sun.shadow_blur = 1.2
	sun.directional_shadow_max_distance = 70.0
	sun.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	add_child(sun)
	sun.look_at_from_position(Vector3.ZERO, -SUN_DIRECTION, Vector3.UP)

func _road() -> void:
	var body := StaticBody3D.new()
	var pm := PhysicsMaterial.new()
	pm.friction = 0.8
	body.physics_material_override = pm
	add_child(body)
	var ground := Util.textured("ground", 0.22, Color(0.72, 0.8, 0.55), Vector3.ZERO, true)
	var shoulder := Util.textured("shoulder", 0.35, Color(0.55, 0.52, 0.48), Vector3.ZERO, true)
	var road := Util.textured("road", 0.28, Color(2.1, 2.1, 2.15), Vector3.ZERO, true)
	if theme == "holiday":  # snow on everything but the asphalt
		ground = Util.textured("ground", 0.22, Color(1.55, 1.8, 2.4), Vector3.ZERO, true)
		shoulder = Util.textured("shoulder", 0.35, Color(1.4, 1.6, 2.1), Vector3.ZERO, true)
		road = road.duplicate()
		road.roughness = 0.45  # wet and icy: lamps and headlights reflect
	for g in _solid(-250.0, 550.0):
		var mid := (g.x + g.y) / 2.0
		Util.collision_box(body, Vector3(PIT_HALF * 2.0, 2, g.y - g.x), Vector3(0, -1, mid))
		Util.textured_box(self, Vector3(PIT_HALF * 2.0, 2, g.y - g.x), Vector3(0, -1.04, mid), ground)
	for side in [-1.0, 1.0]:
		var wide := 250.0 - PIT_HALF
		var x: float = side * (PIT_HALF + wide / 2.0)
		Util.collision_box(body, Vector3(wide, 2, 800), Vector3(x, -1, 150))
		Util.textured_box(self, Vector3(wide, 2, 800), Vector3(x, -1.04, 150), ground)
	for g in _solid(-35.0, finish_z + 75.0):
		var mid := (g.x + g.y) / 2.0
		Util.textured_box(self, Vector3(TRACK_WIDTH + 5.0, 0.04, g.y - g.x), Vector3(0, -0.012, mid), shoulder)
		Util.textured_box(self, Vector3(TRACK_WIDTH, 0.04, g.y - g.x), Vector3(0, -0.006, mid), road)

func _paint(color: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.albedo_texture = load("res://assets/tex/concrete_diff.jpg")
	m.roughness = 0.75
	m.uv1_triplanar = true
	m.uv1_world_triplanar = true
	m.uv1_scale = Vector3.ONE * 0.7
	return m

func _lines() -> void:
	var white := _paint(Color(1.7, 1.7, 1.65))
	var yellow := _paint(Color(1.9, 1.3, 0.12))
	for g in _solid(-35.0, finish_z + 75.0):
		for x in [-TRACK_WIDTH / 2.0 + 0.35, TRACK_WIDTH / 2.0 - 0.35]:
			Util.textured_box(self, Vector3(0.14, 0.012, g.y - g.x), Vector3(x, 0.012, (g.x + g.y) / 2.0), white)
	var z := -30.0
	while z < finish_z + 60:
		if not over_gap(z, 1.4):
			Util.textured_box(self, Vector3(0.14, 0.012, 2.6), Vector3(0, 0.012, z), yellow)
		z += 6.0
	Util.textured_box(self, Vector3(TRACK_WIDTH - 0.6, 0.012, 0.45), Vector3(0, 0.014, START_Z + 4.6), white)
	for i in 16:
		for j in 4:
			if (i + j) % 2 == 0:
				Util.textured_box(self, Vector3(0.6, 0.012, 0.6), Vector3(-4.5 + i * 0.6, 0.016, finish_z + j * 0.6), white)
	if marks.is_empty():  # in a course video the overhead sign would sit behind the result
		_gantry(finish_z + 1.0, "FINISH")
	_gantry(START_Z - 7.0, "START")

func _gantry(z: float, text: String) -> void:
	var first := get_child_count()
	var steel := Util.textured("steel", 0.8, Color(0.75, 0.75, 0.8))
	var dark := Util.material(Color(0.015, 0.016, 0.02), 0.5, 0.3)
	for x in [-6.6, 6.6]:
		Util.textured_box(self, Vector3(0.35, 6.4, 0.35), Vector3(x, 3.2, z), steel)
	Util.textured_box(self, Vector3(13.6, 0.2, 0.4), Vector3(0, 6.35, z), steel)
	Util.textured_box(self, Vector3(13.6, 1.25, 0.25), Vector3(0, 5.55, z), dark)
	var label := Label3D.new()
	label.text = text
	label.font_size = 200
	label.pixel_size = 0.0055
	label.outline_size = 0
	label.position = Vector3(0, 5.55, z - 0.14)
	label.rotation.y = PI
	add_child(label)
	if theme == "holiday":  # the night cameras also look back at the start
		var back := label.duplicate() as Label3D
		back.text = "NEW YEAR RACE"
		back.font_size = 150
		back.modulate = Color(1.0, 0.82, 0.35)
		back.position.z = z + 0.14
		back.rotation.y = 0.0
		add_child(back)
		for i in 27:
			for y in [4.86, 6.2]:
				Util.box(self, Vector3(0.14, 0.14, 0.08), Vector3(-6.4 + i * 0.49, y, z + 0.17), Color.WHITE).material_override = \
					Util.material(Color("ffd070") if i % 2 == 0 else Color("ff5a4a"), 0.4, 0.0, 3.0)
	for i in range(first, get_child_count()):
		get_child(i).add_to_group(text)  # "START" or "FINISH", so that a shot can hide it

func _mesh_of(path: String) -> Mesh:
	var scene: Node = load(path).instantiate()
	var mesh: Mesh = null
	for n in scene.find_children("*", "MeshInstance3D", true, false):
		mesh = (n as MeshInstance3D).mesh
		break
	scene.free()
	return mesh

func _scatter(mesh: Mesh, transforms: Array, shadows := true) -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = transforms.size()
	for i in transforms.size():
		mm.set_instance_transform(i, transforms[i])
	var node := MultiMeshInstance3D.new()
	node.multimesh = mm
	if not shadows:
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)

func _roadside() -> void:
	var rails := []
	var z := -34.0
	while z < finish_z + 60:
		if not over_gap(z, 2.0):
			rails.append(Transform3D(Basis(Vector3.UP, PI), Vector3(TRACK_WIDTH / 2.0 + 2.3, 0, z)))
			rails.append(Transform3D(Basis.IDENTITY, Vector3(-TRACK_WIDTH / 2.0 - 2.3, 0, z)))
		z += 4.0
	_scatter(_mesh_of("res://assets/props/rail.glb"), rails)
	var cones := []
	for i in 9:
		for x in [-TRACK_WIDTH / 2.0 - 0.6, TRACK_WIDTH / 2.0 + 0.6]:
			cones.append(Transform3D(Basis(Vector3.UP, i * 1.7), Vector3(x, 0, -6.0 + i * 3.2)))
	_scatter(_mesh_of("res://assets/props/cone.glb"), cones)
	_tyre_stacks()

## stacks of used tyres behind the guardrail at every wall
func _tyre_stacks() -> void:
	var torus := TorusMesh.new()
	torus.inner_radius = 0.24
	torus.outer_radius = 0.52
	torus.rings = 28
	torus.ring_segments = 14
	torus.material = Util.material(Color(0.012, 0.012, 0.013), 0.85)
	var list := []
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var places := marks
	if places.is_empty():
		places = range(WALL_COUNT).map(func(w): return FIRST_WALL_Z + w * WALL_SPACING)
	for z in places:
		if over_gap(z, 2.0):
			continue
		for side in [-1.0, 1.0]:
			for k in 2:
				for h in 3 - k:
					var pos := Vector3(side * (TRACK_WIDTH / 2.0 + 3.3 + rng.randf_range(-0.08, 0.08)),
						0.15 + h * 0.3, z + k * 1.1)
					list.append(Transform3D(Basis.IDENTITY.scaled(Vector3(1, 1.05, 1)), pos))
	_scatter(torus, list)

func _forest() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var kinds := ["fir", "spruce", "pine", "birch"]
	var near := [[], [], [], []]
	var far := [[], [], [], []]
	var place := func(store: Array, x: float, z: float) -> void:
		var k := rng.randi() % 4
		var s := rng.randf_range(0.75, 1.35)
		var basis := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(s, s * rng.randf_range(0.85, 1.15), s))
		store[k].append(Transform3D(basis, Vector3(x, -0.05, z)))
	for side in [-1.0, 1.0]:
		var z := -60.0
		while z < finish_z + 90:
			place.call(near, side * rng.randf_range(13.0, 20.0), z + rng.randf_range(-2, 2))
			for i in 3:
				place.call(far, side * rng.randf_range(21.0, 70.0), z + rng.randf_range(-3, 3))
			z += 4.2
	for i in 160:  # tree line closing the end and the start of the road
		place.call(far, rng.randf_range(-70, 70), finish_z + rng.randf_range(80, 115))
		if i % 2 == 0:
			place.call(far, rng.randf_range(-70, 70), rng.randf_range(-100, -65))
	for k in 4:
		var mesh := _mesh_of("res://assets/props/%s.glb" % kinds[k])
		_scatter(mesh, near[k])
		_scatter(mesh, far[k], false)
